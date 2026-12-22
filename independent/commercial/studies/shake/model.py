"""Which route is best when every shared assumption moves at once. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.shake.model       (from independent/commercial; writes results.json, about 55 s)

ESTIMATE. Fast models fitted to our own simulations, joined to judged prices, hours and values. A draw is a guess about the world made by us,
so a percentage here is a share of OUR guesses, never a measured chance. Everything is in USD of loss; lower is better.
Controllers in the source studies never saw hidden truth. This program does not simulate a controller.
"""
from pathlib import Path
import contextlib, csv, itertools, json, sys
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; WPM = 52 / 12
P = {r['name']: r for r in csv.DictReader((HERE / 'params.csv').read_text().splitlines(), delimiter='|')}
DATA = json.loads((HERE / 'data.json').read_text())
ROUTES = ('stock', 'sense', 'fork', 'custom'); CLASSES = ('finger', 'arm', 'leg')
NAMES = dict(stock='Stock open drive plus add-ons', sense='Open drive, revised finger board', fork='Changed copy of an open drive', custom='Full custom (Revision E)', closed='Closed actuator, for comparison')
COINS = [k for k, r in P.items() if r['shape'] == 'coin']; INPUTS = [k for k, r in P.items() if r['kind'] != 'old']

# What changed on 2026-12-22, in order. OLD holds the names of the rules still taken the old way, so that every step can be replayed on the same draws.
CHANGES = dict(board='Quieter fingers need a revised c1 board', works='The same doubt about that board for the changed copy', guard='Repaired stop arrangement, the same for every route', addons='Our firmware checks cost hours on open drives',
               share='The same smaller stop board and the same bench for every own board', reve20='Revision E may use larger finger resistors too', live='Full voltage with the program alive, which GUARD did not run',
               odds='New odds for the current check, now written and tried in simulation', weak='Weaker wrong output, and the same doubt about every drive\'s own stop', boards='Both stop boards, and their slower brake')
OLD = set(); OLD_ROWS = dict(false_stop=('guard', .3, 4.5, 30), check_ok=('odds', .4, .7, .9), brake_ms=('boards', 10, 22, 60))      # an input as it was before the named step


@contextlib.contextmanager
def rules(old):
    before = set(OLD); OLD.clear(); OLD.update(old)
    try: yield
    finally: OLD.clear(); OLD.update(before)

# Hours copied from studies/schedule/params.csv, likely values, 2026-12-22. design: at a desk. bench: with hardware. more: one further version of three.
HOURS = dict(custom=dict(design=400 + 220 + 600, bench=90 + 400, more=500 / 2), fork=dict(design=200 + 60, bench=50 + 300, more=330 / 2), stop=dict(design=123, bench=43 + 94), respin=100, fix=60, kit=72, bench=26, addon=150)      # bench: the part of the kit that SCHEDULE gives to somebody who tests only his own board. addon: OPEN-HARDWARE.md stage 2
# STOPBOARD.md, hours.py: each block once, and 45% of it again with the chance q of a replacement. Its hours are already a beginner's, so they are divided by the likely pace before each draw's pace is applied. USD per order: SCHEDULE's usd_stop and usd_card
BOARDS = dict(logic=dict(q=.5, usd=900), branch=dict(q=.55, usd=1300)); AGAIN, PACE, DESK = .45, 1.4, .9
OPEN = dict(stock=.75, sense=.92, fork=.92, custom=1.0, closed=.10)      # judged: who can see and change each part. A revised c1 is our own copy, so it scores like one
SIM = dict(stock=.85, sense=.70, fork=.70, custom=.60, closed=.20)       # judged: maker's code already runs in our environment and others have measured the board


def quantile(r, u):
    lo, mid, hi = (float(r[k]) for k in ('low', 'likely', 'high'))
    if r['shape'] == 'log': lo, mid, hi = np.log([lo, mid, hi])
    if hi == lo: return np.full_like(u, mid)
    f = (mid - lo) / (hi - lo); x = np.where(u < f, lo + np.sqrt(np.maximum(u, 0) * (hi - lo) * (mid - lo)), hi - np.sqrt(np.maximum(1 - u, 0) * (hi - lo) * (hi - mid)))
    return np.exp(x) if r['shape'] == 'log' else x


