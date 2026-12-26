#pragma once

// v3.3 decouple step 6: a scene graph, sized to what this shell actually
// needs — transforms with parent/child, a camera, and a flat draw list.
//
// Deliberately NOT an ECS: there is no component registry, no archetype
// storage, no system scheduler. A node owns a Transform and optionally points
// at a MeshRenderer (which is `Model` in this codebase). Adding a second
// character means adding a second node, not cloning the render loop.
//
// Why the camera lives here: before this, main.cpp owned `eye/center/up` and
// projected them at every draw site. With two objects that becomes ambiguous —
// each draw would need to be told which camera to use. The scene owns exactly
// one camera; callers only supply the aspect ratio.

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

#include "core/math.h"
#include "core/mesh_index.h"
#include "wg3d/version.h"

class Model;
using MeshRenderer = Model;

// Stable identity for a scene node. 0 is reserved for the implicit root and
// "unassigned"; callers that load scene.json pass the persisted id so a
// save/reload cycle cannot renumber surviving nodes.
using NodeId = std::uint64_t;

struct WG3D_STABLE Transform {
    wg::Vec3 position{0.0f, 0.0f, 0.0f};
    wg::Quat rotation{0.0f, 0.0f, 0.0f, 1.0f};
    wg::Vec3 scale{1.0f, 1.0f, 1.0f};

    // T * R * S, so scale is applied first, then rotation, then translation.
    wg::Mat4 localMatrix() const {
        // v0.208: matTranslate/matScale reject non-finite arguments so direct
        // callers cannot poison a matrix by accident. A Transform is different:
        // a non-finite position/scale is an explicit poison sentinel that
        // downstream guards must still see. Camera::syncFromNode (v0.206)
        // holds the last valid eye when the followed node's world translation
        // is non-finite; composing through the sanitized helpers turned that
        // into an identity translation and silently snapped the camera to the
        // origin. Keep the raw affine terms here so bad transforms stay
        // visibly non-finite instead of turning into valid origin transforms.
        wg::Mat4 t = wg::matIdentity();
        t.m[12] = position.x;
        t.m[13] = position.y;
        t.m[14] = position.z;
        const wg::Mat4 r =
            wg::matFromQuat(rotation.x, rotation.y, rotation.z, rotation.w);
        wg::Mat4 s = wg::matIdentity();
        s.m[0] = scale.x;
        s.m[5] = scale.y;
        s.m[10] = scale.z;
        return wg::matMultiply(wg::matMultiply(t, r), s);
    }
};

class SceneNode;

enum class WG3D_STABLE ProjectionType { Perspective, Orthographic };

struct WG3D_STABLE Camera {
    // Node this camera follows, if any. The node's world translation becomes
    // eye; center/up stay as authored. Call syncFromNode() after updateWorld().
    const SceneNode* followNode = nullptr;
    void attachTo(const SceneNode* node) { followNode = node; }
    void detach() { followNode = nullptr; }
    void syncFromNode();
    wg::Vec3 eye{0.0f, 1.15f, 4.533f};
    wg::Vec3 center{0.0f, 1.0f, 0.0f};
    wg::Vec3 up{0.0f, 1.0f, 0.0f};
    float fovY = 35.0f * 3.14159265f / 180.0f;
    // Rotational framing scale, applied to both projection axes. 1.0 keeps
    // the authored fovY; values > 1 narrow the field of view without changing
    // the aspect ratio, values < 1 widen it. The OHOS shell uses this to keep
    // the character's pixel height stable when the drawable height changes, and
    // to zoom out enough to fit the authored horizontal scene when a
    // split-screen drawable gets narrower.
    float framingScale = 1.0f;
    float nearZ = 0.1f;
    float farZ = 20.0f;
    ProjectionType projectionType = ProjectionType::Perspective;
    // Half height of the orthographic view volume, in world units. Ignored in
    // Perspective mode. 1.15 keeps the default framing roughly the same size.
    float orthoHeight = 1.15f;

