#pragma once

#include <cstdint>
#include <memory>
#include <string>
#include <vector>

#include "pose_frame.h"
#include "wg3d/version.h"

// 0.177.0: fixed capacity of the rolling cross-update spring collision event
// history (public Model::springCollisionEventHistory* accessors). Event
// history total can exceed this; only the most recent events are retained.
#define WG3D_SPRING_COLLISION_EVENT_HISTORY_CAPACITY 64

// v3.3.2 performance layer: continuous body targets separate from the face
// emotion. Defaults are neutral multipliers; an old client that never calls
// applyPerformance() keeps the previous fixed idle breath/sway.
struct WG3D_EXPERIMENTAL PerformanceParams {
    float breathRate = 1.0f;       // multiplier of the 3.2 s baseline
    float breathDepth = 1.0f;      // multiplier of spine/chest pitch
    float swayAmp = 1.0f;          // multiplier of the 6.4 s sway
    float headTilt = 0.0f;         // -1..1, applied as head/neck roll
    float springStiffness = 1.0f;  // multiplier of VRM stiffness
    float springDrag = 1.0f;       // multiplier of VRM drag
};

// 0.97.0 toon / cel shading. `bands` is the number of diffuse steps (clamped
// to 2..8), `shadowStrength` how deeply the ambient term darkens on the shadow
// side (0..1), `rimStrength` the thresholded cool rim light (0..1),
// `outlineWidth` the object-space inverted-hull expansion (0 disables the
// outline pass; clamped to 0..0.05), and `outlineColor` the RGBA outline color
// (each channel 0..1). 0.98.0 adds `faceLift` (0..1, default 0.55): how far
// face-atlas pixels are pulled toward the fully lit band so the expression
// stays readable. 0.99.0 adds `rimColor` (RGB 0..1, default {0.62, 0.80,
// 1.0}, the previous hardcoded rim tint), `shadowTint` (RGB 0..1, default
// {1, 1, 1}, multiplied into the ambient term before `shadowStrength`) and
// `outlinePixels` (screen-space outline width in pixels, clamped 0..16;
// > 0 overrides the object-space `outlineWidth`, 0 keeps object-space mode).
// Defaults keep the outline thin and readable on a ~1.6 m character. The
// smooth path is untouched while toon is disabled.
struct WG3D_STABLE ToonStyle {
    int bands = 3;
    float shadowStrength = 0.65f;
    float rimStrength = 0.35f;
    float outlineWidth = 0.008f;
    float outlineColor[4] = {0.07f, 0.08f, 0.14f, 1.0f};
    float faceLift = 0.55f;
    float rimColor[3] = {0.62f, 0.80f, 1.0f};
    float shadowTint[3] = {1.0f, 1.0f, 1.0f};
    float outlinePixels = 0.0f;
};

// Minimal glTF 2.0 (GLB) skinned-mesh model for the WhaleGirl 3D shell.
// Supports: one buffer, bufferViews/accessors, triangles, materials with
// baseColorFactor + baseColorTexture, node hierarchy, skins, and LINEAR
// TRS animation.  It is intentionally not a general glTF implementation.
class WG3D_STABLE Model {
public:
    struct Impl;

    Model();
    ~Model();

    Model(const Model&) = delete;
    Model(Model&&) noexcept;
    Model& operator=(const Model&) = delete;

    bool load(const std::string& path);
    // Header/table inspection only: no GL context, no shader, no full decode.
    // Used by `whale3d-cook --validate` to report version and sidecar assets
    // even when the caller cannot create a window.
    struct CookedInfo {
        std::uint32_t version = 0;
        std::uint32_t nodes = 0;
        std::uint32_t textures = 0;
        std::vector<std::string> assets;
    };
    static bool inspectCooked(const std::string& path, CookedInfo& info,
                              std::string* error = nullptr);
    // Loads a cooked .wgm only. An app that uses this (and never load()) can
    // link without loader_gltf.cpp, i.e. without any glTF/JSON/stb code.
    bool loadCookedAsset(const std::string& path);
    // Copy CPU asset/pose state and GL handles without uploading a second copy
    // of the textures/VAOs. The clone has its own nodes, skins, pose, springs
    // and clip state; the returned Model must not outlive the source Model.
    std::unique_ptr<Model> cloneInstance() const;
    // Step 12: write the currently loaded model as a cooked .wgm, and load one.
    // The cook path requires WHALE3D_COOK_CAPTURE=1 so loadImpl() keeps the CPU
    // vertex/texture data it otherwise frees right after the GPU upload.
    bool saveCooked(const std::string& path);
    const std::string& sourcePath() const;
    // Evaluation stage: updates envelopes, samples animation, solves springs
    // and joint matrices, and fills poseFrame(). Contains no GL calls.
    void update(float timeSeconds);
    // Submission stage: uploads the morphed vertex buffer when poseFrame()
    // marks it pending. Separated so update() can run headless/CPU-only.
    void submit();
    // Reads poseFrame() plus the per-skin joint matrices; no face arbitration.
    // Step 25.3: per-object material override (multiplies the material table).
    // Step 25.4: force every primitive of this object through material slot N.
    // Negative keeps the asset's own per-primitive material.
    void setMaterialOverride(int slot);
    // 0.122.0 readback for hosts/preview tools.
    int materialOverride() const;
    // Key light direction in world space. v0.206 normalizes finite non-zero
    // input in double on the CPU so the shader never has to square a huge
    // vector or divide by zero. Default is the value the draw loop used to
    // hardcode. Non-finite and zero-length input is ignored.
    void setLightDir(float x, float y, float z);

