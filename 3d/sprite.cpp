#include "sprite.h"
#include "render_device.h"

#include <SDL3/SDL.h>
#include <GL/gl.h>

#include "sprite_manifest.h"
#include "third_party/stb_image.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

#ifndef GL_ARRAY_BUFFER
#define GL_ARRAY_BUFFER 0x8892
#endif
#ifndef GL_STATIC_DRAW
#define GL_STATIC_DRAW 0x88E4
#endif
#ifndef GL_FRAGMENT_SHADER
#define GL_FRAGMENT_SHADER 0x8B30
#endif
#ifndef GL_VERTEX_SHADER
#define GL_VERTEX_SHADER 0x8B31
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
#ifndef GL_TEXTURE0
#define GL_TEXTURE0 0x84C0
#endif
#ifndef GL_CLAMP_TO_EDGE
#define GL_CLAMP_TO_EDGE 0x812F
#endif
#ifndef GL_TRIANGLE_STRIP
#define GL_TRIANGLE_STRIP 0x0005
#endif
#ifndef GL_BLEND_SRC_RGB
#define GL_BLEND_SRC_RGB 0x80C9
#endif
#ifndef GL_BLEND_DST_RGB
#define GL_BLEND_DST_RGB 0x80C8
#endif
#ifndef GL_BLEND_SRC_ALPHA
#define GL_BLEND_SRC_ALPHA 0x80CB
#endif
#ifndef GL_BLEND_DST_ALPHA
#define GL_BLEND_DST_ALPHA 0x80CA
#endif
#ifndef GL_ACTIVE_TEXTURE
#define GL_ACTIVE_TEXTURE 0x84E0
#endif
#ifndef GL_TEXTURE_BINDING_2D
#define GL_TEXTURE_BINDING_2D 0x8069
#endif
#ifndef GL_CURRENT_PROGRAM
#define GL_CURRENT_PROGRAM 0x8B8D
#endif
#ifndef GL_VERTEX_ARRAY_BINDING
#define GL_VERTEX_ARRAY_BINDING 0x85B5
#endif

namespace {

const char* kVert = R"(
#version 330 core
layout(location = 0) in vec2 aPos;
layout(location = 1) in vec2 aUv;
uniform vec4 uRect;
uniform vec4 uUvRect;
out vec2 vUv;
void main() {
    gl_Position = vec4(uRect.xy + aPos * uRect.zw, 0.0, 1.0);
    vUv = uUvRect.xy + aUv * uUvRect.zw;
}
)";

const char* kFrag = R"(
#version 330 core
uniform sampler2D uTex;
uniform float uAlpha;
in vec2 vUv;
out vec4 FragColor;
void main() {
    vec4 c = texture(uTex, vUv);
    FragColor = vec4(c.rgb, c.a * uAlpha);
}
)";
}  // namespace

struct SpriteLayer::Impl {
    // v3.3 decouple step 4b: the overlay owns its own device. The card window
    // is a second, unshared GL context, so this must never be shared with the
    // model's device even though both wrap the same entry points.
    RenderDevice dev;
    using Rect = sprite_manifest::CardRect;
    std::unordered_map<std::string, Rect> cards;
    GLuint program = 0;
    GLuint vao = 0;
    GLuint vbo = 0;
    GLuint texture = 0;
    GLint uRect = -1;
    GLint uUvRect = -1;
    GLint uTex = -1;
    GLint uAlpha = -1;
    std::string current;
    std::string error;
    float ttl = 0.0f;
    float age = 0.0f;
    PixelRect lastRect;
    bool ready = false;

    bool active() const { return ready && !current.empty() && age < ttl; }

    void clearGl() {
        if (vbo && dev.api().deleteBuffers) dev.api().deleteBuffers(1, &vbo);
        if (vao && dev.api().deleteVertexArrays) dev.api().deleteVertexArrays(1, &vao);
        if (program && dev.api().deleteProgram) dev.api().deleteProgram(program);
        dev.deleteTexture(texture);
        vbo = vao = program = texture = 0;
        ready = false;
    }

