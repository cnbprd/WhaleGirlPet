#include "model.h"

#define STB_IMAGE_IMPLEMENTATION
#include "third_party/stb_image.h"
#include "third_party/json.hpp"

#include <SDL3/SDL.h>
#include <GL/gl.h>

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <iterator>
#include <limits>
#include <memory>
#include <string>
#include <vector>

#ifdef WHALE3D_USE_OZZ
#include <ozz/animation/offline/animation_builder.h>
#include <ozz/animation/offline/raw_animation.h>
#include <ozz/animation/offline/raw_skeleton.h>
#include <ozz/animation/offline/skeleton_builder.h>
#include <ozz/animation/runtime/animation.h>
#include <ozz/animation/runtime/local_to_model_job.h>
#include <ozz/animation/runtime/sampling_job.h>
#include <ozz/animation/runtime/skeleton.h>
#include <ozz/base/containers/vector.h>
#include <ozz/base/maths/soa_quaternion.h>
#include <ozz/base/maths/soa_transform.h>
#include <ozz/base/maths/simd_math.h>
#include <ozz/base/memory/unique_ptr.h>
#include <ozz/base/span.h>
#endif

#ifndef GL_ARRAY_BUFFER
#define GL_ARRAY_BUFFER 0x8892
#endif
#ifndef GL_ELEMENT_ARRAY_BUFFER
#define GL_ELEMENT_ARRAY_BUFFER 0x8893
#endif
#ifndef GL_STATIC_DRAW
#define GL_STATIC_DRAW 0x88E4
#endif
#ifndef GL_VERTEX_SHADER
#define GL_VERTEX_SHADER 0x8B31
#endif
#ifndef GL_FRAGMENT_SHADER
#define GL_FRAGMENT_SHADER 0x8B30
#endif
#ifndef GL_COMPILE_STATUS
#define GL_COMPILE_STATUS 0x8B81
#endif
#ifndef GL_LINK_STATUS
#define GL_LINK_STATUS 0x8B82
#endif
#ifndef GL_INFO_LOG_LENGTH
#define GL_INFO_LOG_LENGTH 0x8B84
#endif
#ifndef GL_CLAMP_TO_EDGE
#define GL_CLAMP_TO_EDGE 0x812F
#endif
#ifndef GL_TEXTURE0
#define GL_TEXTURE0 0x84C0
#endif
#ifndef GL_TEXTURE1
#define GL_TEXTURE1 0x84C1
#endif
#ifndef GL_DYNAMIC_DRAW
#define GL_DYNAMIC_DRAW 0x88E8
#endif
#ifndef GL_MAX_VERTEX_UNIFORM_COMPONENTS
#define GL_MAX_VERTEX_UNIFORM_COMPONENTS 0x8B4A
#endif

// ---- minimal GL entry points not exported by opengl32 1.1 ----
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

struct GL {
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

    template <typename T>
    bool loadOne(T& fn, const char* name) {
        fn = reinterpret_cast<T>(SDL_GL_GetProcAddress(name));
        if (!fn) {
            SDL_Log("Missing GL entry point: %s", name);
            return false;
        }
        return true;
    }

    bool load() {
        return loadOne(genVertexArrays, "glGenVertexArrays")
            && loadOne(bindVertexArray, "glBindVertexArray")
            && loadOne(deleteVertexArrays, "glDeleteVertexArrays")
            && loadOne(genBuffers, "glGenBuffers")
            && loadOne(bindBuffer, "glBindBuffer")
            && loadOne(bufferData, "glBufferData")
            && loadOne(bufferSubData, "glBufferSubData")
            && loadOne(deleteBuffers, "glDeleteBuffers")
            && loadOne(vertexAttribPointer, "glVertexAttribPointer")
            && loadOne(enableVertexAttribArray, "glEnableVertexAttribArray")
            && loadOne(createShader, "glCreateShader")
            && loadOne(shaderSource, "glShaderSource")
            && loadOne(compileShader, "glCompileShader")
            && loadOne(getShaderiv, "glGetShaderiv")
            && loadOne(getShaderInfoLog, "glGetShaderInfoLog")
            && loadOne(deleteShader, "glDeleteShader")
            && loadOne(createProgram, "glCreateProgram")
            && loadOne(attachShader, "glAttachShader")
            && loadOne(linkProgram, "glLinkProgram")
            && loadOne(getProgramiv, "glGetProgramiv")
            && loadOne(getProgramInfoLog, "glGetProgramInfoLog")
            && loadOne(deleteProgram, "glDeleteProgram")
            && loadOne(useProgram, "glUseProgram")
            && loadOne(getUniformLocation, "glGetUniformLocation")
            && loadOne(uniformMatrix4fv, "glUniformMatrix4fv")
            && loadOne(uniform1i, "glUniform1i")
            && loadOne(uniform1f, "glUniform1f")
            && loadOne(uniform4f, "glUniform4f")
            && loadOne(uniform3f, "glUniform3f")
            && loadOne(activeTexture, "glActiveTexture")
            && loadOne(generateMipmap, "glGenerateMipmap");
    }
};

// ---- column-major math ----
struct Mat4 {
    GLfloat m[16];
};

static Mat4 matIdentity() {
    Mat4 r{};
    r.m[0] = r.m[5] = r.m[10] = r.m[15] = 1.0f;
    return r;
}

static Mat4 matMultiply(const Mat4& a, const Mat4& b) {
    Mat4 r{};
    for (int c = 0; c < 4; ++c) {
        for (int row = 0; row < 4; ++row) {
            float v = 0.0f;
            for (int k = 0; k < 4; ++k) {
                v += a.m[k * 4 + row] * b.m[c * 4 + k];
            }
            r.m[c * 4 + row] = v;
        }
    }
    return r;
}

static Mat4 matFromArray(const float* src) {
    Mat4 r{};
    std::memcpy(r.m, src, sizeof(r.m));
    return r;
}

static Mat4 matTranslate(float x, float y, float z) {
    Mat4 r = matIdentity();
    r.m[12] = x;
    r.m[13] = y;
    r.m[14] = z;
    return r;
}

static Mat4 matScale(float x, float y, float z) {
    Mat4 r = matIdentity();
    r.m[0] = x;
    r.m[5] = y;
    r.m[10] = z;
    return r;
}

static Mat4 matRotateY(float radians) {
    Mat4 r = matIdentity();
    const float c = std::cos(radians);
    const float s = std::sin(radians);
    r.m[0] = c;
    r.m[2] = -s;
    r.m[8] = s;
    r.m[10] = c;
    return r;
}

static Mat4 matFromQuat(float x, float y, float z, float w) {
    Mat4 r = matIdentity();
    float xx = x * x, yy = y * y, zz = z * z;
    float xy = x * y, xz = x * z, yz = y * z;
    float wx = w * x, wy = w * y, wz = w * z;
    r.m[0] = 1.0f - 2.0f * (yy + zz);
    r.m[1] = 2.0f * (xy + wz);
    r.m[2] = 2.0f * (xz - wy);
    r.m[4] = 2.0f * (xy - wz);
    r.m[5] = 1.0f - 2.0f * (xx + zz);
    r.m[6] = 2.0f * (yz + wx);
    r.m[8] = 2.0f * (xz + wy);
    r.m[9] = 2.0f * (yz - wx);
    r.m[10] = 1.0f - 2.0f * (xx + yy);
    return r;
}

struct Quat {
    float x, y, z, w;
};

static Quat quatNormalize(Quat q) {
    float len = std::sqrt(q.x * q.x + q.y * q.y + q.z * q.z + q.w * q.w);
    if (len < 1e-8f) return {0.0f, 0.0f, 0.0f, 1.0f};
    return {q.x / len, q.y / len, q.z / len, q.w / len};
}

static Quat quatSlerp(Quat a, Quat b, float t) {
    a = quatNormalize(a);
    b = quatNormalize(b);
    float dot = a.x * b.x + a.y * b.y + a.z * b.z + a.w * b.w;
    if (dot < 0.0f) {
        b.x = -b.x;
        b.y = -b.y;
        b.z = -b.z;
        b.w = -b.w;
        dot = -dot;
    }
    if (dot > 0.9995f) {
        return quatNormalize({a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t,
                              a.z + (b.z - a.z) * t, a.w + (b.w - a.w) * t});
    }
    float theta0 = std::acos(std::min(1.0f, std::max(-1.0f, dot)));
    float theta = theta0 * t;
    float sinTheta = std::sin(theta);
    float sinTheta0 = std::sin(theta0);
    float s0 = std::cos(theta) - dot * sinTheta / sinTheta0;
    float s1 = sinTheta / sinTheta0;
    return {a.x * s0 + b.x * s1, a.y * s0 + b.y * s1,
            a.z * s0 + b.z * s1, a.w * s0 + b.w * s1};
}

// ---- glTF structures ----
struct BufferView {
    size_t byteOffset = 0;
    size_t byteLength = 0;
    size_t byteStride = 0;
};

struct Accessor {
    int bufferView = -1;
    size_t byteOffset = 0;
    int componentType = 0;
    int count = 0;
    std::string type;
    bool normalized = false;

    int components() const {
        if (type == "SCALAR") return 1;
        if (type == "VEC2") return 2;
        if (type == "VEC3") return 3;
        if (type == "VEC4") return 4;
        if (type == "MAT2") return 4;
        if (type == "MAT3") return 9;
        if (type == "MAT4") return 16;
        return 0;
    }

    int componentSize() const {
        switch (componentType) {
            case 5120: case 5121: return 1;
            case 5122: case 5123: return 2;
            case 5125: case 5126: return 4;
            default: return 0;
        }
    }
};

struct Vertex {
    float px, py, pz;
    float nx, ny, nz;
    float u, v;
    float r, g, b, a;
    unsigned char j0, j1, j2, j3;
    float w0, w1, w2, w3;
};

struct MorphTarget {
    // 0=sorrow, 1=angry, 2=joy, 3=mouth-open (VRM A / jawOpen proxy).
    int semantic = -1;
    std::vector<float> delta;  // per-vertex xyz, count * 3
};

struct Primitive {
    GLuint vao = 0;
    GLuint vbo = 0;
    GLuint ebo = 0;
    GLuint morphVbo = 0;
    GLsizei indexCount = 0;
    GLenum indexType = GL_UNSIGNED_SHORT;
    bool useElements = true;
    int material = -1;
    std::vector<float> morphBase;       // count * 3
    std::vector<float> morphScratch;    // count * 3, reused per frame
    std::vector<MorphTarget> morphTargets;
};

struct Mesh {
    std::vector<Primitive> primitives;
};

struct Node {
    std::string name;
    int parent = -1;
    std::vector<int> children;
    int mesh = -1;
    int skin = -1;
    bool hasMatrix = false;

    float baseT[3] = {0, 0, 0};
    float baseR[4] = {0, 0, 0, 1};
    float baseS[3] = {1, 1, 1};

    float t[3] = {0, 0, 0};
    float r[4] = {0, 0, 0, 1};
    float s[3] = {1, 1, 1};

    Mat4 baseLocal = matIdentity();
    Mat4 local = matIdentity();
    Mat4 global = matIdentity();

    void resetLocal() {
        t[0] = baseT[0]; t[1] = baseT[1]; t[2] = baseT[2];
        r[0] = baseR[0]; r[1] = baseR[1]; r[2] = baseR[2]; r[3] = baseR[3];
        s[0] = baseS[0]; s[1] = baseS[1]; s[2] = baseS[2];
        local = baseLocal;
    }

    void recompose() {
        if (hasMatrix) return;
        Mat4 T = matTranslate(t[0], t[1], t[2]);
        Mat4 R = matFromQuat(r[0], r[1], r[2], r[3]);
        Mat4 S = matScale(s[0], s[1], s[2]);
        local = matMultiply(T, matMultiply(R, S));
    }
};

struct Skin {
    std::vector<int> joints;
    std::vector<Mat4> inverseBind;
    std::vector<Mat4> jointMatrices;
};

struct Material {
    float baseColor[4] = {1, 1, 1, 1};
    GLuint texture = 0;
};

struct AnimSampler {
    std::vector<float> times;
    std::vector<float> values;
    int components = 0;
};

struct AnimChannel {
    int node = -1;
    int path = 1; // 0 translation, 1 rotation, 2 scale
    int sampler = -1;
};

struct Animation {
    std::vector<AnimSampler> samplers;
    std::vector<AnimChannel> channels;
    float duration = 0.0f;
};

// A spring chain is a two-bone approximation of a VRM spring. The root bone
// carries the swing; the tip follows through the original local offset. This
// keeps the solver cheap enough for a 420x620 desktop pet.
struct SpringSpec {
    std::string name;
    int rootNode = -1;
    int tipNode = -1;
    float stiffness = 0.8f;
    float dragForce = 0.4f;
    float gravityPower = 0.1f;
    float hitRadius = 0.02f;
};

struct SpringState {
    SpringSpec spec;
    int rootSkin = -1;
    int tipSkin = -1;
    int rootOzz = -1;
    int tipOzz = -1;
    float angleX = 0.0f;
    float angleZ = 0.0f;
    float velocityX = 0.0f;
    float velocityZ = 0.0f;
    float stiffness = 100.0f;
    float drag = 13.0f;
    float gravity = 0.0f;
    float phase = 0.0f;
    float amplitude = 0.055f;
};

struct Model::Impl {
    GL gl;
    GLuint program = 0;
    GLuint vao = 0; // unused, kept for symmetry
    std::vector<Mesh> meshes;
    std::vector<Node> nodes;
    std::vector<Skin> skins;
    std::vector<Material> materials;
    std::vector<GLuint> imageTextures;
    std::vector<GLuint> textureIds;
    std::vector<Animation> animations;
    std::vector<uint8_t> bin;
    std::vector<BufferView> bufferViews;
    std::vector<Accessor> accessors;
    std::vector<std::string> imageUris;
    std::string sourcePath;
    int triangleCount = 0;
    // Route B: morph targets are parsed and counted even before the renderer
    // consumes them. This turns "does the candidate have a face?" into a
    // runtime fact instead of a doc claim.
    int morphTargetCount = 0;
    bool loaded = false;
    std::string error;

    std::vector<SpringSpec> springSpecs;
    std::vector<SpringState> springs;
    bool vrmLoaded = false;
    // VRM 0.x asset convention faces +Z while the renderer camera looks down
    // -Z; VRM 1.0 (VRMC_vrm) assets are already facing the camera. Keep a
    // model-level yaw so the same skinning/morph path serves both.
    float modelYaw = 0.0f;
    bool springEnabled = true;
    bool freezeAnimation = false;
    float motionX = 0.0f;
    float motionY = 0.0f;
    float lastUpdateTime = -1.0f;

    bool useOzz = true;
    bool ozzReady = false;
    std::string ozzError;
    int activeClip = 0;
    int previousClip = -1;
    float clipFadeDurationMs = 180.0f;
    float clipFadeElapsedMs = 0.0f;

#ifdef WHALE3D_USE_OZZ
    ozz::unique_ptr<ozz::animation::Skeleton> ozzSkeleton;
    ozz::unique_ptr<ozz::animation::Animation> ozzIdle;
    ozz::unique_ptr<ozz::animation::Animation> ozzWalk;
    std::unique_ptr<ozz::animation::SamplingJob::Context> ozzContext;
    std::unique_ptr<ozz::animation::SamplingJob::Context> ozzContextPrev;
    ozz::vector<ozz::math::SoaTransform> ozzLocals;
    ozz::vector<ozz::math::SoaTransform> ozzLocalsPrev;
    ozz::vector<ozz::math::Float4x4> ozzModels;
    std::vector<int> skinToOzz;
#endif

    GLint uMVP = -1, uModel = -1, uJoints = -1, uSkinned = -1;
    GLint uBaseColor = -1, uTex = -1, uUseTex = -1, uFaceFrame = -1, uLightDir = -1;
    GLint uFaceFrameB = -1, uFaceMix = -1;
    GLint uFaceNegTex = -1, uHasNegTex = -1, uNegFace = -1, uNegMix = -1;
    GLint uSpeakBlend = -1;
    GLint uFaceAtlas = -1;
    GLuint faceNegTexture = 0;
    bool faceAtlasMode = true;

