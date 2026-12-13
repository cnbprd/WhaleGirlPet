#pragma once

// v3.3 decouple step 4: a per-context render device.
//
// Two facts force the design:
//   1. main window and the card overlay create *separate, unshared* GL
//      contexts (SDL_GL_CreateContext called twice with no share argument).
//      A process-wide device or handle cache would silently break in the
//      overlay. So a RenderDevice binds to one SDL_GLContext at init() and
//      refuses to be used from another.
//   2. opengl32 only exports the GL 1.1 entry points; everything newer has to
//      be resolved through SDL_GL_GetProcAddress. That table used to live
//      inside model.cpp and sprite.cpp, duplicated. It lives here now.
//
// Scope is deliberately "wrap, do not redesign": no command buffers, no
// deferred submission, no second backend.

#include <SDL3/SDL.h>
#include <GL/gl.h>

#include <cstddef>
#include <cstdint>

#include "wg3d/version.h"

typedef ptrdiff_t GLsizeiptr;
typedef ptrdiff_t GLintptr;
typedef char GLchar;

typedef void (APIENTRY* PFNGLGENVERTEXARRAYS)(GLsizei, GLuint*);
typedef void (APIENTRY* PFNGLBINDVERTEXARRAY)(GLuint);
typedef void (APIENTRY* PFNGLDELETEVERTEXARRAYS)(GLsizei, const GLuint*);
typedef void (APIENTRY* PFNGLGENBUFFERS)(GLsizei, GLuint*);
typedef void (APIENTRY* PFNGLBINDBUFFER)(GLenum, GLuint);
typedef void (APIENTRY* PFNGLBUFFERDATA)(GLenum, GLsizeiptr, const void*, GLenum);
typedef void (APIENTRY* PFNGLDELETEBUFFERS)(GLsizei, const GLuint*);
typedef void (APIENTRY* PFNGLVERTEXATTRIBPOINTER)(GLuint, GLint, GLenum, GLboolean, GLsizei, const void*);
typedef void (APIENTRY* PFNGLENABLEVERTEXATTRIBARRAY)(GLuint);
typedef void (APIENTRY* PFNGLDISABLEVERTEXATTRIBARRAY)(GLuint);
typedef GLuint (APIENTRY* PFNGLCREATESHADER)(GLenum);
typedef void (APIENTRY* PFNGLSHADERSOURCE)(GLuint, GLsizei, const GLchar* const*, const GLint*);
typedef void (APIENTRY* PFNGLCOMPILESHADER)(GLuint);
typedef void (APIENTRY* PFNGLGETSHADERIV)(GLuint, GLenum, GLint*);
typedef void (APIENTRY* PFNGLGETSHADERINFOLOG)(GLuint, GLsizei, GLsizei*, GLchar*);
typedef void (APIENTRY* PFNGLDELETESHADER)(GLuint);
typedef GLuint (APIENTRY* PFNGLCREATEPROGRAM)(void);
typedef void (APIENTRY* PFNGLATTACHSHADER)(GLuint, GLuint);
typedef void (APIENTRY* PFNGLLINKPROGRAM)(GLuint);
typedef void (APIENTRY* PFNGLGETPROGRAMIV)(GLuint, GLenum, GLint*);
typedef void (APIENTRY* PFNGLGETPROGRAMINFOLOG)(GLuint, GLsizei, GLsizei*, GLchar*);
typedef void (APIENTRY* PFNGLDELETEPROGRAM)(GLuint);
typedef void (APIENTRY* PFNGLUSEPROGRAM)(GLuint);
typedef GLint (APIENTRY* PFNGLGETUNIFORMLOCATION)(GLuint, const GLchar*);
typedef void (APIENTRY* PFNGLUNIFORMMATRIX4FV)(GLint, GLsizei, GLboolean, const GLfloat*);
typedef void (APIENTRY* PFNGLUNIFORM1I)(GLint, GLint);
typedef void (APIENTRY* PFNGLUNIFORM1F)(GLint, GLfloat);
typedef void (APIENTRY* PFNGLUNIFORM4F)(GLint, GLfloat, GLfloat, GLfloat, GLfloat);
typedef void (APIENTRY* PFNGLUNIFORM3F)(GLint, GLfloat, GLfloat, GLfloat);
typedef void (APIENTRY* PFNGLACTIVETEXTURE)(GLenum);
typedef void (APIENTRY* PFNGLGENERATEMIPMAP)(GLenum);
typedef void (APIENTRY* PFNGLBUFFERSUBDATA)(GLenum, GLintptr, GLsizeiptr, const void*);
typedef void (APIENTRY* PFNGLBLENDFUNCSEPARATE)(GLenum, GLenum, GLenum, GLenum);
typedef void* (APIENTRY* PFNGLMAPBUFFERRANGE)(GLenum, GLintptr, GLsizeiptr, GLbitfield);
typedef GLboolean (APIENTRY* PFNGLUNMAPBUFFER)(GLenum);
typedef void (APIENTRY* PFNGLGETBUFFERPARAMETERIV)(GLenum, GLenum, GLint*);
typedef void (APIENTRY* PFNGLVERTEXATTRIBDIVISOR)(GLuint, GLuint);
typedef void (APIENTRY* PFNGLDRAWELEMENTSINSTANCED)(GLenum, GLsizei, GLenum, const void*, GLsizei);
typedef void (APIENTRY* PFNGLDRAWARRAYSINSTANCED)(GLenum, GLint, GLsizei, GLsizei);

