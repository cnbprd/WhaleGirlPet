#pragma once

// Public API version. This is intentionally independent from the release tag:
// a release can contain internal changes without changing the supported API,
// while an API-breaking change must bump the major version.
//
// Version policy:
//   major: removed/renamed public symbol, changed signature, changed semantics
//   minor: new public symbol or new optional field
//   patch: documentation/build/internal fixes only
//
// Pre-1.0: minor versions may still contain experimental changes, but any
// change to the supported surface in API_CONTRACT.md must be called out in the
// release notes.

#define WG3D_API_VERSION_MAJOR 0
#define WG3D_API_VERSION_MINOR 195
#define WG3D_API_VERSION_PATCH 0
#define WG3D_API_VERSION_STRING "0.195.0"

// Integer form for compile-time comparisons: major * 10000 + minor * 100 + patch.
#define WG3D_API_VERSION \
    (WG3D_API_VERSION_MAJOR * 10000 + WG3D_API_VERSION_MINOR * 100 + WG3D_API_VERSION_PATCH)

// Format versions (0.91.0): the other two dimensions of the version protocol.
// The cooked asset container (.wgm) and scene.json evolve independently from
// the API. WG3D_WGM_FORMAT_MAX is the container version the cooker writes;
// readers accept every version in [WG3D_WGM_FORMAT_MIN, WG3D_WGM_FORMAT_MAX]
// (v4 and older-format files without the newer sections still load).
#define WG3D_WGM_FORMAT_MIN 4
#define WG3D_WGM_FORMAT_MAX 9

// scene.json schema version written by saveSceneJson() and read by
// loadSceneJson(). Files without a top-level "schema" key (written before
// 0.91.0) are treated as schema 1. A file with a newer schema is rejected.
#define WG3D_SCENE_SCHEMA_VERSION 1

// Plugin ABI version (0.92.0): the binary contract between the runtime host
// and a loadable plugin module (see wg3d/plugin_api.h). It changes only for an
// incompatible change to the contract (reordering, a changed signature, a
// changed entry point); appending fields to wg3d_host_api keeps this version
// and is negotiated through struct_size (table 48 B in 0.92.0, 80 B in 0.93.0,
// 104 B in 0.107.0).
#define WG3D_PLUGIN_ABI_VERSION 1

// Stability markers for headers and individual declarations. P0.1 defines the
// markers and documents the supported surface; header-by-header annotations
// follow in P0.2 without changing the ABI.
#define WG3D_STABLE
#define WG3D_EXPERIMENTAL
#define WG3D_INTERNAL

#if defined(__cplusplus)
namespace wg3d {
inline constexpr int kApiVersionMajor = WG3D_API_VERSION_MAJOR;
inline constexpr int kApiVersionMinor = WG3D_API_VERSION_MINOR;
inline constexpr int kApiVersionPatch = WG3D_API_VERSION_PATCH;
inline constexpr const char* kApiVersionString = WG3D_API_VERSION_STRING;
inline constexpr int kWgmFormatMin = WG3D_WGM_FORMAT_MIN;
inline constexpr int kWgmFormatMax = WG3D_WGM_FORMAT_MAX;
inline constexpr int kSceneSchemaVersion = WG3D_SCENE_SCHEMA_VERSION;
inline constexpr int kPluginAbiVersion = WG3D_PLUGIN_ABI_VERSION;
}  // namespace wg3d
#endif
