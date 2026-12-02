#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visual acceptance for the real chibi WGM (not the adult proxy).

Uses the proven dual-form candidate and a private UDP port so the v15b 24 h
soak on 47832 is untouched.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PERF = ROOT / "build" / "perf"
EXE = PERF / "whale3d_dual.exe"
CHIBI = ROOT / "build" / "qform" / "whale_girl_chibi.wgm"
OUT = ROOT / "docs" / "qform-accept"
PORT = 47835
PASSES = PERF / "assets" / "passes.json"
PASSES_BAK = PERF / "assets" / "passes.json.qform-bak"
FORM2_SCALE = 1.30
FORM2_Y = -0.02


def disable_outline():
    """Candidate passes.json puts an inverted-hull outline over *every* model.

    In this build the hull covers the whole silhouette instead of only the
    rim, so a color-form capture needs the plain model pass. Production assets
    are untouched; the candidate file is restored in close().
    """
    if PASSES_BAK.exists() and not PASSES.exists():
        PASSES_BAK.replace(PASSES)
    if PASSES.exists():
        PASSES.replace(PASSES_BAK)


def restore_outline():
    if PASSES_BAK.exists():
        PASSES_BAK.replace(PASSES)


def launch():
    OUT.mkdir(parents=True, exist_ok=True)
    disable_outline()
    env = os.environ.copy()
    env["WHALE3D_FACE"] = "open"
    env["WHALE3D_CLIP"] = "idle"
    env["WHALE3D_MULTI_INSTANCE"] = "1"
    env["WHALE3D_EMOTION_PORT"] = str(PORT)
    env["WHALE3D_EMOTION_TRACE"] = "1"
    env["WHALE3D_LOG"] = str(OUT / "chibi_form.log")
    log = open(OUT / "chibi_form.err.log", "w", encoding="utf-8", buffering=1)
    try:
        proc = subprocess.Popen(
            [
                str(EXE),
                # Positional model path; --model= is not parsed by this build.
                "assets/models/whale_girl.wgm",
                f"--form2={CHIBI}",
                f"--form2-scale={FORM2_SCALE:.2f}",
                f"--form2-y={FORM2_Y:.2f}",
            ],
            cwd=str(PERF),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=log,
        )
    except Exception:
        restore_outline()
        log.close()
        raise
    hwnd = None
    deadline = time.time() + 15.0
    while time.time() < deadline:
        from performance_accept import find_window_for_pid
        hwnd = find_window_for_pid(proc.pid)
        if hwnd:
            break
        time.sleep(0.15)
    if not hwnd:
        proc.terminate()
        log.close()
        restore_outline()
        raise RuntimeError(f"window not found for pid {proc.pid}")
    from performance_accept import user32, HWND_TOPMOST, SWP_NOSIZE, SWP_SHOWWINDOW
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 20, 20, 0, 0,
                        SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(2.2)
    return proc, hwnd, log


def close(proc, hwnd, log) -> None:
    from performance_accept import user32, WM_CLOSE
    try:
        user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=3)
        log.close()
    finally:
        restore_outline()


def main() -> int:
    if not EXE.exists():
        raise SystemExit(f"candidate not built: {EXE}")
    if not CHIBI.exists():
        raise SystemExit(f"chibi WGM not built: {CHIBI}")
    sys.path.insert(0, str(ROOT / "3d" / "tools"))
    from performance_accept import capture, mean_delta

    proc, hwnd, log = launch()
    try:
        sys.path.insert(0, str(ROOT / "app"))
        import emotion_bridge as eb

        bridge = eb.EmotionBridge(enabled=True, port=PORT)
        adult = capture(hwnd, OUT / "chibi_form_adult.png")
        switched = bridge.set_form("chibi")
        time.sleep(2.0)
        chibi = capture(hwnd, OUT / "chibi_form_chibi.png")
        back = bridge.set_form("adult")
        time.sleep(2.0)
        adult_back = capture(hwnd, OUT / "chibi_form_adult_back.png")
        bridge.close()

        color_delta = round(mean_delta(adult, chibi), 3)
        return_delta = round(mean_delta(adult, adult_back), 3)
        text = (OUT / "chibi_form.log").read_text(encoding="utf-8", errors="replace")
        shape = re.search(
            r"Form: second body ready .*?(\d+) triangles, (\d+) joints", text)
        report = {
            "asset": "build/qform/whale_girl_chibi.wgm",
            "asset_bytes": CHIBI.stat().st_size,
            "asset_sha256": hashlib.sha256(CHIBI.read_bytes()).hexdigest().upper(),
            "port": PORT,
            "capture_mode": "no-outline (candidate outline pass covers the full model)",
            "form2_scale": FORM2_SCALE,
            "form2_y": FORM2_Y,
            "triangles": int(shape.group(1)) if shape else None,
            "joints": int(shape.group(2)) if shape else None,
            "second_body_ready": "Form: second body ready" in text,
            "scene_two_nodes": "Scene: 2 nodes" in text,
            "switch_chibi_logged": "Form: chibi" in text,
            "switch_adult_logged": "Form: adult" in text,
            "python_set_form_chibi": switched,
            "python_set_form_adult": back,
            "adult_to_chibi_delta": color_delta,
            "adult_to_adult_back_delta": return_delta,
        }
        (OUT / "chibi_form_accept.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if all(report[k] for k in (
            "second_body_ready", "scene_two_nodes", "switch_chibi_logged",
            "switch_adult_logged", "python_set_form_chibi", "python_set_form_adult",
        )) and color_delta > 1.0 and return_delta < color_delta * 0.5 else 1
    finally:
        close(proc, hwnd, log)


if __name__ == "__main__":
    raise SystemExit(main())
