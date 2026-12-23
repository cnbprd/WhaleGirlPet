#pragma once

// D0-D4 of the dynamic engine: a CPU-only, fixed-step secondary-dynamics
// layer for a desktop pet. It is deliberately not a rigid-body physics world.
//
// The body owns a 2D screen-space core (position/velocity), a scalar squash
// state, optional window bounds, an optional pointer repulsion and one or more
// angular appendage chains. The output is a small transform
// (offsetX/offsetY/scaleX/scaleY) plus chain angles; the caller applies those
// to a model matrix or bones. No GL object is referenced here.
//
// Units are caller-defined. For a desktop pet the usual choice is pixels and
// seconds; for a world-space actor it is metres and seconds. Kept free of
// rendering types so it can be linked into the headless tests and the HAP.

#include <string>
#include <vector>

#include "wg3d/version.h"

struct WG3D_STABLE DynamicsChainSpec {
    std::string name;       // "tail", "pectoral_l", ...
    int segments = 3;       // 1..8
    float length = 0.5f;    // metadata for the asset/runtime
    float stiffness = 60.0f;
    float damping = 8.0f;
    float segmentFalloff = 0.12f;  // later segments get a smaller drive
    float maxAngle = 1.2f;         // radians; hard safety clamp
};

// One angular chain. Each segment is a spring-damper driven by the same
// target, with a small per-segment falloff. That produces the desired phase
// lag without a second animation system.
class WG3D_STABLE DynamicsChain {
public:
    void configure(const DynamicsChainSpec& spec);
    const DynamicsChainSpec& spec() const { return spec_; }

    void reset();
    void setDrive(float angleRadians);
    float drive() const { return drive_; }
    void update(float dt);

    int segmentCount() const { return static_cast<int>(angles_.size()); }
    float angle(int segment) const;
    float velocity(int segment) const;

private:
    DynamicsChainSpec spec_;
    std::vector<float> angles_;
    std::vector<float> velocities_;
    std::vector<float> targetScales_;
    float drive_ = 0.0f;
};

struct WG3D_STABLE DynamicsSpec {
    // Body core. targetFollow pulls the core toward its target; buoyancy is
    // normally the vertical component of the same pull, separated so a fish
    // can float up while still tracking a horizontal cursor.
    float bodyRadius = 0.5f;
    float targetFollow = 12.0f;
    float buoyancy = 8.0f;
    float linearDrag = 4.0f;

    // Squash/stretch. A click subtracts from squashVelocity; the spring pulls
    // back to 1.0. scaleX is derived from the volume-preservation mode.
    float squashStiffness = 55.0f;
    float squashDamping = 9.5f;
    float squashMin = 0.92f;
    float squashMax = 1.08f;
    float impulseSquash = 0.35f;
    bool volume3D = true;  // true: sx = 1/sqrt(sy); false: sx = 1/sy

    // Pointer/window interaction. Bounds are a soft spring plus a hard safety
    // clamp; the margin keeps the body visibly inside the window.
    float pointerRadius = 0.8f;
    float pointerForce = 18.0f;
    float boundsStiffness = 40.0f;
    float boundsMargin = 0.02f;

    // Fixed step. update() accumulates and runs at most maxSubSteps steps,
    // dropping excess time instead of spiralling.
    float fixedStep = 1.0f / 120.0f;
    int maxSubSteps = 4;
    bool enabled = true;  // false: update() is a no-op (asset has no dynamics)
};

struct WG3D_STABLE DynamicsAsset {
    std::string name;
    DynamicsSpec body;
    std::vector<DynamicsChainSpec> appendages;
};

struct WG3D_STABLE DynamicsBodyState {
    float x = 0.0f;
    float y = 0.0f;
    float vx = 0.0f;
    float vy = 0.0f;
    float squash = 1.0f;
    float squashVelocity = 0.0f;
    float scaleX = 1.0f;
    float scaleY = 1.0f;
    bool pointerActive = false;
    float pointerDistance = 0.0f;
};

class WG3D_STABLE DynamicsBody {
public:
    DynamicsBody();
    explicit DynamicsBody(const DynamicsSpec& spec);

    void configure(const DynamicsSpec& spec);
    const DynamicsSpec& spec() const { return spec_; }
    void setEnabled(bool enabled) { spec_.enabled = enabled; }
    bool enabled() const { return spec_.enabled; }

    void reset(float x = 0.0f, float y = 0.0f);
    void setTarget(float x, float y);
    float targetX() const { return targetX_; }
    float targetY() const { return targetY_; }

    // Bounds are inclusive. Invalid (min > max) input is normalised.
    void setBounds(float minX, float minY, float maxX, float maxY);
    void clearBounds();
    bool hasBounds() const { return hasBounds_; }

    void setPointer(float x, float y, bool active);
    void clearPointer();

    // x/y is a direction (normalised internally); strength is in velocity
    // units. It also compresses squash by strength * impulseSquash.
    void applyImpulse(float x, float y, float strength);

    // dt is the frame delta. The body owns a 1/120 s accumulator; the chains
    // advance on the same fixed steps.
    void update(float dt);

    DynamicsBodyState state() const;

    int addChain(const DynamicsChainSpec& spec);
    int chainCount() const { return static_cast<int>(chains_.size()); }
    DynamicsChain* chain(int index);
    const DynamicsChain* chain(int index) const;

    // Drives every chain to the same angle. A caller that wants independent
    // fins can use chain(i)->setDrive() instead.
    void setDrive(float angleRadians);

private:
    void step(float h);

    DynamicsSpec spec_;
    float x_ = 0.0f;
    float y_ = 0.0f;
    float vx_ = 0.0f;
    float vy_ = 0.0f;
    float targetX_ = 0.0f;
    float targetY_ = 0.0f;
    float squash_ = 1.0f;
    float squashVelocity_ = 0.0f;
    float accumulator_ = 0.0f;

    bool hasBounds_ = false;
    float minX_ = 0.0f;
    float minY_ = 0.0f;
    float maxX_ = 0.0f;
    float maxY_ = 0.0f;

    bool pointerActive_ = false;
    float pointerX_ = 0.0f;
    float pointerY_ = 0.0f;

    std::vector<DynamicsChain> chains_;
};

// D4 asset hook. The sidecar is intentionally separate from .wgm so an asset
// can be re-tuned without re-cooking the mesh. Returns false and fills *error
// when the file cannot be read or parsed. 0.186: out-of-range JSON integers
// saturate to INT_MAX/INT_MIN before DynamicsBody/DynamicsChain::configure()
// clamps maxSubSteps/segments to their documented ranges.
bool loadDynamicsAsset(const std::string& path, DynamicsAsset* out,
                       std::string* error = nullptr);

// Defaults tuned for the fat-fish desktop pet: a soft blob in water with a
// tail and two pectoral fins. This is data only; no asset path is assumed.
DynamicsAsset makeFatFishDynamicsProfile();