def draw(n, seed=20261222):
    """Independent triangular draws, on a log scale where marked. A coin draws its chance, then the outcome."""
    v = {}
    for i, (k, r) in enumerate(P.items()):
        if k in OLD_ROWS and OLD_ROWS[k][0] in OLD: r = r | dict(zip(('low', 'likely', 'high'), OLD_ROWS[k][1:]))
        rng = np.random.default_rng([seed, i]); x = quantile(r, rng.random(n)); v[k] = (rng.random(n) < x).astype(float) if r['shape'] == 'coin' else x
    return v


def likely(**change):
    v = {k: np.array([1. if r['shape'] == 'coin' else float(r['likely'])]) for k, r in P.items()}
    return v | {k: np.atleast_1d(np.asarray(x, float)) for k, x in change.items()}


# ---------- fingers: fitted to studies/showdown
def hill(x, half, steep): x = np.maximum(x, 1e-9); return x ** steep / (x ** steep + half ** steep)


def fit_noise():
    """Share of the perfect source's score lost against slow noise, one curve per loop time, both drives together. Then how much fast noise equals slow noise."""
    out = {}
    for loop in (.25, 1.):
        best = {(d['drive']): d['percent'] for d in DATA['showdown'].values() if d['loop_ms'] == loop and d['kind'] is None}['perfect']
        pts = [(d['mA'], d['percent']) for d in DATA['showdown'].values() if d['loop_ms'] == loop and d['kind'] == 'slow']; x = np.array([p[0] for p in pts]); y = 1 - np.array([p[1] for p in pts]) / best
        grid = [(np.sum((top * hill(x, h, s) - y) ** 2), top, h, s) for top in np.arange(.6, 1.01, .05) for h in np.geomspace(3, 60, 60) for s in np.arange(1, 4.01, .1)]
        _, top, h, s = min(grid); out[str(loop)] = dict(perfect=best, top=float(top), half=float(h), steep=float(s), worst_miss_points=float(np.max(np.abs(top * hill(x, h, s) - y)) * best))
    f = out['0.25']; fast = max((d for d in DATA['showdown'].values() if d['loop_ms'] == .25 and d['kind'] == 'fast'), key=lambda d: d['mA'])
    lost = 1 - fast['percent'] / f['perfect']; same = f['half'] * (lost / (f['top'] - lost)) ** (1 / f['steep']); out['fast_per_slow'] = float(fast['mA'] / same)
    return out


FIT = fit_noise()


def finger_points(slow_mA, fast_mA, loop_ms, read_us, fine):
    """Points lost out of 100 against a perfect source with a 0.25 ms loop. fine scales the loss for harder or easier jobs."""
    x = np.sqrt(slow_mA ** 2 + (fast_mA / FIT['fast_per_slow']) ** 2); a, b = FIT['0.25'], FIT['1.0']; t = np.clip(np.log(loop_ms / .25) / np.log(4), 0, 1)
    la = 100 * a['top'] * hill(x, a['half'], a['steep']); lb = 100 * (1 - (1 - b['top'] * hill(x, b['half'], b['steep'])) * b['perfect'] / a['perfect'])
    return np.clip(fine * ((1 - t) * la + t * lb + .7 * read_us / .64), 0, 100)


def noise(v):
    """(slow, fast) mA on the torque axis, scaled back to 'per phase, independent', which is how SHOWDOWN states its limits."""
    c1 = v['codes'] * 20.2 * (v['before'] + .5 * (1 - v['before'])); rev = v['reve_codes'] * 4.9; quiet = np.sqrt(1 - v['common']); s = v['slow_share']
    pair = lambda total, average: (total * s * quiet, total * np.sqrt(1 - s ** 2) / average)
    ok = v['sense_ok'] > .5; stock, low, rev = pair(c1, 1), pair(c1 / 10, 1), pair(rev if 'reve20' in OLD else np.where(ok, rev / 4, rev), 75 ** .5)      # 20 mOhm in the motor lead against 5, under the same doubt. SHORT passed it in 36 of 36 shorts
    revised = tuple(np.where(ok, a, b) for a, b in zip(low, stock))
    return dict(stock=stock, sense=revised, fork=low if 'works' in OLD else revised, custom=rev)      # voltage noise over ten times the resistance


