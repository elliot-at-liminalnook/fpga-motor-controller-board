"""Does Revision E's own fault monitor notice a drive that puts out the wrong voltage? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.latest.wrong_output        writes studies/latest/wrong_output.json

OUR SIMULATION with the project's committed code: its control loop, motor, second sensors and monitor rules at commit PIN, copied to a throw-away folder.
One substitution, PATCH: from one pulse on, the bridge gets a voltage we choose (a share of the full voltage, + helps and - fights the requested torque) instead of the one the loop asked for. The loop does not know.
Their bench turns the shaft at a set speed. So a joint that runs away is NOT in here, and neither are the joint-speed check, the analog trip and the voltage check.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
PIN = '4f4632382280a0aea1f0e0248d7e2659b7a3e59d'; HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
SHARES = (.05, .12, .2, .3, .4, .7); MOTORS = ('M83', 'D63', 'D50', 'MAD'); CASES = ('positive', 'negative', 'creep', 'rest'); UNITS = (5510, 5511, 5512, 5513, 5514); TRIP_A = 72.; LOT = 'confirmation'
SOLVE = 'auto current=c.bridge.solve(ref,int(j),answer.width,edges,sample);'
PATCH = ((SOLVE, '''unsigned real_[3]={answer.width[0],answer.width[1],answer.width[2]};
            if(planted_at>=0 && int(3*i+j)>=planted_at) {
                const double codes_=double(int(EP_CODES)),amp_=planted_share*codes_*.95/std::sqrt(3.);
                EPair w_=e_mul(e_xy(float(amp_),0.f),state.prep.send);
                double p_[3]={w_.x,-.5*w_.x+.8660254*w_.y,-.5*w_.x-.8660254*w_.y};
                const double mid_=(*std::max_element(p_,p_+3)+*std::min_element(p_,p_+3))/2.;
                for(int k=0;k<3;k++)real_[k]=unsigned(std::lround(codes_/2.+p_[k]-mid_));
                if(c.bridge.winding.pair<0)std::swap(real_[1],real_[2]);
            }
            auto current=c.bridge.solve(ref,int(j),real_,edges,sample);'''),
         ('struct Prepared {', '''static thread_local int planted_at=-1;
static thread_local double planted_share=0.;
extern "C" void plant_output(int at,double share){planted_at=at;planted_share=share;}
struct Prepared {'''))


def inside():
    """Runs in the copy. Prints one JSON row per run."""
    import ctypes as ct, numpy as np
    from reve.lab import sidecar as sc, disagree as d
    from reve.controller import activity as a
    binary, _ = sc.library(); w, _ = sc.wire.library(); tool = sc.Instrument(binary, sc.wire.connect(w)); plant = ct.CDLL(str(binary)).plant_output; plant.argtypes = [ct.c_int, ct.c_double]; plant.restype = None
    rule = next(p for p in a.PROFILES if p.name == 'index'); names = 'PRIMARY RETURN CURRENT BACKUP ANG12 ANG48 ABS RATES JUMP STUCK'.split(); c = d.c
    only = json.loads(os.environ.get('WRONG_OUTPUT_ONLY', '{}'))
    for motor in only.get('motors', MOTORS):
        for unit in only.get('units', UNITS):
            fit = c.s.setup(tool.sensor, motor, 'core', LOT, unit)
            for case in only.get('cases', CASES):
                n, at = 800, 400; spec = c.Spec(motor=motor, reader='core', case=case, n=n, command=c.DUTY[motor][3]); x = c.prepare(tool.sensor, LOT, unit, spec, fit); cmd = c.request(spec)
                for share in (None, *(k * s for s in SHARES for k in (-1, 1))):
                    plant(3 * at if share is not None else -1, (share or 0.) * (1 if cmd[at, 0] >= 0 else -1)); row = tool.run(x, d.t.power('G', LOT, unit), 'separate', cmd, at); plant(-1, 0.)
                    f = a.flags(a.features(d.signals(row, d.pos.sense(x, row.length(), 'plain')), row.inputs[:, :, :3]), rule); m = row.length(); peak = row.pulses['peak'].ravel()[:m]; tor = row.pulses['torque'].ravel()[:m]
                    first = lambda q: (lambda i: int(i[0]) if len(i) else None)(np.flatnonzero(q[3 * at:])); hit = first(f != 0); ms = lambda k: None if k is None else round(k * 1e3 * sc.SLOT, 3)
                    print(json.dumps(dict(motor=motor, unit=unit, case=case, share=share, asked_A=float(cmd[at, 0]), limit_A=c.DUTY[motor][1], range_A=c.DUTY[motor][2], false_before=int((f[:3 * at] != 0).any()), monitor_ms=ms(hit), monitor_why=None if hit is None else [q for k, q in enumerate(names) if f[3 * at + hit] >> k & 1],
                        drive_ms=ms(m - 3 * at) if row.end['fault'] else None, drive_code=int(row.end['fault']), over_limit_ms=ms(first(peak > c.DUTY[motor][1])), over_72_ms=ms(first(peak > TRIP_A)), reversed_ms=ms(first(tor * np.sign(cmd[at, 0]) < 0)), peak_A=round(float(peak[3 * at:].max(initial=0)), 1), ohm=round(float(c.learn.winding(motor).R), 4), volts=c.DUTY[motor][0], q_A=round(float(row.pulses['q'].ravel()[:m][-60:].mean()), 2) if 'q' in row.pulses else None, peak_at_notice_A=round(float(peak[3 * at:3 * at + 1 + min(hit if hit is not None else m, m - 3 * at)].max(initial=0)), 1), torque_Nm=[round(float(tor[3 * at - 60:3 * at].mean()), 3), round(float(tor[-60:].mean()), 3)])), flush=True)


def run(**only):
    """only: motors, units, cases to run a part."""
    (HERE.parents[1] / 'build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='reve-pin-', dir=HERE.parents[1] / 'build') as tmp:
        data = subprocess.run(['git', '-C', str(ROOT), 'archive', PIN, 'reve', 'revc', 'revb', 'tools', 'docs/rev-e'], check=True, capture_output=True).stdout; subprocess.run(['tar', '-x', '-C', tmp], input=data, check=True)
        p = Path(tmp) / 'reve/lab/prepared_driver.hpp'; t = p.read_text()
        for a, b in PATCH: assert t.count(a) == 1, a; t = t.replace(a, b)
        p.write_text(t); (Path(tmp) / 'reve/out').mkdir(exist_ok=True)
        out = subprocess.run([sys.executable, '-B', '-c', f'import sys; sys.path.insert(0, {str(HERE)!r}); import wrong_output as w; w.inside()'], cwd=tmp, env={**os.environ, 'PYTHONPATH': tmp, 'WRONG_OUTPUT_ONLY': json.dumps(only)}, capture_output=True, text=True)
        if out.returncode: raise SystemExit(out.stderr[-3000:])
    return [json.loads(x) for x in out.stdout.splitlines() if x.startswith('{')]


def first_ms(r): return min((x for x in (r['monitor_ms'], r['drive_ms']) if x is not None), default=None)


def summary(rows):
    f = [r for r in rows if r['share'] is not None]; healthy = [r for r in rows if r['share'] is None]
    def cell(z):
        t = [first_ms(r) for r in z]; seen = sorted(x for x in t if x is not None)
        return dict(runs=len(z), monitor_first=sum(r['monitor_ms'] is not None and (r['drive_ms'] is None or r['monitor_ms'] <= r['drive_ms']) for r in z), drive_alone=sum(r['drive_ms'] is not None for r in z), nobody_in_20_ms=t.count(None), typical_ms=seen[len(seen) // 2] if seen else None, slowest_ms=seen[-1] if seen else None, over_10_ms=sum(x > 10 for x in seen), peak_A=max(r['peak_A'] for r in z))
    slow = lambda r: r['case'] in ('creep', 'rest'); group = {'turning fast': lambda r: not slow(r), 'still or creeping': slow}
    return dict(healthy_runs=len(healthy), healthy_stopped=sum(first_ms(r) is not None or bool(r['false_before']) for r in healthy), groups={g: {f'{s:g}': cell([r for r in f if q(r) and abs(r['share']) == s]) for s in SHARES} for g, q in group.items()},
                still_or_creeping_by_motor={m: {f'{s:g}': cell([r for r in f if slow(r) and r['motor'] == m and abs(r['share']) == s]) for s in SHARES} for m in MOTORS})


if __name__ == '__main__':
    rows = run(); s = summary(rows); (HERE / 'wrong_output.json').write_text(json.dumps(dict(label='our simulation with committed project code, one planted fault', pin=PIN, command='bin/light python3 -B -m studies.latest.wrong_output', summary=s, rows=rows)).replace('{"motor"', '\n{"motor"') + '\n')
    print('healthy runs stopped', s['healthy_stopped'], 'of', s['healthy_runs'])
    for g in s['groups']:
        for k, v in s['groups'][g].items(): print(g, k, v)
    for g in MOTORS:
        for k, v in s['still_or_creeping_by_motor'][g].items(): print(g, k, v)