    int faceFrame = 0;
    int faceFrameB = 0;
    float faceMix = 1.0f;
    bool faceTransition = false;
    int forcedFace = -1;
    bool smile = false;
    // v3.3 route A: a second face strip carries two negative expressions
    // (0=sad, 1=angry). It is blended over the open/smile atlas so negative
    // affect does not need a morphed GLB. The strip is optional: if it is
    // missing, the renderer stays on the original four-frame atlas.
    int negativeFaceFrame = -1;
    float negativeFaceTarget = 0.0f;
    float negativeFaceCurrent = 0.0f;
    // v3.3 amplitude mouth: frame 3 is a dedicated eyes-open mouth-open atlas
    // frame; `speakingLevel` is the RMS target and `speakingBlend` the smoothed
    // opening. Still an atlas frame, not a BlendShape.
    bool speaking = false;
    bool speakingMouthEnabled = true;
    bool atlasHasMouthFrame = true;
    float speakingLevel = 0.0f;
    float speakingLevelCurrent = 0.0f;
    float speakingBlend = 0.0f;
    // Route B: CPU morph-target blend. Only the semantic targets we map are
    // copied at load (sorrow/angry/joy/mouth-A), not all 124 VRM targets.
    float morphSorrowTarget = 0.0f;
    float morphAngryTarget = 0.0f;
    float morphJoyTarget = 0.0f;
    float morphSorrowCurrent = 0.0f;
    float morphAngryCurrent = 0.0f;
    float morphJoyCurrent = 0.0f;
    float nextBlink = 2.0f;
    float blinkUntil = -1.0f;
    std::string emotion = "neutral";
    float emotionIntensity = 0.0f;
    // v3.2 step 4: intensity envelope. `emotionIntensity` is the target; the
    // renderer only consumes `emotionCurrent` and blends neutral <-> smile.
    float emotionCurrent = 0.0f;
    float emotionAttack = 0.18f;
    float emotionRelease = 0.42f;
    int emotionFrame = 0;
    bool emotionActive = false;
    bool emotionTrace = false;
    float nextEmotionTrace = 0.0f;
    // v3.2 optional gaze/body lean. `gazeX/gazeY/gazeWeight` are targets from
    // the UDP bus; `*Current` are the smoothed values applied to bones so a
    // new pose or an empty pose does not snap between frames.
    float gazeX = 0.0f;
    float gazeY = 0.0f;
    float gazeWeight = 0.0f;
    float leanX = 0.0f;
    float leanY = 0.0f;
    float leanWeight = 0.0f;
    float gazeXCurrent = 0.0f;
    float gazeYCurrent = 0.0f;
    float gazeWeightCurrent = 0.0f;
    float leanXCurrent = 0.0f;
    float leanYCurrent = 0.0f;
    float leanWeightCurrent = 0.0f;
    float poseAttack = 0.18f;
    float poseRelease = 0.42f;
    bool poseTrace = false;
    float poseTraceAccum = 0.0f;
    int gazeHeadOzz = -1;
    int gazeNeckOzz = -1;
    int leanSpineOzz = -1;
    int leanChestOzz = -1;

    ~Impl() { shutdown(false); }

    void shutdown(bool keepProgram = false) {
        if (gl.deleteBuffers) {
            for (auto& mesh : meshes) {
                for (auto& p : mesh.primitives) {
                    if (p.vbo) gl.deleteBuffers(1, &p.vbo);
                    if (p.morphVbo) gl.deleteBuffers(1, &p.morphVbo);
                    if (p.ebo) gl.deleteBuffers(1, &p.ebo);
                }
            }
        }
        if (gl.deleteVertexArrays) {
            for (auto& mesh : meshes) {
                for (auto& p : mesh.primitives) {
                    if (p.vao) gl.deleteVertexArrays(1, &p.vao);
                }
            }
        }
        if (!keepProgram && gl.deleteProgram && program) gl.deleteProgram(program);
        for (GLuint tex : imageTextures) {
            if (tex) glDeleteTextures(1, &tex);
        }
        if (faceNegTexture) {
            glDeleteTextures(1, &faceNegTexture);
            faceNegTexture = 0;
        }
        meshes.clear();
        nodes.clear();
        skins.clear();
        materials.clear();
        imageTextures.clear();
        textureIds.clear();
        animations.clear();
        if (!keepProgram) program = 0;
        loaded = false;
        // Driver-side frees can be deferred until the GL command queue drains.
        // The queue is idle during a settings apply/exit, so finish here rather
        // than letting stale allocations overlap the next model load.
        if (gl.deleteBuffers || gl.deleteVertexArrays || gl.deleteProgram) {
            glFinish();
        }
    }
};

// ---- accessor readers ----
static const uint8_t* viewData(const Model::Impl& m, const Accessor& a, size_t index, int comp,
                               size_t& outOffset, size_t& outStride) {
    if (a.bufferView < 0 || a.bufferView >= (int)m.bufferViews.size()) return nullptr;
    const BufferView& v = m.bufferViews[a.bufferView];
    int comps = a.components();
    int csize = a.componentSize();
    if (comps <= 0 || csize <= 0 || a.count <= 0 || index >= (size_t)a.count) return nullptr;
    size_t stride = v.byteStride ? v.byteStride : (size_t)(comps * csize);
    size_t offset = v.byteOffset + a.byteOffset + index * stride + (size_t)(comp * csize);
    if (offset + csize > v.byteOffset + v.byteLength || offset + csize > m.bin.size()) return nullptr;
    outOffset = offset;
    outStride = stride;
    return m.bin.data();
}

static float readAccessorFloat(const Model::Impl& m, const Accessor& a, size_t index, int comp) {
    size_t offset = 0, stride = 0;
    const uint8_t* base = viewData(m, a, index, comp, offset, stride);
    if (!base) return 0.0f;
    switch (a.componentType) {
        case 5126: return *reinterpret_cast<const float*>(base + offset);
        case 5121: {
            float v = (float)*reinterpret_cast<const uint8_t*>(base + offset);
            return a.normalized ? v / 255.0f : v;
        }
        case 5123: {
            float v = (float)*reinterpret_cast<const uint16_t*>(base + offset);
            return a.normalized ? v / 65535.0f : v;
        }
        case 5125: {
            float v = (float)*reinterpret_cast<const uint32_t*>(base + offset);
            return v;
        }
        case 5120: {
            float v = (float)*reinterpret_cast<const int8_t*>(base + offset);
            return a.normalized ? std::max(-1.0f, v / 127.0f) : v;
        }
        case 5122: {
            float v = (float)*reinterpret_cast<const int16_t*>(base + offset);
            return a.normalized ? std::max(-1.0f, v / 32767.0f) : v;
        }
        default: return 0.0f;
    }
}

static int readAccessorInt(const Model::Impl& m, const Accessor& a, size_t index, int comp) {
    size_t offset = 0, stride = 0;
    const uint8_t* base = viewData(m, a, index, comp, offset, stride);
    if (!base) return 0;
    switch (a.componentType) {
        case 5120: return (int)*reinterpret_cast<const int8_t*>(base + offset);
        case 5121: return (int)*reinterpret_cast<const uint8_t*>(base + offset);
        case 5122: return (int)*reinterpret_cast<const int16_t*>(base + offset);
        case 5123: return (int)*reinterpret_cast<const uint16_t*>(base + offset);
        case 5125: return (int)*reinterpret_cast<const uint32_t*>(base + offset);
        case 5126: return (int)*reinterpret_cast<const float*>(base + offset);
        default: return 0;
    }
}

// ---- GL shader helpers ----
static GLuint compileShader(GL& gl, GLenum type, const char* src) {
    GLuint s = gl.createShader(type);
    gl.shaderSource(s, 1, &src, nullptr);
    gl.compileShader(s);
    GLint ok = 0;
    gl.getShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok) {
        GLint len = 0;
        gl.getShaderiv(s, GL_INFO_LOG_LENGTH, &len);
        std::vector<char> log(std::max(1, (int)len));
        gl.getShaderInfoLog(s, (GLsizei)log.size(), nullptr, log.data());
        SDL_Log("Model shader compile failed: %s", log.data());
        gl.deleteShader(s);
        return 0;
    }
    return s;
}

static GLuint makeProgram(GL& gl, const char* vs, const char* fs) {
    GLuint v = compileShader(gl, GL_VERTEX_SHADER, vs);
    GLuint f = compileShader(gl, GL_FRAGMENT_SHADER, fs);
    if (!v || !f) return 0;
    GLuint p = gl.createProgram();
    gl.attachShader(p, v);
    gl.attachShader(p, f);
    gl.linkProgram(p);
    gl.deleteShader(v);
    gl.deleteShader(f);
    GLint ok = 0;
    gl.getProgramiv(p, GL_LINK_STATUS, &ok);
    if (!ok) {
        GLint len = 0;
        gl.getProgramiv(p, GL_INFO_LOG_LENGTH, &len);
        std::vector<char> log(std::max(1, (int)len));
        gl.getProgramInfoLog(p, (GLsizei)log.size(), nullptr, log.data());
        SDL_Log("Model program link failed: %s", log.data());
        gl.deleteProgram(p);
        return 0;
    }
    return p;
}

static const char* kModelVS = R"(
#version 330 core
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUV;
layout(location = 3) in vec4 aColor;
layout(location = 4) in vec4 aJoints;
layout(location = 5) in vec4 aWeights;
uniform mat4 uMVP;
uniform mat4 uModel;
uniform mat4 uJoints[128];
uniform int uSkinned;
out vec3 vNormal;
out vec2 vUV;
out vec4 vColor;
void main() {
    vec4 p = vec4(aPos, 1.0);
    vec3 n = aNormal;
    if (uSkinned != 0) {
        mat4 skin =
            aWeights.x * uJoints[int(aJoints.x)] +
            aWeights.y * uJoints[int(aJoints.y)] +
            aWeights.z * uJoints[int(aJoints.z)] +
            aWeights.w * uJoints[int(aJoints.w)];
        p = skin * p;
        n = mat3(skin) * n;
    }
    vNormal = mat3(uModel) * n;
    vUV = aUV;
    vColor = aColor;
    gl_Position = uMVP * p;
}
)";

static const char* kModelFS = R"(
#version 330 core
in vec3 vNormal;
in vec2 vUV;
in vec4 vColor;
uniform vec4 uBaseColor;
uniform sampler2D uTex;
uniform int uUseTex;
uniform int uFaceAtlas;
uniform int uFaceFrame;
uniform int uFaceFrameB;
uniform float uFaceMix;
uniform sampler2D uFaceNegTex;
uniform int uHasNegTex;
uniform int uNegFace;
uniform float uNegMix;
uniform float uSpeakBlend;
uniform vec3 uLightDir;
out vec4 fragColor;
void main() {
    vec4 albedo = uBaseColor * vColor;
    if (uUseTex != 0) {
        vec2 uv = vUV;
        // Face atlas: 2048x256, frames at x=0,512,1024,1536; body uses x=1792.
        if (uFaceAtlas != 0 && uv.x < 0.5) {
            vec2 uvA = uv;
            vec2 uvB = uv;
            uvA.x += float(uFaceFrame) * 0.25;
            uvB.x += float(uFaceFrameB) * 0.25;
            vec4 face = mix(texture(uTex, uvA), texture(uTex, uvB), uFaceMix);
            if (uHasNegTex != 0 && uNegMix > 0.001) {
                // The negative strip is four 512px cells, exactly like the
                // main 2048px atlas. Cells 0/1 are sad/angry closed mouths;
                // cells 2/3 are the same expressions with the existing open
                // mouth patch, mixed by the TTS envelope while speaking.
                vec2 uvN = uv;
                uvN.x += float(uNegFace) * 0.25;
                vec2 uvNOpen = uv;
                uvNOpen.x += float(uNegFace + 2) * 0.25;
                vec4 neg = mix(texture(uFaceNegTex, uvN),
                               texture(uFaceNegTex, uvNOpen), uSpeakBlend);
                face = mix(face, neg, uNegMix);
            }
            albedo *= face;
        } else if (uFaceAtlas == 0) {
            // Route B / ordinary GLB: UVs are real material UVs, not the
            // whale-girl four-frame atlas. Sample straight.
            albedo *= texture(uTex, uv);
        } else {
            // The body strip in the atlas is a neutral white helper; the
            // visible shirt/skin colors come from vertex colors. Do not sample
            // the external face atlas here: its right edge is face pixels and
            // would tint the whole body skin-colored.
        }
    }
    vec3 n = normalize(vNormal);
    float ndl = max(dot(n, normalize(uLightDir)), 0.0);
    float rim = pow(1.0 - max(dot(n, vec3(0.0, 0.0, 1.0)), 0.0), 2.0);
    vec3 lit = albedo.rgb * (0.45 + 0.55 * ndl) + vec3(0.16, 0.30, 0.38) * rim * 0.45;
    fragColor = vec4(lit, albedo.a);
}
)";

// Route B minimal semantic set: enough to prove morph-target rendering and
// to drive neutral/sad/angry/speaking on the VRoid sample. The full 52 ARKit
// set is deliberately not copied yet.
// Route B has two source conventions:
// - the VRoid technical sample exposes Fcl_* targets (13 semantic slots);
// - the dedicated whale-girl rebuild uses the 52 ARKit names, so each ARKit
//   target gets its own slot after the VRoid block. Presets are expressed as
//   ARKit weights, which lets the final asset keep the full 52-target rig
//   instead of collapsing it to four atlas-like expressions.
static const char* kArkitTargets[52] = {
    "BrowDownLeft", "BrowDownRight", "BrowInnerUp", "BrowOuterUpLeft",
    "BrowOuterUpRight", "CheekPuff", "CheekSquintLeft", "CheekSquintRight",
    "EyeBlinkLeft", "EyeBlinkRight", "EyeLookDownLeft", "EyeLookDownRight",
    "EyeLookInLeft", "EyeLookInRight", "EyeLookOutLeft", "EyeLookOutRight",
    "EyeLookUpLeft", "EyeLookUpRight", "EyeSquintLeft", "EyeSquintRight",
    "EyeWideLeft", "EyeWideRight", "JawForward", "JawLeft", "JawRight",
    "JawOpen", "MouthClose", "MouthFunnel", "MouthPucker", "MouthLeft",
    "MouthRight", "MouthSmileLeft", "MouthSmileRight", "MouthFrownLeft",
    "MouthFrownRight", "MouthDimpleLeft", "MouthDimpleRight",
    "MouthStretchLeft", "MouthStretchRight", "MouthRollLower",
    "MouthRollUpper", "MouthShrugLower", "MouthShrugUpper",
    "MouthPressLeft", "MouthPressRight", "MouthLowerDownLeft",
    "MouthLowerDownRight", "MouthUpperUpLeft", "MouthUpperUpRight",
    "NoseSneerLeft", "NoseSneerRight", "TongueOut"
};
constexpr int kArkitBase = 13;
constexpr int kSemanticCount = kArkitBase + 52;

static int morphSemanticForName(const std::string& name) {
    if (name == "Fcl_ALL_Sorrow") return 0;
    if (name == "Fcl_ALL_Angry") return 1;
    if (name == "Fcl_ALL_Joy") return 2;
    if (name == "Fcl_MTH_A") return 3;
    // VRoid's Fcl_ALL_* preset is mostly eyebrow/mouth geometry; the eye
    // component is separate and is the part that actually reads at 420 px.
    if (name == "Fcl_BRW_Sorrow") return 4;
    if (name == "Fcl_EYE_Sorrow") return 5;
    if (name == "Fcl_MTH_Down") return 6;
    if (name == "Fcl_BRW_Angry") return 7;
    if (name == "Fcl_EYE_Angry") return 8;
    if (name == "Fcl_MTH_Angry") return 9;
    if (name == "Fcl_BRW_Joy") return 10;
    if (name == "Fcl_EYE_Joy") return 11;
    if (name == "Fcl_MTH_Joy") return 12;
    for (int i = 0; i < 52; ++i) {
        if (name == kArkitTargets[i]) return kArkitBase + i;
    }
    return -1;
}

