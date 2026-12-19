// v216 四指握拳抓帧：同一 v215 wgm，Toon 默认；shot before（自然直指）→ 左手 4 链 IK（近景）→ 双手 8 链 IK（全身 0 号机位）。
#include <SDL3/SDL.h>
#include <GL/gl.h>
#include <cmath>
#include <cstdio>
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
static float d3(const float* a, const float* b) { float dx=a[0]-b[0], dy=a[1]-b[1], dz=a[2]-b[2]; return std::sqrt(dx*dx+dy*dy+dz*dz); }

int main(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "usage: %s model.wgm outprefix\n", argv[0]); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("finger-fist-shot", 480, 640, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win); if (!ctx) { std::fprintf(stderr, "ctx\n"); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model model; if (!model.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", model.error().c_str()); return 1; }
    model.setToon(true);
    for (int i = 0; i < 60; ++i) model.update(0.016f);
    Scene scene; scene.camera().fovY = 22.0f * 3.14159265f / 180.0f;
    scene.camera().eye = {0.42f, 1.10f, 0.42f}; scene.camera().center = {0.358f, 1.036f, 0.0f};
    SceneNode& node = scene.addNode("whale", &model); scene.updateWorld();
    RenderDevice dev; if (!dev.init()) { std::fprintf(stderr, "dev init failed\n"); return 1; }
    int w = 420, h = 420; std::vector<unsigned char> px((size_t)w * h * 4); dev.viewport(0, 0, w, h);
    dev.enable(GL_DEPTH_TEST); dev.enable(GL_BLEND); dev.blendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    auto shot = [&](const char* tag) {
        scene.updateWorld(); const wg::Mat4 vp = scene.camera().viewProjection((float)w / (float)h);
        dev.clear(0.0f, 0.0f, 0.0f, 1.0f); model.submit(); model.draw(vp.m, node.worldMatrix().m); dev.finish();
        dev.readPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, px.data());
        char path[512]; std::snprintf(path, sizeof(path), "%s_%s.ppm", argv[2], tag); savePPM(path, w, h, px);
        std::printf("wrote %s glerr=%d\n", path, (int)glGetError());
    };
    const char* fingers[4] = {"Index", "Middle", "Ring", "Little"};
    auto curl = [&](const char* side, const char* f) -> int {
        std::string n1 = std::string("J_Bip_") + side + "_" + f + "1", n2 = std::string("J_Bip_") + side + "_" + f + "2", n3 = std::string("J_Bip_") + side + "_" + f + "3";
        float b1[3], b2[3], b3[3]; if (!model.jointPosition(n1.c_str(), b1[0], b1[1], b1[2]) || !model.jointPosition(n3.c_str(), b3[0], b3[1], b3[2])) return 0;
        // reach = n1->n3 的当前距离（链总长 0.82L 的直指姿态）；目标压向掌心 y-/z+ 方向、长度 0.69*reach 使两节屈曲
        float r = d3(b1, b3);
        return model.setTwoBoneIK(std::string("f_") + side + "_" + f, n1, n2, n3, b1[0], b1[1] - 0.62f * r, b1[2] + 0.30f * r, 1.0f) ? 1 : 0;
    };
    shot("before");
    int okL = 0; for (const char* f : fingers) okL += curl("L", f);
    for (int i = 0; i < 8; ++i) model.update(0.016f);
    std::printf("left4 setOk=%d/4\n", okL); shot("left4");
    int okR = 0; for (const char* f : fingers) okR += curl("R", f);
    for (int i = 0; i < 8; ++i) model.update(0.016f);
    std::printf("right4 setOk=%d/4\n", okR);
    // 全身 0 号机位（双眼高度看 0..1.7m 均值 0.88）看双手同时握拳
    scene.camera().eye = {0.0f, 1.00f, 3.35f}; scene.camera().center = {0.0f, 0.88f, 0.0f}; scene.camera().fovY = 33.0f * 3.14159265f / 180.0f;
    int W2 = 420, H2 = 620; w = W2; h = H2; px.assign((size_t)w * h * 4, 0); dev.viewport(0, 0, w, h);
    shot("full8");
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit(); return 0;
}