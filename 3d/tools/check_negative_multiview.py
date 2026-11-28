#!/usr/bin/env python3
"""Capture route-A negative faces at front / ±30° camera orbit.

This is the multi-angle acceptance gate the previous single-frontal
screenshot missed. Each angle starts a fresh 3D process with
WHALE3D_CAM_YAW, so the model itself is viewed from the side rather than
just rotating the eyes.
"""
from __future__ import annotations

import ctypes
import json
import os
import socket
import subprocess
import time
from ctypes import wintypes
from pathlib import Path

from PIL import Image, ImageDraw, ImageGrab

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "negface_multiview"
EXE = ROOT / "3d" / "whale3d.exe"
PORT = 47832

user32 = ctypes.WinDLL("user32", use_last_error=True)
WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
user32.EnumWindows.restype = wintypes.BOOL
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.IsWindowVisible.argtypes = [wintypes.HWND]


def find_window(pid: int):
    found = []

    @WNDENUMPROC
    def callback(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        p = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid:
            found.append(hwnd)
        return True

    user32.EnumWindows(callback, 0)
    return found[0] if found else None


def window_rect(hwnd):
    rc = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    return pt.x, pt.y, pt.x + rc.right, pt.y + rc.bottom


def send(sock, emotion, intensity, speaking=False):
    payload = {
        "emotion": emotion,
        "intensity": intensity,
        "source": "multiview",
        "curve": {"attack_ms": 180, "release_ms": 420},
        "gaze": {"x": 0.0, "y": 0.0, "weight": 0.0},
        "lean": {"x": 0.0, "y": 0.0, "weight": 0.0},
        "speaking": speaking,
        "level": 0.8 if speaking else 0.0,
    }
    sock.sendto(json.dumps(payload).encode("utf-8"), ("127.0.0.1", PORT))


def capture_angle(angle_label: str, yaw_deg: float) -> list[tuple[str, Image.Image]]:
    env = dict(os.environ)
    env["WHALE3D_FACE"] = "open"
    env["WHALE3D_SPRING"] = "0"
    env["WHALE3D_IDLE_BREATH"] = "0"
    env["WHALE3D_FREEZE"] = "1"
    env["WHALE3D_CAM_YAW"] = str(yaw_deg)
    proc = subprocess.Popen([str(EXE), "--duration=9"], cwd=str(EXE.parent), env=env)
    try:
        hwnd = None
        for _ in range(40):
            time.sleep(0.25)
            hwnd = find_window(proc.pid)
            if hwnd:
                break
        if not hwnd:
            raise RuntimeError(f"3D window not found for {angle_label}")
        time.sleep(2.0)
        rect = window_rect(hwnd)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        shots = []
        for label, emotion, speaking in (("sad", "sad", False),
                                         ("angry", "angry", False),
                                         ("sad_speak", "sad", True),
                                         ("angry_speak", "angry", True)):
            send(sock, emotion, 0.8, speaking=speaking)
            time.sleep(1.0)
            im = ImageGrab.grab(bbox=rect)
            path = OUT / f"{label}_{angle_label}.png"
            im.save(path, optimize=True)
            shots.append((f"{label}/{angle_label}", im))
        sock.close()
        return shots
    finally:
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except Exception:
            proc.kill()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    all_shots = []
    for label, yaw in (("front", 0.0), ("left30", -30.0), ("right30", 30.0)):
        all_shots.extend(capture_angle(label, yaw))
    sheet_w, sheet_h = 300, 420
    cols, rows = 3, 4
    pad = 12
    label_h = 22
    contact = Image.new("RGB", (cols * sheet_w + pad * (cols + 1),
                                rows * (sheet_h + label_h) + pad * (rows + 1)),
                        (18, 20, 26))
    draw = ImageDraw.Draw(contact)
    for index, (label, im) in enumerate(all_shots):
        col = index % cols
        row = index // cols
        x = pad + col * (sheet_w + pad)
        y = pad + row * (sheet_h + label_h + pad)
        contact.paste(im.convert("RGB").resize((sheet_w, sheet_h)), (x, y))
        draw.text((x + 4, y + sheet_h + 4), label, fill=(220, 226, 235))
    contact.save(OUT / "contact.png", optimize=True)
    print("contact", OUT / "contact.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
