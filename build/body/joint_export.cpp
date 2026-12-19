// v220 动态关节导出（只读 v218 wgm）：指定 clip 播 N 帧，逐帧导出尾+裙相关 29 个关节的模型空间世界矩阵（位置 + 三个局部轴）。
// 输出二进制：int32 nFrames, int32 nJoints, 然后每帧每关节 12 个 float (pos3, X3, Y3, Z3)。
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <fstream>
#include <SDL3/SDL.h>
#include "model.h"

static const char* JOINTS[29] = {
 "J_Bip_C_Hips","J_Bip_C_Spine","J_Bip_C_Chest","J_Bip_C_UpperChest","J_Bip_C_Neck",
 "LeftArm","RightArm",
 "J_Sec_L_SkirtBack_01","J_Sec_L_SkirtBack_end_01","J_Sec_L_SkirtBack_end_01_end",
 "J_Sec_L_SkirtFront_01","J_Sec_L_SkirtFront_end_01","J_Sec_L_SkirtFront_end_01_end",
 "J_Sec_L_SkirtSide_01","J_Sec_L_SkirtSide_end_01","J_Sec_L_SkirtSide_end_01_end",
 "J_Sec_R_SkirtBack_01","J_Sec_R_SkirtBack_end_01","J_Sec_R_SkirtBack_end_01_end",
 "J_Sec_R_SkirtFront_01","J_Sec_R_SkirtFront_end_01","J_Sec_R_SkirtFront_end_01_end",
 "J_Sec_R_SkirtSide_01","J_Sec_R_SkirtSide_end_01","J_Sec_R_SkirtSide_end_01_end",
 "Root","Tail01","Tail02","Tail03"
};
int main(int argc, char** argv) {
    if (argc < 5) { std::fprintf(stderr, "usage: %s model.wgm clip frames out.bin [skip] [names.txt]\n", argv[0]); return 2; }
    std::vector<std::string> names;
    if (argc > 6) { std::ifstream fin(argv[6]); std::string ln; while (std::getline(fin, ln)) { if (!ln.empty() && ln.back() == '\r') ln.pop_back(); if (!ln.empty()) names.push_back(ln); } }
    if (names.empty()) for (const char* s : JOINTS) names.push_back(s);
    const char* clip = argv[2]; int frames = std::atoi(argv[3]); const char* outp = argv[4]; int skip = argc > 5 ? std::atoi(argv[5]) : 0;
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("joint-export", 64, 64, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win); if (!ctx) { std::fprintf(stderr, "ctx: %s\n", SDL_GetError()); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model m; if (!m.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", m.error().c_str()); return 1; }
    if (!m.setClip(clip)) { std::fprintf(stderr, "setClip('%s') failed\n", clip); return 1; }
    for (int i = 0; i < skip; ++i) m.update(0.016f);
    FILE* f = std::fopen(outp, "wb"); if (!f) { std::perror("out"); return 1; }
    int nf = frames, nj = (int)names.size(); std::fwrite(&nf, 4, 1, f); std::fwrite(&nj, 4, 1, f);
    int fails = 0;
    for (int fr = 0; fr < frames; ++fr) {
        m.update(0.016f);
        for (int j = 0; j < nj; ++j) {
            float v[12];
            if (!m.jointPosition(names[j].c_str(), v[0], v[1], v[2])) { fails++; v[0]=v[1]=v[2]=NAN; }
            if (!m.jointAxis(names[j].c_str(), 1,0,0, v[3], v[4], v[5])) { fails++; v[3]=v[4]=v[5]=NAN; }
            if (!m.jointAxis(names[j].c_str(), 0,1,0, v[6], v[7], v[8])) { fails++; v[6]=v[7]=v[8]=NAN; }
            if (!m.jointAxis(names[j].c_str(), 0,0,1, v[9], v[10], v[11])) { fails++; v[9]=v[10]=v[11]=NAN; }
            std::fwrite(v, 4, 12, f);
        }
    }
    std::fclose(f);
    std::printf("wrote %s clip=%s frames=%d joints=%d fails=%d\n", outp, clip, nf, nj, fails);
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit();
    return fails ? 3 : 0;
}