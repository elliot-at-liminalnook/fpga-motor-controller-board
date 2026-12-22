"""The numbers in docs/independent-commercial/topics/BALANCE.md. SPDX-License-Identifier: MIT. OUR SIMULATION, on "confirmation" robots the gains never saw.
    bin/light python3 -B -m independent.commercial.openstack.balance.study PART SHARE OF      # one share of a part's jobs, into build/
    bin/light python3 -B -m independent.commercial.openstack.balance.study join                # all shares into results.json
"""
import json, sys, time
import numpy as np
from . import DIRECT, ERR, GAINS, IMU, LINK, PERFECT, PUSH_T, HERE, WORK, Stand
SMOOTH = dict(fric_fixed_nm=0., fric_load=0., backlash_rad=0.); C = lambda n: [('confirmation', i) for i in range(13, n + 13)]      # 1 to 12 were spent on earlier runs, first_try.json
LEGS = 'hip_yaw hip_roll hip_pitch knee ankle_pitch ankle_roll'.split()
NEEDS = {'as built': {}, 'perfect sensor': dict(imu=PERFECT), 'sensor never zeroed': dict(imu=dict(levelled=False)), 'sensor noise x10': dict(imu=dict(gyro_noise=10 * IMU['gyro_noise'], acc_noise_xy=10 * IMU['acc_noise_xy'], acc_noise_z=10 * IMU['acc_noise_z'])),
         'gears without friction or play': dict(ideal_drive=SMOOTH, gains=dict(rest0=20., rest1=21.), push_t=24.), '100 messages a second': dict(hz=100.), '250 messages a second': dict(hz=250.), '1000 messages a second': dict(hz=1000.), 'messages instant': dict(link=DIRECT), '10% of messages lost': dict(link=dict(loss=.1)),
         **{f'drive answers {x} ms later': dict(err=dict(late=x / 1e3)) for x in (5, 10, 20, 40)}, **{f'torque scale wrong by {x}% (1 sigma)': dict(err=dict(gain=x / 100)) for x in (10, 40)},
         **{f'torque offset {x} N.m (1 sigma)': dict(err=dict(off=x)) for x in (.5, 1., 2.)}, **{f'torque noise {x} N.m rms': dict(err=dict(noise=x)) for x in (.5, 1., 2.)}, 'drive answers 2 ms later': dict(err=dict(late=.002))}
WHEN = (6., 6.3, 6.6)                                                 # moments of the shove, s. Perfect gears never damp the first rocking, so that robot waits 20 s before its gyro is zeroed
T0 = 6.; SEEN = .05; BRAKE = .02                            # a drive hangs at 6 s, is noticed 50 ms later. A brake grips 20 ms after that with 7 N.m at the joint: estimates, docs/independent-commercial/topics/PACKAGE.md
ACTS = {'nothing': [], 'this joint limp': [('off', 0)], 'this joint shorted': [('short', 0)], 'this joint braked': [('off', 0), ('brake', 0)], 'joint limp, the rest held stiff, balance off': [('off', 0), ('hold', 1)], 'joint braked, the rest held stiff, balance off': [('off', 0), ('brake', 0), ('hold', 1)],
        'whole robot limp': [('off', 1)], 'whole robot shorted': [('short', 1)], 'whole robot braked': [('off', 1), ('brake', 1)]}


def loss(joint, act, u, kind='hung', value=0., seen=SEEN, grip=7., h=1e-4):
    ev = [(T0, kind, joint, value)] + [(T0 + seen + (BRAKE if k == 'brake' else 0), k, None if all_ else joint, grip / 9 if k == 'brake' else 0.) for k, all_ in ACTS[act]]; ev.sort(key=lambda e: e[0])
    s = Stand('balance', 500., u, events=ev, h=h); down = s.run(T0 + 4.); z = s.state(); return dict(down=int(down), after_s=round(z['t'] - T0, 3), tilt=round(z['tilt_max'], 3), touch_m_s=round(z['v_touch'], 2))


SLIPS = (('hung', 0.), ('jump', .45), ('jump', -.45)); LATE = (0., .25, .5, 1., 2., 3.); ZEROS = (0., 3., 9., 17.5)                # drive answers, ms late. Joint zeros wrong by, mrad (1 sigma): 17.5 is one degree


