// v216 四指（左右共 8 链）手指 IK 探针（只读 v215 wgm）：对 Index/Middle/Ring/Little × L/R 各装 setTwoBoneIK(骨1/2/3)，
// 目标 = 骨1 位置 + (0, -0.62*reach, +0.30*reach)（reach = idle 姿态骨1→骨3 距离），打印每链 IK 前后骨1/2/3 位移与 TIP 误差。
#include <SDL3/SDL.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include "model.h"

static float dist3(const float* a, const float* b) { float dx=a[0]-b[0], dy=a[1]-b[1], dz=a[2]-b[2]; return std::sqrt(dx*dx+dy*dy+dz*dz); }
static bool jp(Model& m, const std::string& n, float* out) { return m.jointPosition(n.c_str(), out[0], out[1], out[2]); }

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: %s model.wgm\n", argv[0]); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("finger-chain-probe", 64, 64, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win); if (!ctx) { std::fprintf(stderr, "ctx: %s\n", SDL_GetError()); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model model; if (!model.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", model.error().c_str()); return 1; }
    for (int i = 0; i < 60; ++i) model.update(0.016f);
    const char* fingers[4] = {"Index", "Middle", "Ring", "Little"};
    struct Chain { std::string id, n1, n2, n3; float b[3][3], t[3]; float reach; bool set; };
    std::vector<Chain> cs;
    for (const char* side : {"L", "R"}) for (const char* f : fingers) {
        Chain c; c.id = std::string("f_") + side + "_" + f;
        c.n1 = std::string("J_Bip_") + side + "_" + f + "1"; c.n2 = std::string("J_Bip_") + side + "_" + f + "2"; c.n3 = std::string("J_Bip_") + side + "_" + f + "3";
        for (int k = 0; k < 3; ++k) if (!jp(model, k == 0 ? c.n1 : (k == 1 ? c.n2 : c.n3), c.b[k])) { std::fprintf(stderr, "joint missing: %s\n", c.n3.c_str()); return 1; }
        c.reach = dist3(c.b[0], c.b[2]);
        c.t[0] = c.b[0][0]; c.t[1] = c.b[0][1] - 0.62f * c.reach; c.t[2] = c.b[0][2] + 0.30f * c.reach;
        c.set = model.setTwoBoneIK(c.id, c.n1, c.n2, c.n3, c.t[0], c.t[1], c.t[2], 1.0f);
        cs.push_back(c);
    }
    for (int i = 0; i < 8; ++i) model.update(0.016f);
    int bad = 0; int setOk = 0;
    for (auto& c : cs) {
        float a[3][3]; for (int k = 0; k < 3; ++k) jp(model, k == 0 ? c.n1 : (k == 1 ? c.n2 : c.n3), a[k]);
        float d1 = dist3(a[1], c.b[1]), d2 = dist3(a[2], c.b[2]);
        float e[3] = {a[2][0] - c.t[0], a[2][1] - c.t[1], a[2][2] - c.t[2]}; float err = std::sqrt(e[0]*e[0] + e[1]*e[1] + e[2]*e[2]);
        if (c.set) ++setOk; if (!std::isfinite(d2)) ++bad;
        std::printf("CHAIN %-13s set=%d reach=%.1f mm  disp2=%.2f mm  disp3=%.2f mm  tip_err=%.2f mm\n", c.id.c_str(), (int)c.set, c.reach * 1000.0f, d1 * 1000.0f, d2 * 1000.0f, err * 1000.0f);
    }
    std::printf("SUMMARY setOk=%d/8 nonfinite=%d\n", setOk, bad);
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit(); return 0;
}