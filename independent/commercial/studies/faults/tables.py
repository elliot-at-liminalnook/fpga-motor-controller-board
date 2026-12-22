"""The tables of PROTECTION.md, made from the result files. SPDX-License-Identifier: MIT

    python3 -B -m studies.faults.tables        prints them; tests/test_faults_report.py checks that the document contains each line
"""
import json
from pathlib import Path
F = Path(__file__).resolve().parent; D = 57.29578; JO = ('finger', 'arm', 'heavy'); REST = {'finger': 'pressing', 'arm': 'holding', 'heavy': 'holding'}; DOWN = {'finger': 'opening', 'arm': 'lowering', 'heavy': 'lowering'}; UP = {'finger': 'closing', 'arm': 'raising', 'heavy': 'raising'}
load = lambda n: json.loads((F / f'{n}.json').read_text())
deg = lambda x: 'over 90°' if D * x > 90 else f'{D * x:.0f}°' if D * x > 29.5 else f'{D * x:.1f}°'
line = lambda *c: '| ' + ' | '.join(c) + ' |'


def matrix():
    """Worst travel outside the normal range, over all motions and rotor angles."""
    m = load('matrix')['rows']; out = []
    for name, key in (('Processor frozen, last output kept', 'processor frozen, last output kept'), ('Encoder slipped half an electrical turn', 'encoder slipped, 180 deg electrical'), ('Encoder frozen', 'encoder frozen at a valid value'),
                      ('Encoder dead, drive told', 'encoder dead, flagged'), ('One current sensor dead', 'current sensor stuck at zero'), ('One motor wire open', 'motor phase open'), ('Host silent', 'host silent')):
        cell = lambda who, j: deg(max(v['out_rad'] for k, v in m.items() if k.startswith(f'{j} | {who} | ') and k.endswith(f'| {key}')))
        out.append(line(name, *(cell(w, j) for w in ('moteus stock', 'moteus set up') for j in JO)))
    return out


FAULT = (('Encoder slipped', 'encoder slipped half a turn'), ('Encoder reads all ones', 'encoder reads all ones'), ('Encoder frozen', 'encoder frozen'), ('Encoder dead, drive told', 'encoder dead, flagged'), ('Processor frozen', 'frozen processor'),
         ('Output stuck at full voltage, either way', 'stuck at full voltage'), ('One motor wire open', 'phase open'), ('One current sensor dead', 'current sensor stuck'), ('Host silent', 'host silent'))


def stack():
    """Everything fitted: outside the range at rest, then outside the range / whole travel after the fault while lowering."""
    s = load('defend')['stack']; out = []
    get = lambda j, w, n, k: max(s[f'{j} | {w} | {x}'][k] for x in ([n, n + ', reversed'] if n == 'stuck at full voltage' else [n]))
    for name, n in FAULT: out.append(line(name, *(deg(get(j, REST[j], n, 'out_rad')) for j in JO), *(f"{deg(get(j, DOWN[j], n, 'out_rad'))} / {deg(get(j, DOWN[j], n, 'travel_rad'))}" for j in JO)))
    return out


def alone():
    a = load('defend')['alone']; out = []
    for name, p in (('Gates off in 20 µs', 'gates off in 20 us'), ('Torque-off input, 5 ms', 'torque-off input, 5 ms'), ('Torque-off input, 10 ms', 'torque-off input, 10 ms'), ('Torque-off input, 50 ms', 'torque-off input, 50 ms'),
                    ('Electronic supply switch, 1 µs', 'electronic supply switch, 1 us'), ('Contactor, 10 ms', 'contactor, 10 ms')):
        out.append(line(name, *(deg(a[f'{j} | {w[j]} | encoder slipped half a turn | {p}']['out_rad']) for w in (REST, DOWN) for j in JO)))
    return out


def order():
    o = load('defend')['order']; out = []
    for name, k in (('Reset, then supply 3 ms later', 'reset first, supply 3 ms later'), ('Both together', 'both together'), ('Supply, then reset 3 ms later', 'supply first, reset 3 ms later'), ('Brake, then reset at 20 ms, then supply', 'brake first, then reset, then supply')):
        g = lambda f, c='no clamp': o[f'heavy | {k} | {f} | {c}']; stuck = 'stuck at full voltage'
        out.append(line(name, f"{g(stuck)['vbus_max']:.0f} V", f"{g(stuck, 'clamp')['vbus_max']:.0f} V", deg(g('frozen processor')['out_rad']), deg(g('encoder slipped half a turn')['out_rad']), 'No' if g(stuck)['hot_s'] is None else f"**Yes, at {1e3 * g(stuck)['hot_s']:.0f} ms**"))
    return out


def deadline():
    r = load('limits'); out = []
    for n in (2, 5, 15): out.append(line(f'{n}°', *(f"{1e3 * min(x for x in r[j]['steering_runaway_s'][f'{n} deg'].values() if x is not None):.1f} ms" for j in JO)))
    return out


def runaway():
    s = load('defend')['steer']; out = []
    for name, k in (('Supervisor supply-current rule only', 'no trip'), ("Plus maker's trip level", 'maker trip level'), ('Plus lowered trip level', 'lowered trip level')):
        c = []
        for j in JO:
            x = [D * max(s[f'{j} | {w} | {q}']['out_rad'] for w in (('up',) if j == 'finger' else ('up', 'down'))) for q in ([k] if k == 'no trip' else [f'{k}, lowest', f'{k}, highest'])]; lo, hi = min(x), max(x); c.append(f'{hi:.1f}°' if hi - lo < .05 else f'{lo:.1f}–{hi:.1f}°')
        out.append(line(name, *c))
    return out


def bus():
    b = load('defend')['bus']; out = []
    for name, w in (('moteus set up', 'moteus set up'), ('moteus as shipped', 'moteus stock'), ('VESC set up', 'VESC set up'), ('ODrive 0.5.6 set up', 'ODrive 0.5.6 set up')):
        g = lambda c, k='no clamp': b[f'heavy | {w} | {c} uF | {k}']; say = lambda x: f"{x['vbus_max']:.0f} V, " + ('keeps control' if x['still_controlled'] and not x['code'] else 'trips')
        out.append(line(name, say(g(1200)), say(g(100)), f"{max(g(c, 'clamp in 5 us')['vbus_max'] for c in (100, 1200)):.0f} V"))
    return out


def false():
    n = load('nuisance'); out = []
    for name, k in (('Confirmation, 16 new units, rated load', 'confirmation'), ('1.25 times rated load, 8 units', 'heavier'), ('Pushes at half of peak torque, 8 units', 'harder')):
        out.append(line(name, *(f"{sum(bool(r.get('trip') or r.get('drive_fault')) for r in n[f'{j} {k}']['rows'])} of {n[f'{j} {k}']['runs']}" for j in JO)))
    return out


ALL = dict(matrix=matrix, stack=stack, alone=alone, order=order, deadline=deadline, runaway=runaway, bus=bus, false=false)
if __name__ == '__main__':
    for k, f in ALL.items(): print(k, *f(), sep='\n')
