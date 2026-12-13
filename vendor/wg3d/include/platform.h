#pragma once

// Engine-side windowing: creates SDL windows with an explicit flag set and
// exposes the native handle. Nothing here knows about desktop-pet behaviour.
//
// Product-specific window tricks (single-instance guard, click-through overlay,
// alpha-mask window regions) live in the application, not in the engine — see
// WhaleGirlPet/3d/pet_shell.*.

#include <SDL3/SDL.h>

// Opaque platform-native window handle: HWND on Windows, the OHOS native window
// on OpenHarmony, the X11/Wayland surface elsewhere. Keeping it as void* is what
// lets this header compile without <windows.h> — the Windows translation units
// cast it back to HWND at the call site.
using NativeWindowHandle = void*;

struct WindowDesc {
    int width = 420;
    int height = 620;
    const char* title = "";
    bool transparent = false;
    bool borderless = false;
    bool topmost = false;
    bool noFocus = false;
    bool hidden = false;
    bool highDpi = true;
    bool utility = false;
};

class Platform {
public:
    Platform() = default;
    ~Platform() = default;

    Platform(const Platform&) = delete;
    Platform& operator=(const Platform&) = delete;

    SDL_Window* createWindow(const WindowDesc& desc);
    // The native handle behind an SDL window, or nullptr when the platform
    // backend does not expose one (e.g. an SDL build without a backend for it).
    NativeWindowHandle nativeWindowHandle(SDL_Window* window) const;
    // Park the window near the bottom-right of the usable desktop area.
    void placeBottomRight(SDL_Window* window, int marginRight, int marginBottom);
    void keepAwake(bool enabled);
};
