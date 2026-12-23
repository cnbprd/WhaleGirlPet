#ifndef WG3D_C_API_H
#define WG3D_C_API_H

/*
 * wg3d C ABI v1 — headless data layer, plugin registries + offscreen runtime
 * (0.169.0; 139 entry points; additive-only since 0.112.0 — 0.122.0 adds
 * per-model tint, material-slot override and model-space bounds; 0.169.0 adds
 * read-only spring collider/guard diagnostics).
 *
 * This header is plain C11: it must compile with a C compiler, not only C++.
 * It exposes the scene description / scene.json layer, version identities,
 * plugin host services (scene loaders/savers, custom node types, animation
 * sources and resource loaders) and, since 0.106.0, an opaque offscreen
 * runtime that owns a hidden GL context (a hidden SDL window + OpenGL 3.3
 * context on desktop; since 0.109.0 a private EGL pbuffer + GLES 3 context on
 * OpenHarmony, where SDL allows only the app's single window), loads cooked
 * .wgm models, plays named clips and renders RGBA8 frames. Since 0.108.0 the
 * runtime also renders multiple models into one frame and exposes per-model
 * animation transport/queue/events, Toon, emotion and material-unlit controls.
 * Since 0.110.0 it exposes the ordered clip-layer stack (override/additive,
 * weight fades, per-layer transport and loop mode) plus the base clip
 * crossfade length/weight and continuous idle/walk blend override.
 * Since 0.112.0 it also exposes the Model character-control surface: semantic
 * morph targets and expression presets, face/speaking/gaze-lean/performance
 * layers, model-space joint probes, two-bone IK chains, look-at and spring
 * controls.
 * App and RenderDevice remain C++-only (see wg3d/app.h and
 * wg3d/render_device.h); Model is reachable through the runtime functions
 * below.
 *
 * On desktop the runtime section needs a working OpenGL 3.3 driver and an SDL
 * video backend on the calling thread; on OpenHarmony it needs only a current
 * EGL default display (the app's SDL GL context is restored after each call).
 * The C ABI data layer alone has no GL or SDL dependency.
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
 * Toon style (0.108.0). Plain C mirror of wg3d::ToonStyle in wg3d/model.h;
 * field order and default values are identical (64 bytes, alignment 4).
 * wg3d_c_toon_style_default() fills the defaults; the runtime style setter
 * clamps ranges and rejects any non-finite value without changing state.
 */
typedef struct wg3d_toon_style {
    int32_t bands;             /* 2..8 diffuse steps */
    float shadow_strength;     /* 0..1 */
    float rim_strength;        /* 0..1 */
    float outline_width;       /* 0..0.05 object-space expansion */
    float outline_color[4];    /* RGBA, each 0..1 */
    float face_lift;           /* 0..1 */
    float rim_color[3];        /* RGB, each 0..1 */
    float shadow_tint[3];      /* RGB, each 0..1 */
    float outline_pixels;      /* 0..16 screen pixels; >0 overrides outline_width */
} wg3d_toon_style;

/*
 * Multi-model draw item (0.108.0) for wg3d_c_runtime_render_scene(). `model` is
 * an id returned by wg3d_c_runtime_model_load(). When has_matrix is 0 the model
 * is drawn with the identity matrix and model_matrix is ignored; any non-zero
 * value uses model_matrix, 16 floats in column-major order (same as
 * Model::draw()). All 16 floats must be finite when has_matrix != 0. Size 72 B,
 * alignment 4.
 */
typedef struct wg3d_runtime_draw_item {
    int32_t model;
    int32_t has_matrix;
    float model_matrix[16];
} wg3d_runtime_draw_item;

/*
 * Continuous performance parameters (0.112.0). Plain C mirror of
 * wg3d::PerformanceParams in wg3d/model.h; field order and defaults are
 * identical (24 bytes, alignment 4). wg3d_c_performance_params_default()
 * fills breath_rate=breath_depth=sway_amp=spring_stiffness=spring_drag=1 and
 * head_tilt=0. The runtime setter clamps each field like Model and rejects any
 * non-finite value without changing state.
 */
typedef struct wg3d_performance_params {
    float breath_rate;       /* 0.25..2.5 multiplier of the 3.2 s baseline */
    float breath_depth;      /* 0..2 multiplier of spine/chest pitch */
    float sway_amp;          /* 0..2 multiplier of the 6.4 s sway */
    float head_tilt;         /* -1..1 head/neck roll */
    float spring_stiffness;  /* 0.5..1.6 multiplier of VRM stiffness */
    float spring_drag;       /* 0.5..1.6 multiplier of VRM drag */
} wg3d_performance_params;

/*
 * Fills *out with the default ToonStyle (bands=3, shadow_strength=0.65,
 * rim_strength=0.35, outline_width=0.008, outline_color={0.07,0.08,0.14,1},
 * face_lift=0.55, rim_color={0.62,0.80,1}, shadow_tint={1,1,1},
 * outline_pixels=0). Returns 1, or 0 when out is NULL.
 */
