"""Serve the browser build with the two headers it needs.

The emulator's threads share wasm memory (SharedArrayBuffer), which a browser allows only on a
cross-origin isolated page: COOP same-origin plus COEP require-corp.
    python web/serve.py [dir] [port] [bind]   (default: build-web/bin/Release, 8000, 127.0.0.1)
Pass 0.0.0.0 as bind to reach it from other machines (it lists the folder it serves).
Then open http://localhost:8000/citra_web.html (or ...?game=yourgame.3dsx).
Added by azahar-web (2026-11-30, changed 2026-12-01), from themepark-recomp's tools/serve_wasm.py.
"""
import http.server
import os
import sys


# Same policy as web/nginx.conf. A header also covers the emulator's workers; the page's meta tag doesn't.
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'; worker-src 'self' blob:; "
       "connect-src 'self'; style-src 'unsafe-inline'; img-src 'self' data:; object-src 'none'; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'self'")


class Isolated(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      '.wasm': 'application/wasm', '.js': 'text/javascript', '.3dsx': 'application/octet-stream'}

    def end_headers(self):
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Embedder-Policy', 'require-corp')
        self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', CSP)
        super().end_headers()


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    os.chdir(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'build-web', 'bin', 'Release'))
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8000
    bind = sys.argv[3] if len(sys.argv) > 3 else '127.0.0.1'
    print('http://localhost:%d/citra_web.html' % port)
    http.server.ThreadingHTTPServer((bind, port), Isolated).serve_forever()
