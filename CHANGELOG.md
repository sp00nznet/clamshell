# Changelog

azahar-web's own changes. Azahar's history is in git (`upstream` remote).

## Unreleased

### Added
- `citra_web`: a browser frontend on Azahar's core (software renderer, fastinterp CPU, Web Audio,
  keyboard, gamepad, touch, IndexedDB saves). Loads `.3dsx` only.
- `web/serve.py` and `web/nginx.conf` with the COOP/COEP headers; `web/web.cmake` build settings.
- `tools/setup.py` (`Setup.cmd`, `setup.sh`) and `tools/wasm_check.py` (headless check with screenshots
  and fps).
- Forked from Azahar `master` at `99c2e0481` (2026-11-30).
