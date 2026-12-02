#pragma once

#include <string>
#include <vector>

#include "pose_frame.h"

// v3.3.2 performance layer: continuous body targets separate from the face
// emotion. Defaults are neutral multipliers; an old client that never calls
// applyPerformance() keeps the previous fixed idle breath/sway.
struct PerformanceParams {
    float breathRate = 1.0f;       // multiplier of the 3.2 s baseline
    float breathDepth = 1.0f;      // multiplier of spine/chest pitch
    float swayAmp = 1.0f;          // multiplier of the 6.4 s sway
    float headTilt = 0.0f;         // -1..1, applied as head/neck roll
    float springStiffness = 1.0f;  // multiplier of VRM stiffness
    float springDrag = 1.0f;       // multiplier of VRM drag
};

// Minimal glTF 2.0 (GLB) skinned-mesh model for the WhaleGirl 3D shell.
// Supports: one buffer, bufferViews/accessors, triangles, materials with
// baseColorFactor + baseColorTexture, node hierarchy, skins, and LINEAR
// TRS animation.  It is intentionally not a general glTF implementation.
class Model {
public:
    struct Impl;

    Model();
    ~Model();

    Model(const Model&) = delete;
    Model(Model&&) noexcept;
    Model& operator=(const Model&) = delete;

    bool load(const std::string& path);
    // Loads a cooked .wgm only. An app that uses this (and never load()) can
    // link without loader_gltf.cpp, i.e. without any glTF/JSON/stb code.
    bool loadCookedAsset(const std::string& path);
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
    // Key light direction in world space; the shader normalizes it. Default is
    // the value the draw loop used to hardcode.
    void setLightDir(float x, float y, float z);

    int materialCount() const;

    // E3: cooked node identity. The index is the file's node order; the name is
    // the stable handle scene and gameplay code use ("hand_R", "camera_follow").
    // nodeIndex() returns -1 for an unknown name; nodeName() returns an empty
    // string for an out-of-range index.
    int nodeCount() const;
    const std::string& nodeName(int node) const;
    int nodeIndex(const std::string& name) const;

    void setTint(float r, float g, float b, float a = 1.0f);

    void draw(const float viewProjection[16]);
    // v3.3 decouple step 6: the node's world matrix is passed in instead of
    // being implied by a fixed root transform, so one model can be drawn at
    // several places (or several models side by side) from the same pose.
    void draw(const float viewProjection[16], const float modelMatrix[16]);
    void shutdown();

    bool loaded() const;
    int triangleCount() const;
    int jointCount() const;
    int morphTargetCount() const;
    int animationCount() const;
    int springCount() const;
    bool usesVrm() const;
    const std::string& error() const;

    // Window/body motion in pixels since the previous frame. The spring-bone
    // solver uses it as an inertial input; it never changes the mesh itself.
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

    // Face frames baked into the atlas: 0 open, 1 blink, 2 smile, 3 mouth open.
    // "auto" resumes the blink scheduler; "open"/"blink"/"smile" force a frame.
    bool setFace(const std::string& name);
    void toggleSmile();
    void triggerBlink(float timeSeconds);
    const char* faceName() const;
    const char* faceMode() const;

    // v3.2 step 1: high-level emotion from the localhost bus. The current
    // minimal VRM/GLB atlas only has open/blink/smile, so this maps emotion to
    // the nearest face frame; pose/blend-shape expansion comes later.
    // attackMs/releaseMs shape the 0..1 intensity envelope in the renderer.
    bool applyEmotion(const std::string& emotion, float intensity,
                      float attackMs = 180.0f, float releaseMs = 420.0f);
    // v3.3.2 continuous body targets: breath rate/depth, idle sway, head
    // tilt, and spring stiffness/drag multipliers. All values are clamped
    // again in the implementation; the renderer approaches them with the same
    // attack/release envelope as the face/pose layers.
    bool applyPerformance(const PerformanceParams& params,
                          float attackMs = 180.0f, float releaseMs = 420.0f);
    // v3.3 amplitude mouth: true while TTS audio is playing. Frame 3 is a
    // dedicated eyes-open mouth-open atlas frame; `level` (0..1 RMS) drives
    // the opening, with a fast attack and a slower release. Still an atlas
    // frame blend, not a BlendShape or phoneme lip-sync.
    void setSpeaking(bool speaking, float level = 1.0f);
    // Current 0..1 mouth blend after attack/release smoothing (diagnostics).
    float mouthOpen() const;
    // Optional v3.2 pose layer. x/y are normalized [-1,1]; weight 0 releases
    // the offset and restores the sampled animation pose.
    bool applyGazeLean(float gazeX, float gazeY, float gazeWeight,
                       float leanX, float leanY, float leanWeight);
    const char* emotionName() const;
    float emotionIntensity() const;

    // Last frame produced by update(). Valid until the next update().
    const PoseFrame& poseFrame() const;

private:
    bool loadImpl(const std::string& path);
    bool loadCooked(const std::string& path);

    Impl* impl_;
    std::vector<Impl*> cache_;
    // Why the most recent load() failed. A failed attempt builds a throw-away
    // Impl that owns the only copy of the reason; it is deleted before load()
    // returns, so the text has to be copied out or error() comes back empty
    // exactly when ShellUi wants to log it.
    std::string loadError_;
};
