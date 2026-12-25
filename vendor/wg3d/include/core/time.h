#pragma once

// Stage A: fixed-step time. The simulation advances in a constant step no
// matter how fast frames arrive, so 30/60/120 fps produce the same trajectory.
// Leftover time stays in `accumulator` and is exposed through `alpha()` for
// render-side interpolation.

#include <cmath>
#include <cstdint>

class FixedStep {
public:
    // 0.210: a finite step below 1 ns (~1e9 Hz) cannot be subtracted from a
    // normal frame accumulator (the subtraction is a no-op), so advance()
    // counted maxSteps without consuming time and dropped the whole frame.
    // Reject numerically unusable steps and fall back to 60 Hz.
    static constexpr double kMinStepSeconds = 1e-9;

    explicit FixedStep(double hz = 60.0) : step_(1.0 / 60.0) {
        // 0.191: +Inf or subnormal frequencies produced a zero/inf step and
        // made alpha() NaN or every advance() drop its time. Keep only a
        // finite positive frequency with a finite step.
        if (hz > 0.0 && std::isfinite(hz)) {
            const double step = 1.0 / hz;
            if (step >= kMinStepSeconds && std::isfinite(step)) step_ = step;
        }
    }

    // Keeps the caller's step bit-for-bit instead of round-tripping through a
    // frequency: 1/(1/0.016667) is not 0.016667. Headless runs that must land
    // on the same phase as an older build use this.
    static FixedStep fromSeconds(double step) {
        FixedStep f(60.0);
        if (step >= kMinStepSeconds && std::isfinite(step)) f.step_ = step;
        return f;
    }

    double step() const { return step_; }
    double accumulator() const { return accumulator_; }
    // Fraction of a step left over, in [0,1). Render interpolation uses it.
    double alpha() const { return accumulator_ / step_; }

    // Feeds one frame's elapsed time and returns how many fixed steps to run.
    // `maxSteps` caps catch-up so a long stall cannot spiral into a freeze;
    // when the cap is hit the accumulator is dropped, not carried.
    uint32_t advance(double frameDt, uint32_t maxSteps = 8) {
        if (frameDt > 0.0 && std::isfinite(frameDt)) accumulator_ += frameDt;
        uint32_t steps = 0;
        while (accumulator_ >= step_ && steps < maxSteps) {
            accumulator_ -= step_;
            ++steps;
        }
        if (steps == maxSteps && accumulator_ >= step_) accumulator_ = 0.0;
        return steps;
    }

    void reset() { accumulator_ = 0.0; }

private:
    double step_;
    double accumulator_ = 0.0;
};
