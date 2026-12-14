#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Acceptance for the engine 0.76 look-at and IK weight envelope in the pet.

Checks three observable things on the real renderer:
  * the Head joint resolves, so look-at does not fall back to the 2-D layer;
  * the head actually turns with the cursor (left vs right crop delta);
  * a head pat installs the right-arm two-bone chain and triggers the wave.

Run from the repo root:  python 3d/tools/lookat_wave_accept.py
"""
from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXE = ROOT / "3d" / "whale3d.exe"
OUT = ROOT / "build" / "lookat-wave-076"
PORT = 47861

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
    env["WHALE3D_FACE"] = "open"
    env["WHALE3D_CLIP"] = "idle"
    env["WHALE3D_MULTI_INSTANCE"] = "1"
    env["WHALE3D_EMOTION_PORT"] = str(PORT)
    env["WHALE3D_GAZE_TRACE"] = "1"
    env["WHALE3D_LOG"] = str(OUT / "lookat_wave.log")
    log = open(OUT / "lookat_wave.err.log", "w", encoding="utf-8", buffering=1)
    proc = subprocess.Popen([str(EXE), "assets/models/whale_girl.wgm"],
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
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 40, 40, 0, 0,
                        SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(2.2)
    return proc, hwnd, log


def window_rect(hwnd):
    rect = ctypes.wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top


def close(proc, hwnd, log):
    user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        proc.terminate()
        proc.wait(timeout=3)
    log.close()


def top_opaque_point(image):
    """First opaque pixel near the vertical centre line: the top of the head.

    PrintWindow renders the layered window into RGBA, so a fully transparent
    pixel is alpha 0. Clicking there would fall through the click-through
    region and the app would never see the press.
    """
    w, h = image.size
    px = image.convert("RGBA").load()
    for y in range(int(h * 0.04), int(h * 0.62)):
        for x in range(int(w * 0.42), int(w * 0.58)):
            if px[x, y][3] > 200:
                return x, y + int(h * 0.03)
    return w // 2, int(h * 0.30)


def main() -> int:
    if not EXE.exists():
        raise SystemExit(f"renderer not built: {EXE}")
    proc, hwnd, log = launch()
    try:
        x, y, w, h = window_rect(hwnd)
        left_x = x + int(w * 0.16)
        right_x = x + int(w * 0.84)
        aim_y = y + int(h * 0.26)

        user32.SetCursorPos(left_x, aim_y)
        time.sleep(1.6)
        left = capture(hwnd, OUT / "look_left.png")
        user32.SetCursorPos(right_x, aim_y)
        time.sleep(1.6)
        right = capture(hwnd, OUT / "look_right.png")

        # Head pat: press and release on the projected Head joint. The gaze
        # trace prints that anchor in screen coordinates every 60 frames, which
        # is the only place the renderer exposes it without a debug build.
        import re
        trace = (OUT / "lookat_wave.log").read_text(encoding="utf-8",
                                                    errors="replace")
        anchors = re.findall(r"anchor=\(([-\d.]+),([-\d.]+)\)", trace)
        if not anchors:
            raise SystemExit("no gaze anchor in the log; cannot aim the pat")
        head_x = int(round(float(anchors[-1][0])))
        head_y = int(round(float(anchors[-1][1])))
        # Retry a few nearby offsets: the hit mask lags a frame and a click on
        # transparency falls through to the desktop instead of reaching the pet.
        log_path = OUT / "lookat_wave.log"
        clicked = False
        for dx, dy in ((0, -24), (0, 0), (-12, 8), (12, 8), (0, 18)):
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
        pat = capture(hwnd, OUT / "pat_wave.png")
        time.sleep(1.4)
        rest = capture(hwnd, OUT / "pat_rest.png")

        text = (OUT / "lookat_wave.log").read_text(encoding="utf-8",
                                                   errors="replace")
        turn = round(head_delta(left, right), 3)
        wave_delta = round(head_delta(pat, rest), 3)
        report = {
            "head_joint_resolved": "LookAt: Head joint unavailable" not in text,
            "look_at_fallback_warned": "LookAt: Head joint unavailable" in text,
            "wave_chain_ready": "Wave: chain RightArm ready" in text,
            "wave_chain_unavailable": "Wave: right-arm chain unavailable" in text,
            "wave_triggered": "Wave: triggered by head pat" in text,
            "head_turn_delta_left_right": turn,
            "wave_delta_head_region": wave_delta,
        }
        (OUT / "lookat_wave_accept.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        ok = (report["head_joint_resolved"] and report["wave_chain_ready"]
              and report["wave_triggered"] and turn > 0.8)
        return 0 if ok else 1
    finally:
        close(proc, hwnd, log)


if __name__ == "__main__":
    raise SystemExit(main())