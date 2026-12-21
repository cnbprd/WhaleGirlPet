#pragma once

// Stage A: input snapshot. One frame sees three distinct facts per key:
//   down()        held right now
//   pressed()     went down during the previous pump
//   released()    went up during the previous pump
// Edges survive exactly one frame, so a click is never lost or counted twice
// no matter how many fixed steps run inside that frame.

#include <array>
#include <cstdint>

class InputState {
public:
    static constexpr int kKeys = 256;

    // Call once per frame, before pumping events.
    void beginFrame() {
        pressed_.fill(false);
        released_.fill(false);
    }

    // Call for every key event in that frame.
    void onKey(int code, bool isDown) {
        if (code < 0 || code >= kKeys) return;
        const bool was = down_[code];
        down_[code] = isDown;
        if (isDown && !was) pressed_[code] = true;
        if (!isDown && was) released_[code] = true;
    }

    bool down(int code) const { return inRange(code) && down_[code]; }
    bool pressed(int code) const { return inRange(code) && pressed_[code]; }
    bool released(int code) const { return inRange(code) && released_[code]; }

    // 1 while held, 0 otherwise. Ties input to the same fixed step as physics.
    float axis(int negative, int positive) const {
        return (down(positive) ? 1.0f : 0.0f) - (down(negative) ? 1.0f : 0.0f);
    }

    void clear() {
        down_.fill(false);
        pressed_.fill(false);
        released_.fill(false);
    }

private:
    static bool inRange(int c) { return c >= 0 && c < kKeys; }
    std::array<bool, kKeys> down_{};
    std::array<bool, kKeys> pressed_{};
    std::array<bool, kKeys> released_{};
};