    wg::Mat4 viewMatrix() const {
        const float e[3] = {eye.x, eye.y, eye.z};
        const float c[3] = {center.x, center.y, center.z};
        const float u[3] = {up.x, up.y, up.z};
        return wg::matLookAt(e, c, u);
    }

    wg::Mat4 projection(float aspect) const {
        // 0.191: NaN/+Inf aspect, framingScale, fovY and orthoHeight used to
        // reach matPerspective/matOrthographic and zero or sign-flip the
        // projection terms. Reject non-finite and out-of-domain values and
        // fall back to the authored defaults instead of emitting a singular
        // matrix.
        if (!(aspect > 0.0f) || !std::isfinite(aspect)) aspect = 1.0f;
        const float scale =
            (framingScale > 0.0f && std::isfinite(framingScale)) ? framingScale : 1.0f;
        // v0.207: degenerate clip planes (near == far, near <= 0, far < near)
        // bypassed the non-finite fallbacks and collapsed the depth row
        // (m10 = m14 = 0). Commit only a finite near > 0, far > near pair so
        // every focal/depth branch below receives real clip planes.
        float nearClip = nearZ;
        float farClip = farZ;
        if (!std::isfinite(nearClip)) nearClip = 0.1f;
        if (!std::isfinite(farClip)) farClip = 100.0f;
        if (!(nearClip > 0.0f) || !(farClip > nearClip)) {
            nearClip = 0.1f;
            farClip = 20.0f;
        }
        if (projectionType == ProjectionType::Orthographic) {
            const float height =
                (orthoHeight > 0.0f && std::isfinite(orthoHeight)) ? orthoHeight : 1.15f;
            const float scaledHeight = height / scale;
            if (scaledHeight > 0.0f && std::isfinite(scaledHeight)) {
                return wg::matOrthographic(scaledHeight, aspect, nearClip, farClip);
            }
            // v0.205: finite height/scale overflowed to +Inf or underflowed to
            // 0 here; matOrthographic then treated the effective half-height as
            // invalid and silently substituted 1.0, jumping the ortho framing
            // to a default-sized box. Saturated float gives matOrthographic a
            // valid box for depth, then m[0]/m[5] are recomputed from the
            // double effective height so both focal axes saturate monotonically.
            const double heightD = static_cast<double>(height);
            const double scaleD = static_cast<double>(scale);
            const double scaledD = heightD / scaleD;
            const double maxF =
                static_cast<double>(std::numeric_limits<float>::max());
            const double minF =
                static_cast<double>(std::numeric_limits<float>::denorm_min());
            const float clamped = scaledD > maxF
                ? std::numeric_limits<float>::max()
                : (scaledD < minF ? std::numeric_limits<float>::denorm_min()
                                  : static_cast<float>(scaledD));
            wg::Mat4 p = wg::matOrthographic(clamped, aspect, nearClip, farClip);
            p.m[0] = wg::finiteProjectionTerm(
                1.0 / (scaledD * static_cast<double>(aspect)));
            p.m[5] = wg::finiteProjectionTerm(1.0 / scaledD);
            return p;
        }
        const float defaultFovY = 35.0f * 3.14159265f / 180.0f;
        const float fov =
            (fovY > 0.0f && fovY < 3.14159265f && std::isfinite(fovY)) ? fovY : defaultFovY;
        // Keep both axes on the same scale. matPerspective computes
        // f = 1 / tan(fovy / 2); dividing tan() by scale multiplies both the
        // horizontal and vertical projection terms by scale.
        const double tanHalf = std::tan(static_cast<double>(fov) * 0.5);
        float scaledFovY = static_cast<float>(
            2.0 * std::atan(tanHalf / static_cast<double>(scale)));
        if (!(scaledFovY > 0.0f && scaledFovY < 3.14159265f) ||
            !std::isfinite(scaledFovY)) {
            // v0.203: a tiny finite framingScale rounded scaledFovY to float
            // pi and fell back to the authored 35 degrees, a discontinuous
            // 1e6x jump at scale ~1e-9. Once the angle saturates, only the
            // x/y focal terms depend on fovY; derive them directly from the
            // double focal length so tiny scales stay monotonic.
            wg::Mat4 p = wg::matPerspective(defaultFovY, aspect, nearClip, farClip);
            const double focal = static_cast<double>(scale) / tanHalf;
            p.m[0] = wg::finiteProjectionTerm(focal / static_cast<double>(aspect));
            p.m[5] = wg::finiteProjectionTerm(focal);
            return p;
        }
        return wg::matPerspective(scaledFovY, aspect, nearClip, farClip);
    }

