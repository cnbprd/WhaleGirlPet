# -*- coding: utf-8 -*-
"""极简 Windows UI 驱动：截图 / 点击 / 粘贴 / 组合键，供真机验收用。"""
import ctypes
import ctypes.wintypes as wt
import sys
import time

from PIL import ImageGrab

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:  # noqa: BLE001
    pass


def shot(path):
    ImageGrab.grab(all_screens=True).save(path)
    print("shot", path)


def click(x, y, double=False):
    user32.SetCursorPos(int(x), int(y))
    time.sleep(0.2)
    for _ in range(2 if double else 1):
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        time.sleep(0.03)
        user32.mouse_event(0x0004, 0, 0, 0, 0)
        time.sleep(0.08)


def paste(text):
    CF_UNICODETEXT = 13
    GMEM_MOVEABLE = 0x0002
    data = (text + "\0").encode("utf-16-le")
    kernel32.GlobalAlloc.restype = ctypes.c_void_p
    kernel32.GlobalAlloc.argtypes = [wt.UINT, ctypes.c_size_t]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    user32.SetClipboardData.argtypes = [wt.UINT, ctypes.c_void_p]
    h = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
    p = kernel32.GlobalLock(h)
    ctypes.memmove(p, data, len(data))
    kernel32.GlobalUnlock(h)
    user32.OpenClipboard(0)
    user32.EmptyClipboard()
    user32.SetClipboardData(CF_UNICODETEXT, h)
    user32.CloseClipboard()
    time.sleep(0.2)
    key(0x11, down=True)   # ctrl
    key(0x56)              # v
    key(0x11, down=False)


def key(vk, down=None):
    if down is True:
        user32.keybd_event(vk, 0, 0, 0)
    elif down is False:
        user32.keybd_event(vk, 0, 0x0002, 0)
    else:
        user32.keybd_event(vk, 0, 0, 0)
        time.sleep(0.03)
        user32.keybd_event(vk, 0, 0x0002, 0)


def chord(mod, vk):
    key(mod, down=True)
    key(vk)
    key(mod, down=False)


def windows():
    rows = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        if not user32.IsWindowVisible(hwnd):
            return True
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 2)
        user32.GetWindowTextW(hwnd, buf, n + 2)
        if buf.value:
            r = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            rows.append((buf.value, r.left, r.top, r.right - r.left, r.bottom - r.top))
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    for row in rows:
        print(row)


def focus(title):
    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 2)
        user32.GetWindowTextW(hwnd, buf, n + 2)
        if buf.value == title:
            found.append(hwnd)
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    if not found:
        print("not found", title)
        return
    hwnd = found[0]
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    print("focused", title, hwnd)


def pin(title, x, y, w, h):
    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 2)
        user32.GetWindowTextW(hwnd, buf, n + 2)
        if buf.value == title:
            found.append(hwnd)
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    if not found:
        print("not found", title)
        return
    hwnd = found[0]
    HWND_TOPMOST = -1
    SWP_SHOWWINDOW = 0x0040
    user32.ShowWindow(hwnd, 5)
    user32.SetWindowPos(hwnd, HWND_TOPMOST, int(x), int(y), int(w), int(h),
                        SWP_SHOWWINDOW)
    user32.SetForegroundWindow(hwnd)
    print("pinned", title, hwnd)


def inspect(title):
    rows = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 2)
        user32.GetWindowTextW(hwnd, buf, n + 2)
        if buf.value == title:
            cls = ctypes.create_unicode_buffer(128)
            user32.GetClassNameW(hwnd, cls, 128)
            r = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            cloaked = wt.DWORD(0)
            try:
                ctypes.windll.dwmapi.DwmGetWindowAttribute(
                    hwnd, 14, ctypes.byref(cloaked), ctypes.sizeof(cloaked))
            except Exception:  # noqa: BLE001
                pass
            rows.append((hwnd, cls.value, bool(user32.IsWindowVisible(hwnd)),
                         bool(user32.IsIconic(hwnd)), cloaked.value,
                         (r.left, r.top, r.right - r.left, r.bottom - r.top)))
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    for row in rows:
        print(row)


