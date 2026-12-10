// v3.3 decouple step 1 gate: prove core/math.h is element-for-element
// identical to the two copies it replaced (main.cpp camera math and
// model.cpp skinning math). The reference implementations below are verbatim
// copies of the pre-decouple code; they must never be "improved" here.

#include "../core/math.h"

#include <cmath>
#include <cstdio>
#include <cstring>
#include <initializer_list>

namespace ref {

struct Mat4 { float m[16]; };
struct Quat { float x, y, z, w; };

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
            for (int k = 0; k < 4; ++k) v += a.m[k * 4 + row] * b.m[c * 4 + k];
            r.m[c * 4 + row] = v;
        }
    }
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
        b.x = -b.x; b.y = -b.y; b.z = -b.z; b.w = -b.w;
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

static Mat4 perspective(float fovy, float aspect, float nearZ, float farZ) {
    Mat4 r{};
    float f = 1.0f / std::tan(fovy * 0.5f);
    r.m[0] = f / aspect;
    r.m[5] = f;
    r.m[10] = (farZ + nearZ) / (nearZ - farZ);
    r.m[11] = -1.0f;
    r.m[14] = (2.0f * farZ * nearZ) / (nearZ - farZ);
    return r;
}

static Mat4 lookAt(const float eye[3], const float center[3], const float up[3]) {
    float fx = center[0] - eye[0], fy = center[1] - eye[1], fz = center[2] - eye[2];
    float fl = std::sqrt(fx * fx + fy * fy + fz * fz);
    fx /= fl; fy /= fl; fz /= fl;
    float sx = fy * up[2] - fz * up[1];
    float sy = fz * up[0] - fx * up[2];
    float sz = fx * up[1] - fy * up[0];
    float sl = std::sqrt(sx * sx + sy * sy + sz * sz);
    sx /= sl; sy /= sl; sz /= sl;
    float ux = sy * fz - sz * fy;
    float uy = sz * fx - sx * fz;
    float uz = sx * fy - sy * fx;
    Mat4 r = matIdentity();
    r.m[0] = sx; r.m[4] = sy; r.m[8] = sz;
    r.m[1] = ux; r.m[5] = uy; r.m[9] = uz;
    r.m[2] = -fx; r.m[6] = -fy; r.m[10] = -fz;
    r.m[12] = -(sx * eye[0] + sy * eye[1] + sz * eye[2]);
    r.m[13] = -(ux * eye[0] + uy * eye[1] + uz * eye[2]);
    r.m[14] = (fx * eye[0] + fy * eye[1] + fz * eye[2]);
    return r;
}

}  // namespace ref

namespace {

int failures = 0;

void compare16(const char* name, const float* a, const float* b, float tol = 1e-6f) {
    float worst = 0.0f;
    int worstIndex = -1;
    for (int i = 0; i < 16; ++i) {
        const float d = std::fabs(a[i] - b[i]);
        if (d > worst) { worst = d; worstIndex = i; }
    }
    if (worst > tol) {
        std::printf("FAIL %s: worst diff %.8f at m[%d] (new %.8f ref %.8f)\n",
                    name, worst, worstIndex, a[worstIndex], b[worstIndex]);
        ++failures;
    } else {
        std::printf("ok   %s (max diff %.9f)\n", name, worst);
    }
}

wg::Mat4 randomMat4(int seed) {
    wg::Mat4 r{};
    unsigned int s = (unsigned int)(seed * 2654435761u + 1u);
    for (int i = 0; i < 16; ++i) {
        s = s * 1664525u + 1013904223u;
        r.m[i] = ((float)((s >> 8) & 0xFFFF) / 32768.0f - 1.0f) * 3.0f;
    }
    return r;
}

wg::Quat randomQuat(int seed) {
    wg::Quat q{};
    unsigned int s = (unsigned int)(seed * 2246822519u + 7u);
    for (float* p : {&q.x, &q.y, &q.z, &q.w}) {
        s = s * 1664525u + 1013904223u;
        *p = ((float)((s >> 8) & 0xFFFF) / 32768.0f - 1.0f);
    }
    return wg::quatNormalize(q);
}

ref::Mat4 toRef(const wg::Mat4& w) {
    ref::Mat4 out{};
    std::memcpy(out.m, w.m, sizeof(out.m));
    return out;
}

}  // namespace

