#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dual-form acceptance for the shipped chibi asset (28cj, v6).

Same checks as the 28bb candidate run, but against the release renderer and the
asset that is actually packaged: 3d/assets/models/whale_girl_chibi_v47.wgm.
The layout matches app/pet3d_host.py (scale 0.95, y 0.00), not the enlarged
screenshot layout the 28bb candidate used.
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
EXE = ROOT / "3d" / "whale3d.exe"
CHIBI = ROOT / "3d" / "assets" / "models" / "whale_girl_chibi_v47.wgm"
MANIFEST = ROOT / "vendor" / "wg3d" / "engine-manifest.json"
OUT = ROOT / "build" / "qform-accept-28cj-dual"
PORT = 47863
FORM2_SCALE = 0.95
FORM2_Y = 0.00
WM_CLOSE = 0x0010


def engine_api() -> str:
    """Vendor engine version at run time; never hand-edit this on a vendor bump."""
    try:
        with MANIFEST.open(encoding="utf-8") as f:
            return str(json.load(f).get("api_version", "unknown"))
    except (OSError, ValueError):
        return "unknown"


def launch():
    OUT.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["WHALE3D_FACE"] = "open"
    env["WHALE3D_CLIP"] = "idle"
    env["WHALE3D_MULTI_INSTANCE"] = "1"
    env["WHALE3D_EMOTION_PORT"] = str(PORT)
    env["WHALE3D_EMOTION_TRACE"] = "1"
    env["WHALE3D_LOG"] = str(OUT / "chibi_form.log")
    log = open(OUT / "chibi_form.err.log", "w", encoding="utf-8", buffering=1)
    proc = subprocess.Popen(
        [str(EXE), "assets/models/whale_girl.wgm",
         f"--form2={CHIBI}",
         f"--form2-scale={FORM2_SCALE:.2f}",
         f"--form2-y={FORM2_Y:.2f}"],
        cwd=str(ROOT / "3d"), env=env,
        stdout=subprocess.DEVNULL, stderr=log)
    sys.path.insert(0, str(ROOT / "3d" / "tools"))
    from performance_accept import find_window_for_pid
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
    from performance_accept import HWND_TOPMOST, SWP_NOSIZE, SWP_SHOWWINDOW, user32
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 30, 30, 0, 0,
                        SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(2.2)
    return proc, hwnd, log


def close(proc, hwnd, log):
    from performance_accept import user32
    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        proc.terminate()
        proc.wait(timeout=3)
    log.close()


def main() -> int:
    if not EXE.exists():
        raise SystemExit(f"renderer not built: {EXE}")
    if not CHIBI.exists():
        raise SystemExit(f"chibi WGM missing: {CHIBI}")
    proc, hwnd, log = launch()
    try:
        from performance_accept import capture, mean_delta
        sys.path.insert(0, str(ROOT / "app"))
        import emotion_bridge as eb

        bridge = eb.EmotionBridge(enabled=True, port=PORT)
        adult = capture(hwnd, OUT / "form_adult.png")
        switched = bridge.set_form("chibi")
        time.sleep(2.0)
        chibi = capture(hwnd, OUT / "form_chibi.png")
        back = bridge.set_form("adult")
        time.sleep(2.0)
        adult_back = capture(hwnd, OUT / "form_adult_back.png")
        bridge.close()

        color_delta = round(mean_delta(adult, chibi), 3)
        return_delta = round(mean_delta(adult, adult_back), 3)
        text = (OUT / "chibi_form.log").read_text(encoding="utf-8",
                                                  errors="replace")
        shape = re.search(
            r"Form: second body ready .*?(\d+) triangles, (\d+) joints", text)
        report = {
            "asset": "3d/assets/models/whale_girl_chibi_v47.wgm",
            "asset_bytes": CHIBI.stat().st_size,
            "asset_sha256": hashlib.sha256(CHIBI.read_bytes()).hexdigest().upper(),
            "engine_api": engine_api(),
            "port": PORT,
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
        ok = all(report[k] for k in (
            "second_body_ready", "scene_two_nodes", "switch_chibi_logged",
            "switch_adult_logged", "python_set_form_chibi",
            "python_set_form_adult")) and color_delta > 1.0 \
            and return_delta < color_delta * 0.5
        return 0 if ok else 1
    finally:
        close(proc, hwnd, log)


if __name__ == "__main__":
    raise SystemExit(main())