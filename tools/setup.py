"""Build the browser player and serve it. Setup.cmd (Windows) and setup.sh run this.

Runs exactly the README's "Step by step" commands, skipping what's already done, so a rerun after
a failure picks up where it stopped. The log goes to build-web/setup.log.
    python tools/setup.py [--emsdk PATH] [--no-serve]
Added by azahar-web (2026-11-30).
"""
import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, 'build-web')
LOG = os.path.join(BUILD, 'setup.log')
EMSDK_VERSION = '6.0.6'
WIN = os.name == 'nt'


def log(text):
    os.makedirs(BUILD, exist_ok=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(text + '\n')


def fail(sentence):
    print('\n' + sentence)
    print('Details are in ' + LOG)
    sys.exit(1)


def run(cmd, what, shell=False):
    print('-> ' + what)
    log('$ ' + (cmd if isinstance(cmd, str) else ' '.join(cmd)))
    # From Git Bash, MSYSTEM makes emsdk_env.bat print bash exports instead of setting cmd's environment.
    env = {k: v for k, v in os.environ.items() if k != 'MSYSTEM'}
    p = subprocess.run(cmd, cwd=ROOT, shell=shell, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding='utf-8', errors='replace')
    log(p.stdout)
    if p.returncode != 0:
        fail('Step failed: %s. The last lines of the log say why.' % what)


def ask(question):
    return input(question + ' [y/N] ').strip().lower().startswith('y')


def find_emsdk(given):
    for path in [given, os.environ.get('EMSDK'), os.path.join(ROOT, '..', 'emsdk')]:
        if path and os.path.isfile(os.path.join(path, 'emsdk.py')):
            return os.path.abspath(path)
    return None


def in_emsdk(emsdk, command):
    """Runs a shell command with the emsdk environment loaded."""
    if WIN:
        return 'call "%s" >nul 2>&1 && %s' % (os.path.join(emsdk, 'emsdk_env.bat'), command)
    return '. "%s" >/dev/null 2>&1 && %s' % (os.path.join(emsdk, 'emsdk_env.sh'), command)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--emsdk')
    ap.add_argument('--no-serve', action='store_true')
    a = ap.parse_args()

    for tool in ('git', 'cmake', 'ninja'):
        if not shutil.which(tool):
            fail('%s is missing. Install it (CMake 3.25 or newer, Ninja 1.10 or newer) and run this again.' % tool)

    emsdk = find_emsdk(a.emsdk)
    if not emsdk:
        target = os.path.abspath(os.path.join(ROOT, '..', 'emsdk'))
        print('Emscripten (emsdk %s) is needed to build for the browser. It is about 1 GB.' % EMSDK_VERSION)
        if not ask('Download it into %s?' % target):
            fail('Stopped: no emsdk. Install it yourself, or run this again with --emsdk PATH.')
        run(['git', 'clone', '--depth', '1', '--branch', EMSDK_VERSION,
             'https://github.com/emscripten-core/emsdk.git', target], 'download emsdk')
        emsdk = target
    emsdk_cmd = os.path.join(emsdk, 'emsdk.bat' if WIN else 'emsdk')
    if not os.path.isdir(os.path.join(emsdk, 'upstream', 'emscripten')):
        run([emsdk_cmd, 'install', EMSDK_VERSION], 'install emsdk ' + EMSDK_VERSION)
        run([emsdk_cmd, 'activate', EMSDK_VERSION], 'activate emsdk ' + EMSDK_VERSION)

    run(['git', 'submodule', 'update', '--init', '--recursive', '--depth', '1'], 'fetch submodules')
    if not os.path.isfile(os.path.join(BUILD, 'build.ninja')):
        run(in_emsdk(emsdk, 'emcmake cmake -S . -B build-web -G Ninja -C web/web.cmake'),
            'configure (takes several minutes the first time)', shell=True)
    run(in_emsdk(emsdk, 'cmake --build build-web --target citra_web'),
        'build (20-40 minutes the first time)', shell=True)

    out = os.path.join(BUILD, 'bin', 'Release')
    print('\nBuilt: %s' % os.path.join(out, 'citra_web.html'))
    if a.no_serve:
        return
    print('Serving it now. Open http://localhost:8000/citra_web.html and pick a .3dsx. Ctrl+C stops.')
    subprocess.run([sys.executable, os.path.join(ROOT, 'web', 'serve.py'), out, '8000'])


if __name__ == '__main__':
    main()