    wg::Mat4 viewProjection(float aspect) const {
        return wg::matMultiply(projection(aspect), viewMatrix());
    }
};

class WG3D_STABLE SceneNode {
public:
    SceneNode(std::string name, MeshRenderer* renderer, NodeId id = 0)
        : name_(std::move(name)), renderer_(renderer), id_(id) {}

    const std::string& name() const { return name_; }
    NodeId id() const { return id_; }
    MeshRenderer* renderer() const { return renderer_; }

    // Per-node render style. A shared MeshRenderer can be submitted by several
    // nodes with different tints/material overrides; the host applies these
    // when it builds DrawParams instead of keeping a parallel node->style table.
    const float* tint() const { return tint_; }
    // v0.207: a NULL buffer used to dereference on the first component and a
    // NaN/Inf tint was copied straight into SceneNode::tint(), then into the
    // draw baseColor uniform. Ignore the whole call, matching Model::setTint.
    void setTint(const float tint[4]) {
        if (!tint) return;
        for (int i = 0; i < 4; ++i) {
            if (!std::isfinite(tint[i])) return;
        }
        for (int i = 0; i < 4; ++i) tint_[i] = tint[i];
    }
    int material() const { return material_; }
    void setMaterial(int material) { material_ = material; }

    Transform& transform() { return transform_; }
    const Transform& transform() const { return transform_; }

    // World matrix from the last Scene::updateWorld(). Reading it before an
    // update returns the local matrix of a parentless node, which is why the
    // scene updates before every draw list build.
    const wg::Mat4& worldMatrix() const { return world_; }

    bool visible() const { return visible_; }
    void setVisible(bool visible) { visible_ = visible; }

    // v0.212: reject ownership cycles and bound tree depth. Both are checked
    // before any state changes, so a rejected addChild leaves both trees intact.
    static constexpr size_t kMaxTreeDepth = 1024;

    SceneNode& addChild(std::unique_ptr<SceneNode> child) {
        // 0.210: adding an empty unique_ptr dereferenced null before this
        // check. Reject it without touching parent_ or children_.
        if (!child) throw std::invalid_argument("SceneNode::addChild: null child");
        // 0.212: adding a subtree under one of its own descendants used to
        // store each unique_ptr inside the other, leaking the whole cycle and
        // leaving parent_ loops for every later traversal. containsNode is
        // iterative so rejecting a deep chain cannot itself overflow.
        if (containsNode(*child, this)) {
            throw std::invalid_argument("SceneNode::addChild: would create a cycle");
        }
        // 0.212: unbounded depth overflowed the call stack in updateWorld(),
        // find/collect/count and the recursive unique_ptr destructor. Bound
        // the chain at kMaxTreeDepth edges; a rejected link changes nothing.
        if (depthAbove(this) + 1 + subtreeHeight(*child) > kMaxTreeDepth) {
            throw std::invalid_argument("SceneNode::addChild: tree depth limit exceeded");
        }
        SceneNode* raw = child.get();
        children_.push_back(std::move(child));
        raw->parent_ = this;
        return *raw;
    }

    SceneNode* parent() const { return parent_; }
    const std::vector<std::unique_ptr<SceneNode>>& children() const {
        return children_;
    }

private:
    friend class Scene;

