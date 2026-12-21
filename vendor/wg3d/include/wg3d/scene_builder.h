#pragma once

// Runtime scene construction from the public SceneDesc data layer. The engine
// owns node/transform/NodeId wiring; the host owns asset loading and returns a
// non-owning renderer for each model path.

#include <cstddef>
#include <functional>
#include <string>
#include <vector>

#include "wg3d/scene.h"
#include "wg3d/scene_desc.h"
#include "wg3d/version.h"

using SceneModelResolver =
    std::function<MeshRenderer*(const std::string& modelPath)>;

// Object-aware resolver for hosts that may need a different renderer per
// object even when the model path is the same (for example independent pose
// clones of one cooked asset).
using SceneObjectResolver =
    std::function<MeshRenderer*(const SceneObject& object)>;

struct WG3D_EXPERIMENTAL SceneBuildStats {
    std::size_t nodes = 0;
    // On success, index i is the SceneNode built for desc.objects[i]. The
    // pointers are resolved after the temporary Scene has been moved into the
    // caller, so hosts can use them without another name/id lookup.
    std::vector<SceneNode*> nodeList;
    std::string error;
};

// Both overloads build node/transform/NodeId, apply desc.camera when present,
// and copy color/material onto each SceneNode's style fields. clip/face/
// independent remain host state: a shared Model may be used by several nodes,
// so animation/face selection is not part of node construction.
//
// Builds a fresh Scene from desc. On failure the caller's Scene is untouched.
// The model resolver is called once per object with a non-empty model path;
// an object with an empty model becomes a transform-only node with a null
// renderer and does not call the resolver.
WG3D_EXPERIMENTAL bool buildScene(
    const SceneDesc& desc, const SceneModelResolver& resolve,
    Scene& scene, SceneBuildStats* stats = nullptr);

// Same contract, but the resolver receives the whole object. Use this when
// two SceneObjects share a model path but must resolve to distinct renderers.
WG3D_EXPERIMENTAL bool buildScene(
    const SceneDesc& desc, const SceneObjectResolver& resolve,
    Scene& scene, SceneBuildStats* stats = nullptr);
