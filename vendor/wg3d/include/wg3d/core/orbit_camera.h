#pragma once

// Orbit control: the first real consumer of InputState. Kept out of Camera so
// the camera stays data; this turns input into a camera pose and nothing else.
// Deterministic by construction: no clock, no randomness, no wall time.

#include <algorithm>
#include <cmath>
#include <limits>

#include "input.h"
#include "../scene.h"

struct OrbitCamera {
    wg::Vec3 target{0.0f, 1.0f, 0.0f};
    float yaw = 0.0f;        // radians, around +Y
    float pitch = 0.15f;     // radians, clamped
    float distance = 4.6f;
    float minPitch = -1.2f;
    float maxPitch = 1.2f;
    float minDistance = 1.0f;
    float maxDistance = 12.0f;
    float rotateSpeed = 1.8f;   // radians per second per unit axis
    float zoomSpeed = 2.0f;

    // keys: 0/1 = yaw -,/+ ; 2/3 = pitch -,/+ ; wheel = scroll delta
    void update(const InputState& in, float dt, int keyYawNeg, int keyYawPos,
                int keyPitchNeg, int keyPitchPos, float wheel) {
        // 0.191: non-finite frame delta or wheel used to poison yaw/pitch/
        // distance with NaN; inverted or non-finite bounds made std::clamp
        // violate its precondition. Ignore non-finite input, skip non-finite
        // steps and clamp to a normalised finite range.
        if (!std::isfinite(dt) || !std::isfinite(wheel)) return;
        const bool rotFinite = std::isfinite(rotateSpeed);
        const float yawStep = rotFinite
                                  ? in.axis(keyYawNeg, keyYawPos) * rotateSpeed * dt
                                  : 0.0f;
        const float pitchStep = rotFinite
                                    ? in.axis(keyPitchNeg, keyPitchPos) * rotateSpeed * dt
                                    : 0.0f;
        // v0.204: a finite speed and a huge finite dt/wheel overflowed the
        // float product to +/-Inf before the isfinite() guards, so yaw/pitch/
        // zoom were silently ignored instead of wrapping or clamping. Keep the
        // float product for normal ranges (bit-identical) and fall back to the
        // double product only when it overflowed.
        if (rotFinite) {
            const double yawStepD =
                static_cast<double>(in.axis(keyYawNeg, keyYawPos)) *
                static_cast<double>(rotateSpeed) * static_cast<double>(dt);
            const double yawUsed =
                std::isfinite(yawStep) ? static_cast<double>(yawStep) : yawStepD;
            if (std::isfinite(yawUsed)) {
                // v0.200: a finite yawStep (e.g. 1.8e38 with a huge frame delta)
                // could still overflow `yaw += yawStep` to Inf, making sin/cos in
                // eye() NaN. Accumulate in double and wrap to (-pi, pi].
                const double twoPi = 6.283185307179586476925286766559;
                const double pi = 3.1415926535897932384626433832795;
                const double stepMod =
                    std::fmod(yawUsed, twoPi);
                const double baseYaw = std::isfinite(yaw) ? static_cast<double>(yaw) : 0.0;
                double next = std::fmod(baseYaw + stepMod, twoPi);
                if (next > pi) next -= twoPi;
                else if (next <= -pi) next += twoPi;
                yaw = static_cast<float>(next);
            }
        }
        // v0.202: non-finite pitch/distance bounds skipped the clamp entirely
        // (the old `isfinite(lo) && isfinite(hi)` guard), so a huge finite
        // pitchStep or zoomStep could overflow the field to Inf and make
        // eye()'s sin/cos NaN. Fall back to the documented defaults when the
        // bounds are non-finite and accumulate/clamp in double.
        float pitchLo = std::min(minPitch, maxPitch);
        float pitchHi = std::max(minPitch, maxPitch);
        if (!std::isfinite(pitchLo) || !std::isfinite(pitchHi)) {
            pitchLo = -1.2f;
            pitchHi = 1.2f;
        }
        double nextPitch = std::isfinite(pitch) ? static_cast<double>(pitch) : 0.15;
        if (rotFinite) {
            double pitchStepUsed = 0.0;
            bool hasPitchStep = false;
            if (std::isfinite(pitchStep)) {
                pitchStepUsed = static_cast<double>(pitchStep);
                hasPitchStep = true;
            } else {
                const double pitchStepD =
                    static_cast<double>(in.axis(keyPitchNeg, keyPitchPos)) *
                    static_cast<double>(rotateSpeed) * static_cast<double>(dt);
                if (std::isfinite(pitchStepD)) {
                    pitchStepUsed = pitchStepD;
                    hasPitchStep = true;
                }
            }
            if (hasPitchStep) nextPitch += pitchStepUsed;
        }
        if (!std::isfinite(nextPitch)) {
            nextPitch = pitchStep > 0.0f ? static_cast<double>(pitchHi)
                                         : static_cast<double>(pitchLo);
        }
        pitch = static_cast<float>(
            std::clamp(nextPitch, static_cast<double>(pitchLo),
                       static_cast<double>(pitchHi)));

        const float zoomStep = wheel * zoomSpeed;
        double zoomUsed = 0.0;
        bool hasZoom = false;
        if (std::isfinite(zoomSpeed)) {
            if (std::isfinite(zoomStep)) {
                zoomUsed = static_cast<double>(zoomStep);
                hasZoom = true;
            } else {
                const double zoomStepD =
                    static_cast<double>(wheel) * static_cast<double>(zoomSpeed);
                if (std::isfinite(zoomStepD)) {
                    zoomUsed = zoomStepD;
                    hasZoom = true;
                }
            }
        }
        float distLo = std::min(minDistance, maxDistance);
        float distHi = std::max(minDistance, maxDistance);
        if (!std::isfinite(distLo) || !std::isfinite(distHi)) {
            distLo = 1.0f;
            distHi = 12.0f;
        }
        double nextDist = std::isfinite(distance) ? static_cast<double>(distance) : 4.6;
        if (hasZoom) nextDist -= zoomUsed;
        if (!std::isfinite(nextDist)) {
            nextDist = zoomUsed > 0.0 ? static_cast<double>(distLo)
                                      : static_cast<double>(distHi);
        }
        distance = static_cast<float>(
            std::clamp(nextDist, static_cast<double>(distLo),
                       static_cast<double>(distHi)));
    }

