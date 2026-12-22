"""Runs the draws, ranks the unknowns, pushes the judged inputs against us and writes results.json. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.shake.model        (from independent/commercial)
"""
import json, sys
import numpy as np
from . import model as M
N, SEED, BINS, SURE = 100000, 20261222, 20, 3.      # a choice counts as changed only where the better route leads by 3 standard errors
AXES = {      # what one test or answer settles, as one number per draw. The rest are the inputs themselves
    'c1 current noise': lambda v: np.hypot(M.noise(v)['stock'][0], M.noise(v)['stock'][1] / M.FIT['fast_per_slow']),
    'reset line and its fix': lambda v: 1. * ((v['reset_ok'] > .5) | (v['fix_ok'] > .5)),
    'hours for the revised finger board': lambda v: M.own_board(v, 'fork', 1, True, True)[0],
    'value of an hour, with waiting': M.price_hour,
    'Revision E hours': lambda v: M.own_board(v, 'custom', 3, False)[0],
    'hours for a changed copy': lambda v: M.own_board(v, 'fork', 3, False)[0],
    'nothing (control)': lambda v: np.random.default_rng(5).random(len(v['codes'])),      # must never change a choice
}
INSIDE = dict(codes='c1 current noise', before='c1 current noise', slow_share='c1 current noise', common='c1 current noise', reset_ok='reset line and its fix', fix_ok='reset line and its fix',
              sense_scope='hours for the revised finger board', hour_usd='value of an hour, with waiting', month_usd='value of an hour, with waiting', custom_h='Revision E hours', fork_h='hours for a changed copy')
SAY = dict(reve_codes='Revision E current noise', useless_at='how much loss makes a hand useless', loop='time step of the force loop', read_delay='age of the current reading', fine='how fine the hand\'s work is', v_hand='what gentle fingertips are worth', v_loaded='what usable arms and legs are worth', friction='gear friction', heat='motor heat factor',
           inertia='rotor inertia', brake_ms='brake time', notice='time to notice a fault', allow_mm='how far a hand may go after a fault', guard_ok='our checks in the drive work', check_ok='the current check works', own_ok='Revision E\'s own stop works', false_stop='false-stop rate', stop_usd='cost of a false stop', harm_usd='cost of a runaway',
           powered_h='powered hours', common_faults='set-up and wiring faults', custom_bugs='bugs in new firmware', custom_flaws='flaws in an own board', self_catch='own cut catches faults', sense_ok='revised c1 board works', addon_h='hours for our firmware checks', hours_week='hours a week',
           learner='beginner\'s pace', paper='design hours after software help', finger_small='smaller job if fingers only', custom_first='Revision E board works first time', fork_first='changed copy works first time', stop_h='stop board hours', custom_watch='stop board work left with own boards',
           custom_usd='price of a Revision E board order', fork_usd='price of a changed-copy order', custom_robot='price of custom cards in the robot', fork_robot='price of changed copies in the robot', board_weeks='weeks for a board order', in_stock='moteus in stock', out_months='length of a shortage', same_chip='own board needs the same chips',
           w_open='weight on openness', w_sim='weight on simulation')

INSIDE_SAY = dict(codes='c1 noise per reading', before='c1 noise that enters before the amplifier', slow_share='share of noise that is slow', common='noise shared by the three phases', reset_ok='reset line works', fix_ok='a fix for the reset line works',
                  sense_scope='size of the revised-board job', hour_usd='value of an hour', month_usd='cost of a month of waiting', custom_h='Revision E hours', fork_h='changed-copy hours')


def axes(v): return {k: f(v) for k, f in AXES.items()} | {SAY[k]: v[k] for k in M.INPUTS if k in SAY}


def groups(x, bins=BINS):
    if len(np.unique(x[:200])) <= 2: return (x > .5).astype(int)
    return np.searchsorted(np.quantile(x, np.linspace(0, 1, bins + 1)[1:-1]), x)


def resolve(loss, x, bins=BINS):
    """If we knew x: how often would we choose another route than now, and what is that worth on average?
    The choice in each group uses half the draws, and its worth is counted on the other half."""
    half = np.arange(loss.shape[1]) % 2 == 0; now = int(np.argmin(loss.mean(1))); g = groups(x, bins); flip = worth = 0.; to = {}
    for b in np.unique(g):
        a, z = loss[:, (g == b) & half], loss[:, (g == b) & ~half]; best = int(np.argmin(a.mean(1))); d = a[now] - a[best]
        if best != now and d.mean() > SURE * d.std() / np.sqrt(d.size):
            w = float(np.mean(g == b)); flip += w; worth += w * float((z[now] - z[best]).mean()); to[best] = to.get(best, 0) + w
    return dict(flip=flip, worth=worth, to=to)


