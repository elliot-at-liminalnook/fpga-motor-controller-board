"""Highest supply voltage when the battery drops out while every arm and leg joint brakes, with the package's own motors. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.package.supply        (from independent/commercial, about 60 s) -> supply.json

OUR SIMULATION with the shared-supply model of studies/regen (bus.py, bus.c): 24 joints on four branches, each two leg and two arm joints.
Corrected 2026-12-22 after review. The first version left studies/regen's old motors in place (0.039 ohm, 8:1). They return 250 W a leg at 60 A;
the chosen M8325s returns about 650 W, so the 1.5 ohm clamp it judged comfortable was not. Two additions to that model: three more diode sizes from the
same data sheet, and the clamp on each branch's stop board (switched by a comparator, 5 us allowed). Gear friction is left out: it would help.
"""
import json, sys
from functools import lru_cache
from math import sqrt
from pathlib import Path
from studies.regen import bus
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'studies/gearing'))
import front as gf
from catalog import FRAME, JOBS, MOTORS
CELLS = tuple(range(6, 13))
# Vishay SMCJ, document 88394, 09-Jan-2024, page 2: breakdown min, max, clamping V, at A, rise in % per C. Lowest stand-off at or above a full battery;
# 33.6 V keeps the 36 V part and 25.2 V the 26 V part that studies/regen chose.
TVS = {**bus.TVS, 29.4: ('SMCJ30A', 33.3, 36.8, 48.4, 31.0, .099), 42.0: ('SMCJ43A', 47.8, 52.8, 69.4, 21.6, .102), 46.2: ('SMCJ48A', 53.3, 58.9, 77.4, 19.4, .103)}
SMCJ33A = ('SMCJ33A', 36.7, 40.6, 53.3, 28.1, .100)      # tried at 33.6 V to protect a 44 V drive
KEEP = {**bus.KEEP, 29.4: .65, 42.0: .5, 46.2: .45}       # ESTIMATE: share of ceramic capacitance left at voltage, between the values studies/regen uses
OHM, OLD_OHM = 1.0, 1.5                                    # chosen clamp resistor on each branch; the first version's
CLAMP = dict(clamp_r=OHM, clamp_delay=5e-6, clamp_at_branch=1)
CLAMP_ON = 3.                                              # V above a full battery: just over what hard braking gives with the battery still there
PER_DRIVE = 8                                              # diodes at each arm and leg drive (REGEN.md)
R_ON = {'c1': .0163, 'r4': .0036, 'r5': .0020, 'n1': .0037, 'x1': .0017}    # as sweep.py
SENSE = .0014
OVER = 1.055                                               # a drive's current limit against its bad-day peak: 60 A over 56.9 A (spec.py)
CHOSEN = {'heavy': ('M8325s', 14., 'x1', 60.), 'arm': ('be8108', 14., 'n1', 20.)}      # motor, ratio, drive, current limit
JOB = {'heavy': JOBS['leg'], 'arm': JOBS['arm']}


def brake(cls, m=None, n=None, i=None, w=None, board=None):
    """One braking joint, rotor side. Copper cold and magnets full strength: that returns the most. i: peak phase A. w: joint speed, rad/s."""
    name, n0, b0, i0 = CHOSEN[cls]; m = m or MOTORS[name]; n = n or n0; i = i0 if i is None else i; w = (JOB[cls]['w'] if w is None else w) * n
    return dict(kt=gf.torque(m, i) / i, r=m['r'] + R_ON[board or b0] + SENSE, l=(m['ld'] + m['lq']) / 2, i=i, w=w, j=JOB[cls]['jl'] / n**2 + m['j'] + FRAME['j1'], gear=n)


def returned(h, a): return 2 * max(0., bus.power(h, h['i'])) + 2 * max(0., bus.power(a, a['i']))


def model(v, h, a, **over):
    return bus.robot(v, share=KEEP[v], **{**dict(kth=h['kt'], rph=h['r'], lph=h['l'] * bus.OVERSHOOT**2, ih=h['i'], jh=h['j'], wh0=h['w'], kta=a['kt'], rpa=a['r'], lpa=a['l'], ia=a['i'], ja=a['j'], wa0=a['w']), **over})


def diodes(part, temp, worst=True, per_drive=PER_DRIVE):
    _, lo, hi, vc, ic, k = part; return dict(tvs_n=4. * per_drive, tvs_vbr=(hi if worst else lo) * (1 + k / 100 * (temp - 25)), tvs_rd=(vc - hi) / ic)


def clamp(v, ohm=OHM): return dict(CLAMP, clamp_r=ohm, clamp_on=v + CLAMP_ON, clamp_off=v + CLAMP_ON - 1)


def peak(v, h=None, a=None, **over):
    r = bus.run(model(v, h or brake('heavy'), a or brake('arm'), **over)); return max(r['branch_peak'], r['main_peak']), r


