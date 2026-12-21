#ifndef WG3D_PLUGIN_API_H
#define WG3D_PLUGIN_API_H

/*
 * wg3d plugin ABI v1 (0.92.0) — loadable extension modules, data layer.
 * 0.93.0 appends services to the host table (v1.1, same ABI version).
 * 0.107.0 appends three registry services (v1.2, same ABI version):
 * custom node types, custom animation sources and resource loaders.
 *
 * A plugin is a shared library (.dll / .so) that exports one C symbol,
 * WG3D_PLUGIN_ENTRY:
 *
 *     WG3D_PLUGIN_EXPORT int32_t wg3d_plugin_entry(const wg3d_host_api* host,
 *                                                  wg3d_plugin_desc* out_desc);
 *
 * The host loads the library with wg3d_c_plugin_load() (see wg3d/c_api.h),
 * passes a host API table and calls the entry point. The plugin fills
 * out_desc and registers its extension points through host->register_* during
 * that call. The entry returns 1 on success; returning 0 makes the host unload
 * the library and drop everything it registered.
 *
 * This header is plain C11 (and C++17). A plugin compiled against it has no
 * link dependency on wg3d: every engine service it may call arrives through
 * wg3d_host_api, so the binary contract is purely a function-pointer table.
 *
 * Compatibility rules (revised in 0.93.0):
 *   - wg3d_host_api starts with struct_size / abi_version / api_version_int /
 *     reserved and only ever grows by appending fields at the end.
 *   - WG3D_PLUGIN_ABI_VERSION changes only for an incompatible change
 *     (reordering, a changed field/parameter type, a changed entry point).
 *     Appending fields keeps the ABI version; struct_size is the negotiation:
 *       * the host always sets struct_size = sizeof(its table);
 *       * a plugin must verify host->abi_version == WG3D_PLUGIN_ABI_VERSION
 *         and host->struct_size >= the size of the field group it uses.
 *     So a plugin built against the 0.92 table (48 B) keeps working on a host
 *     with a larger table, and a plugin that needs a newer service returns 0
 *     (clean refusal) when the host's struct_size is too small.
 *     Field footprints: v1.0 (0.92.0) = 48 B, v1.1 (0.93.0) = 80 B,
 *     v1.2 (0.107.0) = 104 B.
 *   - wg3d_plugin_desc starts with struct_size (set by the host to
 *     sizeof(wg3d_plugin_desc) before the call) and plugin_abi_version (set by
 *     the plugin to WG3D_PLUGIN_ABI_VERSION).
 *   - Strings in the descriptor must have static storage duration.
 */

#include <stdint.h>

#include "wg3d/c_api.h"
#include "wg3d/version.h"