    static bool containsNode(const SceneNode& root, const SceneNode* target) {
        if (!target) return false;
        std::vector<const SceneNode*> stack;
        stack.push_back(&root);
        while (!stack.empty()) {
            const SceneNode* node = stack.back();
            stack.pop_back();
            if (node == target) return true;
            for (const auto& child : node->children_) {
                if (child) stack.push_back(child.get());
            }
        }
        return false;
    }

    static size_t depthAbove(const SceneNode* node) {
        size_t depth = 0;
        for (const SceneNode* p = node->parent_; p; p = p->parent_) {
            ++depth;
            if (depth > kMaxTreeDepth) return depth;
        }
        return depth;
    }

    static size_t subtreeHeight(const SceneNode& root) {
        struct Frame {
            const SceneNode* node;
            size_t depth;
        };
        size_t maxDepth = 0;
        std::vector<Frame> stack;
        stack.push_back({&root, 0});
        while (!stack.empty()) {
            const Frame frame = stack.back();
            stack.pop_back();
            if (frame.depth > maxDepth) maxDepth = frame.depth;
            for (const auto& child : frame.node->children_) {
                if (child) stack.push_back({child.get(), frame.depth + 1});
            }
        }
        return maxDepth;
    }

    void updateWorld(const wg::Mat4& parentWorld, bool hasParent) {
        const wg::Mat4 local = transform_.localMatrix();
        world_ = hasParent ? wg::matMultiply(parentWorld, local) : local;
        for (auto& child : children_) {
            child->updateWorld(world_, true);
        }
    }

    std::string name_;
    MeshRenderer* renderer_ = nullptr;
    NodeId id_ = 0;
    float tint_[4] = {1, 1, 1, 1};
    int material_ = -1;
    Transform transform_;
    wg::Mat4 world_ = wg::matIdentity();
    bool visible_ = true;
    SceneNode* parent_ = nullptr;
    std::vector<std::unique_ptr<SceneNode>> children_;
};

// Column-major: translation lives in m[12..14] (same as matTranslate).
inline void Camera::syncFromNode() {
    if (!followNode) return;
    const wg::Mat4& w = followNode->worldMatrix();
    // v0.206: a non-finite node transform (or overflowed world matrix) used
    // to copy NaN/Inf into eye and make viewMatrix() silently fall back to
    // identity. Commit only when all three world translation terms are finite;
    // otherwise keep the last valid eye.
    const float x = w.m[12];
    const float y = w.m[13];
    const float z = w.m[14];
    if (!std::isfinite(x) || !std::isfinite(y) || !std::isfinite(z)) return;
    eye.x = x;
    eye.y = y;
    eye.z = z;
}

class WG3D_STABLE Scene {
public:
    Scene() = default;

    SceneNode& root() { return *root_; }