int32_t wg3d_c_toon_style_default(wg3d_toon_style* out);

/*
 * Creates a runtime with an offscreen target of width x height pixels
 * (each in 1..4096). Returns NULL on failure and sets wg3d_c_last_error()
 * (no SDL video backend / OpenGL 3.3 context creation failed on desktop;
 * EGL display/config/pbuffer/GLES 3 context failure on OpenHarmony; invalid
 * size).
 */
wg3d_runtime* wg3d_c_runtime_create(int32_t width, int32_t height);

/*
 * Destroys the runtime, its models and its hidden target (SDL window/context
 * on desktop; EGL pbuffer/context on OpenHarmony). NULL is ok.
 */
void wg3d_c_runtime_destroy(wg3d_runtime* runtime);

/* Target size; 0 for NULL. */
int32_t wg3d_c_runtime_width(const wg3d_runtime* runtime);
int32_t wg3d_c_runtime_height(const wg3d_runtime* runtime);

/*
 * Advances the runtime clock by delta_seconds (0 <= delta_seconds <= 60,
 * finite) and updates every loaded model at the new absolute time. The delta
 * is subdivided into steps of at most 0.05 s (Model::update clamps one call to
 * 50 ms) so clip/emotion clocks follow elapsed seconds even for large steps;
 * delta 0 is a no-op. A delta above 60 s is rejected with 0 and the clock is
 * left unchanged (0.185: the old subtractive loop hung for huge finite deltas).
 * Returns 1, or 0 on failure.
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

/*
 * Runtime v2 (0.108.0): multi-model scene rendering and per-model Model
 * controls. Every function below uses the same 1 success / 0 failure rule
 * unless noted; failures set wg3d_c_last_error(). Getters that take a runtime
 * and model id reject NULL runtime/model pointers, unknown model ids and NULL
 * output pointers. None of these calls mutate a model that failed validation.
 */

/*
 * Renders the `count` draw items in order into one rgba frame with a single
 * transparent clear and depth buffer (later items occlude earlier ones by
 * depth). count must be >= 0; when count == 0 `items` may be NULL and the
 * result is an all-zero RGBA8 frame. When count > 0 every item is validated
 * before the frame is touched: the model id must exist and, if has_matrix is
 * non-zero, model_matrix[0..15] must all be finite. view_projection is 16
 * column-major floats; rgba_bytes must equal width*height*4. Pixels are RGBA8
 * with the first row at the top of the image. Returns 1, or 0 on failure
 * leaving the caller's buffer untouched.
 */
int32_t wg3d_c_runtime_render_scene(wg3d_runtime* runtime,
                                    const wg3d_runtime_draw_item* items,
                                    int32_t count,
                                    const float* view_projection,
                                    unsigned char* rgba, int32_t rgba_bytes);

/* Animation transport controls. set_clip_speed mirrors Model::setClipSpeed():
 * `rate` must be finite, is clamped to [-4, 4], 0 freezes, negative rates play
 * backward. clip_speed() reports the current rate (1.0 default). */
int32_t wg3d_c_runtime_model_set_clip_speed(wg3d_runtime* runtime,
                                            int32_t model, float rate);
int32_t wg3d_c_runtime_model_clip_speed(const wg3d_runtime* runtime,
                                        int32_t model, float* out_speed);

/* Seek and query the active clip. set_clip_time() requires a finite input and
 * an active clip, sets the phase (wrapped into [0, duration)) and returns 1;
 * it does not fire skipped clip events and leaves pose resampling to the next
 * advance(). clip_time() writes the current offset in seconds;
 * clip_duration() writes the active clip length (0 when there is no clip). */
int32_t wg3d_c_runtime_model_set_clip_time(wg3d_runtime* runtime,
                                           int32_t model, float seconds);
int32_t wg3d_c_runtime_model_clip_time(const wg3d_runtime* runtime,
                                       int32_t model, float* out_seconds);
int32_t wg3d_c_runtime_model_clip_duration(const wg3d_runtime* runtime,
                                           int32_t model, float* out_seconds);

/* Base clip loop mode: 0 = Loop (default), 1 = PingPong; any other value is
 * rejected with an error. Getters write 0 or 1. */
int32_t wg3d_c_runtime_model_set_clip_loop_mode(wg3d_runtime* runtime,
                                                int32_t model, int32_t mode);
int32_t wg3d_c_runtime_model_clip_loop_mode(const wg3d_runtime* runtime,
                                            int32_t model, int32_t* out_mode);

/* One-shot and queued clip playback, mirroring Model::playClipOnce() /
 * queueClip(). Both validate the clip name and leave the queue/state
 * unchanged on failure. */
int32_t wg3d_c_runtime_model_play_clip_once(wg3d_runtime* runtime,
                                            int32_t model, const char* name);
int32_t wg3d_c_runtime_model_queue_clip(wg3d_runtime* runtime,
                                        int32_t model, const char* name);