    wg::Vec3 eye() const {
        // v0.202: keep eye() finite even if a caller hand-wrote a bad yaw/
        // pitch/distance into the public fields without calling update().
        // v0.203: target is a public field too; a non-finite component
        // propagated straight into eye()/applyTo(), and a finite huge target
        // plus a finite huge distance overflowed the float sum to +/-Inf.
        const float safeYaw = std::isfinite(yaw) ? yaw : 0.0f;
        const float safePitch = std::isfinite(pitch) ? pitch : 0.15f;
        const float safeDistance = std::isfinite(distance) ? distance : 4.6f;
        const float tx = std::isfinite(target.x) ? target.x : 0.0f;
        const float ty = std::isfinite(target.y) ? target.y : 1.0f;
        const float tz = std::isfinite(target.z) ? target.z : 0.0f;
        const float cp = std::cos(safePitch);
        const double ex = static_cast<double>(tx) +
                          static_cast<double>(safeDistance) *
                              static_cast<double>(std::sin(safeYaw)) *
                              static_cast<double>(cp);
        const double ey = static_cast<double>(ty) +
                          static_cast<double>(safeDistance) *
                              static_cast<double>(std::sin(safePitch));
        const double ez = static_cast<double>(tz) +
                          static_cast<double>(safeDistance) *
                              static_cast<double>(std::cos(safeYaw)) *
                              static_cast<double>(cp);
        const double maxFloat =
            static_cast<double>(std::numeric_limits<float>::max());
        auto saturate = [maxFloat](double v) -> float {
            if (!std::isfinite(v)) return 0.0f;
            if (v > maxFloat) return std::numeric_limits<float>::max();
            if (v < -maxFloat) return -std::numeric_limits<float>::max();
            return static_cast<float>(v);
        };
        return wg::Vec3{saturate(ex), saturate(ey), saturate(ez)};
    }

    // Writes the pose into a scene camera; center/up stay authored by the camera.
    void applyTo(Camera& cam) const {
        cam.eye = eye();
        cam.center = wg::Vec3{std::isfinite(target.x) ? target.x : 0.0f,
                              std::isfinite(target.y) ? target.y : 1.0f,
                              std::isfinite(target.z) ? target.z : 0.0f};
        cam.up = wg::Vec3{0.0f, 1.0f, 0.0f};
    }
};