    // 0.97.0 toon shading. Call after load(); both setters return false when
    // the model is not loaded (and setToonStyle also rejects non-finite
    // inputs without changing the current style). setToon(true) switches the
    // base model pass to quantized cel lighting and, when outlineWidth > 0,
    // registers one built-in inverted-hull outline pass (same program, extra
    // draw per batch, counted in drawStats()); disabled or outlineWidth == 0
    // removes only that built-in pass. `WHALE3D_TOON=1` enables the default
    // style at load time for hosts that cannot call the API. `style()` is
    // copied by cloneInstance(); toggling a clone does not rewire its source.
    bool setToon(bool enabled);
    bool toonEnabled() const;
    bool setToonStyle(const ToonStyle& style);
    ToonStyle toonStyle() const;

    // v0.77 skinning palette. Skins of up to 128 joints go through the
    // uJoints uniform array; larger skins (up to the 1024-row palette texture)
    // are uploaded as an RGBA32F palette and fetched per vertex. setSkinPalette
    // (true) forces the texture path for every skin, which hosts use to keep a
    // single code path across assets; it is also how the palette test compares
    // both paths on one frame. Returns false when the model is not loaded.
    bool setSkinPalette(bool enabled);
    bool skinPalette() const;
    // Largest joint count across the asset's skins; 0 when nothing is skinned.
    int skinJointCount() const;

    // v0.79.0: how many joint-palette texture uploads the most recent draw()
    // issued. Joint matrices are constant inside one draw, so a model whose
    // batches share a skin should report 1 here no matter how many batches it
    // has; 0 means no batch took the texture path. WHALE3D_PALETTE_DEDUPE=0
    // restores the 0.77 behaviour of uploading once per batch, which is how
    // the A/B side of the upload-count test is produced.
    int paletteUploads() const;

    int materialCount() const;

    // 0.100.0 per-material unlit. A model loaded from glTF sets this on
    // materials that carry KHR_materials_unlit without VRMC_materials_mtoon;
    // .wgm v9 stores the flag, and v4-v8 cooked files default to lit. The
    // setter flips one slot at runtime (including on loaded .wgm models),
    // refuses an invalid slot or an unloaded model, and returns the previous
    // state through materialUnlit(). An unlit slot outputs its albedo
    // directly after texture sampling, skipping the toon and smooth lighting
    // branches (outline passes are unchanged).
    bool setMaterialUnlit(int slot, bool unlit);
    bool materialUnlit(int slot) const;

    // E3: cooked node identity. The index is the file's node order; the name is
    // the stable handle scene and gameplay code use ("hand_R", "camera_follow").
    // nodeIndex() returns -1 for an unknown name; nodeName() returns an empty
    // string for an out-of-range index.
    int nodeCount() const;
    const std::string& nodeName(int node) const;
    int nodeIndex(const std::string& name) const;

    // Gameplay/dynamics hook: add a local rotation offset to a named node.
    // The offset is composed after the animation sample on every update, and
    // is cleared by clearNodeRotation(). A node baked as a matrix (hasMatrix)
    // cannot be offset and returns false. Values are normalized (in double
    // precision since 0.183 so large finite quaternions do not overflow); a
    // zero quaternion is rejected.
    bool setNodeRotation(const std::string& name, float x, float y, float z, float w);
    bool clearNodeRotation(const std::string& name);
    void clearNodeRotations();
    // v0.168: local rotation override on a self-skeleton (wgm) joint, composed
    // after clip/animation sampling and before skinning. Unlike setNodeRotation
    // (scene nodes only) this reaches the selfSkel joints used by QBan's body.
    // v0.183: names use the same loose rule as jointPosition/projectJoint
    // (case-insensitive, "mixamorig:" prefix optional) and large finite
    // quaternions normalize in double precision instead of collapsing.
    bool setSelfJointRotation(const std::string& name, float x, float y, float z, float w);
    bool clearSelfJointRotation(const std::string& name);
    void clearSelfJointRotations();

    // Read-only view of the node's current local TRS (after the most recent
    // update). Useful for tests and for a consumer that wants to mirror the
    // same value into a second render path.
    bool nodeLocalTransform(int node, float translation[3], float rotation[4],
                            float scale[3]) const;

    void setTint(float r, float g, float b, float a = 1.0f);
    // Non-finite tint channels are ignored (state unchanged).
    // 0.122.0 readback (RGBA, 4 floats) and local-space AABB of the loaded
    // model for host-side framing/culling. Bounds use the retained CPU vertex
    // positions transformed by each mesh node's current global matrix; they are
    // rest/pose-node bounds, not skin-deformed bounds. Returns false for an
    // unloaded model, a GPU-only clone without CPU vertices, or NULL outputs.
    void tint(float out_rgba[4]) const;
    bool localBounds(float out_min[3], float out_max[3]) const;

    // Per-draw overrides. The values are alive only for one draw call, so the
    // same Model can render several scene objects with different tints,
    // material slots or toon styles without cloning its GPU state.
    struct DrawParams {
        const float* tint = nullptr;  // RGBA; nullptr keeps setTint()/material color
        int materialOverride = -1;    // <0 keeps the primitive's own material
        // 0.98.0 per-draw toon override. `toon` (when non-null) renders this
        // draw with that style and enables cel shading + its outline even if
        // the model-level toon is off; values are clamped like setToonStyle(),
        // and a non-finite style is ignored (the model-level state is used).
        // `disableToon = true` forces the smooth path for this draw even if
        // the model-level toon is on. `toon` takes precedence when both are
        // set. Neither field mutates toonEnabled()/toonStyle().
        const ToonStyle* toon = nullptr;
        bool disableToon = false;
    };

