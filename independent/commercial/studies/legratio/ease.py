"""Try the easing law on the leg joint in the shared bench. SPDX-License-Identifier: MIT

    bin/heavy python3 -B -m studies.legratio.ease PART...      (from independent/commercial) -> ease.json      PART: tune repair confirm arrive check push motor long wrong

VENDOR CODE EXECUTED: moteus x1 control firmware. OUR SIMULATION: motor, gear, friction, load, encoders. ease.c is ours and sees only words a
real limb computer would get. The joint lifts or lowers 17.28 N.m through 1 rad in 0.3 s, stops, and must stand.
"""
import fcntl, json, math, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
from bench import bm
from studies.faults import joints as jt
from studies.legratio import parts
from studies.package import runs, spec, sweep
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; BUILD = TOP / 'build/legratio'
J = jt.JOINTS['heavy']; WHO = 'moteus set up'; LOAD = J['load']
LAW = dict(on=1, motor_enc=0, quiet=.8e-3, wait=.15, rate=4., slip=2e-3, floor=1., margin=.08, shove=6e-3, ret=.005)
CPR2 = 16384


FRICTION = {1: (.4057, .0965), 2: tuple(parts.KINDS['two-stage planetary'][k] for k in ('fix', 'load'))}      # N.m at the joint, and per N.m carried. 2: the gear LEGRATIO.md recommends. The first version ran everything with 1
TIRED = {'motor': {'r_ohm': .024 * 1.3, 'kt_nm_a': .083 * .9}, 'config': {'kt_err': 1 / .9 - 1}}                    # the bad day's motor: 30% more resistance, 10% weaker, and the drive does not know


def library():
    BUILD.mkdir(parents=True, exist_ok=True); so = BUILD / 'ease.so'; src = HERE / 'ease.c'
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        tmp = BUILD / f'ease.{time.time_ns()}.so'; subprocess.run(['cc', '-O2', '-Wall', '-Werror', '-shared', '-fPIC', '-I', str(TOP / 'bench'), str(src), '-o', str(tmp), '-ldl', '-lm'], check=True); tmp.replace(so)
    return so


def joint(ratio):
    """The package's heavy joint at another ratio. Everything else as chosen there."""
    m = sweep.MOTORS['M8325s']; J.update(gear=ratio, jt=J['j'] + m['j'] * ratio**2); old = spec.JOINT['heavy']['ratio']
    spec.JOINT['heavy']['ratio'] = ratio; J['spec'] = spec.options('heavy', J['jt']); spec.JOINT['heavy']['ratio'] = old


def one(folder, k, ratio=12., sign=1., friction=1., sticky=1., law=None, duration=1.6, more=None, load=None, noise=1e-4, stiff=None, dur=.3, guess=1., stages=2, tired=False):
    """One case. friction scales the planetary measurement; sticky is extra breakaway friction, as a share. stages: 2, the recommended gear. tired: the bad day's motor. Play is 5.8 mrad (studies/faults/joints.py)."""
    joint(ratio); J['dur'] = dur; law = {**LAW, **(law or {})}; true = LOAD if load is None else load; J['load'] = guess * true      # the computer believes `guess` times the real load
    f = tuple(friction * x for x in FRICTION[stages]); more = bm.merge(more or {}, TIRED) if tired else more
    c = jt.case('heavy', WHO, moving=True, sign=sign, duration=duration, more=bm.merge({'mech': {'gear': {'fric_fixed_nm': f[0], 'fric_load': f[1], **({'k_nm_rad': stiff} if stiff else {})}, 'load': {'torque_nm': -true}}, 'encoder2': {'cpr': CPR2, 'noise_rad': noise}}, more or {}))
    if sticky > 1: c = bm.merge(c, {'mech': {'friction': {'static_nm': sticky * (f[0] + f[1] * LOAD) / ratio, 'presliding_rad': 2e-3}}})
    J['load'] = LOAD; J['dur'] = .3; so = Path(folder) / f'e{k}.so'; shutil.copy(library(), so)
    Path(f'{so}.txt').write_text(' '.join(str(x) for x in (c['adapter'], law['on'], law['motor_enc'], ratio, law['quiet'], law['wait'], law['rate'], law['slip'], law['floor'], law['margin'], law['shove'], law['ret'], CPR2)) + '\n')
    return bm.merge(c, {'adapter': str(so)})


