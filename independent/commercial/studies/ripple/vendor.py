"""Makers' real control loops at several switching rates on our simulated bench. Writes vendor.json.
Run: bin/light python3 -m studies.ripple.vendor        (about 1.5 min, one thread, from independent/commercial)
VENDOR CODE EXECUTED for the controller; motor, bridge and sensors are OUR SIMULATION.
The VESC part links GPL-3.0-or-later code. The units are the first eight of 'confirmation'; nothing was tuned
on any stream here. The first version used three; a reviewer reran eight and the conclusion held, so eight are kept."""
from pathlib import Path
import hashlib, json
import numpy as np
from bench import bm

HERE = Path(__file__).resolve().parent
MOT = {'M83': 10., 'H': 10.}
SET = [('moteus x1', 'libmoteus_x1', 'moteus_x1', .01, [{'pwm_hz': f} for f in (15e3, 30e3, 60e3)]),
       ('VESC 6', 'libvesc', 'vesc6', .01, [{'f_zv': 30e3}, {'f_zv': 60e3, 'latch_halves': 2}])]   # 30 kHz PWM: the maker's 25 us of calculation misses the 16.7 us load
UNITS = 8


def one(lib, stage, span, opt, motor, iq, speed, unit, noise):
    dev = bm.merge(bm.device('confirmation', unit, 3.3 / span), {'sense': {'noise_codes': noise}}) if unit is not None \
        else {'sense': {'noise_codes': 0}, 'encoder': {'cpr': 1 << 20}}
    more = bm.merge(bm.merge(dev, bm.stage(stage)), {'options': opt})
    x = bm.current(lib, motor, iq, speed, settle=.08, more=more)
    return x if x['ok'] else {'ok': False, 'why': x['why']}


def main():
    jobs = [(n, lib, st, sp, o, m, w, u, nz) for n, lib, st, sp, opts in SET for o in opts for m in MOT for w in (96.,)
            for u, nz in [(None, 0)] + [(k, z) for k in range(UNITS) for z in (.6, 4.5)]]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(bm.workers()) as p:
        res = list(p.map(lambda j: one(j[1], j[2], j[3], j[4], j[5], MOT[j[5]], j[6], j[7], j[8]), jobs))
    rows, bad = {}, []
    for j, x in zip(jobs, res):
        key = (j[0], int(list(j[4].values())[0] / (2 if 'f_zv' in j[4] else 1)), j[5], int(j[6]))
        d = rows.setdefault(key, {'ideal_ma': None, 'q': [], 'n': []})
        if not x['ok'] or not x['live']:
            bad.append([*key, str(j[7]), x.get('why', 'stopped')]); continue
        if j[7] is None: d['ideal_ma'] = 1e3 * x['error_a']
        else: d['q' if j[8] < 1 else 'n'].append((1e3 * x['error_a'], 1e3 * x['band_a']))
    out = []
    for k, d in rows.items():
        q, n = (np.array(d[z]).reshape(-1, 2) for z in 'qn')
        out.append(dict(zip(('drive', 'carrier_hz', 'motor', 'speed_rad_s'), k), iq_a=MOT[k[2]], ideal_error_ma=d['ideal_ma'], units=len(q),
                        worst_error_ma=float(np.abs(q[:, 0]).max()), rms_error_ma=float(np.sqrt((q[:, 0]**2).mean())),
                        wander_quiet_ma=float(q[:, 1].mean()), wander_noisy_ma=float(n[:, 1].mean())))
    h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    (HERE / 'vendor.json').write_text(json.dumps(dict(
        label='vendor code executed on our simulated bench', command='bin/light python3 -m studies.ripple.vendor', units=UNITS,
        bench={f: h(bm.HERE / f) for f in ('plant.hpp', 'runner.cpp')}, failures=bad, rows=out), indent=1) + '\n')
    for r in out: print(*[f'{v:.1f}' if isinstance(v, float) else v for v in r.values()])
    print('failures', bad)


if __name__ == '__main__': main()