// ---- GLB parsing helpers ----
static uint32_t readU32(const std::vector<uint8_t>& data, size_t offset) {
    if (offset + 4 > data.size()) return 0;
    uint32_t v;
    std::memcpy(&v, data.data() + offset, 4);
    return v;
}

static std::vector<uint8_t> readFile(const std::string& path, bool& ok) {
    std::ifstream f(path, std::ios::binary);
    if (!f) {
        ok = false;
        return {};
    }
    std::vector<uint8_t> data((std::istreambuf_iterator<char>(f)),
                              std::istreambuf_iterator<char>());
    ok = true;
    return data;
}

static bool parseGLB(const std::vector<uint8_t>& file, std::string& jsonOut,
                     std::vector<uint8_t>& binOut, std::string& error) {
    if (file.size() < 20 || readU32(file, 0) != 0x46546C67) {
        error = "not a GLB file";
        return false;
    }
    uint32_t version = readU32(file, 4);
    if (version != 2) {
        error = "unsupported GLB version";
        return false;
    }
    size_t offset = 12;
    bool haveJson = false;
    bool haveBin = false;
    while (offset + 8 <= file.size()) {
        uint32_t len = readU32(file, offset);
        uint32_t type = readU32(file, offset + 4);
        offset += 8;
        if (offset + len > file.size()) {
            error = "truncated GLB chunk";
            return false;
        }
        if (type == 0x4E4F534A) {
            jsonOut.assign(reinterpret_cast<const char*>(file.data() + offset), len);
            haveJson = true;
        } else if (type == 0x004E4942) {
            binOut.assign(file.begin() + (ptrdiff_t)offset,
                          file.begin() + (ptrdiff_t)(offset + len));
            haveBin = true;
        }
        offset += len;
    }
    if (!haveJson) {
        error = "GLB has no JSON chunk";
        return false;
    }
    if (!haveBin) error = "GLB has no BIN chunk";
    return true;
}

// ---- optional ozz-animation pipeline ----
#ifdef WHALE3D_USE_OZZ
static ozz::math::Quaternion ozzQuat(const float r[4]) {
    return ozz::math::NormalizeSafe(
        ozz::math::Quaternion(r[0], r[1], r[2], r[3]),
        ozz::math::Quaternion::identity());
}

template <typename KeyVec, typename Value>
static void putKey(KeyVec& keys, float time, const Value& value) {
    for (auto& key : keys) {
        if (std::fabs(key.time - time) < 1e-5f) {
            key.value = value;
            return;
        }
    }
    if (!keys.empty() && time < keys.back().time) return;
    keys.push_back({time, value});
}

static void fillBaseTracks(ozz::animation::offline::RawAnimation& raw,
                           const Model::Impl& m, const std::vector<int>& skinToOzz,
                           float duration) {
    raw.duration = duration;
    raw.tracks.resize((size_t)m.ozzSkeleton->num_joints());
    for (size_t j = 0; j < m.skins[0].joints.size(); ++j) {
        const Node& node = m.nodes[(size_t)m.skins[0].joints[j]];
        int s = skinToOzz[j];
        if (s < 0) continue;
        auto& track = raw.tracks[(size_t)s];
        ozz::math::Float3 t(node.baseT[0], node.baseT[1], node.baseT[2]);
        ozz::math::Float3 sc(node.baseS[0], node.baseS[1], node.baseS[2]);
        ozz::math::Quaternion q = ozzQuat(node.baseR);
        putKey(track.translations, 0.0f, t);
        putKey(track.translations, duration, t);
        putKey(track.rotations, 0.0f, q);
        putKey(track.rotations, duration, q);
        putKey(track.scales, 0.0f, sc);
        putKey(track.scales, duration, sc);
    }
}

static bool buildOzz(Model::Impl& m) {
    m.ozzReady = false;
    m.ozzError.clear();
    if (m.skins.empty() || m.nodes.empty()) {
        m.ozzError = "no skin/nodes for ozz";
        return false;
    }

    const Skin& skin = m.skins[0];
    std::vector<int> nodeToSkin(m.nodes.size(), -1);
    for (size_t j = 0; j < skin.joints.size(); ++j) {
        int ni = skin.joints[j];
        if (ni >= 0 && ni < (int)m.nodes.size()) nodeToSkin[(size_t)ni] = (int)j;
    }

    using RawJoint = ozz::animation::offline::RawSkeleton::Joint;
    std::function<RawJoint(int)> makeJoint = [&](int ni) -> RawJoint {
        const Node& n = m.nodes[(size_t)ni];
        RawJoint j;
        j.name = n.name.c_str();
        j.transform.translation = ozz::math::Float3(n.baseT[0], n.baseT[1], n.baseT[2]);
        j.transform.rotation = ozzQuat(n.baseR);
        j.transform.scale = ozz::math::Float3(n.baseS[0], n.baseS[1], n.baseS[2]);
        for (int c : n.children) {
            if (c >= 0 && c < (int)m.nodes.size() && nodeToSkin[(size_t)c] >= 0) {
                j.children.push_back(makeJoint(c));
            }
        }
        return j;
    };

    ozz::animation::offline::RawSkeleton rawSkeleton;
    for (size_t j = 0; j < skin.joints.size(); ++j) {
        int ni = skin.joints[j];
        if (ni < 0 || ni >= (int)m.nodes.size()) continue;
        int parent = m.nodes[(size_t)ni].parent;
        if (parent < 0 || parent >= (int)m.nodes.size() || nodeToSkin[(size_t)parent] < 0) {
            rawSkeleton.roots.push_back(makeJoint(ni));
        }
    }
    if (!rawSkeleton.Validate() || rawSkeleton.roots.empty()) {
        m.ozzError = "invalid raw skeleton";
        return false;
    }

    m.ozzSkeleton = ozz::animation::offline::SkeletonBuilder()(rawSkeleton);
    if (!m.ozzSkeleton) {
        m.ozzError = "SkeletonBuilder failed";
        return false;
    }

    std::vector<int> skinToOzz(skin.joints.size(), -1);
    auto names = m.ozzSkeleton->joint_names();
    for (int s = 0; s < (int)names.size(); ++s) {
        std::string name = names[s] ? names[s] : "";
        for (size_t j = 0; j < skin.joints.size(); ++j) {
            int ni = skin.joints[j];
            if (ni >= 0 && ni < (int)m.nodes.size() && m.nodes[(size_t)ni].name == name) {
                skinToOzz[j] = s;
                break;
            }
        }
    }
    for (int s : skinToOzz) {
        if (s < 0) {
            m.ozzError = "ozz joint mapping incomplete";
            return false;
        }
    }

    float idleDuration = m.animations.empty() ? 4.0f : m.animations.front().duration;
    if (idleDuration <= 0.0f) idleDuration = 4.0f;

    ozz::animation::offline::RawAnimation rawIdle;
    fillBaseTracks(rawIdle, m, skinToOzz, idleDuration);

    if (!m.animations.empty()) {
        const Animation& src = m.animations.front();
        for (const AnimChannel& ch : src.channels) {
            if (ch.node < 0 || ch.node >= (int)m.nodes.size()) continue;
            int sj = nodeToSkin[(size_t)ch.node];
            if (sj < 0 || ch.sampler < 0 || ch.sampler >= (int)src.samplers.size()) continue;
            int s = skinToOzz[(size_t)sj];
            const AnimSampler& sampler = src.samplers[(size_t)ch.sampler];
            if (sampler.times.empty() || sampler.components <= 0) continue;
            auto& track = rawIdle.tracks[(size_t)s];
            for (size_t i = 0; i < sampler.times.size(); ++i) {
                float t = sampler.times[i];
                if (t < 0.0f || t > idleDuration) continue;
                const float* v = &sampler.values[i * (size_t)sampler.components];
                if (ch.path == 1 && sampler.components == 4) {
                    ozz::math::Quaternion q = ozzQuat(v);
                    putKey(track.rotations, t, q);
                } else if (ch.path == 0 && sampler.components >= 3) {
                    putKey(track.translations, t,
                           ozz::math::Float3(v[0], v[1], v[2]));
                } else if (ch.path == 2 && sampler.components >= 3) {
                    putKey(track.scales, t, ozz::math::Float3(v[0], v[1], v[2]));
                }
            }
        }
    }
    if (!rawIdle.Validate()) {
        m.ozzError = "idle RawAnimation invalid";
        return false;
    }
    m.ozzIdle = ozz::animation::offline::AnimationBuilder()(rawIdle);
    if (!m.ozzIdle) {
        m.ozzError = "idle AnimationBuilder failed";
        return false;
    }

    // Walk is a procedural clip built from the same rest pose. It is deliberately
    // small: legs, arms and a little head/chest counter-motion.
    const float walkDuration = 2.0f;
    ozz::animation::offline::RawAnimation rawWalk;
    fillBaseTracks(rawWalk, m, skinToOzz, walkDuration);
    auto jointByName = [&](const char* name) {
        for (size_t ni = 0; ni < m.nodes.size(); ++ni) {
            if (m.nodes[ni].name == name) return (int)ni;
        }
        return -1;
    };
    auto cycle = [&](const char* name, const ozz::math::Float3& axis, float amplitude,
                     float phase) {
        int ni = jointByName(name);
        if (ni < 0 || nodeToSkin[(size_t)ni] < 0) return;
        int s = skinToOzz[(size_t)nodeToSkin[(size_t)ni]];
        const Node& node = m.nodes[(size_t)ni];
        auto& track = rawWalk.tracks[(size_t)s];
        ozz::math::Quaternion base = ozzQuat(node.baseR);
        for (int k = 0; k <= 8; ++k) {
            float t = walkDuration * (float)k / 8.0f;
            float angle = amplitude * std::sin(2.0f * 3.14159265f * t / walkDuration + phase);
            putKey(track.rotations, t,
                   ozz::math::NormalizeSafe(
                       base * ozz::math::Quaternion::FromAxisAngle(axis, angle), base));
        }
    };
    cycle("thigh.L", ozz::math::Float3(1, 0, 0), 0.40f, 0.0f);
    cycle("thigh.R", ozz::math::Float3(1, 0, 0), -0.40f, 0.0f);
    cycle("shin.L", ozz::math::Float3(1, 0, 0), 0.18f, 0.6f);
    cycle("shin.R", ozz::math::Float3(1, 0, 0), -0.18f, 0.6f);
    cycle("upper_arm.L", ozz::math::Float3(1, 0, 0), -0.28f, 0.0f);
    cycle("upper_arm.R", ozz::math::Float3(1, 0, 0), 0.28f, 0.0f);
    cycle("head", ozz::math::Float3(0, 1, 0), 0.06f, 0.0f);
    cycle("chest", ozz::math::Float3(1, 0, 0), 0.03f, 0.0f);
    if (!rawWalk.Validate()) {
        m.ozzError = "walk RawAnimation invalid";
        return false;
    }
    m.ozzWalk = ozz::animation::offline::AnimationBuilder()(rawWalk);
    if (!m.ozzWalk) {
        m.ozzError = "walk AnimationBuilder failed";
        return false;
    }

    m.skinToOzz = std::move(skinToOzz);
    auto findOzzJoint = [&](const char* name) {
        for (size_t j = 0; j < skin.joints.size(); ++j) {
            const int ni = skin.joints[j];
            if (ni >= 0 && ni < (int)m.nodes.size() &&
                m.nodes[(size_t)ni].name == name &&
                j < m.skinToOzz.size()) {
                return m.skinToOzz[j];
            }
        }
        return -1;
    };
    m.gazeHeadOzz = findOzzJoint("head");
    m.gazeNeckOzz = findOzzJoint("neck");
    m.leanSpineOzz = findOzzJoint("spine");
    m.leanChestOzz = findOzzJoint("chest");
    SDL_Log("Pose bones: head=%d neck=%d spine=%d chest=%d",
            m.gazeHeadOzz, m.gazeNeckOzz, m.leanSpineOzz, m.leanChestOzz);
    m.ozzLocals.resize((size_t)m.ozzSkeleton->num_soa_joints());
    m.ozzModels.resize((size_t)m.ozzSkeleton->num_joints());
    m.ozzContext = std::make_unique<ozz::animation::SamplingJob::Context>(
        m.ozzIdle->num_tracks());
    m.ozzLocalsPrev.resize((size_t)m.ozzSkeleton->num_soa_joints());
    m.ozzContextPrev = std::make_unique<ozz::animation::SamplingJob::Context>(
        m.ozzIdle->num_tracks());
    m.ozzReady = true;
    return true;
}
#endif

static int findNodeByName(const Model::Impl& m, const std::string& name) {
    for (size_t i = 0; i < m.nodes.size(); ++i) {
        if (m.nodes[i].name == name) return (int)i;
    }
    return -1;
}

static float simdLane(ozz::math::SimdFloat4 v, int lane) {
    alignas(16) float values[4];
    ozz::math::StorePtr(v, values);
    return values[lane];
}

static ozz::math::SimdFloat4 setSimdLane(ozz::math::SimdFloat4 v, int lane,
                                         float value) {
    return ozz::math::SetI(v, ozz::math::simd_float4::Load1(value), lane);
}

static void rotateOzzJointLocal(Model::Impl& m, int joint,
                                float pitch, float yaw, float roll) {
    if (joint < 0 || m.ozzLocals.empty() ||
        joint >= (int)m.ozzSkeleton->num_joints()) {
        return;
    }
    const int soa = joint / 4;
    const int lane = joint % 4;
    if (soa >= (int)m.ozzLocals.size()) return;
    auto& q = m.ozzLocals[(size_t)soa].rotation;
    const float qx = simdLane(q.x, lane);
    const float qy = simdLane(q.y, lane);
    const float qz = simdLane(q.z, lane);
    const float qw = simdLane(q.w, lane);
    const ozz::math::Quaternion base = ozz::math::NormalizeSafe(
        ozz::math::Quaternion(qx, qy, qz, qw),
        ozz::math::Quaternion::identity());
    const ozz::math::Quaternion offset =
        ozz::math::Quaternion::FromAxisAngle(ozz::math::Float3(0, 1, 0), yaw) *
        ozz::math::Quaternion::FromAxisAngle(ozz::math::Float3(1, 0, 0), pitch) *
        ozz::math::Quaternion::FromAxisAngle(ozz::math::Float3(0, 0, 1), roll);
    const ozz::math::Quaternion out = ozz::math::NormalizeSafe(
        base * offset, base);
    q.x = setSimdLane(q.x, lane, out.x);
    q.y = setSimdLane(q.y, lane, out.y);
    q.z = setSimdLane(q.z, lane, out.z);
    q.w = setSimdLane(q.w, lane, out.w);
}

static void rotateNodeLocal(Model::Impl& m, const char* name,
                            float pitch, float yaw, float roll) {
    const int ni = findNodeByName(m, name);
    if (ni < 0) return;
    Node& n = m.nodes[(size_t)ni];
    if (n.hasMatrix) return;
    const ozz::math::Quaternion base = ozz::math::NormalizeSafe(
        ozz::math::Quaternion(n.r[0], n.r[1], n.r[2], n.r[3]),
        ozz::math::Quaternion::identity());
    const ozz::math::Quaternion offset =
        ozz::math::Quaternion::FromAxisAngle(ozz::math::Float3(0, 1, 0), yaw) *
        ozz::math::Quaternion::FromAxisAngle(ozz::math::Float3(1, 0, 0), pitch) *
        ozz::math::Quaternion::FromAxisAngle(ozz::math::Float3(0, 0, 1), roll);
    const ozz::math::Quaternion out = ozz::math::NormalizeSafe(
        base * offset, base);
    n.r[0] = out.x;
    n.r[1] = out.y;
    n.r[2] = out.z;
    n.r[3] = out.w;
    n.recompose();
}