/* Number of queued clips still waiting (not counting the one playing); -1 for
 * an invalid runtime/model. */
int32_t wg3d_c_runtime_model_clip_queue_count(const wg3d_runtime* runtime,
                                              int32_t model);

/* Drops the waiting clips and returns how many were dropped (>= 0); returns
 * -1 for an invalid runtime/model. The playing one-shot keeps running. */
int32_t wg3d_c_runtime_model_clear_clip_queue(wg3d_runtime* runtime,
                                              int32_t model);

/* Number of queued clip events not yet polled; -1 for an invalid
 * runtime/model. */
int32_t wg3d_c_runtime_model_pending_clip_events(const wg3d_runtime* runtime,
                                                 int32_t model);

/*
 * Pops the oldest pending clip event into name_out (capacity name_cap bytes;
 * the name is truncated and always NUL-terminated when name_cap >= 1) and
 * out_time (marker time in seconds). Returns 1 when an event was popped, 0
 * when the queue is empty (wg3d_c_last_error() is cleared), or -1 for invalid
 * arguments/model (with an error set). name_out and out_time are required.
 */
int32_t wg3d_c_runtime_model_poll_clip_event(wg3d_runtime* runtime,
                                             int32_t model, char* name_out,
                                             int32_t name_cap,
                                             float* out_time);

/* Toon shading (0.97-0.99 Model surface) through the runtime. set_toon()
 * enables/disables cel lighting plus the built-in outline pass when the style
 * asks for one; set_toon_style() validates finite values, clamps ranges like
 * Model::setToonStyle() and returns 0 without changing the current style on
 * non-finite input. toon_enabled() writes 0/1; toon_style() writes the current
 * style. */
int32_t wg3d_c_runtime_model_set_toon(wg3d_runtime* runtime, int32_t model,
                                      int32_t enabled);
int32_t wg3d_c_runtime_model_toon_enabled(const wg3d_runtime* runtime,
                                          int32_t model,
                                          int32_t* out_enabled);
int32_t wg3d_c_runtime_model_set_toon_style(wg3d_runtime* runtime,
                                            int32_t model,
                                            const wg3d_toon_style* style);
int32_t wg3d_c_runtime_model_toon_style(const wg3d_runtime* runtime,
                                        int32_t model,
                                        wg3d_toon_style* out_style);

/* Per-material unlit flag (0.100.0 Model surface). slot must be a valid
 * material index; set returns 0 on an invalid slot/unloaded model, and the
 * getter writes 0 or 1. */
int32_t wg3d_c_runtime_model_set_material_unlit(wg3d_runtime* runtime,
                                                int32_t model, int32_t slot,
                                                int32_t unlit);
int32_t wg3d_c_runtime_model_material_unlit(const wg3d_runtime* runtime,
                                            int32_t model, int32_t slot,
                                            int32_t* out_unlit);

/* Per-model tint and material-slot override (0.122.0, Model::setTint /
 * setMaterialOverride surface). set_tint() requires finite channels, clamps
 * each channel to [0,1] and writes the model tint; tint() writes the current
 * RGBA in [0,1]. set_material_override() forces every primitive through slot
 * N; a negative slot (normally -1) restores the asset's per-primitive
 * materials, and material_override() writes the current slot. */
int32_t wg3d_c_runtime_model_set_tint(wg3d_runtime* runtime, int32_t model,
                                      float r, float g, float b, float a);
int32_t wg3d_c_runtime_model_tint(const wg3d_runtime* runtime, int32_t model,
                                  float* out_rgba);
int32_t wg3d_c_runtime_model_set_material_override(wg3d_runtime* runtime,
                                                   int32_t model, int32_t slot);
int32_t wg3d_c_runtime_model_material_override(const wg3d_runtime* runtime,
                                               int32_t model,
                                               int32_t* out_slot);

/* Local-space AABB of a loaded model (0.122.0): CPU vertex positions
 * transformed by each mesh node's current global matrix (rest/pose-node
 * bounds, not skin-deformed bounds). out_min and out_max each receive 3
 * floats. Returns 1, or 0 for an invalid model, NULL outputs, or a model with
 * no retained CPU vertices (for example a GPU-only clone). */
int32_t wg3d_c_runtime_model_bounds(const wg3d_runtime* runtime, int32_t model,
                                    float* out_min, float* out_max);

/* Emotion presets (0.100.0 Model surface). apply_emotion() requires finite
 * intensity/attack_ms/release_ms and accepts the same names as
 * Model::applyEmotion() (including surprised/surprise/shock/shocked); it
 * updates the model at the runtime's clock. emotion_name() returns a borrowed
 * string owned by the model (valid until the next apply_emotion()/unload/
 * destroy) or NULL for an invalid model. emotion_intensity() writes the
 * current smoothed 0..1 intensity. */
int32_t wg3d_c_runtime_model_apply_emotion(wg3d_runtime* runtime,
                                           int32_t model, const char* emotion,
                                           float intensity, float attack_ms,
                                           float release_ms);
