"""Electrical misses expressed as torque at a joint, beside the joint's friction. SPDX-License-Identifier: MIT
    bin/light python3 -m studies.faceoff.joints          # after run.py; writes results/joints.json
Conversion is arithmetic: miss_nm = amperes x torque constant x gear ratio. Friction at load T: fixed + share x T.
`held` runs the full bench with a gear: the output is attached to a very heavy mass, the current climbs to the target,
then descends to it. Half the difference is friction as the output sees it; the mean is what calibration can recover."""
import json
import sys
from bench import bm
from studies.faceoff import run, setups as su

# (label, gear preset, motor, load torque at the output in N.m: light and working). Loads are our choices.
CASES = [('direct-drive arm or gimbal', 'direct', 'P', 0., .02), ('cable-drive arm', 'cable', 'M83', 0., 5.), ('planetary leg or arm', 'planetary', 'M83', 0., 10.),
         ('planetary leg or arm', 'planetary', 'mj5208', 0., 3.), ('tendon finger', 'tendon', 'P', 0., .3), ('geared servo joint', 'spur_servo', 'P', 0., 3.), ('strain-wave arm', 'harmonic', 'mj5208', 0., 30.)]


def convert(gear, motor, amps, load):
    g = bm.JOINTS[gear]['gear'] or dict(ratio=1, fric_fixed_nm=0., fric_load=0.)
    return amps * bm.MOTORS[motor]['kt_nm_a'] * g['ratio'], g['fric_fixed_nm'] + g['fric_load'] * load


def held(b, motor='M83', gear='planetary', amps=12.):
    so, more = su.native(b, motor, run.picks()[b][motor], unit=0, stream='confirmation')
    out = []
    for start in (0., 1.4 * amps):
        cmds = [{'t': k * .002, 'mode': 'current', 'iq_a': start + (amps - start) * min(1, k / 100)} for k in range(101)]
        c = bm.case(so, motor, duration=.5, free=True, more=bm.merge(more, {**bm.joint(gear, load_j=1e5, rotor_j=bm.MOTORS[motor]['rotor_j']), 'commands': cmds, 'windows': [{'t0': .4, 't1': .5}]}))
        r = bm.run(c)
        if not r.ok:
            return dict(board=b, ok=0, why=r.err[:200])
        out.append((r.win()['iq'], r.win()['tout']))
    return dict(board=b, motor=motor, gear=gear, asked_a=amps, iq_up=out[0][0], iq_down=out[1][0], tout_up=out[0][1], tout_down=out[1][1], half_gap_nm=(out[1][1] - out[0][1]) / 2)


def table():
    rows, conf = [], [r for r in run.load('confirm') if r['tuning'] == 'tuned']
    q = lambda v, f: sorted(v)[min(len(v) - 1, int(f * len(v)))]
    for label, gear, m, light, work in CASES:
        for b in su.BOARDS:
            z = [r for r in conf if (r['board'], r['motor']) == (b, m)]
            if not z:
                continue
            cell = lambda key, f: [f(r['cur'][key]) for r in z if r['cur'][key].get('live')]
            hold, turn = cell('hold/fine', lambda c: abs(c['err'])), cell('turn/fine', lambda c: abs(c['err']))
            band, cold = cell('hold/fine', lambda c: c['band']), [abs(r['warm']['err']) for r in z if r['warm'].get('live')]
            if not (hold and turn):
                continue
            nm = lambda a: convert(gear, m, a, 0)[0]
            rows.append(dict(joint=label, gear=gear, motor=m, board=b, load_nm=work, worst_hold_nm=nm(max(hold)), worst_turn_nm=nm(max(turn)), wander_nm=nm(q(band, .5)), warm_nm=nm(max(cold)) if cold else None,
                             friction_light_nm=convert(gear, m, 0, light)[1], friction_work_nm=convert(gear, m, 0, work)[1]))
    return rows


if __name__ == '__main__':
    h = [run.clean(held(b)) for b in ('n1', 'c1', 'vesc6', 'reve_new')]
    for r in h:
        print(r)
    (run.RES / 'joints.json').write_text(json.dumps(dict(kind='unit conversion of confirm.json, plus full-bench runs with a gear (held)', command='bin/light python3 -m studies.faceoff.joints', held=h, rows=[run.clean(r) for r in table()]), indent=0) + '\n')
