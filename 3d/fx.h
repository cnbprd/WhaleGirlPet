// WhaleGirl 2D effects: camera-facing quads drawn after the model pass.
//
// Why here and not in the engine: the engine owns the character and its
// joint/morph state; hearts, rings and speech bubbles are compositing, which
// PLATFORM.md already assigns to the application. One static quad VBO plus
// one shader is all this needs, and it never touches the hit mask because
// the host draws it after the readback request.
#pragma once

#include "render_device.h"

#ifndef GL_ARRAY_BUFFER
#define GL_ARRAY_BUFFER 0x8892
#endif
#ifndef GL_DYNAMIC_DRAW
#define GL_DYNAMIC_DRAW 0x88E8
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
#include "core/math.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <vector>

class FxSystem {
public:
    enum Kind { Circle = 0, Heart = 1, Ring = 2 };

    struct Particle {
        float x, y, z;
        float vx, vy, vz;
        float age = 0.0f;
        float life = 1.0f;
        float size = 0.04f;
        float r = 1.0f, g = 1.0f, b = 1.0f;
        int kind = Circle;
    };

    bool init(RenderDevice& dev) {
        GlApi& a = dev.api();
        if (!a.createShader || !a.createProgram || !a.genBuffers ||
            !a.genVertexArrays || !a.vertexAttribPointer) {
            return false;
        }
        const char* vs = R"(
#version 330 core
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec2 aUV;
layout(location = 2) in vec4 aColor;
layout(location = 3) in float aKind;
uniform mat4 uViewProj;
out vec2 vUV;
out vec4 vColor;
flat out int vKind;
void main() {
    vUV = aUV;
    vColor = aColor;
    vKind = int(aKind + 0.5);
    gl_Position = uViewProj * vec4(aPos, 1.0);
})";
        const char* fs = R"(
#version 330 core
in vec2 vUV;
in vec4 vColor;
flat in int vKind;
out vec4 fragColor;
// Two lobes plus a downward triangle. The implicit heart curve was tried
// first and read as a blob at 13 px, so the shape is explicit here.
float heartField(vec2 p) {
    float a = length(p - vec2(0.33, 0.26)) - 0.34;
    float b = length(p - vec2(-0.33, 0.26)) - 0.34;
    float halfWidth = 0.58 * (p.y + 0.62) / 0.90;
    float c = max(max(abs(p.x) - halfWidth, p.y - 0.26), -0.66 - p.y);
    return min(min(a, b), c);
}
void main() {
    vec2 p = vUV;
    float alpha;
    if (vKind == 1) {
        float f = heartField(p);
        alpha = 1.0 - smoothstep(0.0, 0.06, f);
    } else if (vKind == 2) {
        float d = abs(length(p) - 0.62);
        alpha = 1.0 - smoothstep(0.06, 0.12, d);
    } else {
        float d = length(p);
        alpha = 1.0 - smoothstep(0.55, 0.95, d);
    }
    fragColor = vec4(vColor.rgb, vColor.a * alpha);
})";
        GLuint v = a.createShader(GL_VERTEX_SHADER);
        a.shaderSource(v, 1, &vs, nullptr);
        a.compileShader(v);
        GLint ok = 0;
        a.getShaderiv(v, GL_COMPILE_STATUS, &ok);
        if (!ok) {
            char log[512] = {0};
            a.getShaderInfoLog(v, 511, nullptr, log);
            std::fprintf(stderr, "fx vs: %s\n", log);
            return false;
        }
        GLuint f = a.createShader(GL_FRAGMENT_SHADER);
        a.shaderSource(f, 1, &fs, nullptr);
        a.compileShader(f);
        a.getShaderiv(f, GL_COMPILE_STATUS, &ok);
        if (!ok) {
            char log[512] = {0};
            a.getShaderInfoLog(f, 511, nullptr, log);
            std::fprintf(stderr, "fx fs: %s\n", log);
            return false;
        }
        program_ = a.createProgram();
        a.attachShader(program_, v);
        a.attachShader(program_, f);
        a.linkProgram(program_);
        a.getProgramiv(program_, GL_LINK_STATUS, &ok);
        if (!ok) {
            char log[512] = {0};
            a.getProgramInfoLog(program_, 511, nullptr, log);
            std::fprintf(stderr, "fx link: %s\n", log);
            return false;
        }
        a.deleteShader(v);
        a.deleteShader(f);
        uViewProj_ = a.getUniformLocation(program_, "uViewProj");

        a.genVertexArrays(1, &vao_);
        a.genBuffers(1, &vbo_);
        a.bindVertexArray(vao_);
        a.bindBuffer(GL_ARRAY_BUFFER, vbo_);
        // Capacity for the 256-particle cap: 6 vertices * 10 floats each.
        a.bufferData(GL_ARRAY_BUFFER, 256 * 6 * 10 * sizeof(float),
                     nullptr, GL_DYNAMIC_DRAW);
        const GLsizei stride = 10 * sizeof(float);
        a.vertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, nullptr);
        a.enableVertexAttribArray(0);
        a.vertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, stride,
                              (const void*)(3 * sizeof(float)));
        a.enableVertexAttribArray(1);
        a.vertexAttribPointer(2, 4, GL_FLOAT, GL_FALSE, stride,
                              (const void*)(5 * sizeof(float)));
        a.enableVertexAttribArray(2);
        a.vertexAttribPointer(3, 1, GL_FLOAT, GL_FALSE, stride,
                              (const void*)(9 * sizeof(float)));
        a.enableVertexAttribArray(3);
        a.bindVertexArray(0);
        ready_ = true;
        return true;
    }

    bool ready() const { return ready_; }

    void spawnBurst(float x, float y, float z, int kind, int count,
                    float spread = 0.055f) {
        for (int i = 0; i < count; ++i) {
            Particle p;
            p.x = x + spread * ((float)rand() / (float)RAND_MAX - 0.5f);
            p.y = y + spread * ((float)rand() / (float)RAND_MAX - 0.5f);
            p.z = z + 0.02f * ((float)rand() / (float)RAND_MAX - 0.5f);
            p.vx = spread * 0.6f * ((float)rand() / (float)RAND_MAX - 0.5f);
            p.vy = 0.10f + 0.20f * ((float)rand() / (float)RAND_MAX);
            p.vz = 0.0f;
            p.life = 0.9f + 0.5f * ((float)rand() / (float)RAND_MAX);
            p.size = (kind == Heart ? 0.050f : 0.045f) *
                     (0.85f + 0.4f * ((float)rand() / (float)RAND_MAX));
            p.kind = kind;
            if (kind == Heart) {
                p.r = 1.0f; p.g = 0.45f; p.b = 0.60f;
            } else if (kind == Ring) {
                p.r = 0.55f; p.g = 0.80f; p.b = 1.0f;
            } else {
                p.r = 1.0f; p.g = 0.92f; p.b = 0.55f;
            }
            particles_.push_back(p);
        }
        if (particles_.size() > 256) {
            particles_.erase(particles_.begin(),
                             particles_.begin() + (particles_.size() - 256));
        }
    }

    void update(float dt) {
        dt = std::clamp(dt, 0.0f, 0.1f);
        for (auto& p : particles_) {
            p.age += dt;
            p.x += p.vx * dt;
            p.y += p.vy * dt;
            p.z += p.vz * dt;
            p.vy -= 0.15f * dt;
        }
        particles_.erase(
            std::remove_if(particles_.begin(), particles_.end(),
                           [](const Particle& p) { return p.age >= p.life; }),
            particles_.end());
    }

    int count() const { return (int)particles_.size(); }
    void clear() { particles_.clear(); }

    void draw(RenderDevice& dev, const wg::Mat4& viewProj, const wg::Vec3& eye,
              const wg::Vec3& center, const wg::Vec3& upHint) {
        if (!ready_ || particles_.empty()) return;
        GlApi& a = dev.api();
        const float fx = center.x - eye.x, fy = center.y - eye.y,
                    fz = center.z - eye.z;
        float fl = std::sqrt(fx * fx + fy * fy + fz * fz);
        if (fl < 1e-5f) return;
        const float fwx = fx / fl, fwy = fy / fl, fwz = fz / fl;
        // right = up × forward, then up = forward × right.
        float rx = upHint.y * fwz - upHint.z * fwy;
        float ry = upHint.z * fwx - upHint.x * fwz;
        float rz = upHint.x * fwy - upHint.y * fwx;
        const float rl = std::sqrt(rx * rx + ry * ry + rz * rz);
        if (rl < 1e-5f) return;
        rx /= rl; ry /= rl; rz /= rl;
        const float ux = fwy * rz - fwz * ry;
        const float uy = fwz * rx - fwx * rz;
        const float uz = fwx * ry - fwy * rx;

        std::vector<float> verts;
        verts.reserve(particles_.size() * 6 * 10);
        const float quad[6][2] = {
            {-1.0f, -1.0f}, {1.0f, -1.0f}, {1.0f, 1.0f},
            {-1.0f, -1.0f}, {1.0f, 1.0f}, {-1.0f, 1.0f},
        };
        for (const auto& p : particles_) {
            const float t = p.age / std::max(1e-3f, p.life);
            const float alpha = (1.0f - t) * (1.0f - t);
            const float size = p.size * (1.0f + 0.35f * t);
            for (int i = 0; i < 6; ++i) {
                const float sx = quad[i][0], sy = quad[i][1];
                verts.push_back(p.x + (rx * sx + ux * sy) * size);
                verts.push_back(p.y + (ry * sx + uy * sy) * size);
                verts.push_back(p.z + (rz * sx + uz * sy) * size);
                verts.push_back(sx);
                verts.push_back(sy);
                verts.push_back(p.r);
                verts.push_back(p.g);
                verts.push_back(p.b);
                verts.push_back(alpha);
                verts.push_back((float)p.kind);
            }
        }

        dev.enable(GL_BLEND);
        dev.blendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA,
                              GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
        dev.disable(GL_DEPTH_TEST);
        dev.depthMask(GL_FALSE);
        a.useProgram(program_);
        a.uniformMatrix4fv(uViewProj_, 1, GL_FALSE, viewProj.m);
        a.bindVertexArray(vao_);
        a.bindBuffer(GL_ARRAY_BUFFER, vbo_);
        a.bufferSubData(GL_ARRAY_BUFFER, 0,
                        (GLsizeiptr)(verts.size() * sizeof(float)),
                        verts.data());
        dev.drawArrays(GL_TRIANGLES, 0, (GLint)(verts.size() / 10));
        a.bindVertexArray(0);
        a.useProgram(0);
        dev.depthMask(GL_TRUE);
        dev.enable(GL_DEPTH_TEST);
        dev.disable(GL_BLEND);
    }

private:
    bool ready_ = false;
    GLuint program_ = 0;
    GLuint vao_ = 0;
    GLuint vbo_ = 0;
    GLint uViewProj_ = -1;
    std::vector<Particle> particles_;
};
