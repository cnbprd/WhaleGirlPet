#pragma once

// Stage A: the runtime that owns the clock and the input snapshot.
// One frame pumps events, then asks the runtime to run zero or more fixed
// steps. Edges (pressed/released) are delivered to the FIRST step only, so a
// click is never counted twice when a frame runs several steps.

#include "core/input.h"
#include "core/service_locator.h"
#include "core/time.h"

#include <cstdint>
#include <functional>

class Runtime {
public:
    using UpdateFn = std::function<void(double dt, const InputState& in)>;

    explicit Runtime(double hz = 60.0) : clock_(hz) { services_.Register<InputState>(&input_); }
    static Runtime withStep(double step) {
        Runtime rt(60.0);
        rt.clock_ = FixedStep::fromSeconds(step);
        return rt;
    }

    // Modules resolve dependencies here instead of holding a Runtime pointer.
    ServiceLocator& services() { return services_; }
    const ServiceLocator& services() const { return services_; }

    // Call before pumping this frame's events.
    void startFrame() { input_.beginFrame(); }

    // Exposed so the platform layer can feed events between startFrame() and
    // tick(). Runtime never touches SDL itself.
    InputState& input() { return input_; }
    const InputState& input() const { return input_; }

    // Runs the fixed steps this frame owes. Returns the number of steps run.
    uint32_t tick(double frameDt, const UpdateFn& update) {
        const uint32_t steps = clock_.advance(frameDt);
        if (steps == 0) return 0;
        InputState snapshot = input_;
        for (uint32_t i = 0; i < steps; ++i) {
            if (update) update(clock_.step(), snapshot);
            snapshot.beginFrame();  // edges are one-shot inside a frame
        }
        ticks_ += steps;
        elapsed_ += clock_.step() * steps;
        return steps;
    }

    double stepSeconds() const { return clock_.step(); }
    double alpha() const { return clock_.alpha(); }
    double elapsed() const { return elapsed_; }
    uint64_t ticks() const { return ticks_; }

private:
    FixedStep clock_;
    InputState input_;
    ServiceLocator services_;
    double elapsed_ = 0.0;
    uint64_t ticks_ = 0;
};