def run(specs, tail=.2):
    """Run cases and read the torque that the motor really makes at the end, as a share of the friction band."""
    out = []
    with tempfile.TemporaryDirectory(dir=(library(), BUILD)[1]) as d:
        cs = [one(d, k, **s) for k, s in enumerate(specs)]; rs = jt.run_many(cs, trace=True)
        for k, (s, r) in enumerate(zip(specs, rs)):
            if not r.ok: out.append(dict(error=r.err)); continue
            t = r.tr['t']; e = t > t[-1] - tail; n = s.get('ratio', 12.); fr = s.get('friction', 1.); L = LOAD if s.get('load') is None else s['load']; f = FRICTION[s.get('stages', 2)]; F = fr * (f[0] + f[1] * L)
            tq = float(r.tr['torque'][e].mean()) * n; t1 = jt.T0 + s.get('dur', .3); a = (t > t1 + .1) & (t < t1 + .15); p = Path(d) / f'e{k}.so.log'; g = p.read_text().split() if p.exists() else None
            stop = float(r.tr['thl'][a].mean()); z = r.tr['thl'][t > t1 + .15]
            out.append(dict(joint_nm=tq, load_nm=L, s=(tq - L) / F, first_s=(float(r.tr['torque'][a].mean()) * n - L) / F, iq_a=float(r.tr['iq'][e].mean()), heat_w=float(1.5 * J['r'] * np.mean(r.tr['iq'][e]**2)), first_iq_a=float(r.tr['iq'][a].mean()),
                            sag_mrad=1e3 * (stop - float(r.tr['thl'][e].mean())), low_mrad=1e3 * (stop - float(z.min())), end_speed_mrad_s=1e3 * float(np.abs(np.polyfit(t[e], r.tr['thl'][e], 1)[0])), code=r['tele_fault'], ease_t=float(g[0]) if g else None, back_t=float(g[1]) if g else None, state=int(g[3]) if g else 0, backs=int(g[4]) if g else 0, fulls=int(g[5]) if g else 0))
    return out


