"""Says beforehand what the first openstack joint will do, and freezes it. OUR SIMULATION plus published spread. SPDX-License-Identifier: MIT

  studies/firstjoint/predict.sh                                                 runs 150 made-up joints, writes predictions.json, prints its SHA-256
  bin/light python3 -B -m studies.firstjoint.predict narrow BENCH.json OUT.json  after gear, motor and pad are measured, before step, touch and heat 2

Two kinds of prediction, because a wide range cannot be proved wrong:
  blind    made now. The gear's friction, play and stiffness are unknown, so these ranges are wide. Outside them, our INPUTS are wrong.
  narrow   the simulator is given the measured gear, then must say what the step and the touch will do. Outside those, the SIMULATION is wrong."""
import datetime, hashlib, json, math, os, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; COM = HERE.parents[1]; REPO = COM.parents[1]; W = COM / 'build/firstjoint/draws'; DRAWS = 150
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
D = 'docs/independent-commercial/'
# name: (low, likely, high, unit, where low and high come from). Likely is the robot file's value.
SPREAD = dict(
    fric_fixed_nm=(.25, .4057, 1.0, 'N.m', 'AK80-9: 0.37 fixed (arXiv 2110.01562, measured by others). Low: that divided by 1.5, how much three units of one product differed. High: AK10-9, 0.63 misfit, times 1.5'),
    fric_load=(.05, .0965, .40, 'share of load', 'AK80-9 0.088. High: printed gears of 60 to 80 % efficiency (COMPAct); low: 95 %, better than any we found'),
    backlash_rad=(.002, .00576, .045, 'rad', 'C-QDD 0.002, Berkeley 0.023, COMPAct 14:1 0.045, all measured by others. Likely is a project assumption'),
    k_nm_rad=(200., 1614., 22000., 'N.m/rad', 'COMPAct 202 measured, harmonic drives to 22000. Likely is borrowed from a cable stage'),
    kt_share=(.9, 1., 1.1, 'share', 'design judgment'), rotor_share=(.8, 1., 1.2, 'share', 'design judgment'), pad_n_m=(5e3, 2e4, 6e4, 'N/m per ball', 'our choice of pads; the simulator uses 20000'))
HEAT = dict(amps=10., r_ohm=.047, copper=.00393, rth=(2., 4.1, 8.), why='2.27 K/W measured by others on a 0.48 kg actuator (actuators.toml, micro 7.5). Scaled by surface to a 0.2 kg motor: x1.8. Range: half to double, our judgment')
STOP = dict(gates_us=(3.2, 14.9, 61.4), l_h=2.86e-5, volts=24., amps=10., why='topics/RESETSTOP.md, our circuit simulation. Then the winding current runs back into the supply: L x I / (2/3 x V)')
METRICS = dict(follow_mrad='RMS of outside angle minus target, step test, from 0.1 s', worst_mrad='largest gap between outside angle and target in the step test, from 0.1 s',
               steady_push_n='mean push between 1.00 and 1.18 s, touch test', peak_push_n='highest push, touch test. Needs a force sensor read at least 5000 times a second',
               gentle_push_n='the touch test again with a twentieth of the stiffness, not a fifth: mean push between 1.00 and 1.18 s', gentle_peak_n='highest push of the gentle touch')
GENTLE = .05        # added because step and touch alone did not notice friction three times too high (power.json, first version)
SIM = ['openstack/interface/*.py', 'openstack/robot/__init__.py', 'openstack/robot/urdf.py', 'openstack/robot/body.cpp', 'openstack/twin/*.py', 'openstack/twin/twin.cpp', 'openstack/twin/joint.hpp', 'openstack/demo/scene.py', 'openstack/demo/scripts/*.py', 'openstack/demo/scenarios/step.toml', 'openstack/demo/scenarios/touch.toml', 'openstack/demo/worlds/touch.toml', 'openstack/demo/robots/knee1/*', 'studies/firstjoint/predict.py']


