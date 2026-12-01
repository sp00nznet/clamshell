// Copyright 2026 azahar-web contributors
// Licensed under GPLv2 or any later version
// Refer to the misc/licenses/gplv2.txt file included.
// Added by azahar-web (2026-11-30): browser frontend, built with Emscripten. Its boot sequence
// follows the removed citra_sdl frontend (Citra Emulator Project / Azahar Emulator Project).

#include <algorithm>
#include <array>
#include <cmath>
#include <atomic>
#include <cstring>
#include <memory>
#include <string>
#include <emscripten/emscripten.h>
#include "audio_core/web_sink.h"
#include "common/file_util.h"
#include "common/logging/backend.h"
#include "common/logging/filter.h"
#include "common/logging/log.h"
#include "common/param_package.h"
#include "common/scm_rev.h"
#include "common/settings.h"
#include "core/core.h"
#include "core/frontend/applets/default_applets.h"
#include "core/frontend/emu_window.h"
#include "core/frontend/input.h"
#include "core/hle/service/service.h"
#include "input_common/keyboard.h"
#include "input_common/main.h"
#include "video_core/gpu.h"
#include "video_core/renderer_software/renderer_software.h"

namespace {

constexpr int TopW = 400, TopH = 240, BotW = 320, BotH = 240;

// The page reads these straight out of wasm memory on requestAnimationFrame.
// ponytail: no double buffering, so a frame can tear; add a second buffer if it shows.
std::array<u8, TopW * TopH * 4> top_pixels{};
std::array<u8, BotW * BotH * 4> bottom_pixels{};
std::atomic<u32> frame_count{0};
std::atomic<int> status{0}; // 0 starting, 1 running, <0 error (see web/index.html)

// Gamepad sticks, written by the page. [analog][axis]
std::array<std::array<std::atomic<float>, 2>, Settings::NativeAnalog::NumAnalogs> sticks{};

class WebAnalog final : public Input::AnalogDevice {
public:
    explicit WebAnalog(int index_) : index(index_) {}
    std::tuple<float, float> GetStatus() const override {
        return {sticks[index][0].load(), sticks[index][1].load()};
    }

private:
    int index;
};

class WebAnalogFactory final : public Input::Factory<Input::AnalogDevice> {
public:
    std::unique_ptr<Input::AnalogDevice> Create(const Common::ParamPackage& params) override {
        return std::make_unique<WebAnalog>(std::clamp(params.Get("index", 0), 0, 1));
    }
};

class EmuWindowWeb final : public Frontend::EmuWindow {
public:
    explicit EmuWindowWeb(Core::System& system_) : EmuWindow(false), system(system_) {
        // Both screens stacked, 400x480, so the page sends touch in that space.
        UpdateCurrentFramebufferLayout(TopW, TopH + BotH);
    }

    std::unique_ptr<Frontend::GraphicsContext> CreateSharedContext() const override {
        return std::make_unique<Frontend::GraphicsContext>();
    }

    // Called by the renderer at the end of every emulated frame, on the emulation thread.
    void PollEvents() override {
        const auto& renderer = static_cast<SwRenderer::RendererSoftware&>(system.GPU().Renderer());
        Copy(renderer.Screen(VideoCore::ScreenId::TopLeft), top_pixels.data(), TopW, TopH);
        Copy(renderer.Screen(VideoCore::ScreenId::Bottom), bottom_pixels.data(), BotW, BotH);
        frame_count.fetch_add(1);
    }

private:
    // The software renderer stores each screen landscape: `height` pixels per row, `width` rows.
    static void Copy(const SwRenderer::ScreenInfo& info, u8* dst, int w, int h) {
        if (static_cast<int>(info.height) != w || static_cast<int>(info.width) != h ||
            info.pixels.size() < static_cast<std::size_t>(w * h * 4)) {
            return;
        }
        std::memcpy(dst, info.pixels.data(), w * h * 4);
    }

    Core::System& system;
};

EmuWindowWeb* window = nullptr;

void ConfigureSettings() {
    Settings::values.graphics_api = Settings::GraphicsAPI::Software;
    Settings::values.use_cpu_jit = false;    // wasm can't JIT
    Settings::values.use_fastinterp = true;  // computed-goto interpreter, faster than dyncom
    Settings::values.use_shader_jit = false; // x86-64 only

    auto& profile = Settings::values.current_input_profile;
    for (int i = 0; i < Settings::NativeButton::NumButtons; ++i) {
        // The page presses "keyboard" key i for 3DS button i (Settings::NativeButton order).
        profile.buttons[i] = InputCommon::GenerateKeyboardParam(i);
    }
    for (int i = 0; i < Settings::NativeAnalog::NumAnalogs; ++i) {
        profile.analogs[i] = "engine:web,index:" + std::to_string(i);
    }
    profile.touch_device = "engine:emu_window";

    // HLE for every system module; the core looks each one up by name.
    for (const auto& service_module : Service::service_module_map) {
        Settings::values.lle_modules.emplace(service_module.name, false);
    }
}

} // namespace