    GLuint compile(GLenum type, const char* src, std::string& err) {
        GLuint shader = dev.api().createShader(type);
        dev.api().shaderSource(shader, 1, &src, nullptr);
        dev.api().compileShader(shader);
        GLint ok = 0;
        dev.api().getShaderiv(shader, GL_COMPILE_STATUS, &ok);
        if (!ok) {
            GLint logLen = 0;
            dev.api().getShaderiv(shader, GL_INFO_LOG_LENGTH, &logLen);
            std::string log(static_cast<size_t>(std::max(0, logLen)), '\0');
            if (logLen > 0) dev.api().getShaderInfoLog(shader, logLen, nullptr, log.data());
            err = "shader compile: " + log;
            dev.api().deleteShader(shader);
            return 0;
        }
        return shader;
    }

    bool buildProgram(std::string& err) {
        GLuint vs = compile(GL_VERTEX_SHADER, kVert, err);
        if (!vs) return false;
        GLuint fs = compile(GL_FRAGMENT_SHADER, kFrag, err);
        if (!fs) {
            dev.api().deleteShader(vs);
            return false;
        }
        program = dev.api().createProgram();
        dev.api().attachShader(program, vs);
        dev.api().attachShader(program, fs);
        dev.api().linkProgram(program);
        dev.api().deleteShader(vs);
        dev.api().deleteShader(fs);
        GLint ok = 0;
        dev.api().getProgramiv(program, GL_LINK_STATUS, &ok);
        if (!ok) {
            GLint logLen = 0;
            dev.api().getProgramiv(program, GL_INFO_LOG_LENGTH, &logLen);
            std::string log(static_cast<size_t>(std::max(0, logLen)), '\0');
            if (logLen > 0) dev.api().getProgramInfoLog(program, logLen, nullptr, log.data());
            err = "program link: " + log;
            dev.api().deleteProgram(program);
            program = 0;
            return false;
        }
        uRect = dev.api().getUniformLocation(program, "uRect");
        uUvRect = dev.api().getUniformLocation(program, "uUvRect");
        uTex = dev.api().getUniformLocation(program, "uTex");
        uAlpha = dev.api().getUniformLocation(program, "uAlpha");
        return true;
    }

    bool buildGeometry() {
        dev.api().genVertexArrays(1, &vao);
        dev.api().bindVertexArray(vao);
        dev.api().genBuffers(1, &vbo);
        dev.api().bindBuffer(GL_ARRAY_BUFFER, vbo);
        // unit quad: x,y,u,v
        const float verts[] = {
            0.0f, 0.0f, 0.0f, 0.0f,
            1.0f, 0.0f, 1.0f, 0.0f,
            1.0f, 1.0f, 1.0f, 1.0f,
            0.0f, 1.0f, 0.0f, 1.0f,
        };
        dev.api().bufferData(GL_ARRAY_BUFFER, sizeof(verts), verts, GL_STATIC_DRAW);
        dev.api().enableVertexAttribArray(0);
        dev.api().vertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 4 * sizeof(float), nullptr);
        dev.api().enableVertexAttribArray(1);
        dev.api().vertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, 4 * sizeof(float),
                               reinterpret_cast<const void*>(2 * sizeof(float)));
        dev.api().bindVertexArray(0);
        return true;
    }

    bool loadAtlas(const std::string& assetBase, std::string& err) {
        const std::string manifestPath = assetBase + "assets/2d_bridge/manifest.json";
        std::ifstream file(manifestPath);
        if (!file) {
            err = "manifest missing: " + manifestPath;
            return false;
        }
        cards.clear();

        std::stringstream buffer;
        buffer << file.rdbuf();
        const std::string manifestText = buffer.str();

        sprite_manifest::Data data;
        if (!sprite_manifest::parseJson(manifestText, data, err)) {
            return false;
        }

        const std::string atlasPath = assetBase + data.sheet_rel;
        int w = 0, h = 0, n = 0;
        stbi_set_flip_vertically_on_load(0);
        unsigned char* pixels = stbi_load(atlasPath.c_str(), &w, &h, &n, 4);
        if (!pixels) {
            err = "atlas decode failed: " + atlasPath;
            return false;
        }
        if (!sprite_manifest::validateAtlasSize(data, w, h, err)) {
            stbi_image_free(pixels);
            return false;
        }

        cards = std::move(data.cards);
        texture = dev.createTexture2D(w, h, pixels);
        stbi_image_free(pixels);
        return true;
    }
};

