// v215 手指 IK 可驱动探针（只读）：加载 v215 wgm，对 J_Bip_L_Index1/2/3 调用 setTwoBoneIK 把指尖压向掌心方向，
// 打印 IK 前后 Index1/2/3 世界坐标（jointPosition）与位移；再对 v205 跑同一 IK 作对照（v205 指骨空挂、手不可见变化）。
#include <SDL3/SDL.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include "model.h"

static float dist3(const float* a, const float* b) { float dx=a[0]-b[0], dy=a[1]-b[1], dz=a[2]-b[2]; return std::sqrt(dx*dx+dy*dy+dz*dz); }
static bool jp(Model& m, const char* n, float* out) { return m.jointPosition(n, out[0], out[1], out[2]); }

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: %s model.wgm\n", argv[0]); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("finger-probe", 64, 64, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win);
    if (!ctx) { std::fprintf(stderr, "ctx: %s\n", SDL_GetError()); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model model;
    if (!model.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", model.error().c_str()); return 1; }
    for (int i = 0; i < 60; ++i) model.update(0.016f);
    const char* names[3] = {"J_Bip_L_Index1", "J_Bip_L_Index2", "J_Bip_L_Index3"};
    float before[3][3], after[3][3];
    for (int k = 0; k < 3; ++k) if (!jp(model, names[k], before[k])) { std::fprintf(stderr, "joint missing: %s\n", names[k]); return 1; }
    // IK 目标：从 Index1 当前位置向掌心内侧压（世界 y 向下 0.026m，z 向掌前 0.012m；总长 0.033m > 目标距 ~0.0286m => 必须屈曲）
    float tx = before[0][0], ty = before[0][1] - 0.026f, tz = before[0][2] + 0.012f;
    bool ok = model.setTwoBoneIK("fingerL", "J_Bip_L_Index1", "J_Bip_L_Index2", "J_Bip_L_Index3", tx, ty, tz, 1.0f);
    std::printf("IK set=%d target=(%.4f,%.4f,%.4f)\n", (int)ok, tx, ty, tz);
    for (int i = 0; i < 8; ++i) model.update(0.016f);
    float d[3];
    for (int k = 0; k < 3; ++k) {
        jp(model, names[k], after[k]); float dd[3] = {after[k][0]-before[k][0], after[k][1]-before[k][1], after[k][2]-before[k][2]}; d[k] = dist3(after[k], before[k]);
        std::printf("JOINT %-16s before(%.4f,%.4f,%.4f) after(%.4f,%.4f,%.4f) disp=%.2f mm\n", names[k], before[k][0], before[k][1], before[k][2], after[k][0], after[k][1], after[k][2], d[k]*1000.0f);
    }
    float terr[3] = {after[2][0]-tx, after[2][1]-ty, after[2][2]-tz};
    std::printf("TIP err=%.2f mm\n", std::sqrt(terr[0]*terr[0]+terr[1]*terr[1]+terr[2]*terr[2])*1000.0f);
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit();
    return 0;
}