#ifdef __cplusplus
extern "C" {
#endif

#define WG3D_PLUGIN_ENTRY "wg3d_plugin_entry"

#if defined(_WIN32)
#define WG3D_PLUGIN_EXPORT __declspec(dllexport)
#elif defined(__GNUC__)
#define WG3D_PLUGIN_EXPORT __attribute__((visibility("default")))
#else
#define WG3D_PLUGIN_EXPORT
#endif

typedef struct wg3d_host_api wg3d_host_api;
typedef struct wg3d_plugin_desc wg3d_plugin_desc;

/*
 * Scene loader extension point. A plugin registers one loader per file
 * extension (leading dot + 1-15 chars of [A-Za-z0-9_], case-insensitive;
 * ".json" is reserved for the built-in loader). When a host calls
 * wg3d_c_scene_load() on a matching path, the callback fills `out` through
 * host->scene_add_object() / host->scene_set_camera() and returns 1. On
 * failure it returns 0 and may put a NUL-terminated message into `error`
 * (error_size bytes including the terminator; may be empty).
 */
typedef int32_t (*wg3d_plugin_scene_load_fn)(void* user, const char* path,
                                             wg3d_scene_desc* out, char* error,
                                             int32_t error_size);

typedef int32_t (*wg3d_plugin_register_scene_loader_fn)(
    const char* extension, wg3d_plugin_scene_load_fn load, void* user);

/*
 * Scene saver extension point (0.93.0, host table v1.1). Same extension
 * rules as loaders, separate namespace: a plugin may register both a loader
 * and a saver for the same extension. When a host calls wg3d_c_scene_save()
 * on a matching path, it has already validated `scene` with
 * validateSceneDesc(); the callback writes the file and returns 1, or returns
 * 0 and may put a NUL-terminated message into `error` (error_size bytes
 * including the terminator; may be empty). `scene` and its borrowed strings
 * stay valid only for the duration of the call.
 */
typedef int32_t (*wg3d_plugin_scene_save_fn)(void* user, const char* path,
                                             const wg3d_scene_desc* scene,
                                             char* error, int32_t error_size);

typedef int32_t (*wg3d_plugin_register_scene_saver_fn)(
    const char* extension, wg3d_plugin_scene_save_fn save, void* user);

/*
 * Custom node type extension point (0.107.0, host table v1.2).
 *
 * A node type is a named value producer: the host owns the instance lifetime
 * and calls update() with the caller's time and delta, expecting four finite
 * outputs. Type names are 1-31 chars of [A-Za-z0-9_.-], case-insensitive,
 * normalized to lowercase; a duplicate name is rejected. All three callbacks
 * are required. create() receives the args string passed to
 * wg3d_c_node_create() (never NULL, may be empty) and returns an opaque
 * instance pointer, or NULL on failure with an optional message in `error`
 * (error_size bytes including the terminator; may be empty). destroy() frees
 * the instance; the host calls it on wg3d_c_node_destroy() and before a
 * plugin is unloaded, without holding any host lock. update() returns 1 and
 * writes out_value[0..3], or 0 with an optional error message. Callbacks must
 * not throw across the C boundary.
 */
typedef void* (*wg3d_plugin_node_create_fn)(void* user, const char* args,
                                            char* error, int32_t error_size);
typedef int32_t (*wg3d_plugin_node_update_fn)(void* user, void* instance,
                                              float time, float delta,
                                              float* out_value, char* error,
                                              int32_t error_size);
typedef void (*wg3d_plugin_node_destroy_fn)(void* user, void* instance);
typedef int32_t (*wg3d_plugin_register_node_type_fn)(
    const char* type, wg3d_plugin_node_create_fn create,
    wg3d_plugin_node_update_fn update,
    wg3d_plugin_node_destroy_fn destroy, void* user);

/*
 * Custom animation source extension point (0.107.0, host table v1.2).
 *
 * An animation source is a named sampler: a fixed duration (> 0, finite) and
 * a value_count in 1..64. Names use the same rules as node types (1-31 chars
 * of [A-Za-z0-9_.-], lowercase, unique). sample() writes value_count finite
 * floats for `time` (the host validates finite time) into out_values and
 * returns 1, or returns 0 with an optional error message. `user` is the
 * pointer passed at registration.
 */
typedef int32_t (*wg3d_plugin_anim_sample_fn)(void* user, float time,
                                              float* out_values,
                                              int32_t value_count,
                                              char* error, int32_t error_size);
typedef int32_t (*wg3d_plugin_register_anim_source_fn)(
    const char* name, float duration, int32_t value_count,
    wg3d_plugin_anim_sample_fn sample, void* user);

/*
 * Resource loader extension point (0.107.0, host table v1.2).
 *
 * One loader per file extension (same rules as scene loaders: leading dot + 1-15
 * chars of [A-Za-z0-9_], case-insensitive, ".json" reserved). load() reads the
 * file, writes a borrowed pointer to `size` bytes (size >= 0, <= 64 MiB) into
 * *out_data / *out_size (the bytes stay valid until load() returns), and
 * returns 1; the host copies the bytes into a wg3d_resource owned by the
 * caller. On failure it returns 0, sets *out_size to 0, and may write a
 * message into `error` (error_size bytes including the terminator; may be
 * empty). `user` is the pointer passed at registration.
 */
typedef int32_t (*wg3d_plugin_resource_load_fn)(
    void* user, const char* path, const unsigned char** out_data,
    int32_t* out_size, char* error, int32_t error_size);
typedef int32_t (*wg3d_plugin_register_resource_loader_fn)(
    const char* extension, wg3d_plugin_resource_load_fn load, void* user);

struct wg3d_host_api {
    uint32_t struct_size;    /* sizeof(wg3d_host_api) in the host */
    uint32_t abi_version;    /* WG3D_PLUGIN_ABI_VERSION of the host */
    int32_t api_version_int; /* WG3D_API_VERSION of the host, e.g. 9300 */
    int32_t reserved;        /* 0; reserved for flags */

    /* v1.0 services (40 B end offset = 48 B table). Scene handles keep the
       ownership rules of wg3d/c_api.h: `out` belongs to the host, which
       destroys it after the loader returns. */
    int32_t (*scene_add_object)(wg3d_scene_desc* desc,
                                const wg3d_scene_object* object);
    int32_t (*scene_set_camera)(wg3d_scene_desc* desc,
                                const wg3d_scene_camera* camera);
    int32_t (*register_scene_loader)(const char* extension,
                                     wg3d_plugin_scene_load_fn load, void* user);
    void (*log)(const char* message); /* optional; NULL when the host has no log */

    /* v1.1 services (0.93.0, table grows 48 -> 80 B; check struct_size >= 80
       before touching this group). Read access to the scene being saved and
       the saver registration entry point. */
    int32_t (*scene_object_count)(const wg3d_scene_desc* desc);
    int32_t (*scene_get_object)(const wg3d_scene_desc* desc, int32_t index,
                                wg3d_scene_object* out);
    int32_t (*scene_get_camera)(const wg3d_scene_desc* desc,
                                wg3d_scene_camera* out);
    int32_t (*register_scene_saver)(const char* extension,
                                    wg3d_plugin_scene_save_fn save, void* user);

    /* v1.2 services (0.107.0, table grows 80 -> 104 B; check struct_size >= 104
       before touching this group). Custom node types, animation sources and
       resource loaders. Each registry is independent and cleared when its
       plugin is unloaded (active node instances are destroyed first). */
    int32_t (*register_node_type)(const char* type,
                                  wg3d_plugin_node_create_fn create,
                                  wg3d_plugin_node_update_fn update,
                                  wg3d_plugin_node_destroy_fn destroy,
                                  void* user);
    int32_t (*register_anim_source)(const char* name, float duration,
                                    int32_t value_count,
                                    wg3d_plugin_anim_sample_fn sample,
                                    void* user);
    int32_t (*register_resource_loader)(const char* extension,
                                        wg3d_plugin_resource_load_fn load,
                                        void* user);
};

struct wg3d_plugin_desc {
    uint32_t struct_size;        /* set by the host: sizeof(wg3d_plugin_desc) */
    uint32_t plugin_abi_version; /* set by the plugin: WG3D_PLUGIN_ABI_VERSION */
    const char* name;            /* required, static storage, unique per host */
    const char* version;         /* required, plugin's own version string */
    const char* description;     /* optional */
    void (*shutdown)(void);      /* optional; called once before the library is unloaded */
};

/* Signature of the single exported entry point. */
typedef int32_t (*wg3d_plugin_entry_fn)(const wg3d_host_api* host,
                                        wg3d_plugin_desc* out_desc);

#ifdef __cplusplus
}  /* extern "C" */
#endif

#endif /* WG3D_PLUGIN_API_H */