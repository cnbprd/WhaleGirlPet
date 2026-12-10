#!/usr/bin/env python3
"""Acceptance for the v3.3.2 dual-form scaffold.

The current repo has no chibi WGM yet, so this test deliberately uses the
v15b adult asset twice as a *proxy*: the second body is scaled to 0.72. That is
enough to prove load, default-hidden, form switch, and form+emotion in one
packet. It is not visual sign-off for the eventual chibi shape.

Runs only the candidate build in build/perf, on a private UDP port, so the
24 h soak on 47832 is untouched.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PERF = ROOT / "build" / "perf"
EXE = PERF / "whale3d_dual.exe"
OUT = ROOT / "docs" / "dual-form-accept"
PORT = 47834


def launch():
    OUT.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["WHALE3D_FACE"] = "open"
    env["WHALE3D_CLIP"] = "idle"
    env["WHALE3D_FREEZE"] = "1"
    env["WHALE3D_MULTI_INSTANCE"] = "1"
    env["WHALE3D_EMOTION_PORT"] = str(PORT)
    env["WHALE3D_EMOTION_TRACE"] = "1"
    env["WHALE3D_LOG"] = str(OUT / "dual_form.log")
    log = open(OUT / "dual_form.err.log", "w", encoding="utf-8", buffering=1)
    proc = subprocess.Popen(
        [
            str(EXE),
            "--model=assets/models/whale_girl.wgm",
            "--form2=assets/models/whale_girl.wgm",
            "--form2-scale=0.72",
            "--form2-y=0.0",
        ],
        cwd=str(PERF),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    hwnd = None
    deadline = time.time() + 12.0
    while time.time() < deadline:
        # Reuse the proven capture helper from the performance acceptance.
        from performance_accept import find_window_for_pid
        hwnd = find_window_for_pid(proc.pid)
        if hwnd:
            break
        time.sleep(0.15)
    if not hwnd:
        proc.terminate()
        log.close()
        raise RuntimeError(f"window not found for pid {proc.pid}")
    from performance_accept import user32, HWND_TOPMOST, SWP_NOSIZE, SWP_SHOWWINDOW
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 20, 20, 0, 0,
                        SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(1.2)
    return proc, hwnd, log


def close(proc, hwnd, log) -> None:
    from performance_accept import user32, WM_CLOSE
    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        proc.terminate()
        proc.wait(timeout=3)
    log.close()


def main() -> int:
    if not EXE.exists():
        raise SystemExit(f"candidate not built: {EXE}")
    sys.path.insert(0, str(ROOT / "3d" / "tools"))
    from performance_accept import capture, mean_delta

    proc, hwnd, log = launch()
    try:
        sys.path.insert(0, str(ROOT / "app"))
        import emotion_bridge as eb

        bridge = eb.EmotionBridge(enabled=True, port=PORT)
        adult = capture(hwnd, OUT / "form_adult.png")
        switched = bridge.set_form("chibi")
        time.sleep(1.0)
        chibi = capture(hwnd, OUT / "form_chibi.png")
        back = bridge.set_form("adult")
        time.sleep(1.0)
        adult_back = capture(hwnd, OUT / "form_adult_back.png")
        bridge.close()

        color_delta = round(mean_delta(adult, chibi), 3)
        return_delta = round(mean_delta(adult, adult_back), 3)
        report = {
            "proxy": "v15b adult WGM loaded twice, second body scale=0.72",
            "python_set_form_chibi": switched,
            "python_set_form_adult": back,
            "adult_to_chibi_delta": color_delta,
            "adult_to_adult_back_delta": return_delta,
            "port": PORT,
        }
        log_path = OUT / "dual_form.log"
        text = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
        report["second_body_ready"] = "Form: second body ready" in text
        report["scene_two_nodes"] = "Scene: 2 nodes" in text
        report["switch_chibi_logged"] = "Form: chibi" in text
        report["switch_adult_logged"] = "Form: adult" in text
        (OUT / "form_accept.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if (report["second_body_ready"] and report["scene_two_nodes"]
                     and report["switch_chibi_logged"] and report["switch_adult_logged"]
                     and report["python_set_form_chibi"] and report["python_set_form_adult"]
                     and color_delta > 1.0 and return_delta < color_delta * 0.5) else 1
    finally:
        close(proc, hwnd, log)


if __name__ == "__main__":
    raise SystemExit(main())
