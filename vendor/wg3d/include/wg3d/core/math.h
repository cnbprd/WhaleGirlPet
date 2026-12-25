#pragma once

// v3.3 decouple step 1: one minimal math library for the 3D shell.
//
// Before this header the project carried two independent copies of the same
// column-major matrix code: main.cpp owned camera math (identity / multiply /
// perspective / lookAt) and model.cpp owned skinning math (matIdentity /
// matMultiply / matFromQuat / quatSlerp ...).  Both were column-major with the
// same element order m[c * 4 + row]; this file keeps exactly that layout so
// existing call sites and shader uniforms stay valid.
//
// Deliberately not included: vectors beyond a basic Vec3, SIMD, or anything
// ozz-specific.  ozz still owns its own SIMD types; model.cpp keeps a single
// matFromOzz() bridge at that boundary.

#include <cmath>
#include <cstring>
#include <limits>

namespace wg {

struct Vec3 {
    float x, y, z;
};

inline Vec3 vec3(float x, float y, float z) { return Vec3{x, y, z}; }
inline Vec3 vec3Add(const Vec3& a, const Vec3& b) {
    return Vec3{a.x + b.x, a.y + b.y, a.z + b.z};
}
inline Vec3 vec3Sub(const Vec3& a, const Vec3& b) {
    return Vec3{a.x - b.x, a.y - b.y, a.z - b.z};
}
inline Vec3 vec3Scale(const Vec3& a, float s) { return Vec3{a.x * s, a.y * s, a.z * s}; }
inline float vec3Dot(const Vec3& a, const Vec3& b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}
inline Vec3 vec3Cross(const Vec3& a, const Vec3& b) {
    return Vec3{a.y * b.z - a.z * b.y,
                a.z * b.x - a.x * b.z,
                a.x * b.y - a.y * b.x};
}
inline float vec3Length(const Vec3& a) { return std::sqrt(vec3Dot(a, a)); }
inline Vec3 vec3Normalize(const Vec3& a) {
    // Compute the length in double so large finite vectors (e.g. 1e20) do not
    // overflow the squared sum and silently collapse to (0,0,0) (v0.184).
    const double x = static_cast<double>(a.x);
    const double y = static_cast<double>(a.y);
    const double z = static_cast<double>(a.z);
    const double len = std::sqrt(x * x + y * y + z * z);
    if (!std::isfinite(len) || len < 1e-8) return Vec3{0.0f, 0.0f, 0.0f};
    const double inv = 1.0 / len;
    return Vec3{static_cast<float>(x * inv), static_cast<float>(y * inv),
                static_cast<float>(z * inv)};
}

// Column-major 4x4: element (row, col) lives at m[col * 4 + row].
struct Mat4 {
    float m[16];
};

struct Quat {
    float x, y, z, w;
};

inline Mat4 matIdentity() {
    Mat4 r{};
    r.m[0] = r.m[5] = r.m[10] = r.m[15] = 1.0f;
    return r;
}

inline Mat4 matMultiply(const Mat4& a, const Mat4& b) {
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

inline Mat4 matFromArray(const float* src) {
    // v0.208: a NULL array used to be passed straight to memcpy (crash on the
    // public header-only API). Treat a missing array as the identity matrix,
    // matching the non-finite fallbacks used by the other inline builders.
    if (!src) return matIdentity();
    Mat4 r{};
    std::memcpy(r.m, src, sizeof(r.m));
    return r;
}

inline Mat4 matTranslate(float x, float y, float z) {
    Mat4 r = matIdentity();
    // v0.208: NaN/Inf components used to be written verbatim and poisoned
    // world matrices (SceneNode::updateWorld, draw submissions). Ignore the
    // whole operation when any component is non-finite.
    if (!std::isfinite(x) || !std::isfinite(y) || !std::isfinite(z)) return r;
    r.m[12] = x;
    r.m[13] = y;
    r.m[14] = z;
    return r;
}

inline Mat4 matScale(float x, float y, float z) {
    Mat4 r = matIdentity();
    // v0.208: see matTranslate; non-finite scale collapses/poisons the basis.
    if (!std::isfinite(x) || !std::isfinite(y) || !std::isfinite(z)) return r;
    r.m[0] = x;
    r.m[5] = y;
    r.m[10] = z;
    return r;
}

inline Mat4 matRotateY(float radians) {
    Mat4 r = matIdentity();
    // v0.202: sin/cos(non-finite) produced NaN in the rotation matrix.
    if (!std::isfinite(radians)) return r;
    const float c = std::cos(radians);
    const float s = std::sin(radians);
    r.m[0] = c;
    r.m[2] = -s;
    r.m[8] = s;
    r.m[10] = c;
    return r;
}

inline Mat4 matFromQuat(float x, float y, float z, float w) {
    Mat4 r = matIdentity();
    // v0.202: a large finite quaternion squared to Inf in float (e.g. 1e20)
    // and a non-unit quaternion produced a non-orthonormal / NaN matrix.
    // Normalise in double (only when needed, so unit quats keep the exact
    // legacy bits), and treat non-finite or zero input as identity.
    if (!std::isfinite(x) || !std::isfinite(y) || !std::isfinite(z) ||
        !std::isfinite(w)) {
        return r;
    }
    double qx = x, qy = y, qz = z, qw = w;
    const double len2 = qx * qx + qy * qy + qz * qz + qw * qw;
    if (!(len2 > 0.0) || !std::isfinite(len2)) return r;
    if (std::fabs(len2 - 1.0) > 1e-4) {
        const double inv = 1.0 / std::sqrt(len2);
        qx *= inv; qy *= inv; qz *= inv; qw *= inv;
    }
    x = static_cast<float>(qx);
    y = static_cast<float>(qy);
    z = static_cast<float>(qz);
    w = static_cast<float>(qw);
    const float xx = x * x, yy = y * y, zz = z * z;
    const float xy = x * y, xz = x * z, yz = y * z;
    const float wx = w * x, wy = w * y, wz = w * z;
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

inline Quat quatNormalize(Quat q) {
    // v0.183: normalize in double. Squaring four large finite floats (e.g.
    // 1e20) overflows float to Inf; the old length check then missed the
    // zero case and divided to (0,0,0,0), which silently collapsed a valid
    // rotation to identity downstream.
    const double dx = q.x, dy = q.y, dz = q.z, dw = q.w;
    const double len = std::sqrt(dx * dx + dy * dy + dz * dz + dw * dw);
    if (!std::isfinite(len) || len < 1e-8) return Quat{0.0f, 0.0f, 0.0f, 1.0f};
    return Quat{(float)(dx / len), (float)(dy / len),
                (float)(dz / len), (float)(dw / len)};
}

inline Quat quatSlerp(Quat a, Quat b, float t) {
    // 0.192: non-finite interpolation factors used to turn every component
    // into NaN (or normalize the NaN blend to identity on the parallel
    // branch). Treat an invalid phase as the start of the segment.
    if (!std::isfinite(t)) t = 0.0f;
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
        return quatNormalize(Quat{a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t,
                                  a.z + (b.z - a.z) * t, a.w + (b.w - a.w) * t});
    }
    const float theta0 = std::acos(std::min(1.0f, std::max(-1.0f, dot)));
    const float theta = theta0 * t;
    // v0.203: a finite huge phase (e.g. FLT_MAX) could overflow `theta0 * t`
    // to Inf; sin/cos(Inf) then produced a NaN quaternion (all four
    // components). Fall back to a double/fmod-wrapped angle only when the
    // float product overflowed, so normal phases keep the exact legacy bits.
    if (!std::isfinite(theta)) {
        const double kTwoPi = 6.283185307179586476925286766559;
        const double theta0d =
            std::acos(std::min(1.0, std::max(0.0, static_cast<double>(dot))));
        const double thetaD = std::fmod(theta0d * static_cast<double>(t), kTwoPi);
        const double sinTheta = std::sin(thetaD);
        const double cosTheta = std::cos(thetaD);
        const double sinTheta0 = std::sin(theta0d);
        if (std::fabs(sinTheta0) > 1e-8 &&
            std::isfinite(sinTheta) && std::isfinite(cosTheta)) {
            const double s0 = cosTheta - static_cast<double>(dot) * sinTheta / sinTheta0;
            const double s1 = sinTheta / sinTheta0;
            const Quat q{static_cast<float>(static_cast<double>(a.x) * s0 +
                                            static_cast<double>(b.x) * s1),
                         static_cast<float>(static_cast<double>(a.y) * s0 +
                                            static_cast<double>(b.y) * s1),
                         static_cast<float>(static_cast<double>(a.z) * s0 +
                                            static_cast<double>(b.z) * s1),
                         static_cast<float>(static_cast<double>(a.w) * s0 +
                                            static_cast<double>(b.w) * s1)};
            if (std::isfinite(q.x) && std::isfinite(q.y) &&
                std::isfinite(q.z) && std::isfinite(q.w)) {
                return q;
            }
        }
        return a;
    }
    const float sinTheta = std::sin(theta);
    const float sinTheta0 = std::sin(theta0);
    const float s0 = std::cos(theta) - dot * sinTheta / sinTheta0;
    const float s1 = sinTheta / sinTheta0;
    return Quat{a.x * s0 + b.x * s1, a.y * s0 + b.y * s1,
                a.z * s0 + b.z * s1, a.w * s0 + b.w * s1};
}

// v0.189: projection terms are derived in double and saturated to finite
// float. Valid clip planes near 1 / 3.4e38 or with a tiny relative gap used to
// overflow float intermediates (2*far, far+near) into an Inf projection matrix.
static inline float finiteProjectionTerm(double value) {
    if (!std::isfinite(value)) return 0.0f;
    const double maxFloat = static_cast<double>(3.4028234663852886e+38f);
    if (value > maxFloat) return 3.4028234663852886e+38f;
    if (value < -maxFloat) return -3.4028234663852886e+38f;
    const float result = static_cast<float>(value);
    // v0.204: a tiny finite scale (e.g. 1/(1e38*1e38)) rounded to +0 in
    // float while its sibling axis stayed 1e-38, collapsing the projection to
    // a singular matrix (m[0] == 0). Saturate non-zero underflow to the
    // smallest subnormal of the same sign, mirroring the overflow clamp above.
    if (result == 0.0f && value != 0.0) {
        return std::copysign(std::numeric_limits<float>::denorm_min(), value);
    }
    return result;
}

// Column-major orthographic projection, same clip convention as matPerspective
// (z in [-1,1]). Used by Camera in Orthographic mode.
inline Mat4 matOrthographic(float halfHeight, float aspect, float nearZ, float farZ) {
    if (!(halfHeight > 0.0f) || !std::isfinite(halfHeight)) halfHeight = 1.0f;
    if (!(aspect > 0.0f) || !std::isfinite(aspect)) aspect = 1.0f;
    // v0.200: non-finite clip planes used to make span NaN, bypass the
    // span != 0 guard and emit a collapsed depth row (m10 = m14 = 0). Use
    // the same defaults as matPerspective.
    if (!std::isfinite(nearZ)) nearZ = 0.1f;
    if (!std::isfinite(farZ)) farZ = 100.0f;
    // v0.207: finite but degenerate clip planes (near == far) made span zero
    // and left m10 = m14 = 0 — a collapsed depth row. Fall back to the same
    // defaults instead of emitting a non-invertible projection.
    double span = static_cast<double>(farZ) - static_cast<double>(nearZ);
    if (span == 0.0) {
        nearZ = 0.1f;
        farZ = 100.0f;
        span = static_cast<double>(farZ) - static_cast<double>(nearZ);
    }
    const double halfWidth = static_cast<double>(halfHeight) *
                             static_cast<double>(aspect);
    Mat4 m = matIdentity();
    m.m[0] = finiteProjectionTerm(1.0 / halfWidth);
    m.m[5] = finiteProjectionTerm(1.0 / static_cast<double>(halfHeight));
    m.m[10] = span != 0.0 ? finiteProjectionTerm(-2.0 / span) : 0.0f;
    m.m[12] = 0.0f;
    m.m[13] = 0.0f;
    m.m[14] = span != 0.0
                  ? finiteProjectionTerm(
                        -(static_cast<double>(farZ) + static_cast<double>(nearZ)) / span)
                  : 0.0f;
    m.m[15] = 1.0f;
    return m;
}

inline Mat4 matPerspective(float fovy, float aspect, float nearZ, float farZ) {
    // 0.192: matOrthographic already validates its scale terms, but direct
    // matPerspective callers could pass NaN/0 aspect or fovy and get a
    // collapsed (m0 = m5 = 0) or FLT_MAX-saturated matrix. Non-finite clip
    // planes also zeroed the depth row. Fall back to the camera defaults.
    if (!(fovy > 0.0f && fovy < 3.14159265f) || !std::isfinite(fovy)) {
        fovy = 35.0f * 3.14159265f / 180.0f;
    }
    if (!(aspect > 0.0f) || !std::isfinite(aspect)) aspect = 1.0f;
    if (!std::isfinite(nearZ)) nearZ = 0.1f;
    if (!std::isfinite(farZ)) farZ = 100.0f;
    // v0.207: near == far, near <= 0 or far < near are outside the perspective
    // clip contract. The old code still produced a matrix (zero depth row for
    // near == far, a near plane at the eye for near == 0); fall back to the
    // authored defaults so the result stays a real depth range.
    if (!(nearZ > 0.0f) || !(farZ > nearZ)) {
        nearZ = 0.1f;
        farZ = 100.0f;
    }
    Mat4 r{};
    const double f = 1.0 / std::tan(static_cast<double>(fovy) * 0.5);
    const double span = static_cast<double>(nearZ) - static_cast<double>(farZ);
    r.m[0] = finiteProjectionTerm(f / static_cast<double>(aspect));
    r.m[5] = finiteProjectionTerm(f);
    r.m[10] = span != 0.0
                  ? finiteProjectionTerm(
                        (static_cast<double>(farZ) + static_cast<double>(nearZ)) / span)
                  : 0.0f;
    r.m[11] = -1.0f;
    r.m[14] = span != 0.0
                  ? finiteProjectionTerm(
                        (2.0 * static_cast<double>(farZ) *
                         static_cast<double>(nearZ)) / span)
                  : 0.0f;
    return r;
}

// Right-handed look-at, same semantics as the camera code this replaces.
inline Mat4 matLookAt(const float eye[3], const float center[3], const float up[3]) {
    // v0.208: NULL eye/center/up triples used to dereference at the finite
    // loop below. An undefined view returns identity, like non-finite input.
    if (!eye || !center || !up) return matIdentity();
    // 0.191: non-finite inputs, eye == center (fl == 0) and up collinear with
    // the view direction (sl == 0) used to divide by zero and return an all-NaN
    // view matrix. Return identity for an undefined view and pick a stable
    // fallback up axis for the collinear case.
    for (int i = 0; i < 3; ++i) {
        if (!std::isfinite(eye[i]) || !std::isfinite(center[i]) ||
            !std::isfinite(up[i])) {
            return matIdentity();
        }
    }
    float fx = center[0] - eye[0], fy = center[1] - eye[1], fz = center[2] - eye[2];
    float fl = std::sqrt(fx * fx + fy * fy + fz * fz);
    if (!(fl > 0.0f) || !std::isfinite(fl)) {
        // v0.204: finite eye/center such as 0..1e20 overflow the float squared
        // sum, and opposite FLT_MAX endpoints overflow the float difference,
        // even though the view direction is well-defined. Recompute the basis
        // direction in double; normal inputs keep the exact legacy float path.
        const double dx = static_cast<double>(center[0]) - static_cast<double>(eye[0]);
        const double dy = static_cast<double>(center[1]) - static_cast<double>(eye[1]);
        const double dz = static_cast<double>(center[2]) - static_cast<double>(eye[2]);
        const double dl = std::sqrt(dx * dx + dy * dy + dz * dz);
        if (!(dl > 0.0) || !std::isfinite(dl)) return matIdentity();
        fx = static_cast<float>(dx / dl);
        fy = static_cast<float>(dy / dl);
        fz = static_cast<float>(dz / dl);
    } else {
        fx /= fl; fy /= fl; fz /= fl;
    }
    float sx = fy * up[2] - fz * up[1];
    float sy = fz * up[0] - fx * up[2];
    float sz = fx * up[1] - fy * up[0];
    float sl = std::sqrt(sx * sx + sy * sy + sz * sz);
    if (!(sl > 0.0f) || !std::isfinite(sl)) {
        // v0.204: a finite huge up vector overflowed the float cross product
        // and squared sum, dropping a perfectly valid right vector. Retry in
        // double before falling back to the collinear-up axis chooser.
        const double dsx = static_cast<double>(fy) * up[2] - static_cast<double>(fz) * up[1];
        const double dsy = static_cast<double>(fz) * up[0] - static_cast<double>(fx) * up[2];
        const double dsz = static_cast<double>(fx) * up[1] - static_cast<double>(fy) * up[0];
        const double dsl = std::sqrt(dsx * dsx + dsy * dsy + dsz * dsz);
        if (dsl > 0.0 && std::isfinite(dsl)) {
            sx = static_cast<float>(dsx / dsl);
            sy = static_cast<float>(dsy / dsl);
            sz = static_cast<float>(dsz / dsl);
            sl = 1.0f;
        } else {
            const float ax = (std::fabs(fy) < 0.9f) ? 0.0f : 1.0f;
            const float ay = (std::fabs(fy) < 0.9f) ? 1.0f : 0.0f;
            sx = fy * 0.0f - fz * ay;
            sy = fz * ax - fx * 0.0f;
            sz = fx * ay - fy * ax;
            sl = std::sqrt(sx * sx + sy * sy + sz * sz);
            if (!(sl > 0.0f) || !std::isfinite(sl)) return matIdentity();
        }
    }
    sx /= sl; sy /= sl; sz /= sl;
    const float ux = sy * fz - sz * fy;
    const float uy = sz * fx - sx * fz;
    const float uz = sx * fy - sy * fx;
    Mat4 r = matIdentity();
    r.m[0] = sx; r.m[4] = sy; r.m[8] = sz;
    r.m[1] = ux; r.m[5] = uy; r.m[9] = uz;
    r.m[2] = -fx; r.m[6] = -fy; r.m[10] = -fz;
    r.m[12] = -(sx * eye[0] + sy * eye[1] + sz * eye[2]);
    r.m[13] = -(ux * eye[0] + uy * eye[1] + uz * eye[2]);
    r.m[14] = (fx * eye[0] + fy * eye[1] + fz * eye[2]);
    // v0.200: finite but huge eye/center values can pass the basis/finite
    // checks while the float translation dot overflows to +/-Inf. Return
    // identity rather than an Inf translation column.
    if (!std::isfinite(r.m[12]) || !std::isfinite(r.m[13]) ||
        !std::isfinite(r.m[14])) {
        return matIdentity();
    }
    return r;
}

}  // namespace wg
