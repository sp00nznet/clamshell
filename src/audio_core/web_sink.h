// Copyright 2026 azahar-web contributors
// Licensed under GPLv2 or any later version
// Refer to the misc/licenses/gplv2.txt file included.
// Added by azahar-web (2026-11-30): audio sink for the browser build.

#pragma once

#include <algorithm>
#include <atomic>
#include <cstddef>
#include <functional>
#include <string_view>
#include "audio_core/audio_types.h"
#include "audio_core/sink.h"

namespace AudioCore {

/// Pull-model sink for Emscripten. The page's Web Audio node calls web_audio_fill(), which asks
/// the DSP FIFO for samples through the callback the core registered.
class WebSink final : public Sink {
public:
    explicit WebSink(std::string_view) {
        instance = this;
    }
    ~WebSink() override {
        instance = nullptr;
    }

    unsigned int GetNativeSampleRate() const override {
        return native_sample_rate;
    }

    void SetCallback(std::function<void(s16*, std::size_t)> cb) override {
        callback = std::move(cb);
    }

    /// Fills `out` with `frames` interleaved stereo PCM16 samples, or silence if not running.
    static void Fill(s16* out, std::size_t frames) {
        WebSink* sink = instance.load();
        if (sink && sink->callback) {
            sink->callback(out, frames);
        } else {
            std::fill(out, out + frames * 2, s16{0});
        }
    }

private:
    std::function<void(s16*, std::size_t)> callback;
    static inline std::atomic<WebSink*> instance{nullptr};
};

} // namespace AudioCore
