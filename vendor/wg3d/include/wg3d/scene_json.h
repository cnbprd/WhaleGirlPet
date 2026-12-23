#pragma once

#include <string>

#include "wg3d/scene_desc.h"
#include "wg3d/version.h"

// Load/save the same additive scene.json schema used by the engine tools and
// the OpenHarmony host. The parser stays in the static library; public headers
// do not expose nlohmann::json.
WG3D_EXPERIMENTAL bool loadSceneJson(const std::string& path, SceneDesc& out);
// 0.186: saveSceneJson() rejects duplicate explicit ids and an auto id (0)
// that would resolve to UINT64_MAX or collide with an explicit id, so every
// file it writes is accepted by loadSceneJson(). The document is built before
// opening the file, so an error leaves an existing file untouched.
WG3D_EXPERIMENTAL bool saveSceneJson(const std::string& path, const SceneDesc& scene,
                   std::string* error = nullptr);

// Scene-level contract shared by saveSceneJson() and plugin-loaded scenes
// (0.92.0): at least one object, every object has a non-empty model, and a
// present camera is in range. Does not check duplicate ids (save/load/add
// reject those where they are introduced).
WG3D_EXPERIMENTAL bool validateSceneDesc(const SceneDesc& scene,
                   std::string* error = nullptr);
