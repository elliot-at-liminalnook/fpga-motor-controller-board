"""Run the joint tests. SPDX-License-Identifier: MIT
    bin/light python3 -B -m studies.fastloop.study grid dd_light          # one joint, about 100 s; writes parts/grid_dd_light.json
    bin/light python3 -B -m studies.fastloop.study stiff dd_light "VESC 6, tuned" | imposed | units dd_light 0 | strong dd_light 6 | sweep dd_light 0 | vary dd_light 0 | noise dd_light
    bin/light python3 -B -m studies.fastloop.study join                   # collect parts into results.json
Vendor code executed (moteus, VESC) or project code (Revision E) on OUR simulated motor and joint."""
import json
import math
import sys
import numpy as np
from bench import bm
from studies.fastloop import model as m

PARTS = m.O / 'parts'
PARTS_OF = ('grid', 'stiff', 'imposed', 'units', 'strong', 'sweep', 'vary', 'noise')
MAIN = ('Rev E 60 kHz fast', 'Rev E 60 kHz delayed', 'Rev E revised 20 kHz', 'moteus n1 20 kHz, as calibrated', 'moteus n1 30 kHz', 'moteus n1 60 kHz, fast settings', 'VESC 6, tuned')


def save(name, rows):
    PARTS.mkdir(parents=True, exist_ok=True)
    clean = lambda v: None if isinstance(v, float) and not math.isfinite(v) else round(v, 5) if isinstance(v, float) else v
    (PARTS / f'{name}.json').write_text(json.dumps([{k: clean(v) for k, v in r.items()} for r in rows], default=float))
    print(name, len(rows), flush=True)


def amps(jn, test):
    j = m.joint(jn)
    return j['F'] * j['arm'] / j['N'] / j['M']['kt_nm_a'] * (2 if test.startswith('press') else 1.3 if test in ('shake', 'shake_hard') else 1)


def grid(jn, tests=None, drives=None):
    rows = []
    for test in tests or [t for t in m.TESTS if t not in ('shake_big', 'shake_strong')]:
        law, kw = m.TESTS[test](jn)
        ref = m.run(m.case(jn, 'ideal', law, **kw))
        for d in drives or list(m.DRIVES)[1:]:
            if ' c1 ' in d and amps(jn, test) > 19:
                rows.append(dict(joint=jn, test=test, drive=d, ok=False, why='needs more than the board\'s 20 A'))
                continue
            rows.append(dict(joint=jn, test=test, drive=d, **m.score(test, jn, m.run(m.case(jn, d, law, **kw)), ref), amps=amps(jn, test), **{k: v for k, v in m.contact(jn, kw['wall']).items() if k.startswith('f_')}))
    return rows


LADDER = tuple(round(40 * 1.06**k, 1) for k in range(42))        # 6 % steps, 40 to 436 Hz


def stiff(jn, drive, freqs=LADDER):
    """Highest joint natural frequency a virtual spring reaches (damping 0.7 asked) without humming after a small knock."""
    j, good, last = m.joint(jn), 0, {}
    for f in freqs:
        K = j['J'] * (m.TAU * f)**2
        n2 = j['N']**2
        top = .97 * j['M']['i_max_a'] * j['M']['kt_nm_a'] * j['N'] * (1 / 3 if ' c1 ' in drive and j['M']['i_max_a'] > 20 else 1)
        c = m.case(jn, drive, dict(kp=K / n2, kd=1.4 * math.sqrt(K * j['J']) / n2, fv=max(400, min(3000, 5 * f))), duration=.25,
                   more={'faults': [{'t': .05, 'until': .06, 'type': 'ext_torque', 'value': .1 * top}]})
        r = m.run(c)
        if r['err'] or r['off'] is not None:
            break
        k = r['t'] > .2
        hum = 100 * float(np.std(r['T'][k])) * j['N'] / top
        knock = float(np.abs(r['q'][(r['t'] > .05) & (r['t'] < .1)] - r['q'][2900]).max()) * 1e3
        if hum > 5:
            break
        good, last = f, dict(hum_pct=hum, knock_mrad=knock, stiffness_nm_rad=K)
    return dict(joint=jn, drive=drive, best_hz=good, **last)


