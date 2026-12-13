#pragma once

// v3.3 decouple step 2: the contract between the evaluation stage and the
// submission stage.
//
// Before this header Model::update() mixed three jobs: CPU envelope updates,
// a GL bufferSubData upload of the morphed vertices, and the final face-frame
// arbitration. Model::draw() then repeated the face arbitration and only
// consumed joint matrices.
//
// This header makes the split explicit:
//   Model::update()  -> fills PoseFrame, zero GL calls
//   Model::submit()  -> uploads whatever PoseFrame marks pending
//   Model::draw()    -> reads PoseFrame only
//
// Joint matrices stay owned by each Skin (zero copy); PoseFrame carries the
// counts and the face/morph decisions that both neighbours need to agree on.

#include <vector>

#include "core/math.h"
#include "wg3d/version.h"

// The atlas/blend decision for one frame: frameA..frameB blended by `blend`,
// plus the optional negative-face texture mix. Values are final: draw() must
// not recompute them.
struct WG3D_EXPERIMENTAL FaceStage {
    int frameA = 0;
    int frameB = 0;
    float blend = 1.0f;
    int hasNegTex = 0;
    int negFrame = 0;
    float negMix = 0.0f;
};

struct WG3D_EXPERIMENTAL PoseFrame {
    int skinCount = 0;
    int jointCount = 0;

    // One weight per semantic slot (13 VRoid Fcl_* + 52 ARKit = 65). Sized by
    // the model when it loads; empty for models without morph targets.
    std::vector<float> morphWeights;

    FaceStage face;

    // Set by update() when weights changed since the last successful submit.
    bool morphUploadPending = false;
};