const char* wg3d_c_runtime_model_emotion_name(const wg3d_runtime* runtime,
                                              int32_t model);
int32_t wg3d_c_runtime_model_emotion_intensity(const wg3d_runtime* runtime,
                                               int32_t model,
                                               float* out_intensity);

/*
 * Clip-layer stack (0.110.0), mirroring Model's v0.70/v0.88/v0.101/v0.103/
 * v0.104 layer surface. Layers composite bottom-to-top in index order on top
 * of the active base clip; each layer carries a clip, joint mask, weight/fade
 * envelope, override/additive mode, transport and loop mode. Up to 8 layers
 * may be installed per model; a weight-0 layer stays registered but skipped.
 *
 * add_clip_layer() appends a layer and returns its 0-based index, or -1 when
 * the runtime/model is invalid, the clip name or mask is NULL/empty, the
 * weight is non-finite, the clip is unknown/zero-length, the mask ("all",
 * "upper", "lower", "none", or a comma/semicolon list of joint names)
 * matches no joint, the model is not self-animating, or the stack is full.
 * Fresh layers start in override mode on the shared base clock at speed 1.0
 * and Loop mode. Weight is clamped to [0, 1].
 *
 * remove_clip_layer() removes the indexed layer (higher layers shift down)
 * and returns 1, or 0 when the index is out of range. clear_clip_layers()
 * removes the whole stack and returns 1. clip_layer_count() returns the
 * number of installed layers, or -1 for an invalid runtime/model.
 *
 * Indexed accessors require 0 <= index < clip_layer_count(). On an invalid
 * index (or unloaded model) setters return 0, numeric getters return 0 and
 * leave the output untouched, and clip_layer_name() returns NULL; all set a
 * last-error message. clip_layer_name() returns a borrowed string owned by
 * the model (valid until the layer stack is mutated, or the model is
 * unloaded/destroyed).
 *
 * set_clip_layer_weight() clamps weight to [0, 1]; fade_seconds must be
 * finite, a zero or negative fade applies the weight immediately, and a
 * positive fade advances with wg3d_c_runtime_advance(). clip_layer_weight()
 * reports the current (possibly mid-fade) weight. set_clip_layer_additive()
 * switches between override (0, default: lerp the masked joints from base to
 * layer pose) and additive (1: rest-relative delta composed onto the base);
 * clip_layer_additive() writes 0 or 1.
 *
 * set_clip_layer_time() requires a finite input, wraps it into the layer
 * clip's duration and detaches the layer onto its own clock (returns 0 when
 * the index is invalid). set_clip_layer_speed() requires a finite rate,
 * clamps it to [-4, 4] (0 freezes, negative plays backward) and detaches the
 * layer; 1.0 on an attached layer is a no-op. clip_layer_time() reports the
 * effective phase in [0, duration); clip_layer_speed() reports the rate
 * (1.0 default). Layers never fire clip events and never affect the base
 * clip time.
 *
 * set_clip_layer_loop_mode() accepts 0 (Loop, default) or 1 (PingPong) and
 * rejects any other value; clip_layer_loop_mode() writes 0 or 1. Switching
 * to PingPong detaches the layer on the phase it is showing; switching back
 * keeps that phase.
 */
int32_t wg3d_c_runtime_model_add_clip_layer(wg3d_runtime* runtime,
                                            int32_t model,
                                            const char* clip_name,
                                            const char* mask, float weight);
int32_t wg3d_c_runtime_model_remove_clip_layer(wg3d_runtime* runtime,
                                               int32_t model, int32_t index);
int32_t wg3d_c_runtime_model_clip_layer_count(const wg3d_runtime* runtime,
                                              int32_t model);
int32_t wg3d_c_runtime_model_clear_clip_layers(wg3d_runtime* runtime,
                                               int32_t model);
int32_t wg3d_c_runtime_model_set_clip_layer_weight(wg3d_runtime* runtime,
                                                   int32_t model,
                                                   int32_t index, float weight,
                                                   float fade_seconds);
int32_t wg3d_c_runtime_model_clip_layer_weight(const wg3d_runtime* runtime,
                                               int32_t model, int32_t index,
                                               float* out_weight);
int32_t wg3d_c_runtime_model_set_clip_layer_additive(wg3d_runtime* runtime,
                                                     int32_t model,
                                                     int32_t index,
                                                     int32_t additive);
int32_t wg3d_c_runtime_model_clip_layer_additive(const wg3d_runtime* runtime,
                                                 int32_t model, int32_t index,
                                                 int32_t* out_additive);
int32_t wg3d_c_runtime_model_set_clip_layer_time(wg3d_runtime* runtime,
                                                 int32_t model, int32_t index,
                                                 float seconds);
int32_t wg3d_c_runtime_model_clip_layer_time(const wg3d_runtime* runtime,
                                             int32_t model, int32_t index,
                                             float* out_seconds);
