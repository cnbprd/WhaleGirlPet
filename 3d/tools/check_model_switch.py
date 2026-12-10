#!/usr/bin/env python3
"""End-to-end check for the in-place model switch (ShellUi settings dialog).

Drives the real UI instead of calling Model::load() directly:

  open settings -> pick 方块占位 -> Apply -> 3D window must keep the same pid,
  log an in-place load, and change what it draws -> pick the VRM back -> Apply
  -> back to the original silhouette.

The unit test (tests/test_swap_semantics.cpp) pins the library semantics; this
one proves the dialog path actually reaches them.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

from PIL import Image, ImageGrab

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_shell_commands as shell  # noqa: E402

user32 = ctypes.WinDLL("user32", use_last_error=True)

WM_COMMAND = 0x0111
WM_CLOSE = 0x0010
CB_SETCURSEL = 0x014E
BM_CLICK = 0x00F5

ID_TRAY_SETTINGS = 1003
ID_TRAY_EXIT = 1004
IDC_SET_MODEL = 2007
IDC_SET_APPLY = 2004

SETTINGS_TITLE = "鲸鱼娘 · 设置"


def find_window_by_title(pid: int, title: str, timeout: float = 10.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        for w in shell.windows_of(pid):
            if w.get("title") == title and w.get("hwnd"):
                return w
        time.sleep(0.2)
    return None


def client_image(hwnd: int) -> Image.Image:
    rect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    return ImageGrab.grab(bbox=(pt.x, pt.y, pt.x + w, pt.y + h)).convert("RGB")


def diff_ratio(a: Image.Image, b: Image.Image) -> float:
    if a.size != b.size:
        return 1.0
    pa, pb = a.load(), b.load()
    w, h = a.size
    changed = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if pa[x, y] != pb[x, y]:
                changed += 1
    return changed / float((w // 2 + 1) * (h // 2 + 1))


def log_tail(path: Path, start: int) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            f.seek(start)
            return f.read()
    except OSError:
        return ""


def wait_for_log(path: Path, start: int, needle: str, timeout: float = 25.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if needle in log_tail(path, start):
            return True
        time.sleep(0.2)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=float, default=25.0)
    args = ap.parse_args()

    exe = Path(args.exe).resolve()
    out = Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    log_path = exe.parent / "whale3d.log"
    if log_path.exists():
        log_path.unlink()

    env = dict(os.environ)
    env.pop("WHALE3D_SWITCH", None)  # default = in-place switch
    proc = subprocess.Popen([str(exe)], cwd=str(exe.parent), env=env)
    report: dict = {"exe": str(exe), "pid": proc.pid, "steps": {}}
    failures = 0

    def check(ok: bool, what: str) -> None:
        nonlocal failures
        report["steps"].setdefault("checks", []).append({"ok": bool(ok), "what": what})
        print(("ok   " if ok else "FAIL ") + what)
        if not ok:
            failures += 1

    try:
        win = shell.wait_for_window(proc.pid, "鲸鱼娘", 25)
        if not win:
            print("FAIL main window not found")
            return 1
        hwnd = win["hwnd"]
        time.sleep(4.0)
        start = log_path.stat().st_size if log_path.exists() else 0

        before = client_image(hwnd)
        before.save(out.with_name(out.stem + "-before.png"))
        region_before = shell.region_info(hwnd)
        report["steps"]["before"] = {"region": region_before, "size": list(before.size)}

        user32.PostMessageW(hwnd, WM_COMMAND, ID_TRAY_SETTINGS, 0)
        dlg = find_window_by_title(proc.pid, SETTINGS_TITLE, 10)
        check(bool(dlg), "settings window opens")
        if not dlg:
            return 1
        dlg_hwnd = dlg["hwnd"]

        combo = user32.GetDlgItem(dlg_hwnd, IDC_SET_MODEL)
        apply_btn = user32.GetDlgItem(dlg_hwnd, IDC_SET_APPLY)
        check(bool(combo) and bool(apply_btn), "model combo and Apply button exist")
        user32.SendMessageW(combo, CB_SETCURSEL, 1, 0)  # 1 = 方块占位
        user32.SendMessageW(apply_btn, BM_CLICK, 0, 0)

        ok = wait_for_log(log_path, start, "In-place model load: placeholder.glb ok=1",
                          args.timeout)
        check(ok, "Apply switches to placeholder in place (log ok=1)")
        # The settings window sits on top of the pet, so it has to go away
        # before the client-area grab and the region mean anything.
        user32.PostMessageW(dlg_hwnd, WM_CLOSE, 0, 0)
        time.sleep(1.5)
        after = client_image(hwnd)
        after.save(out.with_name(out.stem + "-placeholder.png"))
        region_after = shell.region_info(hwnd)
        ratio = diff_ratio(before, after)
        report["steps"]["to_placeholder"] = {
            "region": region_after, "diff_ratio": round(ratio, 4),
            "same_pid": proc.poll() is None,
        }
        check(ratio > 0.02, "drawn image changed after the switch")
        check(region_after != region_before, "window region follows the new silhouette")

        user32.PostMessageW(hwnd, WM_COMMAND, ID_TRAY_SETTINGS, 0)
        dlg = find_window_by_title(proc.pid, SETTINGS_TITLE, 10)
        check(bool(dlg), "settings window reopens")
        if not dlg:
            return 1
        dlg_hwnd = dlg["hwnd"]
        combo = user32.GetDlgItem(dlg_hwnd, IDC_SET_MODEL)
        apply_btn = user32.GetDlgItem(dlg_hwnd, IDC_SET_APPLY)
        mark = log_path.stat().st_size if log_path.exists() else 0
        user32.SendMessageW(combo, CB_SETCURSEL, 0, 0)  # 0 = 鲸鱼娘 v1 (VRM)
        user32.SendMessageW(apply_btn, BM_CLICK, 0, 0)
        ok = wait_for_log(log_path, mark, "In-place model load: whale_girl.vrm ok=1",
                          args.timeout)
        check(ok, "switch back to the VRM in place (log ok=1)")
        user32.PostMessageW(dlg_hwnd, WM_CLOSE, 0, 0)
        time.sleep(1.5)
        back = client_image(hwnd)
        back.save(out.with_name(out.stem + "-back.png"))
        region_back = shell.region_info(hwnd)
        ratio_back = diff_ratio(before, back)
        report["steps"]["back_to_vrm"] = {
            "region": region_back, "diff_ratio_vs_before": round(ratio_back, 4)
        }
        check(ratio_back < 0.05, "image returns to the original silhouette")
        # The idle pose is animating, so the run count moves by a few rects
        # between samples; the bounds are the stable part.
        same_bounds = (region_back or {}).get("bounds") == (region_before or {}).get("bounds")
        rects_delta = abs(int((region_back or {}).get("rects", 0)) -
                          int((region_before or {}).get("rects", 0)))
        report["steps"]["region_return"] = {"same_bounds": same_bounds, "rects_delta": rects_delta}
        check(same_bounds and rects_delta <= 10,
              "window region returns to the original bounds (rects drift <= 10)")

        text = log_tail(log_path, 0)
        report["steps"]["log_lines"] = [ln for ln in text.splitlines()
                                        if "In-place model load" in ln or
                                        "Model '" in ln]
        check(proc.poll() is None, "process never exited (no relaunch)")
        check(user32.GetWindowThreadProcessId(hwnd, None) != 0, "main window still alive")

        user32.PostMessageW(dlg_hwnd, WM_CLOSE, 0, 0)
        time.sleep(0.5)
        user32.PostMessageW(hwnd, WM_COMMAND, ID_TRAY_EXIT, 0)
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            pass
        check(proc.poll() is not None, "tray exit closes the process")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()

    report["failures"] = failures
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"result={out} failures={failures}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