int main() {
    // 1) multiply over 64 random pairs
    for (int i = 0; i < 64; ++i) {
        const wg::Mat4 a = randomMat4(i + 1);
        const wg::Mat4 b = randomMat4(i + 101);
        const wg::Mat4 got = wg::matMultiply(a, b);
        const ref::Mat4 want = ref::matMultiply(toRef(a), toRef(b));
        char label[64];
        std::snprintf(label, sizeof(label), "matMultiply pair %d", i);
        compare16(label, got.m, want.m);
    }

    // 2) perspective
    {
        const wg::Mat4 got = wg::matPerspective(35.0f * 3.14159265f / 180.0f, 420.0f / 620.0f, 0.1f, 20.0f);
        const ref::Mat4 want = ref::perspective(35.0f * 3.14159265f / 180.0f, 420.0f / 620.0f, 0.1f, 20.0f);
        compare16("matPerspective", got.m, want.m);
    }

    // 3) lookAt, including the head-closeup camera the app now uses
    {
        const float eyeA[3] = {0.55f, 1.15f, 4.5f};
        const float eyeB[3] = {0.25f, 1.62f, 1.35f};
        const float center[3] = {0.0f, 1.0f, 0.0f};
        const float up[3] = {0.0f, 1.0f, 0.0f};
        const wg::Mat4 gotA = wg::matLookAt(eyeA, center, up);
        const ref::Mat4 wantA = ref::lookAt(eyeA, center, up);
        compare16("matLookAt body", gotA.m, wantA.m);
        const wg::Mat4 gotB = wg::matLookAt(eyeB, center, up);
        const ref::Mat4 wantB = ref::lookAt(eyeB, center, up);
        compare16("matLookAt head", gotB.m, wantB.m);
    }

    // 4) quaternion -> matrix
    for (int i = 0; i < 16; ++i) {
        const wg::Quat q = randomQuat(i + 3);
        const wg::Mat4 got = wg::matFromQuat(q.x, q.y, q.z, q.w);
        const ref::Mat4 want = ref::matFromQuat(q.x, q.y, q.z, q.w);
        char label[64];
        std::snprintf(label, sizeof(label), "matFromQuat %d", i);
        compare16(label, got.m, want.m);
    }

    // 5) slerp, including the near-parallel lerp branch
    for (int i = 0; i < 16; ++i) {
        const wg::Quat a = randomQuat(i + 11);
        wg::Quat b = randomQuat(i + 41);
        if (i % 4 == 0) b = a;                    // identical -> dot = 1
        if (i % 4 == 1) { b.x += 0.001f; b = wg::quatNormalize(b); }  // near-parallel
        if (i % 4 == 2) { b.x = -b.x; b.y = -b.y; b.z = -b.z; b.w = -b.w; }  // negative dot
        for (float t : {0.0f, 0.25f, 0.5f, 1.0f}) {
            const wg::Quat got = wg::quatSlerp(a, b, t);
            const ref::Quat want = ref::quatSlerp({a.x, a.y, a.z, a.w},
                                                 {b.x, b.y, b.z, b.w}, t);
            const float diffs[4] = {
                std::fabs(got.x - want.x), std::fabs(got.y - want.y),
                std::fabs(got.z - want.z), std::fabs(got.w - want.w)};
            const float worst = std::max(std::max(diffs[0], diffs[1]),
                                         std::max(diffs[2], diffs[3]));
            if (worst > 1e-6f) {
                std::printf("FAIL quatSlerp i=%d t=%.2f worst=%.9f\n", i, t, worst);
                ++failures;
            }
        }
    }
    std::printf("ok   quatSlerp (16 cases x 4 t values)\n");

    // 6) layout guard: translation must live at m[12..14]
    {
        const wg::Mat4 t = wg::matTranslate(1.5f, -2.0f, 3.25f);
        if (t.m[12] != 1.5f || t.m[13] != -2.0f || t.m[14] != 3.25f) {
            std::printf("FAIL column-major layout: translation misplaced\n");
            ++failures;
        } else {
            std::printf("ok   column-major layout (m[12..14])\n");
        }
    }

    std::printf(failures == 0 ? "RESULT PASS\n" : "RESULT FAIL\n");
    return failures == 0 ? 0 : 1;
}
