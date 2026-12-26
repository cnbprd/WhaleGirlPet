#pragma once

// One struct holds every knob a run depends on, so nothing downstream has to
// parse argv or read globals. Determinism rules from the design notes:
//   - time comes from `fixedDt`, never from a clock read inside logic
//   - headless runs must be reproducible from this struct alone

#include <string>

#include "time.h"

struct Config {
    // Simulation
    double fixedDt = 1.0 / 60.0;
    int maxStepsPerFrame = 8;

    // Window / offscreen
    int width = 900;
    int height = 1200;
    bool headless = false;
    int headlessFrames = 1;

    // Input mapping for the orbit rig
    int keyYawNeg = 4;      // A
    int keyYawPos = 7;      // D
    int keyPitchNeg = 22;   // W
    int keyPitchPos = 26;   // S
    float orbitSpeed = 1.8f;
    float zoomSpeed = 2.0f;

    // Playback / capture
    std::string shotPath;
    std::string scenePath;
    std::string assetBase;

    // Returns false and fills `why` when a value cannot be simulated. Kept as a
    // method so a bad CLI value fails once, at load, not per frame.
    bool validate(std::string& why) const {
        // v0.214: FixedStep::fromSeconds() silently falls back to 60 Hz for a
        // step below kMinStepSeconds (1e-9). Accepting such a fixedDt here let
        // validate() pass while the runtime simulated a different step.
        if (!(fixedDt > 0.0) || fixedDt > 0.1 ||
            fixedDt < FixedStep::kMinStepSeconds) {
            why = "fixedDt must be in [1e-9, 0.1]";
            return false;
        }
        if (maxStepsPerFrame < 1 || maxStepsPerFrame > 64) {
            why = "maxStepsPerFrame must be in [1, 64]";
            return false;
        }
        if (width <= 0 || height <= 0) {
            why = "width/height must be positive";
            return false;
        }
        if (headlessFrames < 1) {
            why = "headlessFrames must be >= 1";
            return false;
        }
        return true;
    }
};
