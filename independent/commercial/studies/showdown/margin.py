"""How narrowly did moteus miss in TASKS? The same tendon units, both drives, in the full switched bench, with the mean errors kept.
SPDX-License-Identifier: MIT. Vendor or project code executed on our simulated motor. From the repository root, PYTHONPATH=. :
RTIMEOUT=170 bin/light python3 -B -m independent.commercial.studies.showdown.margin [first] [last]"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from independent.commercial.bench import bm
from independent.commercial.studies.tasks import tasks as T, drives as D
from independent.commercial.studies.tasks.recheck import recorded
from independent.commercial.studies.showdown import show as S

OUT = S.HERE / 'margin.json'; CASE = {'Revision E': ('Revision E, 400 ns', {}), 'moteus gain 20': ('moteus, own task loop', {}), 'moteus gain 40': ('moteus, own task loop', {'options': {'csa_gain': 40}})}


def one(a):
    label, i = a; name, extra = CASE[label]; lib, place, kw, _, _ = D.setup(name, 'force', 'tendon'); kw['more'] = bm.merge(kw['more'], extra); g = recorded()[('force', 'tendon', 'pad', name)]
    x = T.unit('force', 'tendon', 'confirmation', i); s = T.score('force', x, T.bench(lib, x, T.law('force', 'tendon', x=x, sensor='ads1220_1k', **place, loop_hz=20000, **g), **kw))
    return dict(drive=label, unit=i, ok=s['ok'], means_mn=[round(1e3 * float(m), 2) for m in s['means']], wobble_mn=round(s['wobble'], 2), pad_zero_mn=round(1e3 * x['s_off'], 2), worst=round(max(float(m) / tol for m, (_, tol) in zip(s['means'], T.LEVELS)), 3))


if __name__ == '__main__':
    a, b = (int(v) for v in (sys.argv[1:] or (12, 30))); rows = json.loads(OUT.read_text())['rows'] if OUT.exists() else []; have = {(r['drive'], r['unit']) for r in rows}
    with ThreadPoolExecutor(3) as e: rows += list(e.map(one, [(d, i) for i in range(a, b) for d in CASE if (d, i) not in have]))
    OUT.write_text(json.dumps(dict(label='vendor or project code executed on our simulated motor, full switched bench, TASKS units and settings', rows=rows), separators=(',', ':')).replace('},{', '},\n{') + '\n')
    for d in CASE:
        r = [q for q in rows if q['drive'] == d]; print(d, len(r), {k: sum(q['worst'] <= k for q in r) for k in (1, 1.1, 1.25, 1.5, 2)}, 'ok', sum(q['ok'] for q in r)); print([(q['unit'], q['pad_zero_mn'], q['worst']) for q in r])