    // Parent defaults to the root: top-level characters are siblings there,
    // each with its own transform. `id == 0` asks for the next monotonic id;
    // an explicit id is preserved so scene.json round-trips do not renumber.
    SceneNode& addNode(const std::string& name, MeshRenderer* renderer,
                       SceneNode* parent = nullptr, NodeId id = 0) {
        // v0.213: a parent from another Scene used to graft the new node into
        // that other tree while advancing this Scene's nextId_. Reject before
        // touching either tree or the id counter.
        if (parent) {
            const SceneNode* top = parent;
            size_t steps = 0;
            while (top->parent_ && steps < SceneNode::kMaxTreeDepth) {
                top = top->parent_;
                ++steps;
            }
            if (top != root_.get()) {
                throw std::invalid_argument(
                    "Scene::addNode: parent belongs to another scene");
            }
        }
        NodeId assigned = id;
        // v0.211: an explicit duplicate id used to add a second node with the
        // same stable id; findById() only reached the first and save/load/
        // buildScene all reject such a scene. Reject before touching nextId_
        // or the tree. id 0 stays the auto-assign request, and a first
        // explicit UINT64_MAX is still accepted (save/load still reject it).
        if (assigned != 0 && findById(assigned)) {
            throw std::invalid_argument("Scene::addNode: duplicate node id");
        }
        // v0.212: compute the post-insert nextId_ but commit it only after
        // addChild succeeds. A depth/cycle rejection used to leave nextId_
        // advanced even though no node entered the tree.
        NodeId nextAfter = nextId_;
        if (assigned == 0) {
            if (nextAfter != std::numeric_limits<NodeId>::max()) {
                assigned = nextAfter;
                ++nextAfter;
            } else {
                // v0.208: an explicit UINT64_MAX-1 id pushed nextId_ to the
                // reserved UINT64_MAX value. Every later auto node then got
                // that same id, so findById() only ever reached the first one.
                // Reuse the smallest free id below the reserved sentinel
                // instead of handing out a duplicate stable id.
                for (NodeId candidate = 1;
                     candidate < std::numeric_limits<NodeId>::max();
                     ++candidate) {
                    if (!findById(candidate)) {
                        assigned = candidate;
                        break;
                    }
                }
                if (assigned == 0) assigned = std::numeric_limits<NodeId>::max();
            }
        } else if (assigned >= nextAfter &&
                   assigned != std::numeric_limits<NodeId>::max()) {
            // 0.180: an explicit UINT64_MAX id used to wrap nextId_ to 0, so
            // the next auto-assigned node got id 0 (reserved for root).
            nextAfter = assigned + 1;
        }
        auto node = std::make_unique<SceneNode>(name, renderer, assigned);
        SceneNode& ref =
            parent ? parent->addChild(std::move(node))
                   : root_->addChild(std::move(node));
        nextId_ = nextAfter;
        drawList_.clear();
        groups_.clear();
        return ref;
    }

    // Nodes are addressed by name, not by a pointer captured at construction:
    // scene.json and gameplay code both refer to "camera_follow" or "prop_1"
    // long after addNode() returned. First match wins in depth-first order.
    SceneNode* find(const std::string& name) { return findIn(*root_, name); }
    const SceneNode* find(const std::string& name) const {
        return findIn(*root_, name);
    }

    // Stable-id lookup. id 0 is the implicit root and is never returned.
    SceneNode* findById(NodeId id) {
        return id == 0 ? nullptr : findByIdIn(*root_, id);
    }
    const SceneNode* findById(NodeId id) const {
        return id == 0 ? nullptr : findByIdIn(*root_, id);
    }

    // Remove a node (and its subtree) by name. The scene never owns the
    // renderer, so the caller must release the Model/resource handle after the
    // node is gone. Draw lists are invalidated; the next updateWorld() rebuilds
    // them from the remaining nodes. A camera following a removed node is
    // detached first so syncFromNode() cannot dereference freed memory.
    bool removeNode(const std::string& name) {
        SceneNode* target = findIn(*root_, name);
        if (!target) return false;
        if (camera_.followNode && subtreeContains(*target, camera_.followNode)) {
            camera_.followNode = nullptr;
        }
        if (!removeFrom(*root_, name)) return false;
        drawList_.clear();
        groups_.clear();
        // A removed renderer must not stay in the pointer-keyed mesh index:
        // keeping the stale pointer would leak one entry per unload/reload and
        // could hand a recycled address the old mesh id. Rebuild ids from the
        // surviving renderers on the next updateWorld().
        meshIndex_.clear();
        return true;
    }

    // E4 groundwork: nodes that share one renderer (one mesh) collected into a
    // single group, in first-seen order. This is the unit an instanced draw
    // call will submit; keeping it CPU-side keeps it testable without GL.
    struct WG3D_STABLE DrawGroup {
        MeshRenderer* renderer = nullptr;
        uint32_t meshId = 0;  // stable across frames, from Scene::meshIndex()
        std::vector<SceneNode*> nodes;
        // Per-instance world matrices, in nodes order. This is exactly the
        // payload an instanced draw uploads; keeping it CPU-side means the
        // batching maths can be tested without a GL context.
        std::vector<wg::Mat4> instances;
    };
    const std::vector<DrawGroup>& drawGroups() const { return groups_; }
    const MeshIndex& meshIndex() const { return meshIndex_; }

