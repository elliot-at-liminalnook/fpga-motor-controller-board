"""Defences against the faults that matter, cheapest first. SPDX-License-Identifier: MIT

    RTIMEOUT=600 bin/light python3 -B -m studies.faults.defend PART JOINT      -> defend.json      (run.sh runs every piece)
    PART: stack, units, quiet, order, alone, react, steer, sink, ones, cut, bus. `needed` takes no joint and reads react.

OUR SIMULATION; vendor control code executed inside moteus rows. The supervisor (sup.c) has its own output encoder, supply current and bus
voltage, overhears position commands 1 ms late, and polls the drive 1000 times a second for its fault code and a control counter (tap.c). It
never sees the fault or anything true about the motor.
"""
import json, math, os, shutil, subprocess as sp, sys, tempfile, time
from pathlib import Path
import numpy as np
from bench import bm
from studies.faults import joints as jt, limits, matrix as mx
HERE = Path(__file__).resolve().parent; BUILD = bm.TOP / 'build' / 'faults'
RULES = ('position', 'too fast for the command', 'overspeed', 'no reply', 'bus voltage', 'supply current', 'encoder', 'drive reports a fault')
# limit, hold time. Position (rad) and speed above the commanded speed (rad/s) were chosen on development units (nuisance.py).
WINDOW = {'finger': (.18, 4.2), 'arm': (.10, 1.9), 'heavy': (.13, 1.9)}
OVERSPEED = {'finger': 5., 'arm': 6.25, 'heavy': 15.}      # rad/s: 1.25 x top speed; the finger, which contact can push faster, 2.5 x
AMPS = {'finger': 3., 'arm': 18., 'heavy': 45.}            # A for 2 ms: 2.7 to 4.6 times what peak force at top speed needs (limits.py). OUR CHOICE
SILENT = 8e-3       # s without a reply that shows a new control count. Replies are 1 ms apart; one reset neighbour may block the bus 1.2 to 4 ms (RESETSTOP.md)
LINK = dict(delay=1e-3, loss=0., block=(-1., 0.), seed=1)       # OUR CHOICE: a reply is 1 ms old when it is read
# action delays from the decision: gates off, supply cut, brake. None = path not fitted.
# Reset pin or enable line about 20 us (RESETSTOP.md, estimate). STO: published 4.8 to 50 ms (docs MARKET.md).
# eFuse 1 us, contactor 10 ms, brake 20 ms (architecture/supervisor.py FACTS).
BRAKE_S = 20e-3; GATE_S = 20e-6
PATHS = {'gates off in 20 us': (GATE_S, None), 'torque-off input, 5 ms': (5e-3, None), 'torque-off input, 10 ms': (10e-3, None), 'torque-off input, 50 ms': (50e-3, None),
         'electronic supply switch, 1 us': (None, 1e-6), 'contactor, 10 ms': (None, 10e-3)}
# One stop procedure for this study and RESETSTOP.md: order the brake, reset, cut the supply 3 ms after the reset. A drive that is silent or says it
# has stopped is reset only once the brake grips.
QUICK = (GATE_S, 3e-3, BRAKE_S); HELD = (BRAKE_S, BRAKE_S + 3e-3, BRAKE_S)


def clamp(J): return {'bus': {'clamp': {'on_v': J['vbus'] + 4, 'off_v': J['vbus'] + 2, 'r_ohm': 1.5, 'delay_s': 5e-6}}}


def library(name='sup'):
    BUILD.mkdir(parents=True, exist_ok=True); so = BUILD / f'{name}.so'; src = HERE / f'{name}.c'
    if not so.exists() or so.stat().st_mtime < max(src.stat().st_mtime, (HERE / 'link.h').stat().st_mtime):
        t = BUILD / f'{name}{os.getpid()}.tmp'; sp.run(['gcc', '-shared', '-fPIC', '-O2', '-Wall', '-Werror', f'-I{bm.HERE}', str(src), '-o', str(t), '-lm'], check=True); t.rename(so)
    return so