def summary(L):
    out = {}
    for k, x in L.items():
        names = M.options(k); mean = x.mean(1); now = int(np.argmin(mean)); best = x.min(0); pure = {r: (M.PLANS.index((r,) * 3) if k == 'robot' else M.ROUTES.index(r)) for r in M.ROUTES}
        out[k] = dict(best_with_hindsight=M.share(x, names), lowest_average=list(M.PLANS[now]) if k == 'robot' else M.ROUTES[now], average_loss={r: float(mean[i]) for r, i in pure.items()},
                      stock_beats={r: float(np.mean(x[pure['stock']] < x[i])) for r, i in pure.items() if r != 'stock'}, regret_of_lowest_average=float((x[now] - best).mean()), right_share=float(np.mean(np.argmin(x, 0) == now)))
    return out


def end_of(k): r = M.P[k]; return float(r[r['toward']] if r['toward'] in ('low', 'likely', 'high') else r['toward'])


def toward(v, names, t):
    """Move each named input a share t of the way to the value that hurts our conclusion most. That is one end of its range, except for the two inputs where a middle value hurts most
    (params.csv, column toward). A coin is pushed by its chance."""
    out = dict(v)
    for k in names:
        r = M.P[k]; end = end_of(k)
        if r['shape'] == 'coin': out[k] = np.where(np.random.default_rng(9).random(len(v[k])) < t, (np.random.default_rng(10).random(len(v[k])) < end).astype(float), v[k])
        elif r['shape'] == 'log': out[k] = np.exp((1 - t) * np.log(v[k]) + t * np.log(end))
        else: out[k] = (1 - t) * v[k] + t * end
    return out


JUDGED = [k for k, r in M.P.items() if r['kind'] == 'judged']; OWNER = [k for k, r in M.P.items() if r['kind'] == 'owner']; TESTS = [k for k, r in M.P.items() if r['kind'] == 'measure']


def pushes(v):
    """Judged inputs only, then with the owner's values, then with the measurable ones too. Each moves toward the end that favours an own board."""
    out = {}
    for name, keys in dict(judged=JUDGED, judged_and_owner=JUDGED + OWNER, all=JUDGED + OWNER + TESTS).items():
        out[name] = {}
        for t in (0, .25, .5, .75, 1.):
            s = summary(M.losses(toward(v, keys, t))); out[name][str(t)] = {k: dict(share=s[k]['best_with_hindsight'], lowest_average=s[k]['lowest_average']) for k in s}
    return out


def one_push(v, L):
    """One judged or owner input at its worst end for us. How many draws then prefer an own board for the robot, and by how much does the average gap shrink?"""
    i, rows = M.PLANS.index(('stock',) * 3), {}
    for k in JUDGED + OWNER:
        x = M.losses(toward(v, [k], 1.))['robot']; s = M.share(x, M.options('robot')); rows[k] = dict(says=SAY.get(k, INSIDE.get(k, k)), end=end_of(k), own=s['fork'] + s['custom'], custom=s['custom'], lowest_average=list(M.PLANS[int(np.argmin(x.mean(1)))]), gap={r: float((x[M.PLANS.index((r,) * 3)] - x[i]).mean()) for r in ('fork', 'custom')})
    return dict(sorted(rows.items(), key=lambda kv: -kv[1]['own']))


def hour_value(v):
    """Value of an hour, USD, below which an all-own-board robot is cheaper on average. Negative: he would have to enjoy it by that much."""
    out, i = {}, M.PLANS.index(('stock',) * 3)
    for r in ('fork', 'custom'):
        f = lambda usd: (lambda x: float((x[M.PLANS.index((r,) * 3)] - x[i]).mean()))(M.losses(v | dict(hour_usd=np.full_like(v['hour_usd'], usd)))['robot'])
        a, b = f(0.), f(10.); out[r] = -a / ((b - a) / 10)      # the loss is a straight line in this input
    return out