def imposed():
    """Revision E's 417 Hz test on the shared bench: speed forced to 0.1 v (1 + 0.5 sin). Adds what the shaker must supply."""
    rows = []
    for motor, v, iq in (('M83', 144., 15.), ('H-low', 144., 15.), ('mj5208', 450., 8.), ('P', 60., 1.)):
        for d in list(m.DRIVES)[1:]:
            lib, more = m.DRIVES[d]
            lib = ('fl_reve_small' if motor == 'P' else 'fl_reve') if lib == 'reve' else {'n1': 'moteus/libmoteus_n1', 'c1': 'moteus/libmoteus', 'x1': 'moteus/libmoteus_x1', 'vesc': 'vesc/libvesc'}[lib]
            so = str(bm.TOP / 'build' / (lib if '/' in lib else 'fastloop/' + lib)) + '.so'
            M = bm.MOTORS[motor]
            codes = m.NOISE.get('x1' if ' x1 ' in d else 'n1' if ' n1 ' in d else '', .6)
            c = bm.case(so, motor, speed=.1 * v, duration=.15, more=bm.merge(bm.merge({'mech': {'speed_amp': .05 * v, 'speed_hz': 417}, 'sense': {'noise_codes': codes, 'bandwidth_hz': 1.06e6}, 'config': {'i_max_a': min(M['i_max_a'], 20 if ' c1 ' in d else 60)}, 'commands': [{'t': .05 if 'VESC' in d else 0, 'mode': 'current', 'iq_a': iq}]}, more), {'host_hz': 1000}))
            r = bm.run(c, trace=True)
            if not r.ok:
                rows.append(dict(motor=motor, drive=d, ok=False, why=r.err or 'refused'))
                continue
            T = iq * M['kt_nm_a']
            k = r.tr['t'] > .1
            e = r.tr['torque'][k] - T
            w = m.TAU * 417
            rows.append(dict(motor=motor, drive=d, ok=r['tele_fault'] == 0, torque_nm=T, rms_pct=100 * float(np.sqrt(np.mean(e**2))) / T, max_pct=100 * float(np.abs(e).max()) / T, rms_nm=float(np.sqrt(np.mean(e**2))),
                             shaker_rms_nm=M['rotor_j'] * .05 * v * w / math.sqrt(2), motor_limit_nm=M['i_max_a'] * M['kt_nm_a'], error_over_shaker_pct=100 * float(np.sqrt(np.mean(e**2))) / (M['rotor_j'] * .05 * v * w / math.sqrt(2))))
    return rows


def on_joint(dev):
    """A unit's random shaft start angle must not move it relative to the wall, which sits at a fixed angle. The first run of
    `units` left it in: joints began inside the wall (1,547 N at t = 0) or never reached it, for every drive alike. All 504
    rows were discarded. The random magnet and encoder angles stay."""
    return bm.merge(dev, {'motor': {'theta0_rad': 0.}})


def with_unit(kw, d, jn, i):
    lib = m.DRIVES[d][0]
    dev = on_joint(bm.device('confirmation', i, {'reve': 100., 'n1': 165., 'vesc': 165.}[lib] if m.joint(jn)['motor'] != 'P' or lib != 'reve' else 10.))
    return {**kw, 'more': bm.merge(kw.get('more') or {}, dev)}


def strong(jn, i):
    """The strong shake on the hard wall, on units nobody had looked at (6 to 11). The reviewer had used 0 to 5."""
    law, kw = m.TESTS['shake_strong'](jn)
    ref = m.run(m.case(jn, 'ideal', law, **kw))
    return [dict(joint=jn, test='shake_strong', drive=d, unit=i, **m.score('shake_strong', jn, m.run(m.case(jn, d, law, **with_unit(kw, d, jn, i))), ref)) for d in MAIN]


SHARES = (.3, .6, 1.2, 1.8, 2.4, 3., 3.6, 4.2, 4.8, 5.4, 6., 7.)


def sweep(jn, part):
    """How hard must the 417 Hz shake be, on the hard wall, before a verdict changes? Direct joints also get Revision E's own size."""
    rows = []
    for share in (SHARES + (() if m.joint(jn)['g'] else (m.own_shake(jn),)))[part::3]:
        law, kw = m.shake(jn, 'hard', share=share)
        ref = m.run(m.case(jn, 'ideal', law, **kw))
        rows += [dict(joint=jn, drive=d, share=share, shake_nm=share * m.joint(jn)['F'] * m.joint(jn)['arm'], **m.score('shake_strong', jn, m.run(m.case(jn, d, law, **kw)), ref)) for d in MAIN]
    return rows