int32_t wg3d_c_runtime_model_set_clip_layer_speed(wg3d_runtime* runtime,
                                                  int32_t model, int32_t index,
                                                  float rate);
int32_t wg3d_c_runtime_model_clip_layer_speed(const wg3d_runtime* runtime,
                                              int32_t model, int32_t index,
                                              float* out_speed);
const char* wg3d_c_runtime_model_clip_layer_name(const wg3d_runtime* runtime,
                                                 int32_t model, int32_t index);
int32_t wg3d_c_runtime_model_set_clip_layer_loop_mode(wg3d_runtime* runtime,
                                                      int32_t model,
                                                      int32_t index,
                                                      int32_t mode);
int32_t wg3d_c_runtime_model_clip_layer_loop_mode(const wg3d_runtime* runtime,
                                                  int32_t model, int32_t index,
                                                  int32_t* out_mode);

/*
 * Base clip crossfade and continuous idle/walk blend (0.110.0), mirroring
 * Model::setClipFadeSeconds()/clipFadeSeconds()/clipFadeWeight() and
 * Model::setClipBlend()/clipBlend().
 *
 * set_clip_fade_seconds() requires a finite value; negative releases the
 * override so the cooked asset's crossfade length takes effect again, values
 * >= 0 set the length for following clip switches (clamped to 2 s by the
 * model) and return 1. clip_fade_seconds() reports the effective crossfade
 * length in seconds; clip_fade_weight() reports the in-flight crossfade
 * progress in [0, 1] (0 when no fade is running).
 *
 * set_clip_blend() requires a finite value; negative releases the override
 * and returns to the clip-switch driven idle/walk blend, values >= 0 are
 * clamped to [0, 1] (0 = idle pose, 1 = walk pose) and return 1.
 * clip_blend() reports the effective blend in [0, 1].
 */
int32_t wg3d_c_runtime_model_set_clip_fade_seconds(wg3d_runtime* runtime,
                                                   int32_t model,
                                                   float seconds);
int32_t wg3d_c_runtime_model_clip_fade_seconds(const wg3d_runtime* runtime,
                                               int32_t model,
                                               float* out_seconds);
int32_t wg3d_c_runtime_model_clip_fade_weight(const wg3d_runtime* runtime,
                                              int32_t model,
                                              float* out_weight);
int32_t wg3d_c_runtime_model_set_clip_blend(wg3d_runtime* runtime,
                                            int32_t model, float weight);
int32_t wg3d_c_runtime_model_clip_blend(const wg3d_runtime* runtime,
                                        int32_t model, float* out_weight);

/*
 * Runtime v4 (0.112.0): character-control surface of Model exposed to C.
 * Every function uses the same 1 success / 0 failure rule as runtime v2/v3
 * unless noted; failures set wg3d_c_last_error(). All string inputs must be
 * non-NULL and non-empty (clear_two_bone_ik / set_two_bone_ik_weight accept an
 * empty chain id to address Model's reserved legacy chain). All float inputs
 * must be finite; non-finite input fails without mutating model state.
 *
 * These calls mutate CPU-side model state and sample it on the next
 * wg3d_c_runtime_advance(): call advance() before reading pose-derived data
 * (morph_weight, mouth_open, spring_state, joint_position/joint_axis) or
 * rendering. Simple name getters and counters are immediate.
 */

/* --- semantic morph targets and expression presets ----------------------- */

/* Number of semantic morph names (70 on current assets: 13 Fcl + 52 ARKit +
 * 5 visemes), or -1 for an invalid runtime/model. */
int32_t wg3d_c_runtime_model_morph_name_count(const wg3d_runtime* runtime,
                                              int32_t model);
/* Borrowed semantic name at `index` (model-owned), or NULL out of range. */
const char* wg3d_c_runtime_model_morph_name(const wg3d_runtime* runtime,
                                            int32_t model, int32_t index);
/* Number of morph targets actually present in the cooked asset; -1 for an
 * invalid runtime/model. */
int32_t wg3d_c_runtime_model_morph_target_count(const wg3d_runtime* runtime,
                                                int32_t model);
/* Sets a manual morph override (lookup is case-insensitive like Model); weight
 * is clamped to [0,1]. Unknown/absent targets fail. */
int32_t wg3d_c_runtime_model_set_morph(wg3d_runtime* runtime, int32_t model,
                                       const char* name, float weight);
/* Releases one manual override; false for unknown names. */
int32_t wg3d_c_runtime_model_clear_morph(wg3d_runtime* runtime, int32_t model,
                                         const char* name);
/* Releases every manual override and resets the expression label to neutral. */
int32_t wg3d_c_runtime_model_clear_morphs(wg3d_runtime* runtime,
                                          int32_t model);
/* 1 when the asset maps `name`, 0 when absent (or invalid input with error). */
int32_t wg3d_c_runtime_model_has_morph(const wg3d_runtime* runtime,
                                       int32_t model, const char* name);
