#pragma once

// Desktop-pet window behaviour that deliberately does NOT live in the engine:
// the single-instance guard, the card overlay's click pass-through, and the
// alpha-mask window regions. These are product decisions, and the engine repo
// (WhaleGirl3DEngine) must stay reusable by non-pet applications.

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>

#include <SDL3/SDL.h>

class PetShell {
public:
    PetShell() = default;
    ~PetShell();

    PetShell(const PetShell&) = delete;
    PetShell& operator=(const PetShell&) = delete;

    // One desktop pet per user session. Headless runs skip this entirely.
    bool claimInstance();
    void releaseInstance();

    // Overlay card window: WS_EX_NOACTIVATE + WS_EX_TOOLWINDOW, plus a subclass
    // that forwards mouse messages to the first window underneath.
    bool attachClickThrough(SDL_Window* overlay);

    // Clip the overlay to the card rect so the rest of it is not a hit target.
    void setOverlayRegion(int x, int y, int width, int height);

    // Rebuild the main window region from an RGBA alpha mask. `extra*` widen
    // the region only (not the click mask) so an in-window card stays visible.
    void setMainRegion(SDL_Window* main, const unsigned char* rgba, int width,
                       int height, int extraLeft = 0, int extraTop = 0,
                       int extraRight = 0, int extraBottom = 0);

private:
    void* instanceMutex_ = nullptr;
    HWND overlayHwnd_ = nullptr;
};
