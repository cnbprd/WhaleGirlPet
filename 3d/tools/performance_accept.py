#!/usr/bin/env python3
"""Acceptance for the v3.3.2 performance layer.

This drives the *candidate* build in build/perf, never the production
3d/whale3d.exe. It uses a private UDP port so a running 24 h soak on 47832
does not receive these test frames.

Phase 1 (frozen idle): neutral face + head_tilt 1.0 -> capture -> head_tilt 0
-> capture. The face stays neutral, so the upper-body difference isolates the
neck/head roll.

Phase 2 (live idle): breath_rate 2.0 / depth 1.6 / sway 1.6 vs 0.5 / 0.5 / 0.4,
sampled over consecutive frames in the torso crop. This is a coarse motion
energy check, not a calibrated physical measurement.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes
import json
import os
import socket
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]  # repo root
PERF = ROOT / "build" / "perf"
EXE = PERF / "whale3d_perf.exe"
OUT = ROOT / "docs" / "performance-accept"
PORT = 47833
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
WM_CLOSE = 0x0010
SWP_NOSIZE = 0x0001
SWP_SHOWWINDOW = 0x0040
HWND_TOPMOST = -1


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", ctypes.wintypes.DWORD),
        ("biWidth", ctypes.wintypes.LONG),
        ("biHeight", ctypes.wintypes.LONG),
        ("biPlanes", ctypes.wintypes.WORD),
        ("biBitCount", ctypes.wintypes.WORD),
        ("biCompression", ctypes.wintypes.DWORD),
        ("biSizeImage", ctypes.wintypes.DWORD),
        ("biXPelsPerMeter", ctypes.wintypes.LONG),
        ("biYPelsPerMeter", ctypes.wintypes.LONG),
        ("biClrUsed", ctypes.wintypes.DWORD),
        ("biClrImportant", ctypes.wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER),
                ("bmiColors", ctypes.wintypes.DWORD * 3)]


def find_window_for_pid(pid: int, timeout: float = 12.0) -> int:
    found = {"hwnd": 0}

    @ctypes.WINFUNCTYPE(ctypes.wintypes.BOOL, ctypes.wintypes.HWND,
                        ctypes.wintypes.LPARAM)
    def callback(hwnd, _lparam):
        owner = ctypes.wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(hwnd):
            found["hwnd"] = int(hwnd)
            return False
        return True

    deadline = time.time() + timeout
    while time.time() < deadline:
        user32.EnumWindows(callback, 0)
        if found["hwnd"]:
            return found["hwnd"]
        time.sleep(0.15)
    return 0


def _print_window(hwnd: int):
    rect = ctypes.wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width = max(1, rect.right - rect.left)
    height = max(1, rect.bottom - rect.top)
    hdc = user32.GetWindowDC(hwnd)
    memdc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, width, height)
    old = gdi32.SelectObject(memdc, bmp)
    ok = user32.PrintWindow(hwnd, memdc, 2)
    bmi = BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = width
    bmi.bmiHeader.biHeight = -height
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = 0
    buffer = ctypes.create_string_buffer(width * height * 4)
    gdi32.GetDIBits(memdc, bmp, 0, height, buffer, ctypes.byref(bmi), 0)
    gdi32.SelectObject(memdc, old)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(memdc)
    user32.ReleaseDC(hwnd, hdc)
    image = Image.frombuffer(
        "RGB", (width, height), buffer, "raw", "BGRX", 0, 1
    ).convert("RGB")
    if not ok:
        raise RuntimeError(f"PrintWindow failed for hwnd={hwnd}")
    return image


def capture(hwnd: int, path: Path):
    """Capture only the candidate window, waiting for its first real frame.

    ImageGrab sees through the layered transparent window and includes the
    editor/browser behind it (and, during a soak, the soak window itself).
    PrintWindow asks the window to render its own client area into a bitmap.
    The first PrintWindow call can be all black before the first swap.
    """
    deadline = time.time() + 6.0
    image = None
    while time.time() < deadline:
        image = _print_window(hwnd)
        if sum(ImageStat.Stat(image.convert("L")).sum) > 2000:
            break
        time.sleep(0.1)
    if image is None:
        raise RuntimeError("no frame captured")
    image.save(path)
    return image


def mean_delta(a, b) -> float:
    diff = ImageChops.difference(a, b)
    hist = diff.histogram()
    total = sum(value * count for value, count in enumerate(hist[:256]))
    return total / (a.width * a.height * 3)


def head_delta(a, b) -> float:
    w, h = a.size
    crop = (int(w * 0.30), 0, int(w * 0.70), int(h * 0.35))
    return mean_delta(a.crop(crop), b.crop(crop))


def torso_energy(frames) -> float:
    if len(frames) < 2:
        return 0.0
    values = []
    for a, b in zip(frames, frames[1:]):
        w, h = a.size
        crop = (0, int(h * 0.35), w, h)
        values.append(mean_delta(a.crop(crop), b.crop(crop)))
    return sum(values) / len(values)


def send(emotion: str, intensity: float, performance: dict,
         source: str = "performance-accept") -> None:
    payload = {
        "emotion": emotion,
        "intensity": intensity,
        "source": source,
        "curve": {"attack_ms": 180, "release_ms": 420},
        "performance": performance,
    }
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.sendto(json.dumps(payload).encode("utf-8"), ("127.0.0.1", PORT))
    finally:
        sock.close()


def launch(freeze: int, suffix: str):
    OUT.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["WHALE3D_FACE"] = "open"
    env["WHALE3D_CLIP"] = "idle"
    env["WHALE3D_FREEZE"] = str(freeze)
    env["WHALE3D_MULTI_INSTANCE"] = "1"
    env["WHALE3D_EMOTION_PORT"] = str(PORT)
    env["WHALE3D_PERF_TRACE"] = "1"
    env["WHALE3D_EMOTION_TRACE"] = "1"
    env["WHALE3D_LOG"] = str(OUT / f"performance_{suffix}.log")
    log = open(OUT / f"performance_{suffix}.err.log", "w", encoding="utf-8",
               buffering=1)
    proc = subprocess.Popen(
        [str(EXE)],
        cwd=str(PERF),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=log,
    )
    hwnd = find_window_for_pid(proc.pid)
    if not hwnd:
        proc.terminate()
        log.close()
        raise RuntimeError(f"window not found for pid {proc.pid}")
    # Keep the test window away from the soak window at its default position.
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 20, 20, 0, 0,
                        SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(0.8)
    return proc, hwnd, log


def close(proc, hwnd, log) -> None:
    user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        proc.terminate()
        proc.wait(timeout=3)
    log.close()


def phase_head_tilt() -> dict:
    proc, hwnd, log = launch(freeze=1, suffix="tilt")
    try:
        neutral = capture(hwnd, OUT / "tilt_neutral.png")
        send("neutral", 0.0, {
            "breath_rate": 1.0, "breath_depth": 1.0, "sway_amp": 1.0,
            "head_tilt": 1.0, "spring_stiffness": 1.0, "spring_drag": 1.0,
        })
        time.sleep(0.6)
        tilted = capture(hwnd, OUT / "tilt_1.png")
        send("neutral", 0.0, {
            "breath_rate": 1.0, "breath_depth": 1.0, "sway_amp": 1.0,
            "head_tilt": 0.0, "spring_stiffness": 1.0, "spring_drag": 1.0,
        })
        time.sleep(0.7)
        back = capture(hwnd, OUT / "tilt_back.png")
        result = {
            "neutral_to_tilt": round(head_delta(neutral, tilted), 3),
            "tilt_to_back": round(head_delta(tilted, back), 3),
            "neutral_to_back": round(head_delta(neutral, back), 3),
        }
        print("head tilt:", result)
        return result
    finally:
        close(proc, hwnd, log)


def phase_breath() -> dict:
    proc, hwnd, log = launch(freeze=0, suffix="breath")
    try:
        send("neutral", 0.0, {
            "breath_rate": 2.0, "breath_depth": 1.6, "sway_amp": 1.6,
            "head_tilt": 0.0, "spring_stiffness": 1.0, "spring_drag": 1.0,
        })
        time.sleep(0.8)
        fast = []
        for i in range(14):
            fast.append(capture(hwnd, OUT / f"breath_fast_{i:02d}.png"))
            time.sleep(0.06)
        send("neutral", 0.0, {
            "breath_rate": 0.5, "breath_depth": 0.5, "sway_amp": 0.4,
            "head_tilt": 0.0, "spring_stiffness": 1.0, "spring_drag": 1.0,
        })
        time.sleep(0.9)
        slow = []
        for i in range(14):
            slow.append(capture(hwnd, OUT / f"breath_slow_{i:02d}.png"))
            time.sleep(0.06)
        result = {
            "fast_torso_energy": round(torso_energy(fast), 4),
            "slow_torso_energy": round(torso_energy(slow), 4),
            "ratio": round(torso_energy(fast) / max(1e-9, torso_energy(slow)), 3),
        }
        print("breath motion:", result)
        return result
    finally:
        close(proc, hwnd, log)


def main() -> int:
    if not EXE.exists():
        raise SystemExit(f"candidate not built: {EXE}")
    tilt = phase_head_tilt()
    breath = phase_breath()
    report = {"head_tilt": tilt, "breath": breath, "port": PORT}
    (OUT / "performance_accept.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved:", OUT / "performance_accept.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