def ahead(s): s.settle(); z = s.state(); return z['cx'] - z['fx']      # weight ahead of the middle of the ankles just before the shove, m


def same_stance(u, when):
    """Stiff joints, leaned until the weight stands where the balance program holds it in the same robot at the same moment, within 1 mm. -> lean and both places, m"""
    want = ahead(Stand('balance', 500., u, push_t=when)); seen = []; x = .010
    for _ in range(8):
        got = ahead(Stand('stiff', 500., u, push_t=when, lean_m=x)); seen.append((abs(got - want), x, got))
        if seen[-1][0] < 1e-3: break
        x += .8 * (want - got)
    _, x, got = min(seen); return x, want, got


def jobs(part):
    if part == 'push': return [dict(mode=m, hz=hz, unit=u, angle=a) for u in C(6) for m in ('stiff', 'balance') for hz in (250., 500.) for a in (0, 45, 90, 135, 180)]
    if part == 'climb': return [dict(j, when=t) for j in jobs('push') if j['hz'] == 500. for t in WHEN]
    if part == 'step': return [dict(what=k, unit=('development', i), angle=a) for k in ('stiff', 'as built', 'drive answers 2 ms later', 'drive answers 5 ms later', 'torque noise 1.0 N.m rms') for i in (1, 2, 3) for a in (0, 180)]      # is 100 us a fine enough time step?
    if part == 'lean': return [dict(lean_mm=x, unit=u, angle=a) for u in C(6) for x in (5, 10) for a in (0, 90, 180)]
    if part == 'stand': return [dict(mode=m, unit=u) for u in C(6) for m in ('stiff', 'balance')]      # a minute with no push at all
    if part == 'steady': return [dict(mode=m, unit=u, angle=a) for u in C(4) for m in ('stiff', 'balance') for a in (0, 90, 180)]
    if part == 'needs': return [dict(what=k, unit=u, angle=a, when=t) for k in NEEDS for u in C(4) for a in (0, 180) for t in WHEN[:2]]
    if part == 'loss': return [dict(joint='left_' + j, act=a, unit=u, kind=k) for k in ('hung', 'jump') for j in LEGS + (['sh_pitch'] if k == 'hung' else []) for a in ACTS for u in C(4)]
    if part == 'seen': return [dict(act=a, unit=u, seen_ms=x) for a in ('this joint braked', 'joint braked, the rest held stiff, balance off', 'whole robot braked') for x in (2, 10, 20, 50) for u in C(4)]      # how soon must a false knee angle be noticed
    # added after a review
    if part == 'stance': return [dict(unit=u, when=t) for u in C(6) for t in WHEN]                                  # stiff joints at the balance program's own stance
    if part == 'late': return [dict(late_ms=x, unit=u, angle=a, when=t) for x in LATE for u in C(4) for a in (0, 180) for t in WHEN[:2]]
    if part == 'grip': return [dict(grip=g, kind=k, value=v, joint='left_' + j, unit=u) for g in (7., 5., 4., 3., 2.) for k, v in SLIPS for j in LEGS for u in C(4)]
    if part == 'fine': return [dict(act=a, kind=k, value=v, joint='left_' + j, unit=u) for a in ('joint braked, the rest held stiff, balance off', 'whole robot limp', 'whole robot shorted', 'whole robot braked') for k, v in SLIPS for j in LEGS for u in C(2)]      # half the time step
    if part == 'zero': return [dict(zero_mrad=z, mode=m, unit=u, angle=a) for z in ZEROS for m in ('stiff', 'balance') for u in C(4) for a in (0, 180)]
    if part == 'shift': return [dict(unit=u, to_mm=y) for u in C(4) for y in (25, 50, 70, 85)]
    raise SystemExit('parts: stand step push climb lean steady needs loss seen shift stance late grip fine zero join')


