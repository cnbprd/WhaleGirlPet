// v211 弹簧强输入摆幅探针（只读，不改资产）：对 v205 wgm 施加与 v64 强输入回归相同的 setMotionInput(SWINGA=60, 1.4Hz, 120 帧)，
// 打印各弹簧链 springState 角度范围与指定关节世界坐标摆幅（对 settle 后静位最大位移）。
#include <SDL3/SDL.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include "model.h"

struct JTrack { const char* name; float mn[3], mx[3], rest[3]; float maxdisp; int bad; bool ok; };
static float dist3(const float* a, const float* b) { float dx=a[0]-b[0], dy=a[1]-b[1], dz=a[2]-b[2]; return std::sqrt(dx*dx+dy*dy+dz*dz); }

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "usage: %s model.wgm\n", argv[0]); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("spring-probe", 64, 64, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win);
    if (!ctx) { std::fprintf(stderr, "ctx: %s\n", SDL_GetError()); return 1; }
    SDL_GL_MakeCurrent(win, ctx);
    Model model;
    if (!model.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", model.error().c_str()); return 1; }
    std::printf("PROBE springCount=%d joints=%d tris=%d\n", model.springCount(), model.jointCount(), model.triangleCount());
    int settle = std::getenv("SETTLE") ? std::atoi(std::getenv("SETTLE")) : 60;
    for (int i = 0; i < settle; ++i) model.update(0.016f);
    float sa = std::getenv("SWINGA") ? (float)std::atof(std::getenv("SWINGA")) : 60.0f;
    float fz = std::getenv("SWINGF") ? (float)std::atof(std::getenv("SWINGF")) : 1.4f;
    int N = std::getenv("SWINGN") ? std::atoi(std::getenv("SWINGN")) : 120;
    const char* names[] = {"J_Sec_L_ShoulderRuffle_03","J_Sec_R_ShoulderRuffle_03","J_Sec_L_BowTail_01","J_Sec_L_BowTail_02","J_Sec_L_BowTail_03",
        "J_Sec_R_BowTail_03","J_Sec_L_BowLoop_04","J_Sec_L_CohnLoop_04","J_Sec_L_CollRibbon_03","J_Sec_L_CollarRibbon_03","J_Sec_R_CollarRibbon_03",
        "J_Sec_L_CuffFrill_03","J_Sec_R_CuffFrill_03","J_Sec_L_Sleeve_04","J_Sec_R_Sleeve_04","Tail01","Tail02","Tail03"};
    std::vector<JTrack> tr;
    for (const char* n : names) {
        JTrack t; std::memset(&t, 0, sizeof(t)); t.name = n;
        float x,y,z; if (model.jointPosition(n, x, y, z)) { t.ok = true; t.rest[0]=x; t.rest[1]=y; t.rest[2]=z; for(int k=0;k<3;++k){t.mn[k]=t.mx[k]=t.rest[k];} }
        tr.push_back(t);
    }
    std::vector<int> chains; { const char* cs = std::getenv("SPRINGS") ? std::getenv("SPRINGS") : "2,3,4,5,6,8,9,10,11,12,13,35"; const char* p = cs; while (*p) { chains.push_back(std::atoi(p)); while (*p && *p != ',') ++p; if (*p==',') ++p; } }
    struct SStat { int idx; float axmn, axmx, azmn, azmx, vmax; bool ok; };
    std::vector<SStat> ss;
    for (int c : chains) { SStat s; s.idx=c; s.axmn=s.azmn=1e9f; s.axmx=s.azmx=-1e9f; s.vmax=0; float ax,az,vx,vz; s.ok = model.springState(c, ax, az, vx, vz); ss.push_back(s); }
    for (int i = 0; i < N; ++i) {
        float th = 6.2831853f * fz * i * 0.016f;
        model.setMotionInput(sa * std::sin(th), sa * 0.22f);
        model.update(0.016f);
        for (size_t k = 0; k < tr.size(); ++k) {
            float x,y,z; if (!model.jointPosition(tr[k].name, x, y, z)) continue;
            float v[3] = {x,y,z};
            if (!std::isfinite(x)||!std::isfinite(y)||!std::isfinite(z)) { tr[k].bad++; continue; }
            for (int a=0;a<3;++a){ if(v[a]<tr[k].mn[a]) tr[k].mn[a]=v[a]; if(v[a]>tr[k].mx[a]) tr[k].mx[a]=v[a]; }
            float dd = dist3(v, tr[k].rest); if (dd > tr[k].maxdisp) tr[k].maxdisp = dd;
        }
        for (size_t k = 0; k < ss.size(); ++k) {
            float ax,az,vx,vz; if (!model.springState(ss[k].idx, ax, az, vx, vz)) continue;
            if (ax<ss[k].axmn) ss[k].axmn=ax; if (ax>ss[k].axmx) ss[k].axmx=ax;
            if (az<ss[k].azmn) ss[k].azmn=az; if (az>ss[k].azmx) ss[k].azmx=az;
            float sp = std::sqrt(vx*vx+vz*vz); if (sp>ss[k].vmax) ss[k].vmax=sp;
        }
    }
    for (size_t k = 0; k < ss.size(); ++k) if (ss[k].ok)
        std::printf("CHAIN %2d ax[%+.4f,%+.4f] az[%+.4f,%+.4f] |v|max=%.3f\n", ss[k].idx, ss[k].axmn, ss[k].axmx, ss[k].azmn, ss[k].azmx, ss[k].vmax);
    for (size_t k = 0; k < tr.size(); ++k) if (tr[k].ok)
        std::printf("JOINT %-28s maxdisp=%6.1f mm range x[%+.3f,%+.3f] y[%+.3f,%+.3f] z[%+.3f,%+.3f] bad=%d\n",
            tr[k].name, tr[k].maxdisp*1000.0f, tr[k].mn[0], tr[k].mx[0], tr[k].mn[1], tr[k].mx[1], tr[k].mn[2], tr[k].mx[2], tr[k].bad);
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit();
    return 0;
}