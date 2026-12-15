#ifndef WG3D_C_API_H
#define WG3D_C_API_H

/*
 * wg3d C ABI v1 — headless data layer.
 *
 * This header is plain C11: it must compile with a C compiler, not only C++.
 * It exposes the scene description / scene.json layer and version identities.
 * It does NOT expose App, Model, RenderDevice or any GL-owning type: those are
 * still C++-only (see wg3d/app.h and wg3d/model.h).
 *
 * Conventions:
 *   - Functions return 1 on success and 0 on failure unless the docs say
 *     otherwise. Failures set a per-thread message readable with
 *     wg3d_c_last_error().
 *   - Opaque handles are created and destroyed only by the matching
 *     create/destroy pair. Passing NULL never crashes; it fails.
 *   - Strings handed in are copied. Strings handed back are owned by the
 *     handle and stay valid until the handle is destroyed or mutated.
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

#ifdef __cplusplus
}  /* extern "C" */
#endif

#endif /* WG3D_C_API_H */