// Entry points that opengl32 does not export on Windows. Loaded once per
// device, i.e. once per GL context.
struct WG3D_EXPERIMENTAL GlApi {
    PFNGLGENVERTEXARRAYS genVertexArrays = nullptr;
    PFNGLBINDVERTEXARRAY bindVertexArray = nullptr;
    PFNGLDELETEVERTEXARRAYS deleteVertexArrays = nullptr;
    PFNGLGENBUFFERS genBuffers = nullptr;
    PFNGLBINDBUFFER bindBuffer = nullptr;
    PFNGLBUFFERDATA bufferData = nullptr;
    PFNGLBUFFERSUBDATA bufferSubData = nullptr;
    PFNGLDELETEBUFFERS deleteBuffers = nullptr;
    PFNGLVERTEXATTRIBPOINTER vertexAttribPointer = nullptr;
    PFNGLENABLEVERTEXATTRIBARRAY enableVertexAttribArray = nullptr;
    PFNGLDISABLEVERTEXATTRIBARRAY disableVertexAttribArray = nullptr;
    PFNGLCREATESHADER createShader = nullptr;
    PFNGLSHADERSOURCE shaderSource = nullptr;
    PFNGLCOMPILESHADER compileShader = nullptr;
    PFNGLGETSHADERIV getShaderiv = nullptr;
    PFNGLGETSHADERINFOLOG getShaderInfoLog = nullptr;
    PFNGLDELETESHADER deleteShader = nullptr;
    PFNGLCREATEPROGRAM createProgram = nullptr;
    PFNGLATTACHSHADER attachShader = nullptr;
    PFNGLLINKPROGRAM linkProgram = nullptr;
    PFNGLGETPROGRAMIV getProgramiv = nullptr;
    PFNGLGETPROGRAMINFOLOG getProgramInfoLog = nullptr;
    PFNGLDELETEPROGRAM deleteProgram = nullptr;
    PFNGLUSEPROGRAM useProgram = nullptr;
    PFNGLGETUNIFORMLOCATION getUniformLocation = nullptr;
    PFNGLUNIFORMMATRIX4FV uniformMatrix4fv = nullptr;
    PFNGLUNIFORM1I uniform1i = nullptr;
    PFNGLUNIFORM1F uniform1f = nullptr;
    PFNGLUNIFORM4F uniform4f = nullptr;
    PFNGLUNIFORM3F uniform3f = nullptr;
    PFNGLACTIVETEXTURE activeTexture = nullptr;
    PFNGLGENERATEMIPMAP generateMipmap = nullptr;
    PFNGLBLENDFUNCSEPARATE blendFuncSeparate = nullptr;
    PFNGLMAPBUFFERRANGE mapBufferRange = nullptr;
    PFNGLUNMAPBUFFER unmapBuffer = nullptr;
    PFNGLVERTEXATTRIBDIVISOR vertexAttribDivisor = nullptr;
    PFNGLDRAWELEMENTSINSTANCED drawElementsInstanced = nullptr;
    PFNGLDRAWARRAYSINSTANCED drawArraysInstanced = nullptr;
};

// Process-wide per-frame telemetry. Kept outside RenderDevice because a
// nested type with default member initializers cannot be used by an inline
// static member of its own enclosing class under C++17.
struct WG3D_EXPERIMENTAL RenderFrameStats {
    std::uint64_t drawCalls = 0;
    std::uint64_t triangles = 0;
    std::uint64_t instances = 0;
};

class WG3D_EXPERIMENTAL RenderDevice {
public:
    using FrameStats = RenderFrameStats;