static void applyPoseOffsets(Model::Impl& m, float timeSeconds) {
    // 1C: a small, slow breathing/weight-shift layer on top of the idle clip.
    // The stock idle is almost static; this keeps the chest and head alive
    // without touching the face atlas or adding another animation asset.
    static const bool idleBreath = []() {
        const char* v = std::getenv("WHALE3D_IDLE_BREATH");
        return !v || std::strcmp(v, "0") != 0;
    }();
    if (idleBreath && !m.freezeAnimation && m.activeClip == 0) {
        const float breath = std::sin(2.0f * 3.14159265f * timeSeconds / 3.2f);
        const float sway = std::sin(2.0f * 3.14159265f * timeSeconds / 6.4f);
        rotateOzzJointLocal(m, m.leanSpineOzz, 0.012f * breath, 0.0f,
                            0.006f * sway);
        rotateOzzJointLocal(m, m.leanChestOzz, 0.018f * breath, 0.0f,
                            -0.005f * sway);
        rotateOzzJointLocal(m, m.gazeHeadOzz, 0.008f * breath, 0.004f * sway,
                            0.0f);
    }
    if (m.gazeWeightCurrent > 0.001f) {
        const float yaw = m.gazeXCurrent * m.gazeWeightCurrent * 0.38f;
        const float pitch = m.gazeYCurrent * m.gazeWeightCurrent * 0.26f;
        rotateOzzJointLocal(m, m.gazeNeckOzz, pitch * 0.35f, yaw * 0.35f, 0.0f);
        rotateOzzJointLocal(m, m.gazeHeadOzz, pitch * 0.65f, yaw * 0.65f, 0.0f);
    }
    if (m.leanWeightCurrent > 0.001f) {
        const float roll = m.leanXCurrent * m.leanWeightCurrent * 0.18f;
        const float pitch = m.leanYCurrent * m.leanWeightCurrent * 0.12f;
        rotateOzzJointLocal(m, m.leanSpineOzz, pitch * 0.5f, 0.0f, roll * 0.5f);
        rotateOzzJointLocal(m, m.leanChestOzz, pitch * 0.5f, 0.0f, roll * 0.5f);
    }
}

static void applyPoseOffsetsSelf(Model::Impl& m, float timeSeconds) {
    static const bool idleBreath = []() {
        const char* v = std::getenv("WHALE3D_IDLE_BREATH");
        return !v || std::strcmp(v, "0") != 0;
    }();
    if (idleBreath && !m.freezeAnimation && m.activeClip == 0) {
        const float breath = std::sin(2.0f * 3.14159265f * timeSeconds / 3.2f);
        const float sway = std::sin(2.0f * 3.14159265f * timeSeconds / 6.4f);
        rotateNodeLocal(m, "spine", 0.012f * breath, 0.0f, 0.006f * sway);
        rotateNodeLocal(m, "chest", 0.018f * breath, 0.0f, -0.005f * sway);
        rotateNodeLocal(m, "head", 0.008f * breath, 0.004f * sway, 0.0f);
    }
    if (m.gazeWeightCurrent > 0.001f) {
        const float yaw = m.gazeXCurrent * m.gazeWeightCurrent * 0.38f;
        const float pitch = m.gazeYCurrent * m.gazeWeightCurrent * 0.26f;
        rotateNodeLocal(m, "neck", pitch * 0.35f, yaw * 0.35f, 0.0f);
        rotateNodeLocal(m, "head", pitch * 0.65f, yaw * 0.65f, 0.0f);
    }
    if (m.leanWeightCurrent > 0.001f) {
        const float roll = m.leanXCurrent * m.leanWeightCurrent * 0.18f;
        const float pitch = m.leanYCurrent * m.leanWeightCurrent * 0.12f;
        rotateNodeLocal(m, "spine", pitch * 0.5f, 0.0f, roll * 0.5f);
        rotateNodeLocal(m, "chest", pitch * 0.5f, 0.0f, roll * 0.5f);
    }
}


static void addSpringSpec(Model::Impl& m, const std::string& name, int rootNode, int tipNode,
                          float stiffness, float dragForce, float gravityPower) {
    if (rootNode < 0 || tipNode < 0 || rootNode >= (int)m.nodes.size() ||
        tipNode >= (int)m.nodes.size() || rootNode == tipNode) {
        return;
    }
    SpringSpec spec;
    spec.name = name;
    spec.rootNode = rootNode;
    spec.tipNode = tipNode;
    spec.stiffness = stiffness;
    spec.dragForce = dragForce;
    spec.gravityPower = gravityPower;
    m.springSpecs.push_back(std::move(spec));
}

static void parseSpringSpecs(Model::Impl& m, const nlohmann::json& j) {
    m.springSpecs.clear();
    m.vrmLoaded = false;
    if (j.contains("extensions") && j["extensions"].is_object()) {
        const auto& exts = j["extensions"];
        if (exts.contains("VRMC_vrm")) m.vrmLoaded = true;
        if (exts.contains("VRM") && exts["VRM"].is_object()) {
            m.vrmLoaded = true;
            const std::string spec = exts["VRM"].value("specVersion", "");
            if (spec == "0.0") m.modelYaw = 3.14159265f;
        }

    // VRM 1.0: extensions.VRMC_springBone.springs[].joints are node indices.
    if (exts.contains("VRMC_springBone") && exts["VRMC_springBone"].is_object()) {
        const auto& sb = exts["VRMC_springBone"];
        if (sb.contains("springs") && sb["springs"].is_array()) {
            int index = 0;
            for (const auto& sj : sb["springs"]) {
                std::string name = sj.value("name", "spring" + std::to_string(index++));
                std::vector<int> joints;
                if (sj.contains("joints") && sj["joints"].is_array()) {
                    for (const auto& jn : sj["joints"]) {
                        if (jn.is_number_integer()) joints.push_back(jn.get<int>());
                    }
                }
                if (joints.size() >= 2) {
                    addSpringSpec(m, name, joints[0], joints[1],
                                  sj.value("stiffness", 0.8f),
                                  sj.value("dragForce", 0.4f),
                                  sj.value("gravityPower", 0.1f));
                }
            }
        }
    }

    // VRM 0.x compatibility: extensions.VRM.springBone.boneGroups[].bones.
    if (m.springSpecs.empty() && exts.contains("VRM") && exts["VRM"].is_object()) {
        const auto& vrm = exts["VRM"];
        if (vrm.contains("springBone") && vrm["springBone"].is_object()) {
            const auto& sb = vrm["springBone"];
            if (sb.contains("boneGroups") && sb["boneGroups"].is_array()) {
                int index = 0;
                for (const auto& bg : sb["boneGroups"]) {
                    std::string name = bg.value("comment", "spring" + std::to_string(index++));
                    std::vector<int> bones;
                    if (bg.contains("bones") && bg["bones"].is_array()) {
                        for (const auto& bn : bg["bones"]) {
                            if (bn.is_number_integer()) bones.push_back(bn.get<int>());
                        }
                    }
                    if (bones.size() >= 2) {
                        float stiffness = bg.value("stiffness", bg.value("stiffiness", 0.8f));
                        addSpringSpec(m, name, bones[0], bones[1], stiffness,
                                      bg.value("dragForce", 0.4f),
                                      bg.value("gravityPower", 0.1f));
                    }
                }
            }
        }
    }

    }

    // The current custom GLB has no VRM extension. Keep the same spring
    // behavior through its named secondary chains, so .glb remains a valid
    // fallback and the package remains testable without VRM metadata.
    if (m.springSpecs.empty()) {
        auto named = [&](const char* name, const char* rootName, const char* tipName,
                        float stiffness, float drag, float gravity) {
            int root = findNodeByName(m, rootName);
            int tip = findNodeByName(m, tipName);
            addSpringSpec(m, name, root, tip, stiffness, drag, gravity);
        };
        named("hair_side.L", "hair_side.L", "hair_side_end.L", 0.85f, 0.45f, 0.12f);
        named("hair_side.R", "hair_side.R", "hair_side_end.R", 0.85f, 0.45f, 0.12f);
        named("hair_back", "hair_back", "hair_back_end", 0.75f, 0.50f, 0.10f);
        named("tail", "tail", "tail_tip", 0.55f, 0.35f, 0.00f);
    }
}

static void initSprings(Model::Impl& m) {
    m.springs.clear();
    for (const auto& spec : m.springSpecs) {
        int skinIndex = -1, jointIndex = -1;
        for (size_t si = 0; si < m.skins.size() && skinIndex < 0; ++si) {
            for (size_t ji = 0; ji < m.skins[si].joints.size(); ++ji) {
                if (m.skins[si].joints[ji] == spec.rootNode) {
                    skinIndex = (int)si;
                    jointIndex = (int)ji;
                    break;
                }
            }
        }
        if (skinIndex < 0) continue;
        SpringState state;
        state.spec = spec;
        state.rootSkin = jointIndex;
        state.rootOzz = (jointIndex < (int)m.skinToOzz.size())
                            ? m.skinToOzz[(size_t)jointIndex] : -1;
        state.tipSkin = -1;
        state.tipOzz = -1;
        for (size_t ji = 0; ji < m.skins[(size_t)skinIndex].joints.size(); ++ji) {
            if (m.skins[(size_t)skinIndex].joints[ji] == spec.tipNode) {
                state.tipSkin = (int)ji;
                state.tipOzz = (ji < m.skinToOzz.size()) ? m.skinToOzz[ji] : -1;
                break;
            }
        }
        // VRM stiffness is a normalized feel value; convert it to an angular
        // spring with roughly 1.2-2 Hz and a damping ratio around 0.65.
        state.stiffness = 50.0f + spec.stiffness * 100.0f;
        state.drag = 9.0f + spec.dragForce * 20.0f;
        state.gravity = spec.gravityPower * 0.012f;
        state.phase = (float)m.springs.size() * 1.7f;
        state.amplitude = spec.name.find("tail") != std::string::npos ? 0.12f : 0.075f;
        m.springs.push_back(state);
    }
}

Model::Model() : impl_(nullptr) {}
Model::~Model() {
    for (Impl* cached : cache_) delete cached;
    cache_.clear();
    impl_ = nullptr;
}

bool Model::loaded() const { return impl_ && impl_->loaded; }
const std::string& Model::sourcePath() const {
    static const std::string empty;
    return impl_ ? impl_->sourcePath : empty;
}
int Model::triangleCount() const { return impl_ ? impl_->triangleCount : 0; }
int Model::morphTargetCount() const { return impl_ ? impl_->morphTargetCount : 0; }
int Model::jointCount() const {
    return (impl_ && !impl_->skins.empty()) ? (int)impl_->skins[0].joints.size() : 0;
}
int Model::animationCount() const {
    return impl_ ? (int)impl_->animations.size() : 0;
}
int Model::springCount() const {
    return impl_ ? (int)impl_->springs.size() : 0;
}
bool Model::usesVrm() const {
    return impl_ && impl_->vrmLoaded;
}
void Model::setMotionInput(float dx, float dy) {
    if (!impl_) return;
    impl_->motionX = dx;
    impl_->motionY = dy;
}
void Model::setSpringEnabled(bool enabled) {
    if (impl_) impl_->springEnabled = enabled;
}
const std::string& Model::error() const {
    static const std::string empty;
    return impl_ ? impl_->error : empty;
}

bool Model::setAnimator(const std::string& name) {
    if (!impl_) return false;
    if (name == "self") {
        impl_->useOzz = false;
        impl_->activeClip = 0;
        impl_->previousClip = -1;
        impl_->clipFadeElapsedMs = 0.0f;
        return true;
    }
    if (name == "ozz") {
#ifdef WHALE3D_USE_OZZ
        impl_->useOzz = true;
        impl_->previousClip = -1;
        impl_->clipFadeElapsedMs = 0.0f;
        return impl_->ozzReady;
#else
        impl_->ozzError = "ozz support was not compiled in";
        return false;
#endif
    }
    return false;
}

bool Model::usesOzz() const {
#ifdef WHALE3D_USE_OZZ
    return impl_ && impl_->useOzz && impl_->ozzReady;
#else
    return false;
#endif
}

const char* Model::animatorName() const {
    return usesOzz() ? "ozz" : "self";
}

bool Model::setClip(const std::string& name) {
    if (!impl_) return false;
    int target = -1;
    if (name == "idle") target = 0;
#ifdef WHALE3D_USE_OZZ
    if (name == "walk" && impl_->useOzz && impl_->ozzWalk) target = 1;
#endif
    if (target < 0) return false;
    if (target == impl_->activeClip) return true;

    const int previous = impl_->activeClip;
    impl_->previousClip = (impl_->clipFadeDurationMs > 0.0f) ? previous : -1;
    impl_->clipFadeElapsedMs = 0.0f;
    impl_->activeClip = target;
#ifdef WHALE3D_USE_OZZ
    if (impl_->previousClip >= 0) {
        SDL_Log("clip fade: %s -> %s %.0fms",
                previous == 1 ? "walk" : "idle",
                target == 1 ? "walk" : "idle",
                impl_->clipFadeDurationMs);
    }
#endif
    return true;
}

void Model::nextClip() {
    if (!impl_) return;
#ifdef WHALE3D_USE_OZZ
    if (impl_->useOzz && impl_->ozzWalk) {
        setClip(impl_->activeClip == 1 ? "idle" : "walk");
    }
#endif
}

const char* Model::clipName() const {
#ifdef WHALE3D_USE_OZZ
    if (impl_ && impl_->useOzz && impl_->activeClip == 1 && impl_->ozzWalk) return "walk";
#endif
    return "idle";
}

static void beginFaceTransition(Model::Impl& m, int target) {
    if (target < 0 || target > 2) return;
    if (target == m.faceFrame && !m.faceTransition) return;
    m.faceFrameB = target;
    m.faceMix = 0.0f;
    m.faceTransition = true;
}

bool Model::setFace(const std::string& name) {
    if (!impl_) return false;
    impl_->emotionActive = false;
    impl_->emotionCurrent = 0.0f;
    impl_->emotionIntensity = 0.0f;
    impl_->emotionFrame = 0;
    impl_->negativeFaceFrame = -1;
    impl_->negativeFaceTarget = 0.0f;
    impl_->negativeFaceCurrent = 0.0f;
    impl_->morphSorrowTarget = 0.0f;
    impl_->morphAngryTarget = 0.0f;
    impl_->morphJoyTarget = 0.0f;
    if (name == "auto") {
        impl_->forcedFace = -1;
        impl_->smile = false;
        impl_->nextBlink = 2.0f;
        impl_->blinkUntil = -1.0f;
        beginFaceTransition(*impl_, 0);
        return true;
    }
    if (name == "open") {
        impl_->forcedFace = 0;
        beginFaceTransition(*impl_, 0);
        return true;
    }
    if (name == "blink") {
        impl_->forcedFace = 1;
        impl_->faceFrame = 1;
        impl_->faceFrameB = 1;
        impl_->faceMix = 1.0f;
        impl_->faceTransition = false;
        return true;
    }
    if (name == "smile") {
        impl_->forcedFace = 2;
        impl_->morphJoyTarget = 1.0f;
        beginFaceTransition(*impl_, 2);
        return true;
    }
    if (name == "sad" || name == "angry") {
        impl_->forcedFace = -1;
        impl_->smile = false;
        impl_->faceFrame = 0;
        impl_->faceFrameB = 0;
        impl_->faceMix = 1.0f;
        impl_->faceTransition = false;
        impl_->negativeFaceFrame = (name == "sad") ? 0 : 1;
        impl_->negativeFaceTarget = 1.0f;
        impl_->negativeFaceCurrent = 1.0f;
        impl_->morphSorrowTarget = (name == "sad") ? 1.0f : 0.0f;
        impl_->morphAngryTarget = (name == "angry") ? 1.0f : 0.0f;
        impl_->morphSorrowCurrent = impl_->morphSorrowTarget;
        impl_->morphAngryCurrent = impl_->morphAngryTarget;
        return true;
    }
    return false;
}

