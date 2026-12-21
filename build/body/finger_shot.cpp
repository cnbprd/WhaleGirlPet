// v215 手指 IK 抓帧：同一只左手在 setTwoBoneIK(Index1/2/3 → 掌心下方) 前后的近景，用于目视确认指管随指骨屈曲。
#include <SDL3/SDL.h>
#include <GL/gl.h>
#include <cmath>
#include <cstdio>
#include <vector>
#include <cstring>
#include "model.h"
#include "scene.h"
#include "render_device.h"

static void savePPM(const char* path, int w, int h, const std::vector<unsigned char>& px) {
    FILE* f = std::fopen(path, "wb"); if (!f) return;
    std::fprintf(f, "P6\n%d %d\n255\n", w, h);
    for (int y = h - 1; y >= 0; --y) for (int x = 0; x < w; ++x) { const unsigned char* p = &px[(size_t)(y * w + x) * 4]; std::fwrite(p, 1, 3, f); }
    std::fclose(f);
}

int main(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "usage: %s model.wgm outprefix\n", argv[0]); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("finger-shot", 420, 420, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win); if (!ctx) { std::fprintf(stderr, "ctx\n"); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model model; if (!model.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", model.error().c_str()); return 1; }
    model.setToon(true);
    for (int i = 0; i < 60; ++i) model.update(0.016f);
    Scene scene; scene.camera().eye = {0.42f, 1.10f, 0.42f}; scene.camera().center = {0.358f, 1.036f, 0.0f}; scene.camera().fovY = 22.0f * 3.14159265f / 180.0f;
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
    shot("before");
    float x, y, z; if (!model.jointPosition("J_Bip_L_Index1", x, y, z)) { std::fprintf(stderr, "joint missing\n"); return 1; }
    bool ok = model.setTwoBoneIK("fingerL", "J_Bip_L_Index1", "J_Bip_L_Index2", "J_Bip_L_Index3", x, y - 0.026f, z + 0.012f, 1.0f);
    for (int i = 0; i < 8; ++i) model.update(0.016f);
    std::printf("IK set=%d\n", (int)ok); shot("ik");
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit(); return 0;
}