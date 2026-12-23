"""What each concept does to normal walking, on paper: one stride of one leg, no simulation. OUR ESTIMATE. SPDX-License-Identifier: MIT

Stride 0.6 s. First half: the leg carries the robot's 8 kg, fold 25 mm +-10. Second half: foot in the air, fold to 55 mm and back. The motor makes what the parts beside it do not; copper heat is 1.5 R i^2 at 60 C."""
import json
import numpy as np
from . import model as M
R = M.R25 * (1 + .00393 * 35); KF = M.KT * M.N / M.REACH; T = .6
MASS = {'planned brake': .52, 'two small brakes': .52, 'magnet brake': .35, 'second drive': .84, 'spring': .15, 'damper': .30, 'crush block': .03, 'rubber block': .10, 'TR76-46': .104, 'windings': .05, 'friction': .25}      # brakes and motor from the makers' sheets, the rest estimates
HOLD_W = {'planned brake': 6.7, 'two small brakes': 9.4, 'magnet brake': 12.}


LIFE_M = 10000.      # ACE HBD-15 to HBD-40 hydraulic dampers, issue 04.2018, p. 196-197: 'Lifetime: Approx. 10,000 m'


def stride(k=0., f0=0., c=0., u=0., extra_kg=0., n=6000):
    t = (np.arange(n) + .5) / n * T; w = 2 * np.pi / (T / 2); st = t < T / 2; a, b = .010, .015
    s = np.where(st, .025 + a * np.sin(w * t), .025 + b * (1 - np.cos(w * (t - T / 2)))); v = np.where(st, a * w * np.cos(w * t), b * w * np.sin(w * (t - T / 2))); acc = np.where(st, -a * w * w * np.sin(w * t), b * w * w * np.cos(w * (t - T / 2)))
    mr = (M.J_M + 1e-5) * (M.N / M.REACH)**2 + extra_kg; need = np.where(st, 8 * M.G - (8 + mr) * acc, -(.35 + mr) * acc)      # what must push the leg straight
    aid = f0 + k * s + c * np.where(v > 0, v, 0) + u * (v > 0); motor = need - aid; i = np.abs(motor) / KF; dt = T / n
    return dict(copper_W=float(1.5 * R * np.mean(i**2)), peak_A=float(i.max()), travel_m=float(np.abs(v).sum() * dt), part_W=float((np.where(v > 0, c * v * v + u * v, 0)).sum() * dt / T))


def table():
    S = M.SIZE; rows = {'nothing': {}, 'planned brake': dict(extra_kg=25.6e-6 * (M.N / M.REACH)**2), 'two small brakes': dict(extra_kg=2 * 6.13e-6 * (M.N / M.REACH)**2), 'magnet brake': dict(extra_kg=18e-6 * (M.N / M.REACH)**2), 'spring': dict(k=S['spring_k'], f0=S['spring_f']), 'damper': dict(c=S['damper']), 'friction': dict(u=S['prop']), 'light friction': dict(u=S['light']), 'windings': {}, 'crush block': {}, 'rubber block': {}, 'second drive': dict(extra_kg=M.J_M * (M.N / M.REACH)**2)}
    rows |= {'windings + spring + rubber block': rows['spring'], 'spring + damper + rubber block': rows['spring'] | rows['damper'], 'planned brake + rubber block': rows['planned brake'], 'windings + rubber block': {}, 'damper + rubber block': rows['damper'], 'full set': rows['planned brake']}
    parts = {'windings + spring + rubber block': ('windings', 'spring', 'rubber block'), 'spring + damper + rubber block': ('spring', 'damper', 'rubber block'), 'planned brake + rubber block': ('planned brake', 'rubber block'), 'windings + rubber block': ('windings', 'rubber block'), 'damper + rubber block': ('damper', 'rubber block'), 'full set': ('planned brake', 'windings', 'TR76-46')}
    out = {}
    for name, kw in rows.items():
        r = stride(**kw)
        if name == 'second drive': r['copper_W'] /= 2; r['peak_A'] /= 2      # two motors share the current: half the heat in all
        ps = parts.get(name, ('friction' if name == 'light friction' else name,)); r['hold_W'] = sum(HOLD_W.get(x, 0.) for x in ps); r['kg'] = sum(MASS.get(x, 0.) for x in ps); r['total_W'] = r['copper_W'] + r['part_W'] + r['hold_W']
        if 'c' in kw: r['damper_life_h'] = LIFE_M / r['travel_m'] * T / 3600
        out[name] = {k: round(v, 3) for k, v in r.items()}
    return out


if __name__ == '__main__':
    t = table(); (M.HERE / 'results/cost.json').write_text(json.dumps(t, indent=1))
    for k, v in t.items(): print(f'{k:18s}', v)