void Model::toggleSmile() {
    if (!impl_) return;
    impl_->emotionActive = false;
    impl_->emotionCurrent = 0.0f;
    impl_->emotionIntensity = 0.0f;
    impl_->emotionFrame = 0;
    impl_->negativeFaceFrame = -1;
    impl_->negativeFaceTarget = 0.0f;
    impl_->negativeFaceCurrent = 0.0f;
    impl_->morphSorrowTarget = 0.0f;
    impl_->morphAngryTarget = 0.0f;
    impl_->morphJoyTarget = 0.0f;
    impl_->forcedFace = -1;
    impl_->smile = !impl_->smile;
    impl_->morphJoyTarget = impl_->smile ? 1.0f : 0.0f;
    beginFaceTransition(*impl_, impl_->smile ? 2 : 0);
}

void Model::triggerBlink(float timeSeconds) {
    if (!impl_) return;
    impl_->forcedFace = -1;
    impl_->blinkUntil = timeSeconds + 0.18f;
    impl_->faceFrame = 1;
    impl_->faceFrameB = 1;
    impl_->faceMix = 1.0f;
    impl_->faceTransition = false;
}

const char* Model::faceName() const {
    if (!impl_) return "open";
    if (impl_->negativeFaceFrame >= 0 && impl_->negativeFaceCurrent > 0.01f) {
        return impl_->negativeFaceFrame == 0 ? "sad" : "angry";
    }
    if (impl_->faceFrame == 1 && !impl_->faceTransition) return "blink";
    if (impl_->emotionActive && impl_->emotionFrame == 2) return "smile";
    int frame = impl_->faceTransition ? impl_->faceFrameB : impl_->faceFrame;
    if (frame == 2) return "smile";
    return "open";
}

const char* Model::faceMode() const {
    if (!impl_) return "auto";
    if (impl_->forcedFace == 0) return "open";
    if (impl_->forcedFace == 1) return "blink";
    if (impl_->forcedFace == 2) return "smile";
    return "auto";
}

void Model::setSpeaking(bool speaking, float level) {
    if (!impl_) return;
    impl_->speaking = bool(speaking) && impl_->speakingMouthEnabled;
    impl_->speakingLevel = std::clamp(level, 0.0f, 1.0f);
    if (!impl_->speaking) impl_->speakingLevelCurrent = 0.0f;
}

float Model::mouthOpen() const {
    return impl_ ? impl_->speakingBlend : 0.0f;
}

bool Model::applyEmotion(const std::string& emotion, float intensity,
                         float attackMs, float releaseMs) {
    if (!impl_) return false;
    std::string name;
    name.reserve(emotion.size());
    for (char c : emotion) {
        name.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(c))));
    }
    if (name.empty()) return false;

    // The base atlas has only open / blink / smile. Positive emotions drive a
    // 0..1 blend from neutral (0) to smile (2); the optional negative strip
    // overlays sad/angry on top of the same base face. This is still an atlas
    // blend, not a morph-target facial rig.
    bool positive = (name == "happy" || name == "joy" || name == "excited" ||
                     name == "smile" || name == "laugh" || name == "curious" ||
                     name == "thinking" || name == "interested");
    bool neutral = (name == "neutral" || name == "calm" || name == "idle");
    bool negative = (name == "sad" || name == "angry" || name == "tired" ||
                     name == "sleepy" || name == "bored");
    if (!positive && !neutral && !negative) return false;

    const float target = std::clamp(intensity, 0.0f, 1.0f);
    impl_->emotion = name;
    impl_->emotionIntensity = target;
    impl_->emotionAttack = std::clamp(attackMs / 1000.0f, 0.04f, 2.0f);
    impl_->emotionRelease = std::clamp(releaseMs / 1000.0f, 0.04f, 2.0f);
    impl_->forcedFace = -1;
    impl_->smile = false;

    int negFrame = -1;
    if (name == "sad" || name == "tired" || name == "sleepy" || name == "bored") {
        negFrame = 0;
    } else if (name == "angry") {
        negFrame = 1;
    }
    if (negFrame >= 0) {
        impl_->negativeFaceFrame = negFrame;
        impl_->negativeFaceTarget = target;
    } else {
        impl_->negativeFaceTarget = 0.0f;
    }
    // Route B morph weights. These are targets for the CPU blend and only
    // cost anything when the loaded model actually carries the semantic
    // targets (the VRoid sample does; the current whale-girl atlas does not).
    impl_->morphSorrowTarget = (name == "sad" || name == "tired" ||
                                name == "sleepy" || name == "bored") ? target : 0.0f;
    impl_->morphAngryTarget = (name == "angry") ? target : 0.0f;
    impl_->morphJoyTarget = positive ? target : 0.0f;

    // Keep the smile overlay alive while a previously positive emotion is
    // releasing, even if the new target is negative/neutral.
    if (positive && (target > 0.001f || impl_->emotionCurrent > 0.001f)) {
        impl_->emotionFrame = 2;
        impl_->emotionActive = true;
    } else if (impl_->emotionCurrent > 0.001f) {
        impl_->emotionFrame = 2;
        impl_->emotionActive = true;
    } else {
        impl_->emotionFrame = 0;
        impl_->emotionActive = false;
    }
    return true;
}

bool Model::applyGazeLean(float gazeX, float gazeY, float gazeWeight,
                          float leanX, float leanY, float leanWeight) {
    if (!impl_) return false;
    const bool gazeOn = gazeWeight > 0.001f;
    const bool leanOn = leanWeight > 0.001f;
    // A zero weight means "release this layer": drop x/y targets too, so the
    // smoothed bone offset returns to the sampled animation pose instead of
    // holding a stale direction at zero weight.
    impl_->gazeX = gazeOn ? std::clamp(gazeX, -1.0f, 1.0f) : 0.0f;
    impl_->gazeY = gazeOn ? std::clamp(gazeY, -1.0f, 1.0f) : 0.0f;
    impl_->gazeWeight = std::clamp(gazeWeight, 0.0f, 1.0f);
    impl_->leanX = leanOn ? std::clamp(leanX, -1.0f, 1.0f) : 0.0f;
    impl_->leanY = leanOn ? std::clamp(leanY, -1.0f, 1.0f) : 0.0f;
    impl_->leanWeight = std::clamp(leanWeight, 0.0f, 1.0f);
    return true;
}

const char* Model::emotionName() const {
    return impl_ ? impl_->emotion.c_str() : "neutral";
}

float Model::emotionIntensity() const {
    return impl_ ? impl_->emotionCurrent : 0.0f;
}

void Model::shutdown() {
    for (Impl* cached : cache_) delete cached;
    cache_.clear();
    impl_ = nullptr;
}

bool Model::load(const std::string& path) {
    // A model already loaded in this context is reused as-is. Switching then
    // changes only the active Impl pointer: no window/context teardown, no
    // shader or buffer churn, and no blank frame.
    for (Impl* cached : cache_) {
        if (cached && cached->loaded && cached->sourcePath == path) {
            impl_ = cached;
            return true;
        }
    }

    Impl* previous = impl_;
    Impl* next = new Impl();
    impl_ = next;
    if (!loadImpl(path)) {
        impl_ = previous;
        delete next;
        return false;
    }
    cache_.push_back(next);
    impl_ = next;
    return true;
}