/* Writes the current weight in [0,1] as of the last advance(); fails for an
 * unknown target or a NULL out pointer. */
int32_t wg3d_c_runtime_model_morph_weight(const wg3d_runtime* runtime,
                                          int32_t model, const char* name,
                                          float* out_weight);
/* Applies a named expression preset (neutral, happy/joy, sad/sorrow, angry,
 * surprised/surprise, relaxed/calm, wink, sleepy, thinking/think, blink) scaled
 * by weight in [0,1], replacing the manual morph layer. */
int32_t wg3d_c_runtime_model_apply_expression(wg3d_runtime* runtime,
                                              int32_t model,
                                              const char* preset, float weight);
/* Borrowed active expression label ("neutral", "happy", "custom", ...). */
const char* wg3d_c_runtime_model_expression_name(const wg3d_runtime* runtime,
                                                 int32_t model);

/* --- face, speaking, gaze/lean and continuous performance ---------------- */

/* Forces a face frame: "auto", "open", "blink", "smile", "sad", "angry";
 * unknown names fail (mirrors Model::setFace()). */
int32_t wg3d_c_runtime_model_set_face(wg3d_runtime* runtime, int32_t model,
                                      const char* name);
const char* wg3d_c_runtime_model_face_name(const wg3d_runtime* runtime,
                                           int32_t model);
const char* wg3d_c_runtime_model_face_mode(const wg3d_runtime* runtime,
                                           int32_t model);
/* Toggles amplitude mouth motion; level is clamped to [0,1]. */
int32_t wg3d_c_runtime_model_set_speaking(wg3d_runtime* runtime,
                                          int32_t model, int32_t speaking,
                                          float level);
/* Current smoothed mouth blend in [0,1] as of the last advance(). */
int32_t wg3d_c_runtime_model_mouth_open(const wg3d_runtime* runtime,
                                        int32_t model, float* out_open);
/* Pose layer: gaze/lean coordinates in [-1,1]; a weight <= 0 releases that
 * layer. Mirrors Model::applyGazeLean(). */
int32_t wg3d_c_runtime_model_apply_gaze_lean(
    wg3d_runtime* runtime, int32_t model, float gaze_x, float gaze_y,
    float gaze_weight, float lean_x, float lean_y, float lean_weight);
/* Fills *out with PerformanceParams defaults. Returns 1, or 0 for NULL. */
int32_t wg3d_c_performance_params_default(wg3d_performance_params* out);
/* Applies breath/sway/head-tilt/spring multipliers with the same attack/release
 * envelope rules as Model::applyPerformance(); updates on the next advance(). */
int32_t wg3d_c_runtime_model_apply_performance(
    wg3d_runtime* runtime, int32_t model,
    const wg3d_performance_params* params, float attack_ms, float release_ms);

/* --- joint probes, two-bone IK, look-at and springs ---------------------- */

/* Model-space joint position; out_xyz must hold 3 floats and is written only
 * on success. */
int32_t wg3d_c_runtime_model_joint_position(const wg3d_runtime* runtime,
                                            int32_t model, const char* joint,
                                            float* out_xyz);
/* Maps a joint-local axis to model space through the current pose; out_xyz
 * must hold 3 floats and is written only on success. */
int32_t wg3d_c_runtime_model_joint_axis(const wg3d_runtime* runtime,
                                        int32_t model, const char* joint,
                                        float axis_x, float axis_y,
                                        float axis_z, float* out_xyz);
/* Installs/replaces a named two-bone IK chain (up to 8 per model); all three
 * joints must form a parent chain and the target is in model space. The solver
 * samples the new chain on the next advance(). */
int32_t wg3d_c_runtime_model_set_two_bone_ik(
    wg3d_runtime* runtime, int32_t model, const char* chain_id,
    const char* root_joint, const char* mid_joint, const char* end_joint,
    float target_x, float target_y, float target_z, float weight);
/* Removes one named chain (empty chain_id addresses the legacy chain). */
int32_t wg3d_c_runtime_model_clear_two_bone_ik(wg3d_runtime* runtime,
                                               int32_t model,
                                               const char* chain_id);
/* Removes every IK chain from the model. */
int32_t wg3d_c_runtime_model_clear_all_two_bone_ik(wg3d_runtime* runtime,
                                                   int32_t model);
/* Fades one existing chain to weight over fade_seconds (<= 0 applies at once). */
int32_t wg3d_c_runtime_model_set_two_bone_ik_weight(wg3d_runtime* runtime,
                                                    int32_t model,
                                                    const char* chain_id,
                                                    float weight,
                                                    float fade_seconds);
/* Rotates one joint's local forward axis toward a model-space target, clamped
 * to max_angle_degrees and blended by weight; weight <= 0 clears look-at. */
int32_t wg3d_c_runtime_model_set_look_at(wg3d_runtime* runtime, int32_t model,
                                         const char* joint, float target_x,
                                         float target_y, float target_z,
                                         float weight,
                                         float max_angle_degrees);