def noise_limit(v):
    """c1 noise, as 'slow mA per phase, independent', above which the revised board is cheaper on average than leaving the drive alone."""
    out = {}; more = (v['fork_robot'] - v['w_open'] * (M.OPEN['sense'] - M.OPEN['stock']) + v['w_sim'] * (M.SIM['stock'] - M.SIM['sense'])) / 3
    for fine in (.3, 1., 2.6):
        for hand in ('any', 15000., 50000., 100000., 200000.):
            q = v | dict(fine=np.full_like(v['fine'], fine)) | ({} if hand == 'any' else dict(v_hand=np.full_like(v['fine'], hand))); out[f'{fine} {hand}'] = None
            for mA in np.arange(1, 60.5, .5):
                f = lambda x: q['v_hand'] * M.useless(q, M.finger_points(x, 0 * x, q['loop'], q['read_delay'], q['fine'])); x = np.full_like(q['fine'], mA)
                plan = lambda r: M.dev_loss(q, dict(finger=r)); gain = (f(x) - f(x / 10)) * q['sense_ok']
                if (gain - more - plan('sense') + plan('stock')).mean() > 0: out[f'{fine} {hand}'] = float(mA); break
    return out


def together(v, L, steps, bins=4):
    """Learn several things in order. How often is the choice then the one hindsight would make, and what does a wrong one cost? In each group we keep the
    earlier choice unless another route leads by 2 standard errors on half the draws. The other half does the scoring."""
    A, out, n = axes(v), [], len(v['codes']); g = np.zeros(n, int); half = np.arange(n) % 2 == 0; pick = {k: np.full(n, int(np.argmin(x[:, half].mean(1)))) for k, x in L.items()}
    for what in [None] + list(steps):
        if what: g = np.unique(g * bins + groups(A[what], bins), return_inverse=True)[1]
        row = dict(learned=what or 'nothing')
        for k, x in L.items():
            if what:
                for b in range(g.max() + 1):
                    at = np.flatnonzero(g == b); a = at[half[at]]
                    if a.size < 30: continue
                    old = pick[k][at[0]]; new = int(np.argmin(x[:, a].mean(1))); d = x[old, a] - x[new, a]
                    if new != old and d.mean() > 2 * d.std() / np.sqrt(d.size): pick[k][at] = new
            names, z = np.array(M.options(k)), np.flatnonzero(~half); row[k] = dict(right=float(np.mean(names[np.argmin(x[:, z], 0)] == names[pick[k][z]])), regret=float((x[pick[k][z], z] - x[:, z].min(0)).mean()))
        out.append(row)
    return out


def arm_value(v):
    """USD that usable arms, and again legs, must be worth before changed copies on both are cheaper on average. Straight line in this input."""
    f = lambda usd: (lambda x: float((x[M.PLANS.index(('stock', 'fork', 'fork'))] - x[M.PLANS.index(('stock',) * 3)]).mean()))(M.losses(v | dict(v_loaded=np.full_like(v['v_loaded'], usd)))['robot'])
    a, b = f(1e6), f(2e6); return 1e6 - a / ((b - a) / 1e6)


def own_reasons(v):
    """Two reasons to build that are not about performance: time that costs nothing, and openness for its own sake."""
    none = 0 * v['w_sim']; free = summary(M.losses(v | dict(hour_usd=none, month_usd=none)))['robot']; i = M.PLANS.index(('stock',) * 3); x = M.losses(v | dict(w_open=none, w_sim=none))['robot'].mean(1)
    return dict(free_time_no_hurry=dict(share=free['best_with_hindsight'], lowest_average=free['lowest_average'], average_loss=free['average_loss']),
                openness_weight_needed={r: float((x[M.PLANS.index((r,) * 3)] - x[i]) / (M.OPEN[r] - M.OPEN['stock'])) for r in ('fork', 'custom')})


def why_fork(v, L):
    """Of the draws where a changed copy is best for one class, the share in which the bought drive fails there and the copy does not."""
    dead = (v['reset_ok'] < .5) & (v['fix_ok'] < .5); out = {}
    for c in ('arm', 'leg'):
        win = np.argmin(L[c], 0) == M.ROUTES.index('fork'); far = M.travel(v, c, 'stock') > v['allow_mm']; fine = M.travel(v, c, 'fork') <= v['allow_mm']; out[c] = dict(cannot_be_stopped=float(np.mean((dead & fine)[win])), only_too_far=float(np.mean((~dead & far & fine)[win])))
    return out


def closed(v):
    """A closed actuator against the bought open drive on arms and legs, with and without the owner's two wishes. Development hours taken as equal."""
    out = {}
    for name, q in dict(with_wishes=v, without=v | dict(w_open=0 * v['w_open'], w_sim=0 * v['w_sim'])).items():
        a = {r: sum(M.class_loss(q, c, r) for c in ('arm', 'leg')) for r in ('stock', 'closed')}; out[name] = dict(closed_better=float(np.mean(a['closed'] < a['stock'])), average_difference=float((a['closed'] - a['stock']).mean()))
    return out


def free(v): return v | dict(hour_usd=0 * v['hour_usd'], month_usd=0 * v['month_usd'])


