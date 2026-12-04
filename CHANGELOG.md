# Changelog

clamshell's own changes. Azahar's history is in git (`upstream` remote).

## Unreleased

### Added
- `citra_web`: a browser frontend on Azahar's core (software renderer, fastinterp CPU, Web Audio,
  keyboard, gamepad, touch, IndexedDB saves). Loads `.3dsx` only.
- `web/serve.py` and `web/nginx.conf` with the COOP/COEP headers; `web/web.cmake` build settings.
- `tools/setup.py` (`Setup.cmd`, `setup.sh`) and `tools/wasm_check.py` (headless check with screenshots
  and fps).
- On-screen buttons on touch screens. You can drop a `.3dsx` on the page. Quick taps are held for
  two frames.
- `LICENSE.txt` and `third-party-notices.txt` ship with each build; the footer has the legal notices.
- Forked from Azahar `master` at `99c2e0481` (2026-11-30).

### Changed
- The file button is a real button, so keyboard users can reach it. Download failures say so and
  bring the file button back. Clearer messages for a bad file and for a site without COOP/COEP.
- Keyboard face buttons now match Azahar's desktop defaults (A key = A button, S = B, Z = X, X = Y).
- `?game=` must be in the page's folder or below. `?log=` works on localhost only.
- serve.py listens on 127.0.0.1 by default and sends the CSP as a header; nginx.conf does too.
- Safari: saves sync every 3 s only (syncing as the page left froze the next load in that tab),
  and the save restore gives up after 10 s with saving off for that visit. Memory 640 MB, max 1 GB.
- `tools/setup.py` works from Git Bash and pins the emsdk clone. `Setup.cmd` no longer runs twice.
- Renamed from azahar-web to clamshell: a fork shouldn't carry Azahar's name. Azahar is credited in the
  README and the page footer.

### Removed
- Upstream's built-in ClCertA certificate and key (`ctr-common-1-*.h`). This fork ships no Nintendo
  keys or certificates.
- LibreSSL from the browser build: its OpenSSL licence is GPL-incompatible. Games' https requests
  fail (the page's CSP blocked them already); random bytes come from Crypto++.
- `src/core/hw/default_keys.h` (upstream's key blob). `ENABLE_BUILTIN_KEYBLOB` defaults to OFF.
