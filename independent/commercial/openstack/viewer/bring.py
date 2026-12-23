"""Recordings that do not come from the film camera: a table from a real drive, or the stop board's own memory. SPDX-License-Identifier: MIT

What a source does not have stays away, and the page says "not recorded". Nothing is filled in.

A table is a CSV file with a line of names. Column `t_ms` counts from the moment you call zero. The others are channel names of form.py (j0.angle, j0.amps, branch.volts, ...) or lamp names (j0.health, j0.coil, ...) with 0 or 1. An empty cell means "no value", for a lamp too. No column is compulsory but t_ms: without an angle no arm is drawn."""
import csv, math
import numpy as np
from . import form


def table(path, name, title, kind, hand_m, zero_is='the zero moment', look='', source=None, joined=False, events=()):
    """joined: every joint hangs on the one before it and its angle counts from that one, as in a leg. hand_m: one length in metres per joint. events: [(ms, joint or None, text)]. source: what was recorded, with what and when. Compulsory for a measurement. Everything wrong with the table raises ValueError with a plain reason."""
    with open(path, newline='', encoding='utf-8-sig') as f: read = csv.reader(f); names = [x.strip() for x in next(read, [])]; cells = [(read.line_num, r) for r in read if any(x.strip() for x in r)]
    if 't_ms' not in names: raise ValueError('the table needs a first line of names with t_ms in it')
    if len(set(names)) < len(names): raise ValueError('two columns have the same name')
    if len(cells) < 2: raise ValueError('the table needs at least two rows of values')
    for line, r in cells:
        if len(r) != len(names): raise ValueError(f'line {line} has {len(r)} cells, the line of names has {len(names)}')
    def num(line, name, s):
        try: return float(s) if s.strip() else math.nan
        except ValueError: raise ValueError(f'line {line}, column {name}: {s!r} is not a number') from None
    rows = [{k: num(line, k, x) for k, x in zip(names, r)} for line, r in cells]; t = [r['t_ms'] for r in rows]
    if not all(map(math.isfinite, t)): raise ValueError('every row needs a time in t_ms')
    if any(b <= a for a, b in zip(t, t[1:])): raise ValueError('the times in t_ms must rise from row to row')
    tail = lambda k: k if k.startswith('branch.') else k.split('.', 1)[-1]; data, lamps = {}, {}
    for k in rows[0]:
        if k == 't_ms': continue
        v = [r[k] for r in rows]
        if tail(k) in form.CHANNELS: data[k] = form.pack(v, form.CHANNELS[tail(k)]['step'])
        elif tail(k) in form.LAMPS:
            if any(math.isfinite(x) and x not in (0, 1) for x in v): raise ValueError(f'column {k} may hold only 0, 1 or nothing')
            lamps[k] = changes(t, v)
        else: raise ValueError(f'unknown column {k!r}. Known: t_ms, {", ".join([*form.CHANNELS, *form.LAMPS])}')
    joints = [dict(name=f'joint {i + 1}' if len(hand_m) > 1 else 'arm', hand_m=h, joined_to=i - 1 if joined and i else None, angle_from='joint before' if joined and i else 'level') for i, h in enumerate(hand_m)]
    run = dict(role='main', name='This recording', t=form.pack(t, form.T_STEP), data=data, lamps=lamps, events=[dict(t=a, joint=j, who='note', text=w) for a, j, w in events], numbers=[], end=None)
    return form.check(dict(format=form.FORMAT, kind=kind, name=name, title=title, look=look, zero_is=zero_is, evidence=told(source), made=dict(read_from=f'table with {len(rows)} rows'), view=None, joints=joints, channels=form.CHANNELS, lamps=form.LAMPS, runs=[run]))


def told(source): return [dict(what='What was recorded, with what and when', label=source)] if source else []


def changes(t, v):
    """[[t, state], ...]. None from the first empty cell to the next full one: nobody knows the state there."""
    out = []
    for a, x in zip(t, v):
        s = int(x) if math.isfinite(x) else None
        if not out or out[-1][1] != s: out.append([a, s])
    return out


def board(path, name, title, kind, hand_m, source=None):
    """joint/recorder.py: what the stop board itself would keep. One row a millisecond, so its lamps change up to 1 ms late. It sees no motor current, no torque of the gear and no grip of the brake."""
    f = np.load(path); names = [str(x) for x in f['names']]; R = f['rows']; c = {n: R[:, i] for i, n in enumerate(names)}; zero = float(f['trigger']); zero = c['t'][0] if math.isnan(zero) else zero; t = [float(x) for x in 1e3 * (c['t'] - zero)]; n = len(hand_m); data, lamps = {}, {}; deg = 180 / math.pi
    data['branch.volts'], data['branch.amps'] = (form.pack(c[k], form.CHANNELS[s]['step']) for k, s in (('branch_v', 'branch.volts'), ('branch_a', 'branch.amps'))); lamps['branch.switch'] = changes(t, c['switch'])
    for i in range(n):
        p = f'j{i}.'; data[p + 'angle'] = form.pack(deg * c[p + 'angle'], form.CHANNELS['angle']['step']); age = c[p + 'pulse_age_ms']
        lamps.update({p + 'health': changes(t, ((age >= 0) & (age < .5)).astype(float)), p + 'coil': changes(t, c[p + 'coil']), p + 'reset': changes(t, c[p + 'reset']), p + 'stop_wire': changes(t, 1 - c[p + 'stop_open'])})
    run = dict(role='main', name="The board's own memory", t=form.pack(t, form.T_STEP), data=data, lamps=lamps, events=[], numbers=[], end=None); joints = [dict(name=f'arm {i + 1}' if n > 1 else 'arm', hand_m=h, joined_to=None, angle_from='level') for i, h in enumerate(hand_m)]
    return form.check(dict(format=form.FORMAT, kind=kind, name=name, title=title, look='Only what the stop board can see. Zero is its first action.', zero_is="the board's first action", evidence=told(source), made=dict(read_from=f'stop board memory, {len(t)} rows'), view=None, joints=joints, channels=form.CHANNELS, lamps=form.LAMPS, runs=[run]))
