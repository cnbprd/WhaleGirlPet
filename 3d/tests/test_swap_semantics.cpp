// v3.3 decouple gate: in-place model switch semantics.
//
// test_model_swap covers the load/relink/no-black-frame/no-growth basics.
// This one pins the *semantics* that ShellUi relies on when the settings
// dialog switches a model in place (shell_ui.cpp "In-place model switch
// requested"):
//
//   1. a new path builds a fresh Impl, so face/clip state resets;
//   2. switching back to a cached path reuses that Impl, so the state the
//      model had when it was left is still there;
//   3. a failed load keeps the old model drawable and still reports why it
//      failed (the failed Impl owns the only copy of that text);
//   4. repeated cache-hit switches cost 0 ms and do not grow private bytes;
//   5. shutdown() leaves the context clean.
//
// usage: test_swap_semantics [modelDir] [optionalThirdModel]

#include <SDL3/SDL.h>
#include <GL/gl.h>
#include <psapi.h>

#include <cstdio>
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

int failures = 0;

void check(bool ok, const char* what) {
    std::printf("%s %s\n", ok ? "ok  " : "FAIL", what);
    if (!ok) ++failures;
}

double mb(size_t bytes) { return static_cast<double>(bytes) / (1024.0 * 1024.0); }

}  // namespace

