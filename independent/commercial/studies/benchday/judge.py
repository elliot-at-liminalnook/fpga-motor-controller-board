"""From the stored recordings to values, refusals and a verdict. Reads steps.npz, readings.json, marks.json and the locked prediction, nothing else. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.benchday.judge FOLDER

Answers: PASS (all parts as labelled), STOP (something is wrong, with at most three suspects) or CANNOT TELL. A value that is stated is meant to hold within its range; what could not be measured is left out and named."""
import hashlib, json, math, sys, warnings
from pathlib import Path
import numpy as np
from . import fits, kit
from .steps import NAME
HERE = Path(__file__).resolve().parent; MARKS = json.loads((HERE / 'marks.json').read_text()); LOCKED = HERE.parents[1] / 'joint/predictions/first-heavy-joint.json'; HAND_MM = 400.; WEAK_FIRST = ('turn', 'speed', 'joint')      # ways the first push can end when the closed brake gives way


def load(folder):
    z = np.load(Path(folder) / 'steps.npz', allow_pickle=False); r = Path(folder) / 'readings.json'; L = {}
    for k in z.files:
        if '.' in k: s, i = k.split('.'); L.setdefault(s, []).append(kit.Log(zip(kit.COLS, z[k])))
    return dict(zero=z['zero'].tolist(), why=json.loads(str(z['why'])), readings=json.loads(r.read_text()) if r.exists() else {}, made_by=str(z['made_by']), logs=L)


def mark(v, lo, hi): return 'CANNOT TELL' if not all(map(math.isfinite, v)) else 'PASS' if lo <= v[0] - v[1] and v[0] + v[1] <= hi else 'OUTSIDE' if v[0] + v[1] < lo or v[0] - v[1] > hi else 'CANNOT TELL'


def numbers(d):
    """All the fits that the finished steps allow -> values, alarms, facts."""
    L, why, zero = d['logs'], d['why'], d['zero']; v, a, fact = {}, {}, {}; done = lambda s: why.get(s, 'not done') is None and s in L; N, kt = NAME['ratio'], NAME['kt']
    volts = [x['volt'] for s in L.values() for x in s if len(x['t'])]
    if done('look'): u = L['look'][0]['volt']; a['volt_jumps_v'] = float(np.ptp(u)); fact['supply_v'] = float(np.median(u))
    if volts: u = np.concatenate(volts); fact['highest_v'] = float(u.max()); a['sag_v'] = fact.get('supply_v', float(np.median(u))) - float(np.percentile(u, .1))
    if done('winding') and (r := fits.winding(L['winding'][0])): v['r_ohm'] = r
    if 'first' in L and (done('first') or 'gear ratio' in str(why['first'])) and (r := fits.ratio(L['first'], zero)): v['ratio'] = r; fact['ratio_first'] = r[0]
    if done('first') and done('slow') and (r := fits.ratio(L['first'] + L['slow'], zero)): v['ratio'] = r
    moving = [x for s in ('slow', 'fast') if done(s) for x in L[s]]; good = 'ratio' in v and abs(v['ratio'][0] / N - 1) < .03
    if moving and 'r_ohm' in v:
        v['kt'] = fits.magnets(moving, v['r_ohm'])
        if good:
            kt = v['kt'][0]; S = fits.join([fits.smooth(x, zero, kt, N) for x in moving]); m = fits.mechanics(S, N); g = fits.gear(S, m['flange_zero'][0])
            v.update({k: m[k] for k in ('beta', 'f0', 'f1', 'arm_nm', 'arm_j') + (('rotor_j',) if done('fast') else ())}); v['beta'] = (v['beta'][0], math.hypot(v['beta'][1], v['beta'][0] * v['kt'][1] / kt)); v.update(play=g['play'], stiffness=g['stiffness']); a.update(left_nm=m['left_nm'], twist_left_rad=g['twist_left'], drag=abs(m['drag'][0]), bend=g['soft_at_low_load'])
            everything = moving + [x for x in L.get('close', []) if done('close')]; a['creep_rad'] = fits.shift(everything, zero, kt, N, g, m['flange_zero'][0]); fact['held_nm'] = float(np.nanmax([np.nanmax(np.abs(x['force'])) for x in everything]))
            if done('close') and (c := fits.closing(L['close'], kt, m['rotor_j'][0], m['f0'][0], m['f1'][0], N, m['arm_nm'][0])): v['brake_ms'] = c
            elif done('close'): fact['brake_later_than_ms'] = fits.watched(L['close'])
    if 'grip' in L and (r := fits.grip(L['grip'][0], v.get('kt', (kt, 0))[0], zero)) and (r['slipped'] or done('grip')): v['brake_nm'] = r['brake_nm']; fact['brake_slipped'] = r['slipped']
    elif why.get('winding') in WEAK_FIRST and (r := fits.grip(L['winding'][0], kt, zero, levels=True)) and r['slipped']: v['brake_nm'] = r['brake_nm']; fact['brake_slipped'] = True
    return v, a, fact


