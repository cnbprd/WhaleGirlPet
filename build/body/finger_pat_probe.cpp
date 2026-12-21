// v247 组合手势探针：按壳层 pat/wave 逻辑抬右手（setTwoBoneIK "wave"），再叠加右手 4 指 IK 屈曲，
// 验证 5 条链可同时安装、释放后回到基线；抓 rest / arm_up / arm+finger / released 四帧。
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
static bool jp(Model& m, const std::string& n, float p[3]) { return m.jointPosition(n.c_str(), p[0], p[1], p[2]); }
int main(int argc, char** argv) {
    if (argc < 3) { std::fprintf(stderr, "usage: %s model.wgm outprefix\n", argv[0]); return 2; }
    if (!SDL_Init(SDL_INIT_VIDEO)) { std::fprintf(stderr, "SDL init\n"); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("finger-pat", 480, 600, SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) { std::fprintf(stderr, "window: %s\n", SDL_GetError()); return 1; }
    SDL_GLContext ctx = SDL_GL_CreateContext(win); if (!ctx) return 1;
    SDL_GL_MakeCurrent(win, ctx);
    Model model; if (!model.loadCookedAsset(argv[1])) { std::fprintf(stderr, "load: %s\n", model.error().c_str()); return 1; }
    model.setToon(true);
    for (int i = 0; i < 60; ++i) model.update(0.016f);
    Scene scene; scene.camera().fovY = 25.0f * 3.14159265f / 180.0f;
    scene.camera().eye = {0.0f, 1.25f, 3.0f}; scene.camera().center = {0.0f, 1.18f, 0.0f};
    SceneNode& node = scene.addNode("whale", &model); scene.updateWorld();
    RenderDevice dev; if (!dev.init()) return 1;
    int w = 480, h = 600; std::vector<unsigned char> px((size_t)w*h*4); dev.viewport(0,0,w,h);
    dev.enable(GL_DEPTH_TEST); dev.enable(GL_BLEND); dev.blendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    auto shot = [&](const char* tag) {
        scene.updateWorld(); const wg::Mat4 vp = scene.camera().viewProjection((float)w/(float)h);
        dev.clear(0,0,0,1); model.submit(); model.draw(vp.m, node.worldMatrix().m); dev.finish();
        dev.readPixels(0,0,w,h,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
        char path[512]; std::snprintf(path,sizeof(path),"%s_%s.ppm",argv[2],tag); savePPM(path,w,h,px);
        std::printf("wrote %s glerr=%d\n", path, (int)glGetError());
    };
    shot("rest");
    const char* fingers[4] = {"Index","Middle","Ring","Little"};
    struct Rec { float b1[3], b2[3], b3[3], reach; } rest[4]; float handRest[3][3];
    jp(model,"RightArm",handRest[0]); jp(model,"RightForeArm",handRest[1]); jp(model,"J_Bip_R_Hand",handRest[2]);
    for (int f=0; f<4; ++f) {
        std::string n1=std::string("J_Bip_R_")+fingers[f]+"1", n2=std::string("J_Bip_R_")+fingers[f]+"2", n3=std::string("J_Bip_R_")+fingers[f]+"3";
        jp(model,n1,rest[f].b1); jp(model,n2,rest[f].b2); jp(model,n3,rest[f].b3); rest[f].reach=d3(rest[f].b1,rest[f].b3);
    }
    float nRest[3] = {0,0,1};
    {
        float hp[3], hd[3], m1[3], i1[3], l1[3];
        jp(model,"J_Bip_R_Hand",hp); jp(model,"J_Bip_R_Middle1",m1); jp(model,"J_Bip_R_Index1",i1); jp(model,"J_Bip_R_Little1",l1);
        auto norm3=[](float v[3]){ float n=std::sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]); if(n>1e-9f){v[0]/=n;v[1]/=n;v[2]/=n;} };
        (void)hd;
        float m2[3]; jp(model,"J_Bip_R_Middle2",m2); float a[3]={m2[0]-m1[0],m2[1]-m1[1],m2[2]-m1[2]};
        float c[3]={l1[0]-i1[0],l1[1]-i1[1],l1[2]-i1[2]};
        nRest[0]=a[1]*c[2]-a[2]*c[1]; nRest[1]=a[2]*c[0]-a[0]*c[2]; nRest[2]=a[0]*c[1]-a[1]*c[0];
        norm3(nRest); if (nRest[2] < 0.0f) { nRest[0]=-nRest[0]; nRest[1]=-nRest[1]; nRest[2]=-nRest[2]; }
    }
    // 1) 按壳层 pat/wave 逻辑装右臂 IK
    float hx=0,hy=0,hz=0; { float t[3]; jp(model,"Head",t); hx=t[0]; hy=t[1]; hz=t[2]; }
    float rx=0,ry=0,rz=0; { float t[3]; jp(model,"RightArm",t); rx=t[0]; ry=t[1]; rz=t[2]; }
    float sx=0,sy=0,sz=0; { float t[3]; jp(model,"RightForeArm",t); sx=t[0]; sy=t[1]; sz=t[2]; }
    float side = (rx >= 0.0f) ? 1.0f : -1.0f;
    float reach = std::sqrt((sx-rx)*(sx-rx)+(sy-ry)*(sy-ry)+(sz-rz)*(sz-rz))*2.0f;
    float outX = std::fmin(std::fmax(reach*0.62f, 0.20f), 0.44f);
    float tx = hx + side*outX, ty = hy + 0.14f, tz = hz + 0.08f;
    bool wave = model.setTwoBoneIK("wave", "RightArm", "RightForeArm", "J_Bip_R_Hand", tx, ty, tz, 0.001f);
    model.setTwoBoneIKWeight("wave", 1.0f, 0.25f);
    for (int i = 0; i < 20; ++i) model.update(0.016f);
    shot("arm_up");
    float ar[3], am[3], ae[3]; jp(model,"RightArm",ar); jp(model,"RightForeArm",am); jp(model,"J_Bip_R_Hand",ae);
    std::printf("ARM wave=%d target=(%.3f,%.3f,%.3f) hand=(%.3f,%.3f,%.3f) handDisp=%.1fmm\n", (int)wave, tx,ty,tz, ae[0],ae[1],ae[2], d3(ae,handRest[2])*1000.0f);
    // 2) 拾取当前指骨位置后装 4 指 IK（d=0.689）
    int okc=0;
    float hp[3], m1[3], i1[3], l1[3];
    jp(model,"J_Bip_R_Hand",hp); jp(model,"J_Bip_R_Middle1",m1); jp(model,"J_Bip_R_Index1",i1); jp(model,"J_Bip_R_Little1",l1);
    auto norm3=[](float v[3]){ float n=std::sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]); if(n>1e-9f){v[0]/=n;v[1]/=n;v[2]/=n;} };
    float m2[3]; jp(model,"J_Bip_R_Middle2",m2); float a[3]={m2[0]-m1[0],m2[1]-m1[1],m2[2]-m1[2]}; float c[3]={l1[0]-i1[0],l1[1]-i1[1],l1[2]-i1[2]};
    float nc[3]={a[1]*c[2]-a[2]*c[1],a[2]*c[0]-a[0]*c[2],a[0]*c[1]-a[1]*c[0]}; norm3(nc); norm3(a);
    if (nc[0]*nRest[0]+nc[1]*nRest[1]+nc[2]*nRest[2] < 0.0f) { nc[0]=-nc[0]; nc[1]=-nc[1]; nc[2]=-nc[2]; }
    float dir[3]={0.62f*a[0]+0.30f*nc[0], 0.62f*a[1]+0.30f*nc[1], 0.62f*a[2]+0.30f*nc[2]}; norm3(dir); std::printf("HAND frame along=(%.2f,%.2f,%.2f) palm=(%.2f,%.2f,%.2f) dir=(%.2f,%.2f,%.2f)\n", a[0],a[1],a[2],nc[0],nc[1],nc[2],dir[0],dir[1],dir[2]);
    for (int f=0; f<4; ++f) {
        std::string id=std::string("pat_")+fingers[f];
        std::string n1=std::string("J_Bip_R_")+fingers[f]+"1", n2=std::string("J_Bip_R_")+fingers[f]+"2", n3=std::string("J_Bip_R_")+fingers[f]+"3";
        float bx[3]; jp(model,n1,bx);
        float dist=0.689f*rest[f].reach;
        float fx=bx[0]+dir[0]*dist, fy=bx[1]+dir[1]*dist, fz=bx[2]+dir[2]*dist;
        bool ok=model.setTwoBoneIK(id,n1,n2,n3,fx,fy,fz,0.001f);
        if (ok) { okc++; model.setTwoBoneIKWeight(id,1.0f,0.20f); }
        std::printf("FINGER %s installed=%d\n", fingers[f], (int)ok);
    }
    for (int i=0;i<20;i++) model.update(0.016f);
    std::printf("POSE arm+finger fingerChains=%d/4 ", okc);
    for (int f=0; f<4; ++f) {
        std::string n1=std::string("J_Bip_R_")+fingers[f]+"1", n2=std::string("J_Bip_R_")+fingers[f]+"2", n3=std::string("J_Bip_R_")+fingers[f]+"3";
        float a1[3],a2[3],a3[3]; jp(model,n1,a1); jp(model,n2,a2); jp(model,n3,a3);
        std::printf("%s(len=%.1f) ", fingers[f], d3(a1,a3)*1000.0f);
    }
    std::printf("\n");
    shot("arm_finger");
    // 3) 全部释放回基线
    model.setTwoBoneIKWeight("wave", 0.0f, 0.30f);
    for (int f=0; f<4; ++f) { std::string id=std::string("pat_")+fingers[f]; model.setTwoBoneIKWeight(id,0.0f,0.30f); }
    for (int i=0;i<40;i++) model.update(0.016f);
    model.clearTwoBoneIK("wave");
    for (int f=0; f<4; ++f) { std::string id=std::string("pat_")+fingers[f]; model.clearTwoBoneIK(id); }
    for (int i=0;i<10;i++) model.update(0.016f);
    float rArm[3], rHand[3], maxF=0, maxLen=0;
    jp(model,"RightArm",rArm); jp(model,"J_Bip_R_Hand",rHand);
    for (int f=0; f<4; ++f) {
        std::string n1=std::string("J_Bip_R_")+fingers[f]+"1", n3=std::string("J_Bip_R_")+fingers[f]+"3";
        float a1[3],a3[3]; jp(model,n1,a1); jp(model,n3,a3);
        maxF=std::fmax(maxF, d3(a3,rest[f].b3)*1000.0f);
        maxLen=std::fmax(maxLen, std::fabs(d3(a1,a3)-rest[f].reach)*1000.0f);
    }
    std::printf("RELEASE handErr=%.2fmm fingerTipMaxErr=%.2fmm fingerLenErr=%.2fmm\n", d3(rHand,handRest[2])*1000.0f, maxF, maxLen);
    shot("released");
    SDL_GL_DestroyContext(ctx); SDL_DestroyWindow(win); SDL_Quit(); return 0;
}





