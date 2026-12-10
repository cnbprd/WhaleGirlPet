// v3.3 decouple step 4b: deterministic 2D pixel baseline.
//
// The visible-path card check (check_cards_visible.py) only proves a card was
// captured; it cannot prove two builds draw the same pixels, because the 3D
// model behind the card keeps animating and the card alpha depends on wall
// time. This harness renders one card into a hidden 420x620 framebuffer with a
// fixed update step, so old and new sprite.cpp can be compared byte for byte.
//
// Usage: test_sprite_render.exe <assetBase> <cardId> <out.ppm>

#include "sprite.h"

#include <SDL3/SDL.h>
#include <GL/gl.h>

#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#ifndef GL_FRAMEBUFFER
#define GL_FRAMEBUFFER 0x8D40
#endif
#ifndef GL_COLOR_ATTACHMENT0
#define GL_COLOR_ATTACHMENT0 0x8CE0
#endif
#ifndef GL_FRAMEBUFFER_COMPLETE
#define GL_FRAMEBUFFER_COMPLETE 0x8CD5
#endif
#ifndef GL_RGBA8
#define GL_RGBA8 0x8058
#endif
#ifndef GL_CLAMP_TO_EDGE
#define GL_CLAMP_TO_EDGE 0x812F
#endif

typedef ptrdiff_t GLsizeiptr;
typedef void (APIENTRY* PFNGLGENFRAMEBUFFERS)(GLsizei, GLuint*);
typedef void (APIENTRY* PFNGLBINDFRAMEBUFFER)(GLenum, GLuint);
typedef void (APIENTRY* PFNGLFRAMEBUFFERTEXTURE2D)(GLenum, GLenum, GLenum, GLuint, GLint);
typedef GLenum (APIENTRY* PFNGLCHECKFRAMEBUFFERSTATUS)(GLenum);
typedef void (APIENTRY* PFNGLDELETEFRAMEBUFFERS)(GLsizei, const GLuint*);

int main(int argc, char** argv) {
    if (argc < 4) {
        std::fprintf(stderr, "usage: %s <assetBase> <cardId> <out.ppm>\n", argv[0]);
        return 2;
    }
    const std::string assetBase = argv[1];
    const std::string cardId = argv[2];
    const std::string outPath = argv[3];

    const int W = 420, H = 620;

    if (!SDL_Init(SDL_INIT_VIDEO)) {
        std::fprintf(stderr, "SDL_Init failed: %s\n", SDL_GetError());
        return 3;
    }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* win = SDL_CreateWindow("sprite-baseline", W, H,
                                       SDL_WINDOW_OPENGL | SDL_WINDOW_HIDDEN);
    if (!win) {
        std::fprintf(stderr, "CreateWindow failed: %s\n", SDL_GetError());
        return 3;
    }
    SDL_GLContext ctx = SDL_GL_CreateContext(win);
    if (!ctx) {
        std::fprintf(stderr, "CreateContext failed: %s\n", SDL_GetError());
        return 3;
    }
    SDL_GL_MakeCurrent(win, ctx);

    auto genFbo = (PFNGLGENFRAMEBUFFERS)SDL_GL_GetProcAddress("glGenFramebuffers");
    auto bindFbo = (PFNGLBINDFRAMEBUFFER)SDL_GL_GetProcAddress("glBindFramebuffer");
    auto fboTex = (PFNGLFRAMEBUFFERTEXTURE2D)SDL_GL_GetProcAddress("glFramebufferTexture2D");
    auto fboStatus = (PFNGLCHECKFRAMEBUFFERSTATUS)SDL_GL_GetProcAddress("glCheckFramebufferStatus");
    auto delFbo = (PFNGLDELETEFRAMEBUFFERS)SDL_GL_GetProcAddress("glDeleteFramebuffers");
    if (!genFbo || !bindFbo || !fboTex || !fboStatus || !delFbo) {
        std::fprintf(stderr, "FBO entry points missing\n");
        return 3;
    }

    GLuint fbo = 0, color = 0;
    genFbo(1, &fbo);
    bindFbo(GL_FRAMEBUFFER, fbo);
    glGenTextures(1, &color);
    glBindTexture(GL_TEXTURE_2D, color);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, W, H, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glBindTexture(GL_TEXTURE_2D, 0);
    fboTex(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, color, 0);
    if (fboStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) {
        std::fprintf(stderr, "FBO incomplete\n");
        return 3;
    }

    glViewport(0, 0, W, H);
    glClearColor(0.0f, 0.0f, 0.0f, 0.0f);
    glClear(GL_COLOR_BUFFER_BIT);

    SpriteLayer sprite;
    if (!sprite.init(assetBase)) {
        std::fprintf(stderr, "sprite init failed: %s\n", sprite.error().c_str());
        return 4;
    }
    if (!sprite.showCard(cardId, 4000.0f)) {
        std::fprintf(stderr, "showCard failed: %s\n", cardId.c_str());
        return 5;
    }
    // Fixed step: 0.5 s is well past the 0.12 s fade-in and far from the
    // fade-out, so alpha is exactly 1.0 regardless of machine speed.
    sprite.update(0.5f);
    sprite.draw(W, H);

    std::vector<unsigned char> pixels((size_t)W * H * 4);
    glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, pixels.data());
    const GLenum err = glGetError();

    const auto& rect = sprite.lastRect();
    std::printf("card=%s rect=(%d,%d %dx%d) err=0x%x\n",
                sprite.card().c_str(), rect.x, rect.y, rect.width, rect.height,
                (unsigned)err);

    FILE* f = std::fopen(outPath.c_str(), "wb");
    if (!f) {
        std::fprintf(stderr, "cannot open %s\n", outPath.c_str());
        return 6;
    }
    std::fprintf(f, "P6\n%d %d\n255\n", W, H);
    std::vector<unsigned char> row((size_t)W * 3);
    for (int y = H - 1; y >= 0; --y) {
        const unsigned char* src = pixels.data() + (size_t)y * W * 4;
        for (int x = 0; x < W; ++x) {
            row[(size_t)x * 3 + 0] = src[(size_t)x * 4 + 0];
            row[(size_t)x * 3 + 1] = src[(size_t)x * 4 + 1];
            row[(size_t)x * 3 + 2] = src[(size_t)x * 4 + 2];
        }
        std::fwrite(row.data(), 1, row.size(), f);
    }
    std::fclose(f);

    sprite.shutdown();
    delFbo(1, &fbo);
    glDeleteTextures(1, &color);
    SDL_GL_DestroyContext(ctx);
    SDL_DestroyWindow(win);
    SDL_Quit();
    return err == GL_NO_ERROR ? 0 : 1;
}