/* Selects the joint-local look-at forward axis (normalized; zero vector fails). */
int32_t wg3d_c_runtime_model_set_look_at_forward(wg3d_runtime* runtime,
                                                 int32_t model, float x,
                                                 float y, float z);
int32_t wg3d_c_runtime_model_clear_look_at(wg3d_runtime* runtime, int32_t model);
/* Live spring chain count, or -1 for an invalid runtime/model. */
int32_t wg3d_c_runtime_model_spring_count(const wg3d_runtime* runtime,
                                          int32_t model);
/* Reads one spring chain into out_state[4] =
 * {angle_x, angle_z, velocity_x, velocity_z}; out_state is written only on
 * success. */
int32_t wg3d_c_runtime_model_spring_state(const wg3d_runtime* runtime,
                                          int32_t model, int32_t index,
                                          float* out_state);
/* 0.169.0 spring collider/guard diagnostics: total resolved collider spheres,
 * 1 when backed by explicit VRMC_springBone groups (0 = humanoid fallback),
 * and the effective collider count for one chain (explicit group bindings, or
 * all colliders in fallback mode). All return -1 for an invalid runtime/model
 * (the per-chain query also for an out-of-range index). */
int32_t wg3d_c_runtime_model_spring_collider_count(const wg3d_runtime* runtime,
                                                   int32_t model);
int32_t wg3d_c_runtime_model_spring_colliders_explicit(
    const wg3d_runtime* runtime, int32_t model);
int32_t wg3d_c_runtime_model_spring_chain_collider_count(
    const wg3d_runtime* runtime, int32_t model, int32_t index);
/* 0.170.0 spring collision detail diagnostics. collider_info writes radius,
 * out_offset[3] (joint-local sphere offset) and out_joint (self-skeleton slot,
 * -1 if unresolved); collider_center writes out_xyz[3] (model-space sphere
 * centre under the current pose); collision_stats writes the latest update's
 * push count and deepest pre-push penetration in metres (both zero when no
 * contact occurred). Outputs are written only on success; all return 1 on
 * success and 0 for an invalid runtime/model/index, NULL output or an
 * unresolved/unposed collider. */
int32_t wg3d_c_runtime_model_spring_collider_info(
    const wg3d_runtime* runtime, int32_t model, int32_t index,
    float* out_radius, float* out_offset, int32_t* out_joint);
int32_t wg3d_c_runtime_model_spring_collider_center(
    const wg3d_runtime* runtime, int32_t model, int32_t index, float* out_xyz);
int32_t wg3d_c_runtime_model_spring_collision_stats(
    const wg3d_runtime* runtime, int32_t model, int32_t* out_pushes,
    float* out_worst_depth);
/* 0.171.0 per-chain spring collision stats for the latest update. Writes that
 * chain's push count and deepest pre-push penetration in metres (both zero when
 * the chain had no contact). Outputs are written only on success; returns 1 on
 * success and 0 for an invalid runtime/model/chain index or NULL output. */
int32_t wg3d_c_runtime_model_spring_chain_collision_stats(
    const wg3d_runtime* runtime, int32_t model, int32_t index,
    int32_t* out_pushes, float* out_worst_depth);
/* 0.172.0 per-collider spring collision stats for the latest update. Writes
 * that collider sphere's push count and deepest pre-push penetration in metres
 * (both zero when the collider had no contact). Outputs are written only on
 * success; returns 1 on success and 0 for an invalid runtime/model/collider
 * index or NULL output. */
int32_t wg3d_c_runtime_model_spring_collider_collision_stats(
    const wg3d_runtime* runtime, int32_t model, int32_t index,
    int32_t* out_pushes, float* out_worst_depth);
/* 0.173.0 per chain x collider spring collision matrix for the latest
 * update. Writes the push count and deepest pre-push penetration in
 * metres for (chain_index, collider_index) (both zero when the pair had
 * no contact). Outputs are written only on success; returns 1 on success
 * and 0 for an invalid runtime/model/chain/collider index or NULL output. */
int32_t wg3d_c_runtime_model_spring_chain_collider_collision_stats(
    const wg3d_runtime* runtime, int32_t model, int32_t chain_index,
    int32_t collider_index, int32_t* out_pushes, float* out_worst_depth);
/* 0.174.0 deepest spring chain x collider contact detail for the latest
 * update. When (chain_index, collider_index) is valid and touched at
 * least once, writes the pre-push spring joint centre in model space
 * (3 floats), the chain-local joint index (0 = root, chain length - 1
 * = tip) and the deepest pre-push penetration in metres, then returns 1.
 * Returns 0 for an invalid runtime/model/chain/collider index, a NULL
 * output, or when the pair had no contact in the latest update; outputs
 * are written only on success. The point and joint index belong to the
 * single deepest push for that pair (the first encountered on a tie). */
int32_t wg3d_c_runtime_model_spring_chain_collider_contact(
    const wg3d_runtime* runtime, int32_t model, int32_t chain_index,
    int32_t collider_index, float* out_xyz, int32_t* out_joint_index,
    float* out_depth);