SpriteLayer::SpriteLayer() : impl_(new Impl()) {}

SpriteLayer::~SpriteLayer() {
    shutdown();
    delete impl_;
}

bool SpriteLayer::init(const std::string& assetBase) {
    if (!impl_) return false;
    impl_->ready = false;
    impl_->error.clear();
    if (!impl_->dev.init()) {
        impl_->error = "missing GL entry point";
        return false;
    }
    if (!impl_->buildProgram(impl_->error)) return false;
    if (!impl_->buildGeometry()) {
        impl_->error = "geometry setup failed";
        return false;
    }
    if (!impl_->loadAtlas(assetBase, impl_->error)) {
        impl_->clearGl();
        impl_->cards.clear();
        impl_->current.clear();
        impl_->ttl = 0.0f;
        impl_->age = 0.0f;
        impl_->lastRect = PixelRect{};
        return false;
    }
    impl_->ready = true;
    return true;
}

void SpriteLayer::shutdown() {
    if (!impl_) return;
    impl_->clearGl();
    impl_->cards.clear();
    impl_->current.clear();
    impl_->ttl = 0.0f;
    impl_->age = 0.0f;
    impl_->lastRect = PixelRect{};
}

bool SpriteLayer::showCard(const std::string& cardId, float ttlMs) {
    if (!impl_ || !impl_->ready || cardId.empty()) return false;
    auto it = impl_->cards.find(cardId);
    if (it == impl_->cards.end()) return false;
    impl_->current = cardId;
    impl_->ttl = std::clamp(ttlMs / 1000.0f, 0.2f, 10.0f);
    impl_->age = 0.0f;
    return true;
}

void SpriteLayer::update(float dtSeconds) {
    if (!impl_ || !impl_->active()) return;
    impl_->age += std::max(0.0f, dtSeconds);
}

