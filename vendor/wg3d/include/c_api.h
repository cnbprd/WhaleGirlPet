#ifndef WG3D_C_API_H
#define WG3D_C_API_H

/*
 * wg3d C ABI v1 — headless data layer, plugin registries + offscreen runtime
 * (0.107.0).
 *
 * This header is plain C11: it must compile with a C compiler, not only C++.
 * It exposes the scene description / scene.json layer, version identities,
 * plugin host services (scene loaders/savers, custom node types, animation
 * sources and resource loaders) and, since 0.106.0, an opaque offscreen
 * runtime that owns a hidden SDL/OpenGL context, loads cooked .wgm models,
 * plays named clips and renders RGBA8 frames. App and RenderDevice remain
 * C++-only (see wg3d/app.h and wg3d/render_device.h); Model is reachable
 * through the runtime functions below.
 *
 * The runtime section needs a working OpenGL 3.3 driver and an SDL video
 * backend on the calling thread (a desktop session on Windows/Linux). The
 * C ABI data layer alone has no GL or SDL dependency.
 *
 * Conventions:
 *   - Functions return 1 on success and 0 on failure unless the docs say
 *     otherwise. Failures set a per-thread message readable with
 *     wg3d_c_last_error().
 *   - Opaque handles are created and destroyed only by the matching
 *     create/destroy pair. Passing NULL never crashes; it fails.
 *   - Strings handed in are copied. Strings handed back are owned by the
 *     handle and stay valid until the handle is destroyed or mutated.
 *   - A runtime handle is single-threaded: every call that uses it must come
 *     from the thread that created it. The runtime switches its hidden GL
 *     context in for each call and restores the caller's current context.
 */

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define WG3D_C_ABI_VERSION 1

/* Version identities of the linked library. Never NULL. */
const char* wg3d_c_api_version_string(void);
int32_t wg3d_c_api_version_int(void);
int32_t wg3d_c_abi_version(void);

/*
 * Version handshake (0.89.0). Call once after binding to the library, before
 * creating any handle: required_abi is WG3D_C_ABI_VERSION as compiled into the
 * consumer, minimum_api is the WG3D_API_VERSION int (from wg3d/version.h) the
 * consumer was built against. Returns WG3D_C_COMPAT_OK (0) when this runtime
 * can serve the consumer: the ABI must match exactly and the runtime's API
 * version must be at least minimum_api (a newer runtime serves an older
 * consumer; an older runtime never claims compatibility). Any other value is
 * a negative code and a message is left in wg3d_c_last_error(). The call has
 * no side effects on engine state.
 */
#define WG3D_C_COMPAT_OK 0
#define WG3D_C_COMPAT_ABI_MISMATCH (-1)
#define WG3D_C_COMPAT_API_TOO_OLD (-2)
#define WG3D_C_COMPAT_BAD_REQUEST (-3)
int32_t wg3d_c_check_compat(int32_t required_abi, int32_t minimum_api);

/*
 * Version bundle (0.91.0). One call reports the runtime's version dimensions so
 * a consumer can range-check the formats it hands over without parsing strings:
 * the API/ABI pair above, the cooked .wgm container range this runtime loads
 * (wgm_format_max is what the cooker writes) and the scene.json schema the
 * loader accepts. Values mirror WG3D_* in wg3d/version.h.
 */
typedef struct wg3d_versions {
    int32_t api_version_int;      /* WG3D_API_VERSION, e.g. 9100 */
    int32_t c_abi_version;        /* WG3D_C_ABI_VERSION */
    int32_t wgm_format_min;       /* oldest .wgm container accepted */
    int32_t wgm_format_max;       /* newest .wgm container accepted / written */
    int32_t scene_schema_version; /* scene.json schema read and written */
} wg3d_versions;

/* Fills *out with the version bundle. Returns 1, or 0 when out is NULL. */
int32_t wg3d_c_get_versions(wg3d_versions* out);

/* Last failure on this thread; empty string when nothing failed. */
const char* wg3d_c_last_error(void);
void wg3d_c_clear_error(void);