def brake_mark(v, slipped):
    m = MARKS['pass']['brake_nm']; k = mark(v, m['low'], m['high']); return k if slipped or k != 'OUTSIDE' else 'CANNOT TELL'      # held all we could push: nothing says it is weak


def suspects(d, v, a, fact, marks):
    """Every sign of trouble -> (what was seen, suspects). Order: the sign that explains the others first."""
    why = d['why']; out = []; P = MARKS['alarms']; bad = lambda k: marks.get(k) == 'OUTSIDE'
    if a.get('volt_jumps_v', 0) > P['volt_jumps_v']['most'] or a.get('sag_v', 0) > P['sag_v']['most']: out.append(('the supply voltage moves', ['noisy supply']))
    if why.get('look') is not None: out.append(('no proper answer: ' + str(why['look']), ['wiring']))
    weak = fact.get('brake_slipped') and marks.get('brake_nm') == 'OUTSIDE'
    if weak: out.append(('the closed brake slipped', ['weak brake']))
    elif why.get('winding') is not None and 'not done' not in why['winding']: out.append(('winding step ended: ' + why['winding'], ['wiring', 'swapped lead']))
    stopped = lambda s: why.get(s) is not None and 'not done' not in why[s]
    ends = lambda s: stopped(s) and 'gear ratio' not in why[s]
    if ends('first'): out.append(('first move ended: ' + why['first'], ['swapped lead', 'brake does not open', 'loose magnet']))
    if bad('ratio') or ('ratio' in v and abs(v['ratio'][0] / NAME['ratio'] - 1) >= .03 and v['ratio'][1] < .03 * NAME['ratio']): out.append((f"motor turns {v['ratio'][0]:.1f} times for one joint turn", ['wrong gear']))
    elif 'gear ratio' in str(why.get('first')): out.append(('the joint follows the motor unevenly', ['other form', 'slipping coupling', 'wrong gear']))
    elif not stopped('first') and why.get('first', '') is None and ('ratio' not in v or v['ratio'][1] >= .03 * NAME['ratio']): out.append(('the joint does not follow the motor', ['slipping coupling', 'swapped lead']))
    if a.get('creep_rad', 0) > P['creep_rad']['most']: out.append((f"motor side and joint side moved {1e3 * a['creep_rad']:.0f} mrad against each other", ['slipping coupling', 'loose magnet']))
    if bad('kt'): out.append(('torque per ampere is off', ['weak magnets', 'loose magnet']))
    if bad('beta'): out.append(('the drive and the flange disagree about torque, and the flange weighs the arm right', ['drive misreads', 'loose magnet']) if flange_ok(v) else ('flange and motor disagree about torque, and the flange weighs the arm wrong', ['bent flange', 'loose magnet']))
    if bad('brake_nm') and not fact.get('brake_slipped'): out.append(('brake too weak', ['weak brake']))
    if bad('brake_ms'): out.append(('brake too slow or too quick', ['slow brake']))
    if fact.get('brake_later_than_ms', 0) > MARKS['pass']['brake_ms']['high']: out.append((f"the brake had not gripped {fact['brake_later_than_ms']:.0f} ms after its coil went off", ['slow brake']))
    if bad('play'): out.append(('too much play', ['wide play']))
    for s in ('slow', 'fast', 'close', 'grip'):
        if stopped(s) and not (s == 'grip' and weak): out.append((f'step {s} ended: {why[s]}', ['loose magnet', 'slipping coupling', 'other form']))
    form = [k for k in ('left_nm', 'twist_left_rad', 'drag') if a.get(k, 0) > P[k]['most']] + (['bend'] if 'bend' in a and not P['bend']['low'] <= a['bend'] <= P['bend']['high'] else []) + [k for k in ('stiffness', 'f0', 'f1', 'rotor_j') if bad(k)]
    if form: out.append(('gear or friction does not behave like our model: ' + ', '.join(form), ['other form']))
    if bad('r_ohm'): out.append(('winding resistance is off', ['wiring']))
    return out


