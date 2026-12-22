"""Prints rows of results/*.jsonl, one a line. SPDX-License-Identifier: MIT"""
import json, sys
n = lambda r, *k: ' '.join('-' if r.get(x) is None else str(round(r[x])) if isinstance(r[x], (int, float)) else str(r[x]) for x in k)
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l); q = r.get('handover only') if 'handover only' in r else r; print(r.get('way', '')[:14], '|', r.get('case'), r.get('into_ms', ''), '|', r['machine'], r.get('job'), '|', q['outcome'], '| on' if q.get('powered') else '| off', '| beyond, moved, seen, off, gear, holder:', n(q, 'beyond_mm', 'moved_mm', 'seen_ms', 'off_ms', 'gear_peak_nm', 'holder_peak_nm'), '|', q.get('held_by', ''), (q.get('why') or '')[:90], q.get('log', [])[-2:])
