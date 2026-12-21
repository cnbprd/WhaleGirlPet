#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Look-at and head-pat wave on the *Q body* (28cj), not the adult proxy.

The two rigs name the same arm differently, so this run is the one that proves
the gesture reaches the second body: adult uses RightArm, the Q body uses
UpperArm.R and mirrors X. Run from the repo root.
"""
from __future__ import annotations

import ctypes
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXE = ROOT / "3d" / "whale3d.exe"
CHIBI = ROOT / "3d" / "assets" / "models" / "whale_girl_chibi_v47.wgm"
OUT = ROOT / "build" / "lookat-wave-qform"
PORT = 47864

sys.path.insert(0, str(ROOT / "3d" / "tools"))
from performance_accept import (  # noqa: E402
    HWND_TOPMOST, SWP_NOSIZE, SWP_SHOWWINDOW, capture, find_window_for_pid,
    head_delta, user32,
)

user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
user32.mouse_event.argtypes = [ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong,
                               ctypes.c_ulong, ctypes.c_void_p]
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004


def launch():
    OUT.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, value in {
        "WHALE3D_FACE": "open",
        "WHALE3D_CLIP": "idle",
        "WHALE3D_MULTI_INSTANCE": "1",
        "WHALE3D_EMOTION_PORT": str(PORT),
        "WHALE3D_GAZE_TRACE": "1",
        "WHALE3D_LOOKAT_TRACE": "1",
        "WHALE3D_LOG": str(OUT / "qform.log"),
    }.items():
        env[key] = value
    log = open(OUT / "qform.err.log", "w", encoding="utf-8", buffering=1)
    proc = subprocess.Popen(
        [str(EXE), "assets/models/whale_girl.wgm", f"--form2={CHIBI}",
         "--form2-scale=0.95", "--form2-y=0.00"],
        cwd=str(ROOT / "3d"), env=env,
        stdout=subprocess.DEVNULL, stderr=log)
    hwnd = None
    deadline = time.time() + 15.0
    while time.time() < deadline:
        hwnd = find_window_for_pid(proc.pid)
        if hwnd:
            break
        time.sleep(0.15)
    if not hwnd:
        proc.terminate()
        log.close()
        raise SystemExit(f"window not found for pid {proc.pid}")
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 50, 50, 0, 0,
                        SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(2.0)
    return proc, hwnd, log


def close(proc, hwnd, log):
    user32.PostMessageW(hwnd, 0x0010, 0, 0)
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        proc.terminate()
        proc.wait(timeout=3)
    log.close()


def main() -> int:
    if not EXE.exists() or not CHIBI.exists():
        raise SystemExit("renderer or Q asset missing")
    proc, hwnd, log = launch()
    try:
        sys.path.insert(0, str(ROOT / "app"))
        import emotion_bridge as eb

        bridge = eb.EmotionBridge(enabled=True, port=PORT)
        switched = bridge.set_form("chibi")
        time.sleep(2.2)

        rect = ctypes.wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w, h = rect.right - rect.left, rect.bottom - rect.top
        user32.SetCursorPos(rect.left + int(w * 0.18), rect.top + int(h * 0.24))
        time.sleep(1.6)
        left = capture(hwnd, OUT / "q_look_left.png")
        user32.SetCursorPos(rect.left + int(w * 0.82), rect.top + int(h * 0.24))
        time.sleep(1.6)
        right = capture(hwnd, OUT / "q_look_right.png")

        trace = (OUT / "qform.log").read_text(encoding="utf-8", errors="replace")
        anchors = re.findall(r"anchor=\(([-\d.]+),([-\d.]+)\)", trace)
        if not anchors:
            raise SystemExit("no gaze anchor while the Q body was visible")
        head_x = int(round(float(anchors[-1][0])))
        head_y = int(round(float(anchors[-1][1])))
        # The hit mask lags a frame and the body sways, so a single click can
        # land on transparency and fall through to the desktop. Retry a few
        # nearby offsets until the app logs the pat.
        log_path = OUT / "qform.log"
        clicked = False
        for dx, dy in ((0, -22), (0, 0), (-12, 8), (12, 8), (0, 18)):
            user32.SetCursorPos(head_x + dx, head_y + dy)
            time.sleep(0.3)
            user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, None)
            time.sleep(0.06)
            user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, None)
            time.sleep(0.45)
            tail = log_path.read_text(encoding="utf-8", errors="replace")
            if "Wave: triggered by head pat" in tail:
                clicked = True
                break
        if not clicked:
            print("warning: no head pat registered after 5 attempts")
        time.sleep(0.1)
        pat = capture(hwnd, OUT / "q_pat_wave.png")
        time.sleep(1.5)
        rest = capture(hwnd, OUT / "q_pat_rest.png")
        bridge.close()

        text = (OUT / "qform.log").read_text(encoding="utf-8", errors="replace")
        turn = round(head_delta(left, right), 3)
        # The head is small and mostly hair on this body, so the pixel delta is a
        # weak signal. The evaluated head axis is the direct one: it swings with
        # the cursor when look-at owns the aim.
        axis_x = [float(v) for v in re.findall(r"axis=1 \(([-\d.]+),", text)]
        axis_span = round(max(axis_x) - min(axis_x), 3) if axis_x else 0.0
        report = {
            "form_switched": switched,
            "q_head_resolved": "LookAt: Head joint unavailable" not in text,
            "q_chain_ready": "Wave: chain UpperArm.R ready" in text,
            "q_chain_unavailable": "Wave: no usable right-arm chain" in text,
            "q_wave_triggered": "Wave: triggered by head pat" in text,
            "q_pick_head": bool(re.search(r"pick: joint=\S+ .*kind=head", text)),
            "q_head_turn_delta": turn,
            "q_head_axis_x_span": axis_span,
            "q_wave_delta": round(head_delta(pat, rest), 3),
        }
        (OUT / "qform_accept.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        ok = (report["form_switched"] and report["q_chain_ready"]
              and report["q_wave_triggered"] and report["q_pick_head"]
              and axis_span > 0.2 and turn > 0.5)
        return 0 if ok else 1
    finally:
        close(proc, hwnd, log)


if __name__ == "__main__":
    raise SystemExit(main())