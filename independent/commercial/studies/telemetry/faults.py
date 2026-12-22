"""Simulated faults and near-faults seen through what a drive can record. OUR SIMULATION, with the maker's moteus
control code executed. Run from independent/commercial:  bin/heavy python3 -B -m studies.telemetry.faults development 40 selection 20 confirmation 40
A name may carry a first joint and a drive setting: confirmation@40 means joints 40 onward (never used before the review of this study),
and limit:NAME runs with moteus servo.fault_position_error switched on. The limit is each joint's own alarm rule below, not tuned.
Traces go to build/telemetry/NAME.npz (not tracked); studies/telemetry/diagnose.py turns them into results.
"""
import hashlib, json, math, os, subprocess as sp, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from bench import bm
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; OUT = TOP / 'build/telemetry'
COLS = 'n i1 i2 i3 vb enc enc_ok enc2 enc2_ok aux da db dc en id iq torque pos vel vbus mode fault t_fet t_mot cmd cmdv'.split()
C = {k: i for i, k in enumerate(COLS)}
HZ = 30000; PRE, POST = .30, .40                       # seconds kept around the trigger
CAUSES = ('healthy push stop drag_output drag_motor magnet_slip encoder_frozen encoder_garbage open_phase '
          'amp_gain amp_stuck supply_lost').split()
WORDS = dict(healthy='nothing wrong, recorded by hand', push='someone pushes the joint, or the payload changes', stop='joint hits an end stop',
    drag_output='output bearing or gear drags', drag_motor='motor bearing or brake drags', magnet_slip='encoder magnet slips on the shaft',
    encoder_frozen='encoder repeats one value', encoder_garbage='bursts of random encoder words', open_phase='one motor wire opens',
    amp_gain='one current amplifier changes gain', amp_stuck='one current reading sticks', supply_lost='supply connector opens')
G = 9.                                                  # gear ratio of the bench's planetary joint


def unit(stream, k):
    """One simulated joint. All spreads are our estimates."""
    g = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence([bm.SEEDS[stream], 771, k])))
    u = lambda a, b: float(g.uniform(a, b)); lu = lambda a, b: float(math.exp(g.uniform(math.log(a), math.log(b))))
    d = bm.device(stream, 5000 + k, 82.5); m = bm.MOTORS['mj5208']
    d['motor']['theta0_rad'] = 0.; d['encoder']['mount_rad'] = 0.; d['sense']['noise_codes'] = u(.6, 3.)
    f1 = u(2., 3.); amp = u(.25, .6); jl = lu(.01, .035); load = u(-1., 1.)
    t_up = 2.5 / f1
    case = bm.merge(bm.case('smoke', 'mj5208', free=True, seed=d['seed'], more=d), bm.stage('moteus_c1'))
    case = bm.merge(case, bm.joint('planetary', jl, load_nm=load, rotor_j=m['rotor_j'], k_nm_rad=lu(400, 5000), backlash_rad=u(.002, .008),
        fric_fixed_nm=.4057 * u(.6, 1.6), fric_load=.0965 * u(.6, 1.6)))
    case = bm.merge(case, {'motor': {'r_ohm': m['r_ohm'] * u(.93, 1.12), 'kt_nm_a': m['kt_nm_a'] * u(.95, 1.05)},
        'bus': {'v': u(22, 27), 'r_ohm': u(.03, .15), 'c_f': u(2e-4, 6e-4)}, 'host_hz': 1000, 'encoder2': {'cpr': 16384, 'mount_rad': 0.},
        'config': {'i_max_a': 20, 'current_bw_hz': 1000, 'kp_nm_rad': u(.8, 2.), 'kd_nm_s_rad': u(.008, .02), 'watchdog_s': .1},
        'options': {'servo.fet_junction_hot_start': 0},
        'commands': [{'t': 0, 'mode': 'impedance', 'pos_rad': 0, 'kp_nm_rad': 0, 'kd_nm_s_rad': 0}],
        'modulate': {'field': 'pos_rad', 'rate_hz': 1000, 'tones': [[f1, amp * G / 2, 0], [.8 * f1, amp * G / 2, math.pi]]}})
    kp, kd = case['config']['kp_nm_rad'], case['config']['kd_nm_s_rad']; case['commands'][0].update(kp_nm_rad=kp, kd_nm_s_rad=kd)
    return case, dict(f1=f1, amp=amp, t_up=t_up, load=load), g


