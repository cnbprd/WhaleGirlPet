#ifndef WG3D_PLUGIN_API_H
#define WG3D_PLUGIN_API_H

/*
 * wg3d plugin ABI v1 (0.92.0) — loadable extension modules, data layer.
 * 0.93.0 appends services to the host table (v1.1, same ABI version).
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
 *     Field footprints: v1.0 (0.92.0) = 48 B, v1.1 (0.93.0) = 80 B.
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