/* Mirrors wg3d::SceneObject. Null strings are treated as empty. */
typedef struct wg3d_scene_object {
    uint64_t id;            /* 0 = assign on load/build */
    const char* name;
    const char* model;      /* empty = transform-only node */
    const char* clip;
    const char* face;
    float translation[3];
    float rotation_y;
    float scale;
    int32_t material;
    float color[4];
    int32_t independent;
} wg3d_scene_object;

typedef struct wg3d_scene_camera {
    int32_t present;
    float fov_y;            /* degrees at the JSON boundary */
    float near_z;
    float far_z;
} wg3d_scene_camera;

typedef struct wg3d_scene_desc wg3d_scene_desc;

wg3d_scene_desc* wg3d_scene_desc_create(void);
void wg3d_scene_desc_destroy(wg3d_scene_desc* desc);

/* -1 when desc is NULL. */
int32_t wg3d_scene_desc_object_count(const wg3d_scene_desc* desc);

/* Appends a copy of object. Rejects NULL desc/object and duplicate id != 0. */
int32_t wg3d_scene_desc_add_object(wg3d_scene_desc* desc,
                                   const wg3d_scene_object* object);

/* Fills out with borrowed strings owned by desc. Index out of range fails. */
int32_t wg3d_scene_desc_get_object(const wg3d_scene_desc* desc, int32_t index,
                                   wg3d_scene_object* out);

int32_t wg3d_scene_desc_set_camera(wg3d_scene_desc* desc,
                                   const wg3d_scene_camera* camera);
int32_t wg3d_scene_desc_get_camera(const wg3d_scene_desc* desc,
                                   wg3d_scene_camera* out);

/* Same validation rules as the C++ loadSceneJson/saveSceneJson. */
int32_t wg3d_scene_json_load(const char* path, wg3d_scene_desc* out);
int32_t wg3d_scene_json_save(const char* path, const wg3d_scene_desc* desc);

/*
 * Plugin host v1 (0.92.0). See wg3d/plugin_api.h for the plugin-side contract.
 *
 * wg3d_c_plugin_load() loads a shared library, resolves WG3D_PLUGIN_ENTRY,
 * hands it the host API table and keeps the library resident. Returns the new
 * plugin's slot (>= 1), or 0 on failure with wg3d_c_last_error() set:
 * unloadable file, missing entry point, entry returned 0, ABI mismatch,
 * empty or duplicate name, or an invalid / duplicate / reserved extension.
 * A failed load leaves no loader and no slot behind: slot ids are assigned
 * only to libraries that loaded, and are never reused. Calls are main-thread;
 * the registry itself is mutex-protected.
 *
 * wg3d_c_plugin_unload() calls the plugin's shutdown hook (if any), removes
 * the loaders it registered, then unloads the library. Returns 1, or 0 for an
 * unknown or already unloaded slot. Slot ids are never reused.
 *
 * wg3d_c_plugin_count() is the number of plugins loaded right now.
 * wg3d_c_plugin_abi_version() returns WG3D_PLUGIN_ABI_VERSION.
 * wg3d_c_plugin_name/version() return borrowed strings owned by the slot, or
 * NULL for an unknown slot.
 */
int32_t wg3d_c_plugin_load(const char* path);
int32_t wg3d_c_plugin_unload(int32_t slot);
int32_t wg3d_c_plugin_count(void);
int32_t wg3d_c_plugin_abi_version(void);
const char* wg3d_c_plugin_name(int32_t slot);
const char* wg3d_c_plugin_version(int32_t slot);

/*
 * Scene loader dispatch (0.92.0). Loads a scene description from any path
 * that has a loader: ".json" (case-insensitive) uses the built-in JSON loader
 * with the same validation as wg3d_scene_json_load(); any other extension is
 * matched against the loaders plugins registered, and the scene the plugin
 * built must satisfy validateSceneDesc() (non-empty, every object has a
 * model, camera in range). Returns 1 on success; on failure 0 with
 * wg3d_c_last_error() set and *out left untouched.
 *
 * wg3d_c_scene_loader_count() / wg3d_c_scene_loader_extension(index) list the
 * registered plugin loaders (normalised lowercase extension with its dot);
 * extension() returns NULL when index is out of range.
 */