    void draw(const float viewProjection[16]);
    // v3.3 decouple step 6: the node's world matrix is passed in instead of
    // being implied by a fixed root transform, so one model can be drawn at
    // several places (or several models side by side) from the same pose.
    // v0.183: a NULL or non-finite viewProjection/modelMatrix is ignored
    // before any GL submission or lastViewProj/lastModel cache update.
    void draw(const float viewProjection[16], const float modelMatrix[16]);
    void draw(const float viewProjection[16], const float modelMatrix[16],
              const DrawParams& params);

    // Stage 23: how the model's primitives are submitted. A cooked asset can
    // merge primitives that share (skin, material, element mode) into one
    // index buffer; batches is the number of draw calls the model will issue.
    struct DrawPlanStats {
        int primitives = 0;
        int batches = 0;
        int mergedBatches = 0;
        int maxBatchPrimitives = 0;
        int morphPrimitives = 0;
        int morphBatches = 0;
        int suppressedMorphPrimitives = 0;
    };
    DrawPlanStats drawPlanStats() const;

    // Stage 24: per-model submission counters. The process-wide FrameStats in
    // RenderDevice answers "what did the frame submit"; this answers "which
    // model submitted it" without a second GL query. The shell resets these at
    // the start of each frame and logs one line per draw group every 120 frames.
    struct DrawStats {
        std::uint64_t drawCalls = 0;
        std::uint64_t triangles = 0;
        std::uint64_t morphSourceUploads = 0;
        std::uint64_t morphMergedUploads = 0;
        std::uint64_t morphBytes = 0;
    };
    DrawStats drawStats() const;
    void resetDrawStats();

    // E4 instancing: draw the whole model once per instance from one grouped
    // submit. `instanceMatrices` holds `instanceCount` column-major 16-float
    // world matrices; the shader reads the model matrix from a uniform array
    // indexed by gl_InstanceID. Batches larger than 16 are split into
    // consecutive chunks; the return value is the number of glDraw* calls
    // submitted (0 if the model/context cannot draw). Used by the scene's
    // grouped submit; the plain draw() path is unchanged.
    // Only a single-node, single-mesh, unskinned model is safe: the instanced
    // path intentionally ignores node-local transforms and skinning.
    // v0.183: NULL or non-finite viewProjection / instance matrices return 0
    // without submitting GL work.
    bool canDrawInstanced() const;
    int drawInstanced(const float viewProjection[16],
                      const float* instanceMatrices, int instanceCount,
                      const DrawParams& params);
    void shutdown();

    // H9 path B: after the EGL context is lost and a new one is current, the
    // GPU-owning Model recreates its program, textures, VAOs and buffers from
    // the CPU copy kept by the cooked loader. Returns false for clones or for
    // assets loaded through the glTF path (which does not retain CPU data).
    bool rebuildGpuAfterContextLoss();
    // A clone shares the source's GL handle table; after the source rebuilds,
    // copy the new table and device binding into the clone. The clone never
    // deletes those handles (ownsGpu == false).
    bool rebindGpuFrom(const Model& source);
    bool ownsGpu() const;

