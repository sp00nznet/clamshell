"""Top functions by self time, per busy thread, from a trace saved by wasm_check.py --profile.
    python tools/wasm_profile.py trace.json [N]
Build with --profiling-funcs for wasm names. Added by clamshell (2026-12-12)."""
import collections
import json
import sys

ev = json.load(open(sys.argv[1]))
ev = ev['traceEvents'] if isinstance(ev, dict) else ev
nodes, self_t = collections.defaultdict(dict), collections.defaultdict(collections.Counter)
for e in ev:
    if e.get('name') != 'ProfileChunk':
        continue
    key = (e['pid'], e['id'])
    prof = e['args']['data'].get('cpuProfile', {})
    for n in prof.get('nodes', []):
        nodes[key][n['id']] = n['callFrame']['functionName'] or '(anon)'
    for s, d in zip(prof.get('samples', []), e['args']['data'].get('timeDeltas', [])):
        self_t[key][s] += d
for key, cnt in self_t.items():
    by = collections.Counter()
    for nid, t in cnt.items():
        by[nodes[key].get(nid, '?')] += t
    tot = sum(by.values()) or 1
    busy = tot - by['(idle)'] - by['(program)'] - by['(garbage collector)']
    if busy / tot < 0.05:
        continue
    print('--- thread %s: busy %d%%' % (key[1], 100 * busy / tot))
    for f, t in by.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 25):
        print('%5.1f%%  %s' % (100 * t / tot, f[:110]))
