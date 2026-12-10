// v3.3 decouple gate: in-place model switch.
//
// ShellUi can switch models two ways: relaunch the process, or call
// Model::load() in place (Model::cache_ reuses the Impl for the same path so
// the GL context, window and program survive). The in-place path is the one
// that Step 3 will touch, so this test pins it down without any UI:
//
//   load A -> render -> load B -> render -> load A -> render
//
// It asserts, for every step: load ok, gl_error clean, a rendered frame has a
// non-transparent center (no black frame), and private bytes do not climb
// across the three loads.

#include <SDL3/SDL.h>
#include <GL/gl.h>
#include <psapi.h>

#include <cstdio>
#include <cstring>
#include <string>

#include "core/math.h"
#include "model.h"

namespace {

size_t privateBytes() {
    PROCESS_MEMORY_COUNTERS_EX pmc{};
    if (!GetProcessMemoryInfo(GetCurrentProcess(),
                              reinterpret_cast<PROCESS_MEMORY_COUNTERS*>(&pmc),
                              sizeof(pmc))) {
        return 0;
    }
    return static_cast<size_t>(pmc.PrivateUsage);
}

unsigned char centerAlpha(int w, int h) {
    unsigned char px[4]{};
    glReadPixels(w / 2, h / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
    return px[3];
}

int failures = 0;

void check(bool ok, const char* what) {
    std::printf("%s %s\n", ok ? "ok  " : "FAIL", what);
    if (!ok) ++failures;
}

}  // namespace

int main(int argc, char** argv) {
    const std::string root = (argc > 1) ? argv[1] : "F:/WhaleGirlPet/3d/assets/models/";
    const std::string a = root + "whale_girl.vrm";
    const std::string b = root + "placeholder.glb";

    if (!SDL_Init(SDL_INIT_VIDEO)) {
        std::printf("FAIL SDL_Init: %s\n", SDL_GetError());
        return 1;
    }
    SDL_Window* win = SDL_CreateWindow("swap-test", 420, 620,
                                       SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) {
        std::printf("FAIL window: %s\n", SDL_GetError());
        return 1;
    }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_GLContext ctx = SDL_GL_CreateContext(win);
    if (!ctx) {
        std::printf("FAIL context: %s\n", SDL_GetError());
        return 1;
    }

    int w = 0, h = 0;
    SDL_GetWindowSizeInPixels(win, &w, &h);
    std::printf("window %dx%d\n", w, h);

    glEnable(GL_DEPTH_TEST);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);

    const float eye[3] = {0.55f, 1.15f, 4.5f};
    const float center[3] = {0.0f, 1.0f, 0.0f};
    const float up[3] = {0.0f, 1.0f, 0.0f};
    const wg::Mat4 view = wg::matLookAt(eye, center, up);
    const wg::Mat4 proj = wg::matPerspective(35.0f * 3.14159265f / 180.0f,
                                             (float)w / (float)h, 0.1f, 20.0f);
    const wg::Mat4 viewProj = wg::matMultiply(proj, view);

    Model model;
    const size_t baselinePrivate = privateBytes();
    std::printf("private at start: %.1f MB\n", (double)baselinePrivate / (1024.0 * 1024.0));

    const std::string sequence[3] = {a, b, a};
    size_t previousPrivate = baselinePrivate;
    size_t privateAfterWarm = 0;
    for (int i = 0; i < 3; ++i) {
        const Uint64 t0 = SDL_GetTicks();
        const bool ok = model.load(sequence[i]);
        const Uint64 loadMs = SDL_GetTicks() - t0;
        std::printf("\n-- switch %d: %s (ok=%d, %llu ms, tris=%d)\n",
                    i + 1, sequence[i].c_str(), ok ? 1 : 0,
                    (unsigned long long)loadMs, model.triangleCount());
        check(ok, "load returns true");
        check(model.triangleCount() > 0, "mesh has triangles");

        model.update(1.0f);
        glViewport(0, 0, w, h);
        glClearColor(0.0f, 0.0f, 0.0f, 0.0f);
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        model.draw(viewProj.m);
        const GLenum err = glGetError();
        const unsigned char alpha = centerAlpha(w, h);
        check(err == GL_NO_ERROR, "gl_error clean after draw");
        check(alpha != 0, "center pixel not transparent (no black frame)");

        const size_t priv = privateBytes();
        std::printf("private=%.1f MB (+%.1f MB vs previous switch, +%.1f MB vs start)\n",
                    (double)priv / (1024.0 * 1024.0),
                    (double)((long long)priv - (long long)previousPrivate) / (1024.0 * 1024.0),
                    (double)((long long)priv - (long long)baselinePrivate) / (1024.0 * 1024.0));

        // Switch 1 pays the one-time cost of the first model (GL buffers,
        // textures, ozz skeleton). Switch 3 returns to A and must hit
        // Model::cache_ instead of rebuilding, so it must be ~free.
        if (i == 1) privateAfterWarm = priv;
        if (i == 2) {
            const double reloadMb =
                (double)((long long)priv - (long long)privateAfterWarm) / (1024.0 * 1024.0);
            std::printf("cache-hit reload growth: %+.1f MB\n", reloadMb);
            check(reloadMb < 2.0, "cache-hit reload does not grow private bytes (<2 MB)");
            check(loadMs == 0, "cache-hit reload is immediate (0 ms)");
        }
        previousPrivate = priv;
    }

    model.shutdown();
    SDL_GL_DestroyContext(ctx);
    SDL_DestroyWindow(win);
    SDL_Quit();
    std::printf(failures == 0 ? "RESULT PASS\n" : "RESULT FAIL\n");
    return failures == 0 ? 0 : 1;
}