bool Model::loadImpl(const std::string& path) {
    Impl& m = *impl_;
    // Keep the shader program across in-place reloads. The shader source is
    // identical for all models, so deleting/recreating it only makes the
    // driver retain another program allocation on every switch.
    m.shutdown(true);
    m.bufferViews.clear();
    m.accessors.clear();
    m.bin.clear();
    m.imageUris.clear();
    m.sourcePath = path;
    m.triangleCount = 0;
    m.morphTargetCount = 0;
    m.activeClip = 0;
    m.springSpecs.clear();
    m.springs.clear();
    m.vrmLoaded = false;
    m.modelYaw = 0.0f;
    GLint maxVertexUniforms = 0;
    glGetIntegerv(GL_MAX_VERTEX_UNIFORM_COMPONENTS, &maxVertexUniforms);
    SDL_Log("GL vertex uniform components: %d (128 joint matrices need %d)",
            (int)maxVertexUniforms, 128 * 16);
    if (maxVertexUniforms > 0 && maxVertexUniforms < 128 * 16) {
        SDL_Log("Warning: 128-joint uniform array exceeds GL limit; route-B skinning may fail on this GPU");
    }
    m.motionX = 0.0f;
    m.motionY = 0.0f;
    m.lastUpdateTime = -1.0f;
    m.springEnabled = true;
    m.freezeAnimation = false;
    m.emotionTrace = false;
    m.nextEmotionTrace = 0.0f;
    m.gazeX = 0.0f;
    m.gazeY = 0.0f;
    m.gazeWeight = 0.0f;
    m.leanX = 0.0f;
    m.leanY = 0.0f;
    m.leanWeight = 0.0f;
    m.gazeXCurrent = 0.0f;
    m.gazeYCurrent = 0.0f;
    m.gazeWeightCurrent = 0.0f;
    m.leanXCurrent = 0.0f;
    m.leanYCurrent = 0.0f;
    m.leanWeightCurrent = 0.0f;
    m.poseAttack = 0.18f;
    m.poseRelease = 0.42f;
    m.poseTrace = false;
    m.poseTraceAccum = 0.0f;
    if (const char* poseTrace = std::getenv("WHALE3D_POSE_TRACE")) {
        m.poseTrace = std::strcmp(poseTrace, "0") != 0;
    }
    m.gazeHeadOzz = -1;
    m.gazeNeckOzz = -1;
    m.leanSpineOzz = -1;
    m.leanChestOzz = -1;
    if (const char* spring = std::getenv("WHALE3D_SPRING")) {
        m.springEnabled = std::strcmp(spring, "0") != 0;
    }
    if (const char* freeze = std::getenv("WHALE3D_FREEZE")) {
        m.freezeAnimation = std::strcmp(freeze, "0") != 0;
    }
    if (const char* mouth = std::getenv("WHALE3D_SPEAK_MOUTH")) {
        m.speakingMouthEnabled = std::strcmp(mouth, "0") != 0;
    }
    if (const char* fade = std::getenv("WHALE3D_CLIP_FADE_MS")) {
        m.clipFadeDurationMs = std::max(0.0f, static_cast<float>(std::atof(fade)));
    }
    if (const char* trace = std::getenv("WHALE3D_EMOTION_TRACE")) {
        m.emotionTrace = std::strcmp(trace, "0") != 0;
    }
#ifdef WHALE3D_USE_OZZ
    m.ozzReady = false;
    m.ozzError.clear();
    m.ozzSkeleton.reset();
    m.ozzIdle.reset();
    m.ozzWalk.reset();
    m.ozzContext.reset();
    m.ozzContextPrev.reset();
    m.ozzLocals.clear();
    m.ozzLocalsPrev.clear();
    m.ozzModels.clear();
    m.skinToOzz.clear();
#endif
    m.error.clear();
    m.faceFrame = 0;
    m.faceFrameB = 0;
    m.faceMix = 1.0f;
    m.faceTransition = false;
    m.forcedFace = -1;
    m.smile = false;
    m.negativeFaceFrame = -1;
    m.negativeFaceTarget = 0.0f;
    m.negativeFaceCurrent = 0.0f;
    m.morphSorrowTarget = 0.0f;
    m.morphAngryTarget = 0.0f;
    m.morphJoyTarget = 0.0f;
    m.morphSorrowCurrent = 0.0f;
    m.morphAngryCurrent = 0.0f;
    m.morphJoyCurrent = 0.0f;
    m.nextBlink = 2.0f;
    m.blinkUntil = -1.0f;

    if (!m.gl.load()) {
        m.error = "failed to load OpenGL entry points";
        return false;
    }

    bool ok = false;
    std::vector<uint8_t> file = readFile(path, ok);
    if (!ok) {
        m.error = "cannot open " + path;
        return false;
    }

    std::string jsonText;
    std::vector<uint8_t> bin;
    if (!parseGLB(file, jsonText, bin, m.error)) return false;
    m.bin = std::move(bin);

    nlohmann::json j;
    try {
        j = nlohmann::json::parse(jsonText);
    } catch (const std::exception& e) {
        m.error = std::string("JSON parse: ") + e.what();
        return false;
    }

    // bufferViews / accessors
    if (j.contains("bufferViews")) {
        for (const auto& v : j["bufferViews"]) {
            BufferView bv;
            bv.byteOffset = v.value("byteOffset", 0);
            bv.byteLength = v.value("byteLength", 0);
            bv.byteStride = v.value("byteStride", 0);
            m.bufferViews.push_back(bv);
        }
    }
    if (j.contains("accessors")) {
        for (const auto& a : j["accessors"]) {
            Accessor ac;
            ac.bufferView = a.value("bufferView", -1);
            ac.byteOffset = a.value("byteOffset", 0);
            ac.componentType = a.value("componentType", 0);
            ac.count = a.value("count", 0);
            ac.type = a.value("type", "");
            ac.normalized = a.value("normalized", false);
            m.accessors.push_back(ac);
        }
    }

    // program
    if (!m.program) {
        m.program = makeProgram(m.gl, kModelVS, kModelFS);
        if (!m.program) {
            m.error = "model shader program failed";
            return false;
        }
    }
    m.uMVP = m.gl.getUniformLocation(m.program, "uMVP");
    m.uModel = m.gl.getUniformLocation(m.program, "uModel");
    m.uJoints = m.gl.getUniformLocation(m.program, "uJoints");
    m.uSkinned = m.gl.getUniformLocation(m.program, "uSkinned");
    m.uBaseColor = m.gl.getUniformLocation(m.program, "uBaseColor");
    m.uTex = m.gl.getUniformLocation(m.program, "uTex");
    m.uUseTex = m.gl.getUniformLocation(m.program, "uUseTex");
    m.uFaceFrame = m.gl.getUniformLocation(m.program, "uFaceFrame");
    m.uFaceFrameB = m.gl.getUniformLocation(m.program, "uFaceFrameB");
    m.uFaceMix = m.gl.getUniformLocation(m.program, "uFaceMix");
    m.uFaceAtlas = m.gl.getUniformLocation(m.program, "uFaceAtlas");
    m.uFaceNegTex = m.gl.getUniformLocation(m.program, "uFaceNegTex");
    m.uHasNegTex = m.gl.getUniformLocation(m.program, "uHasNegTex");
    m.uNegFace = m.gl.getUniformLocation(m.program, "uNegFace");
    m.uNegMix = m.gl.getUniformLocation(m.program, "uNegMix");
    m.uSpeakBlend = m.gl.getUniformLocation(m.program, "uSpeakBlend");
    m.uLightDir = m.gl.getUniformLocation(m.program, "uLightDir");

    // images -> GL textures
    if (j.contains("images")) {
        for (size_t i = 0; i < j["images"].size(); ++i) {
            const auto& img = j["images"][i];
            std::vector<uint8_t> bytes;
            if (img.contains("bufferView")) {
                int vi = img["bufferView"];
                if (vi < 0 || vi >= (int)m.bufferViews.size()) {
                    m.error = "image bufferView out of range";
                    return false;
                }
                const BufferView& bv = m.bufferViews[vi];
                if (bv.byteOffset + bv.byteLength > m.bin.size()) {
                    m.error = "image bufferView out of range";
                    return false;
                }
                bytes.assign(m.bin.begin() + (ptrdiff_t)bv.byteOffset,
                             m.bin.begin() + (ptrdiff_t)(bv.byteOffset + bv.byteLength));
            } else if (img.contains("uri")) {
                m.error = "external/data-URI images are not supported yet";
                return false;
            } else {
                m.error = "image has no bufferView or uri";
                return false;
            }

            // The GLB embeds a snapshot of the atlas. Face frame 3 (the
            // dedicated mouth-open frame) was added to the external PNG after
            // the GLB was authored, so prefer the sibling atlas file when it
            // exists. Without this override the runtime samples the old blank
            // fourth frame and the face turns white at high speaking levels.
            if (img.value("name", "") == "atlas" && !path.empty()) {
                const size_t slash = path.find_last_of("/\\");
                const std::string dir = (slash == std::string::npos)
                    ? std::string() : path.substr(0, slash + 1);
                const std::string external = dir + "_whale_girl_atlas.png";
                std::ifstream f(external, std::ios::binary);
                if (f.good()) {
                    bytes.assign(std::istreambuf_iterator<char>(f),
                                 std::istreambuf_iterator<char>());
                    SDL_Log("Atlas override: %s", external.c_str());
                }
            }

            int w = 0, h = 0, comps = 0;
            stbi_set_flip_vertically_on_load(0);
            unsigned char* pixels = stbi_load_from_memory(
                bytes.data(), (int)bytes.size(), &w, &h, &comps, 4);
            if (!pixels) {
                m.error = "stb_image failed to decode embedded image";
                return false;
            }
            // Older packages ship the original three-face atlas whose fourth
            // cell is blank. Detect that here so a missing/old external atlas
            // degrades to "no mouth overlay" instead of a white face when
            // someone runs the new exe against the old asset.
            if (img.value("name", "") == "atlas" && w > 0 && h > 0 && w % 4 == 0) {
                const int fw = w / 4;
                size_t nearWhite = 0;
                size_t sampled = 0;
                for (int y = 0; y < h; y += 2) {
                    for (int x = 0; x < fw; x += 2) {
                        const unsigned char* p =
                            pixels + (size_t)(y * w + fw * 3 + x) * 4;
                        ++sampled;
                        if (p[0] > 245 && p[1] > 245 && p[2] > 245) ++nearWhite;
                    }
                }
                if (sampled > 0 && nearWhite * 100 >= sampled * 99) {
                    m.atlasHasMouthFrame = false;
                    SDL_Log("Atlas mouth frame: missing/blank, mouth overlay disabled");
                }
            }
            GLuint tex = 0;
            glGenTextures(1, &tex);
            glBindTexture(GL_TEXTURE_2D, tex);
            glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA,
                         GL_UNSIGNED_BYTE, pixels);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
            // No mip chain: a desktop pet stays close to the camera, and this
            // saves GPU memory on driver heaps that keep private bytes high.
            glBindTexture(GL_TEXTURE_2D, 0);
            stbi_image_free(pixels);
            m.imageTextures.push_back(tex);
        }
    }

    // v3.3 route A: optional negative-expression strip next to the GLB.
    // It is deliberately an external sidecar so old packages and old GLBs
    // still load with the original atlas only.
    {
        size_t slash = path.find_last_of("/\\");
        std::string negPath = (slash == std::string::npos)
            ? std::string("_whale_girl_face_neg.png")
            : path.substr(0, slash + 1) + "_whale_girl_face_neg.png";
        int nw = 0, nh = 0, nc = 0;
        stbi_set_flip_vertically_on_load(0);
        unsigned char* pixels = stbi_load(negPath.c_str(), &nw, &nh, &nc, 4);
        if (pixels) {
            GLuint tex = 0;
            glGenTextures(1, &tex);
            glBindTexture(GL_TEXTURE_2D, tex);
            glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, nw, nh, 0, GL_RGBA,
                         GL_UNSIGNED_BYTE, pixels);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
            glBindTexture(GL_TEXTURE_2D, 0);
            stbi_image_free(pixels);
            m.faceNegTexture = tex;
            SDL_Log("Negative faces: loaded %s (%dx%d)", negPath.c_str(), nw, nh);
        } else {
            SDL_Log("Negative faces: optional sidecar missing (%s)", negPath.c_str());
        }
    }

    // textures -> GLuint
    if (j.contains("textures")) {
        for (size_t i = 0; i < j["textures"].size(); ++i) {
            int source = j["textures"][i].value("source", -1);
            GLuint tex = 0;
            if (source >= 0 && source < (int)m.imageTextures.size()) {
                tex = m.imageTextures[source];
            }
            m.textureIds.push_back(tex);
        }
    }

    // materials
    if (j.contains("materials")) {
        for (const auto& mat : j["materials"]) {
            Material mmat;
            if (mat.contains("pbrMetallicRoughness")) {
                const auto& pbr = mat["pbrMetallicRoughness"];
                if (pbr.contains("baseColorFactor")) {
                    const auto& c = pbr["baseColorFactor"];
                    for (int k = 0; k < 4 && k < (int)c.size(); ++k) mmat.baseColor[k] = c[k];
                }
                if (pbr.contains("baseColorTexture")) {
                    int ti = pbr["baseColorTexture"].value("index", -1);
                    if (ti >= 0 && ti < (int)m.textureIds.size()) mmat.texture = m.textureIds[ti];
                }
            }
            m.materials.push_back(mmat);
        }
    }

    // meshes
    if (j.contains("meshes")) {
        for (const auto& meshJson : j["meshes"]) {
            Mesh mesh;
            if (!meshJson.contains("primitives")) continue;
            std::vector<std::string> targetNames;
            if (meshJson.contains("extras") && meshJson["extras"].contains("targetNames")) {
                for (const auto& name : meshJson["extras"]["targetNames"]) {
                    targetNames.push_back(name.get<std::string>());
                }
            }
            for (const auto& prim : meshJson["primitives"]) {
                if (targetNames.empty() && prim.contains("extras") &&
                    prim["extras"].contains("targetNames")) {
                    for (const auto& name : prim["extras"]["targetNames"]) {
                        targetNames.push_back(name.get<std::string>());
                    }
                }
                if (prim.value("mode", 4) != 4) {
                    m.error = "only triangle primitives are supported";
                    return false;
                }
                if (prim.contains("targets") && prim["targets"].is_array()) {
                    m.morphTargetCount += (int)prim["targets"].size();
                }
                if (!prim.contains("attributes") || !prim["attributes"].contains("POSITION")) {
                    m.error = "primitive has no POSITION";
                    return false;
                }
                int posAcc = prim["attributes"]["POSITION"];
                if (posAcc < 0 || posAcc >= (int)m.accessors.size()) {
                    m.error = "POSITION accessor out of range";
                    return false;
                }
                const Accessor& pos = m.accessors[posAcc];
                int count = pos.count;
                if (count <= 0) continue;

                std::vector<Vertex> verts((size_t)count);
                for (int i = 0; i < count; ++i) {
                    Vertex v{};
                    v.px = readAccessorFloat(m, pos, i, 0);
                    v.py = readAccessorFloat(m, pos, i, 1);
                    v.pz = readAccessorFloat(m, pos, i, 2);
                    v.nx = 0.0f; v.ny = 1.0f; v.nz = 0.0f;
                    v.u = 0.0f; v.v = 0.0f;
                    v.r = v.g = v.b = v.a = 1.0f;
                    v.w0 = 1.0f; v.w1 = v.w2 = v.w3 = 0.0f;

                    auto attr = [&](const char* name, int& out) {
                        out = -1;
                        if (prim["attributes"].contains(name)) out = prim["attributes"][name];
                    };
                    int nAcc = -1, uvAcc = -1, colAcc = -1, jAcc = -1, wAcc = -1;
                    attr("NORMAL", nAcc);
                    attr("TEXCOORD_0", uvAcc);
                    attr("COLOR_0", colAcc);
                    attr("JOINTS_0", jAcc);
                    attr("WEIGHTS_0", wAcc);

                    if (nAcc >= 0 && nAcc < (int)m.accessors.size()) {
                        const Accessor& a = m.accessors[nAcc];
                        v.nx = readAccessorFloat(m, a, i, 0);
                        v.ny = readAccessorFloat(m, a, i, 1);
                        v.nz = readAccessorFloat(m, a, i, 2);
                    }
                    if (uvAcc >= 0 && uvAcc < (int)m.accessors.size()) {
                        const Accessor& a = m.accessors[uvAcc];
                        v.u = readAccessorFloat(m, a, i, 0);
                        v.v = readAccessorFloat(m, a, i, 1);
                    }
                    if (colAcc >= 0 && colAcc < (int)m.accessors.size()) {
                        const Accessor& a = m.accessors[colAcc];
                        int comps = a.components();
                        v.r = readAccessorFloat(m, a, i, 0);
                        v.g = readAccessorFloat(m, a, i, 1);
                        v.b = readAccessorFloat(m, a, i, 2);
                        v.a = comps >= 4 ? readAccessorFloat(m, a, i, 3) : 1.0f;
                    }
                    if (jAcc >= 0 && jAcc < (int)m.accessors.size()) {
                        const Accessor& a = m.accessors[jAcc];
                        v.j0 = (unsigned char)readAccessorInt(m, a, i, 0);
                        v.j1 = (unsigned char)readAccessorInt(m, a, i, 1);
                        v.j2 = (unsigned char)readAccessorInt(m, a, i, 2);
                        v.j3 = (unsigned char)readAccessorInt(m, a, i, 3);
                    }
                    if (wAcc >= 0 && wAcc < (int)m.accessors.size()) {
                        const Accessor& a = m.accessors[wAcc];
                        v.w0 = readAccessorFloat(m, a, i, 0);
                        v.w1 = readAccessorFloat(m, a, i, 1);
                        v.w2 = readAccessorFloat(m, a, i, 2);
                        v.w3 = readAccessorFloat(m, a, i, 3);
                    }
                    verts[(size_t)i] = v;
                }

                Primitive p;
                p.material = prim.value("material", -1);
                p.morphBase.resize((size_t)count * 3);
                for (int i = 0; i < count; ++i) {
                    p.morphBase[(size_t)i * 3 + 0] = verts[(size_t)i].px;
                    p.morphBase[(size_t)i * 3 + 1] = verts[(size_t)i].py;
                    p.morphBase[(size_t)i * 3 + 2] = verts[(size_t)i].pz;
                }
                if (prim.contains("targets") && prim["targets"].is_array()) {
                    for (int ti = 0; ti < (int)prim["targets"].size(); ++ti) {
                        if (ti >= (int)targetNames.size()) continue;
                        const int semantic = morphSemanticForName(targetNames[(size_t)ti]);
                        if (semantic < 0) continue;
                        const auto& target = prim["targets"][ti];
                        if (!target.contains("POSITION")) continue;
                        int targetAcc = target["POSITION"];
                        if (targetAcc < 0 || targetAcc >= (int)m.accessors.size()) continue;
                        const Accessor& ta = m.accessors[targetAcc];
                        if (ta.count < count) continue;
                        MorphTarget mt;
                        mt.semantic = semantic;
                        mt.delta.resize((size_t)count * 3, 0.0f);
                        for (int i = 0; i < count; ++i) {
                            mt.delta[(size_t)i * 3 + 0] = readAccessorFloat(m, ta, i, 0);
                            mt.delta[(size_t)i * 3 + 1] = readAccessorFloat(m, ta, i, 1);
                            mt.delta[(size_t)i * 3 + 2] = readAccessorFloat(m, ta, i, 2);
                        }
                        p.morphTargets.push_back(std::move(mt));
                    }
                    p.morphScratch = p.morphBase;
                }
                p.useElements = prim.contains("indices");
                std::vector<uint32_t> idx32;
                if (p.useElements) {
                    int idxAcc = prim["indices"];
                    if (idxAcc < 0 || idxAcc >= (int)m.accessors.size()) {
                        m.error = "indices accessor out of range";
                        return false;
                    }
                    const Accessor& ia = m.accessors[idxAcc];
                    idx32.resize((size_t)ia.count);
                    for (int i = 0; i < ia.count; ++i) idx32[(size_t)i] = (uint32_t)readAccessorInt(m, ia, i, 0);
                    p.indexCount = ia.count;
                    p.indexType = (ia.componentType == 5125) ? GL_UNSIGNED_INT
                               : (ia.componentType == 5121) ? GL_UNSIGNED_BYTE
                               : GL_UNSIGNED_SHORT;
                } else {
                    p.indexCount = count;
                }

                m.gl.genVertexArrays(1, &p.vao);
                m.gl.bindVertexArray(p.vao);
                m.gl.genBuffers(1, &p.vbo);
                m.gl.bindBuffer(GL_ARRAY_BUFFER, p.vbo);
                m.gl.bufferData(GL_ARRAY_BUFFER, (GLsizeiptr)(verts.size() * sizeof(Vertex)),
                                verts.data(), GL_STATIC_DRAW);
                if (!p.morphTargets.empty()) {
                    m.gl.genBuffers(1, &p.morphVbo);
                    m.gl.bindBuffer(GL_ARRAY_BUFFER, p.morphVbo);
                    m.gl.bufferData(GL_ARRAY_BUFFER,
                                    (GLsizeiptr)(p.morphBase.size() * sizeof(float)),
                                    p.morphBase.data(), GL_DYNAMIC_DRAW);
                    m.gl.bindBuffer(GL_ARRAY_BUFFER, p.vbo);
                }

                auto attrib = [&](GLuint index, GLint size, GLenum type, GLsizei stride,
                                  size_t offset) {
                    m.gl.enableVertexAttribArray(index);
                    m.gl.vertexAttribPointer(index, size, type, GL_FALSE, stride,
                                             reinterpret_cast<const void*>(offset));
                };
                if (p.morphVbo) {
                    // Route B: position comes from the CPU-blended morph VBO;
                    // all other attributes stay in the interleaved static VBO.
                    m.gl.bindBuffer(GL_ARRAY_BUFFER, p.morphVbo);
                    attrib(0, 3, GL_FLOAT, 0, 0);
                    m.gl.bindBuffer(GL_ARRAY_BUFFER, p.vbo);
                } else {
                    attrib(0, 3, GL_FLOAT, sizeof(Vertex), offsetof(Vertex, px));
                }
                attrib(1, 3, GL_FLOAT, sizeof(Vertex), offsetof(Vertex, nx));
                attrib(2, 2, GL_FLOAT, sizeof(Vertex), offsetof(Vertex, u));
                attrib(3, 4, GL_FLOAT, sizeof(Vertex), offsetof(Vertex, r));
                attrib(4, 4, GL_UNSIGNED_BYTE, sizeof(Vertex), offsetof(Vertex, j0));
                attrib(5, 4, GL_FLOAT, sizeof(Vertex), offsetof(Vertex, w0));

                if (p.useElements) {
                    m.gl.genBuffers(1, &p.ebo);
                    m.gl.bindBuffer(GL_ELEMENT_ARRAY_BUFFER, p.ebo);
                    GLsizeiptr bytes = (GLsizeiptr)(idx32.size() * (p.indexType == GL_UNSIGNED_INT ? 4 : p.indexType == GL_UNSIGNED_BYTE ? 1 : 2));
                    if (p.indexType == GL_UNSIGNED_INT) {
                        m.gl.bufferData(GL_ELEMENT_ARRAY_BUFFER, bytes, idx32.data(), GL_STATIC_DRAW);
                    } else if (p.indexType == GL_UNSIGNED_BYTE) {
                        std::vector<uint8_t> tmp(idx32.begin(), idx32.end());
                        m.gl.bufferData(GL_ELEMENT_ARRAY_BUFFER, bytes, tmp.data(), GL_STATIC_DRAW);
                    } else {
                        std::vector<uint16_t> tmp(idx32.begin(), idx32.end());
                        m.gl.bufferData(GL_ELEMENT_ARRAY_BUFFER, bytes, tmp.data(), GL_STATIC_DRAW);
                    }
                }
                m.gl.bindVertexArray(0);
                m.triangleCount += p.indexCount / 3;
                mesh.primitives.push_back(p);
            }
            m.meshes.push_back(std::move(mesh));
        }
    }
    // Route B models use real UVs + morph targets; do not reinterpret their
    // face texture as the whale-girl four-frame atlas.
    m.faceAtlasMode = (m.morphTargetCount == 0);

    // skins (needs accessors)
    if (j.contains("skins")) {
        for (const auto& sk : j["skins"]) {
            Skin skin;
            if (sk.contains("joints")) {
                for (const auto& jn : sk["joints"]) skin.joints.push_back(jn.get<int>());
            }
            int ibmAcc = sk.value("inverseBindMatrices", -1);
            if (ibmAcc >= 0 && ibmAcc < (int)m.accessors.size()) {
                const Accessor& a = m.accessors[ibmAcc];
                for (int i = 0; i < (int)skin.joints.size(); ++i) {
                    Mat4 mat = matIdentity();
                    for (int k = 0; k < 16; ++k) mat.m[k] = readAccessorFloat(m, a, (size_t)i, k);
                    skin.inverseBind.push_back(mat);
                }
            } else {
                for (size_t i = 0; i < skin.joints.size(); ++i) skin.inverseBind.push_back(matIdentity());
            }
            skin.jointMatrices.resize(skin.joints.size(), matIdentity());
            m.skins.push_back(std::move(skin));
        }
    }

    // nodes
    if (j.contains("nodes")) {
        for (const auto& nj : j["nodes"]) {
            Node n;
            n.name = nj.value("name", "");
            n.mesh = nj.value("mesh", -1);
            n.skin = nj.value("skin", -1);
            if (nj.contains("children")) {
                for (const auto& c : nj["children"]) n.children.push_back(c.get<int>());
            }
            if (nj.contains("matrix")) {
                n.hasMatrix = true;
                for (int k = 0; k < 16; ++k) n.baseLocal.m[k] = nj["matrix"][k].get<float>();
                n.local = n.baseLocal;
            } else {
                if (nj.contains("translation")) {
                    for (int k = 0; k < 3; ++k) n.baseT[k] = nj["translation"][k].get<float>();
                }
                if (nj.contains("rotation")) {
                    for (int k = 0; k < 4; ++k) n.baseR[k] = nj["rotation"][k].get<float>();
                    Quat q = quatNormalize({n.baseR[0], n.baseR[1], n.baseR[2], n.baseR[3]});
                    n.baseR[0] = q.x; n.baseR[1] = q.y; n.baseR[2] = q.z; n.baseR[3] = q.w;
                }
                if (nj.contains("scale")) {
                    for (int k = 0; k < 3; ++k) n.baseS[k] = nj["scale"][k].get<float>();
                }
                n.baseLocal = matMultiply(matTranslate(n.baseT[0], n.baseT[1], n.baseT[2]),
                                          matMultiply(matFromQuat(n.baseR[0], n.baseR[1], n.baseR[2], n.baseR[3]),
                                                      matScale(n.baseS[0], n.baseS[1], n.baseS[2])));
                n.local = n.baseLocal;
            }
            m.nodes.push_back(std::move(n));
        }
        for (size_t i = 0; i < m.nodes.size(); ++i) {
            for (int c : m.nodes[i].children) {
                if (c >= 0 && c < (int)m.nodes.size()) m.nodes[(size_t)c].parent = (int)i;
            }
        }
    }

    parseSpringSpecs(m, j);

    // animations (first one)
    if (j.contains("animations")) {
        for (const auto& aj : j["animations"]) {
            Animation anim;
            if (aj.contains("samplers")) {
                for (const auto& sj : aj["samplers"]) {
                    AnimSampler s;
                    int in = sj.value("input", -1);
                    int out = sj.value("output", -1);
                    if (in < 0 || in >= (int)m.accessors.size() || out < 0 || out >= (int)m.accessors.size()) {
                        continue;
                    }
                    const Accessor& ia = m.accessors[in];
                    const Accessor& oa = m.accessors[out];
                    s.components = oa.components();
                    s.times.resize((size_t)ia.count);
                    for (int i = 0; i < ia.count; ++i) s.times[(size_t)i] = readAccessorFloat(m, ia, (size_t)i, 0);
                    s.values.resize((size_t)oa.count * (size_t)s.components);
                    for (int i = 0; i < oa.count; ++i) {
                        for (int k = 0; k < s.components; ++k) {
                            s.values[(size_t)i * s.components + k] = readAccessorFloat(m, oa, (size_t)i, k);
                        }
                    }
                    if (!s.times.empty()) anim.duration = std::max(anim.duration, s.times.back());
                    anim.samplers.push_back(std::move(s));
                }
            }
            if (aj.contains("channels")) {
                for (const auto& cj : aj["channels"]) {
                    AnimChannel c;
                    c.node = cj["target"].value("node", -1);
                    std::string path = cj["target"].value("path", "");
                    c.path = path == "translation" ? 0 : path == "scale" ? 2 : 1;
                    c.sampler = cj.value("sampler", -1);
                    if (c.node >= 0 && c.sampler >= 0) anim.channels.push_back(c);
                }
            }
            m.animations.push_back(std::move(anim));
        }
    }