void SpriteLayer::draw(int pixelWidth, int pixelHeight) {
    if (!impl_ || !impl_->ready || pixelWidth <= 0 || pixelHeight <= 0 || !impl_->active()) return;
    const auto& rect = impl_->cards[impl_->current];
    const float cardH = std::min(220.0f, pixelHeight * 0.36f);
    const float cardW = cardH * static_cast<float>(rect.w) / static_cast<float>(rect.h);
    const float margin = 12.0f;
    const float px = static_cast<float>(pixelWidth) - cardW - margin;
    const float py = margin;
    const float ndcX = 2.0f * px / pixelWidth - 1.0f;
    const float ndcY = 2.0f * py / pixelHeight - 1.0f;
    const float ndcW = 2.0f * cardW / pixelWidth;
    const float ndcH = 2.0f * cardH / pixelHeight;
    impl_->lastRect.x = static_cast<int>(px);
    impl_->lastRect.y = static_cast<int>(pixelHeight - py - cardH);
    impl_->lastRect.width = static_cast<int>(cardW);
    impl_->lastRect.height = static_cast<int>(cardH);
    const float fadeIn = 0.12f;
    const float fadeOut = 0.12f;
    const float alpha = std::min({1.0f, impl_->age / fadeIn,
                                  (impl_->ttl - impl_->age) / fadeOut});

    // Save the states this overlay changes. The caller may have depth testing
    // off or use a different blend function; restore instead of assuming the
    // model's state.
    const GLboolean depthEnabled = impl_->dev.isEnabled(GL_DEPTH_TEST);
    const GLboolean cullEnabled = impl_->dev.isEnabled(GL_CULL_FACE);
    const GLboolean blendEnabled = impl_->dev.isEnabled(GL_BLEND);
    GLint prevProgram = 0;
    GLint prevVao = 0;
    GLint prevTexture = 0;
    GLint prevActive = GL_TEXTURE0;
    GLint srcRgb = GL_SRC_ALPHA;
    GLint dstRgb = GL_ONE_MINUS_SRC_ALPHA;
    GLint srcAlpha = GL_SRC_ALPHA;
    GLint dstAlpha = GL_ONE_MINUS_SRC_ALPHA;
    impl_->dev.getInteger(GL_CURRENT_PROGRAM, &prevProgram);
    impl_->dev.getInteger(GL_VERTEX_ARRAY_BINDING, &prevVao);
    impl_->dev.getInteger(GL_TEXTURE_BINDING_2D, &prevTexture);
    impl_->dev.getInteger(GL_ACTIVE_TEXTURE, &prevActive);
    impl_->dev.getInteger(GL_BLEND_SRC_RGB, &srcRgb);
    impl_->dev.getInteger(GL_BLEND_DST_RGB, &dstRgb);
    impl_->dev.getInteger(GL_BLEND_SRC_ALPHA, &srcAlpha);
    impl_->dev.getInteger(GL_BLEND_DST_ALPHA, &dstAlpha);

    impl_->dev.api().useProgram(impl_->program);
    impl_->dev.api().uniform4f(impl_->uRect, ndcX, ndcY, ndcW, ndcH);
    impl_->dev.api().uniform4f(impl_->uUvRect, rect.u0, rect.v1,
                        rect.u1 - rect.u0, rect.v0 - rect.v1);
    impl_->dev.api().uniform1f(impl_->uAlpha, std::max(0.0f, alpha));
    impl_->dev.api().activeTexture(GL_TEXTURE0);
    impl_->dev.bindTexture2D(impl_->texture);
    impl_->dev.api().uniform1i(impl_->uTex, 0);
    static bool traced = false;
    if (!traced && std::getenv("WHALE3D_SPRITE_TRACE")) {
        SDL_Log("Sprite draw card=%s active=%d ttl=%.2f age=%.2f "
                "rect=(%d,%d %dx%d) alpha=%.2f tex=%u prog=%u "
                "uRect=%d uTex=%d uAlpha=%d",
                impl_->current.c_str(), impl_->active() ? 1 : 0,
                impl_->ttl, impl_->age, impl_->lastRect.x, impl_->lastRect.y,
                impl_->lastRect.width, impl_->lastRect.height, alpha,
                impl_->texture, impl_->program, impl_->uRect, impl_->uTex,
                impl_->uAlpha);
        traced = true;
    }
    impl_->dev.disable(GL_DEPTH_TEST);
    impl_->dev.disable(GL_CULL_FACE);
    impl_->dev.enable(GL_BLEND);
    impl_->dev.blendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    impl_->dev.api().bindVertexArray(impl_->vao);
    impl_->dev.drawArrays(GL_TRIANGLE_STRIP, 0, 4);
    impl_->dev.api().bindVertexArray(prevVao);
    impl_->dev.api().useProgram(prevProgram);
    impl_->dev.api().activeTexture(prevActive);
    impl_->dev.bindTexture2D((GLuint)prevTexture);
    if (blendEnabled) impl_->dev.enable(GL_BLEND);
    else impl_->dev.disable(GL_BLEND);
    impl_->dev.api().blendFuncSeparate(srcRgb, dstRgb, srcAlpha, dstAlpha);
    if (cullEnabled) impl_->dev.enable(GL_CULL_FACE);
    else impl_->dev.disable(GL_CULL_FACE);
    if (depthEnabled) impl_->dev.enable(GL_DEPTH_TEST);
    else impl_->dev.disable(GL_DEPTH_TEST);
    if (std::getenv("WHALE3D_SPRITE_TRACE")) {
        const GLenum err = impl_->dev.getError();
        if (err != GL_NO_ERROR) SDL_Log("Sprite draw GL error: 0x%x", err);
    }
}

bool SpriteLayer::visible() const {
    return impl_ && impl_->ready && impl_->active();
}

const SpriteLayer::PixelRect& SpriteLayer::lastRect() const {
    static const PixelRect empty;
    return impl_ ? impl_->lastRect : empty;
}

const std::string& SpriteLayer::card() const {
    static const std::string empty;
    return impl_ ? impl_->current : empty;
}

const std::string& SpriteLayer::error() const {
    static const std::string empty;
    return impl_ ? impl_->error : empty;
}
