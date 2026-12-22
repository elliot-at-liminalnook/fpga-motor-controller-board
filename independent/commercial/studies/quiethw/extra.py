"""Options that no maker's code can run here, on the fast simulator only: a separate current sensor, a quieter slow force sensor, an integrated-driver board.
Run from the repository root with PYTHONPATH=. : independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.extra [NAME ...]
SPDX-License-Identifier: MIT. Our simulation. Tuned on 4 development units, scored on 24 confirmation units (60 to 83)."""
import sys, time
import numpy as np
from independent.commercial.studies.quiethw import core as Q, need

FILE = Q.build.HERE / 'extra.json'; C1 = Q.CODE[20]; UNITS = range(60, 84)
noisy = lambda codes, lsb=C1: dict(white=codes * lsb, lsb=lsb)
BAR, BAR1 = dict(sensor='ads1220_1k'), dict(sensor='bar1kg_1k')
EXT = dict(ext_hz=60., ext_n=.0002)     # 10 mOhm in a motor lead, INA240 (40 nV/rtHz, SBOS662C) into a 24-bit converter; 60 Hz correction
D8316 = 3.3 / 4096 / .6                 # DRV8316C at 0.6 V/A: SLVSH07 p.12
CASES = {'perfect current': (BAR, lambda c: dict(ideal=1)), 'perfect current, 1 kg bar, strong loop': (BAR1, lambda c: dict(ideal=1)), 'stock c1': (BAR, noisy), 'stock c1 + separate current sensor': (BAR, lambda c: {**noisy(c), **EXT}), 'stock c1 + 1 kg bar, strong loop': (BAR1, noisy),
         'stock c1 + 5 kg bar, strong loop': (dict(sensor='bar5kg_1k'), noisy), 'integrated driver, 0.6 V/A': (BAR, lambda c: noisy(c, D8316)), 'stock c1, button in drive': (dict(sensor='button_4k'), noisy)}


def run(name, task, joint, codes):
    b, f = CASES[name]; base = {**b, 'loop_hz': 30000}; act = f(codes); g = need.fit(task, joint, base, act)[0]; s = Q.many(task, joint, {**base, **g}, act, 'confirmation', UNITS)
    return dict(task=task, joint=joint, option=name, codes=codes, ok=sum(z['ok'] for z in s), n=len(s), err50_mn=round(float(np.nanmedian([z['err'] for z in s])), 2), gains=g)


if __name__ == '__main__':
    for n in CASES:
        if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
        for t, j, c in (('force', 'cable', 2.1), ('force', 'cable', 4.5), ('force', 'tendon', 2.1), ('nudge', 'cable', 2.1), *(('force', f'tendon_x{n}', 2.1) for n in (2, 4, 10))):
            if any(r['option'] == n and (r['task'], r['joint'], r['codes']) == (t, j, c) for r in need.load(FILE)): continue
            t0 = time.time(); r = run(n, t, j, c); need.merge(FILE, [r], lambda r: (r['task'], r['joint'], r['option'], r['codes'])); print(n, t, j, c, r['ok'], r['err50_mn'], *r['gains'].values(), round(time.time() - t0), 's', flush=True)
