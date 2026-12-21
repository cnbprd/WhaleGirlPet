// v223 发布态 Toon 描边画廊（只读 v218 wgm）：使用桌宠壳 applyReleaseToon 的发布风格（2 bands/shadow .10/rim .20/faceLift .95），
// 对比 outline off / outlinePixels 1/2/3，检验 v222 引擎默认风格下的描边结论是否适用于壳层实际发布观感。
#include <SDL3/SDL.h>
#include <GL/gl.h>
#include <cstdio>
#include <cmath>
#include <vector>
#include <string>
#include "model.h"
#include "scene.h"
#include "render_device.h"
static void savePPM(const char* path, int w, int h, const std::vector<unsigned char>& px) {
    FILE* f = std::fopen(path, "wb"); if (!f) return;
    std::fprintf(f, "P6\n%d %d\n255\n", w, h);
    for (int y = h - 1; y >= 0; --y) for (int x = 0; x < w; ++x) { const unsigned char* p = &px[(size_t)(y * w + x) * 4]; std::fwrite(p, 1, 3, f); }
    std::fclose(f);
}
static ToonStyle releaseStyle() {
    ToonStyle s;
    s.bands = 2;
    s.shadowStrength = 0.10f;
    s.rimStrength = 0.20f;
    s.outlineWidth = 0.0f;
    s.outlinePixels = 0.0f;
    s.faceLift = 0.95f;
    return s;
}
int main(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "usage: %s model.wgm outprefix\n", argv[0]); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("release-toon-gallery", 480, 640, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win); if (!ctx) { std::fprintf(stderr, "ctx\n"); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model model; if (!model.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", model.error().c_str()); return 1; }
    model.setToon(true);
    for (int i = 0; i < 60; ++i) model.update(0.016f);
    Scene scene; scene.camera().fovY = 33.0f * 3.14159265f / 180.0f;
    scene.camera().eye = {0.0f, 1.00f, 3.35f}; scene.camera().center = {0.0f, 0.88f, 0.0f};
    SceneNode& node = scene.addNode("whale", &model); scene.updateWorld();
    RenderDevice dev; if (!dev.init()) { std::fprintf(stderr, "dev init failed\n"); return 1; }
    int w = 420, h = 620; std::vector<unsigned char> px((size_t)w * h * 4); dev.viewport(0, 0, w, h);
    dev.enable(GL_DEPTH_TEST); dev.enable(GL_BLEND); dev.blendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    auto shot = [&](const char* tag) {
        scene.updateWorld(); const wg::Mat4 vp = scene.camera().viewProjection((float)w / (float)h);
        dev.clear(0.0f, 0.0f, 0.0f, 1.0f); model.submit(); model.draw(vp.m, node.worldMatrix().m); dev.finish();
        dev.readPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, px.data());
        char path[512]; std::snprintf(path, sizeof(path), "%s_%s.ppm", argv[2], tag); savePPM(path, w, h, px);
        std::printf("wrote %s glerr=%d\n", path, (int)glGetError());
    };
    ToonStyle s = releaseStyle();
    std::printf("rel_none set=%d bands=%d shadow=%.2f rim=%.2f lift=%.2f ow=%.3f op=%.2f\n",
        (int)model.setToonStyle(s), s.bands, s.shadowStrength, s.rimStrength, s.faceLift, s.outlineWidth, s.outlinePixels);
    shot("none");
    for (int p = 1; p <= 3; ++p) {
        s = releaseStyle(); s.outlinePixels = (float)p;
        std::printf("rel_px%d set=%d\n", p, (int)model.setToonStyle(s));
        char tag[16]; std::snprintf(tag, sizeof(tag), "px%d", p); shot(tag);
    }
    // 对照：发布风格整体 + 默认描边 object-space 0.008
    s = releaseStyle(); s.outlineWidth = 0.008f; std::printf("rel_ow008 set=%d\n", (int)model.setToonStyle(s)); shot("ow008");
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit(); return 0;
}