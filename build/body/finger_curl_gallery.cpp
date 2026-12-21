// v217 指管屈曲幅度选型画廊（只读 v215 wgm）：左手四指 4 链 IK，目标距骨1 = d·reach（d=1.00 直指 → 0.35 紧握），
// 沿固定掌心方向 u=(0,-0.62,+0.30)/norm；每档抓近景图并打印 Index/Little 的骨2/骨3位移与 tip 误差，评估自然微卷到握拳的可用区间。
#include <SDL3/SDL.h>
#include <GL/gl.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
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
    SDL_Window* win = SDL_CreateWindow("finger-curl-gallery", 480, 640, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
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
    const float ds[6] = {1.00f, 0.95f, 0.85f, 0.689f, 0.50f, 0.35f};
    const char* tags[6] = {"d100", "d095", "d085", "d069", "d050", "d035"};
    // 记录直指基线（d=1.00 之前先不装 IK，纯 rest）
    struct Base { float b1[3], b2[3], b3[3], reach; }; Base base[4];
    for (int f = 0; f < 4; ++f) {
        std::string n1 = std::string("J_Bip_L_") + fingers[f] + "1", n2 = std::string("J_Bip_L_") + fingers[f] + "2", n3 = std::string("J_Bip_L_") + fingers[f] + "3";
        model.jointPosition(n1.c_str(), base[f].b1[0], base[f].b1[1], base[f].b1[2]); model.jointPosition(n2.c_str(), base[f].b2[0], base[f].b2[1], base[f].b2[2]); model.jointPosition(n3.c_str(), base[f].b3[0], base[f].b3[1], base[f].b3[2]);
        base[f].reach = d3(base[f].b1, base[f].b3);
    }
    shot(tags[0]);
    const float un = std::sqrt(0.62f * 0.62f + 0.30f * 0.30f);
    for (int k = 1; k < 6; ++k) {
        for (int f = 0; f < 4; ++f) {
            std::string id = std::string("g_") + fingers[f];
            std::string n1 = std::string("J_Bip_L_") + fingers[f] + "1", n2 = std::string("J_Bip_L_") + fingers[f] + "2", n3 = std::string("J_Bip_L_") + fingers[f] + "3";
            float bx[3], by[3], bz[3]; model.jointPosition(n1.c_str(), bx[0], bx[1], bx[2]); model.jointPosition(n2.c_str(), by[0], by[1], by[2]); model.jointPosition(n3.c_str(), bz[0], bz[1], bz[2]);
            float dist = ds[k] * base[f].reach; // 目标距骨 1 = d·reach（reach 为直指基线）
            float tx = bx[0], ty = bx[1] + (-0.62f / un) * dist, tz = bx[2] + (0.30f / un) * dist;
            bool ok = model.setTwoBoneIK(id, n1, n2, n3, tx, ty, tz, 1.0f);
            if (!ok) std::printf("SET FAIL k=%d f=%s\n", k, fingers[f]);
        }
        for (int i = 0; i < 12; ++i) model.update(0.016f);
        std::printf("POSE %s ", tags[k]);
        for (int f = 0; f < 4; ++f) {
            std::string n1 = std::string("J_Bip_L_") + fingers[f] + "1", n2 = std::string("J_Bip_L_") + fingers[f] + "2", n3 = std::string("J_Bip_L_") + fingers[f] + "3";
            float a1[3], a2[3], a3[3]; model.jointPosition(n1.c_str(), a1[0], a1[1], a1[2]); model.jointPosition(n2.c_str(), a2[0], a2[1], a2[2]); model.jointPosition(n3.c_str(), a3[0], a3[1], a3[2]);
            std::printf("%s(d2=%.1f,d3=%.1f,len=%.1f) ", fingers[f], d3(a2, base[f].b2) * 1000.0f, d3(a3, base[f].b3) * 1000.0f, d3(a1, a3) * 1000.0f);
        }
        std::printf("\n"); shot(tags[k]);
    }
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit(); return 0;
}