    bool loaded() const;
    int triangleCount() const;
    int jointCount() const;
    // Part picking (2026-12-13). Casts a ray through NDC ([-1,1], y up) using the
    // view-projection saved by the last draw() call and returns the first joint
    // sphere it hits. The engine answers "which bone", not "which body part":
    // the host maps joint names to head/hand/tail semantics. Returns false when
    // the model has no joints, is unloaded (including a default-constructed or
    // shut-down model), was never drawn, either NDC coordinate is non-finite,
    // or the ray misses. `out` is written only when a joint is hit.
    struct JointHit {
        int index = -1;         // slot in jointCount() order
        const char* name = "";  // node name, owned by the model
        float distance = 0.0f;  // world units from the ray origin
    };
    bool pickJoint(float ndcX, float ndcY, JointHit& out) const;
    // Projection counterpart (0.69.0). Returns the NDC position of a named
    // joint using the matrices saved by the last draw(). NDC is [-1,1] with y
    // up; ndcZ receives the clip-space depth (optional). The joint is looked up
    // with the same loose, case-insensitive name rule as the animation tracks
    // ("mixamorig:Head" and "Head" both resolve). Returns false before the first
    // draw, for unknown names, or when the joint is behind the camera. One frame
    // behind by nature: the host calls it after draw() and uses it next frame.
    // v0.183: also returns false without touching ndcX/ndcY/ndcZ when the
    // projected result overflows to a non-finite value.
    bool projectJoint(const char* jointName, float& ndcX, float& ndcY,
                      float* ndcZ = nullptr) const;
    // Model-space counterpart (0.72.0): the named joint's translation from the
    // last evaluation, before the node/scene transform. Useful as an IK target
    // source and for debug probes. Returns false for unknown names or before
    // the first successful update.
    bool jointPosition(const char* jointName, float& x, float& y,
                       float& z) const;
    int morphTargetCount() const;
    // v3.4 public morph API. Names are the 13 VRoid Fcl_* slots plus the 52
    // ARKit names the cooked asset actually maps (65 total). `setMorph` writes
    // a manual override that wins over emotion, speaking, blink and gaze for
    // that slot; `clearMorph` releases one slot, `clearMorphs` releases all.
    // Weights are clamped to [0,1]; a non-finite weight is rejected without
    // changing the slot. Unknown or absent targets return false.
    bool setMorph(const std::string& name, float weight);
    bool clearMorph(const std::string& name);
    void clearMorphs();
    bool hasMorph(const std::string& name) const;
    float morphWeight(const std::string& name) const;
    int morphNameCount() const;
    const char* morphName(int index) const;
    // v3.4 expression presets. A preset replaces the manual morph layer with
    // a fixed set of ARKit weights scaled by `weight`; "neutral" clears it.
    // Supported: neutral, happy/joy, sad/sorrow, angry, surprised/surprise,
    // relaxed/calm, wink, sleepy, thinking/think, blink. A non-finite weight
    // returns false and leaves the current expression untouched.
    bool applyExpression(const std::string& preset, float weight = 1.0f);
    const char* expressionName() const;
    int animationCount() const;
    int springCount() const;
    // Reads one spring chain's bend angles and angular velocities. Index is the
    // same order as springCount(); false when out of range or not loaded.
    bool springState(int index, float& angleX, float& angleZ,
                     float& velocityX, float& velocityZ) const;
    // 0.169.0 spring collider/guard diagnostics: total resolved collider
    // spheres, whether they came from explicit VRMC_springBone groups (false
    // means the humanoid fallback list), and how many colliders a chain is
    // actually tested against (-1 for an invalid index). In fallback mode every
    // chain is tested against all colliders; in explicit mode only its groups.
    int springColliderCount() const;
    bool springCollidersExplicit() const;
    int springChainColliderCount(int index) const;
    // 0.170.0 spring collision detail diagnostics: one resolved collider's
    // radius, local-space offset and owning self-skeleton slot (-1 if its node
    // was unresolved), the sphere centre in model space under the current pose,
    // and the collision response from the latest update (sphere pushes and
    // deepest pre-push penetration in metres; both zero when no contact).
    // Definition/centre queries return false for an invalid index or an
    // unresolved/unposed collider; stats returns false when not loaded.
    bool springColliderInfo(int index, float& radius, float offset[3],
                            int& jointSlot) const;
    bool springColliderCenter(int index, float center[3]) const;
    bool springCollisionStats(int& pushes, float& worstDepth) const;
    // 0.171.0 per-chain collision stats for the latest update: pushes and
    // deepest pre-push penetration for one spring chain (same index order as
    // springCount()). Both are zero when that chain had no contact. Returns
    // false for an invalid chain index or when the model is not loaded.
    bool springChainCollisionStats(int index, int& pushes,
                                   float& worstDepth) const;
    // 0.172.0 per-collider collision stats for the latest update: pushes and
    // deepest pre-push penetration for one resolved collider sphere (same index
    // order as springColliderCount()). Both are zero when that collider had no
    // contact. Returns false for an invalid collider index or when the model is
    // not loaded.
    bool springColliderCollisionStats(int index, int& pushes,
                                      float& worstDepth) const;
    // 0.173.0 per chain x collider collision matrix for the latest
    // update: pushes and deepest pre-push penetration for the pair
    // (chainIndex, colliderIndex), with the chain indexed like
    // springCount() and the collider like springColliderCount(). Both
    // are zero when that pair had no contact. Returns false for an
    // invalid chain or collider index, or when the model is not loaded;
    // outputs are written only on success.
    bool springChainColliderCollisionStats(int chainIndex,
                                           int colliderIndex,
                                           int& pushes,
                                           float& worstDepth) const;
    // 0.174.0 deepest chain x collider contact detail for the latest
    // update. For a valid pair that had at least one contact, returns
    // true and writes the pre-push spring joint centre in model space,
    // the chain-local joint index (0 = root, chain length - 1 = tip)
    // and the deepest pre-push penetration in metres. The position and
    // joint index belong to the single deepest push for that pair (the
    // first encountered on a tie). Returns false for an invalid chain
    // or collider index, a NULL contact array, an unloaded model, or a
    // pair with no contact; outputs are written only on success.
    bool springChainColliderContact(int chainIndex, int colliderIndex,
                                    float contact[3], int& jointIndex,
                                    float& depth) const;
    // 0.175.0 contact geometry for the same deepest chain x collider push
    // reported by springChainColliderContact(). For a valid pair that had
    // at least one contact, returns true and writes the collider sphere
    // centre in model space at that push, the unit push-out normal pointing
    // from the collider centre toward the pre-push joint centre, and the
    // sphere surface point on the collider along that normal. The values
    // belong to the single deepest push for the pair (the first encountered
    // on a tie); contact = surfacePoint - normal * depth. Returns false for
    // an invalid chain or collider index, a NULL output array, an unloaded
    // model, or a pair with no contact; outputs are written only on success.
    bool springChainColliderContactGeometry(int chainIndex,
                                            int colliderIndex,
                                            float colliderCenter[3],
                                            float normal[3],
                                            float surfacePoint[3]) const;
    // 0.176.0 total spring collision push events recorded during the latest
    // update, in solver order. Every push is one event (including repeated
    // passes, joints and colliders), not only the deepest push per pair.
    // Returns 0 for an unloaded model or when no contact happened.
    int springCollisionEventCount() const;
    // 0.176.0 describe one spring collision push event from the latest
    // update. For eventIndex in [0, springCollisionEventCount()) returns
    // true and writes the chain index (like springCount()), collider index
    // (like springColliderCount()), chain-local joint index (0 = root,
    // chain length - 1 = tip), pre-push joint centre in model space
    // (contact), collider sphere centre at that push in model space
    // (colliderCenter), unit push-out normal from collider centre toward
    // the pre-push joint centre, and the pre-push penetration depth in
    // metres. contact = colliderCenter + normal * (radius - depth), so the
    // sphere surface point is colliderCenter + normal * radius. Returns
    // false for an unloaded model, an out-of-range eventIndex or any NULL
    // output array; outputs are written only on success.
    bool springCollisionEvent(int eventIndex, int& chainIndex,
                              int& colliderIndex, int& jointIndex,
                              float contact[3], float colliderCenter[3],
                              float normal[3], float& depth) const;
    // 0.177.0 rolling cross-update spring collision event history. The model
    // retains the most recent 64 push events (oldest retained event first,
    // newest last) across update() calls. History and the per-update event
    // log are appended from the same pushes; the history is not cleared by a
    // new update, only by load/reload/shutdown.
    // Returns the number of retained events (0..64; 0 when unloaded).
    int springCollisionEventHistoryCount() const;
    // Total push events recorded since the model was loaded/reloaded,
    // including events already evicted from the 64-entry ring. Returns 0
    // when unloaded.
    unsigned long long springCollisionEventHistoryTotal() const;
    // 0.177.0 describe one retained history event in chronological order.
    // For historyIndex in [0, springCollisionEventHistoryCount()) returns
    // true and writes the same fields as springCollisionEvent() plus the
    // 1-based updateSerial of the pushOutSpringTips() update that produced
    // the event. Returns false for an unloaded model, an out-of-range index
    // or any NULL output array; outputs are written only on success.
    bool springCollisionEventHistory(
        int historyIndex, int& chainIndex, int& colliderIndex,
        int& jointIndex, unsigned long long& updateSerial, float contact[3],
        float colliderCenter[3], float normal[3], float& depth) const;
    bool usesVrm() const;
    const std::string& error() const;

