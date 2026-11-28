#pragma once

#include <string>
#include <vector>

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
    Model& operator=(const Model&) = delete;

    bool load(const std::string& path);
    const std::string& sourcePath() const;
    void update(float timeSeconds);
    void draw(const float viewProjection[16]);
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

private:
    bool loadImpl(const std::string& path);

    Impl* impl_;
    std::vector<Impl*> cache_;
};