def tap(case, folder, k, wild=(-1., 1.), trip=-1.):
    """Put tap.c between the bench and the drive's adapter. wild: (time, direction) of a planted program that ignores the current limit."""
    so = Path(folder) / f't{k}.so'; shutil.copy(library('tap'), so); Path(f'{so}.txt').write_text(f"{case['adapter']} {wild[0]:.9g} {wild[1]} {trip:.9g}\n"); return {'adapter': str(so)}


def supervisor(J, folder, k, moving, press, quick, held=None, *, sign=1., window=None, rate=1000., silent=None, amps=None, off=(), sensor=None, link=None):
    """Case fragment for one supervised run. Each run gets its own copy of the library beside its settings file. link None: no messages; the
    supervisor then gets the bench's ideal heartbeat, counted in the drive and delivered at once."""
    so = Path(folder) / f's{k}.so'; shutil.copy(library(), so); w = window or WINDOW[J['name']]
    lim = [(w[0], 1e-3), (w[1], 2e-3), (OVERSPEED[J['name']], 1e-3), (silent or (SILENT if link else 3e-3), 0.), (J['vbus'] + 6., 0.), (amps or AMPS[J['name']], 2e-3), (.5, 5e-3), (.5, 0.)]
    lim = [(1e9, 0.) if RULES[i] in off else x for i, x in enumerate(lim)]
    n = 2000; rows = []
    for i in range(n):
        p, v = jt.reference(J, i * 1e-3, moving, sign)
        rows.append(f"{(.25 / J['k_out'] if press else p):.9g} {v:.9g}")
    act = lambda q: ' '.join(str(-1 if x is None else x) for x in q); m = {**LINK, **(link or {})}
    Path(f'{so}.txt').write_text('\n'.join([*(f'{a:.9g} {b:.9g}' for a, b in lim), act(quick), act(held or quick), f"{int(link is not None)} {m['delay']} {m['loss']} {m['block'][0]} {m['block'][1]} {m['seed']}", str(n), *rows]) + '\n')
    return {'supervisor': {'rate_hz': rate, 'speed_window_s': 5e-3, 'so': str(so), 'encoder': {'cpr': 16384, 'side': 'output', 'noise_rad': 1e-4, **(sensor or {})},
                           'vbus': {'gain_err': .01, 'lsb_v': .05}, 'supply': {'gain_err': .02, 'lsb_a': .05}}}


def log(folder, k):
    """Time and reason of the first decision."""
    p = Path(folder) / f's{k}.so.log'
    if not p.exists(): return None, None
    a, i, b, j, *_ = p.read_text().split(); got = [(float(x), RULES[int(y)]) for x, y in ((a, i), (b, j)) if float(x) >= 0]
    return min(got) if got else (None, None)


def margins(folder, k):
    """Largest value of each rule's signal before any decision, polls in a row with bit-identical currents, and lost replies."""
    x = Path(folder, f's{k}.so.log').read_text().split(); return dict(zip(RULES, map(float, x[6:]))), int(x[4]), int(x[5])


def braked(J):
    return {'mech': {'brake': {'torque_nm': limits.BRAKE[J['name']], 'side': 'output'}}} if J['load'] else {}


NOWALL = {'mech': {'load': {'wall': {'pos_rad': 1e6}}}}      # finger in free air
ONES = {'encoder': {'drop_word': 'ones', 'drop_silent': 1}}
FAULTS = {'frozen processor': ({'type': 'hang'}, {}), 'stuck at full voltage': ({'type': 'hang_full', 'value': 1}, {}), 'stuck at full voltage, reversed': ({'type': 'hang_full', 'value': -1}, {}),
          'encoder frozen': ({'type': 'enc_freeze'}, {}), 'encoder slipped half a turn': ({'type': 'enc_jump', 'value': None}, {}), 'encoder dead, flagged': ({'type': 'enc_drop'}, {}),
          'encoder reads all ones': ({'type': 'enc_drop'}, ONES), 'current sensor stuck': ({'type': 'adc_zero', 'ch': 0}, {}), 'phase open': ({'type': 'open_phase', 'ch': 0}, {}), 'host silent': ({'type': 'host_loss'}, {})}
SLIP = 'encoder slipped half a turn'
WHEN = {'raising': (.25, .5, .75), 'closing': (.25, .5, .75), 'lowering': (.4, .5, .6, .7, .8, .9), 'opening': (.4, .6, .8)}


