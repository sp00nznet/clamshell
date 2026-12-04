# The browser build

How `citra_web` works, and why. Added by clamshell, 2026-11-30.

## Shape

- **Threads.** Azahar runs the emulator loop, the audio and timing on several threads, so the build
  uses Emscripten pthreads. Those need `SharedArrayBuffer`, which browsers allow only on a
  cross-origin isolated page (COOP `same-origin` + COEP `require-corp`). `main()` runs on a pthread
  (`-sPROXY_TO_PTHREAD`), so its emulation loop can block like on a desktop and the page's own thread
  stays free for drawing, input and audio. All objects are built with `-pthread -fwasm-exceptions`
  (the core uses C++ exceptions).
- **CPU.** wasm can't generate code at run time, so Dynarmic is off (the `GENERIC` architecture) and
  Azahar's `fastinterp` interpreter runs the ARM11. Building it without Dynarmic needed the tick-count
  table (`arm/dynarmic/arm_tick_counts.cpp`) to build on its own.
- **Graphics.** The software renderer. After each emulated frame the renderer calls the window's
  `PollEvents()`, which copies both screens into two static RGBA buffers and bumps a frame counter.
  The page reads them straight from wasm memory on `requestAnimationFrame` and `putImageData`s them
  into one 400x480 canvas (top screen, then the bottom one centered under it). WebGL2 is GLES 3.0,
  and Azahar's GL renderer wants desktop GL or GLES 3.2, so the GL renderer isn't used.
- **Input.** The page turns keys and the Gamepad API into calls to `web_button` (the button index is
  pressed as key *i* of Azahar's keyboard input engine) and `web_stick` (an `engine:web` analog
  device). Pointer events on the lower screen go to `web_touch` in the 400x480 layout.
- **Audio.** `AudioCore::WebSink` is a pull sink. A `ScriptProcessorNode` on the page thread calls
  `web_audio_fill`, which runs the DSP FIFO callback, at the DSP's 32728 Hz when the browser allows
  that rate (Chrome and Firefox do), else with a nearest-sample resample.
- **DSP component.** libctru's `ndspInit` won't start without `sdmc:/3ds/dspfirm.cdc`. Azahar's HLE DSP
  never runs that code; it only checks the header and the segment hashes. So the page writes its own
  770-byte component on first run: a `DSP1` header with one 2-byte segment of zeros and that
  segment's SHA-256. It contains nothing from Nintendo. A file the player put there wins.
- **Files.** `/azahar` is the user directory, on IDBFS. The page restores it before `main()` runs and
  syncs it every 3 seconds (see Tried and dropped for why not on page hide). `FileUtil::SetUserPath` is called before
  logging starts, because the first path lookup fills in defaults that a later call won't replace.
- **What the page refuses.** Anything but `.3dsx` from the picker, and any `?game=` that isn't a
  same-origin `.3dsx` (`fetch` with `redirect: "error"`). A Content-Security-Policy meta tag limits
  every connection to the site itself: a game's sockets become WebSockets under Emscripten, and this
  stops them reaching anywhere else. The CemuhookUDP input client is left out for the same reason.
- **No keys, firmware or Nintendo system files.** `ENABLE_BUILTIN_KEYBLOB` is off, upstream's
  `default_keys.h` is removed, and no game data is bundled (there's no `.data` file). Azahar's own
  open-source system archives (a stand-in system font built from Montserrat and GNU Unifont, a bad-word
  list) are compiled in, as upstream does. Games that need Mii data fail with a message.
- **Licenses.** Each build writes `LICENSE.txt` and `third-party-notices.txt` next to the player
  (`web/notices.cmake`; keep its list in step with the link line). The footer has the copyright,
  the license, the no-warranty line and the exact source commit.
- **Input latching.** A key or on-screen button press stays on until the emulator has drawn two more
  frames, so a quick tap isn't lost when a 3D game runs at 3-5 fps.

## Tried and dropped

- `wasm64` (`-sMEMORY64`) would have avoided the 32-bit `size_t` fixes, but Safari doesn't run it.
  Four `0ULL` returns and one tar-header struct were all that broke on wasm32.
- LibreSSL in the browser build (dropped 2026-12-03). It built, with its Linux arc4random hooks forced on,
  but the page's CSP blocks a game's connections anyway and the FSF counts the OpenSSL licence as
  GPL-incompatible. Now `HTTP:C` refuses https and `AM`/`SSL:C` take random bytes from Crypto++.
- The first run died with `unordered_map::at: key not found`: the frontend must fill
  `Settings::values.lle_modules` (as libretro does), or service start-up throws.
- `python -m http.server` alone isn't enough: without COOP/COEP the page stops with a message.
- A `<meta>` CSP alone doesn't cover the emulator: it runs in workers, which take their policy from
  their own script's response headers. So serve.py and nginx.conf send it as a header too.
- Syncing saves on `pagehide`/`visibilitychange` broke Safari: it froze the old page mid-write, and
  the next page in that tab waited forever for its save restore ("Loading the emulator…"). An
  `unload` listener didn't help. Now saves sync only every 3 seconds, and the restore gives up
  after 10 seconds with saving off for that visit, so it can't overwrite saves either.
- A 2 GB memory ceiling wasn't the Safari problem, but the emulator only needs about 613 MB, so
  the build now starts at 640 MB with a 1 GB ceiling.
- `page.wait_for_timeout` in Playwright hung on Firefox while the emulator was busy, so the check
  sleeps in Python instead.
