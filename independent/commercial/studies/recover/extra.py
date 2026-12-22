"""Why each rule is there, and what did not work. Robots used for choosing (selection 40 to 51), not the 40 scored ones. SPDX-License-Identifier: MIT

    RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.studies.recover.extra PART      (from the repository root)
Parts of the first program: which-0 which-1 steer brake half hard-0 hard-1 hard-2 simple -> results/extra-PART.json. Their stored files were made before the review. Rows with a
frozen sensor in brake and hard-2 used a check that read the simulation's fault flag, so part `freeze` replaces them.
Parts with the corrected rules: freeze zero size bottom unknown limp why slowslip
"""
import json, math, sys
from . import runs as R, robot as P
def new(**k): return dict(rules=R.RULE | k, joints=R.STIFF)
def tally(v): return dict(up=sum(x['up'] for x in v), finished=sum(x['finished'] for x in v), of=len(v), runs=[{k: x[k] for k in ('up', 'finished', 'tilt', 'stops')} for x in v])
U = [('selection', i) for i in range(40, 52)]
def which(n):
    """Knee slips while lowering, with only one of the two sensor checks in the drive."""
    o = {}; name, k = (('step check only', dict(vote=0.)), ('voltage check only', dict(jump=0.)))[n]
    for t, d in ((.5, 0.), (-.25, 0.), (.5, .02), (-.25, .1)): o[f'{name}, slip {t:+g} over {d:g} s'] = tally([R.slip('deep crouch', 'left_knee', t, u, new(**k), after=1.5, slip_s=d) for u in U])
    return o
def steer(): return {f'three lifts of 1 kg, steer {k:g}': tally([R.run('three lifts of 1 kg', u, dict(rules=R.RULE | dict(steer=k), joints=j), after=1.) for u in U[:6]]) for k, j in ((0., R.leg()), (5., R.leg()))}
def brake():
    """A knee whose motor sensor freezes: reset the drive at once, or when the brakes grip. Both 400 and 800 N.m/rad."""
    return {f'knee sensor freezes, {n}, {m}': tally([R.run('deep crouch', u, dict(rules=R.RULE | dict(gentle=g), joints=j), [(.5, 'frozen', 'left_knee')], after=1.5) for u in U]) for g, n in ((0, 'reset at once'), (1, 'reset when the brakes grip')) for m, j in ((400, R.leg()), (800, R.STIFF))}
def half():
    """The host's figure for each gear's stiffness is wrong by up to 10%. What if it uses the catalogue's figure for every gear, or half the trim?"""
    return {f'{R.ONE}, trim {k:g}': tally([R.run(R.ONE, u, new(trim=k)) for u in U]) for k in (.5, 1.5)}
def hard(n):
    """Looking for the edge: worse trouble than the 40 robots met."""
    b = lambda *k: [(.25, 'bus', x) for x in k]; deep = 'deep crouch'; q = 2 * R.TURN['heavy']; w = 1.5; R.JOBS['very fast crouch'] = (R.crouch(.4), 0., None); R.JOBS['deep crouch, 2 kg in the left hand'] = (R.crouch(1.), 2., 0.)
    jobs = [{'knee slips slowly at the bottom of the deep crouch, +0.5 over 0.02 s': (deep, [(1.15, 'jump', 'left_knee', .5 * q)], dict(slip_s=.02)), 'the same, -0.5 over 0.1 s': (deep, [(1.15, 'jump', 'left_knee', -.5 * q)], dict(slip_s=.1)), 'the same, +0.25 over 0.1 s': (deep, [(1.15, 'jump', 'left_knee', .25 * q)], dict(slip_s=.1)), 'the same, -0.25 over 0.02 s': (deep, [(1.15, 'jump', 'left_knee', -.25 * q)], dict(slip_s=.02))},
            {'both leg buses lost in a fast crouch': ('fast crouch', b(0, 1), {}), 'all four buses lost in a fast crouch': ('fast crouch', b(0, 1, 2, 3), {}), 'crouch with 0.4 s each way': ('very fast crouch', [], {}), 'deep crouch, 2 kg in the left hand': ('deep crouch, 2 kg in the left hand', [], {})},
            {'knee slips one whole turn slowly, over 0.3 s': (deep, [(.4, 'jump', 'left_knee', q)], dict(slip_s=.3)), 'both knees slip at once, +0.5': (deep, [(.5, 'jump', 'left_knee', .5 * q), (.5, 'jump', 'right_knee', .5 * q)], {}), 'knee drive hangs in a fast crouch': ('fast crouch', [(.25, 'hung', 'left_knee')], {}), 'knee motor sensor freezes in a fast crouch': ('fast crouch', [(.25, 'frozen', 'left_knee')], {})}][n]
    return {f'{k}, {m}': tally([R.run(j, u, how, ev, after=w, **x) for u in U]) for k, (j, ev, x) in jobs.items() for m, how in (('new', R.NEW),) + ((('now', R.NOW),) if n else ())}
def simple():
    """Is the agreed stopping path needed once the joints are stiff and the twist is added? Everything but that path, at other moments and when the host itself dies."""
    k = new(do=0, keepff=0, timeout=.05, slow=(100., 100.)); c = [('leg bus lost', 'fast crouch', .15, 1), ('leg bus lost', 'fast crouch', .95, 1), ('leg bus lost', R.ONE, .6, 1), ('all four buses lost', 'fast crouch', .25, 4)]
    return {f'{w}, {j}, {t:g} s, {n}': tally([R.run(j, u, h, [(t, 'bus', (i % 2 if m == 1 else x)) for x in range(m)], after=1.5) for i, u in enumerate(U)]) for w, j, t, m in c for n, h in (('without the path', k), ('with it', R.NEW))}