    // Window/body motion in pixels since the previous frame. The spring-bone
    // solver uses it as an inertial input; it never changes the mesh itself.
    // Non-finite input is ignored so drag lean and springs stay finite.
    void setMotionInput(float dx, float dy);
    void setSpringEnabled(bool enabled);

    // Selects the runtime sampler. "ozz" uses ozz-animation; "self" keeps
    // the original hand-written sampler as a reference/fallback.
    bool setAnimator(const std::string& name);
    bool usesOzz() const;
    const char* animatorName() const;

    // Clip selection: "idle" or "walk". Returns false if the clip is not
    // available (the self sampler only has the GLB idle clip).
    bool setClip(const std::string& name);
    void nextClip();
    const char* clipName() const;

    // v0.104.0: loop mode for normal clip playback and for each layer.
    // Loop (the default) wraps 0 -> duration and keeps the 0.102 reverse rules.
    // PingPong reflects at both ends: the playhead travels to duration, then
    // back to 0, then forward again, without repeating the endpoint frames.
    // Enabling PingPong detaches onto an owned transport clock seeded from
    // the phase currently shown so the pose does not jump; switching back to
    // Loop keeps that phase. setClipTime()/setClipLayerAtTime() reset the
    // bounce to the forward leg (speed sign still picks the initial direction).
    // One-shot playback (playClipOnce/queueClip) ignores PingPong: a one-shot
    // still starts at 0 (or duration when clipSpeed() < 0) and hands back once.
    enum class ClipLoopMode : int { Loop = 0, PingPong = 1 };
    bool setClipLoopMode(ClipLoopMode mode);
    ClipLoopMode clipLoopMode() const;

    // v0.78.0: clip transport. Sampling normally follows the absolute clock
    // handed to update(), so two models started at different times sit at
    // different phases. These four calls let a host own that phase:
    //   setClipSpeed(rate) - 0 freezes the clip and the procedural idle offsets
    //       (breath/sway); spring chains keep integrating on dt, and face /
    //       blink / emotion still run. Clamped to [-4, 4] (v0.102.0: a
    //       negative rate plays backward and a looping clip wraps 0 ->
    //       duration); 1.0f before any other transport call is a no-op, so
    //       untouched models stay bit-identical. Non-finite input leaves the
    //       current rate unchanged.
    //   setClipTime(sec)   - seeks inside the active clip, wrapped into
    //       [0, duration). Returns false when no clip is loaded or sec is
    //       non-finite (the current clock is left unchanged).
    //   clipTime()         - current offset inside the active clip, seconds.
    //   clipDuration()     - active clip length, 0 when there is none.
    // The first transport call seeds the internal clock from the current
    // frame, so the pose continues instead of snapping to t=0.
    void setClipSpeed(float rate);
    float clipSpeed() const;
    bool setClipTime(float seconds);
    float clipTime() const;
    float clipDuration() const;

    // v0.80.0: crossfade length for idle/walk switches. The cooked asset
    // carries its own value; this overrides it for every following switch
    // (clamped to [0, 2] seconds, 0 = hard cut). A negative value restores the
    // asset default; non-finite values are ignored. The value is read when a
    // switch starts, so calling it in the middle of a fade does not rescale
    // the fade that is already running.
    void setClipFadeSeconds(float seconds);
    float clipFadeSeconds() const;
    // Progress of the crossfade that is running right now: 0 at the switch,
    // approaching 1 before it ends, and exactly 0 when no fade is active. Hosts
    // use it to hold input or gate a one-shot effect until the pose settles.
    float clipFadeWeight() const;
    // v0.81 continuous gait blend: weight 0 = idle pose, 1 = walk pose, values
    // between mix both clips every frame (no timed fade involved). Negative
    // releases the override; setClip() also releases it. Non-finite weights
    // are ignored.
    void setClipBlend(float weight);
    float clipBlend() const;
    // v0.82 named clips: every animation cooked into the asset can be played by
    // its glTF name. The list always starts with the two procedural clips,
    // "idle" and "walk"; asset clips follow in file order. setClip() returns
    // false for an unknown name.
    std::vector<std::string> clipNames() const;

    // v0.85.0: one-shot playback. playClipOnce() starts the named clip at t = 0
    // on its own timer and plays it exactly once; when it reaches its duration
    // the model hands back to the clip that was active when the one-shot
    // started (with the usual clip fade), so an emote returns to idle/walk
    // without the host polling clipTime(). setClip()/nextClip() while a
    // one-shot is in flight cancel the hand-back. Returns false for an unknown
    // name, a non-self animator, or a clip with zero duration. clipTime()
    // reports the one-shot's own elapsed time while it is active.
    // v0.102.0: when clipSpeed() is negative at playClipOnce(), the playhead
    // starts at the clip's duration and counts down, handing back when it
    // reaches 0 instead of when it reaches duration.
    bool playClipOnce(const std::string& name);
    // True from playClipOnce() until the hand-back fires.
    bool clipOnceActive() const;

