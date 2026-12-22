"""Two corrections to the controller comparison, run on the same simulated units as the original. Writes recheck.json.
    bin/light python3 -m studies.ripple.recheck vesc|noise|steps        (from independent/commercial; one thread)
    ... recheck vesc 0/6 to 5/6, then vesc 6/6                          (the same in short pieces; 6/6 joins them)
VENDOR CODE EXECUTED for the controller; motor, bridge, sensors and noise are OUR SIMULATION. SPDX-License-Identifier: GPL-3.0-or-later (links VESC).

vesc   The comparison ran VESC at 30 kHz PWM with the new duty loaded 16.7 us after the reading. The maker states about 25 us
       per calculation, so the duty can only load after 33.3 us: option latch_halves = 2 (adapters/vesc/README.md).
noise  The comparison gave every board 0.6 code of converter noise. The maker's own readings are 2.06 and 2.93 codes of 80.6 mA
       for moteus n1 (away from and at zero current) and 0.36 A, 4.47 codes, for x1, all at amplifier gain 20
       (external/drives/noise.json, EVIDENCE-DRIVES.md). The comparison runs both boards at gain 40, where nobody has published a
       figure. Two bounds: the same number of codes (all noise is made in the converter, so half the current) and the same current
       (all of it is made before the amplifier).
steps  5 and 50 mA steps at the same noise.
studies/faceoff is read, not changed; its stored results keep the old delay and noise until its owner reruns them."""
import json, math, sys
from concurrent.futures import ThreadPoolExecutor
from bench import bm
from studies.faceoff import run, setups as su, measure as ms
from .ripple import HERE

CODE20 = .0805664                                           # A per code at gain 20: 3.3 / 4096 / (0.5 mohm x 20)
NOISE = {'n1': (.6, 2.06, 2.93, 4.12, 5.86), 'x1': (.6, 4.47, 8.94)}   # codes of 40.3 mA at gain 40: the guess, then the same codes, then the same current
UNITS = run.CONF                                            # 12 to 23, the units CONTROLLERS.md reports


PICKS = run.picks()
VESC = [(b, m) for b in ('vesc6', 'edu') for m in su.MOTORS if su.usable(b, m)]


def vesc(b, m, u):
    run.picks = lambda: {x: {y: {**PICKS[x][y], 'latch_halves': 2} for z, y in VESC if z == x} for x in ('vesc6', 'edu')}   # same for every thread
    return run.report(b, m, 'tuned', u)


def wander(b, m, codes, u):
    so, more = su.native(b, m, PICKS[b][m], unit=u, stream='confirmation', noise=codes)
    return dict(board=b, motor=m, codes=codes, unit=u, cur=ms.currents(so, m, more, speeds=(0, 1)))


def step(b, m, codes, u):
    so, more = su.native(b, m, PICKS[b][m], unit=u, stream='confirmation', noise=codes)
    return dict(board=b, motor=m, codes=codes, unit=u, **ms.fine(so, m, more))


JOBS = dict(vesc=(vesc, [(b, m, u) for u in UNITS for b, m in VESC]),
            noise=(wander, [(b, m, c, u) for b in NOISE for m in su.MOTORS for c in NOISE[b] for u in UNITS]),
            steps=(step, [(b, m, c, u) for b in NOISE for m in ('P', 'mj5208') for c in NOISE[b] for u in UNITS[:6]]))