int32_t wg3d_c_scene_load(const char* path, wg3d_scene_desc* out);
int32_t wg3d_c_scene_loader_count(void);
const char* wg3d_c_scene_loader_extension(int32_t index);

/*
 * Scene saver dispatch (0.93.0). Writes a scene description to any path that
 * has a saver: ".json" (case-insensitive) uses the built-in saveSceneJson()
 * with its validation; any other extension is matched against the savers
 * plugins registered, and the scene is checked with validateSceneDesc()
 * before the plugin sees it. Returns 1 on success; on failure 0 with
 * wg3d_c_last_error() set (plugin errors arrive in the same buffer).
 *
 * wg3d_c_scene_saver_count() / wg3d_c_scene_saver_extension(index) list the
 * registered plugin savers (normalised lowercase extension with its dot);
 * extension() returns NULL when index is out of range.
 */
int32_t wg3d_c_scene_save(const char* path, const wg3d_scene_desc* desc);
int32_t wg3d_c_scene_saver_count(void);
const char* wg3d_c_scene_saver_extension(int32_t index);

/*
 * Custom node types (0.107.0, plugin host table v1.2). A node instance is a
 * host-owned value producer backed by a node type a plugin registered. Type
 * names are 1-31 chars of [A-Za-z0-9_.-], case-insensitive, normalized to
 * lowercase. Node ids start at 1 and are never reused.
 *
 * wg3d_c_node_create() creates an instance of `type` from `args` (NULL means
 * empty) and returns its id (>= 1), or 0 on failure with wg3d_c_last_error()
 * set. wg3d_c_node_update() calls the type's update callback with finite
 * time / delta (delta >= 0) and copies the four finite outputs into out_value
 * (out_value may be NULL). wg3d_c_node_value() copies the last successful
 * update's four values. wg3d_c_node_destroy() destroys an instance; NULL-like
 * or unknown ids fail. wg3d_c_node_count() is the number of live instances.
 * wg3d_c_node_type_count() / wg3d_c_node_type_name(index) list the registered
 * types (name() returns NULL out of range). Call every function from the
 * thread that owns the plugin registry.
 */
int32_t wg3d_c_node_type_count(void);
const char* wg3d_c_node_type_name(int32_t index);
int32_t wg3d_c_node_create(const char* type, const char* args);
int32_t wg3d_c_node_update(int32_t node, float time, float delta,
                           float* out_value);
int32_t wg3d_c_node_value(int32_t node, float* out_value);
int32_t wg3d_c_node_count(void);
int32_t wg3d_c_node_destroy(int32_t node);

/*
 * Custom animation sources (0.107.0, plugin host table v1.2). Names use the
 * same rules as node types. wg3d_c_anim_source_count() /
 * wg3d_c_anim_source_name(index) list registered sources.
 * wg3d_c_anim_source_info() writes the duration (> 0, finite) and value count
 * (1..64) for a named source; either out pointer may be NULL. Returns 1 on
 * success, 0 with wg3d_c_last_error() set for an unknown name or when both
 * out pointers are NULL. wg3d_c_anim_source_sample() calls the sampler at finite `time`;
 * out_values must hold exactly value_count finite floats. Returns 1 on
 * success, 0 on failure.
 */
int32_t wg3d_c_anim_source_count(void);
const char* wg3d_c_anim_source_name(int32_t index);
int32_t wg3d_c_anim_source_info(const char* name, float* out_duration,
                                int32_t* out_value_count);
int32_t wg3d_c_anim_source_sample(const char* name, float time,
                                  float* out_values, int32_t value_count);

/*
 * Resource loaders (0.107.0, plugin host table v1.2). wg3d_resource is an
 * opaque host-owned byte buffer. wg3d_c_resource_load() matches the path's
 * extension against plugins' resource loaders (same extension rules as scene
 * loaders; ".json" is reserved) and copies the returned bytes, up to 64 MiB.
 * Returns a new resource (destroy it with wg3d_c_resource_destroy()), or NULL
 * on failure with wg3d_c_last_error() set. wg3d_c_resource_size() returns -1
 * for NULL; wg3d_c_resource_data() returns NULL for NULL or empty resources.
 * The buffer is independent of the plugin: it stays valid until destroyed even
 * after the plugin is unloaded. wg3d_c_resource_loader_count() /
 * wg3d_c_resource_loader_extension(index) list registered extensions
 * (lowercase with leading dot), extension() returns NULL out of range.
 */