V = [('selection2', i) for i in range(60, 80)]
def now2(z=R.ZERO, **k): return dict(R.NEW2, rules=R.RULE2 | dict(zero=z) | k)
def freeze():
    """A frozen knee sensor, now that the drive has to see the freeze for itself: a reading that stays the same although the rotor should have passed three marks."""
    return {f'knee sensor freezes, {j}, {n}': tally([R.run(j, u, h, [(t, 'frozen', 'left_knee')], after=1.5) for u in V]) for j, t in (('deep crouch', .5), ('fast crouch', .25)) for n, h in (('corrected rules', now2()), ('present rules', R.NOW))}
def zero():
    """How wrong may the drive's current sensors be at zero before the voltage check moves a healthy angle? Healthy crouches only."""
    o = {}
    for z in (0., .5, 1., 1.5):
        v = [R.run(j, u, now2(z), after=.5, trace=4000) for u in V for j in ('deep crouch', 'fast crouch')]; f = [max([abs(a) * 20 for a in x['robot'].noticed()['drive'].values()] or [0.]) for x in v]
        o[f'zero error up to {z:g} A'] = tally(v) | dict(false=sum(a > 0 for a in f), largest_shift_rad=max(f), top=max(x['top'] for x in v))
    return o
def size():
    """The smallest slips: is there still a size that is missed and fells the robot? One size per row, half of the robots each way."""
    return {f'knee slips {s:g} turn over 0.02 s, {n}': tally([R.run('deep crouch', u, h, [(.5, 'jump', 'left_knee', (-1)**k * s * 2 * R.TURN['heavy'])], slip_s=.02, after=1.5) for k, u in enumerate(V)]) for s in (.09, .11, .13, .15, .17) for n, h in (('corrected rules', now2()), ('first rules', dict(R.NEW, rules=R.RULE | dict(zero=R.ZERO))))}
def bottom():
    """The leg stands still at the bottom of the deep crouch, so the motor makes no voltage when the slip comes."""
    return {f'knee slips {s:+g} turn over {d:g} s at the bottom, {n}': tally([R.run('deep crouch', u, h, [(1.15, 'jump', 'left_knee', s * 2 * R.TURN['heavy'])], slip_s=d, after=1.5) for u in V]) for s, d in ((.5, .02), (-.5, .1), (.25, .1), (-.25, .02)) for n, h in (('corrected rules', now2()), ('first rules', dict(R.NEW, rules=R.RULE | dict(zero=R.ZERO))))}
def unknown(): return {f'plan thinks the hands are empty, {m:g} kg in the left hand, {j}': tally([R.run(j, u, now2(), hold=(m, 0.)) for u in V]) for m in (.25, .5, 1.) for j in ('deep crouch', 'slow crouch')}
def limp(): return {f'knee goes limp, {j}, {n}': tally([R.run(j, u, h, [(t, 'off', 'left_knee')], after=1.5) for u in V]) for j, t in (('fast crouch', .25), ('deep crouch', .5), ('stand', .3)) for n, h in (('corrected rules', now2()), ('present rules', R.NOW))}
def why():
    """What holds the one-handed crouch up: time, friction or the lean? No fault."""
    first = dict(R.NEW, rules=R.RULE | dict(zero=R.ZERO)); o = {f'{n}, {j}': tally([R.run(j, u, h) for u in V]) for j, n, h in ((R.ONE, 'first rules', first), ('slow crouch, 1 kg in the left hand', 'first rules', first), ('slow crouch, 1 kg in the left hand', 'lean only, present rules otherwise', dict(R.NOW, lean=True)), ('slow crouch, 1 kg in the left hand', 'corrected rules', now2()))}
    keep = P.unit
    try: P.unit = lambda w, s=.5: (lambda q: q | dict(fric=0 * q['fric']))(keep(w, s)); o |= {f'first rules, no friction in any gear, {j}': tally([R.run(j, u, first) for u in V]) for j in (R.ONE, 'slow crouch, 1 kg in the left hand')}
    finally: P.unit = keep
    return o
def slowslip():
    """The voltage check in a slow, loaded move, where the knee makes less voltage than the check wants to see. Half of the robots slip each way."""
    return {f'knee slips {s:g} turn over 0.02 s, {j}, corrected rules': tally([R.run(j, u, now2(), [(at, 'jump', 'left_knee', (-1)**k * s * 2 * R.TURN['heavy'])], slip_s=.02, after=1.) for k, u in enumerate(V)]) for s in (.18, .5) for j, at in (('deep crouch', .5), ('slow crouch', 1.5))}
if __name__ == '__main__':
    a = sys.argv[1]; f, _, n = a.partition('-'); o = globals()[f](*([int(n)] if n else [])); (R.OUT / f'extra-{a}.json').write_text(json.dumps(dict(label='our simulation', command=f'RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.studies.recover.extra {a}', results=o), indent=0, default=float) + '\n')
    for k, v in o.items(): print(k, v['up'], v['finished'], v['of'])