def do(part, j):
    if part == 'push': return dict(ns=Stand(j['mode'], j['hz'], j['unit']).largest(j['angle'], 0., 8., .125))
    if part == 'climb': return dict(ns=Stand(j['mode'], j['hz'], j['unit'], push_t=j['when']).climb(j['angle']))
    if part == 'step': return {f'ns_{int(h * 1e6)}us': Stand('stiff' if j['what'] == 'stiff' else 'balance', 500., j['unit'], h=h, **NEEDS.get(j['what'], {})).largest(j['angle'], 1., 5., .25) for h in (1e-4, 5e-5, 2.5e-5)}
    if part == 'lean': return dict(ns=Stand('stiff', 500., j['unit'], lean_m=j['lean_mm'] / 1e3).climb(j['angle']))
    if part == 'stand': s = Stand(j['mode'], 500., j['unit']); s.trace(200); down = s.run(66.); r = s.rows(); x = 1e3 * r['cx'][r['t'] > 6.]; return dict(down=int(down), wander_mm=round(float(np.ptp(x)), 1), at_mm=round(float(x[-1]), 1))
    if part == 'steady': return dict(n=Stand(j['mode'], 500., j['unit']).largest(j['angle'], 0., 64., 2., lasts=2., after=1.5) / 2)
    if part == 'needs': return dict(ns=Stand('balance', **dict(hz=500., unit_=j['unit'], push_t=j['when']) | NEEDS[j['what']]).largest(j['angle'], 0., 8., .25))
    if part == 'loss': return loss(j['joint'], j['act'], j['unit'], j['kind'], .45 if j['kind'] == 'jump' else 0.)
    if part == 'seen': return loss('left_knee', j['act'], j['unit'], 'jump', .45, j['seen_ms'] / 1e3)
    if part == 'stance': lean, want, got = same_stance(j['unit'], j['when']); s = Stand('stiff', 500., j['unit'], push_t=j['when'], lean_m=lean); return dict(lean_mm=round(1e3 * lean, 2), balance_mm=round(1e3 * want, 2), stiff_mm=round(1e3 * got, 2), ns={str(a): s.climb(a) for a in (0, 45, 90, 135, 180)})
    if part in ('late', 'zero'):
        s = Stand('balance', 500., j['unit'], push_t=j['when'], h=5e-5, err=dict(late=j['late_ms'] / 1e3)) if part == 'late' else Stand(j['mode'], 500., j['unit'], zero=j['zero_mrad'] / 1e3)
        return dict(own=0, ns=s.climb(j['angle'])) if s.settle() else dict(own=1, ns=0.)                         # own: fell before any push
    if part == 'grip': return loss(j['joint'], 'whole robot braked', j['unit'], j['kind'], j['value'], grip=j['grip'])
    if part == 'fine': return loss(j['joint'], j['act'], j['unit'], j['kind'], j['value'], h=5e-5)
    s = Stand('balance', 500., j['unit']); s.settle(); y = 0.; t = PUSH_T                          # 25 mm a second, then hold for 1.5 s
    while y < j['to_mm'] / 1e3 - 1e-9: y += .0005; t += .02; s.aim(GAINS['x0'], y); down = s.run(t); 
    s.trace(); down = s.run(t + 1.5); r = s.rows(); k = r['t'] > t + .5; return dict(down=int(down), left_share=round(float(np.mean(.5 + r['py'][k] / .18)), 3), weight_mm=round(1e3 * float(np.mean(r['cy'][k])), 1), tilt=round(s.state()['tilt'], 4))


if __name__ == '__main__':
    part = sys.argv[1]
    if part == 'join':
        out = {}
        for p in ('stand', 'step', 'push', 'climb', 'lean', 'steady', 'needs', 'loss', 'seen', 'shift', 'stance', 'late', 'grip', 'fine', 'zero'):
            rows = [r for f in sorted(WORK.glob(f'{p}-*.jsonl')) for r in map(json.loads, f.read_text().splitlines())]; n = len(jobs(p)); print(p, len(rows), 'of', n); out[p] = sorted(rows, key=lambda r: r['k'])
        (HERE / 'results.json').write_text(json.dumps(dict(label='our simulation; no hardware', command='see study.py', gains=GAINS, sensor=IMU, link=LINK, parts=out), indent=0).replace('\n"', '"').replace(',\n', ', ')); sys.exit()
    a, b = int(sys.argv[2]), int(sys.argv[3]); f = WORK / f'{part}-{a}of{b}.jsonl'; have = {json.loads(x)['k'] for x in f.read_text().splitlines()} if f.exists() else set(); end = time.time() + 105
    with f.open('a') as o:
        for k, j in enumerate(jobs(part)):
            if k % b != a or k in have: continue
            if time.time() > end: print('more to do'); sys.exit(3)
            o.write(json.dumps(dict(k=k, **j, **do(part, j))) + '\n'); o.flush()
    print('done')