mid = lambda v: (lambda s: (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2)(sorted(v))


def vesc_rows(rows):
    """Old and new beside each other, by the same formulas as studies/faceoff/report.py main_table."""
    out, old = [], [r for r in run.load('confirm') if r['tuning'] == 'tuned']
    for b, m in VESC:
        for name, src in (('16.7 us, as published', old), ('33.3 us, as the maker states', rows)):
            z = [r for r in src if (r['board'], r['motor']) == (b, m)]; d = [r for r in z if 'bw_load' in r]; assert (len(z), len(d)) == (12, 4), (b, m, len(z), len(d))
            e = lambda k, w='err': [1e3 * abs(r['cur'][k][w]) for r in z]
            out.append(dict(board=b, motor=m, duty_loads_after=name, units=len(z), worst_still_ma=max(e('hold/fine')), worst_turning_ma=max(e('turn/fine')), worst_fast_ma=max(e('fast/fine')),
                            wander_still_ma=mid(e('hold/fine', 'band')), wander_turning_ma=mid(e('turn/fine', 'band')), response_loaded_hz=mid([r['bw_load'] for r in d]), response_rest_hz=mid([r['bw_rest'] for r in d]),
                            lowest_margin_deg=min(r['pm_load'] for r in d), overshoot_pct=100 * max(r['over'] for r in d), settle_ms=mid([1e3 * (r['settle'] or math.nan) for r in d]), first_reaction_us=1e6 * mid([r['first'] for r in d]),
                            inside=['%d' % sum(run_pass(r, k) for r in z) for k in ('mean', 'turn', 'fast', 'wander')], dynamics_ok=sum(ms.verdict(r) for r in d)))
    return out


def run_pass(r, k):
    from studies.faceoff import report
    return bool(report.passes(r)[k])


def noise_rows(rows):
    out = []
    for b in NOISE:
        for m in su.MOTORS:
            for c in NOISE[b]:
                z = [r for r in rows if (r['board'], r['motor'], r['codes']) == (b, m, c)]; assert len(z) == len(UNITS)
                e = lambda k, w='err': [1e3 * abs(r['cur'][k][w]) for r in z]
                lim = lambda ks, w, l: sum(all(r['cur'][k]['live'] and abs(r['cur'][k][w]) <= r['cur'][k][l] for k in ks) for r in z)
                out.append(dict(board=b, motor=m, codes=c, noise_ma=1e3 * c * su.scale(b, m, PICKS[b][m])[0], units=len(z), worst_still_ma=max(e('hold/fine')), worst_turning_ma=max(e('turn/fine')), wander_still_ma=mid(e('hold/fine', 'band')), wander_turning_ma=mid(e('turn/fine', 'band')),
                                inside_still=lim(('hold/fine', 'hold/load'), 'err', 'lim'), inside_wander=lim(('hold/fine', 'hold/load', 'turn/fine', 'turn/load'), 'band', 'band_lim')))
    return out


def step_rows(rows):
    return [dict(board=b, motor=m, codes=c, noise_ma=1e3 * c * su.scale(b, m, PICKS[b][m])[0], asked_ma=1e3 * z[0]['asked_a'], passed=sum(r['passed'] for r in z), of=len(z), signs=[r['signs'] for r in z])
            for b in NOISE for m in ('P', 'mj5208') for c in NOISE[b] for z in [[r for r in rows if (r['board'], r['motor'], r['codes']) == (b, m, c)]]]


def main(part, shard='0/1'):
    fn, jobs = JOBS[part]; i, n = map(int, shard.split('/')); piece = lambda k: bm.OUT / f'recheck.{part}.{k}.{n}.json'
    if i < n:
        with ThreadPoolExecutor(1) as p: piece(i).write_text(json.dumps([run.clean(x) for x in p.map(lambda j: fn(*j), jobs[i::n])]))
        if n > 1: return print(part, shard, 'done')
    rows = [json.loads(piece(k).read_text()) for k in range(n)]; rows = [rows[k % n][k // n] for k in range(len(jobs))]
    q = HERE / 'recheck.json'; d = json.loads(q.read_text()) if q.exists() else {}
    d['label'] = 'vendor code executed on our simulated motor and board'; d['command'] = 'bin/light python3 -m studies.ripple.recheck vesc|noise|steps'
    d['units'] = 'confirmation units 12-23, the same as studies/faceoff (dynamics 12-15, steps 12-17)'; d[part] = run.clean(dict(vesc=vesc_rows, noise=noise_rows, steps=step_rows)[part](rows))
    q.write_text(json.dumps(d, indent=1) + '\n')
    for r in d[part]: print(*r.values())


if __name__ == '__main__': main(*sys.argv[1:])