int main(int argc, char** argv) {
    const std::string root = (argc > 1) ? argv[1] : "F:/WhaleGirlPet/3d/assets/models/";
    const std::string a = root + "whale_girl.vrm";
    const std::string b = root + "placeholder.glb";
    const std::string third = (argc > 2) ? argv[2] : "";

    if (!SDL_Init(SDL_INIT_VIDEO)) {
        std::printf("FAIL SDL_Init: %s\n", SDL_GetError());
        return 1;
    }
    SDL_Window* win = SDL_CreateWindow("swap-semantics", 420, 620,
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
    const size_t basePrivate = privateBytes();

    auto drawAndCheck = [&](const char* tag) {
        model.update(1.0f);
        glViewport(0, 0, w, h);
        glClearColor(0.0f, 0.0f, 0.0f, 0.0f);
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        model.draw(viewProj.m);
        unsigned char px[4]{};
        glReadPixels(w / 2, h / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
        const GLenum err = glGetError();
        std::printf("  draw[%s] center_alpha=%u gl_error=0x%x\n", tag, px[3], err);
        check(err == GL_NO_ERROR, "gl_error clean after draw");
        check(px[3] != 0, "center pixel not transparent (no black frame)");
    };

    // ---- 1. first load builds a fresh Impl -------------------------------
    check(model.load(a), "load A returns true");
    const int trisA = model.triangleCount();
    const int morphsA = model.morphTargetCount();
    std::printf("A: tris=%d morphs=%d joints=%d face=%s mode=%s clip=%s\n", trisA, morphsA,
                model.jointCount(), model.faceName(), model.faceMode(), model.clipName());
    check(trisA > 0, "A has triangles");
    // faceName() is the frame being rendered; faceMode() is the forced
    // override (-1 = auto). A fresh Impl must have no forced override.
    check(std::string(model.faceMode()) == "auto", "fresh load has faceMode=auto");
    check(model.error().empty(), "no error after a good load");
    drawAndCheck("A");

    // ---- 2. state set on A ------------------------------------------------
    check(model.setFace("smile"), "setFace(smile) accepted");
    check(std::string(model.faceName()) == "smile", "A remembers face=smile");
    drawAndCheck("A/smile");

    // ---- 3. new path = fresh state ---------------------------------------
    check(model.load(b), "load B returns true");
    const int trisB = model.triangleCount();
    std::printf("B: tris=%d morphs=%d face=%s\n", trisB, model.morphTargetCount(),
                model.faceName());
    check(trisB > 0 && trisB != trisA, "B has its own triangle count");
    check(std::string(model.faceMode()) == "auto", "B has faceMode=auto (override does not leak)");
    check(model.error().empty(), "error() empty after switching to B");
    drawAndCheck("B");

    // ---- 4. cached path returns with the state it was left in ------------
    const Uint64 t0 = SDL_GetTicks();
    check(model.load(a), "load A again returns true");
    const Uint64 backMs = SDL_GetTicks() - t0;
    std::printf("back to A: %llu ms, face=%s mode=%s\n", (unsigned long long)backMs,
                model.faceName(), model.faceMode());
    check(model.triangleCount() == trisA, "cached A keeps its triangle count");
    check(std::string(model.faceName()) == "smile",
          "cached A still has face=smile (cache keeps per-model state)");
    // SDL_GetTicks has 1 ms granularity: a zero-work call can still be charged
    // 1 ms when a tick boundary lands between the two reads. A real reload of
    // this asset costs >100 ms, so <=1 ms still separates cache hit from load;
    // the strict 0-ms budget is asserted on all 10 toggles in section 6.
    check(backMs <= 1, "cache-hit switch is immediate (<=1 ms)");
    drawAndCheck("A cached");

    // ---- 5. failed load keeps the old model and the reason ---------------
    const size_t beforeFail = privateBytes();
    check(!model.load(root + "does_not_exist.vrm"), "load of a missing file fails");
    std::printf("failed load: error=[%s] loaded=%d tris=%d private=%.1f MB (%+.1f)\n",
                model.error().c_str(), model.loaded() ? 1 : 0, model.triangleCount(),
                mb(privateBytes()), mb(privateBytes()) - mb(beforeFail));
    check(!model.error().empty(), "failed load reports a reason");
    check(model.loaded(), "failed load keeps the previous model loaded");
    check(model.triangleCount() == trisA, "failed load does not change the active model");
    drawAndCheck("A after failed load");

    // ---- 6. repeated cache-hit switching stays flat ----------------------
    const size_t beforeLoop = privateBytes();
    bool allFast = true;
    for (int i = 0; i < 10; ++i) {
        const Uint64 s = SDL_GetTicks();
        const bool okA = model.load((i % 2 == 0) ? b : a);
        const Uint64 ms = SDL_GetTicks() - s;
        if (!okA || ms != 0) allFast = false;
    }
    model.load(a);
    const size_t afterLoop = privateBytes();
    std::printf("10 cache-hit switches: private %+.1f MB, all 0 ms=%d\n",
                mb(afterLoop) - mb(beforeLoop), allFast ? 1 : 0);
    check(allFast, "10 cached switches are all immediate");
    check(mb(afterLoop) - mb(beforeLoop) < 2.0, "10 cached switches do not grow private bytes");

    // ---- 7. optional heavy third model: per-model cost -------------------
    if (!third.empty()) {
        const size_t beforeThird = privateBytes();
        const Uint64 s = SDL_GetTicks();
        const bool okThird = model.load(third);
        const Uint64 ms = SDL_GetTicks() - s;
        std::printf("third model: ok=%d %llu ms tris=%d morphs=%d private %+.1f MB\n",
                    okThird ? 1 : 0, (unsigned long long)ms, model.triangleCount(),
                    model.morphTargetCount(), mb(privateBytes()) - mb(beforeThird));
        check(okThird, "optional third model loads");
        if (okThird) drawAndCheck("third");
        check(model.load(a), "switch back to A after third model");
    }

    // ---- 8. shutdown leaves a clean context ------------------------------
    const size_t beforeShutdown = privateBytes();
    model.shutdown();
    check(!model.loaded(), "shutdown drops loaded()");
    check(model.error().empty(), "shutdown clears error()");
    const GLenum err = glGetError();
    check(err == GL_NO_ERROR, "gl_error clean after shutdown");
    std::printf("private: start=%.1f MB end=%.1f MB (shutdown freed %.1f MB)\n",
                mb(basePrivate), mb(privateBytes()), mb(beforeShutdown) - mb(privateBytes()));

    SDL_GL_DestroyContext(ctx);
    SDL_DestroyWindow(win);
    SDL_Quit();
    std::printf(failures == 0 ? "RESULT PASS\n" : "RESULT FAIL (%d)\n", failures);
    return failures == 0 ? 0 : 1;
}