#ifdef WHALE3D_USE_OZZ
    if (!buildOzz(m)) {
        SDL_Log("ozz init failed: %s", m.ozzError.c_str());
    } else {
        SDL_Log("ozz ready: %d joints, clips=idle/walk",
                m.ozzSkeleton->num_joints());
    }
    initSprings(m);
#else
    initSprings(m);
#endif

    SDL_Log("Model springs: %d chains, vrm=%d, enabled=%d",
            (int)m.springs.size(), m.vrmLoaded ? 1 : 0, m.springEnabled ? 1 : 0);

    m.loaded = true;
    update(0.0f);
    return true;
}

// ---- animation/global transform update ----
static void computeGlobals(Model::Impl& m) {
    std::function<void(int, const Mat4&)> walk = [&](int idx, const Mat4& parent) {
        if (idx < 0 || idx >= (int)m.nodes.size()) return;
        Node& n = m.nodes[(size_t)idx];
        n.global = matMultiply(parent, n.local);
        for (int c : n.children) walk(c, n.global);
    };
    for (size_t i = 0; i < m.nodes.size(); ++i) {
        if (m.nodes[i].parent < 0) walk((int)i, matIdentity());
    }
}

static void sampleAnimation(Model::Impl& m, Animation& anim, float time) {
    for (auto& n : m.nodes) n.resetLocal();
    if (anim.samplers.empty() || anim.channels.empty()) return;

    float t = anim.duration > 0.0f ? std::fmod(time, anim.duration) : 0.0f;
    for (const auto& ch : anim.channels) {
        if (ch.sampler < 0 || ch.sampler >= (int)anim.samplers.size()) continue;
        if (ch.node < 0 || ch.node >= (int)m.nodes.size()) continue;
        const AnimSampler& s = anim.samplers[(size_t)ch.sampler];
        if (s.times.empty() || s.components <= 0) continue;

        size_t i0 = 0;
        if (t <= s.times.front()) {
            i0 = 0;
        } else if (t >= s.times.back()) {
            i0 = s.times.size() - 1;
        } else {
            while (i0 + 1 < s.times.size() && s.times[i0 + 1] <= t) ++i0;
        }
        size_t i1 = std::min(i0 + 1, s.times.size() - 1);
        float u = (i1 == i0) ? 0.0f : (t - s.times[i0]) / (s.times[i1] - s.times[i0]);
        Node& n = m.nodes[(size_t)ch.node];

        if (ch.path == 1 && s.components == 4) {
            size_t o0 = i0 * 4, o1 = i1 * 4;
            Quat q0{s.values[o0], s.values[o0 + 1], s.values[o0 + 2], s.values[o0 + 3]};
            Quat q1{s.values[o1], s.values[o1 + 1], s.values[o1 + 2], s.values[o1 + 3]};
            Quat q = quatSlerp(q0, q1, u);
            n.r[0] = q.x; n.r[1] = q.y; n.r[2] = q.z; n.r[3] = q.w;
        } else if (s.components >= 3) {
            for (int k = 0; k < 3; ++k) {
                float v = s.values[i0 * s.components + k] * (1.0f - u) +
                          s.values[i1 * s.components + k] * u;
                if (ch.path == 0) n.t[k] = v;
                else if (ch.path == 2) n.s[k] = v;
            }
        }
        n.recompose();
    }
}

#ifdef WHALE3D_USE_OZZ
static Mat4 matFromOzz(const ozz::math::Float4x4& src) {
    Mat4 r{};
    std::memcpy(r.m, &src.cols[0], sizeof(r.m));
    return r;
}

static void applySpringBones(Model::Impl& m, float timeSeconds, float dt) {
    if (!m.springEnabled || m.springs.empty() || !m.ozzReady) return;
    if (dt <= 0.0f) return;
    dt = std::min(dt, 0.05f);

    for (auto& spring : m.springs) {
        // Two angular degrees of freedom: forward/back (X) and side (Z).
        // Window motion is the inertial input; the tiny sine is breathing.
        float targetX = std::clamp(-m.motionY * 0.018f + std::sin(timeSeconds * 1.10f + spring.phase) * spring.amplitude,
                                   -0.30f, 0.30f) + spring.gravity;
        float targetZ = std::clamp(m.motionX * 0.018f + std::sin(timeSeconds * 0.85f + spring.phase + 0.8f) * spring.amplitude * 0.8f,
                                   -0.32f, 0.32f);

        float ax = -spring.stiffness * (spring.angleX - targetX) - spring.drag * spring.velocityX;
        float az = -spring.stiffness * (spring.angleZ - targetZ) - spring.drag * spring.velocityZ;
        spring.velocityX += ax * dt;
        spring.velocityZ += az * dt;
        spring.angleX += spring.velocityX * dt;
        spring.angleZ += spring.velocityZ * dt;
        spring.angleX = std::clamp(spring.angleX, -0.30f, 0.30f);
        spring.angleZ = std::clamp(spring.angleZ, -0.32f, 0.32f);

        if (spring.rootOzz < 0 || spring.tipOzz < 0 ||
            spring.rootOzz >= (int)m.ozzModels.size() ||
            spring.tipOzz >= (int)m.ozzModels.size()) {
            continue;
        }
        const ozz::math::Float4x4 oldRoot = m.ozzModels[(size_t)spring.rootOzz];
        const ozz::math::Float4x4 oldTip = m.ozzModels[(size_t)spring.tipOzz];
        const ozz::math::Float4x4 rotation =
            ozz::math::Float4x4::FromAxisAngle(ozz::math::Float3(1, 0, 0), spring.angleX) *
            ozz::math::Float4x4::FromAxisAngle(ozz::math::Float3(0, 0, 1), spring.angleZ);
        const ozz::math::Float4x4 newRoot = oldRoot * rotation;
        const ozz::math::Float4x4 relative = ozz::math::Invert(oldRoot) * oldTip;
        m.ozzModels[(size_t)spring.rootOzz] = newRoot;
        m.ozzModels[(size_t)spring.tipOzz] = newRoot * relative;
    }
}

static bool sampleOzzClip(Model::Impl& m, const ozz::animation::Animation* clip,
                          ozz::animation::SamplingJob::Context* context,
                          ozz::vector<ozz::math::SoaTransform>& output,
                          float timeSeconds) {
    if (!clip || !context || output.empty()) return false;
    const float duration = clip->duration();
    if (duration <= 0.0f) return false;
    const float sampleTime = m.freezeAnimation ? 0.0f : timeSeconds;
    float ratio = std::fmod(sampleTime, duration) / duration;
    if (ratio < 0.0f) ratio += 1.0f;

    ozz::animation::SamplingJob sampling;
    sampling.animation = clip;
    sampling.context = context;
    sampling.ratio = ratio;
    sampling.output = ozz::make_span(output);
    return sampling.Run();
}

static bool updateOzz(Model::Impl& m, float timeSeconds, float dt) {
    const ozz::animation::Animation* clip =
        (m.activeClip == 1 && m.ozzWalk) ? m.ozzWalk.get() : m.ozzIdle.get();
    if (!clip || !m.ozzContext || m.ozzModels.empty() || m.ozzLocals.empty()) return false;
    if (clip->duration() <= 0.0f) return false;
    if (!sampleOzzClip(m, clip, m.ozzContext.get(), m.ozzLocals, timeSeconds)) return false;

    // Crossfade the two authored clips in local space before skinning. This is
    // a real sampled blend (translation/scale lerp, rotation nlerp), not a
    // delayed hard switch. Action/expression states currently have no clips,
    // so they still route through the base clip without a second sample.
    if (m.previousClip >= 0 && m.clipFadeDurationMs > 0.0f &&
        m.clipFadeElapsedMs < m.clipFadeDurationMs) {
        const ozz::animation::Animation* previous =
            (m.previousClip == 1 && m.ozzWalk) ? m.ozzWalk.get() : m.ozzIdle.get();
        if (previous && previous != clip && m.ozzContextPrev && !m.ozzLocalsPrev.empty() &&
            sampleOzzClip(m, previous, m.ozzContextPrev.get(), m.ozzLocalsPrev, timeSeconds)) {
            const float weight = std::clamp(
                m.clipFadeElapsedMs / m.clipFadeDurationMs, 0.0f, 1.0f);
            const auto alpha = ozz::math::simd_float4::Load1(weight);
            for (size_t i = 0; i < m.ozzLocals.size() && i < m.ozzLocalsPrev.size(); ++i) {
                const auto& from = m.ozzLocalsPrev[i];
                auto& to = m.ozzLocals[i];
                to.translation = ozz::math::Lerp(from.translation, to.translation, alpha);
                to.rotation = ozz::math::NLerp(from.rotation, to.rotation, alpha);
                to.scale = ozz::math::Lerp(from.scale, to.scale, alpha);
            }
        }
        m.clipFadeElapsedMs += dt * 1000.0f;
        if (m.clipFadeElapsedMs >= m.clipFadeDurationMs) {
            m.previousClip = -1;
            m.clipFadeElapsedMs = 0.0f;
            SDL_Log("clip fade end: %s", m.activeClip == 1 ? "walk" : "idle");
        }
    } else if (m.clipFadeDurationMs <= 0.0f) {
        m.previousClip = -1;
    }

    applyPoseOffsets(m, timeSeconds);

    ozz::animation::LocalToModelJob localToModel;
    localToModel.skeleton = m.ozzSkeleton.get();
    localToModel.input = ozz::make_span(m.ozzLocals);
    localToModel.output = ozz::make_span(m.ozzModels);
    if (!localToModel.Run()) return false;

    applySpringBones(m, timeSeconds, dt);

    for (auto& skin : m.skins) {
        for (size_t j = 0; j < skin.joints.size() && j < m.skinToOzz.size(); ++j) {
            int s = m.skinToOzz[j];
            if (s < 0 || s >= (int)m.ozzModels.size() || j >= skin.inverseBind.size()) continue;
            Mat4 model = matFromOzz(m.ozzModels[(size_t)s]);
            skin.jointMatrices[j] = matMultiply(model, skin.inverseBind[j]);
        }
    }
    return true;
}
#endif

static void updateEmotion(Model::Impl& m, float dt) {
    if (!m.emotionActive) return;
    const float target = m.emotionIntensity;
    const float rate = (target >= m.emotionCurrent) ? m.emotionAttack : m.emotionRelease;
    const float step = (rate > 0.001f) ? (dt / rate) : 1.0f;
    const float delta = target - m.emotionCurrent;
    if (std::fabs(delta) <= step) {
        m.emotionCurrent = target;
    } else {
        m.emotionCurrent += (delta > 0.0f) ? step : -step;
    }
    if (m.emotionCurrent <= 0.003f && target <= 0.003f) {
        m.emotionCurrent = 0.0f;
        m.emotionFrame = 0;
        m.emotionActive = false;
    }
}

static void updateNegativeFace(Model::Impl& m, float dt) {
    if (m.negativeFaceFrame < 0) return;
    const float target = m.negativeFaceTarget;
    const float rate = (target >= m.negativeFaceCurrent)
        ? m.emotionAttack : m.emotionRelease;
    const float step = (rate > 0.001f) ? (dt / rate) : 1.0f;
    const float delta = target - m.negativeFaceCurrent;
    if (std::fabs(delta) <= step) {
        m.negativeFaceCurrent = target;
    } else {
        m.negativeFaceCurrent += (delta > 0.0f) ? step : -step;
    }
    if (m.negativeFaceCurrent <= 0.003f && target <= 0.003f) {
        m.negativeFaceCurrent = 0.0f;
        m.negativeFaceFrame = -1;
    }
}