# ---------- arms and legs: travel after a fault, fitted to studies/watcher
def fit_brake():
    d = sorted({(x['brake_ms'], x['hand_mm']) for x in DATA['brakes'].values() if x['fault'] == 'healthy stop' and x['drive'] == 'moteus' and x['inertia'] == .00031}); return [float(c) for c in np.polyfit(*zip(*d), 2)]


BRAKE = fit_brake()
ARM_SHARE = 16.4 / 30.5       # arm against heavy joint, healthy stop while lowering, 20 ms brake (watcher summary.json)
FROZEN = dict(arm=23., leg=41.); STUCK = dict(arm=49., leg=36.); WIRED = dict(arm=5., leg=6.); GUARD = dict(arm=22., leg=18.); NO_RESET = 28.      # mm, WATCHER.md, CAPSTONE.md. All but NO_RESET serve only the rule published first
SHARED = ('drive supply wire cut', 'one current reading dead')      # the two arm faults that go furthest beyond a planned pause. Only the 'pause' what-if needs to leave them out: the hand stays within 21 mm of its plan in both
STRONG = .7      # share of full voltage from which each drive's own stop acted in 60 of 60 runs on the heavy joint, CURRENTCHECK.md. On the arm the check did too, Revision E in 44 of 60
SEEN = 'motor angle sensor freezes'      # the one fault whose distance is stretched by the time to notice it
ARM_SLOW = DATA['faultwire']['arm']['healthy']['60'] / 217.59      # the arm's share shrinks with a slow brake: FAULTWIRE's arm against WATCHER's heavy joint, healthy stops, 60 ms


def faults(c, r, state, strong=False):
    """{fault: mm} with a 20 ms brake: how far off its PLAN the hand goes, everything counted (not GUARD's extra travel, which starts from a planned pause and mostly runs along the plan).
    state: 'card' (our checks in the drive fail), 'checks' (they work, but the drive's own stop at a high current does not) or 'all'.
    Weaker wrong output: each drive's own runs with that stop, and the runs of a drive without one where it fails. Nobody ran Revision E without its stop; motor, supply and watcher are the same."""
    G, W, own = DATA['guard'][c], DATA['faultwire'][c], r == 'custom'; mm = lambda t: {f: x['off_mm'] for f, x in t.items()}
    out = mm(G['d']) if state == 'card' else mm(G.get('e') if own and 'e' in G else G['f'])
    if own and state != 'card' and 'e' not in G: out |= {dict([('processor frozen', 'processor freezes')]).get(f, f): x for f, x in mm(W['reve']).items()}      # GUARD ran no Revision E arm. FAULTWIRE ran these three faults on two. The rest are f's
    if 'live' in OLD: return out
    if 'weak' not in OLD: out |= {f'output at {float(s):.0%} of full voltage': x['off_mm'] for s, x in DATA['weak'][c]['bought' if state != 'all' else 'reve' if own else 'checked'].items() if not strong or float(s) >= STRONG}
    if own and state == 'card': return out | {'without its wire: ' + k.split(' | ')[1]: x['hand_mm'] for k, x in DATA['wire'][dict(leg='heavy', arm='arm')[c]].items() if k.startswith('Revision E | ') and 'healthy' not in k}      # it switches itself off, and the brakes hear of it late (WATCHER)
    return out | mm(W['alive_bought'] if state != 'all' and not (own and 'weak' in OLD) else W['alive_reve'] if own else W['alive_checked'])


