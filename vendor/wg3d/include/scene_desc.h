#pragma once

// Public data layer for scene.json. This header deliberately has no JSON
// dependency: hosts can construct SceneDesc in code, and loadSceneJson() is
// the only place that pulls in the parser.

#include <cstdint>
#include <string>
#include <vector>

#include "wg3d/version.h"

struct WG3D_EXPERIMENTAL SceneObject {
    std::uint64_t id = 0;            // stable NodeId; 0 = assign on build/load
    std::string name;
    // Empty model = transform-only node (debug/UI/box scenes). Such an object
    // builds a SceneNode with a null renderer; loadSceneJson() still requires a
    // model for JSON-authored assets.
    std::string model;
    std::string clip = "idle";
    std::string face;                // empty = automatic blink/gaze
    float translation[3] = {0, 0, 0};
    float rotationY = 0.0f;
    float scale = 1.0f;
    int material = -1;
    float color[4] = {1, 1, 1, 1};   // per-object material tint
    // A shared model has one pose/animation clock. Setting this true gives the
    // object its own Model instance (and therefore its own clip state) at the
    // cost of a second GPU copy. This is a hint for the host; buildScene()
    // builds nodes but does not clone renderers.
    bool independent = false;
};

// Optional scene-level camera values. fovY is in degrees at the JSON boundary;
// buildScene() converts it to radians on the Scene camera. No value is applied
// unless `present` is true, so hosts keep their existing default camera.
struct WG3D_EXPERIMENTAL SceneCamera {
    bool present = false;
    float fovY = 35.0f;
    float nearZ = 0.1f;
    float farZ = 20.0f;
};

struct WG3D_EXPERIMENTAL SceneDesc {
    std::vector<SceneObject> objects;
    SceneCamera camera;
    std::string error;
};