    // v0.87.0: clip queue. queueClip() appends a one-shot clip behind the one
    // playing now; when nothing is playing it starts at once, exactly like
    // playClipOnce(). Each queued clip starts at t = 0 on the frame the
    // previous clip reaches its duration (same crossfade rules), posts its own
    // markers while it is the active clip, and after the last queued clip the
    // model still hands back to the clip the queue interrupted. Returns false
    // for an unknown name, a non-self animator, or a clip with zero duration
    // (the queue is left unchanged). setClip()/nextClip()/playClipOnce() drop
    // the waiting clips; clearClipQueue() drops only the waiting clips and
    // lets the current one-shot finish and hand back. v0.102.0: every queued
    // clip starts at the end when clipSpeed() is negative at the moment it
    // starts, and counts down to 0 before chaining/handing back.
    //   clipQueueCount()  - clips still waiting (not counting the one playing).
    //   clearClipQueue()  - drops the waiting clips, returns how many.
    bool queueClip(const std::string& name);
    int clipQueueCount() const;
    int clearClipQueue();

    // v0.86.0: clip events. An asset clip can carry named markers at fixed
    // times, authored per animation in the source glTF as
    //   animations[i].extras.wg3dEvents = [{"time": 0.5, "name": "apex"}, ...]
    // and cooked into .wgm v8 (older assets simply have none). While the active
    // clip plays, every marker the playhead crosses is queued once, in time
    // order; a looping clip queues them again on every pass (a wrap posts the
    // tail of the clip before its head). The additive layer never posts
    // markers. Seeking with setClipTime() does not fire the markers skipped
    // over, and a one-shot clip flushes the markers up to its last frame when
    // it hands back. v0.102.0: backward playback (negative clipSpeed()) posts
    // crossed markers in reverse time order; a reverse loop wrap posts the
    // head markers before the tail, and a reverse one-shot flushes down to 0.
    //   clipEventCount(name) - markers on the named clip; 0 for idle/walk, an
    //       unknown name, or a model without the self animator.
    //   clipEventAt(name, index, ...) - time-sorted marker access, false when
    //       the name or index does not resolve.
    //   pendingClipEventCount() / pollClipEvent() - drain the queue of markers
    //       crossed so far, oldest first; pollClipEvent() returns false when
    //       the queue is empty.
    int clipEventCount(const std::string& clipName) const;
    bool clipEventAt(const std::string& clipName, int index, std::string& name,
                     float& timeSeconds) const;
    int pendingClipEventCount() const;
    bool pollClipEvent(std::string& name, float& timeSeconds);

    // v0.70.0: additive pose layer for upper/lower-body decoupling. The layer
    // clip is sampled at the same time as the active clip and blended onto the
    // active pose after the idle/walk crossfade. `mask` accepts:
    //   "all"   - every joint
    //   "upper" - the spine subtree (chest, neck, head, arms, hair, ...)
    //   "lower" - everything else (hips, legs, skirt, tail, ...)
    //   "none"  - clears the layer
    //   a comma/semicolon-separated list of joint names (the "mixamorig:"
    //   prefix is ignored and suffix matching is used, same as setClip()).
    // `weight` is clamped to [0, 1]; 0 clears the layer. Returns false when
    // the clip is unknown, the skeleton is not ready, or the mask matches no
    // joint. The layer persists across setClip() until clearClipLayer().
    bool setClipLayer(const std::string& clipName, const std::string& mask,
                      float weight = 1.0f);
    // Fades an existing layer to `weight` over `fadeSeconds`. A zero or
    // negative fade applies the weight immediately; fadeSeconds is clamped to
    // [0, 60] before conversion to milliseconds. Weight 0 keeps the layer
    // registered but stops it contributing; use clearClipLayer() to remove it.
    // Returns false when no layer is active or the model is not self-animating.
    bool setClipLayerWeight(float weight, float fadeSeconds = 0.0f);
    void clearClipLayer();
    // Empty string when no layer is active.
    const char* clipLayerName() const;
    float clipLayerWeight() const;
    // Layer transport (0.88.0). By default the layer clip is sampled at the
    // active clip's time, so both always sit on the same phase. Seek or speed
    // on the layer detaches it onto its own clock, seeded from the phase it
    // was showing (no pose jump), wrapped by the layer clip's own length:
    //   setClipLayerTime(0.6f)      -> layer starts 0.6 s into its clip
    //   setClipLayerSpeed(0.5f)     -> layer runs at half the base's rate
    //   setClipLayerSpeed(0.0f)     -> layer freezes while the base plays on
    // setClipLayerSpeed(1.0f) on an attached layer is a no-op (stays shared);
    // use setClipLayerTime() to detach at speed 1. setClipLayerTime returns
    // false when no layer is active (or the input is not finite); speeds are
    // clamped to [-4, 4] (v0.102.0: a negative rate runs the layer backward;
    // non-finite input leaves the current rate unchanged). The layer clock keeps running while the layer weight
    // is 0 and never fires clip events or affects clipTime(). Installing the
    // next layer (setClipLayer) or clearClipLayer() resets the transport.
    bool setClipLayerTime(float seconds);
    float clipLayerTime() const;
    void setClipLayerSpeed(float rate);
    float clipLayerSpeed() const;
    // v0.101.0: layer blend mode. The default (false) is an override blend:
    // each masked joint is lerped from the base pose toward the layer clip's
    // absolute pose. Additive mode (true) instead treats the layer as a
    // rest-relative delta: rotation is the layer's rotation relative to rest
    // composed onto the base pose, translation adds (layer - rest) and scale
    // multiplies (layer / rest), all scaled by the layer weight. This keeps
    // an emote or gesture from erasing the base clip's pose on the same joint
    // (e.g. Wave layered over walk). Uncovered joints and unmasked joints are
    // left alone exactly like override mode. Returns false when no layer is
    // active or the model is not self-animating. Installing a new layer
    // (setClipLayer) or clearClipLayer() resets the mode to override.
    bool setClipLayerAdditive(bool additive);
    bool clipLayerAdditive() const;