def layered(joint, who, where, name, quick, held=None, *, angles=4, extra=None, link=LINK, trip_a=None, wild=0., after=None, unit=None, sensor=None, **sup):
    """One fault at every place in `where` (keyword sets for matrix.build) with one supervisor path. quick None: no supervisor.
    wild +1/-1: instead of `name`, a program that keeps steering at full voltage, in that direction. trip_a: the drive's own current trip."""
    J = jt.JOINTS[joint]; f, ex = FAULTS[name] if name else ({'type': 'host_loss'}, {}); f = dict(f)
    if f.get('value', 0) is None: f['value'] = math.pi / J['pp']
    m = bm.merge(bm.merge(braked(J), extra or {}), unit or {}); library(); library('tap'); jobs = []; at = []
    with tempfile.TemporaryDirectory(dir=BUILD) as d:
        for s in where:
            for c, b, t in mx.build(joint, who, fault=f, extra=ex, more=m, angles=angles if s['moving'] else 1, after=after, **s):
                k = len(jobs); press = joint == 'finger' and not s['moving']; at.append(s)
                if wild: c['faults'] = c['faults'][1:]; c['faults'].insert(0, {'t': t, 'type': 'ext_torque', 'value': 0.})       # marks the instant
                if link or wild or trip_a: c = bm.merge(c, tap(c, d, k, (t if wild else -1., wild or 1.)))
                if quick is not None: c = bm.merge(c, supervisor(J, d, k, s['moving'], press, quick, held, sign=s.get('sign', 1.), link=link, sensor=sensor, **sup))
                jobs.append((c, b, t))
        when = {}
        if trip_a:      # the drive's trip: find the instant any phase passes the level, then run again with the gates off 6 us after that control step
            for k, ((c, b, t), r) in enumerate(zip(jobs, jt.run_many([c for c, _, _ in jobs], trace=True))):
                hit = np.nonzero((r.tr['t'] >= t - 1e-9) & (r.tr['i_peak'] >= trip_a))[0]
                if len(hit):
                    x = when[k] = float(r.tr['t'][hit[0]] + 1 / r['control_hz'] + 6e-6); tap(dict(adapter=b['adapter']), d, k, (t if wild else -1., wild or 1.), x)
                    jobs[k] = (bm.merge(c, {'faults': [*c['faults'], {'t': x, 'type': 'ext_off'}]}), b, t)
            for q in Path(d).glob('s*.so.log'): q.unlink()
        rows = mx.run_set(jobs, J)
        for k, r in enumerate(rows):
            t, why = log(d, k) if quick is not None else (None, None)
            r['trip_s'] = None if t is None else t - r.get('at', jobs[k][2]); r['why'] = why; r['where'] = at[k]; r['own_trip_s'] = when[k] - jobs[k][2] if k in when else None
    if any('error' in r for r in rows): raise RuntimeError([r for r in rows if 'error' in r][0]['error'])
    rows = [r for r in rows if r['injected']]; w = mx.worst(rows, J['load']); w['runs'] = len(rows)
    got = [r['trip_s'] for r in rows if r['trip_s'] is not None]
    w.update(tripped=len(got), trip_s=max(got, default=None), trip_first_s=min(got, default=None), early=sum(x < 0 for x in got), why=sorted({r['why'] for r in rows if r['why']}), own_trips=len(when),
             own_trip_s=max((r['own_trip_s'] for r in rows if r['own_trip_s'] is not None), default=None),
             noticed=sum(bool(r['code']) for r in rows), still_moving=max(r['end_speed'] for r in rows))
    return w


def table(joint, part, cells):
    """cells: {key: (way, fractions, kwargs for layered)}"""
    return {f'{joint} | {k}': layered(joint, where=[x for w in ways for x in jt.spots(joint, w, WHEN.get(w, ()))], **kw) for k, (ways, kw) in cells.items()}


def stack(joint):
    """Everything together: moteus set up, supervisor with messages, one stop procedure, brake on loaded joints. Rail voltage is in `order`:
    the clamp needs 1 us steps, which are slow, and it does not change the travel."""
    J = jt.JOINTS[joint]; q, h = (QUICK, HELD) if J['load'] else ((GATE_S, 3e-3, None), None)
    return table(joint, 'stack', {f'{w} | {n}': ((w,), dict(who='moteus set up', name=n, quick=q, held=h, after=.8)) for w in jt.ways(joint) for n in FAULTS})