# ---- by hand
def ripple(v): return 1.5 if v <= 42. else 2.4 if v < 50 else 2.8      # how far a switching clamp runs past its threshold: wiring, 5 us delay, 1 V band. Read off supply.json's worst case, checked in tests
def hand_clamp(v, p, ohm=OHM):
    """The clamp holds its threshold while it can burn more than comes back. Otherwise the voltage climbs until V^2/R equals the returned watts."""
    return max(v + CLAMP_ON + ripple(v), sqrt(p * ohm))


def hand_diodes(v, p, temp=85., part=None):
    """Four branches push their watts into 128 diodes in parallel: V (V - Vbr) n / rd = P. Wiring between them adds up to about 0.4 V."""
    d = diodes(part or TVS[v], temp); b, r = d['tvs_vbr'], d['tvs_rd'] / d['tvs_n']; return (b + sqrt(b * b + 4 * p * r)) / 2 + .4


CASES = {'legs at the expected peak, 33.5 A': dict(h=dict(i=33.5)), 'legs at the bad-day peak, 56.9 A': dict(h=dict(i=56.9)), 'every drive at its limit': {}, 'same, arms at their speed limit, 7.5 rad/s': dict(a=dict(w=7.5)),
         'same, arms at 12 rad/s': dict(a=dict(w=12.)), 'legs and arms at 1.5 times job speed': dict(h=dict(w=18.), a=dict(w=7.5))}


def study():
    out = {}; h, a = brake('heavy'), brake('arm'); p = returned(h, a)
    for n in CELLS:
        v = round(4.2 * n, 1); part = TVS[v]; row = dict(cells=n, full_V=v, diode=part[0], nothing=peak(v)[0]); x, r = peak(v, **clamp(v)); row['clamp'] = x; row['clamp, J in one resistor'] = r['clamp_J'] / 4; row['clamp by hand'] = hand_clamp(v, p)
        row['clamp 1.5 ohm'] = peak(v, **clamp(v, OLD_OHM))[0]; row['diodes, 25 C'] = peak(v, **diodes(part, 25.))[0]; row['diodes, 85 C'] = peak(v, **diodes(part, 85.))[0]; row['diodes by hand'] = hand_diodes(v, p)
        row['diodes conduct from, coldest and lowest part'] = part[1]; row['room before the clamp acts when the battery is present'] = peak(v, t_open=1., tend=.06)[0]; out[str(n)] = row
    v, cases = 37.8, {}
    for name, k in CASES.items():
        h, a = brake('heavy', **k.get('h', {})), brake('arm', **k.get('a', {})); q = dict(returned_W_per_branch=returned(h, a))
        for ohm in (OLD_OHM, OHM, .8): x, r = peak(v, h, a, **clamp(v, ohm)); q[f'{ohm:g} ohm'] = x; q[f'{ohm:g} ohm, by hand'] = hand_clamp(v, q['returned_W_per_branch'], ohm); q[f'{ohm:g} ohm, J in one resistor'] = r['clamp_J'] / 4
        q['clamp dead, warm diodes'] = peak(v, h, a, **diodes(TVS[v], 85.))[0]; cases[name] = q
    drop = dict(na=0., jh=2 * 60 * 9.81 * .5 / 8 / brake('heavy')['w']**2, tend=.3)      # studies/regen's hard landing: 60 kg dropped 0.5 m, eight leg joints
    x, r = peak(v, **clamp(v), **drop); cases['hard landing, legs only'] = {'1 ohm': x, '1 ohm, J in one resistor': r['clamp_J'] / 4}
    old = {'first version, old motors, 1.5 ohm': (lambda r: max(r['branch_peak'], r['main_peak']))(bus.run(bus.robot(v, share=KEEP[v], **clamp(v, OLD_OHM))))}
    more = {f'{n} per drive, 85 C': peak(v, **diodes(TVS[v], 85., per_drive=n))[0] for n in (16, 24)}; small = {'diode': 'SMCJ33A', 'diodes, 85 C': peak(33.6, **diodes(SMCJ33A, 85.))[0]}
    return dict(label='our simulation; peak volts anywhere on the supply, 24 joints, battery opens while 8 leg and 8 arm joints brake at their drives\' limit at job speed', clamp_ohm=OHM, per_drive=PER_DRIVE, returned_W_per_branch=p, returned_W_one_leg=bus.power(brake('heavy'), 60.), old_model=old, rows=out, cases=cases, more_diodes=more, eight_cells_SMCJ33A=small)


if __name__ == '__main__':
    d = study(); rnd = lambda x: {k: rnd(v) for k, v in x.items()} if isinstance(x, dict) else round(x, 3) if isinstance(x, float) else x
    (HERE / 'supply.json').write_text(json.dumps(rnd(d), indent=1) + '\n'); print(json.dumps(rnd(d), indent=1))