def flange_ok(v):
    """The arm is a known weight: weight x distance to its balance point. It tells which of the two instruments is wrong."""
    return 'arm_nm' in v and abs(v['arm_nm'][0] / NAME['arm_nm'] - 1) < MARKS['arm_weight']['share']


def withhold(v, marks, a):
    """Values that rest on an instrument or a model that has just been found wrong are not stated -> {value: reason}. Their marks still count as signs of trouble."""
    P = MARKS['alarms']; out = {}; form = any(a.get(k, 0) > P[k]['most'] for k in ('left_nm', 'twist_left_rad', 'drag')) or ('bend' in a and not P['bend']['low'] <= a['bend'] <= P['bend']['high'])
    if form: out.update(dict.fromkeys(('play', 'stiffness', 'f0', 'f1', 'beta'), 'gear or friction has another form than the fit'))
    if marks.get('beta') == 'OUTSIDE' and flange_ok(v): out.update(dict.fromkeys(('r_ohm', 'rotor_j', 'f0', 'f1', 'brake_nm', 'brake_ms'), 'flange and drive disagree, and these rest on the current the drive reports'))
    elif marks.get('beta') == 'OUTSIDE': out.update(dict.fromkeys(('arm_nm', 'arm_j', 'stiffness', 'f0', 'f1'), 'flange and motor disagree, and these rest on the flange'))
    if any(a.get(k, 0) > P[k]['most'] for k in ('volt_jumps_v', 'sag_v')): out['r_ohm'] = 'it comes from the power reading, and the supply was not steady'
    if a.get('creep_rad', 0) > P['creep_rad']['most']: out.update(dict.fromkeys(('play', 'stiffness'), 'motor side and joint side crept apart'))
    return {k: r for k, r in out.items() if k in v}


def may_lift(out):
    """Step 7 raises the arm. What holds it there must have been measured and passed: 'cannot tell' is not enough."""
    return out['answer'] != 'STOP' and all(out['marks'].get(k) == 'PASS' for k in MARKS['before_lifting']['parts'])


def readings(R):
    """The locked quantities, from what a bench can read. Hand positions are joint angle x 0.4 m."""
    v = {}; T = .75
    if not R: return v, []
    A = {k: np.array(r['angle'], float) for k, r in R.items() if r.get('angle')}; tripped = [k for k, r in R.items() if r.get('refused') or any(x[1] == 1 for x in r.get('answers', []) if x[0] > .06 and k not in ('stop', 'silent'))]
    if 'hold' in R and R['hold'].get('answers'): x = np.array(R['hold']['answers'], float); v['holding_current_a'] = float(x[x[:, 0] > .5, 2].mean())
    if 'plan' in A: x = A['plan']; k = x[:, 0] > .5; v['behind_plan_mm'] = HAND_MM * float(np.abs(x[k, 1] - x[k, 2]).max())
    for n, q in (('stop', 'planned_stop_mm'), ('silent', 'silent_mm')):
        if n in A: x = A[n]; k = x[:, 0] >= T; v[q] = HAND_MM * float(np.abs(x[k, 1] - np.interp(T, x[:, 0], x[:, 1])).max())
    if 'silent' in R: q = R['silent'].get('motor_wires_quiet_ms'); v['silent_off_ms'] = q if q is not None else math.inf
    if 'full' in R and R['full'].get('wires'): v['peak_v'] = float(np.array(R['full']['wires'], float)[:, 1].max())
    return v, tripped


