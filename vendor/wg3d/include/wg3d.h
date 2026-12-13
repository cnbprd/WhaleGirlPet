#pragma once

// WhaleGirl3D public surface. Game code includes this and nothing from src/.
// The declarations live in this tree; src/ keeps compatibility forwarders so
// old in-repo include paths continue to build.

#include "wg3d/version.h"
#include "wg3d/core/config.h"
#include "wg3d/core/input.h"
#include "wg3d/core/math.h"
#include "wg3d/core/mesh_index.h"
#include "wg3d/core/orbit_camera.h"
#include "wg3d/core/resource.h"
#include "wg3d/core/runtime.h"
#include "wg3d/core/service_locator.h"
#include "wg3d/core/time.h"
#include "wg3d/dynamics.h"
#include "wg3d/model.h"
#include "wg3d/render_device.h"
#include "wg3d/scene.h"
#include "wg3d/scene_builder.h"
#include "wg3d/scene_desc.h"
#include "wg3d/scene_json.h"