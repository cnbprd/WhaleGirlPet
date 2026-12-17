#pragma once

// H3: one SDL host for every platform.
//
// The engine already talked to SDL for window creation (Platform) and for GL
// entry points (RenderDevice); what was missing was a single place that owns
// SDL_Init, window creation, the GL context and the frame loop. App is that
// place. The desktop product and the OpenHarmony libmain both drive App, so
// platform behaviour is not re-implemented in the shell.

#include <SDL3/SDL.h>

#include "platform.h"
#include "render_device.h"
#include "version.h"

struct WG3D_STABLE AppConfig {
    const char* title = "wg3d";
    int width = 1280;
    int height = 720;
    bool hidden = false;
};

class WG3D_STABLE App {
public:
    App() = default;
    ~App();

    App(const App&) = delete;
    App& operator=(const App&) = delete;

    // Initializes SDL video (if needed), creates the window through Platform,
    // creates and makes current a GL context, then binds RenderDevice to it.
    bool init(const AppConfig& config);
    void shutdown();

    // H9 path B: replace the GL context without recreating the SDL window.
    // Existing GL handles become invalid; the caller must rebuild every GPU
    // resource (Model::rebuildGpuAfterContextLoss) before drawing again.
    // Returns false and leaves the App without a usable context when EGL
    // cannot create a replacement; the caller must stop rendering.
    bool recreateContext();

    bool valid() const { return window_ != nullptr && device_.valid(); }

    // Drains SDL events. Returns false when the app should quit.
    bool pumpEvents();
    // Single-event variant for hosts that need touch/mouse/lifecycle events.
    // Returns false when the queue is empty.
    bool pollEvent(SDL_Event& event);
    bool running() const { return !quit_; }

    // Presents the frame. Rendering itself stays with RenderDevice.
    void present();

    SDL_Window* window() const { return window_; }
    SDL_GLContext glContext() const { return context_; }
    RenderDevice& device() { return device_; }
    int pixelWidth() const;
    int pixelHeight() const;
    NativeWindowHandle nativeWindowHandle() const;

private:
    Platform platform_;
    SDL_Window* window_ = nullptr;
    SDL_GLContext context_ = nullptr;
    RenderDevice device_;
    bool ownsSdl_ = false;
    bool quit_ = false;
};