def quiet(joint):
    """The same without messages from the drive: only the output sensor, the supply readings and an ideal heartbeat."""
    J = jt.JOINTS[joint]; q, h = (QUICK, HELD) if J['load'] else ((GATE_S, 3e-3, None), None)
    return table(joint, 'quiet', {f'{w} | {n}': ((w,), dict(who='moteus set up', name=n, quick=q, held=h, link=None, after=.8))
                                  for w in jt.ways(joint) for n in (SLIP, 'encoder frozen', 'encoder dead, flagged', 'encoder reads all ones')})


ORDERS = {'reset first, supply 3 ms later': (GATE_S, 3e-3, BRAKE_S), 'both together': (GATE_S, GATE_S, BRAKE_S), 'supply first, reset 3 ms later': (3e-3, 1e-6, BRAKE_S), 'brake first, then reset, then supply': HELD}


def order(joint):
    """Which goes first? Travel and rail voltage together. Capacitors as in RESETSTOP.md: 40% of the ceramic ones on the board."""
    from studies.resetstop import motor
    J = jt.JOINTS[joint]; out = {}; c = motor.CAP[joint] * motor.KEEP; places = [dict(moving=False, hold=.3), dict(moving=True, sign=-1., frac=.5), dict(moving=True, sign=-1., frac=.7)]
    for o, q in ORDERS.items():
        for n in ('frozen processor', 'stuck at full voltage', SLIP):
            for cl in (0, 1):
                w = layered(joint, 'moteus set up', places, n, q, extra=bm.merge(clamp(J) if cl else {}, {'bus': {'local_c_f': c}}))
                out[f"{joint} | {o} | {n} | {'clamp' if cl else 'no clamp'}"] = w
    return out


def alone(joint):
    """The drive notices nothing (moteus as shipped, encoder slipped). Only the supervisor's own output sensor can catch it."""
    b = BRAKE_S if jt.JOINTS[joint]['load'] else None
    return table(joint, 'alone', {f'{w} | {SLIP} | {p}': ((w,), dict(who='moteus stock', name=SLIP, quick=(*v, b), link=None)) for w in jt.ways(joint) for p, v in PATHS.items()})


LATE = (0., 3e-4, 1e-3, 2e-3, 3e-3, 5e-3, 7e-3, 1e-2, 1.5e-2, 2e-2, 3e-2, 5e-2)


def react(joint):
    """How late may torque go? Gates forced off at a chosen delay after the fault, brake 20 ms later. Raising is left out: the joint stops inside
    the range it was going to cover anyway, so the measure says nothing there."""
    J = jt.JOINTS[joint]; out = {}; w0, _, w2 = jt.ways(joint)
    for name in (SLIP, 'stuck at full voltage'):
        f, _ = FAULTS[name]; f = dict(f)
        if f.get('value', 0) is None: f['value'] = math.pi / J['pp']
        for label, places in ((w0, jt.spots(joint, w0, ())), *((f'{w2} at {x:.0%}', [dict(moving=True, sign=-1., frac=x)]) for x in (.6, .8))):
            jobs = []; idx = []
            for d in LATE:
                for s in places:
                    for c, b, tf in mx.build(joint, 'moteus stock', fault=f, extra={}, more=braked(J), angles=4 if s['moving'] else 1, **s):
                        a = {k: c['faults'][0][k] for k in ('t', 'at_elec_rad') if k in c['faults'][0]}
                        x = [{**a, 'type': 'ext_off', 'delay_s': d}] + ([{**a, 'type': 'ext_brake', 'delay_s': d + BRAKE_S}] if J['load'] else [])
                        jobs.append((bm.merge(c, {'faults': [*c['faults'], *x]}), b, tf)); idx.append(d)
            rows = mx.run_set(jobs, J)
            out[f'{joint} | {label} | {name}'] = [dict(delay_s=d, **mx.worst([r for r, i in zip(rows, idx) if i == d], J['load'])) for d in LATE]
    return out


