#include "pet_shell.h"

#include <algorithm>
#include <cstddef>
#include <cstring>
#include <vector>

#include "platform.h"

// Moved verbatim out of the engine's platform.cpp in step 14: the code below is
// the click-through / region logic that has already been accepted by evidence
// (card=-1/model=1/received=true, drag ok). Only the owner changed.

namespace {

// The overlay is a single window per process, so the subclass target and the
// hover target can be file-static.
WNDPROC gOverlayOldProc = nullptr;
HWND gOverlayMouseTarget = nullptr;

HWND hwndOf(SDL_Window* window) {
    if (!window) return nullptr;
    SDL_PropertiesID props = SDL_GetWindowProperties(window);
    return static_cast<HWND>(
        SDL_GetPointerProperty(props, SDL_PROP_WINDOW_WIN32_HWND_POINTER, nullptr));
}

// Walk the z-order below `overlay` and find the first visible window whose
// region and hit test both accept the point. A window that reports
// HTTRANSPARENT must be skipped, otherwise the click dies in a ghost window.
HWND findWindowBelow(HWND overlay, POINT screenPoint) {
    HWND candidate = GetWindow(overlay, GW_HWNDNEXT);
    while (candidate) {
        if (candidate != overlay && IsWindowVisible(candidate) &&
            !IsIconic(candidate)) {
            POINT clientPoint = screenPoint;
            if (ScreenToClient(candidate, &clientPoint)) {
                RECT clientRect{};
                if (GetClientRect(candidate, &clientRect) &&
                    PtInRect(&clientRect, clientPoint)) {
                    HRGN region = CreateRectRgn(0, 0, 0, 0);
                    int regionType = GetWindowRgn(candidate, region);
                    const bool inRegion =
                        regionType == ERROR ||
                        (regionType != NULLREGION &&
                         PtInRegion(region, clientPoint.x, clientPoint.y));
                    DeleteObject(region);
                    if (inRegion) {
                        DWORD_PTR hit = 0;
                        const LRESULT sent = SendMessageTimeoutW(
                            candidate, WM_NCHITTEST, 0,
                            MAKELPARAM(screenPoint.x, screenPoint.y),
                            SMTO_ABORTIFHUNG, 50, &hit);
                        if (sent &&
                            hit != static_cast<DWORD_PTR>(HTTRANSPARENT) &&
                            hit != static_cast<DWORD_PTR>(HTNOWHERE)) {
                            return candidate;
                        }
                    }
                }
            }
        }
        candidate = GetWindow(candidate, GW_HWNDNEXT);
    }
    return nullptr;
}

// Re-post the mouse message in the target's client coordinates. Dragging is
// the reason the down target is remembered: button-up can land outside.
void forwardMouseToBelow(HWND overlay, UINT msg, WPARAM wParam) {
    POINT screenPoint{};
    GetCursorPos(&screenPoint);
    if (msg == WM_LBUTTONDOWN || msg == WM_RBUTTONDOWN ||
        msg == WM_MBUTTONDOWN) {
        gOverlayMouseTarget = findWindowBelow(overlay, screenPoint);
    }
    HWND target = gOverlayMouseTarget;
    if (!target) target = findWindowBelow(overlay, screenPoint);
    if (!target) return;
    POINT clientPoint = screenPoint;
    if (!ScreenToClient(target, &clientPoint)) return;
    PostMessageW(target, msg, wParam, MAKELPARAM(clientPoint.x, clientPoint.y));
    if (msg == WM_LBUTTONUP || msg == WM_RBUTTONUP || msg == WM_MBUTTONUP) {
        gOverlayMouseTarget = nullptr;
    }
}

LRESULT CALLBACK overlayInputProc(HWND hwnd, UINT msg, WPARAM wParam,
                                  LPARAM lParam) {
    switch (msg) {
    case WM_MOUSEACTIVATE:
        return MA_NOACTIVATE;
    case WM_NCHITTEST:
        // The overlay is clipped to the card, so every point inside its region
        // is a card hit.
        return HTCLIENT;
    case WM_LBUTTONDOWN:
    case WM_LBUTTONUP:
    case WM_LBUTTONDBLCLK:
    case WM_RBUTTONDOWN:
    case WM_RBUTTONUP:
    case WM_MBUTTONDOWN:
    case WM_MBUTTONUP:
        forwardMouseToBelow(hwnd, msg, wParam);
        return 0;
    default:
        break;
    }
    if (gOverlayOldProc) {
        return CallWindowProcW(gOverlayOldProc, hwnd, msg, wParam, lParam);
    }
    return DefWindowProcW(hwnd, msg, wParam, lParam);
}

}  // namespace

PetShell::~PetShell() { releaseInstance(); }

bool PetShell::claimInstance() {
    if (instanceMutex_) return true;
    SetLastError(0);
    HANDLE handle = CreateMutexW(nullptr, TRUE, L"Local\\WhaleGirlPet3D");
    if (!handle) return false;
    if (GetLastError() == ERROR_ALREADY_EXISTS) {
        CloseHandle(handle);
        return false;
    }
    instanceMutex_ = handle;
    return true;
}