def worst(c, r, state, notice, pause=False, strong=False):
    """mm at a 20 ms brake. strong: leave out everything under STRONG of full voltage, for a what-if. pause: count GUARD's and FAULTWIRE's extra travel instead, for one what-if."""
    if pause:
        G, W = DATA['guard'][c], DATA['faultwire'][c]; t = {f: x['mm'] for f, x in (G['d'] if state == 'card' else G.get('e', G['f']) if r == 'custom' else G['f']).items() if f not in SHARED}
        t |= {f: x['mm'] for f, x in W['alive_bought' if state != 'all' else 'alive_reve' if r == 'custom' else 'alive_checked'].items()} | {s: x['mm'] for s, x in DATA['weak'][c]['bought' if state != 'all' else 'reve' if r == 'custom' else 'checked'].items()}
    else: t = faults(c, r, state, strong)
    return np.maximum(max(x for f, x in t.items() if f != SEEN), t[SEEN] * notice)


def travel(v, c, r):
    """Worst distance past the plan, mm: a healthy stop at this brake time, plus what the worst fault adds to a healthy stop at 20 ms. If our checks in the drive fail, the card is left alone, as it always is with a closed actuator."""
    ms = v['brake_ms']; share = ARM_SHARE if c == 'arm' else 1.; tilt = 1 + .03 * (v['inertia'] - .00031) / .00028
    if 'guard' not in OLD and c == 'arm': share = np.interp(ms, [20, 60], [ARM_SHARE, ARM_SLOW])
    base = share * np.polyval(BRAKE, ms) * tilt; slow = 1 + .0036 * (ms - 20)
    late = (ARM_SHARE if c == 'arm' else 1.) * NO_RESET * ((v['reset_ok'] < .5) if r in ('stock', 'sense') else 1. if r == 'closed' else 0.)
    if 'guard' in OLD:      # as published at 07:52 UTC
        own = WIRED[c] if r in ('fork', 'custom') else np.where(v['guard_ok'] > .5, np.minimum(GUARD[c], STUCK[c] * v['notice']), STUCK[c] * v['notice'])
        return base + slow * np.maximum(FROZEN[c] * v['notice'], own) + late
    sure = 'sure' in v and r in ('fork', 'custom'); checks = ((v['guard_ok'] > .5) | sure) & (r != 'closed'); current = checks & ((v['own_ok' if r == 'custom' else 'check_ok'] > .5) | sure | (r == 'custom' and 'weak' in OLD))
    pick = lambda state: worst(c, r, state, v['notice'], 'pause' in v, 'strong' in v); far = np.where(current, pick('all'), np.where(checks, pick('checks'), pick('card')))
    if 'pause' in v: return slow * far + late
    more = far - (ARM_SHARE if c == 'arm' else 1.) * np.polyval(BRAKE, 20.)
    if 'reve_mm' in v and r == 'custom': more = np.minimum(more, v['reve_mm'])      # only for a what-if in study.views
    return base + slow * more + late


# ---------- runaways: shortened from studies/faulttree, likely values with the cheap steps done, 24 joints, per 500 h
CAUSE = dict(setup=.0384, operator=.0060, wiring=.00135 + .0015, bug=dict(stock=.01 + .003, sense=.01 + .003, fork=.0199, custom=.0676, closed=.01), flaw=dict(stock=.00075, sense=.0015, fork=.0113, custom=.0225, closed=.00075))
MISS, WATCH, OPERATOR, SAME_HAND, DEAD = .9, .9, .4, .1, .024


def runaways(v, r, watched):
    """Per 500 h on a 24-joint robot. Half belong to the arms and half to the legs."""
    f, own = v['common_faults'], r == 'custom'; seen = lambda p: 1 - p * (1 - DEAD) * watched
    f_flaw = CAUSE['flaw']['fork' if r == 'sense' and 'board' not in OLD else r]
    bug = CAUSE['bug'][r] if r in ('stock', 'sense', 'closed') else .01 + (CAUSE['bug'][r] - .01) * v['custom_bugs']; flaw = f_flaw * (v['custom_flaws'] if r in ('fork', 'custom') or r == 'sense' and 'board' not in OLD else 1.)
    total = f * (CAUSE['setup'] * seen(WATCH * (1 - SAME_HAND)) + CAUSE['operator'] * seen(OPERATOR) + CAUSE['wiring'] * seen(WATCH)) + bug * seen(WATCH * (1 - SAME_HAND * own)) + flaw * seen(WATCH * .95)
    return MISS * total * (1. if watched or r not in ('fork', 'custom') else 1 - v['self_catch'])