def steer(joint):
    """A wrong program that keeps steering correctly with no current limit. Planted in tap.c. Holding still, both directions."""
    from pathlib import Path as P
    J = jt.JOINTS[joint]; t = json.loads((P(__file__).resolve().parents[1] / 'resetstop/trip.json').read_text())[joint]; out = {}
    q, h = (QUICK, HELD) if J['load'] else ((GATE_S, 3e-3, None), None); where = [dict(moving=False, hold=x) for x in jt.HOLDS[:2]]
    for way in ((1., -1.) if J['load'] else (1.,)):
        lab = 'up' if way > 0 else 'down'
        for n, a in (('no trip', None), ('maker trip level, lowest', t['default_a'][0]), ('maker trip level, highest', t['default_a'][1]), ('lowered trip level, lowest', t['chosen_a'][0]), ('lowered trip level, highest', t['chosen_a'][1])):
            w = layered(joint, 'moteus set up', where, None, q, h, extra=NOWALL if joint == 'finger' else {}, wild=way, trip_a=a); w['trip_a'] = a; out[f'{joint} | {lab} | {n}'] = w
        # scan of a cut at a chosen instant: the check for the hand calculation in limits.py
        for d in (3e-4, 6e-4, 1e-3, 1.5e-3, 2e-3, 3e-3, 4e-3):
            jobs = []
            with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
                for c, b, tf in mx.build(joint, 'moteus set up', False, {'type': 'ext_torque', 'value': 0.}, {}, bm.merge(braked(J), NOWALL if joint == 'finger' else {}), hold=jt.HOLDS[0]):
                    c = bm.merge(c, tap(c, tmp, 0, (tf, way))); c['faults'] += [{'t': tf, 'type': 'ext_off', 'delay_s': d}] + ([{'t': tf, 'type': 'ext_brake', 'delay_s': d + BRAKE_S}] if J['load'] else [])
                    jobs.append((c, b, tf))
                out[f'{joint} | {lab} | cut at {1e3 * d:g} ms'] = mx.worst(mx.run_set(jobs, J), J['load'])
    return out


def units(joint):
    """Eight varied units (selection stream), full rated load, the worst faults of `stack` while lowering."""
    from studies.faults import nuisance as nu
    J = jt.JOINTS[joint]; q, h = (QUICK, HELD) if J['load'] else ((GATE_S, 3e-3, None), None); out = {}; w = jt.ways(joint)[2]
    for i in range(8):
        u, sensor = nu.unit('selection', i, joint); u['mech']['load'].pop('torque_nm'); u['motor'].pop('theta0_rad')
        for n in (SLIP, 'encoder frozen', 'encoder dead, flagged', 'stuck at full voltage, reversed', 'frozen processor'):
            out[f'{joint} | {w} | {n} | unit {i}'] = layered(joint, 'moteus set up', jt.spots(joint, w, (.5, .7)), n, q, h, unit=u, sensor=sensor)
    return out


def sink(joint):
    """A frozen processor and nothing else. Where does the joint go, watched for longer?"""
    J = jt.JOINTS[joint]; out = {}; w0, up, down = jt.ways(joint)
    for who in ('moteus stock', 'moteus set up'):
        for label, places in ((w0, jt.spots(joint, w0, ())), *((f'{w} at {x:.0%}', [dict(moving=True, sign=g, frac=x)]) for w, g in ((up, 1.), (down, -1.)) for x in (.25, .5, .75))):
            out[f'{joint} | {who} | {label}'] = layered(joint, who, places, 'frozen processor', None, angles=8, link=None, after=1.2)
    return out


def ones(joint):
    """An encoder line that reads all ones, holding at many motor angles. At angle 0 the true word is one count away from all ones."""
    J = jt.JOINTS[joint]; f, ex = FAULTS['encoder reads all ones']; out = {}
    for who in ('moteus stock', 'moteus set up'):
        for a in (0., .02, .05, .1, .15, .4, .8, 1.2, 1.8, 2.5, 3.1, -.02, -.05, -.1, -.4, -.8, -1.5, -2.5):
            jobs = mx.build(joint, who, False, f, ex, braked(J), hold=a); r = mx.run_set(jobs, J)[0]
            out[f'{joint} | {who} | {a:g}'] = {k: r.get(k) for k in ('error', 'out_rad', 'travel_rad', 'code', 'code_s', 'end_speed')}
    return out