    Camera& camera() { return camera_; }
    const Camera& camera() const { return camera_; }

    void updateWorld() {
        root_->updateWorld(wg::matIdentity(), false);
        drawList_.clear();
        groups_.clear();
        collect(*root_);
    }

    // Nodes that have a renderer and are visible, in insertion order. Valid
    // until the next updateWorld()/addNode().
    const std::vector<SceneNode*>& drawList() const { return drawList_; }

    int nodeCount() const {
        int n = 0;
        count(*root_, n);
        return n;
    }

private:
    static bool subtreeContains(const SceneNode& node, const SceneNode* target) {
        if (!target) return false;
        if (&node == target) return true;
        for (const auto& child : node.children()) {
            if (subtreeContains(*child, target)) return true;
        }
        return false;
    }

    static bool removeFrom(SceneNode& parent, const std::string& name) {
        auto& children = parent.children_;
        for (auto it = children.begin(); it != children.end(); ++it) {
            if ((*it)->name() == name) {
                children.erase(it);
                return true;
            }
            if (removeFrom(**it, name)) return true;
        }
        return false;
    }

    static SceneNode* findIn(SceneNode& node, const std::string& name) {
        for (auto& child : node.children()) {
            if (child->name() == name) return child.get();
            if (SceneNode* hit = findIn(*child, name)) return hit;
        }
        return nullptr;
    }

    static const SceneNode* findIn(const SceneNode& node, const std::string& name) {
        for (const auto& child : node.children()) {
            if (child->name() == name) return child.get();
            if (const SceneNode* hit = findIn(*child, name)) return hit;
        }
        return nullptr;
    }

    static SceneNode* findByIdIn(SceneNode& node, NodeId id) {
        for (auto& child : node.children()) {
            if (child->id() == id) return child.get();
            if (SceneNode* hit = findByIdIn(*child, id)) return hit;
        }
        return nullptr;
    }

    static const SceneNode* findByIdIn(const SceneNode& node, NodeId id) {
        for (const auto& child : node.children()) {
            if (child->id() == id) return child.get();
            if (const SceneNode* hit = findByIdIn(*child, id)) return hit;
        }
        return nullptr;
    }

    void collect(SceneNode& node) {
        for (auto& child : node.children()) {
            if (child->renderer() && child->visible()) {
                drawList_.push_back(child.get());
                addToGroup(child.get());
            }
            collect(*child);
        }
    }

    void addToGroup(SceneNode* node) {
        for (DrawGroup& g : groups_) {
            if (g.renderer == node->renderer()) {
                g.nodes.push_back(node);
                g.instances.push_back(node->worldMatrix());
                return;
            }
        }
        DrawGroup g;
        g.renderer = node->renderer();
        g.meshId = meshIndex_.idFor(node->renderer());
        g.nodes.push_back(node);
        g.instances.push_back(node->worldMatrix());
        groups_.push_back(std::move(g));
    }

    static void count(const SceneNode& node, int& n) {
        for (const auto& child : node.children()) {
            ++n;
            count(*child, n);
        }
    }

    // v0.209: the root lives at a stable heap address. A value member moved the
    // root's children to the destination Scene while their parent_ pointers
    // still named the moved-from root, so every scene = buildScene(...) left
    // top-level nodes with a dangling parent. Owning the root through a
    // unique_ptr keeps its address stable across move construction/assignment.
    std::unique_ptr<SceneNode> root_ =
        std::make_unique<SceneNode>("root", nullptr);
    Camera camera_;
    std::vector<SceneNode*> drawList_;
    std::vector<DrawGroup> groups_;
    MeshIndex meshIndex_;
    NodeId nextId_ = 1;
};