def path(meta, t):
    w = 2 * math.pi * meta['f1']; return .5 * meta['amp'] * (np.sin(w * t) - np.sin(.8 * w * t))


def inject(case, meta, cause, g):
    u = lambda a, b: float(g.uniform(a, b)); s = float(g.choice([-1, 1])); tf = u(.45, .85) * meta['t_up']; f = []; more = {}
    if cause == 'push': f = [dict(type='ext_torque', t=tf, until=tf + (u(.02, .15) if g.random() < .5 else 9.), value=s * u(1.5, 6.))]
    if cause == 'stop':
        t = np.arange(0, meta['t_up'] * 1.1, 1e-4); p = np.abs(path(meta, t)); far = np.maximum.accumulate(p); tf = tf * .9
        a = far[int(tf / 1e-4)]; b = far[min(len(t) - 1, int((tf + .6 / meta['f1']) / 1e-4))]; at = a + (b - a) * u(.2, .7); k = int(np.argmax(far >= at)); tf = float(t[k])
        d = 1 if path(meta, t[k]) > 0 else -1
        more = {'mech': {'load': {'wall': {'pos_rad': d * float(at), 'k_n_m': float(math.exp(u(math.log(3e3), math.log(1e5)))), 'c_n_s_m': u(5, 60), 'arm_m': .2, 'dir': d}}}}
    if cause.startswith('drag'):
        q = u(.8, 4.); side = 'output' if cause == 'drag_output' else 'rotor'; f = [dict(type='ext_brake', t=tf)]
        more = {'mech': {'brake': {'torque_nm': q if side == 'output' else q / G, 'side': side, 'presliding_rad': .002 if side == 'output' else .01}}}
    if cause == 'magnet_slip': f = [dict(type='enc_jump', t=tf, value=s * u(.04, .4))]
    if cause == 'encoder_frozen': f = [dict(type='enc_freeze', t=tf)]
    if cause == 'encoder_garbage':
        t = tf; more = {'encoder': {'drop_word': 'random', 'drop_silent': 1}}
        for _ in range(int(g.integers(2, 7))): e = t + u(2e-4, 2e-3); f.append(dict(type='enc_drop', t=t, until=e)); t = e + u(2e-3, 1.5e-2)
    ch = int(g.integers(0, 3))
    if cause == 'open_phase': f = [dict(type='open_phase', t=tf, ch=ch)]
    if cause == 'amp_gain': f = [dict(type='gain_step', t=tf, ch=ch, value=u(.3, .8) if s < 0 else u(1.25, 1.7))]
    if cause == 'amp_stuck': f = [dict(type='adc_stuck', t=tf, ch=ch, value=float(int(2048 + u(-500, 500))))]
    if cause == 'supply_lost': f = [dict(type='bus_loss', t=tf)]
    return bm.merge(case, {**more, 'faults': f, 'duration_s': round(tf + .62, 4)}), tf


def record(case, inner='libmoteus'):
    """Run one case through the tap. Returns (rows, error text)."""
    OUT.mkdir(parents=True, exist_ok=True); tap = OUT / 'tap.so'
    if not tap.exists() or tap.stat().st_mtime < (HERE / 'tap.c').stat().st_mtime:
        t = OUT / f'tap{os.getpid()}.so'; sp.run(['cc', '-O2', '-shared', '-fPIC', '-I' + str(TOP / 'bench'), str(HERE / 'tap.c'), '-o', str(t), '-ldl'], check=True); t.replace(tap)
    exe = bm.OUT / 'bm_run'
    if not exe.exists(): bm.build()
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        Path(d, 'c.json').write_text(json.dumps({**case, 'adapter': str(tap)}))
        p = sp.run(['prlimit', '--as=1500000000', '--core=0', str(exe), d + '/c.json', '--out', d + '/s.json'], capture_output=True, text=True, timeout=110,
                   env={**os.environ, 'BM_TAP_INNER': bm.adapter(inner), 'BM_TAP_OUT': d + '/t.bin'})
        if p.returncode: return None, p.stderr[-300:]
        s = json.loads(Path(d, 's.json').read_text())
        if s.get('refused_init'): return None, 'refused'
        return np.fromfile(d + '/t.bin', np.float32).reshape(-1, len(COLS)), ''


