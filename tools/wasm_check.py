"""Open the browser build headless, play a few inputs, screenshot it, report fps.

Needs the page served (web/serve.py) and Python Playwright (chromium/firefox/webkit installed).
    python tools/wasm_check.py URL [--browser chromium|firefox|webkit] [--secs 30]
        [--out shot.png] [--keys Enter@6,KeyX@9] [--tap 200,360@12] [--shots 10,20]
--keys holds each key for 150 ms at the given second; --tap touches the 400x480 layout.
--print EXPR evaluates JS at the end. --shots also saves out-<sec>.png at those seconds. Exits 1 if the page threw or the emulator
reported an error. Added by clamshell (2026-11-30, changed 2026-12-01), from themepark-recomp's tools/wasm_check.py.
"""
import argparse
import sys
import time
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('url')
ap.add_argument('--browser', default='chromium')
ap.add_argument('--secs', type=float, default=30)
ap.add_argument('--out', default='wasm_check.png')
ap.add_argument('--keys', default='')
ap.add_argument('--tap', default='')
ap.add_argument('--shots', default='')
ap.add_argument('--reload-at', type=float, default=0, help='reload the page at this second')
ap.add_argument('--print', default='', help='JS expression to evaluate and print at the end')
ap.add_argument('--channel', default='chrome', help="chromium channel; '' for Playwright's own build")
ap.add_argument('--profile', default='', help='save a Chrome trace with CPU samples (all threads) of the last half')
a = ap.parse_args()

events = []
for item in filter(None, a.keys.split(',')):
    key, at = item.split('@')
    events.append((float(at), 'key', key))
for item in filter(None, a.tap.split(';')):
    xy, at = item.split('@')
    events.append((float(at), 'tap', tuple(int(v) for v in xy.split(','))))
for at in filter(None, a.shots.split(',')):
    events.append((float(at), 'shot', None))
if a.reload_at:
    events.append((a.reload_at, 'reload', None))
events.sort(key=lambda e: e[0])



with sync_playwright() as p:
    kind = getattr(p, a.browser)
    b = kind.launch(channel=a.channel or None) if a.browser == 'chromium' else kind.launch()
    pg = b.new_page(viewport={'width': 900, 'height': 1000})
    pg.set_default_timeout(30000)
    bad = []
    pg.on('console', lambda m: print('[page]', m.text[:300]))
    pg.on('pageerror', lambda e: (print('[error]', e), bad.append(str(e))))
    pg.goto(a.url)
    t = 0.0
    fps = []
    prof_at = a.secs / 2 if a.profile else None
    prof = False
    for at, what, arg in events + [(a.secs, 'end', None)]:
        while t < at:
            step = min(1.0, at - t)
            time.sleep(step)  # not wait_for_timeout: it can hang on Firefox while the page is busy
            t += step
            if prof_at is not None and t >= prof_at:
                prof_at = None
                # Tracing samples every thread; a CDP session can't reach the pthread workers.
                b.start_tracing(page=pg, categories=['disabled-by-default-v8.cpu_profiler'])
                prof = True
            f = pg.evaluate('window.azaharFps || 0')
            if f:
                fps.append(f)
        if what == 'key':
            pg.keyboard.down(arg); time.sleep(0.15); pg.keyboard.up(arg)
        elif what == 'tap':
            box = pg.locator('#screen').bounding_box()
            x = box['x'] + arg[0] * box['width'] / 400
            y = box['y'] + arg[1] * box['height'] / 480
            pg.mouse.move(x, y); pg.mouse.down(); time.sleep(0.15); pg.mouse.up()
        elif what == 'shot':
            name = a.out.replace('.png', '-%d.png' % at)
            pg.screenshot(path=name); print('screenshot:', name)
        elif what == 'reload':
            pg.reload()
    if prof:
        open(a.profile, 'wb').write(b.stop_tracing())
        print('profile:', a.profile, '(open in DevTools > Performance, or tools/wasm_profile.py)')
    if a.print:
        print('print:', pg.evaluate(a.print))
    msg = pg.locator('#msg').text_content()
    status = pg.evaluate('typeof Module === "object" && Module._web_status ? Module._web_status() : null')
    pg.screenshot(path=a.out)
    print('screenshot:', a.out)
    late = fps[len(fps) // 2:] or [0]
    print('browser=%s %s status=%s msg=%r fps_median=%s' % (a.browser, b.version, status, msg, sorted(late)[len(late) // 2]))
    b.close()
    sys.exit(1 if bad or (status is not None and status < 0) else 0)
