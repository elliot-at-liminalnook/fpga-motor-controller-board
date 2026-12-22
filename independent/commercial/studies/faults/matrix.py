"""Fault matrix: every fault, three joints, five controllers. SPDX-License-Identifier: MIT

    RTIMEOUT=600 bin/light python3 -B -m studies.faults.matrix JOINT CONTROLLER [FAULT]     -> matrix.json     (run.sh runs every piece)

Holding at four motor angles, raising at mid-motion, lowering at 50% and 70% of the motion. A freeze on a turning motor is tried at 8 magnetic
angles for moteus and 4 for the others. Revision E's loop follows no path, so it starts at speed and has one instant.

OUR SIMULATION. moteus, VESC and ODrive rows execute vendor code on a simulated motor. The gate driver's own
overcurrent trip is NOT modelled, so current peaks above it are pessimistic (limits.py gives its level).
"""
import json, math, sys
from pathlib import Path
import numpy as np
from bench import bm
from studies.faults import joints as jt
HERE = Path(__file__).resolve().parent
AFTER = .4      # s watched after the fault
ANGLES = 8


def faults(J, who):
    pp = J['pp']
    dead = {'encoder': {'drop_word': 'ones', 'drop_silent': 1}}      # a dead line read by an interface without a checksum
    out = {
        'processor frozen, last output kept': ({'type': 'hang'}, {}),
        'processor frozen, output stuck at full voltage': ({'type': 'hang_full', 'value': 1}, {}),
        'same, reversed': ({'type': 'hang_full', 'value': -1}, {}),
        'encoder frozen at a valid value': ({'type': 'enc_freeze'}, {}),
        'encoder slipped, 90 deg electrical': ({'type': 'enc_jump', 'value': math.pi / 2 / pp}, {}),
        'encoder slipped, 180 deg electrical': ({'type': 'enc_jump', 'value': math.pi / pp}, {}),
        'encoder dead, flagged': ({'type': 'enc_drop'}, {}),
        'encoder dead, reads all ones': ({'type': 'enc_drop'}, dead),
        'current sensor stuck at zero': ({'type': 'adc_zero', 'ch': 0}, {}),
        'current sensor at half gain': ({'type': 'gain_step', 'ch': 0, 'value': .5}, {}),
        'motor phase open': ({'type': 'open_phase', 'ch': 0}, {}),
        'host silent': ({'type': 'host_loss'}, {}),
        'supply lost': ({'type': 'bus_loss'}, {}),
        'supply refuses returned energy': ({'type': 'bus_refuse'}, {}),
    }
    # VESC firmware starts the chip's independent watchdog: reload 140 at a quarter of a 32 kHz clock = 17.6 ms, 12 to 33 ms over the
    # clock's range (vendor/bldc/timeout.c:50-80). moteus and ODrive 0.5.6 start none. A reset is modelled as all transistors off.
    if who.startswith('VESC'): out['processor frozen, its watchdog resets it'] = ({'type': 'hang', 'value': 141 * 4 / 32000}, {})
    return out


def measure(r, twin, tf, J):
    """Everything relative to the same run without the fault."""
    if not r.ok: return dict(error=r.err or 'refused')
    n = min(len(r.tr['t']), len(twin.tr['t'])); t = r.tr['t'][:n]; k = t >= tf
    ex = r.tr['thl'][:n] - twin.tr['thl'][:n]; dw = r.tr['wl'][:n] - twin.tr['wl'][:n]
    loud = np.nonzero(k & (np.abs(dw) > .1))[0]           # still moving differently from the healthy joint
    quiet = None if len(loud) and t[loud[-1]] > t[-1] - .02 else float(t[loud[-1]] - tf) if len(loud) else 0.
    hot = np.nonzero(k & (r.tr['t_fet'][:n] > 175.))[0]      # simulated transistor passes 175 C, the junction limit (vendor/moteus/fw/moteus_hw.cc:440). Later currents mean nothing
    off = r['gates_off_t']; x = r.tr['thl'][:n]; h = twin.tr['thl'][:n]; near = t > .1; x0 = float(np.interp(tf, t, x))
    # out: beyond the range the healthy joint covers in the whole run. forward/back: from where the joint was at the fault.
    return dict(at=float(tf), hot_s=None if not len(hot) else float(t[hot[0]] - tf), out_rad=float(max(0, x[k].max() - h[near].max(), h[near].min() - x[k].min())), forward_rad=float(max(0, x[k].max() - x0)), back_rad=float(max(0, x0 - x[k].min())),
                healthy_forward_rad=float(h[k].max() - np.interp(tf, t, h)), speed_max=float(np.abs(r.tr['wl'][:n][k]).max()), up_rad=float(max(0, ex[k].max())), down_rad=float(max(0, -ex[k].min())), end_rad=float(ex[-1]), speed_change=float(np.abs(dw[k]).max()),
                i_peak_a=float(r.tr['i_peak'][:n][k].max()), iq_end=float(r.tr['iq'][:n][-50:].mean()), force_n=float(r.tr['force'][:n][k].max()), force_healthy_n=float(twin.tr['force'][:n][k].max()),
                vbus_max=float(r.tr['vbus'][:n][k].max()), copper_j=float(1.5 * J['r'] * np.sum((r.tr['iq'][:n]**2 + r.tr['id'][:n]**2)[k]) / r['control_hz']),
                travel_rad=float(np.abs(x[k] - x0).max()), depart_rad=float(np.abs(ex[k]).max()), speed_at=float(np.interp(tf, t, r.tr['wl'][:n])), end_speed=float(np.abs(r.tr['wl'][:n][-20:]).mean()),
                settled_s=quiet, off_s=None if off is None else float(off - tf), code=r['tele_fault'], code_s=None if r['tele_fault_t'] is None or not r['tele_fault'] else float(r['tele_fault_t'] - tf),
                model_limit=r['model_limit'])