def proc(pid):
    rows = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        p = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == int(pid):
            n = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 2)
            user32.GetWindowTextW(hwnd, buf, n + 2)
            cls = ctypes.create_unicode_buffer(128)
            user32.GetClassNameW(hwnd, cls, 128)
            r = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            cloaked = wt.DWORD(0)
            try:
                ctypes.windll.dwmapi.DwmGetWindowAttribute(
                    hwnd, 14, ctypes.byref(cloaked), ctypes.sizeof(cloaked))
            except Exception:  # noqa: BLE001
                pass
            rows.append((hwnd, buf.value, cls.value,
                         bool(user32.IsWindowVisible(hwnd)),
                         bool(user32.IsIconic(hwnd)), cloaked.value,
                         (r.left, r.top, r.right - r.left, r.bottom - r.top)))
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    for row in rows:
        print(row)


def cap(hwnd, path):
    from PIL import Image
    hwnd = int(hwnd)
    r = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    hdc = user32.GetWindowDC(hwnd)
    mem = ctypes.windll.gdi32.CreateCompatibleDC(hdc)
    bmp = ctypes.windll.gdi32.CreateCompatibleBitmap(hdc, w, h)
    ctypes.windll.gdi32.SelectObject(mem, bmp)
    ok = user32.PrintWindow(hwnd, mem, 2)
    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG),
                    ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                    ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                    ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", wt.LONG),
                    ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
                    ("biClrImportant", wt.DWORD)]
    bi = BITMAPINFOHEADER()
    bi.biSize = ctypes.sizeof(bi)
    bi.biWidth = w
    bi.biHeight = -h
    bi.biPlanes = 1
    bi.biBitCount = 32
    buf = ctypes.create_string_buffer(w * h * 4)
    ctypes.windll.gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1)
    img.convert("RGB").save(path)
    print("cap", path, w, h, "ok", ok)


def petdbl():
    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 2)
        user32.GetWindowTextW(hwnd, buf, n + 2)
        if buf.value == "鲸鱼娘桌宠" and user32.IsWindowVisible(hwnd):
            r = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            w, h = r.right - r.left, r.bottom - r.top
            if w > 300 and h > 400:
                found.append((w * h, hwnd, r))
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    if not found:
        print("pet not found")
        return
    _area, hwnd, r = max(found)
    x = r.left + (r.right - r.left) // 2
    y = r.top + int((r.bottom - r.top) * 0.55)
    print("pet", hwnd, (r.left, r.top, r.right - r.left, r.bottom - r.top), "click", x, y)
    click(x, y, double=True)


def petmsg():
    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 2)
        user32.GetWindowTextW(hwnd, buf, n + 2)
        if buf.value == "鲸鱼娘桌宠" and user32.IsWindowVisible(hwnd):
            r = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            w, h = r.right - r.left, r.bottom - r.top
            if w > 300 and h > 400:
                found.append((w * h, hwnd, r))
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    if not found:
        print("pet not found")
        return
    _area, hwnd, r = max(found)
    x = (r.right - r.left) // 2
    y = int((r.bottom - r.top) * 0.55)
    lp = (y << 16) | (x & 0xFFFF)
    WM_LBUTTONDOWN, WM_LBUTTONUP, WM_LBUTTONDBLCLK = 0x0201, 0x0202, 0x0203
    user32.PostMessageW(hwnd, WM_LBUTTONDOWN, 1, lp)
    user32.PostMessageW(hwnd, WM_LBUTTONUP, 0, lp)
    user32.PostMessageW(hwnd, WM_LBUTTONDBLCLK, 1, lp)
    user32.PostMessageW(hwnd, WM_LBUTTONUP, 0, lp)
    print("posted dblclick", hwnd, x, y)


def clickwnd(hwnd, x, y):
    hwnd, x, y = int(hwnd), int(x), int(y)
    lp = (y << 16) | (x & 0xFFFF)
    user32.PostMessageW(hwnd, 0x0200, 0, lp)
    user32.PostMessageW(hwnd, 0x0201, 1, lp)
    user32.PostMessageW(hwnd, 0x0202, 0, lp)
    print("posted click", hwnd, x, y)