void PetShell::releaseInstance() {
    if (!instanceMutex_) return;
    CloseHandle(static_cast<HANDLE>(instanceMutex_));
    instanceMutex_ = nullptr;
}

bool PetShell::attachClickThrough(SDL_Window* overlay) {
    if (!overlay) return false;
    HWND hwnd = hwndOf(overlay);
    if (!hwnd) {
        SDL_Log("Sprite overlay: HWND unavailable; clicks may not pass through");
        return false;
    }
    overlayHwnd_ = hwnd;
    LONG_PTR exStyle = GetWindowLongPtrW(hwnd, GWL_EXSTYLE);
    SetWindowLongPtrW(hwnd, GWL_EXSTYLE,
                      exStyle | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW);
    if (!gOverlayOldProc) {
        gOverlayOldProc = reinterpret_cast<WNDPROC>(
            SetWindowLongPtrW(hwnd, GWLP_WNDPROC,
                              reinterpret_cast<LONG_PTR>(overlayInputProc)));
    }
    SDL_Log("Sprite overlay: exstyle 0x%llx -> 0x%llx",
            static_cast<unsigned long long>(exStyle),
            static_cast<unsigned long long>(
                GetWindowLongPtrW(hwnd, GWL_EXSTYLE)));
    return true;
}

void PetShell::setOverlayRegion(int x, int y, int width, int height) {
    if (!overlayHwnd_) return;
    HRGN region = CreateRectRgn(x, y, x + width, y + height);
    if (!region) return;
    if (!SetWindowRgn(overlayHwnd_, region, TRUE)) {
        DeleteObject(region);
    }
}

void PetShell::setMainRegion(SDL_Window* main, const unsigned char* rgba,
                             int width, int height, int extraLeft, int extraTop,
                             int extraRight, int extraBottom) {
    HWND mainHwnd = hwndOf(main);
    if (!mainHwnd || !rgba || width <= 0 || height <= 0) return;

    // Horizontal runs per row; alpha > 16 counts as opaque.
    std::vector<RECT> runs;
    runs.reserve(1024);
    for (int y = 0; y < height; ++y) {
        const int imageY = height - 1 - y;
        int start = -1;
        for (int x = 0; x < width; ++x) {
            const bool on =
                rgba[(static_cast<size_t>(imageY) * width + x) * 4 + 3] > 16;
            if (on && start < 0) {
                start = x;
            } else if (!on && start >= 0) {
                runs.push_back(RECT{start, y, x, y + 1});
                start = -1;
            }
        }
        if (start >= 0) runs.push_back(RECT{start, y, width, y + 1});
    }
    if (extraRight > extraLeft && extraBottom > extraTop) {
        RECT extra{std::max(0, extraLeft), std::max(0, extraTop),
                   std::min(width, extraRight), std::min(height, extraBottom)};
        if (extra.right > extra.left && extra.bottom > extra.top) {
            runs.push_back(extra);
        }
    }
    if (runs.empty()) {
        // Never leave the previous shape installed on a fully transparent
        // frame, or it keeps receiving clicks.
        HRGN empty = CreateRectRgn(0, 0, 0, 0);
        if (empty) {
            if (!SetWindowRgn(mainHwnd, empty, TRUE)) DeleteObject(empty);
        }
        return;
    }

    const size_t regionSize = sizeof(RGNDATAHEADER) + runs.size() * sizeof(RECT);
    std::vector<unsigned char> buffer(regionSize);
    RGNDATA* data = reinterpret_cast<RGNDATA*>(buffer.data());
    data->rdh.dwSize = sizeof(RGNDATAHEADER);
    data->rdh.iType = RDH_RECTANGLES;
    data->rdh.nCount = static_cast<DWORD>(runs.size());
    data->rdh.nRgnSize = static_cast<DWORD>(runs.size() * sizeof(RECT));
    RECT bound = runs[0];
    for (const RECT& r : runs) {
        bound.left = std::min(bound.left, r.left);
        bound.top = std::min(bound.top, r.top);
        bound.right = std::max(bound.right, r.right);
        bound.bottom = std::max(bound.bottom, r.bottom);
    }
    data->rdh.rcBound = bound;
    std::memcpy(buffer.data() + sizeof(RGNDATAHEADER), runs.data(),
                runs.size() * sizeof(RECT));

    HRGN region = ExtCreateRegion(nullptr, static_cast<DWORD>(regionSize), data);
    if (region) {
        if (!SetWindowRgn(mainHwnd, region, TRUE)) DeleteObject(region);
    }
}

// stb_image implementation (step 26.2): kept in a TU the product always links,
// so the glTF loader can be dropped from the build list.
#define STB_IMAGE_IMPLEMENTATION
#include "third_party/stb_image.h"