def files(root=COM): return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for g in SIM for p in sorted(root.glob(g))}
def digest(d): return hashlib.sha256(json.dumps({k: v for k, v in d.items() if k != 'sha256'}, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def tools():
    if str(REPO) not in sys.path: sys.path.insert(0, str(REPO))
    from independent.commercial.openstack.demo import scene
    from independent.commercial.openstack.interface import load
    return scene, load


def pick(g):
    """One made-up joint. The likely value is the middle: half the draws lie below it, spread evenly on a log scale."""
    out = {}
    for k, (lo, mid, hi, *_) in SPREAD.items(): u = g.uniform(); a, b = (lo, mid) if u < .5 else (mid, hi); out[k] = a * (b / a)**((u if u < .5 else u - .5) * 2)
    return out


def simulate(x):
    """-> the six METRICS for one joint x (keys of SPREAD). A stiffer gear keeps the same share of damping: with fixed damping a stiff one rattled in its play and
    showed ten times the torque, which was our bookkeeping and not physics."""
    scene, load = tools(); j = load.robot(scene.HERE / 'robots/knee1')[0]; j = dict(j, gear=j['gear'] | {k: x[k] for k in ('fric_fixed_nm', 'fric_load', 'backlash_rad', 'k_nm_rad')} | dict(d_nm_s_rad=j['gear']['d_nm_s_rad'] * math.sqrt(x['k_nm_rad'] / j['gear']['k_nm_rad'])), motor=j['motor'] | dict(kt_nm_a=j['motor']['kt_nm_a'] * x['kt_share'], rotor_j=j['motor']['rotor_j'] * x['rotor_share']))
    j['conf'] = {k: v * (x['kt_share'] if k.endswith(('.kp', '.kd')) else 1.) for k, v in j['conf'].items()}      # the drive believes the file's torque per ampere, so its stiffness is off by the same share
    _, a = scene.execute('step', 'knee1', joints=[j]); t = a['t']; m = t >= .1; e = a['truth/left_knee/q_rad'] - a['seen/left_knee/ask_rad']; out = dict(follow_mrad=1e3 * float(np.sqrt(np.nanmean(e[m]**2))), worst_mrad=1e3 * float(np.nanmax(np.abs(e[m]))))
    w = scene.read('touch'); _, a = scene.execute('touch', 'knee1', joints=[j], scene=w | dict(law=dict(w.get('law', {}), k=x['pad_n_m']))); f = a['truth/body/push_x_n']; t = a['t']
    out |= dict(steady_push_n=float(f[(t >= 1.) & (t <= 1.18)].mean()), peak_push_n=float(f[t > .1].max())); s = load.scenario(scene.HERE / 'scenarios/touch.toml')['args'] | dict(stiffness=dict(left_knee=GENTLE), guard_rad=.3)
    _, a = scene.execute('touch', 'knee1', joints=[j], scene=w | dict(law=dict(w.get('law', {}), k=x['pad_n_m'])), change=dict(args=s)); f = a['truth/body/push_x_n']; t = a['t']; return out | dict(gentle_push_n=float(f[(t >= 1.) & (t <= 1.18)].mean()), gentle_peak_n=float(f[t > .1].max()))


def heat(amps, rth, r=HEAT['r_ohm'], a=HEAT['copper']):
    """Final warming of the winding above the air, standing still. amps: peak phase. Copper resists more as it warms: dT = Rth x P x (1 + a dT)."""
    p = rth * 1.5 * amps**2 * r; return p / (1 - a * p) if a * p < 1 else math.inf


def second(rise1, amps1, amps2, a=HEAT['copper']):
    """The first hold gives Rth; the second must follow. No unknown is left."""
    p = rise1 / (1 + a * rise1) * (amps2 / amps1)**2; return p / (1 - a * p) if a * p < 1 else math.inf


def stop_us(gates, l=STOP['l_h'], i=STOP['amps'], v=STOP['volts']): return gates + 1e6 * l * i / (2 / 3 * v)


def work(limit=40):
    W.mkdir(parents=True, exist_ok=True); t0 = time.time()
    for i in range(DRAWS):
        if time.time() - t0 > limit: return 3
        p = W / f'{i}.json'
        try: os.close(os.open(p, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        x = pick(np.random.default_rng([i, 91])); p.write_text(json.dumps(dict(i=i, x=x, y=simulate(x))))
    return 0


def freeze():
    rows = [json.loads((W / f'{i}.json').read_text()) for i in range(DRAWS)]; mid = simulate({k: v[1] for k, v in SPREAD.items()}); q = lambda k: np.percentile([r['y'][k] for r in rows], (2.5, 97.5)); P = {}
    def add(name, lo, mid, hi, unit, kind, basis, wrong, change): P[name] = dict(low=round(float(lo), 5), likely=round(float(mid), 5), high=round(float(hi), 5), unit=unit, kind=kind, basis=basis, outside_means=wrong, then_change=change)
    f = lambda v: v['fric_fixed_nm'] + v['fric_load'] * 2.4; c = [{k: v[i] for k, v in SPREAD.items()} for i in range(3)]
    add('friction_nm', f(c[0]), f(c[1]), f(c[2]), 'N.m at the output, holding 2.4 N.m', 'published spread', SPREAD['fric_fixed_nm'][4], 'this gear is unlike every gear we found', 'gear numbers in joints.toml, then every force result that used them')
    add('play_rad', *SPREAD['backlash_rad'][:3], 'rad at the output', 'published spread', SPREAD['backlash_rad'][4], 'same', 'gear numbers, then the contact studies')
    add('stiffness_nm_rad', *SPREAD['k_nm_rad'][:3], 'N.m/rad at the output', 'published spread', SPREAD['k_nm_rad'][4], 'same', 'gear numbers. Below 500 the drive\'s own stiffness setting no longer decides: lower the robot\'s stiffness plans')
    for k in METRICS: a, b = q(k); add(k, a, mid[k], b, 'N' if k.endswith('_n') else 'mrad', f'our simulation, {DRAWS} made-up joints, middle 95 %', METRICS[k], 'the inputs or the simulation: the narrow prediction tells which', 'nothing yet: measure the gear, then use the narrow prediction')
    add('heat_c', *(heat(HEAT['amps'], r) for r in HEAT['rth']), 'C above air at the winding, 10 A peak held still until steady', 'estimate', HEAT['why'], 'our guess of the motor\'s cooling', 'thermal resistance in the motor library, then every continuous-torque claim')
    add('reset_stop_us', *(stop_us(g) for g in STOP['gates_us']), 'us from reset pin low to motor current under a tenth', 'our simulation and hand calculation', STOP['why'], 'our reading of the stop circuit. Above 1000 us it fails MEASURE.md test 3', 'the stop plan: do not rely on the reset pin until explained')
    out = dict(schema=1, made_utc=now(), label='prediction, made before any hardware exists. Not a measurement', joint='openstack/demo/robots/knee1: moteus n1, mj5208, 9:1 planetary. Another motor or gear needs a new prediction',
               command='studies/firstjoint/predict.sh', blind=P, likely_inputs={k: v[1] for k, v in SPREAD.items()}, spread={k: dict(low=v[0], likely=v[1], high=v[2], unit=v[3], source=v[4]) for k, v in SPREAD.items()},
               narrow=dict(rule='Give the simulator the measured gear, motor and pad, each with its range. Run 24 draws inside those ranges. The result must fall in the draws\' whole span, widened by the margin.', draws=24,
                           margin=dict(follow_mrad=1.5, worst_mrad=3., steady_push_n=1., peak_push_n=8., gentle_push_n=.5, gentle_peak_n=4.), margin_share=dict(follow_mrad=.1, worst_mrad=.1, steady_push_n=.1, peak_push_n=.25, gentle_push_n=.1, gentle_peak_n=.15), heat_share=.15, useless_if_wider_than=dict(follow_mrad=8., worst_mrad=16., steady_push_n=6., peak_push_n=40., gentle_push_n=4., gentle_peak_n=30.),
                           why='design choices: what would change a decision in this project, and the simulator\'s own known error. Fixed now so they cannot be fitted later',
                           then_change=dict(follow_mrad='drive loop or friction law in openstack/twin/joint.hpp: distrust simulated tracking and force control', worst_mrad='rotor and leg inertia, then the friction law', steady_push_n='play and friction at standstill: every simulated gentle-force result, including the case for quieter current sensing', peak_push_n='contact law in openstack/robot/body.cpp: every simulated impact and grip', gentle_push_n='friction at standstill: every simulated gentle-force result', gentle_peak_n='friction while moving: the same', heat_2_c='the cooling model: size motors from measured holds only')),
               simulator=files())
    out['sha256'] = digest(out); (HERE / 'predictions.json').write_text(json.dumps(out, indent=1) + '\n'); return out


def narrow(bench, pred, seed=5):
    """bench: {'gear': {name: [value, low, high]} for all keys of SPREAD, 'heat_1': [amps, C], 'heat_2_amps': A, 'made_utc'}. -> spans to beat."""
    miss = [k for k in SPREAD if k not in bench['gear']]
    if miss: raise SystemExit(f"measure these first: {', '.join(miss)}")
    g = np.random.default_rng(seed); R = pred['narrow']; got = [simulate({k: v[0] for k, v in bench['gear'].items()})] + [simulate({k: float(g.uniform(v[1], v[2])) for k, v in bench['gear'].items()}) for _ in range(R['draws'] - 1)]; out = {}
    for k in METRICS:
        a, b = (f(y[k] for y in got) for f in (min, max)); e = max(R['margin'][k], R['margin_share'][k] * got[0][k]); out[k] = dict(low=a - e, likely=got[0][k], high=b + e, useful=b - a + 2 * e <= R['useless_if_wider_than'][k])
    if 'heat_1' in bench: h = second(bench['heat_1'][1], bench['heat_1'][0], bench['heat_2_amps']); out['heat_2_c'] = dict(low=h * (1 - R['heat_share']), likely=h, high=h * (1 + R['heat_share']), useful=True)
    r = dict(made_utc=now(), blind_sha256=pred['sha256'], bench=bench, spans=out, simulator=files()); r['sha256'] = digest(r); return r


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['work']: sys.exit(work())
    if a == ['freeze']: r = freeze(); [print(f"{k:18s} {v['low']:>10g} {v['likely']:>10g} {v['high']:>10g}  {v['unit']}") for k, v in r['blind'].items()]; print('sha256', r['sha256'])
    elif a[:1] == ['narrow']:
        from .score import blind
        r = narrow(json.loads(Path(a[1]).read_text()), blind()); Path(a[2]).write_text(json.dumps(r, indent=1) + '\n'); print(json.dumps(r['spans'], indent=1), '\nsha256', r['sha256'], '\nWrite this number down with today\'s date BEFORE the step, touch and second heat tests.')
    else: sys.exit(__doc__)
