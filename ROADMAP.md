# Roadmap

## Next
- Test on a real Mac (Safari), an iPhone and an Android phone, and fill in the README's fps table.
- Run the build on netlab (needs an Emscripten builder there) instead of the workstation.
- Make the network pieces optional in CMake (LibreSSL, enet, `HTTP:C`/`SSL:C`/`AM` crypto) so the
  browser build can drop them; today they build and the page's CSP blocks their connections.
- Double-buffer the screens if tearing shows.
- A Circle Pad on the on-screen controls, and a landscape phone layout (the screens are small at 844x390).
- Keep the footer on screen at 1280x720, and don't let the fps counter hide other messages.
- Turn the QA probes (fake gamepad, refusal list) into `tools/wasm_check.py` options.
- Replace `ScriptProcessorNode` with an `AudioWorklet` if audio glitches.
- Swap games without a reload.

## Later
- The sp00.nz games page (its own job), which needs this repo public first: serving the `.wasm`
  publicly means offering the source (decide issue before that job).
- Faster 3D: the GL renderer on WebGL2, or a multi-threaded software rasterizer.

## Out of scope
- `.3ds`, `.cia`, `.cci` and other commercial formats; keys, firmware or system archives.
- Netplay, local wireless, camera, microphone, stereo 3D.
- Sending anything upstream: Azahar's `AI-POLICY.md` doesn't accept AI-written contributions.