    // v0.103.0: ordered clip-layer stack. Layers composite bottom-to-top in
    // index order (layer 0 first, highest index last). Each layer has its own
    // clip, mask, weight/fade envelope, override/additive mode and transport.
    // The singular API above always addresses layer 0: setClipLayer() replaces
    // layer 0 (inserting it when the stack is empty) and leaves higher layers
    // intact; clearClipLayer() removes the whole stack; clipLayerName/Weight/
    // Time/Speed/Additive read or write layer 0. A layer with weight 0 stays
    // registered but skipped. Up to kMaxClipLayers layers may be installed.
    static constexpr int kMaxClipLayers = 8;
    // Appends a layer above the current top and returns its 0-based index, or
    // -1 on failure (model not ready/legacy OZZ path, unknown/zero-length
    // clip, empty/none mask or no matched joint, non-finite weight, or stack
    // full). Weight is clamped to [0, 1]. Fresh layers start in override mode
    // on the shared base clock at speed 1.0. The clip persists across setClip()
    // until removed.
    int addClipLayer(const std::string& clipName, const std::string& mask,
                     float weight = 1.0f);
    // Removes the layer at index and shifts higher layers down by one.
    bool removeClipLayer(int index);
    int clipLayerCount() const;
    // Per-index controls; invalid index (or model not self-animating) leaves
    // state untouched and returns false (setters) or the same defaults as the
    // singular accessors (name "", weight 0, additive false, time 0, speed 1).
    // Fade seconds are clamped to [0, 60] before conversion to milliseconds.
    bool setClipLayerAtWeight(int index, float weight,
                              float fadeSeconds = 0.0f);
    bool setClipLayerAtAdditive(int index, bool additive);
    bool setClipLayerAtTime(int index, float seconds);
    void setClipLayerAtSpeed(int index, float rate);
    // v0.104.0: per-layer loop mode (see ClipLoopMode above). Enabling
    // PingPong detaches the layer onto its own clock seeded from the phase the
    // layer is currently showing; switching back to Loop keeps that phase.
    // Invalid indices, a non-self animator, or an out-of-range enum value
    // return false and leave state untouched; getters return Loop when absent.
    bool setClipLayerLoopMode(ClipLoopMode mode);
    ClipLoopMode clipLayerLoopMode() const;
    bool setClipLayerAtLoopMode(int index, ClipLoopMode mode);
    ClipLoopMode clipLayerLoopModeAt(int index) const;
    const char* clipLayerNameAt(int index) const;
    float clipLayerWeightAt(int index) const;
    bool clipLayerAdditiveAt(int index) const;
    float clipLayerTimeAt(int index) const;
    float clipLayerSpeedAt(int index) const;

    // v0.215.0: clip root motion. When enabled on a joint (normally the
    // skeleton root, e.g. "root" or "mixamorig:Hips"), the horizontal (X/Z)
    // translation the active clip advances on that joint is extracted from the
    // pose every update instead of moving the skeleton: the joint stays
    // anchored at the translation it had when extraction started, while the
    // extracted delta accumulates for the host to apply to its own transform.
    // Vertical (Y) motion is never extracted and remains in the pose, so jumps
    // and hip bob keep working. Joint names are matched like the
    // setClipLayer() masks (case-insensitive, an optional "prefix:" is ignored
    // and a suffix match is accepted; an exact match wins).
    //   setClipRootMotionJoint(name) - enable extraction on the named joint.
    //       Returns false and leaves any existing binding untouched when the
    //       name is empty or does not resolve, or the model is not
    //       self-animating. Enabling or rebinding discards the pending delta.
    //   clearClipRootMotion() - disable extraction and discard pending state.
    //   clipRootMotionJoint() - the bound joint name, "" when disabled.
    //   consumeClipRootMotion(dx, dy, dz) - write the pending delta accumulated
    //       since the previous consume, reset it to zero, and return true when
    //       it was non-zero; outputs are always written (0,0,0 when nothing is
    //       pending) and dy is always 0.
    // Extraction restarts with a zero offset and no jump after setClip(),
    // nextClip(), playClipOnce(), a queued clip hand-off and setClipTime().
    // A loop wrap (a phase jump larger than half the clip), a base crossfade
    // in progress, or the host-driven gait blend suspends extraction for that
    // frame and restarts the baseline, so none of them produces a teleport
    // delta. Layers that drive the bound joint contribute to its sampled
    // translation like any other animation source. cloneInstance() copies the
    // binding and starts the clone with fresh (zero) root-motion state.
    bool setClipRootMotionJoint(const std::string& jointName);
    void clearClipRootMotion();
    const char* clipRootMotionJoint() const;
    bool consumeClipRootMotion(float& dx, float& dy, float& dz);