def brief(v):
    x = M.losses(v)['robot']; s = summary(dict(robot=x))['robot']; return dict(share=s['best_with_hindsight'], lowest_average=s['lowest_average'], average_loss=s['average_loss'], behind=s['average_loss']['stock'] - float(np.delete(x.mean(1), M.PLANS.index(('stock',) * 3)).min()))      # behind: average cost of 'stock everywhere' minus that of the best other plan, USD. Below zero: stock leads


def pair(v): return dict(as_drawn=brief(v), free_time=brief(free(v)))


def changes(n=N):
    """The same draws under the published rules, then with one change after another."""
    names, out = list(M.CHANGES), {}
    for i in range(len(names) + 1):
        with M.rules(names[i:]): out[names[i - 1] if i else 'published'] = pair(M.draw(n, SEED))
    return out


def fragile(n=20000):
    """Each input alone at the low and the high end of its range, a coin by its chance. Where does the cheapest plan on average change, and how far do the shares move?"""
    v = M.draw(n, SEED); base = pair(v); rows = {}
    for k in M.INPUTS:
        r = M.P[k]; rows[k] = {}
        for end in ('low', 'high'):
            x = (np.random.default_rng(10).random(n) < float(r[end])).astype(float) if r['shape'] == 'coin' else np.full(n, float(r[end])); rows[k][end] = dict(at=float(r[end])) | pair(v | {k: x})
    return dict(draws=n, base=base, rows=rows)


def views(n=50000):
    """Whole-model what-ifs that no single input covers."""
    v = M.draw(n, SEED); one = np.ones(n); out = dict(base=pair(v)); fit = M.FIT['fast_per_slow']
    for name, w in dict(board_sure=dict(sense_ok=one), same_loop=dict(loop=.25 * one), reve_noise=dict(reve_codes=v['codes']), reve_loop=dict(bought_loop=one), own_checks_sure=dict(sure=one), check_sure=dict(check_ok=one), check_never=dict(check_ok=0 * one), stops_never=dict(check_ok=0 * one, own_ok=0 * one), own_sure=dict(own_ok=one), strong=dict(strong=one), strong_sure=dict(strong=one, check_ok=one), strong_never=dict(strong=one, check_ok=0 * one), strong_never_own_sure=dict(strong=one, check_ok=0 * one, own_ok=one), pause=dict(pause=one), reve_no_travel=dict(reve_mm=0 * one)).items(): out[name] = pair(v | w)
    try: M.FIT['fast_per_slow'] = 5.; out['fast_noise_5'] = pair(v)
    finally: M.FIT['fast_per_slow'] = fit
    with M.rules({'board'}): out['cheap_swap'] = pair(v)
    with M.rules({'boards'}): out['one_board'] = pair(M.draw(n, SEED))
    weak = {c: x['reve'] for c, x in M.DATA['weak'].items()}
    try:
        for c in weak: M.DATA['weak'][c]['reve'] = M.DATA['weak'][c]['checked']
        out['weak_same'] = pair(v)
    finally:
        for c, x in weak.items(): M.DATA['weak'][c]['reve'] = x
    return out


