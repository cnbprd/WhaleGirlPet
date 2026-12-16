#ifndef WG3D_PLUGIN_API_H
#define WG3D_PLUGIN_API_H

/*
 * wg3d plugin ABI v1 (0.92.0) — loadable extension modules, data layer.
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
 * Compatibility rules:
 *   - wg3d_host_api starts with struct_size / abi_version / api_version_int.
 *     A plugin must check host->struct_size >= sizeof(wg3d_host_api) and
 *     host->abi_version == WG3D_PLUGIN_ABI_VERSION before using any pointer.
 *     New host functions are appended at the end and bump the ABI version.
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

struct wg3d_host_api {
    uint32_t struct_size;    /* sizeof(wg3d_host_api) in the host */
    uint32_t abi_version;    /* WG3D_PLUGIN_ABI_VERSION of the host */
    int32_t api_version_int; /* WG3D_API_VERSION of the host, e.g. 9200 */
    int32_t reserved;        /* 0; reserved for flags */

    /* Host services, all non-NULL in a complete v1 table. Scene handles keep
       the ownership rules of wg3d/c_api.h: `out` belongs to the host, which
       destroys it after the loader returns. */
    int32_t (*scene_add_object)(wg3d_scene_desc* desc,
                                const wg3d_scene_object* object);
    int32_t (*scene_set_camera)(wg3d_scene_desc* desc,
                                const wg3d_scene_camera* camera);
    int32_t (*register_scene_loader)(const char* extension,
                                     wg3d_plugin_scene_load_fn load, void* user);
    void (*log)(const char* message); /* optional; NULL when the host has no log */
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