def trigger(x, limits, start):
    """First row, after `start`, where a rule any drive or host could run is broken. Checked once a millisecond."""
    k = np.arange(start, len(x), HZ // 1000); r = x[k]; err = np.abs(r[:, C['pos']] - r[:, C['cmd']])
    bad = (r[:, C['fault']] > 0) | (r[:, C['mode']] == 11) | (err > limits[0]) | (np.abs(r[:, C['iq']]) > limits[1]) | (np.abs(r[:, C['vbus']] - limits[2]) > limits[3])
    return int(k[np.argmax(bad)]) if bad.any() else None


def limited(case, alarm_rad):
    """The maker's tracking-error fault, off by default (bldc_servo_structs.h:574). The drive counts motor turns."""
    return bm.merge(case, {'options': {'servo.fault_position_error': float(alarm_rad / (2 * math.pi))}})


def one(job):
    stream, k, on = job; case, meta, _ = unit(stream, k); rows = []
    h, e = record({**case, 'duration_s': round(1.1 * meta['t_up'] + .4, 4)})      # the healthy run that sets this joint's alarm limits
    if e: return [(stream, k, 'healthy', None, e)]
    q = h[int(.05 * HZ):]; vb = q[:, C['vbus']]
    lim = (1.3 * np.abs(q[:, C['pos']] - q[:, C['cmd']]).max(), 1.3 * np.abs(q[:, C['iq']]).max(), np.median(vb), 1.3 * np.abs(vb - np.median(vb)).max() + .5)
    if on:                                             # does the limit ever stop a joint with nothing wrong?
        z, e = record(limited({**case, 'duration_s': round(1.1 * meta['t_up'] + .4, 4)}, lim[0])); false = bool(e) or bool((z[:, C['fault']] > 0).any())
    for j, cause in enumerate(CAUSES):
        g = np.random.Generator(np.random.PCG64DXSM(np.random.SeedSequence([bm.SEEDS[stream], 772, k, j])))
        c, tf = inject(case, meta, cause, g); x, e = record(limited(c, lim[0]) if on else c)
        if e: rows.append((stream, k, cause, None, e)); continue
        f0 = int(tf * HZ); at = trigger(x, lim, int(.05 * HZ)); by = 'alarm'
        if at is not None and at > f0 + int(.2 * HZ): at = None                       # whoever is watching has pressed the button by then
        if cause == 'healthy' or at is None: by = 'hand' if cause == 'healthy' else 'hand, no alarm'; at = f0 + int(.15 * HZ)
        a, b = at - int(PRE * HZ), at + int(POST * HZ); w = np.zeros((b - a, len(COLS)), np.float32); lo, hi = max(a, 0), min(b, len(x)); w[lo - a:hi - a] = x[lo:hi]
        w[:lo - a] = x[max(a, 0)]; w[hi - a:] = x[-1]
        rows.append((stream, k, cause, w, json.dumps(dict(by=by, delay_ms=round((at - f0) / HZ * 1e3, 2), fault=int(x[min(at + int(POST * HZ), len(x) - 1), C['fault']]), **(coded(x, f0, false) if on else {})))))
    return rows


def coded(x, f0, false):
    """When the drive itself noticed, in ms after the onset (None: never)."""
    f = x[:, C['fault']] > 0; i = int(np.argmax(f)); return dict(code_ms=round((i - f0) / HZ * 1e3, 2) if f.any() else None, false_stop=false)


def main(name, n):
    on = name.startswith('limit:'); stream, _, first = name.split(':')[-1].partition('@'); first = int(first or 0)
    with ThreadPoolExecutor(bm.workers(4)) as pool: rows = [r for rr in pool.map(one, [(stream, k, on) for k in range(first, first + n)]) for r in rr]
    ok = [r for r in rows if r[3] is not None]; bad = [(r[0], r[1], r[2], r[4]) for r in rows if r[3] is None]
    np.savez(OUT / f'{name}.npz', x=np.stack([r[3] for r in ok]), y=np.array([CAUSES.index(r[2]) for r in ok]), unit=np.array([r[1] for r in ok]), note=np.array([r[4] for r in ok]))
    md = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
    print(json.dumps(dict(stream=name, units=n, runs=len(ok), failed=bad, bench=md(bm.OUT / 'bm_run'), adapter=md(bm.adapter('libmoteus')))))


if __name__ == '__main__':
    for s, n in zip(sys.argv[1::2], sys.argv[2::2]): main(s, int(n))
