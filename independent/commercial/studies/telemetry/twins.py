"""Two different causes, one recording. OUR SIMULATION with the maker's control code.  bin/heavy python3 -B -m studies.telemetry.twins
Each pair is built so that, by hand, the drive's 30 kHz record should be the same. If it is, no recorder can separate them.
"""
import json, math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from bench import bm
from .faults import C, HZ, unit, path, record
from .diagnose import AT, Trees, boot, features, signals, view
KEYS = ('id', 'iq', 'pos', 'vel', 'vbus', 'da', 'db', 'dc')


def rms(a, b, w): return {k: float(np.sqrt(np.mean((a[w, C[k]].astype(float) - b[w, C[k]])**2))) for k in KEYS}


def base(k=3, quiet=False):
    c, meta, _ = unit('development', k); return c, meta


def compare(a, b, w, k=3):
    """Difference between causes, next to what a different draw of converter noise alone does to the same case."""
    (x, e1), (y, e2) = record(a), record(b); z, e3 = record({**a, 'seed': a['seed'] + 1}); assert not (e1 or e2 or e3), (e1, e2, e3); n = min(map(len, (x, y, z)))
    w = slice(w.start, min(w.stop, n)); d, noise = rms(x, y, w), rms(x, z, w)
    return dict(ms=round((w.stop - w.start) / HZ * 1e3, 1), difference={q: round(v, 5) for q, v in d.items()}, noise_alone={q: round(v, 5) for q, v in noise.items()}, signal={q: round(float(x[w, C[q]].std()), 4) for q in KEYS}, difference_over_noise=round(max(d[q] / noise[q] for q in ('iq', 'pos', 'vel')), 2)), x, y


def disguise(c, T, g=.10):
    """(every current reading g too high; every torque, inertia, friction and gear value g larger and winding g lower; neither)
    By hand: the loop holds the reading, so true current is 1/(1+g) of it. Scale every torque and inertia by 1+g and the same
    reading gives the same motion; scale R and L by 1/(1+g) and it needs the same voltage."""
    e = [float((1 + x) * (1 + g) - 1) for x in c['sense']['gain_err']]; me, ge, lo = c['mech'], c['mech']['gear'], c['mech']['load']; k = 1 + g; c = bm.merge(c, {'duration_s': T}); m = c['motor']
    return bm.merge(c, {'sense': {'gain_err': e}}), bm.merge(c, {'motor': {'r_ohm': m['r_ohm'] / k, 'ld_h': m['ld_h'] / k, 'lq_h': m['lq_h'] / k, 'flux_half_a': m['flux_half_a'] * k}, 'bridge': {'rds_ohm': c['bridge']['rds_ohm'] / k},
        'mech': {'rotor_j': me['rotor_j'] * k, 'friction': {'viscous': me['friction']['viscous'] * k}, 'load': {'j': lo['j'] * k, 'torque_nm': lo['torque_nm'] * k}, 'gear': {'fric_fixed_nm': ge['fric_fixed_nm'] * k, 'k_nm_rad': ge['k_nm_rad'] * k, 'd_nm_s_rad': ge['d_nm_s_rad'] * k}}}), c


def payload(c, j=1.1, load=1.1, r=1 / 1.1):
    """What a different payload and a different winding temperature really change: load inertia, load torque, winding resistance."""
    lo = c['mech']['load']; return bm.merge(c, {'motor': {'r_ohm': c['motor']['r_ohm'] * r}, 'mech': {'load': {'j': lo['j'] * j, 'torque_nm': lo['torque_nm'] * load}}})


def joint(job):
    """One joint: as it is, every current reading 10% high, a new payload and winding temperature, itself again, and a new payload with drifted friction."""
    stream, k = job; c, meta, _ = unit(stream, k); T = round(min(.7 * meta['t_up'], 1.) + .45, 4); at = int((T - .42) * HZ); c = bm.merge(c, {'duration_s': T}); g = np.random.default_rng([71, k, len(stream)])
    e = [float((1 + x) * 1.1 - 1) for x in c['sense']['gain_err']]; out = []
    cases = [c, bm.merge(c, {'sense': {'gain_err': e}, 'seed': c['seed'] + 1}), bm.merge(payload(c, g.uniform(1, 1.5), g.uniform(.8, 1.3), g.uniform(.9, 1.2)), {'seed': c['seed'] + 2}), bm.merge(c, {'seed': c['seed'] + 3})]
    f = g.uniform(.7, 1.4); me = c['mech']; cases.append(bm.merge(payload(c, g.uniform(1, 1.5), g.uniform(.8, 1.3), g.uniform(.9, 1.2)), {'seed': c['seed'] + 4, 'mech': {'friction': {'viscous': me['friction']['viscous'] * f}, 'gear': {k2: me['gear'][k2] * f for k2 in ('fric_fixed_nm', 'fric_load')}}}))
    for q in cases:
        x, err = record(q); assert not err, err
        s = signals(x, c['motor']['theta_e0_rad'] + c['config']['elec_offset_err_rad']); t, v = view(s, np.random.default_rng([k, 5]), 1000, 300, 400, shift=at - AT); out.append(list(features(t, v).values()))
    return np.nan_to_num(np.array(out))