static void updateMorphFace(Model::Impl& m, float dt) {
    if (m.morphTargetCount == 0) return;
    auto approach = [dt](float current, float target, float attack, float release) {
        const float delta = target - current;
        if (std::fabs(delta) <= 0.0001f) return target;
        const float rate = (delta > 0.0f) ? attack : release;
        const float step = (rate > 0.001f) ? (dt / rate) : 1.0f;
        if (std::fabs(delta) <= step) return target;
        return current + ((delta > 0.0f) ? step : -step);
    };
    m.morphSorrowCurrent = approach(m.morphSorrowCurrent, m.morphSorrowTarget,
                                    m.emotionAttack, m.emotionRelease);
    m.morphAngryCurrent = approach(m.morphAngryCurrent, m.morphAngryTarget,
                                   m.emotionAttack, m.emotionRelease);
    m.morphJoyCurrent = approach(m.morphJoyCurrent, m.morphJoyTarget,
                                 m.emotionAttack, m.emotionRelease);
}

static void setArkitWeight(float* weights, const char* name, float value) {
    const int semantic = morphSemanticForName(name);
    if (semantic >= kArkitBase && semantic < kSemanticCount) {
        weights[semantic] = value;
    }
}

static void uploadMorphVertices(Model::Impl& m) {
    if (m.morphTargetCount == 0 || !m.gl.bufferSubData) return;
    float weights[kSemanticCount] = {};
    const float sorrow = m.morphSorrowCurrent;
    const float angry = m.morphAngryCurrent;
    const float joy = m.morphJoyCurrent;
    weights[0] = sorrow * 0.55f;
    weights[4] = sorrow * 0.75f;
    weights[5] = sorrow * 0.85f;
    weights[6] = sorrow * 0.80f;
    weights[1] = angry * 0.55f;
    weights[7] = angry * 0.80f;
    weights[8] = angry * 0.85f;
    weights[9] = angry * 0.70f;
    weights[2] = joy * 0.55f;
    weights[10] = joy * 0.55f;
    weights[11] = joy * 0.85f;
    weights[12] = joy * 0.85f;
    weights[3] = m.speakingBlend;

    // Dedicated rebuild: 52 ARKit targets. The values are the project presets
    // from docs/route-b-face-contract.json, not a second artistic interpretation.
    setArkitWeight(weights, "BrowInnerUp", sorrow * 0.80f);
    setArkitWeight(weights, "MouthFrownLeft", sorrow * 0.80f);
    setArkitWeight(weights, "MouthFrownRight", sorrow * 0.80f);
    setArkitWeight(weights, "EyeSquintLeft", sorrow * 0.45f);
    setArkitWeight(weights, "EyeSquintRight", sorrow * 0.45f);
    setArkitWeight(weights, "BrowDownLeft", angry * 0.90f);
    setArkitWeight(weights, "BrowDownRight", angry * 0.90f);
    setArkitWeight(weights, "EyeSquintLeft", std::max(weights[kArkitBase + 18],
                                                      angry * 0.70f));
    setArkitWeight(weights, "EyeSquintRight", std::max(weights[kArkitBase + 19],
                                                       angry * 0.70f));
    setArkitWeight(weights, "MouthPressLeft", angry * 0.40f);
    setArkitWeight(weights, "MouthPressRight", angry * 0.40f);
    setArkitWeight(weights, "NoseSneerLeft", angry * 0.20f);
    setArkitWeight(weights, "NoseSneerRight", angry * 0.20f);
    setArkitWeight(weights, "MouthSmileLeft", joy * 0.80f);
    setArkitWeight(weights, "MouthSmileRight", joy * 0.80f);
    setArkitWeight(weights, "CheekSquintLeft", joy * 0.60f);
    setArkitWeight(weights, "CheekSquintRight", joy * 0.60f);
    setArkitWeight(weights, "EyeSquintLeft", std::max(weights[kArkitBase + 18],
                                                      joy * 0.40f));
    setArkitWeight(weights, "EyeSquintRight", std::max(weights[kArkitBase + 19],
                                                       joy * 0.40f));
    setArkitWeight(weights, "JawOpen", m.speakingBlend);
    setArkitWeight(weights, "MouthFunnel", m.speakingBlend * 0.15f);
    for (auto& mesh : m.meshes) {
        for (auto& p : mesh.primitives) {
            if (p.morphVbo == 0 || p.morphBase.empty()) continue;
            const size_t count = p.morphBase.size() / 3;
            if (p.morphScratch.size() != p.morphBase.size()) {
                p.morphScratch = p.morphBase;
            } else {
                std::memcpy(p.morphScratch.data(), p.morphBase.data(),
                            p.morphBase.size() * sizeof(float));
            }
            for (const auto& target : p.morphTargets) {
                const float weight = weights[target.semantic];
                if (std::fabs(weight) < 0.0001f) continue;
                const size_t n = std::min(count, target.delta.size() / 3);
                for (size_t i = 0; i < n * 3; ++i) {
                    p.morphScratch[i] += weight * target.delta[i];
                }
            }
            m.gl.bindBuffer(GL_ARRAY_BUFFER, p.morphVbo);
            m.gl.bufferSubData(GL_ARRAY_BUFFER, 0,
                               (GLsizeiptr)(p.morphScratch.size() * sizeof(float)),
                               p.morphScratch.data());
        }
    }
}

static void updatePose(Model::Impl& m, float dt) {
    if (dt <= 0.0f) return;
    auto approach = [dt](float current, float target, float attack, float release) {
        const float delta = target - current;
        if (std::fabs(delta) <= 0.0001f) return target;
        const float rate = (delta > 0.0f) ? attack : release;
        const float step = (rate > 0.001f) ? (dt / rate) : 1.0f;
        if (std::fabs(delta) <= step) return target;
        return current + ((delta > 0.0f) ? step : -step);
    };

    // v3.2 step 5b: gaze/lean enter and release through short linear envelopes.
    // The same 180 / 420 ms defaults as the face envelope keep the body from
    // snapping when a pose packet arrives or an empty packet clears it.
    m.gazeXCurrent = approach(m.gazeXCurrent, m.gazeX, m.poseAttack, m.poseRelease);
    m.gazeYCurrent = approach(m.gazeYCurrent, m.gazeY, m.poseAttack, m.poseRelease);
    m.gazeWeightCurrent = approach(m.gazeWeightCurrent, m.gazeWeight,
                                   m.poseAttack, m.poseRelease);
    m.leanXCurrent = approach(m.leanXCurrent, m.leanX, m.poseAttack, m.poseRelease);
    m.leanYCurrent = approach(m.leanYCurrent, m.leanY, m.poseAttack, m.poseRelease);
    m.leanWeightCurrent = approach(m.leanWeightCurrent, m.leanWeight,
                                   m.poseAttack, m.poseRelease);

    if (m.gazeWeightCurrent <= 0.001f) {
        m.gazeWeightCurrent = 0.0f;
        m.gazeXCurrent = 0.0f;
        m.gazeYCurrent = 0.0f;
    }
    if (m.leanWeightCurrent <= 0.001f) {
        m.leanWeightCurrent = 0.0f;
        m.leanXCurrent = 0.0f;
        m.leanYCurrent = 0.0f;
    }
    if (m.poseTrace) {
        m.poseTraceAccum += dt;
        if (m.poseTraceAccum >= 0.1f) {
            m.poseTraceAccum = 0.0f;
            SDL_Log("PoseTrace gaze=(%.3f,%.3f)@%.3f lean=(%.3f,%.3f)@%.3f",
                    m.gazeXCurrent, m.gazeYCurrent, m.gazeWeightCurrent,
                    m.leanXCurrent, m.leanYCurrent, m.leanWeightCurrent);
        }
    }
}

static void updateFace(Model::Impl& m, float timeSeconds, float dt) {
    if (m.faceTransition) {
        // 0.16 s cross-fade between the two blend frames. It is deliberately
        // shorter than a human blink and longer than one frame at 60 Hz.
        m.speakingBlend += (0.0f - m.speakingBlend) *
            std::min(1.0f, dt * 12.0f);
        m.faceMix += dt / 0.16f;
        if (m.faceMix >= 1.0f) {
            m.faceMix = 1.0f;
            m.faceFrame = m.faceFrameB;
            m.faceTransition = false;
        }
        return;
    }
    if (m.forcedFace >= 0) {
        m.speakingBlend += (0.0f - m.speakingBlend) *
            std::min(1.0f, dt * 12.0f);
        m.faceFrame = m.forcedFace;
        return;
    }
    if (timeSeconds >= m.nextBlink && timeSeconds > m.blinkUntil) {
        m.blinkUntil = timeSeconds + 0.18f;
        m.nextBlink = timeSeconds + 3.2f;
    }
    const bool blinking = timeSeconds < m.blinkUntil;
    m.faceFrame = blinking ? 1 : (m.smile ? 2 : 0);
    const float targetLevel = (m.speaking && !m.freezeAnimation)
        ? m.speakingLevel : 0.0f;
    m.speakingLevelCurrent += (targetLevel - m.speakingLevelCurrent) *
        std::min(1.0f, dt * 18.0f);
    // v3.3: the RMS envelope is the main driver. The small 5.5 Hz flutter
    // only avoids a frozen-looking mouth on sustained vowels; it is not
    // phoneme lip-sync and still uses only atlas frames 0 and 3.
    const float base = 0.05f + 0.85f * m.speakingLevelCurrent;
    const float flutter = 0.05f * m.speakingLevelCurrent *
        (0.5f + 0.5f * std::sin(timeSeconds * 2.0f * 3.14159265f * 5.5f));
    const float target = (m.speaking && !m.freezeAnimation)
        ? (base + flutter) : 0.0f;
    const float rate = target > m.speakingBlend ? 26.0f : 12.0f;
    m.speakingBlend += (target - m.speakingBlend) *
        std::min(1.0f, dt * rate);
}

void Model::update(float timeSeconds) {
    if (!impl_) return;
    Impl& m = *impl_;
    if (!m.loaded) return;
    float dt = 0.016f;
    if (m.lastUpdateTime >= 0.0f && timeSeconds > m.lastUpdateTime) {
        dt = std::clamp(timeSeconds - m.lastUpdateTime, 0.001f, 0.05f);
    }
    m.lastUpdateTime = timeSeconds;
    updateEmotion(m, dt);
    updateNegativeFace(m, dt);
    updatePose(m, dt);
    if (m.emotionTrace && timeSeconds >= m.nextEmotionTrace) {
        SDL_Log("EmotionTrace t=%.3f current=%.4f target=%.4f active=%d",
                timeSeconds, m.emotionCurrent, m.emotionIntensity,
                m.emotionActive ? 1 : 0);
        m.nextEmotionTrace = timeSeconds + 0.01f;
    }
    updateFace(m, timeSeconds, dt);
    updateMorphFace(m, dt);
    uploadMorphVertices(m);
#ifdef WHALE3D_USE_OZZ
    if (m.useOzz && m.ozzReady && updateOzz(m, timeSeconds, dt)) return;
#endif
    if (!m.animations.empty()) {
        sampleAnimation(m, m.animations.front(), timeSeconds);
    } else {
        for (auto& n : m.nodes) n.resetLocal();
    }
    applyPoseOffsetsSelf(m, timeSeconds);
    computeGlobals(m);

    for (auto& skin : m.skins) {
        for (size_t j = 0; j < skin.joints.size(); ++j) {
            int ni = skin.joints[j];
            if (ni >= 0 && ni < (int)m.nodes.size() && j < skin.inverseBind.size()) {
                skin.jointMatrices[j] = matMultiply(m.nodes[(size_t)ni].global, skin.inverseBind[j]);
            }
        }
    }
}

void Model::draw(const float viewProjection[16]) {
    if (!impl_) return;
    Impl& m = *impl_;
    if (!m.loaded || !m.program) return;

    Mat4 viewProj = matFromArray(viewProjection);
    m.gl.useProgram(m.program);
    m.gl.uniform3f(m.uLightDir, -0.45f, 0.75f, 0.65f);
    m.gl.uniform1i(m.uTex, 0);
    int faceA = m.faceFrame;
    int faceB = m.faceTransition ? m.faceFrameB : m.faceFrame;
    float faceBlend = m.faceTransition ? m.faceMix : 1.0f;
    if (m.emotionActive && m.emotionFrame == 2 &&
        faceA != 1 && faceB != 1) {
        // Amplitude: neutral atlas frame 0 -> smile atlas frame 2. If a blink
        // is in progress, leave the blink frame alone.
        faceA = 0;
        faceB = 2;
        faceBlend = m.emotionCurrent;
    }
    if (m.speaking && m.atlasHasMouthFrame && m.speakingBlend > 0.0f &&
        faceA != 1 && faceB != 1) {
        // v3.3 amplitude mouth. Frame 3 is a dedicated mouth-open frame built
        // from frame 0 (same open eyes) plus a scaled mouth patch, so the eyes
        // no longer move with the mouth. The RMS envelope drives the opening
        // with attack/release; frame 3 is still an atlas frame, not a
        // BlendShape or phoneme lip-sync.
        faceA = 0;
        faceB = 3;
        faceBlend = m.speakingBlend;
    }
    m.gl.uniform1i(m.uFaceFrame, faceA);
    m.gl.uniform1i(m.uFaceFrameB, faceB);
    m.gl.uniform1f(m.uFaceMix, faceBlend);
    m.gl.uniform1i(m.uFaceAtlas, m.faceAtlasMode ? 1 : 0);

    const int hasNegTex = m.faceNegTexture != 0 ? 1 : 0;
    const int negFrame = m.negativeFaceFrame >= 0 ? m.negativeFaceFrame : 0;
    const float negMix = hasNegTex ? m.negativeFaceCurrent : 0.0f;
    m.gl.uniform1i(m.uHasNegTex, hasNegTex);
    m.gl.uniform1i(m.uNegFace, negFrame);
    m.gl.uniform1f(m.uNegMix, negMix);
    m.gl.uniform1f(m.uSpeakBlend, m.speakingBlend);
    m.gl.uniform1i(m.uFaceNegTex, 1);
    if (hasNegTex) {
        m.gl.activeTexture(GL_TEXTURE1);
        glBindTexture(GL_TEXTURE_2D, m.faceNegTexture);
        m.gl.activeTexture(GL_TEXTURE0);
    }

    const Mat4 rootTransform = matRotateY(m.modelYaw);
    for (const auto& node : m.nodes) {
        if (node.mesh < 0 || node.mesh >= (int)m.meshes.size()) continue;
        bool skinned = node.skin >= 0 && node.skin < (int)m.skins.size();
        Mat4 model = skinned ? rootTransform : matMultiply(rootTransform, node.global);
        Mat4 mvp = matMultiply(viewProj, model);
        m.gl.uniformMatrix4fv(m.uMVP, 1, GL_FALSE, mvp.m);
        m.gl.uniformMatrix4fv(m.uModel, 1, GL_FALSE, model.m);
        m.gl.uniform1i(m.uSkinned, skinned ? 1 : 0);
        if (skinned) {
            const Skin& skin = m.skins[(size_t)node.skin];
            if (!skin.jointMatrices.empty()) {
                m.gl.uniformMatrix4fv(m.uJoints,
                                      (GLsizei)std::min<size_t>(skin.jointMatrices.size(), 128),
                                      GL_FALSE, skin.jointMatrices[0].m);
            }
        }

        const Mesh& mesh = m.meshes[(size_t)node.mesh];
        for (const auto& p : mesh.primitives) {
            if (p.material >= 0 && p.material < (int)m.materials.size()) {
                const Material& mm = m.materials[(size_t)p.material];
                m.gl.uniform4f(m.uBaseColor, mm.baseColor[0], mm.baseColor[1],
                               mm.baseColor[2], mm.baseColor[3]);
                m.gl.uniform1i(m.uUseTex, mm.texture ? 1 : 0);
                if (mm.texture) {
                    m.gl.activeTexture(GL_TEXTURE0);
                    glBindTexture(GL_TEXTURE_2D, mm.texture);
                }
            } else {
                m.gl.uniform4f(m.uBaseColor, 1, 1, 1, 1);
                m.gl.uniform1i(m.uUseTex, 0);
            }
            m.gl.bindVertexArray(p.vao);
            if (p.useElements) {
                glDrawElements(GL_TRIANGLES, p.indexCount, p.indexType, nullptr);
            } else {
                glDrawArrays(GL_TRIANGLES, 0, p.indexCount);
            }
        }
    }
    m.gl.bindVertexArray(0);
}