def useless(v, lost): return np.clip((lost - 5) / (v['useless_at'] - 5), 0, 1)      # 5 points is a tie by SHOWDOWN's rule


# ---------- one joint class on one route, without development work
def class_loss(v, c, r):
    """USD: missing ability, faults, parts and the owner's two wishes. Openness and simulation count one third per class."""
    was = r == 'sense' and 'board' in OLD; wish = (v['w_open'] * (1 - (.75 if was else OPEN[r])) + v['w_sim'] * (1 - (.80 if was else SIM[r]))) / 3; parts = {'custom': v['custom_robot'], 'fork': v['fork_robot'], 'sense': 0. if was else v['fork_robot'], 'closed': -2531.}.get(r, 0.) / 3
    if c == 'finger':
        slow, fast = noise(v)[r]; own_loop = r == 'custom' and 'bought_loop' not in v; loop = np.minimum(v['loop'], .25) if own_loop else v['loop']; lost = finger_points(slow, fast, loop, 0 * v['loop'] if own_loop else v['read_delay'], v['fine'])
        return wish + parts + v['v_hand'] * useless(v, lost)
    hold, step, rest = dict(arm=(3.2, .013 * .3, .39 * .3), leg=(17.3, .013, .39))[c]; mA = noise(v)[r if r != 'closed' else 'stock'][0]
    blur = (np.hypot(rest * v['friction'], step * mA / 20) - rest * v['friction']) / (.05 * hold)      # torque error added to friction, against 5% of the load
    fail = travel(v, c, r) > v['allow_mm']
    if r in ('stock', 'sense'): fail = fail | ((v['reset_ok'] < .5) & (v['fix_ok'] < .5))
    span = v['powered_h'] / 500; branches = dict(arm=2, leg=4)[c]
    armed = span * (v['false_stop'] * branches * v['stop_usd'] + v['harm_usd'] * runaways(v, r, True) / 2); bare = span * v['harm_usd'] * runaways(v, r, False) / 2
    return wish + parts + v['v_loaded'] * np.maximum(fail, np.clip(blur, 0, 1)) + np.minimum(armed, bare)


def common_heat(v):
    """Leg motor heat margin at the chosen 14:1. The motor sets it, so every route shares it. By hand: heat goes with current squared, so margin = 1.43 / sqrt(heat) / friction share - 1.
    PACKAGE's row has 0.43 as expected. Its bad day, 30% more resistance, 10% less torque and twice the friction, has 0.02: 1.43 / sqrt(1.3) x 0.9 / 1.11 = 1.02."""
    return 1.43 / np.sqrt(v['heat']) / (1 + .11 * (v['friction'] - 1)) - 1


# ---------- development, shared between classes
def own_board(v, kind, k, only_finger, revised=False):
    """(hours, USD, weeks of waiting) for k versions of an own board. Expected replacements: q / (1 - q).
    revised: only c1 copies with quieter sensing. That is the changed copy's work without new firmware and without the stop input."""
    h = HOURS[kind]; redo = 1 / v[kind + '_first'] - 1; size = v['finger_small'] if only_finger else 1.
    if revised: h, size = h | dict(design=h['design'] - 60), size * v['sense_scope']
    hours = v[kind + '_h'] * size * (h['design'] * v['paper'] + h['bench'] * v['learner'] + (k - 1) * h['more'] * v['learner']) + redo * HOURS['respin'] * v['learner']
    return hours, v[kind + '_usd'] * (k + redo) + 1000, v['board_weeks'] * (1 + redo)