def cut(joint):
    """Is cutting the supply enough? Supply removed 1 us after detection, nothing else, several local capacitances."""
    J = jt.JOINTS[joint]; out = {}; w0, _, w2 = jt.ways(joint)
    for c_f in (47e-6, 470e-6, 2.4e-3):
        for w, places in ((w0, jt.spots(joint, w0, ())[:2]), (w2, [dict(moving=True, sign=-1., frac=.6)])):
            for name in ('frozen processor', 'stuck at full voltage', SLIP):
                out[f'{joint} | {1e6 * c_f:.0f} uF | {w} | {name}'] = layered(joint, 'moteus stock', places, name, (None, 1e-6, BRAKE_S if J['load'] else None), link=None, extra={'bus': {'c_f': max(c_f, J['c_f']), 'local_c_f': c_f}})
    return out


def bus(joint):
    """Heavy and arm joints braking hard while the supply cannot take energy back."""
    out = {}
    J = jt.JOINTS[joint]; v = J['vbus']
    for who in ('moteus stock', 'moteus set up', 'VESC set up', 'ODrive 0.5.6 set up'):
        for c_f in (100e-6, J['c_f']):
            for clamp in (None, 5e-6, 1e-3):
                # lowering the load: gravity and motion energy both come back
                m = {'bus': {'c_f': c_f, **({} if clamp is None else {'clamp': {'on_v': v + 4, 'off_v': v + 2, 'r_ohm': 1.5, 'delay_s': clamp}})}, 'faults': [{'t': jt.T0, 'type': 'bus_refuse'}]}
                c = jt.case(joint, who, moving=True, sign=-1., duration=.6, more=m); r = jt.run_many([c], trace=True)[0]
                key = f"{joint} | {who} | {1e6 * c_f:.0f} uF | {'no clamp' if clamp is None else f'clamp in {1e6 * clamp:.0f} us'}"
                if not r.ok: out[key] = dict(error=r.err or 'refused'); continue
                ref = np.array([jt.reference(J, t, True, -1.)[0] for t in r.tr['t']])
                out[key] = dict(vbus_max=r['vbus_max'], code=r['tele_fault'], off_s=None if r['disabled_t'] is None else r['disabled_t'] - jt.T0, still_controlled=bool(r['enabled_end']),
                                drop_deg=math.degrees(float(np.max(ref - r.tr['thl']))), clamp=r.get('clamp'))
    return out


NEEDED = 5.     # degrees beyond the healthy range: an example budget, not a safety limit


def needed():
    """Latest cut-off, from the fault, that keeps each run inside the budget. Straight line between scanned delays; `more_than` if the last delay still
    passes, `never` if even an instant cut fails: then the brake, not the cut, sets the travel."""
    out = {}
    for k, rows in json.loads((HERE / 'defend.json').read_text())['react'].items():
        t = [r['delay_s'] for r in rows]; x = [math.degrees(r['out_rad']) for r in rows]; out[k] = dict(more_than=t[-1])
        for a in range(len(t)):
            if x[a] > NEEDED:
                out[k] = dict(never=True) if not a else dict(latest_s=t[a - 1] + (t[a] - t[a - 1]) * (NEEDED - x[a - 1]) / (x[a] - x[a - 1])); break
        out[k].update(at_once_deg=x[0], worst_out_deg=max(x), first_hot_s=min((r['hot_s'] for r in rows if r['hot_s'] is not None), default=None))
    return out


PARTS = {'needed': needed, 'stack': stack, 'units': units, 'quiet': quiet, 'order': order, 'alone': alone, 'react': react, 'steer': steer, 'sink': sink, 'ones': ones, 'cut': cut, 'bus': bus}


def main(part, *args):
    library(); library('tap'); t = time.time(); got = PARTS[part](*args)
    jt.save(HERE / 'defend.json', part, got, label='our simulation; vendor control code executed for moteus, VESC and ODrive rows'); print(part, *args, len(got), f'{time.time() - t:.0f} s', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
