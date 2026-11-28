#pragma once

#include <string>
#include <vector>

// v3.2 step 1: a tiny localhost UDP transport for high-level emotion
// parameters. It deliberately carries data only; the Python/LLM side owns
// intent and arbitration, while the 3D process only translates a frame into
// face/pose state.
//
// Datagram example:
// {"emotion":"happy","intensity":0.8,"source":"manual"}
class EmotionBus {
public:
    struct Frame {
        std::string emotion;
        float intensity = 0.0f;
        std::string source;
        std::string raw;
        // v3.2 intensity envelope: milliseconds. Missing fields use these defaults.
        float attackMs = 180.0f;
        float releaseMs = 420.0f;
        // v3.2 optional gaze / body lean. Weight 0 means no override.
        float gazeX = 0.0f;
        float gazeY = 0.0f;
        float gazeWeight = 0.0f;
        float leanX = 0.0f;
        float leanY = 0.0f;
        float leanWeight = 0.0f;

        // v3.2 asset bridge. The renderer ignores this until a sprite layer
        // consumes it; an empty card means emotion-only.
        std::string card;
        float cardTtlMs = 0.0f;
        // v3.3: TTS audio is actually playing. Optional; absent means false.
        bool speaking = false;
        // v3.3 optional speech envelope 0..1, used to scale the coarse mouth.
        // Legacy clients may omit it; default 1 keeps the earlier full flap.
        float level = 1.0f;
    };

    EmotionBus();
    ~EmotionBus();

    EmotionBus(const EmotionBus&) = delete;
    EmotionBus& operator=(const EmotionBus&) = delete;

    bool start(int port);
    void stop();
    bool running() const;

    // Non-blocking. Returns true when at least one valid datagram arrived;
    // `out` is the last valid frame from this poll.
    bool poll(Frame& out);
    // Drain every valid datagram received in this poll. This preserves
    // same-batch packets that the old poll() collapsed into its last frame.
    bool pollAll(std::vector<Frame>& out);
    int receivedCount() const;

private:
    unsigned long long socket_ = ~0ULL;
    int port_ = 0;
    int received_ = 0;
    bool wsaStarted_ = false;
};