/* 0.175.0 contact geometry for the same deepest spring chain x collider
 * push reported by wg3d_c_runtime_model_spring_chain_collider_contact().
 * When the pair is valid and touched at least once, writes the collider
 * sphere centre in model space (3 floats), the unit push-out normal from
 * the collider centre toward the pre-push joint centre (3 floats), and the
 * collider sphere surface point along that normal (3 floats), then returns
 * 1. Returns 0 for an invalid runtime/model/chain/collider index, a NULL
 * output, or when the pair had no contact in the latest update; outputs
 * are written only on success. Values belong to the single deepest push
 * for the pair (the first encountered on a tie); the pre-push joint
 * centre equals surface point minus normal times depth. */
int32_t wg3d_c_runtime_model_spring_chain_collider_contact_geometry(
    const wg3d_runtime* runtime, int32_t model, int32_t chain_index,
    int32_t collider_index, float* out_collider_center, float* out_normal,
    float* out_surface_point);
/* 0.176.0 number of spring collision push events recorded during the latest
 * update of a loaded model, in solver order (every push, including repeat
 * passes and multiple joints/colliders, not only the deepest per pair).
 * Writes the non-negative count and returns 1 on success. Returns 0 for an
 * invalid runtime/model, an unloaded model or a NULL output (setting the
 * runtime error); the output is written only on success.
 * wg3d_c_runtime_model_spring_collision_event() describes one event. For
 * event_index in [0, count) it writes chain index, collider index, the
 * chain-local joint index (0 = root, chain length - 1 = tip), the pre-push
 * joint centre in model space (3 floats), the collider sphere centre at that
 * push in model space (3 floats), the unit push-out normal from collider
 * centre toward the pre-push joint centre (3 floats) and the pre-push
 * penetration depth in metres, then returns 1. contact = collider_center +
 * normal * (radius - depth), so the sphere surface point is
 * collider_center + normal * radius. Returns 0 for an invalid runtime/model,
 * an out-of-range event_index (including any index on a model with no
 * events), or any NULL output; outputs are written only on success. */
int32_t wg3d_c_runtime_model_spring_collision_event_count(
    const wg3d_runtime* runtime, int32_t model, int32_t* out_count);
int32_t wg3d_c_runtime_model_spring_collision_event(
    const wg3d_runtime* runtime, int32_t model, int32_t event_index,
    int32_t* out_chain_index, int32_t* out_collider_index,
    int32_t* out_joint_index, float* out_contact,
    float* out_collider_center, float* out_normal, float* out_depth);
/* 0.177.0 rolling cross-update spring collision event history. The model
 * retains the most recent 64 push events (oldest retained first, newest last)
 * across update() calls; history is appended from the same pushes as the
 * per-update event log and is cleared only by load/reload/shutdown.
 * wg3d_c_runtime_model_spring_collision_event_history_stats() writes the
 * retained event count (0..64) and the cumulative total recorded since the
 * model was loaded/reloaded (which may exceed 64), then returns 1; returns 0
 * for an invalid runtime/model, an unloaded model or a NULL output (setting
 * the runtime error), writing outputs only on success.
 * wg3d_c_runtime_model_spring_collision_event_history() describes one
 * retained event in chronological order. For history_index in [0, retained
 * count) it writes chain index, collider index, the chain-local joint index
 * (0 = root, chain length - 1 = tip), the 1-based update serial of the
 * pushOutSpringTips() update that produced the event, the pre-push joint
 * centre in model space (3 floats), the collider sphere centre at that push
 * in model space (3 floats), the unit push-out normal (3 floats) and the
 * pre-push penetration depth in metres, then returns 1. Returns 0 for an
 * invalid runtime/model, an out-of-range history_index or any NULL output;
 * outputs are written only on success. */
int32_t wg3d_c_runtime_model_spring_collision_event_history_stats(
    const wg3d_runtime* runtime, int32_t model, int32_t* out_count,
    uint64_t* out_total);
int32_t wg3d_c_runtime_model_spring_collision_event_history(
    const wg3d_runtime* runtime, int32_t model, int32_t history_index,
    int32_t* out_chain_index, int32_t* out_collider_index,
    int32_t* out_joint_index, uint64_t* out_update_serial,
    float* out_contact, float* out_collider_center, float* out_normal,
    float* out_depth);
int32_t wg3d_c_runtime_model_set_spring_enabled(wg3d_runtime* runtime,
                                                int32_t model,
                                                int32_t enabled);
/* Inertial window/body motion in pixels since the previous frame, fed to the
 * spring solver (mirrors Model::setMotionInput()). */
int32_t wg3d_c_runtime_model_set_motion_input(wg3d_runtime* runtime,
                                              int32_t model, float dx, float dy);

#ifdef __cplusplus
}  /* extern "C" */
#endif

#endif /* WG3D_C_API_H */
