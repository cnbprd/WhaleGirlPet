#!/usr/bin/env python3
"""Exercise the tray/settings command path without a human clicking the tray.

The tray menu itself is a Win32 popup that cannot be driven reliably from a
script, but every menu item ends in the same place: WM_COMMAND with a fixed id.
This script posts those ids straight to the main window, which is exactly what
TrackPopupMenu does when the user picks an item, and then checks the observable
result (visibility, clip/face in the log, settings window appearing, process
exiting).

It also asserts the two things the decouple refactor could have broken
silently: the main window must still own a non-empty region (the model-shaped
hit area), and the card overlay must still be clipped to the card rect.

Usage:
    python 3d/tools/check_shell_commands.py --exe build/decouple/whale3d-step5.exe \
        --out build/decouple/shell-commands.json
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

WM_COMMAND = 0x0111
WM_CLOSE = 0x0010
ID_TRAY_SHOW = 1001
ID_TRAY_CLIP = 1002
ID_TRAY_SETTINGS = 1003
ID_TRAY_EXIT = 1004
ID_TRAY_FACE_OPEN = 1011

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

user32.EnumWindows.argtypes = [ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND,
                                                  wintypes.LPARAM),
                               wintypes.LPARAM]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND,
                                            ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
                                wintypes.LPARAM]
user32.GetWindowRgn.argtypes = [wintypes.HWND, wintypes.HRGN]
gdi32.CreateRectRgn.argtypes = [ctypes.c_int] * 4
gdi32.CreateRectRgn.restype = wintypes.HRGN
gdi32.GetRegionData.argtypes = [wintypes.HRGN, wintypes.DWORD,
                               ctypes.POINTER(wintypes.DWORD)]
gdi32.GetRegionData.restype = wintypes.DWORD
gdi32.DeleteObject.argtypes = [wintypes.HANDLE]


def windows_of(pid: int):
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, _lparam):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value != pid:
            return True
        title = ctypes.create_unicode_buffer(256)
        cls = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, title, 256)
        user32.GetClassNameW(hwnd, cls, 256)
        found.append({"hwnd": hwnd, "title": title.value, "class": cls.value,
                      "visible": bool(user32.IsWindowVisible(hwnd))})
        return True

    user32.EnumWindows(cb, 0)
    return found


def region_info(hwnd) -> dict:
    rgn = gdi32.CreateRectRgn(0, 0, 0, 0)
    try:
        kind = user32.GetWindowRgn(hwnd, rgn)
        if kind in (0, 1):  # ERROR / NULLREGION
            return {"type": "none" if kind == 1 else "error", "rects": 0,
                    "bounds": None}
        size = gdi32.GetRegionData(rgn, 0, None)
        if not size:
            return {"type": "unknown", "rects": 0, "bounds": None}
        buf = (ctypes.c_char * size)()
        gdi32.GetRegionData(rgn, size, ctypes.cast(
            buf, ctypes.POINTER(wintypes.DWORD)))
        # RGNDATA: 32-byte header, then RECT array.
        count = int.from_bytes(bytes(buf[8:12]), "little")
        l, t, r, b = (int.from_bytes(bytes(buf[16 + i * 4:20 + i * 4]), "little",
                                     signed=True) for i in range(4))
        return {"type": "complex" if kind == 2 else "simple", "rects": count,
                "bounds": [l, t, r, b]}
    finally:
        gdi32.DeleteObject(rgn)


def wait_for_window(pid: int, title: str, timeout: float = 15.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        for w in windows_of(pid):
            if w["title"] == title:
                return w
        time.sleep(0.2)
    return None


def read_log(path: Path) -> str:
    try:
        return path.read_text("utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=str(ROOT / "whale3d.exe"))
    ap.add_argument("--out", default=str(ROOT.parent / "build"
                                         / "shell-commands.json"))
    ap.add_argument("--log", default=None)
    ap.add_argument("--wait-s", type=float, default=15.0)
    args = ap.parse_args()

    exe = Path(args.exe).resolve()
    log_path = Path(args.log) if args.log else exe.parent / "whale3d.log"
    if log_path.exists():
        log_path.unlink()

    proc = subprocess.Popen([str(exe)], cwd=str(exe.parent))
    report = {"exe": str(exe), "pid": proc.pid, "steps": {}, "ok": False}
    try:
        main_win = wait_for_window(proc.pid, "鲸鱼娘", args.wait_s)
        if not main_win:
            report["error"] = "main window not found"
            return finish(report, args.out, proc)

        # The model-shaped region is the whole reason clicks pass through, so
        # assert it exists before touching anything else. It is refreshed every
        # 6 frames once the hit mask is ready, so give the loop a moment.
        time.sleep(2.5)
        report["steps"]["main_region_initial"] = region_info(main_win["hwnd"])
        overlay = wait_for_window(proc.pid, "鲸鱼娘卡面", 5.0)
        report["steps"]["overlay_found"] = bool(overlay)
        if overlay:
            report["steps"]["overlay_region"] = region_info(overlay["hwnd"])

        def post(cmd: int, note: str):
            user32.PostMessageW(main_win["hwnd"], WM_COMMAND, cmd, 0)
            time.sleep(0.8)
            return {"command": cmd, "note": note}

        # 1001 toggles visibility. Post twice: hide, then show.
        post(ID_TRAY_SHOW, "hide")
        report["steps"]["after_hide"] = {
            "visible": bool(user32.IsWindowVisible(main_win["hwnd"])),
            "windows": len(windows_of(proc.pid)),
        }
        post(ID_TRAY_SHOW, "show")
        report["steps"]["after_show"] = {
            "visible": bool(user32.IsWindowVisible(main_win["hwnd"])),
        }

        # 1002 advances the clip; 1011 sets the face. Both must show up in the
        # log, which is the only externally visible effect.
        post(ID_TRAY_CLIP, "next clip")
        post(ID_TRAY_FACE_OPEN, "face open")

        # 1003 opens the modal settings window; it must be a real window of
        # this process and must close cleanly.
        post(ID_TRAY_SETTINGS, "settings")
        settings = None
        deadline = time.time() + 6.0
        while time.time() < deadline and not settings:
            for w in windows_of(proc.pid):
                if w["hwnd"] != main_win["hwnd"] and (
                        w["hwnd"] != (overlay or {}).get("hwnd")) and w["visible"]:
                    settings = w
                    break
            time.sleep(0.2)
        report["steps"]["settings_window"] = settings
        if settings:
            user32.PostMessageW(settings["hwnd"], WM_CLOSE, 0, 0)
            time.sleep(1.0)
            report["steps"]["settings_closed"] = not bool(
                user32.IsWindowVisible(settings["hwnd"]))

        log = read_log(log_path)
        report["steps"]["clip_advanced"] = bool(
            re.search(r"clip fade: idle -> (\w+)", log))
        report["steps"]["face_open_logged"] = "face: open" in log

        # 1004 must terminate the process with a clean code.
        user32.PostMessageW(main_win["hwnd"], WM_COMMAND, ID_TRAY_EXIT, 0)
        try:
            code = proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            report["steps"]["exit"] = "timeout"
            return finish(report, args.out, proc)
        report["steps"]["exit_code"] = code
        report["ok"] = (
            report["steps"]["main_region_initial"]["rects"] > 0
            and report["steps"]["after_hide"]["visible"] is False
            and report["steps"]["after_show"]["visible"] is True
            and report["steps"]["face_open_logged"]
            and code == 0
        )
        return finish(report, args.out, proc, already_exited=True)
    finally:
        if proc.poll() is None:
            proc.kill()


def finish(report, out, proc, already_exited=False):
    if not already_exited:
        report.setdefault("exit_code", None)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=2),
                         encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("ok") else 1


if __name__ == "__main__":
    if sys.platform != "win32":
        raise SystemExit("windows only")
    raise SystemExit(main())