    RenderDevice() = default;
    // Clone support: Model::Impl is copied by value when cloneInstance() is
    // called. The clone must share the source's GL context and entry points,
    // but it must never inherit the source's asynchronous readback PBO names:
    // those handles belong to the source and the clone never deletes them.
    RenderDevice(const RenderDevice& other)
        : ctx_(other.ctx_),
          api_(other.api_),
          maxVertexUniforms_(other.maxVertexUniforms_) {}
    // Assignment is a binding reseat, not a resource transfer. rebindGpuFrom()
    // uses it after the source rebuilt on a replacement context. The
    // destination's old readback names are abandoned, never deleted: they may
    // belong to a destroyed context, and deleting them on the new one would
    // target unrelated objects.
    RenderDevice& operator=(const RenderDevice& other) {
        if (this != &other) {
            ctx_ = other.ctx_;
            api_ = other.api_;
            maxVertexUniforms_ = other.maxVertexUniforms_;
            readbackPbo_[0] = 0;
            readbackPbo_[1] = 0;
            readbackWidth_ = 0;
            readbackHeight_ = 0;
            pendingIndex_ = -1;
            nextIndex_ = 0;
        }
        return *this;
    }

    // Binds to the GL context that is current right now. Returns false when
    // there is no current context or an entry point is missing.
    bool init();

    bool valid() const { return ctx_ != nullptr; }
    // True when the calling thread's current context is still ours. Callers
    // that draw outside this check risk submitting handles into a foreign
    // context, which fails silently on some drivers.
    bool isCurrent() const;

    SDL_GLContext context() const { return ctx_; }
    GlApi& api() { return api_; }
    const GlApi& api() const { return api_; }

    // H9 path B: drop the binding to a context that is about to be destroyed.
    // Handles in this device (readback PBOs) are abandoned, never deleted: the
    // EGL context teardown already frees them, and glDelete* on the next
    // context would target unrelated objects.
    void forgetContext();

    // --- textures (GL 1.1, no PFN needed) ---
    GLuint createTexture2D(int width, int height, const void* rgba);
    void deleteTexture(GLuint& tex);
    void bindTexture2D(GLuint tex);
    void activeTexture0();

    // --- frame / state ---
    void viewport(int x, int y, int w, int h);
    void clear(float r, float g, float b, float a);
    void enable(GLenum cap);
    void disable(GLenum cap);
    GLboolean isEnabled(GLenum cap);
    void getInteger(GLenum name, GLint* out);
    void depthMask(GLboolean on);
    void depthFunc(GLenum func);
    void blendFunc(GLenum src, GLenum dst);
    void blendFuncSeparate(GLint srcRgb, GLint dstRgb, GLint srcAlpha, GLint dstAlpha);
    void cullFace(GLenum mode);
    void activeTextureSlot(GLenum unit);
    void readBuffer(GLenum mode);
    const char* getString(GLenum name);
    void finish();

    // --- submission ---
    // Per-frame counters. They are advisory telemetry, not a second command
    // stream: increment next to the actual GL call so a fallback path counts
    // every draw it really issues.
    void resetFrameStats() { stats_ = FrameStats{}; }
    const FrameStats& frameStats() const { return stats_; }

    void drawElements(GLenum mode, GLsizei count, GLenum type, const void* indices);
    void drawArrays(GLenum mode, GLint first, GLsizei count);
    void drawElementsInstanced(GLenum mode, GLsizei count, GLenum type,
                               const void* indices, GLsizei instanceCount);
    void drawArraysInstanced(GLenum mode, GLint first, GLsizei count,
                             GLsizei instanceCount);
    void vertexAttribDivisor(GLuint index, GLuint divisor);
    void disableVertexAttribArray(GLuint index);
    void readPixels(GLint x, GLint y, GLsizei w, GLsizei h, GLenum fmt, GLenum type, void* out);
    GLenum getError();

    // --- async pixel readback (the per-frame hit mask) ---
    // Why: glReadPixels blocks until the GPU has finished the frame, and the
    // hit mask asks for 1 MB every frame just to rebuild a window region every
    // sixth frame. Two PBOs turn that stall into a one-frame-late copy.
    // Usage per frame: fetchReadback() (previous frame), then requestReadback().
    bool initReadback(int width, int height);
    void destroyReadback();
    bool readbackAvailable() const { return readbackPbo_[0] != 0; }
    void requestReadback(GLint x, GLint y, GLsizei w, GLsizei h);
    // Returns false when no finished buffer is ready (first frame after init).
    bool fetchReadback(unsigned char* out, size_t bytes);

    // --- caps ---
    int maxVertexUniformComponents();

private:
    SDL_GLContext ctx_ = nullptr;
    GlApi api_{};
    int maxVertexUniforms_ = 0;
    // The HAP creates one RenderDevice per Model plus the shell's device, all
    // on the same GL context. Frame counters are process-wide telemetry, so a
    // single static accumulator avoids every device reporting only its own
    // share and the shell reading zero.
    inline static FrameStats stats_;

    // Async readback state. `pendingIndex_` is the PBO the GPU is filling from
    // the previous request; `nextIndex_` is the one we write into this frame.
    GLuint readbackPbo_[2] = {0, 0};
    int readbackWidth_ = 0;
    int readbackHeight_ = 0;
    int pendingIndex_ = -1;
    int nextIndex_ = 0;
};