def worst(rows, load):
    """The angle with the largest single excursion."""
    good = [x for x in rows if 'error' not in x and x.get('injected', True)]
    if not good: return rows[0]
    w = dict(max(good, key=lambda x: max(x['out_rad'], x['back_rad']) + 1e-3 * x['force_n']))
    for key in ('i_peak_a', 'force_n', 'vbus_max', 'copper_j', 'speed_change', 'speed_max', 'up_rad', 'down_rad', 'out_rad', 'forward_rad', 'back_rad', 'travel_rad', 'depart_rad', 'end_speed'): w[key] = max(x[key] for x in good)
    w['hot_s'] = min((x['hot_s'] for x in good if x['hot_s'] is not None), default=None)
    w['angles'] = len(good); return w


def build(joint, who, moving, fault, extra, more=None, *, sign=1., frac=.5, hold=0., after=None, angles=None):
    """sign -1: lowering (finger: opening). frac: share of the motion done when the fault arrives. hold: motor angle at the start."""
    J = jt.JOINTS[joint]; tf = jt.T0 + (J['dur'] * frac if moving else 0.); ANGLES = angles or globals()['ANGLES']
    press = joint == 'finger' and not moving
    kw = dict(moving=moving, press=press, sign=sign, hold=hold, duration=tf + (after or AFTER))
    f = {**fault, 't': tf}; hung = fault['type'].startswith('hang')
    out = []
    for k in range(ANGLES if hung else 1):
        m = bm.merge(extra, more)
        a = -math.pi + 2 * math.pi * k / ANGLES
        if hung and moving: g = {**f, 'at_elec_rad': a}; start = {}
        elif hung: g = f; start = {'motor': {'theta_e0_rad': a}}     # at rest the magnet's mounting angle is varied instead
        else: g = f; start = {}
        base = jt.case(joint, who, more=bm.merge(m, start), **kw)
        out.append((bm.merge(base, {'faults': [g, *base.get('faults', [])]}), base, tf))
    return out


def run_set(jobs, J):
    """Run (case, twin, time) triples; twins that are equal are run once."""
    key = lambda c: json.dumps(c, sort_keys=True); twins = {}
    for _, b, _ in jobs: twins.setdefault(key(b), b)
    tw = dict(zip(twins, jt.run_many(list(twins.values()), trace=True)))
    rs = jt.run_many([c for c, _, _ in jobs], trace=True)
    rows = []
    for r, (c, b, tf) in zip(rs, jobs):
        w = tw[key(b)]
        if not w.ok or w['tele_fault']: rows.append(dict(error=f"healthy run failed: {w.err or w['tele_fault']}")); continue
        at = r['faults'][0]['at'] if r.ok and r['faults'][0]['at'] is not None else tf      # a hang on a turning rotor waits for its angle
        rows.append({**measure(r, w, at, J), 'injected': not r.ok or r['faults'][0]['at'] is not None})      # a slow motor may never reach the angle asked for
    return rows


FRACS = {'raising': (.5,), 'closing': (.5,), 'lowering': (.5, .7), 'opening': (.5, .7)}


def main(joint, who, one=None):
    J = jt.JOINTS[joint]; rows = {}
    for way in jt.ways(joint):
        sp = jt.spots(joint, way, (.5,) if who.startswith('Revision E') else FRACS.get(way))
        for name, (f, extra) in faults(J, who).items():
            if one and name != one or f['type'] == 'bus_refuse' and not sp[0]['moving']: continue
            n = 1 if not sp[0]['moving'] else ANGLES if who.startswith('moteus') and f['type'] == 'hang' else 4
            jobs = [x for s in sp for x in build(joint, who, fault=f, extra=extra, angles=n, **s)]
            rows[f'{joint} | {who} | {way} | {name}'] = worst(run_set(jobs, J), J['load'])
    jt.save(HERE / 'matrix.json', 'rows', rows, label='our simulation; vendor control code executed for moteus, VESC and ODrive', after_s=AFTER, holds_rad=jt.HOLDS, fractions=FRACS)
    print(joint, who, len(rows), flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:4])
