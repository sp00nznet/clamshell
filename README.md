# clamshell

clamshell is a browser build of the [Azahar](https://github.com/azahar-emu/azahar) 3DS emulator: it runs homebrew
`.3dsx` files in a web page, with no install. It's a fork of Azahar with a new `citra_web` frontend,
built with Emscripten. Azahar's own README is kept at [docs/azahar-README.md](docs/azahar-README.md).

This build is not made, checked or supported by the Azahar team. Please don't report its bugs to them.

## Status

**Alpha, first playable (2026-11-30).** Forked from Azahar `master` at `99c2e0481`.

- Homebrew `.3dsx` boots and plays in Chrome, Firefox and WebKit, with keyboard, gamepad, touch
  (mouse or finger on the lower screen), on-screen buttons on touch screens, sound after the first
  click or key, and saves that survive a reload.
- Graphics use Azahar's software renderer, so 2D games run near full speed on a desktop and
  citro3d (3D) games are slow (see the table below).
- Real Safari 18.6 (macOS 15.7, netlab's Mac VM) plays both test games, keeps saves across a reload
  and starts a second game in the same tab. Its sound is untested (the VM has no audio output).
- Not tested yet: iOS Safari and any real phone (the phone layout was checked in a phone-sized
  browser window with touch).
- It ships no Nintendo system files, keys or firmware. Games that use the system font get Azahar's
  open-source stand-in font, which may show boxes for some text. Games that need Mii data or other
  real system files fail with a message.

Measured with `tools/wasm_check.py` (headless, so no GPU involved; the renderer is all CPU), on the
build workstation (12 threads), 2026-11-30. A re-run while the machine was busy with other jobs got
about 40 fps for hanging and 2-4 fps in play for phase-lock, so take these as rough:

| Game | Chrome 158 | Firefox 157 | WebKit 27.2 (Playwright, Windows) | Safari 18.6 (Mac VM, 4 cores) | Phone |
|---|---|---|---|---|---|
| shelf-3ds `hanging` (2D, text) | 45 fps | 46-51 fps | 46 fps | 30 fps | untested |
| `phase-lock-3ds` (citro3d) | 5 fps (12 on its title) | 2 fps | 4 fps | 3-5 fps (10 on its title) | untested |
| shelf-3ds `fsvng` (citro3d, light) | 57 fps | | | | |

2026-12-12, after the rasterizer change (small triangles drawn on the emulation thread, big ones
split one task per worker): headless Chromium 160 on an idle 16-core netlab builder, fps in play
(before -> after): phase-lock 1 -> 12 (title 4 -> 31), spireseed 19 -> 32, glimmerford 12 -> 18,
pinball-3ds 2 -> 13, crosswind 1 -> 8, wreck-rally 1 -> 4, tagout 1 -> 3, boneward 1 -> 3. The
heavy ones now spend their time in the vertex-shader interpreter and the pixel loop.
`tools/wasm_check.py --profile trace.json` and `tools/wasm_profile.py trace.json` show where
(link with `--profiling-funcs` for names).

Playwright's Windows WebKit has no Web Audio, so it plays silent there. The Safari row was driven
through `safaridriver` on netlab's macOS VM (no GPU; the renderer doesn't use one anyway).

## Screenshots

From `tools/wasm_check.py` in headless Chrome, on this build. The games shown are our own and are
not covered by this repo's GPL (all rights reserved):

| hanging, in play | phase-lock-3ds, in play |
|---|---|
| ![hanging](docs/screenshots/hanging-chrome.png) | ![phase-lock-3ds](docs/screenshots/phase-lock-chrome.png) |

## Getting Started

You need a built player and a `.3dsx` file you're allowed to run (your own homebrew, for example).

### Quick start

1. Install [Python 3.10+](https://www.python.org/downloads/), [Git](https://git-scm.com/),
   [CMake 3.25+](https://cmake.org/download/) and [Ninja](https://ninja-build.org/).
2. Clone this repo, then double-click `Setup.cmd` (Windows) or run `./setup.sh` (macOS, Linux).
   It checks the tools, offers to download Emscripten (about 1 GB) if it can't find it, builds the
   player (20-40 minutes the first time) and serves it.
3. Open <http://localhost:8000/citra_web.html> in Chrome, Firefox or Safari and pick a `.3dsx`.

If a step fails it says what to do next in one sentence and leaves the details in
`build-web/setup.log`. Running it again resumes.

### Step by step

The same commands the script runs.

1. Install Emscripten **6.0.6** ([emsdk](https://emscripten.org/docs/getting_started/downloads.html)):
   ```
   git clone https://github.com/emscripten-core/emsdk.git
   cd emsdk && ./emsdk install 6.0.6 && ./emsdk activate 6.0.6
   ```
   Then load it in your shell: `source ./emsdk_env.sh` (Windows: `emsdk_env.bat`). `emcc --version`
   should print `6.0.6`.
2. Fetch the submodules (about 1.5 GB):
   ```
   git submodule update --init --recursive --depth 1
   ```
3. Configure. Takes several minutes the first time on Windows; expect warnings about shared
   libraries, which don't matter here:
   ```
   emcmake cmake -S . -B build-web -G Ninja -C web/web.cmake
   ```
   It ends with `-- Generating done`.
4. Build:
   ```
   cmake --build build-web --target citra_web
   ```
   It ends with `Linking CXX executable bin/Release/citra_web.html` and leaves `citra_web.html`,
   `citra_web.js`, `citra_web.wasm` (about 10 MB), `LICENSE.txt` and `third-party-notices.txt` in
   `build-web/bin/Release/`.
5. Serve it with the two headers it needs, then open <http://localhost:8000/citra_web.html>:
   ```
   python web/serve.py build-web/bin/Release 8000
   ```

Usual trip-ups: on Windows, `python` may open the Microsoft Store; use `py -3` instead. A new emsdk
install needs a new terminal (or `emsdk_env` run again) before `emcmake` is found. If port 8000 is
taken, pass another port to `serve.py`.

## Usage

- **Pick a file**: open the page and choose a `.3dsx`. Other file types are refused.
- **Link to a game**: `citra_web.html?game=games/mygame.3dsx` loads a `.3dsx` from the same site, in
  the page's folder or below it. Anything else is refused, and the Content-Security-Policy blocks
  every other connection too. You can also drop a `.3dsx` on the page.
- **Controls**: arrows = D-pad, I/J/K/L = Circle Pad, A = A, S = B, Z = X, X = Y (the face
  buttons match Azahar's desktop defaults), Q = L, W = R, 1 = ZL, 2 = ZR, Enter = Start,
  Backspace = Select. A standard gamepad works (left stick = Circle
  Pad, right stick = C-Stick, face buttons by position). Click or touch the lower screen for touch.
  On a touch screen, D-pad, A/B/X/Y, L/R, START and SELECT buttons appear under the screens.
- **Saves** live in the browser (IndexedDB) for that site, written every 3 seconds and when the
  page is hidden.
- **Logs**: add `&log=*:Debug` to the URL and open the browser console (on localhost only).
- **Hosting**: the page must be sent with `Cross-Origin-Opener-Policy: same-origin` and
  `Cross-Origin-Embedder-Policy: require-corp`, or the browser won't allow threads (the page says so
  if they're missing), plus the Content-Security-Policy header, which also covers the emulator's
  workers. [web/nginx.conf](web/nginx.conf) has the nginx lines and why. `web/serve.py` does the same
  locally (it listens on 127.0.0.1 unless you pass a bind address). Upload `citra_web.html`,
  `citra_web.js`, `citra_web.wasm`, `LICENSE.txt` and `third-party-notices.txt`, ideally on an origin
  of its own. Hosting it publicly means offering the exact source too (GPLv3 section 6).

How it works, and why it's built this way: [docs/web.md](docs/web.md).

## Building from source

See Step by step above. The browser build is `citra_web` (`src/citra_web/`, `web/`). Everything the
browser can't use (Qt, SDL2, Vulkan, OpenGL, the web service, Discord) is switched off in
[web/web.cmake](web/web.cmake), not deleted, so the tree still builds Azahar's desktop frontends.

Check a build: `python tools/wasm_check.py "http://localhost:8000/citra_web.html?game=x.3dsx" --browser firefox`
(needs `pip install playwright` and `playwright install`).

## License

GPL-3.0-or-later, like Azahar: see [LICENSE.txt](LICENSE.txt). Some files are GPL-2.0-or-later
([misc/licenses/gplv2.txt](misc/licenses/gplv2.txt)); each keeps its own header. Anyone who gets the
built player from a website is owed this source, so the page links to the exact commit it was built
from.

The built player ships `LICENSE.txt` and `third-party-notices.txt` (every linked library's license,
written by [web/notices.cmake](web/notices.cmake)), and its footer carries the copyright, license and
source links. Games you load are separate programs and keep their own licenses.

### Changes from upstream

Made by clamshell contributors, starting 2026-11-30 (GPLv3 section 5a). Each changed file says so where it was
changed.

- New: `src/citra_web/` (the browser frontend), `src/audio_core/web_sink.h` (Web Audio sink),
  `web/` (page, server, nginx snippet, build settings, license notices), `tools/setup.py`,
  `tools/wasm_check.py`,
  `Setup.cmd`, `setup.sh`, this README and `docs/web.md`.
- `CMakeLists.txt`, `src/CMakeLists.txt`: `-pthread` and wasm exceptions under Emscripten, and the
  `ENABLE_WEB` option.
- `externals/CMakeLists.txt`: `tsl::robin_map` without dynarmic; no LibreSSL on Emscripten
  (2026-12-03).
- `src/core/hle/service/http/http_c.cpp`: https requests fail when built without TLS.
- `src/core/hle/service/{am/am,ssl/ssl_c}.cpp`: random bytes from Crypto++ instead of LibreSSL.
- `src/core/CMakeLists.txt`: the ARM tick-count table builds without dynarmic (fastinterp uses it).
- `src/audio_core/sink_details.*`, `src/audio_core/CMakeLists.txt`: the Web Audio sink.
- `src/common/tar_file.cpp`, `src/core/file_sys/{archive_extsavedata,archive_ncch,ivfc_archive}.cpp`:
  32-bit `size_t` fixes.
- `src/common/thread.cpp`: no thread names on Emscripten.
- `src/input_common/main.cpp`: no CemuhookUDP input on Emscripten.
- `src/core/hw/default_keys.h` removed and `ENABLE_BUILTIN_KEYBLOB` defaults to OFF (2026-12-01):
  this fork carries no keys. Upstream's history still has the file.
- `src/core/hle/service/http/ctr-common-1-{cert,key}.h` removed (2026-12-03): upstream's built-in copy
  of Nintendo's ClCertA. HTTP:C now needs the console's own file. Upstream's history still has them.
- `.github/workflows/*`: manual runs only.
- Azahar's README moved to `docs/azahar-README.md`.
