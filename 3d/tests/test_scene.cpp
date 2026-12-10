// Step 6 gate: scene-graph math must be exact, not approximately right.
//
// The single most important case is the last one: adding a transform to every
// draw call must be a no-op when the transform is identity. If that ever stops
// being bit-exact, every previously captured pixel baseline in this repo
// becomes invalid without anyone noticing.

#include <cmath>
#include <cstdio>
#include <cstring>

#include "scene.h"

namespace {

int failures = 0;

void check(bool ok, const char* what) {
    std::printf("%s %s\n", ok ? "PASS" : "FAIL", what);
    if (!ok) ++failures;
}

bool near(float a, float b, float eps = 1e-5f) {
    return std::fabs(a - b) <= eps;
}

// Translation column of a column-major matrix: m[12], m[13], m[14].
bool translationIs(const wg::Mat4& m, float x, float y, float z) {
    return near(m.m[12], x) && near(m.m[13], y) && near(m.m[14], z);
}

}  // namespace

int main() {
    // 1. A default transform is the identity matrix, exactly.
    {
        Transform t;
        const wg::Mat4 m = t.localMatrix();
        const wg::Mat4 id = wg::matIdentity();
        check(std::memcmp(m.m, id.m, sizeof(m.m)) == 0,
              "default transform is bit-identical to identity");
    }

    // 2. Parent + child translations compose.
    {
        Scene scene;
        SceneNode& parent = scene.addNode("parent", nullptr);
        parent.transform().position = wg::vec3(1.0f, 0.0f, 0.0f);
        SceneNode& child = scene.addNode("child", nullptr, &parent);
        child.transform().position = wg::vec3(0.0f, 2.0f, 0.0f);
        scene.updateWorld();
        check(translationIs(parent.worldMatrix(), 1.0f, 0.0f, 0.0f),
              "parent world translation");
        check(translationIs(child.worldMatrix(), 1.0f, 2.0f, 0.0f),
              "child world = parent * local");
    }

    // 3. Parent rotation rotates the child's offset.
    {
        Scene scene;
        SceneNode& parent = scene.addNode("parent", nullptr);
        const float half = 90.0f * 3.14159265f / 180.0f * 0.5f;
        parent.transform().rotation =
            wg::Quat{0.0f, std::sin(half), 0.0f, std::cos(half)};
        SceneNode& child = scene.addNode("child", nullptr, &parent);
        child.transform().position = wg::vec3(1.0f, 0.0f, 0.0f);
        scene.updateWorld();
        // +X rotated 90 degrees about +Y lands on -Z in a right-handed frame.
        check(translationIs(child.worldMatrix(), 0.0f, 0.0f, -1.0f),
              "child offset rotated by parent yaw");
    }

    // 4. Scale propagates down the chain.
    {
        Scene scene;
        SceneNode& parent = scene.addNode("parent", nullptr);
        parent.transform().scale = wg::vec3(2.0f, 2.0f, 2.0f);
        SceneNode& child = scene.addNode("child", nullptr, &parent);
        child.transform().position = wg::vec3(1.0f, 0.0f, 0.0f);
        scene.updateWorld();
        check(translationIs(child.worldMatrix(), 2.0f, 0.0f, 0.0f),
              "child offset scaled by parent");
    }

    // 5. Draw list: only visible nodes with a renderer, in insertion order.
    {
        Scene scene;
        // Model is opaque here; the test only needs distinct non-null values.
        MeshRenderer* fake1 = reinterpret_cast<MeshRenderer*>(0x10);
        MeshRenderer* fake2 = reinterpret_cast<MeshRenderer*>(0x20);
        SceneNode& a = scene.addNode("a", fake1);
        SceneNode& b = scene.addNode("b", fake2);
        scene.addNode("no-renderer", nullptr);
        b.setVisible(false);
        scene.updateWorld();
        check(scene.drawList().size() == 1, "draw list skips hidden and empty nodes");
        check(!scene.drawList().empty() && scene.drawList()[0] == &a,
              "draw list keeps insertion order");
        b.setVisible(true);
        scene.updateWorld();
        check(scene.drawList().size() == 2, "draw list includes re-shown node");
        check(scene.nodeCount() == 3, "nodeCount counts every node");
    }

    // 6. Camera: aspect only affects the horizontal term; fov sets the vertical.
    {
        Camera cam;
        const float f = 1.0f / std::tan(cam.fovY * 0.5f);
        const wg::Mat4 p1 = cam.projection(1.0f);
        const wg::Mat4 p2 = cam.projection(2.0f);
        check(near(p1.m[5], f), "projection m[5] = 1/tan(fov/2)");
        check(near(p2.m[0], f / 2.0f), "projection m[0] halves when aspect doubles");
        check(near(p2.m[5], p1.m[5]), "aspect leaves the vertical term alone");
    }

    // 7. The identity fast path: multiplying by identity must not perturb bits.
    {
        Transform t;
        t.position = wg::vec3(0.37f, -1.11f, 2.03f);
        const float half = 25.0f * 3.14159265f / 180.0f * 0.5f;
        t.rotation = wg::Quat{0.0f, std::sin(half), 0.0f, std::cos(half)};
        t.scale = wg::vec3(0.85f, 0.85f, 0.85f);
        const wg::Mat4 local = t.localMatrix();
        const wg::Mat4 viaIdentity =
            wg::matMultiply(wg::matIdentity(), local);
        check(std::memcmp(local.m, viaIdentity.m, sizeof(local.m)) == 0,
              "identity multiply is bit-exact");
    }

    if (failures == 0) {
        std::printf("ALL PASS\n");
        return 0;
    }
    std::printf("%d FAILED\n", failures);
    return 1;
}