def save(part, rows):
    lock = open(BUILD / 'ease.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX); p = HERE / 'ease.json'; d = json.loads(p.read_text()) if p.exists() else {}; d['label'] = 'vendor code executed (moteus x1) on our simulated joint'; d['law'] = LAW; d[part] = rows; p.write_text(json.dumps(d, indent=1) + '\n')


def show(rows):
    for s, r in rows: print(s, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)


WAYS = {'fast lift': dict(sign=1., dur=.3), 'slow lift': dict(sign=1., dur=1.5), 'fast lowering': dict(sign=-1., dur=.3), 'slow lowering': dict(sign=-1., dur=1.5)}


def way(name, extra=1.3, **k): w = WAYS[name]; return dict(w, duration=jt.T0 + w['dur'] + extra, **k)


def good(r): return 'error' not in r and not r['code'] and r['joint_nm'] < 1.12 * r['load_nm'] and r['sag_mrad'] < 5. and r['end_speed_mrad_s'] < 1. and r['state'] == 2


def tidy(s): return ' | '.join(f'{k} {v}' for k, v in s.items() if k not in ('duration', 'sign', 'dur'))


def tune():
    """Development: friction, sticky start, wrong load guess, two arrivals, 12:1. floor 1 goes to the load the computer believes in, floor 0 searches for the slip."""
    rows = {}
    for law in [dict(floor=f, slip=s, rate=r) for f in (1., .9, 0.) for s in (1e-3, 2e-3) for r in (4., 12.)]:      # 12 laws
        rs = run([way(w, extra=1.6 if law['rate'] > 4 else 2.6, friction=f, sticky=q, guess=e, law=law) for w in ('slow lift', 'slow lowering') for f in (.5, 1., 2.) for q, e in ((1., 1.), (1.4, .9), (1.4, 1.1))])
        rows[tidy(law)] = dict(good=sum(map(good, rs)), of=len(rs), worst_s=max(r['s'] for r in rs), mean_nm=float(np.mean([r['joint_nm'] for r in rs])), worst_nm=max(r['joint_nm'] for r in rs), worst_sag=max(r['sag_mrad'] for r in rs), worst_low=max(r['low_mrad'] for r in rs), fastest=max(r['end_speed_mrad_s'] for r in rs))
        print(tidy(law), {k: round(v, 2) for k, v in rows[tidy(law)].items()}, flush=True)
    save('tune', rows)


def arrive():
    """Where the joint comes to rest with and without easing, at three ratios."""
    rows = {}
    for n in (8., 12., 14.):
        for on in (0, 1):
            for w, r in zip(WAYS, run([way(w, ratio=n, law=dict(on=on)) for w in WAYS])): rows[f"{n:g}:1 | {w} | {'eased' if on else 'as is'}"] = r
    save('arrive', rows); show((k, {q: r[q] for q in ('s', 'sag_mrad', 'heat_w', 'iq_a', 'end_speed_mrad_s')}) for k, r in rows.items())


def check(units=48):
    """Confirmation: fresh random joints, run once after the law was fixed. (Seeds 20261222 and 20261223 were spent on two earlier laws.) Friction 0.4 to 2.2 times, sticky start 1 to 1.6, gear stiffness 243 to 5000 N.m/rad, load 6 to 24 N.m, the computer's idea of the load wrong by up to 10%, 10:1 to 15:1."""
    g = np.random.default_rng(20261224); sp = []
    for k in range(units):
        sp.append(way(list(WAYS)[k % 4], extra=2.6, ratio=float(g.choice([10., 12., 14., 15.])), friction=round(float(np.exp(g.uniform(math.log(.4), math.log(2.2)))), 3), sticky=round(float(g.uniform(1., 1.6)), 3), stiff=round(float(np.exp(g.uniform(math.log(243.), math.log(5000.)))), 0), load=round(float(g.uniform(6., 24.)), 2), guess=round(float(g.uniform(.9, 1.1)), 3)))
    rows = {}
    for name, law in (('as is', dict(on=0)), ('eased to the load', {}), ('searching for the slip', dict(floor=0., rate=4., slip=1e-3))):
        rs = []
        for a in range(0, units, 12): rs += run([dict(s, law=law) for s in sp[a:a + 12]])
        ok = [r for r in rs if 'error' not in r]
        rows[name] = dict(units=units, errors=len(rs) - len(ok), within_12_percent=sum(r['joint_nm'] < 1.12 * r['load_nm'] for r in ok), motor_over_load_worst=max(r['joint_nm'] / r['load_nm'] for r in ok), motor_over_load_mean=float(np.mean([r['joint_nm'] / r['load_nm'] for r in ok])), good=sum(map(good, rs)), s_median=float(np.median([r['s'] for r in ok])), s_worst=max(r['s'] for r in ok), sag_worst=max(r['sag_mrad'] for r in ok), codes=sum(bool(r['code']) for r in ok), falls=sum(r['sag_mrad'] > 10 for r in ok), rows=[dict(way=tidy({k: v for k, v in s.items() if k != 'law'}), arrival=list(WAYS)[i % 4], **{q: r.get(q) for q in ('joint_nm', 's', 'first_s', 'sag_mrad', 'low_mrad', 'end_speed_mrad_s', 'state', 'backs', 'fulls', 'error')}) for i, (s, r) in enumerate(zip(sp, rs))])
        print(name, {k: v for k, v in rows[name].items() if k != 'rows'}, flush=True)
    save('check', rows)


def fleet(seed, n=48, tired=False, ratio=12.):
    """Random joints of the recommended kind: two-stage friction 1 to 2 times, sticky start 1 to 1.6, gear 243 to 5000 N.m/rad, 17.28 N.m, load estimate within 8%. tired: with the bad day's motor."""
    g = np.random.default_rng(seed); o = []
    for k in range(n): o.append(way(list(WAYS)[k % 4], extra=2.6, ratio=ratio, friction=float(np.exp(g.uniform(0, math.log(2.)))), sticky=float(g.uniform(1, 1.6)), stiff=float(np.exp(g.uniform(math.log(243.), math.log(5000.)))), guess=float(g.uniform(.92, 1.08)), **(dict(tired=True) if tired else {})))
    return o


def score(sp, law):
    rs = []
    for a in range(0, len(sp), 12): rs += run([dict(s, law=law) for s in sp[a:a + 12]])
    ok = [r for r in rs if 'error' not in r]; x = [r['joint_nm'] / r['load_nm'] for r in ok]
    return dict(joints=len(rs), errors=len(rs) - len(ok), over=sum(v > 1.083 for v in x), worst=round(max(x), 3), mean=round(float(np.mean(x)), 3), most_A=round(max(r['iq_a'] for r in ok), 1), sag_worst_mrad=round(max(r['sag_mrad'] for r in ok), 1), unfinished=sum(r['state'] != 2 for r in ok), codes=sum(bool(r['code']) for r in ok), moving=sum(r['end_speed_mrad_s'] > 1. for r in ok), rows=[[round(v, 3), round(r['iq_a'], 2), round(r['sag_mrad'], 2), r['state']] for v, r in zip(x, ok)])


FIRST = dict(wait=.05, slip=1e-3)                                                    # the law before the review of 2026-12-22
def repair():
    """Development, on the reviewer's joints: which small change stops easing from taking a last settling movement for a slip?"""
    rows = {}
    for nm, law in (('first law', FIRST), ('wait 150 ms', dict(wait=.15, slip=1e-3)), ('slip limit 2 mrad', dict(wait=.05, slip=2e-3)), ('both', dict(wait=.15, slip=2e-3))):
        for seed in (5511, 5512, 5513): rows[f'{nm} | seed {seed}'] = score(fleet(seed), law)
        rows[f'{nm} | seed 5512, bad-day motor'] = score(fleet(5512, tired=True), law)
        print(nm, [{q: v for q, v in rows[k].items() if k.startswith(nm) and q != 'rows'} for k in rows if k.startswith(nm)], flush=True)
    save('repair', rows)


def confirm():
    """Fresh joints, run once after `repair` chose the law. Seeds 7101 to 7106 were never used before."""
    rows = {}
    for nm, sp in (('12:1, seed 7101', fleet(7101)), ('12:1, seed 7102', fleet(7102)), ('12:1, seed 7103', fleet(7103)), ('12:1, bad-day motor, seed 7104', fleet(7104, tired=True)), ('12:1, bad-day motor, seed 7105', fleet(7105, tired=True)), ('15:1, seed 7106', fleet(7106, ratio=15.))):
        rows[nm] = score(sp, {}); print(nm, {k: v for k, v in rows[nm].items() if k != 'rows'}, flush=True)
    rows['12:1, seed 7101, not eased'] = score(fleet(7101), dict(on=0)); print('not eased', {k: v for k, v in rows['12:1, seed 7101, not eased'].items() if k != 'rows'}); save('confirm', rows)


def push():
    """A 5 N.m shove for 0.2 s after easing has settled, either way, and a new motion. How far does it move, and does the torque come back?"""
    rows = {}
    for q in (-5., -10., 5.):
        for on in (0, 1):
            s = way('slow lift', extra=2.2, law=dict(on=on), more={'faults': [{'t': 3.0, 'until': 3.2, 'type': 'ext_torque', 'value': q}]}); rows[f"{q:+g} N.m | {'eased' if on else 'as is'}"] = run([s])[0]
    save('push', rows); show((k, r) for k, r in rows.items())


def motor():
    """The same law watching the MOTOR angle instead of the joint angle. Gear wind-up looks like sinking."""
    rows = {}
    for f in (1., 2.):
        for k in (243., 1614.):
            for m in (0, 1): rows[f"friction x{f:g} | {k:g} N.m/rad | {'motor' if m else 'joint'} angle"] = run([way('slow lift', extra=1.8, friction=f, stiff=k, law=dict(motor_enc=m, floor=0.))])[0]
    save('motor', rows); show((k, {q: r[q] for q in ('s', 'sag_mrad', 'low_mrad', 'state')}) for k, r in rows.items())


def long():
    """Stand for 20 s after easing: does it creep?"""
    r = run([way('slow lift', extra=20.), way('slow lift', extra=20., friction=2.)], tail=1.); rows = {'friction x1': r[0], 'friction x2': r[1]}; save('long', rows); show(rows.items())


def wrong():
    """The computer is badly wrong about the load: payload picked up or put down. 12:1, friction as expected and doubled."""
    rows = {}
    for w in ('slow lift', 'slow lowering'):
        for e, r in zip((.5, .7, .85, 1.2, 1.5), run([way(w, extra=2.6, guess=e) for e in (.5, .7, .85, 1.2, 1.5)])): rows[f'{w} | believes {e:g} of the load'] = r
        for e, r in zip((.5, 1.2, 1.5), run([way(w, extra=3.6, guess=e, friction=2.) for e in (.5, 1.2, 1.5)])): rows[f'{w} | friction doubled | believes {e:g} of the load'] = r
    save('wrong', rows); show((k, {q: r[q] for q in ('joint_nm', 's', 'sag_mrad', 'low_mrad', 'end_speed_mrad_s', 'state', 'backs', 'fulls')}) for k, r in rows.items())


PARTS = dict(wrong=wrong, tune=tune, arrive=arrive, check=check, push=push, motor=motor, long=long, repair=repair, confirm=confirm)


def main():
    for part in sys.argv[1:]: PARTS[part]()


if __name__ == '__main__': main()