def stop_board(v, board):
    """(hours, USD) of one of the two stop boards, expected replacement included. Likely: 545 and 202 h."""
    d, b = DATA['stop_boards'][board], BOARDS[board]
    return v['stop_h'] * (1 + AGAIN * b['q']) * (d['design'] * v['paper'] / DESK + d['bench'] * v['learner'] / PACE), b['usd'] * (1 + b['q'])


def development(v, plan):
    """(hours, USD, weeks) for a plan {class: route}. Work that every plan shares, such as building the arm, is left out."""
    used = set(plan.values()); loaded = [plan[c] for c in ('arm', 'leg') if c in plan]; H, C, W = 0., 0., 0.
    for kind in ('fork', 'custom'):
        both = kind == 'fork' and 'board' not in OLD; own = [c for c, r in plan.items() if r == kind or both and r == 'sense']      # a revised c1 is one more version of the changed copy: the same work is paid once
        if own: h, c, w = own_board(v, kind, len(own), own == ['finger'], both and 'fork' not in used); H, C, W = H + h, C + c, np.maximum(W, w)
    if 'share' in OLD: H = H + (HOURS['kit'] if used & {'stock', 'sense', 'fork'} else 0)
    else: H = H + HOURS['kit' if used & {'stock', 'sense'} else 'bench']
    n = sum(r == 'sense' for r in plan.values())
    if n and 'board' in OLD: H, C = H + v['sense_h'] + 8 * n * v['sense_joint_h'], C + v['sense_usd']
    if loaded:
        share = 1. if set(loaded) - ({'custom'} if 'share' in OLD else {'custom', 'fork'}) else v['custom_watch']
        if 'boards' in OLD: H, C = H + v['stop_h'] * (HOURS['stop']['design'] * v['paper'] + (HOURS['stop']['bench'] + HOURS['respin']) * v['learner']) * share, C + 1800 * share
        else:
            for b, s in (('logic', share), ('branch', 1.)): h, c = stop_board(v, b); H, C = H + h * s, C + c * s      # once per plan. An own board with a stop input saves part of the logic board. A shorted transistor still needs the branch board on every route
        if 'addons' not in OLD and set(loaded) - {'custom'}: H, C = H + HOURS['addon'] * v['addon_h'] * v['paper'], C + 194
        bad = v['reset_ok'] < .5
        if set(loaded) & {'stock', 'sense'}: H, C, W = H + bad * HOURS['fix'] * v['learner'], C + bad * 200, W + bad * 3
    gone = v['in_stock'] < .5; wait = gone * v['out_months'] * WPM
    return H, C, W + wait * (1. if used & ({'stock', 'sense', 'closed'} if 'board' in OLD else {'stock', 'closed'}) else v['same_chip'])


def price_hour(v): return v['hour_usd'] + v['month_usd'] / (v['hours_week'] * WPM)


def dev_loss(v, plan): H, C, W = development(v, plan); return H * price_hour(v) + C + W / WPM * v['month_usd']


PLANS = list(itertools.product(ROUTES, repeat=3))
def heaviest(p): return max(p, key=ROUTES.index)


def losses(v, single=ROUTES):
    """{class: (route, draws)} for a class built alone, and (plan, draws) for the whole robot."""
    parts = {c: {r: class_loss(v, c, r) for r in ROUTES} for c in CLASSES}; one = {c: np.stack([np.broadcast_to(parts[c][r] + dev_loss(v, {c: r}), v['codes'].shape) for r in single]) for c in CLASSES}
    dev = {}
    def shared(p):
        if p not in dev: dev[p] = dev_loss(v, dict(zip(CLASSES, p)))
        return dev[p]
    return one | dict(robot=np.stack([sum(parts[c][r] for c, r in zip(CLASSES, p)) + shared(p) for p in PLANS]))


def options(what): return [heaviest(p) for p in PLANS] if what == 'robot' else list(ROUTES)
def share(x, names): w = np.bincount(np.argmin(x, 0), minlength=len(names)) / x.shape[1]; return {r: float(sum(a for a, n in zip(w, names) if n == r)) for r in ROUTES}


if __name__ == '__main__':
    from . import study; study.main()