def across(n=40):
    """Can a 10% error on every current reading be told from no fault, or from a new payload, on joints never seen before?
    Learned on n development joints, scored once on joints 40 to 40+n of the confirmation stream."""
    with ThreadPoolExecutor(bm.workers(4)) as p: A = np.stack(list(p.map(joint, [('development', k) for k in range(n)]))); B = np.stack(list(p.map(joint, [('confirmation', 40 + k) for k in range(n)])))
    out = dict(train_joints=n, test_joints=n, view='1 kHz, 700 ms, ten values', chance=.5)
    for name, other, known in (('against_nothing_wrong', 3, False), ('against_nothing_wrong_with_an_earlier_healthy_recording', 3, True), ('against_a_new_payload', 2, False), ('against_a_new_payload_with_an_earlier_healthy_recording', 2, True),
            ('against_a_new_payload_and_drifted_friction', 4, False), ('against_a_new_payload_and_drifted_friction_with_an_earlier_healthy_recording', 4, True)):
        pick = lambda Z: np.concatenate([(np.concatenate([Z[:, i], Z[:, i] - Z[:, 0]], 1) if known else Z[:, i]) for i in (1, other)]); y = np.r_[np.zeros(n, int), np.ones(n, int)]
        h = Trees(300, keep=.4, leaf=1, seed=3).fit(pick(A), y, 2).proba(pick(B)).argmax(1); ok = h == y; out[name] = dict(right=round(float(ok.mean()), 3), ci95=boot(ok, np.r_[np.arange(n), np.arange(n)]))
    return out


def report():
    out = dict(label='our simulation, maker control code executed'); c, meta = base(); t = np.arange(0, 1.2 * meta['t_up'], 1e-4); v = np.gradient(path(meta, t), t)
    # start just after the joint has turned round, so it moves one way for a while
    turn = t[1:][np.diff(np.sign(v)) != 0]; turn = turn[turn > .45 * meta['t_up']][0]; tf = float(turn + .06); s = float(np.sign(np.interp(tf + .01, t, v))); end = float(t[(t > tf) & (np.sign(v) != s)][0])
    q = 1.5; drag = bm.merge(c, {'duration_s': round(end + .15, 4), 'mech': {'brake': {'torque_nm': q, 'side': 'output', 'presliding_rad': 1e-4}}, 'faults': [dict(type='ext_brake', t=tf)]})
    push = bm.merge(c, {'duration_s': round(end + .15, 4), 'faults': [dict(type='ext_torque', t=tf, value=-s * q)]})
    i, j, k = int(tf * HZ), int((end - .01) * HZ), int((end + .15) * HZ)
    r, _, _ = compare(drag, push, slice(i, j)); r2, _, _ = compare(drag, push, slice(int((end + .02) * HZ), k)); out['output_drag_vs_steady_push'] = dict(torque_nm=q, before_reversal=r, after_reversal=r2)
    # drag at the output against the same drag seen through the gear at the motor
    best = None
    for f in np.arange(.75, 1.26, .05):                 # an engineer does not know the size of the drag, so allow any
        mot = bm.merge(drag, {'mech': {'brake': {'torque_nm': q / 9 * float(f), 'side': 'rotor', 'presliding_rad': 1e-3}}}); r, _, _ = compare(drag, mot, slice(i, k))
        if best is None or r['difference_over_noise'] < best[0]: best = (r['difference_over_noise'], float(f), r)
    out['drag_at_output_vs_at_motor'] = dict(best_size_ratio=round(best[1], 2), whole=best[2])
    T = round(.9 * meta['t_up'], 4); A, B, plain = disguise(c, T); w = slice(int(.05 * HZ), int(T * HZ))
    out['all_currents_read_10pct_high_vs_everything_scaled'] = dict(whole=compare(A, B, w)[0], control_without_the_disguise=compare(A, plain, w)[0])
    # the disguise above also scales the motor's own inertia, both frictions, the gear and the inductance, which no payload does
    best = min((compare(A, payload(plain, j, l), w)[0]['difference_over_noise'], j, l) for j in (1., 1.1, 1.2, 1.35, 1.5, 1.7) for l in (1., 1.1, 1.2))
    out['all_currents_read_10pct_high_vs_payload_and_winding_only'] = dict(plus_10pct=compare(A, payload(plain), w)[0], closest_of_18=dict(difference_over_noise=best[0], inertia=best[1], load_torque=best[2]))
    out['one_scale_error_across_joints'] = across()
    return out


if __name__ == '__main__':
    d = report(); (Path(__file__).parent / 'results/twins.json').write_text(json.dumps(d, indent=1) + '\n')
    print(json.dumps({k: v for k, v in d.items() if k.startswith(('all', 'one'))}))