extern "C" {

EMSCRIPTEN_KEEPALIVE u8* web_top_pixels() {
    return top_pixels.data();
}
EMSCRIPTEN_KEEPALIVE u8* web_bottom_pixels() {
    return bottom_pixels.data();
}
EMSCRIPTEN_KEEPALIVE u32 web_frame_count() {
    return frame_count.load();
}
EMSCRIPTEN_KEEPALIVE int web_status() {
    return status.load();
}
/// The commit this build came from, for the page's source link (GPLv3 s6).
EMSCRIPTEN_KEEPALIVE const char* web_source_commit() {
    return Common::g_scm_rev;
}

EMSCRIPTEN_KEEPALIVE void web_button(int button, int pressed) {
    if (button < 0 || button >= Settings::NativeButton::NumButtons || !InputCommon::GetKeyboard()) {
        return;
    }
    if (pressed) {
        InputCommon::GetKeyboard()->PressKey(button);
    } else {
        InputCommon::GetKeyboard()->ReleaseKey(button);
    }
}

EMSCRIPTEN_KEEPALIVE void web_stick(int index, float x, float y) {
    if (index < 0 || index >= Settings::NativeAnalog::NumAnalogs || std::isnan(x) || std::isnan(y)) {
        return;
    }
    sticks[index][0] = std::clamp(x, -1.0f, 1.0f);
    sticks[index][1] = std::clamp(y, -1.0f, 1.0f);
}

/// Touch in the 400x480 stacked layout; pressed=0 releases.
EMSCRIPTEN_KEEPALIVE void web_touch(int x, int y, int pressed) {
    if (!window) {
        return;
    }
    if (!pressed) {
        window->TouchReleased();
        return;
    }
    const unsigned ux = static_cast<unsigned>(std::max(x, 0));
    const unsigned uy = static_cast<unsigned>(std::max(y, 0));
    if (!window->TouchPressed(ux, uy)) {
        window->TouchMoved(ux, uy);
    }
}

/// Interleaved stereo PCM16, `frames` samples per channel, at 32728 Hz (the DSP's native rate).
EMSCRIPTEN_KEEPALIVE void web_audio_fill(s16* out, int frames) {
    AudioCore::WebSink::Fill(out, static_cast<std::size_t>(std::max(frames, 0)));
}
EMSCRIPTEN_KEEPALIVE int web_audio_rate() {
    return static_cast<int>(AudioCore::native_sample_rate);
}

} // extern "C"

namespace {
int Run(int argc, char** argv);
}

/// Runs on a pthread (-sPROXY_TO_PTHREAD), so the emulation loop may block.
int main(int argc, char** argv) {
    // /azahar is IDBFS, mounted and synced by the page, so saves survive a reload. Set it before
    // anything asks FileUtil for a path, or the defaults stick.
    FileUtil::SetUserPath("/azahar/");
    Common::Log::Initialize();
    Common::Log::SetColorConsoleBackendEnabled(true);
    // argv[2], from the page's ?log=, is a log filter such as "*:Debug".
    Common::Log::Filter filter;
    filter.ParseFilterString(argc > 2 ? argv[2] : "*:Info");
    Common::Log::SetGlobalFilter(filter);
    Common::Log::Start();
    try {
        return Run(argc, argv);
    } catch (const std::exception& e) {
        LOG_CRITICAL(Frontend, "Uncaught exception: {}", e.what());
        status = -4;
        return 1;
    }
}

namespace {
int Run(int argc, char** argv) {

    if (argc < 2) {
        LOG_CRITICAL(Frontend, "usage: citra_web <game.3dsx>");
        status = -1;
        return 1;
    }
    const std::string filepath = argv[1];

    ConfigureSettings();
    auto& system = Core::System::GetInstance();
    system.ApplySettings();
    Frontend::RegisterDefaultApplets(system);

    InputCommon::Init();
    Input::RegisterFactory<Input::AnalogDevice>("web", std::make_shared<WebAnalogFactory>());

    EmuWindowWeb emu_window{system};
    window = &emu_window;

    const auto load_result = system.Load(emu_window, filepath);
    if (load_result != Core::System::ResultStatus::Success) {
        LOG_CRITICAL(Frontend, "Failed to load {}: result {} {}", filepath, load_result,
                     system.GetStatusDetails());
        status = -2;
        return 1;
    }

    status = 1;
    while (true) {
        const auto result = system.RunLoop();
        if (result == Core::System::ResultStatus::ShutdownRequested) {
            break;
        }
        if (result != Core::System::ResultStatus::Success) {
            LOG_ERROR(Frontend, "Error in main run loop: {} {}", result, system.GetStatusDetails());
            status = -3;
            break;
        }
    }

    window = nullptr;
    InputCommon::Shutdown();
    system.Shutdown();
    if (status == 1) {
        status = 2; // the game exited
    }
    return 0;
}
} // namespace