def vary(jn, part):
    """Is the verdict change special to one frequency, wall, press force or rotor? One thing at a time around `shake_strong`."""
    rows, old, rotor = [], m.JOINTS[jn], m.joint(jn)['M']['rotor_j']
    cases = [('as is', 1, {}), *((f'{h} Hz', h, {}) for h in (105, 242, 663, 1000)), *((f'wall {k // 1000} kN/m', 1, dict(wall=float(k))) for k in (25000, 50000, 100000, 1000000)),
             ('wall damping x5', 1, dict(wall_c=90.)), ('press x3, same shake', 3, {}), ('press x5, same shake', 5, {}), ('rotor x1.5', 1.5, {}), ('rotor x0.67', .67, {})]
    for name, v, kw2 in cases[part::4]:
        hz, share = (v, m.STRONG) if name.endswith('Hz') else (417., m.STRONG)
        if name.startswith('press'):
            m.JOINTS[jn], share = (*old[:4], old[4] * v, old[5]), m.STRONG / v
        if name.startswith('rotor'):
            m.ROTOR[jn] = rotor * v
        law, kw = m.shake(jn, 'hard', share=share, hz=float(hz))
        kw.update(kw2)
        if 'wall' in kw2:                        # keep the damper right for the wall in use
            law['kd'] *= math.sqrt(kw2['wall'] / 250000.)
        ref = m.run(m.case(jn, 'ideal', law, **kw))
        rows += [dict(joint=jn, change=name, drive=d, **m.score('shake_strong', jn, m.run(m.case(jn, d, law, **kw)), ref)) for d in MAIN if d != 'moteus n1 30 kHz']
        m.JOINTS[jn] = old
        m.ROTOR.pop(jn, None)
    return rows


def noise(jn):
    """The n1 rows at the old assumption, the maker's usual channel and its worst channel."""
    rows = []
    for test in ('press', 'press_hard', 'touch', 'hit', 'shake', 'shake_hard', 'shake_strong'):
        law, kw = m.TESTS[test](jn)
        ref = m.run(m.case(jn, 'ideal', law, **kw))
        for d in ('moteus n1 60 kHz, fast settings', 'moteus n1 20 kHz, as calibrated'):
            for codes in (.6, 2.06, 4.7):
                rows.append(dict(joint=jn, test=test, drive=d, codes=codes, **m.score(test, jn, m.run(m.case(jn, d, law, noise=codes, **kw)), ref)))
    return rows


def units(jn, i):
    """Hard press, hit and touch on one imperfect confirmation unit, its own errors included for every drive."""
    rows = []
    for test in ('press_hard', 'hit', 'touch'):
        law, kw = m.TESTS[test](jn)
        ref = m.run(m.case(jn, 'ideal', law, **kw))
        for d in MAIN:
            rows.append(dict(joint=jn, test=test, drive=d, unit=i, **m.score(test, jn, m.run(m.case(jn, d, law, **with_unit(kw, d, jn, i))), ref)))
    return rows


def join():
    out = dict(label='vendor or project control code executed on our simulated motor, board and joint', command='bin/light python3 -B -m studies.fastloop.study <part>, then join', joints={k: dict(zip(('motor', 'gear', 'link_j', 'lever_m', 'press_n', 'note'), v)) for k, v in m.JOINTS.items()}, walls_n_m=m.WALLS, noise_codes=m.NOISE)
    for part in PARTS_OF:
        out[part] = [r for p in sorted(PARTS.glob(part + '*.json')) for r in json.loads(p.read_text())]
    text = json.dumps(out, separators=(',', ':')).replace('},{', '},\n{')
    (m.O.parents[1] / 'studies/fastloop/results.json').write_text(text + '\n')
    print({k: len(out[k]) for k in PARTS_OF})


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'grid':
        save('grid_' + '_'.join(a[1:]), grid(a[1], a[2:] or None))
    elif a[0] == 'stiff':
        save(f'stiff_{a[1]}_{MAIN.index(a[2])}', [stiff(a[1], a[2])])
    elif a[0] == 'units':
        save(f'units_{a[1]}_{a[2]}', units(a[1], int(a[2])))
    elif a[0] in ('strong', 'sweep', 'vary'):
        save(f'{a[0]}_{a[1]}_{a[2]}', globals()[a[0]](a[1], int(a[2])))
    elif a[0] == 'noise':
        save(f'noise_{a[1]}', noise(a[1]))
    elif a[0] == 'imposed':
        save('imposed', imposed())
    else:
        join()
