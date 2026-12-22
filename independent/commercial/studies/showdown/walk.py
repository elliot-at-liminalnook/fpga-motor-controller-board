"""Why the two older studies disagree: rebuild each in this simulator, then change one assumption at a time.
SPDX-License-Identifier: MIT. moteus rows run vendor code, except those marked "model", which copy FINGERS' model of the drive.
bin/light python3 -B -m independent.commercial.studies.showdown.walk [fingers|tasks|swap ...]   from the repository root, PYTHONPATH=."""
import json, sys
import numpy as np
from independent.commercial.studies.showdown import show as S

N = 40; OUT = S.HERE / 'walk.json'
OLD = {'touch': 'touch', 'fragile': 'fragile', 'gram': 'one_gram', 'hold': 'hold', 'squeeze': 'squeeze', 'wave': 'track'}
def published(loop, search=0):
    """FINGERS' chosen settings, straight from its results file."""
    r = json.loads((S.TOP / 'studies/fingers/results.json').read_text())['results'][f'gl30_bought/pad+dither{"@0.25ms" if loop < 1 else ""}'][search]; return r['spring'], {k: dict(law=0, **{a: b for a, b in r['tasks'][v]['law'].items() if a != 'react'}) for k, v in OLD.items()}


def row(name, drive, finger, jobs, laws, loop, noise, objects=None, **over):
    ids = [i for i in range(200) if objects is None or i % 5 in objects][:N]; out = {}; sd = over.pop('zero_sd', None); zero = lambda i: {} if sd is None else {'soff': sd * float(np.random.default_rng([77, i]).normal())}
    for j in jobs: r = [S.trial(drive, finger, 'development', 1000 + i, j, laws[j], loop, noise, **over, **zero(i)) for i in ids]; out[j] = [sum(a for a, _ in r), round(float(np.median([b for _, b in r])), 2)]
    z = dict(name=name, drive=drive, finger=finger, loop_ms=loop, of=N, passed=out); print(name, out, flush=True); return z


TASKS_LAW = dict(law=1, tki=100., tD=.0105, tcomp=0, til=.114, tfv=3000)          # recheck.json "tendon/same search": integral gain 100, damping factor 0.5; local loop
TASKS_AT = dict(delay=2e-4, stau=5e-4, snoise=.00686, bw=1000, zero_sd=.002)                    # 1 kHz sensor words, 0.1 ms delivery plus half of the 1 ms averaging window; pad zero error 2 mN standard deviation, where FINGERS allows at most 2
STOCK = dict(apc=3.3 / 4096 / (.002 * 20), gain=20)


def fingers():
    out = []
    for loop in (1., .25):
        k, laws = published(loop); base = dict(K=k * S.ARM**2, ksn=k, pre=1e-5, iwhite=.006, iwhite_T=1e-3, istep=.01, ibias=.01, ibw=3000); jobs = list(OLD)
        out.append(row(f'FINGERS rebuilt, {loop} ms', 'perfect', 'gl30', jobs, laws, loop, base, (0, 1, 2, 3)))
        out.append(row(f'same, friction may stretch before it slips, {loop} ms', 'perfect', 'gl30', jobs, laws, loop, dict(base, pre=2e-3), (0, 1, 2, 3)))
        out.append(row(f'same, real moteus code at 0.6 code, {loop} ms', 'moteus', 'gl30', jobs, laws, loop, dict(K=k * S.ARM**2, ksn=k, fast=.6), (0, 1, 2, 3)))
    return out


def tasks():
    out = []; L = {'stair': TASKS_LAW, 'gram': TASKS_LAW}
    for d, f, o in (('perfect', {}, {}), ('reve', dict(fast=.6), {}), ('moteus', dict(fast=.6), STOCK), ('moteus', dict(fast=.6), {})):
        out.append(row(f'TASKS rebuilt, {d}{", gain 20" if o else ", gain 40" if d == "moteus" else ""}', d, 'tendon', ['stair'], L, 1., f, (4,), **TASKS_AT, **o))
    out.append(row('TASKS, moteus gain 20, quiet pad (2 mN)', 'moteus', 'tendon', ['stair'], L, 1., dict(fast=.6), (4,), **{**TASKS_AT, 'snoise': .002}, **STOCK))
    for d, o in (('perfect', {}), ('reve', {}), ('moteus', STOCK), ('moteus', {})): out.append(row(f'TASKS, pad zero error never above 2 mN, {d}{", gain 20" if o else ", gain 40" if d == "moteus" else ""}', d, 'tendon', ['stair'], L, 1., dict(fast=.6) if d != 'perfect' else {}, (4,), **{**TASKS_AT, 'zero_sd': None}, **o))
    return out


def swap():
    """TASKS' tendon and wall, moteus: one change at a time from TASKS' setup to settings searched for that wall."""
    from independent.commercial.studies.showdown import tune as U
    c = U.load(); out = []
    for n in (.6, 4.7):
        for lab, more in (('gain 20', STOCK), ('gain 40', {})): out.append(row(f'TASKS law and pad, {lab}, {n} codes fast', 'moteus', 'tendon', ['stair'], {'stair': TASKS_LAW}, 1., dict(fast=n), (4,), **TASKS_AT, **more))
        for loop in (1., .25):
            law = {'stair': c[json.dumps(['moteus', ['fast', n], loop, 'tendon', 'stair@bare'])]['law']}; out.append(row(f'searched settings ({"FINGERS" if law["stair"]["law"] == 0 else "TASKS"} law), 2 mN pad, gain 40, {loop:g} ms, {n} codes fast', 'moteus', 'tendon', ['stair'], law, loop, dict(fast=n), (4,)))
    return out


if __name__ == '__main__':
    have = json.loads(OUT.read_text()) if OUT.exists() else dict(label='our simulation; moteus rows execute vendor code')
    for a in sys.argv[1:] or ['fingers', 'tasks']: have[a] = globals()[a]()
    OUT.write_text(json.dumps(have, indent=1) + '\n')