typedef struct wg3d_resource wg3d_resource;
wg3d_resource* wg3d_c_resource_load(const char* path);
int32_t wg3d_c_resource_size(const wg3d_resource* resource);
const unsigned char* wg3d_c_resource_data(const wg3d_resource* resource);
void wg3d_c_resource_destroy(wg3d_resource* resource);
int32_t wg3d_c_resource_loader_count(void);
const char* wg3d_c_resource_loader_extension(int32_t index);

/*
 * Offscreen runtime (0.106.0). One opaque wg3d_runtime owns a hidden SDL
 * window and an OpenGL 3.3 core context, a runtime clock and a table of
 * loaded cooked .wgm models. The caller does not need to create a window or
 * a GL context; each call makes the runtime context current and restores the
 * caller's previous context on return. Call every function below from the
 * thread that created the runtime.
 */
typedef struct wg3d_runtime wg3d_runtime;

/*
 * Creates a runtime with an offscreen target of width x height pixels
 * (each in 1..4096). Returns NULL on failure and sets wg3d_c_last_error()
 * (no SDL video backend, OpenGL 3.3 context creation failed, invalid size).
 */
wg3d_runtime* wg3d_c_runtime_create(int32_t width, int32_t height);

/* Destroys the runtime, its models and its hidden window/context. NULL is ok. */
void wg3d_c_runtime_destroy(wg3d_runtime* runtime);

/* Target size; 0 for NULL. */
int32_t wg3d_c_runtime_width(const wg3d_runtime* runtime);
int32_t wg3d_c_runtime_height(const wg3d_runtime* runtime);

/*
 * Advances the runtime clock by delta_seconds (>= 0, finite) and updates every
 * loaded model at the new absolute time. Returns 1, or 0 on failure.
 */
int32_t wg3d_c_runtime_advance(wg3d_runtime* runtime, float delta_seconds);

/*
 * Number of loaded models; -1 when runtime is NULL.
 */
int32_t wg3d_c_runtime_model_count(const wg3d_runtime* runtime);

/*
 * Loads a cooked .wgm asset and returns its model id (>= 1), or 0 on failure
 * with wg3d_c_last_error() set. The new model is updated at the runtime's
 * current clock. Ids are never reused within one runtime.
 */
int32_t wg3d_c_runtime_model_load(wg3d_runtime* runtime, const char* path);

/* Unloads a model (releasing its GL objects). Returns 1, or 0 if unknown/NULL. */
int32_t wg3d_c_runtime_model_unload(wg3d_runtime* runtime, int32_t model);

/*
 * Switches a loaded model to the named clip (built-in "idle"/"walk" or any
 * asset clip) and samples it at the runtime's current time. Returns 1, or 0
 * when the model or clip name is unknown.
 */
int32_t wg3d_c_runtime_model_play_clip(wg3d_runtime* runtime, int32_t model,
                                       const char* name);

/*
 * Borrowed UTF-8 name of the active clip, owned by the model and valid until
 * play_clip()/unload()/destroy(); NULL when the model is invalid.
 */
const char* wg3d_c_runtime_model_clip_name(const wg3d_runtime* runtime,
                                           int32_t model);

/*
 * Renders one model into rgba. view_projection points to 16 floats in
 * column-major order, the same convention as Model::draw() in wg3d/model.h;
 * model_matrix may be NULL for identity. rgba must hold rgba_bytes ==
 * width * height * 4 bytes; pixels are RGBA8 with the first row at the top
 * of the image and a transparent (0,0,0,0) background. Returns 1, or 0 on
 * failure (invalid model, bad buffer size, GL error) leaving a message in
 * wg3d_c_last_error().
 */
int32_t wg3d_c_runtime_render_frame(wg3d_runtime* runtime, int32_t model,
                                    const float* view_projection,
                                    const float* model_matrix,
                                    unsigned char* rgba, int32_t rgba_bytes);

#ifdef __cplusplus
}  /* extern "C" */
#endif

#endif /* WG3D_C_API_H */
