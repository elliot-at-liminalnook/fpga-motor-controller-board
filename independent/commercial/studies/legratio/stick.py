"""Where does a real geared joint sit inside its friction band when it stands still? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.legratio.stick       (from independent/commercial, about 60 s) -> stick.json

PUBLISHED MEASUREMENT, our analysis: servo bench logs, Zenodo 25367741 (CC-BY-4.0), three spur-geared servos holding known weights.
A pause is 0.25 s or more in which the angle never leaves one 1.6 mrad band. Position s = (motor torque - load) / friction, so
+1: the motor pays for all the friction, 0: it carries the load alone, -1: friction carries all it can. Friction comes from the model
fitted to MOVING rows only (external/mechanics/friction_fit.py), so the resting rows are not used to scale themselves.
VENDOR CODE EXECUTED for the second part: the bands of the BAM authors' fitted servos (external/mechanics/bam_result.json).
"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; sys.path.insert(0, str(TOP / 'external/mechanics'))
COUNT = 2 * np.pi / 4096; HOLD = .25; SETTLE = .10


def pauses(q, dt, hold=HOLD, band=1.05 * COUNT):
    """[(first, last)] rows of every stretch whose angle stays inside `band` for `hold` seconds or more."""
    out, a, n = [], 0, len(q); lo = hi = q[0]
    for k in range(1, n + 1):
        if k < n and max(hi, q[k]) - min(lo, q[k]) <= band: lo, hi = min(lo, q[k]), max(hi, q[k]); continue
        if (k - a) * dt >= hold: out.append((a, k))
        if k < n: a = k; lo = hi = q[k]
    return out


def servo(motor):
    import zipfile, dxl, friction_fit as ff
    logs, _ = dxl.load(motor); d = dxl.stack(logs); go = d['ok'] & (np.abs(d['v']) > .1)
    m = ff.fit('extended', d, go); K, b, Fc, g, Fs = (float(x) for x in m['w'][:5]); rows = []
    with zipfile.ZipFile(dxl.ZIP) as z:
        for r in logs:
            f = json.loads(z.read(r['meta']['file'])); e, dt = f['entries'], f['dt']; on = np.array([x['torque_enable'] for x in e], bool); k = len(e) if on.all() else int(np.argmin(on))
            q = np.array([x['position'] for x in e[:k]]); i = np.array([x['load'] for x in e[:k]]); G = r['meta']['grav']
            for a, c in pauses(q, dt):
                if a < round(.3 / dt): continue                                    # needs a known arrival
                back = q[a] - q[a - round(.1 / dt)]; load = G * np.sin(np.median(q[a:c])); s = a + round(SETTLE / dt); cur = float(np.median(i[s:c])); T = K * cur + b
                if abs(load) < .25 * G or abs(back) < 3 * COUNT: continue
                sg = np.sign(load); band = Fc + g * abs(cur) + max(Fs, 0.)
                rows.append(dict(file=r['meta']['file'].split('/')[-1], traj=r['meta']['traj'], arrived='lifting' if back * load > 0 else 'lowering', seconds=(c - a) * dt, load=float(load), motor=float(T), s=float((T - load) * sg / band), share=float(T / load)))
    return dict(K=K, fixed=Fc, per_amp=g, start=Fs), rows


def table(rows):
    out = {}
    for way in ('lifting', 'lowering'):
        s = np.array([r['s'] for r in rows if r['arrived'] == way]); h = np.array([r['share'] for r in rows if r['arrived'] == way]); L = len({r['file'] for r in rows if r['arrived'] == way})
        if len(s): out[way] = dict(pauses=len(s), recordings=L, s_median=float(np.median(s)), s_10_90=[float(x) for x in np.quantile(s, [.1, .9])], motor_over_load_median=float(np.median(h)), motor_below_load=int((h < 1).sum()))
    low = [r for r in rows if r['share'] < .8]
    out['held with the motor under 80% of the load'] = dict(pauses=len(low), longest_s=max((r['seconds'] for r in low), default=0.), least_share=min((r['share'] for r in low), default=None))
    return out


def main():
    out = dict(label='published measurement, our analysis', servos={})
    for m in ('xm430', 'xm540', 'xh540'):
        fit, rows = servo(m); out['servos'][m] = dict(fit=fit, **table(rows)); print(m, json.dumps(out['servos'][m]), flush=True)
    bam = json.loads((TOP / 'external/mechanics/bam_result.json').read_text()); out['bam'] = {}
    for n, r in bam['servos'].items():
        a = r['still']; b = r['slow_running']
        if a['motor_torque_load_wins_nm'] is None or a['motor_torque_motor_wins_nm'] is None: continue
        out['bam'][n] = dict(least_share_that_holds=a['motor_torque_load_wins_nm'] / r['load_nm'], still_over_running=a['half_band_nm'] / b['half_band_nm'])
    (HERE / 'stick.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps(out['bam']))


if __name__ == '__main__': main()