def advice(out, r, tripped):
    """The rules of marks.json, overturn, written before the confirmation machines were drawn. Everything but silence is held against the drive only when the parts around it passed."""
    o = {x['id']: x['means'] for x in MARKS['overturn']}; clean = out['answer'] == 'PASS'; alone = {'the drive and the flange disagree about torque, and the flange weighs the arm right', 'winding resistance is off'}; m = out['marks']
    over = [o['never lets go']] * (r.get('silent_off_ms', 0) > 25) + [o['drive trips on healthy work']] * (clean and len(tripped) >= 2) + [o['cannot follow']] * (clean and r.get('behind_plan_mm', 0) > 25)
    seen = {x[0] for x in out['seen']}; form = {s for s in seen if s.startswith('gear or friction')}      # a wrong current also bends friction and inertia
    if m.get('beta') == 'OUTSIDE' and m.get('kt') == m.get('ratio') == 'PASS' and seen & alone and seen - form <= alone and 'drive misreads' in out['suspects']: over.append(o['drive reads current wrong'])
    if clean and not over and out.get('prediction') == 'WRONG': return ['No judgement yet: every part passed and the locked prediction is wrong. An estimate or our simulation is wrong, so do not order on the strength of it']
    return over or (['The advice to buy stands so far, on this one joint'] if clean and r else ['No judgement about the drive: ' + ('the readings of the locked prediction are missing' if clean else 'first put right ' + (', '.join(out['suspects']) or 'what could not be told'))])


def verdict(d):
    warnings.simplefilter('ignore'); v, a, fact = numbers(d); marks = {k: mark(v[k], m['low'], m['high']) if k in v else 'NOT MEASURED' for k, m in MARKS['pass'].items()}
    if 'brake_nm' in v: marks['brake_nm'] = brake_mark(v['brake_nm'], fact.get('brake_slipped'))
    why = suspects(d, v, a, fact, marks); held = withhold(v, marks, a); v = {k: x for k, x in v.items() if k not in held}; lost = [k for k, m in marks.items() if m != 'PASS']
    out = dict(evidence='measurement of one joint' if d['made_by'] == 'hardware' else f"PRACTICE, not a measurement (made by {d['made_by']})", values={k: [float(x) for x in y] for k, y in v.items()}, marks=marks, withheld=held, alarms=a, facts=fact, seen=[list(x) for x in why], answer='STOP' if why else 'CANNOT TELL' if lost else 'PASS')
    names = []; [names.append(s) for _, c in why for s in c if s not in names]; out['suspects'] = names[:3]; r, tripped = readings(d['readings']); lock = json.loads(LOCKED.read_text()); I = MARKS['locked']['instrument']; own = json.loads(LOCKED.read_text()); same = hashlib.sha256(json.dumps({k: x for k, x in own.items() if k != 'checksum'}, sort_keys=True).encode()).hexdigest() == own['checksum']
    out['locked'] = {k: dict(read=x, low=lock['predictions'][k]['low'], high=lock['predictions'][k]['high'], mark='inside' if lock['predictions'][k]['low'] - I[k] <= x <= lock['predictions'][k]['high'] + I[k] else 'OUTSIDE') for k, x in r.items()}; far = [k for k, x in out['locked'].items() if x['mark'] == 'OUTSIDE']
    out['prediction'] = 'REFUSED: the file was edited' if not same else 'not compared' if not r else 'WRONG' if len(far) > MARKS['locked']['outside_allowed'] else 'repeat the reading outside' if far else 'survived on this one joint'
    out['advice'] = advice(out, r, tripped); return out


if __name__ == '__main__': print(json.dumps(verdict(load(sys.argv[1])), indent=1, default=float))