def run(n=N):
    v = M.draw(n, SEED); L = M.losses(v); out = dict(label='estimate: our simulations fitted, joined to our judgement. Shares are shares of our guesses, not measured chances', draws=n, seed=SEED, fit=M.FIT, brake_fit=M.BRAKE)
    none = np.zeros(n); out['main'] = summary(L)
    for k, w in dict(without_wishes=dict(w_open=none, w_sim=none), only_openness=dict(w_sim=none), only_simulation=dict(w_open=none), strong_openness=dict(w_open=none + 60000, w_sim=none), strong_both=dict(w_open=none + 60000, w_sim=none + 60000), arms_and_legs_priceless=dict(v_loaded=none + 1e7), arms_and_legs_priceless_checked=dict(v_loaded=none + 1e7, check_ok=none + 1)).items(): out[k] = summary(M.losses(v | w))
    A = axes(v); names = [a for a in A if a not in [SAY.get(k) for k in INSIDE]]; out['resolve'] = {}
    for a in names:
        out['resolve'][a] = {k: resolve(x, A[a]) for k, x in L.items()}
        for k in L: out['resolve'][a][k]['to'] = {('/'.join(M.PLANS[i]) if k == 'robot' else M.ROUTES[i]): w for i, w in out['resolve'][a][k]['to'].items()}
    out['push'] = pushes(v); out['one_push'] = one_push(v, L); out['hour_value'] = hour_value(v); out['own_reasons'] = own_reasons(v); out['arm_value'] = arm_value(v); out['noise_limit_mA'] = noise_limit(M.draw(20000, SEED + 1))
    F = M.losses(free(v)); out['resolve_free'] = {a: {k: x for k, x in resolve(F['robot'], A[a]).items() if k != 'to'} for a in names}; out['together_free'] = together(free(v), F, STEPS); out['closed'] = closed(v)
    out['common'] = dict(leg_motor_too_hot=float(np.mean(M.common_heat(v) < 0)), beyond_allowance={c: {r: float(np.mean(M.travel(v, c, r) > v['allow_mm'])) for r in M.ROUTES} for c in ('arm', 'leg')},
                         watcher_left_off={c: float(np.mean(v['false_stop'] * dict(arm=2, leg=4)[c] * v['stop_usd'] > v['harm_usd'] * (M.runaways(v, 'stock', False) - M.runaways(v, 'stock', True)) / 2)) for c in ('arm', 'leg')})
    other = [summary(M.losses(M.draw(n, s)))['robot']['best_with_hindsight'] for s in (1, 2, 3)]; out['repeat'] = {r: [min(o[r] for o in other), max(o[r] for o in other)] for r in M.ROUTES}
    out['why_fork'] = why_fork(v, L)
    p = lambda x: [float(a) for a in np.percentile(x, [10, 50, 90])]; dev = {r: M.development(v, dict.fromkeys(M.CLASSES, r)) for r in M.ROUTES}
    out['spread'] = dict(c1_noise_mA=p(A['c1 current noise']), revision_e_noise_mA=p(A['Revision E current noise']), points_lost={r: p(M.finger_points(*M.noise(v)[r], *((v['loop'], v['read_delay']) if r != 'custom' else (np.minimum(v['loop'], .25), none)), v['fine'])) for r in M.ROUTES},
                         hours={r: p(d[0]) for r, d in dev.items()}, usd={r: p(d[1]) for r, d in dev.items()}, runaways_likely={r: [float(M.runaways(M.likely(), r, w)[0]) for w in (True, False)] for r in M.ROUTES})
    out['revised_board'] = {n_: dict(hours=p(h), usd=p(c), weeks=p(w)) for n_, (h, c, w) in dict(alone=M.own_board(v, 'fork', 1, True, True), copy_fingers=M.own_board(v, 'fork', 1, True)).items()}
    out['revised_board']['old'] = dict(hours=p(v['sense_h'] + 8 * v['sense_joint_h']), usd=p(v['sense_usd'])); out['revised_board']['more_than_one'] = float(np.mean(v['fork_first'])); out['inputs'] = len(M.INPUTS)
    out['changes'] = changes(n); one = np.ones(n); out['cases'] = dict(base=pair(v), check_sure=pair(v | dict(check_ok=one)), check_never=pair(v | dict(check_ok=0 * one)), strong_sure=pair(v | dict(strong=one, check_ok=one)), strong_never=pair(v | dict(strong=one, check_ok=0 * one))); out['fragile'] = fragile(); out['views'] = views()
    out['first_tests'] = first_tests(); return out


STEPS = ['what gentle fingertips are worth', 'how fine the hand\'s work is', 'c1 current noise', 'revised c1 board works', 'reset line and its fix']


def first_tests():
    """Cash and hours for an owner with nothing, likely prices from measurement/plan.json, nothing counted twice."""
    p = json.loads((M.ROOT / 'measurement/plan.json').read_text()); kit, have, rows = p['kit'] | {'c1': p['drive_c1']}, set(), []
    for name, items, test_h, more_usd, more_h in [
        ('Answer the owner questions below', [], 3, 0, 0), ('Record c1 current noise, and check debug pin 2 with the meter', ['c1', 'link', 'supply', 'meter', 'stop', 'stream'], 3, 0, 0),
        ('Only if the noise is over the limit: fit 20 mΩ on a spare c1 that never goes in a robot, and record again without a motor', ['solder'], 3, 69 + 9, 6.5), ('Supply cut, then reset with a frozen program', ['energy', 'finger', 'rig', 'scope', 'wheel', 'debugger'], 10, 0, 0),
        ('Force loop time, then hold a gentle force', ['cell', 'weights'], 12, 0, 0), ('Time one brake', [], 6, 60, 0)]:
        new = [i for i in items if i not in have]; have |= set(items); rows.append(dict(name=name, usd=sum(kit[i]['usd'][1] for i in new) + more_usd, hours=sum(kit[i]['hours'] for i in new) + test_h + more_h, items=new))
    return rows


def main():
    out = run(); (M.HERE / 'results.json').write_text(json.dumps(out, indent=1)); from . import report; report.show(out)
