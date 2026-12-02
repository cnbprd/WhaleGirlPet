#pragma once

// Orbit control: the first real consumer of InputState. Kept out of Camera so
// the camera stays data; this turns input into a camera pose and nothing else.
// Deterministic by construction: no clock, no randomness, no wall time.

#include <algorithm>
#include <cmath>

#include "core/input.h"
#include "scene.h"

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
        yaw += in.axis(keyYawNeg, keyYawPos) * rotateSpeed * dt;
        pitch += in.axis(keyPitchNeg, keyPitchPos) * rotateSpeed * dt;
        pitch = std::clamp(pitch, minPitch, maxPitch);
        distance -= wheel * zoomSpeed;
        distance = std::clamp(distance, minDistance, maxDistance);
    }

    wg::Vec3 eye() const {
        const float cp = std::cos(pitch);
        return wg::Vec3{target.x + distance * std::sin(yaw) * cp,
                        target.y + distance * std::sin(pitch),
                        target.z + distance * std::cos(yaw) * cp};
    }

    // Writes the pose into a scene camera; center/up stay authored by the camera.
    void applyTo(Camera& cam) const {
        cam.eye = eye();
        cam.center = target;
        cam.up = wg::Vec3{0.0f, 1.0f, 0.0f};
    }
};
