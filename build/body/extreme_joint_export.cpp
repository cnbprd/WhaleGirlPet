// v224 极端外部激励关节导出（只读 v218 wgm）：在 idle/walk 基础上叠加
//   drag  : setMotionInput 强横向/纵向拖拽抖动（摆窗惯性，激励 Tail/Skirt/Hair spring）
//   sway  : setNodeRotation("Root", 绕 Z 轴 ±0.30rad 急摆）
//   both  : 两者叠加
// 输出二进制格式与 joint_export.cpp 完全一致：int32 nFrames, int32 nJoints, 每帧每关节 12 float。
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <fstream>
#include <SDL3/SDL.h>
#include "model.h"

int main(int argc, char** argv) {
    if (argc < 7) {
        std::fprintf(stderr, "usage: %s model.wgm clip mode frames out.bin names.txt [skip]\n", argv[0]);
        return 2;
    }
    const char* modelp = argv[1]; const char* clip = argv[2]; const char* mode = argv[3];
    int frames = std::atoi(argv[4]); const char* outp = argv[5]; const char* namesp = argv[6];
    int skip = argc > 7 ? std::atoi(argv[7]) : 0;
    const char* swayNode = argc > 8 ? argv[8] : "Root";
    float amp = argc > 9 ? (float)std::atof(argv[9]) : 120.0f;
    if (amp <= 0.0f) amp = 120.0f;
    bool doDrag = !std::strcmp(mode, "drag") || !std::strcmp(mode, "both");
    bool doSway = !std::strcmp(mode, "sway") || !std::strcmp(mode, "both");
    if (!doDrag && !doSway) { std::fprintf(stderr, "bad mode %s\n", mode); return 2; }
    std::vector<std::string> names;
    { std::ifstream fin(namesp); std::string ln; while (std::getline(fin, ln)) { if (!ln.empty() && ln.back() == '\r') ln.pop_back(); if (!ln.empty()) names.push_back(ln); } }
    if (names.empty()) { std::fprintf(stderr, "no names\n"); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("extreme-joint-export", 64, 64, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win); if (!ctx) { std::fprintf(stderr, "ctx: %s\n", SDL_GetError()); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model m; if (!m.loadCookedAsset(modelp)) { std::fprintf(stderr, "load: %s\n", m.error().c_str()); return 1; }
    bool forceOzz = std::getenv("V224_FORCE_OZZ") != nullptr;
    if (forceOzz) m.setAnimator("ozz");
    std::printf("usesOzz=%d forceOzz=%d\n", (int)m.usesOzz(), (int)forceOzz);
    if (!m.setClip(clip)) { std::fprintf(stderr, "setClip('%s') failed\n", clip); return 1; }
    for (int i = 0; i < skip; ++i) m.update(0.016f);
    FILE* f = std::fopen(outp, "wb"); if (!f) { std::perror("out"); return 1; }
    int nf = frames, nj = (int)names.size(); std::fwrite(&nf, 4, 1, f); std::fwrite(&nj, 4, 1, f);
    int fails = 0; int pulse = (int)(frames * 0.618f);
    float maxAng = 0.0f; int swayOk = -1;
    for (int fr = 0; fr < frames; ++fr) {
        bool on = fr < pulse;
        if (doDrag) {
            float dx = on ? amp * std::sin(6.2831853f * fr / 10.0f) : 0.0f;
            float dy = on ? (amp / 3.0f) * std::sin(6.2831853f * fr / 23.0f) : 0.0f;
            m.setMotionInput(dx, dy);
        }
        if (doSway) {
            float ang = on ? 0.30f * std::sin(6.2831853f * fr / 24.0f) : 0.30f;
            bool ok = m.setNodeRotation(swayNode, 0.0f, 0.0f, std::sin(ang * 0.5f), std::cos(ang * 0.5f));
            if (swayOk < 0) swayOk = ok ? 1 : 0;
            if (std::fabs(ang) > maxAng) maxAng = std::fabs(ang);
        }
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
    std::printf("wrote %s clip=%s mode=%s node=%s amp=%.0f frames=%d joints=%d pulse=%d swayMaxRad=%.2f swayOk=%d fails=%d\n", outp, clip, mode, swayNode, amp, nf, nj, pulse, maxAng, swayOk, fails);
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit();
    return fails ? 3 : 0;
}