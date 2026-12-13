#pragma once

#include <string>

#include "wg3d/scene_desc.h"
#include "wg3d/version.h"

// Load/save the same additive scene.json schema used by the engine tools and
// the OpenHarmony host. The parser stays in the static library; public headers
// do not expose nlohmann::json.
WG3D_EXPERIMENTAL bool loadSceneJson(const std::string& path, SceneDesc& out);
WG3D_EXPERIMENTAL bool saveSceneJson(const std::string& path, const SceneDesc& scene,
                   std::string* error = nullptr);