def showhwnd(hwnd, x, y, w, h):
    hwnd = int(hwnd)
    HWND_TOPMOST = -1
    SWP_SHOWWINDOW = 0x0040
    user32.ShowWindow(hwnd, 9)
    user32.SetWindowPos(hwnd, HWND_TOPMOST, int(x), int(y), int(w), int(h),
                        SWP_SHOWWINDOW)
    user32.SetForegroundWindow(hwnd)
    print("shown", hwnd)


def typewnd(hwnd, text):
    hwnd = int(hwnd)
    for ch in text:
        user32.PostMessageW(hwnd, 0x0102, ord(ch), 0)  # WM_CHAR
        time.sleep(0.01)
    print("typed", len(text), "chars")


def wheelwnd(hwnd, x, y, delta):
    hwnd, x, y, delta = int(hwnd), int(x), int(y), int(delta)
    pt = wt.POINT(x, y)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    lp = (pt.y << 16) | (pt.x & 0xFFFF)
    wp = ((delta & 0xFFFF) << 16)
    for _ in range(6):
        user32.PostMessageW(hwnd, 0x020A, wp, lp)
        time.sleep(0.05)
    print("wheel", hwnd, x, y, delta)


def drag(x1, y1, x2, y2):
    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
    user32.SetCursorPos(x1, y1)
    time.sleep(0.15)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    time.sleep(0.12)
    steps = 12
    for i in range(1, steps + 1):
        user32.SetCursorPos(x1 + (x2 - x1) * i // steps, y1 + (y2 - y1) * i // steps)
        time.sleep(0.03)
    time.sleep(0.12)
    user32.mouse_event(0x0004, 0, 0, 0, 0)
    print("dragged", (x1, y1), "->", (x2, y2))


def petdrag(dx, dy):
    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

    def _cb(hwnd, _lp):
        n = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(n + 2)
        user32.GetWindowTextW(hwnd, buf, n + 2)
        if buf.value == "鲸鱼娘桌宠" and user32.IsWindowVisible(hwnd):
            r = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            if r.right - r.left > 300 and r.bottom - r.top > 400:
                found.append((hwnd, r))
        return True

    user32.EnumWindows(WNDENUMPROC(_cb), 0)
    if not found:
        print("pet not found")
        return
    hwnd, r = found[0]
    x = r.left + (r.right - r.left) // 2
    y = r.top + int((r.bottom - r.top) * 0.55)
    print("before", (r.left, r.top))
    drag(x, y, x + int(dx), y + int(dy))
    time.sleep(0.4)
    r2 = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r2))
    print("after", (r2.left, r2.top))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "shot":
        shot(sys.argv[2])
    elif cmd == "click":
        click(sys.argv[2], sys.argv[3])
    elif cmd == "dblclick":
        click(sys.argv[2], sys.argv[3], double=True)
    elif cmd == "drag":
        drag(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    elif cmd == "petdrag":
        petdrag(sys.argv[2], sys.argv[3])
    elif cmd == "paste":
        paste(sys.argv[2])
    elif cmd == "key":
        chord(int(sys.argv[2], 16), int(sys.argv[3], 16))
    elif cmd == "windows":
        windows()
    elif cmd == "focus":
        focus(sys.argv[2])
    elif cmd == "pin":
        pin(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
    elif cmd == "inspect":
        inspect(sys.argv[2])
    elif cmd == "proc":
        proc(sys.argv[2])
    elif cmd == "cap":
        cap(sys.argv[2], sys.argv[3])
    elif cmd == "petdbl":
        petdbl()
    elif cmd == "petmsg":
        petmsg()
    elif cmd == "clickwnd":
        clickwnd(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "showhwnd":
        showhwnd(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
    elif cmd == "typewnd":
        typewnd(sys.argv[2], sys.argv[3])
    elif cmd == "wheelwnd":
        wheelwnd(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
