#pragma once

// Where a logic step's input comes from, kept out of Runtime and out of the
// platform layer. Today there is exactly one implementation (device events).
// A replay source or a remote source is a new class, not a new branch here.
//
// Contract: Produce() fills a full snapshot for exactly one frame. The caller
// owns edge lifetime (Runtime clears pressed/released after the first step).

#include <cstdint>
#include <utility>
#include <vector>

#include "core/input.h"

class InputSource {
public:
    virtual ~InputSource() = default;
    // Called once per frame before the fixed steps run.
    virtual void Produce(InputState& out) = 0;
    virtual bool quitRequested() const { return false; }
};

// Device / platform events: the source just forwards whatever the platform
// already parsed this frame.
class LocalInputSource : public InputSource {
public:
    void onKey(int code, bool down) { pending_.push_back({code, down}); }
    void requestQuit() { quit_ = true; }

    void Produce(InputState& out) override {
        for (const auto& e : pending_) out.onKey(e.first, e.second);
        pending_.clear();
    }

    bool quitRequested() const override { return quit_; }

private:
    std::vector<std::pair<int, bool>> pending_;
    bool quit_ = false;
};