    // Two-bone IK (0.72.0). The three joints must form an actual parent chain
    // (parents[mid] == root, parents[end] == mid). Target and joint positions
    // are in model space, before the scene/node transform. The solver preserves
    // both segment lengths, clamps an unreachable target to the reachable shell,
    // and keeps the current bend plane (falling back to the rest/nearest
    // perpendicular plane when the chain is straight). It runs after clips and
    // layers, before spring bones, on every update. `weight` is clamped to
    // [0,1]; 0 clears that chain. Returns false for unknown/unsupported chains
    // or non-finite inputs.
    bool setTwoBoneIK(const std::string& rootJoint,
                      const std::string& midJoint,
                      const std::string& endJoint,
                      float targetX, float targetY, float targetZ,
                      float weight = 1.0f);
    // Multiple named chains (0.73.0). `chainId` is a caller-owned label such
    // as "left_foot" or "right_hand"; up to 8 chains per Model. Installing an
    // existing id replaces only that chain, so both feet can be planted in the
    // same update. The named overload rejects an empty id; the legacy overload
    // above keeps the reserved empty id.
    bool setTwoBoneIK(const std::string& chainId,
                      const std::string& rootJoint,
                      const std::string& midJoint,
                      const std::string& endJoint,
                      float targetX, float targetY, float targetZ,
                      float weight = 1.0f);
    // Clears every IK chain.
    void clearTwoBoneIK();
    // Removes one named chain; the legacy empty id is accepted.
    void clearTwoBoneIK(const std::string& chainId);
    // Fades one existing chain (0.74.0) to `weight` over `fadeSeconds`. A zero
    // or negative fade applies immediately; fadeSeconds is clamped to [0, 60]
    // before conversion to milliseconds. Weight blends the effective target
    // from the current end toward the requested target, so a fade is monotonic.
    // Weight 0 keeps the chain registered but stops solving; use
    // clearTwoBoneIK(id) to remove it.
    // Returns false for an unknown chain or non-finite inputs.
    bool setTwoBoneIKWeight(const std::string& chainId, float weight,
                            float fadeSeconds = 0.0f);

    // Head/eye look-at (0.75.0). Rotates one joint's local `forward` axis
    // toward a model-space target, clamped to maxAngleDegrees and blended by
    // weight. `forward` defaults to +Z; call setLookAtForward() once for rigs
    // whose facing axis is different. The rotation runs after animation/layers
    // and before two-bone IK; clearLookAt() releases it. Returns false for an
    // unknown joint, non-finite input, or weight <= 0 (which clears).
    bool setLookAt(const std::string& jointName,
                   float targetX, float targetY, float targetZ,
                   float weight = 1.0f, float maxAngleDegrees = 45.0f);
    bool setLookAtForward(float x, float y, float z);
    void clearLookAt();
    // Maps a joint-local axis to model space through the current pose. Useful
    // for look-at diagnostics and for aligning attachments to a bone.
    bool jointAxis(const char* jointName, float axisX, float axisY, float axisZ,
                   float& outX, float& outY, float& outZ) const;

    // Face frames baked into the atlas: 0 open, 1 blink, 2 smile, 3 mouth open.
    // "auto" resumes the blink scheduler; "open"/"blink"/"smile" force a frame.
    bool setFace(const std::string& name);
    void toggleSmile();
    // Closes the eyes for 0.18 s from timeSeconds. A non-finite timeSeconds is
    // ignored without changing the face, emotion or blink scheduler state.
    void triggerBlink(float timeSeconds);
    const char* faceName() const;
    const char* faceMode() const;

    // v3.2 step 1: high-level emotion from the localhost bus. The current
    // minimal VRM/GLB atlas only has open/blink/smile, so this maps emotion to
    // the nearest face frame; pose/blend-shape expansion comes later.
    // attackMs/releaseMs shape the 0..1 intensity envelope in the renderer.
    // Non-finite parameters return false and leave the emotion untouched.
    bool applyEmotion(const std::string& emotion, float intensity,
                      float attackMs = 180.0f, float releaseMs = 420.0f);
    // v3.3.2 continuous body targets: breath rate/depth, idle sway, head
    // tilt, and spring stiffness/drag multipliers. All values are clamped
    // again in the implementation; the renderer approaches them with the same
    // attack/release envelope as the face/pose layers. Non-finite parameters
    // return false and leave the current targets untouched.
    bool applyPerformance(const PerformanceParams& params,
                          float attackMs = 180.0f, float releaseMs = 420.0f);
    // v3.3 amplitude mouth: true while TTS audio is playing. Frame 3 is a
    // dedicated eyes-open mouth-open atlas frame; `level` (0..1 RMS) drives
    // the opening, with a fast attack and a slower release. Still an atlas
    // frame blend, not a BlendShape or phoneme lip-sync. A non-finite level is
    // ignored without changing the current speaking state.
    void setSpeaking(bool speaking, float level = 1.0f);
    // Current 0..1 mouth blend after attack/release smoothing (diagnostics).
    float mouthOpen() const;
    // Optional v3.2 pose layer. x/y are normalized [-1,1]; weight 0 releases
    // the offset and restores the sampled animation pose. Non-finite values
    // return false and leave the current targets untouched.
    bool applyGazeLean(float gazeX, float gazeY, float gazeWeight,
                       float leanX, float leanY, float leanWeight);
    const char* emotionName() const;
    float emotionIntensity() const;

    // Last frame produced by update(). Valid until the next update().
    const PoseFrame& poseFrame() const;

private:
    bool loadImpl(const std::string& path);
    bool loadCooked(const std::string& path);
    // Rebuilds the submission list from the asset's primitives. Called after a
    // load and after an H9 context rebuild; it may append merged GPU buffers.
    void buildDrawBatches();

    Impl* impl_;
    std::vector<Impl*> cache_;
    // Why the most recent load() failed. A failed attempt builds a throw-away
    // Impl that owns the only copy of the reason; it is deleted before load()
    // returns, so the text has to be copied out or error() comes back empty
    // exactly when ShellUi wants to log it.
    std::string loadError_;
};
