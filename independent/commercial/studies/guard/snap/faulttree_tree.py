"""Fault tree for one loaded joint and for 24 and 48 joint robots, nine ways of building the drive.

    bin/light python3 -B studies/faulttree/tree.py        (from independent/commercial)

ESTIMATE. Expected events in 500 powered hours. Most inputs are our judgment (params.py says which), so read
the order of the options and what dominates, never the absolute numbers. Not a safety integrity assessment.
Writes results.json and fmea.csv.
"""
import csv, json, math, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from params import P, HOURS, COST

LIKELY = {k: v[1] for k, v in P.items()}
OPTIONS = {
    'bought':        'Bought drive alone',
    'bought+cut':    'Bought drive, separate watcher card, supply cut and clamp',
    'bought+modules': 'The same from bought modules, with a slow contactor',
    'bought+reset':  'Bought drive, separate watcher, a reset lead to each drive, clamp, main contactor as backup',
    'certified':     'Certified torque-off drive, nothing watching',
    'certified+watch': 'Certified torque-off drive plus the same watcher',
    'custom':        'Revision E custom drive with its own veto, first build',
    'custom port':   'Revision E board, first build, running established open firmware',
    'custom mature': 'Revision E after its bugs and flaws match a sold drive',
}
MAIN = ['bought', 'bought+cut', 'bought+reset', 'custom', 'custom port']
FIRST_BUILD = ('custom', 'custom port')
CHEAP = dict(procedure=True, settings_on=True)      # the $60 stand and written test, and the drive's own settings. Every option has the button
ONE, R24, R48 = dict(n=1, b=1), dict(n=16, b=6), dict(n=32, b=12)     # loaded joints and their branches, architecture/supervisor.py


def fit(x): return x * 1e-9 * HOURS
def new_bug(p, option='custom'):
    if option == 'custom port': return 1 - (1 - p['bug_vendor']) * np.exp(-p['kloc_port'] * p['defects'] * p['bug_harm'])
    return 1 - np.exp(-p['kloc'] * p['defects'] * p['bug_harm']) if option == 'custom' else p['bug_vendor']


def causes(p, option, n=1, b=1, procedure=False, settings_on=False):
    """Runaway causes before anything outside the drive reacts: name -> (events, what the watcher can do about it)."""
    left = .02 if settings_on else p['defaults']
    blind = 1 - (1 - left) * p['self_enc']
    ps, po = (p['proc_set'], p['proc_op']) if procedure else (1., 1.)
    return {
        'sensor chip': n * fit(p['encchip']) * p['run_enc'] * blind,
        'wiring or connector': n * p['wire'] * p['run_wire'] * blind,
        'frozen processor, load rises': n * (fit(p['cpu']) + p['hang']) * p['run_freeze'],
        'wrong setting': n * p['settings'] * p['hep'] * p['run_set'] * (1 - p['self_set']) * ps,
        'operator command': p['sessions'] * p['slip'] * p['slip_harm'] * po,
        'firmware bug, all axes': new_bug(p, option),
        'hardware design flaw, all axes': (p['flaw_custom'] if option in FIRST_BUILD else p['flaw_bought']) * p['run_flaw'],
    }


def dead(p, option):
    """Chance the stop path is dead when needed, after a start-up test. Random part failures are far smaller and left out."""
    raw = {'bought+cut': p['card_dead'], 'bought+modules': p['card_dead'], 'certified+watch': 1 - (1 - p['card_dead'] * p['watch_part']) * (1 - p['sto_dead']),
           'bought+reset': p['reset_dead'], 'custom': p['veto_dead'], 'custom port': p['veto_dead'], 'custom mature': p['card_dead']}[option]
    return raw * (1 - p['test_finds'])


WATCHED = [o for o in OPTIONS if o not in ('bought', 'certified')]
CLAMPED = ('bought+cut', 'bought+modules', 'bought+reset', 'custom', 'custom port', 'custom mature')
ONE_JOINT_STOP = ('bought+reset', 'certified+watch', 'custom', 'custom port', 'custom mature')      # the others cut a whole supply branch
NEW_BOARD = ('bought+cut', 'bought+reset')


def unloaded(option, n, b, whole_branch=False):
    """Loaded joints that lose torque each time the watcher stops something. Each then relies on its own brake."""
    return 1. if option in ONE_JOINT_STOP and not whole_branch else n / b


def escape(p, option, cause, button=True):
    """Chance that one runaway is not stopped. Every option has the same stop button, or none has."""
    miss = 1 - (p['human_stop'] if button else p['human'])
    if option not in WATCHED: return miss
    good = (p['watch_op'] if cause == 'operator command' else p['watch']) * (1 - dead(p, option))
    if option == 'bought+modules': good = good * p['contactor_ok']
    if cause == 'wrong setting' or (option == 'custom' and cause.startswith('firmware')): good = good * (1 - p['same_hand'])
    if (option.startswith('custom') or option == 'bought+reset') and cause.startswith('hardware'): good = good * (1 - p['shared_board'])
    return miss * (1 - good)


def shorts(p, option, n=1):
    """Events that leave a transistor conducting. Turning gates off does nothing for these."""
    flaw = p['flaw_custom'] if option in FIRST_BUILD else p['flaw_bought']
    return {'transistor, random': n * 6 * fit(p['fet']) * p['short'], 'transistor, overstressed': n * p['overstress'] * p['short'],
            'gate driver stuck on': n * fit(p['gatedrv']) * p['gate_on'], 'design flaw': flaw * (1 - p['run_flaw']) * p['short']}


def tree(p, option, n=1, b=1, brake=True, clamp=None, button=True, procedure=False, settings_on=False, whole_branch=False):
    c = causes(p, option, n, b, procedure, settings_on)
    run = {k: v * escape(p, option, k, button) for k, v in c.items()}
    s = shorts(p, option, n)
    clamp = option in CLAMPED if clamp is None else clamp
    surge = b * p['surge'] * (1 - p['self_surge']) * p['surge_kill'] * (p['clamp_dead'] if clamp else 1.)
    per = unloaded(option, n, b, whole_branch); person = p['human_stop'] if button else p['human']
    by_person = sum(c.values()) * person; by_watcher = sum(c.values()) - by_person - sum(run.values())
    limp = {'transistor or driver short': sum(s.values()) * (n / b if option in ('bought+cut', 'bought+modules') else 1.), 'processor stopped': n * (fit(p['cpu']) + p['hang']) * (1 - p['run_freeze']),
            'wiring or sensor fault': n * (p['wire'] * (1 - p['run_wire']) + fit(p['encchip']) * (1 - p['run_enc'])),
            'drive killed by surge': surge, 'runaway that was stopped': by_person * n + by_watcher * per,      # the button stops every joint
            'false stop': b * p['nuisance'] * (option in WATCHED) * per, 'flaw in the new card': p['flaw_card'] * n / b * (option in NEW_BOARD)}
    drop = {k: v * (p['brake_dead'] if brake else 1.) for k, v in limp.items()}
    cut = dead(p, option) if option in CLAMPED else 1.      # torque-off leaves the battery connected
    fire = {k: v * p['second'] * (1 - p['fuse']) * cut for k, v in s.items()}
    if option in FIRST_BUILD: fire['design flaw'] = s['design flaw'] * p['second'] * (1 - p['fuse']) * (1 - (1 - cut) * (1 - p['shared_board']))
    if option == 'bought+cut': fire['flaw in the new card'] = p['flaw_card'] * p['short'] * p['second'] * (1 - p['fuse'])
    lost = {'overstress': n * p['overstress'], 'surge': surge, 'random part failure': n * (6 * fit(p['fet']) + fit(p['gatedrv']) + fit(p['cpu'])),
            'design flaw': (p['flaw_custom'] if option in FIRST_BUILD else p['flaw_bought']) * (1 - p['run_flaw']),
            'flaw in the new card': p['flaw_card'] * n / b * p['surge_kill'] * (option == 'bought+cut')}      # only this card carries motor power
    several = run['firmware bug, all axes'] + run['hardware design flaw, all axes']
    return dict(runaway=run, drop=drop, battery_short=fire, drives_destroyed=lost, no_drive=limp, shorted=s, several_joints_run_away={'shared cause': several})


def total(d): return sum(d.values())


def draw(count=20000, seed=20261221):
    """Each input: split at its likely value, log-uniform either side with equal weight."""
    rng = np.random.default_rng(seed); out = {}
    for k, (lo, mid, hi, *_) in P.items():
        low = np.exp(rng.uniform(math.log(lo), math.log(mid), count)); high = np.exp(rng.uniform(math.log(mid), math.log(hi), count))
        out[k] = np.where(rng.random(count) < .5, low, high)
    out['human_stop'] = np.maximum(out['human_stop'], out['human'])        # a button in hand is never worse than none
    return out


def band(x): return [float(v) for v in np.percentile(x, [5, 50, 95])]


def rank_corr(x, y):
    r = lambda v: np.argsort(np.argsort(v)); return float(np.corrcoef(r(x), r(y))[0, 1])


def system(p, d, shape):
    out = {}
    trees = {o: tree(p, o, **shape) for o in OPTIONS}; drawn = {o: tree(d, o, **shape) for o in OPTIONS}
    for o in OPTIONS:
        out[o] = dict(name=OPTIONS[o], **{top: dict(likely=total(v), p5_p50_p95=band(total(drawn[o][top])),
                      share={k: x / total(v) for k, x in sorted(v.items(), key=lambda kv: -kv[1]) if x} if total(v) else {}) for top, v in trees[o].items()})
        both = {k: total(drawn[k]['runaway']) + total(drawn[k]['drop']) for k in (o, 'bought')}
        out[o]['chance_fewer_than_bought_alone'] = {'runaway': float(np.mean(total(drawn[o]['runaway']) < total(drawn['bought']['runaway']))), 'runaway plus drop': float(np.mean(both[o] < both['bought']))}
        out[o]['chance_top_runaway_cause'] = {k: float(v) for k, v in zip(*[list(drawn[o]['runaway']), np.bincount(np.argmax(
            np.stack([np.broadcast_to(x, d['fet'].shape) for x in drawn[o]['runaway'].values()]), 0), minlength=7) / len(d['fet'])])}
    a, c = total(drawn['bought+cut']['runaway']), total(drawn['custom']['runaway'])
    best = np.argmin(np.stack([total(drawn[o]['runaway']) for o in MAIN]), 0)
    out['compare'] = dict(
        chance_fewest_runaways_of_the_main_five={o: float(np.mean(best == i)) for i, o in enumerate(MAIN)},
        custom_first_build_over_bought_with_cut=band(c / a), custom_mature_over_bought_with_cut=band(total(drawn['custom mature']['runaway']) / a),
        chance_custom_first_build_beats_bought_with_cut=float(np.mean(c < a)),
        chance_custom_first_build_beats_bought_alone=float(np.mean(c < total(drawn['bought']['runaway']))),
        what_moves_that_ratio=dict(sorted(((k, rank_corr(d[k], c / a)) for k in P), key=lambda kv: -abs(kv[1]))[:6]),
        what_moves_bought_with_cut=dict(sorted(((k, rank_corr(d[k], a)) for k in P), key=lambda kv: -abs(kv[1]))[:6]))
    out['pairs'] = pairs(p, d, shape)
    return out


def harms(q, option, shape, **have):
    t = tree(q, option, **shape, **have); return total(t['runaway']), total(t['runaway']) + total(t['drop'])


def pairs(p, d, shape):
    """Head to head at likely inputs and over the draws, as found and with the same cheap steps on every option."""
    out = {}
    for name, have in dict(as_found={}, same_cheap_steps=CHEAP).items():
        x, y = {}, {}
        for o in OPTIONS:
            x[o], y[o] = harms(p, o, shape, **have), harms(d, o, shape, **have)
        for o in ('custom', 'custom port'): x[o + ', whole branch'], y[o + ', whole branch'] = harms(p, o, shape, whole_branch=True, **have), harms(d, o, shape, whole_branch=True, **have)
        beats = lambda a, z: dict(runaway=float(np.mean(y[a][0] < y[z][0])), runaway_plus_drop=float(np.mean(y[a][1] < y[z][1])))
        out[name] = dict(likely={o: dict(runaway=v[0], runaway_plus_drop=v[1]) for o, v in x.items()},
            chance={f'{a} beats {z}': beats(a, z) for a, z in (('bought+cut', 'custom'), ('bought+cut', 'custom, whole branch'), ('bought+cut', 'custom port'), ('bought+modules', 'custom'), ('bought+reset', 'custom'),
                ('bought+reset', 'custom port'), ('bought+reset', 'bought+cut'), ('custom', 'bought'), ('bought+cut', 'bought'), ('bought+reset', 'bought'), ('bought+modules', 'bought'))})
    return out


def next_step(p, d):
    """One joint that already has the cheap things: brake, clamp, tests, settings, button. What does each next step buy?"""
    have = dict(brake=True, clamp=True, procedure=True, settings_on=True, button=True)
    c = lambda *ks: sum(COST[k][1] for k in ks)
    usd = {'bought+reset': c('reset_set', 'watch_joint'), 'bought+modules': c('modules', 'watch_joint'), 'bought+cut': c('card', 'watch_joint'), 'certified': c('certified') - c('drive'),
           'certified+watch': c('certified', 'processor', 'watch_joint') - c('drive'), 'custom': c('custom_card', 'watch_joint') - c('drive')}
    once = {'bought+cut': c('proto_card'), 'bought+reset': c('proto_reset'), 'custom': c('proto_custom')}
    f = lambda q, o: tree(q, o, **have); a, z = f(p, 'bought'), f(d, 'bought'); out = {'already there': dict(runaway=total(a['runaway']), drop=total(a['drop']))}
    for o, u in usd.items():
        x, y = f(p, o), f(d, o); less = total(a['runaway']) - total(x['runaway'])
        out[o] = dict(USD_per_joint=u, USD_once=once.get(o, 0), runaway=total(x['runaway']), drop=total(x['drop']), runaway_cut_p5_p50_p95=band(1 - total(y['runaway']) / total(z['runaway'])),
                      false_stops_allowed=false_stop_limit(p, ONE, o, **have) if o in WATCHED else None,
                      runaways_avoided_per_1000_USD=less / u * 1000, same_with_one_off_cost=less / (u + once.get(o, 0)) * 1000)
    return out


def robot_value(p):
    """24-joint robot: runaways avoided per 1000 USD of extra electronics and prototypes, against bare bought drives."""
    m = money(); base = total(tree(p, 'bought', **R24)['runaway']); out = {}
    for o in OPTIONS:
        if o in ('bought', 'certified', 'custom mature'): continue      # certified differs from bought in nothing this model counts
        usd = m['r24'][o][1] - m['r24']['bought'][1] + {'bought+cut': m['prototypes']['proto_card'][1], 'bought+reset': m['prototypes']['proto_reset'][1], 'custom port': m['prototypes']['proto_custom'][1], 'custom': m['prototypes']['proto_custom'][1]}.get(o, 0)
        less = base - total(tree(p, o, **R24)['runaway']); out[o] = dict(extra_USD=usd, runaways_avoided=less, per_1000_USD=less / usd * 1000)
    less = total(tree(p, 'bought', button=False, **R24)['runaway']) - base
    out['stop button on bare drives'] = dict(extra_USD=COST['estop'][1], runaways_avoided=less, per_1000_USD=less / COST['estop'][1] * 1000)
    less = base - total(tree(p, 'bought', **CHEAP, **R24)['runaway'])
    out['stand, written test and settings, bare drives'] = dict(extra_USD=COST['procedure'][1], runaways_avoided=less, per_1000_USD=less / COST['procedure'][1] * 1000)
    return out


def perfect_veto(p, shape=ONE):
    """Upper bound for the custom idea: a veto that never misses a runaway and never fails, on a first build."""
    q = {**p, 'watch': 1., 'same_hand': 0., 'veto_dead': 0., 'shared_board': 0.}
    same = {**q, 'card_dead': 0.}       # the reset lead would do the same
    return dict(custom_perfect_veto=total(tree(q, 'custom', **shape)['runaway']), bought_with_perfect_watcher=total(tree(same, 'bought+cut', **shape)['runaway']), bought_with_cut=total(tree(p, 'bought+cut', **shape)['runaway']))


def measures(p, d):
    """Start: one loaded joint, bought drive, no brake, settings as found. Add one thing at a time, then in the best order."""
    c = lambda *ks: sum(COST[k][1] for k in ks)
    options = {
        'turn on the encoder-fault settings': (0, dict(settings_on=True)),
        'stand, low limits, written sign and limit test': (c('procedure'), dict(procedure=True)),
        'stop button and contactor': (c('estop'), dict(button=True)),
        'supply clamp': (c('clamp'), dict(clamp=True)),
        'joint brake': (c('brake'), dict(brake=True)),
        'watcher, sensor and supply cut from modules': (c('modules', 'watch_joint'), dict(option='bought+modules')),
        'watcher card, sensor and fast supply cut, prototypes in': (c('card', 'watch_joint', 'proto_card'), dict(option='bought+cut')),
        'watcher, sensor and reset lead, prototypes in': (c('reset_set', 'watch_joint', 'proto_reset'), dict(option='bought+reset')),
        'certified drive instead, nothing watching': (c('certified') - c('drive'), dict(option='certified')),
        'certified drive instead, plus watcher': (c('certified', 'processor', 'watch_joint') - c('drive'), dict(option='certified+watch')),
        'custom drive instead, first build, prototypes only': (c('custom_card', 'watch_joint', 'proto_custom') - c('drive'), dict(option='custom')),
    }
    def harm(q, have):
        have = dict(have); t = tree(q, have.pop('option', 'bought'), brake=have.pop('brake', False), button=have.pop('button', False), **have)
        return total(t['runaway']) + total(t['drop']), total(t['runaway']), total(t['drop'])
    base, drawn = harm(p, {}), harm(d, {})
    rows = {}
    for k, (usd, f) in options.items():
        h, x = harm(p, f), harm(d, f)
        rows[k] = dict(USD=usd, runaway_change=h[1] - base[1], drop_change=h[2] - base[2], runaway_cut_p5_p50_p95=band(1 - x[1] / drawn[1]),
                       chance_it_helps_overall=float(np.mean(x[0] < drawn[0])), avoided_per_1000_USD=(base[0] - h[0]) / usd * 1000 if usd else None)
    have, left, steps = {}, dict(options), []
    while left:
        now = harm(p, have)[0]
        gain = {k: (now - harm(p, {**have, **f})[0]) / max(usd, 1.) for k, (usd, f) in left.items()}
        k = max(gain, key=gain.get)
        if gain[k] <= 0: break
        usd, f = left.pop(k); have.update(f); h = harm(p, have); steps.append(dict(add=k, USD=usd, runaway=h[1], drop=h[2]))
        if 'option' in f: left = {a: v for a, v in left.items() if 'option' not in v[1]}
    return dict(start=dict(runaway=base[1], drop=base[2]), one_at_a_time=rows, best_order=steps)


def money():
    c = lambda i, *ks: sum(COST[k][i] for k in ks)
    def shape(n, b, i):
        parts = {'bought': n * c(i, 'drive'), 'bought+cut': n * c(i, 'drive', 'watch_joint') + b * c(i, 'card'), 'bought+modules': n * c(i, 'drive', 'watch_joint') + b * c(i, 'modules'),
                'certified': n * c(i, 'certified'), 'certified+watch': n * c(i, 'certified', 'watch_joint') + math.ceil(n / 4) * c(i, 'processor'),
                'bought+reset': n * c(i, 'drive', 'watch_joint') + math.ceil(n / 8) * c(i, 'reset_set') + b * c(i, 'clamp'),
                'custom': n * c(i, 'custom_card', 'watch_joint'), 'custom port': n * c(i, 'custom_card', 'watch_joint')}
        return {o: x + c(i, 'estop') for o, x in parts.items()}         # one button and contactor per robot, for every option
    return dict(label='estimate, electronics for loaded joints only; brakes, motors, clamp for the certified rows and all labour left out',
                **{k: {o: [shape(n, b, i)[o] for i in range(3)] for o in shape(1, 1, 1)} for k, (n, b) in dict(one=(1, 1), r24=(16, 6), r48=(32, 12)).items()},
                prototypes={k: list(COST[k][:3]) for k in ('proto_card', 'proto_reset', 'proto_custom')})


def break_even(p, shape=ONE):
    """How good must a custom drive be before it has fewer runaways than a bought drive with a supply cut?"""
    goal = 1.1 * total(tree(p, 'bought+cut', **shape)['runaway']); out = {}      # within a tenth
    for name, keys in dict(bugs_and_flaws=('bug_harm', 'flaw_custom'), bugs_only=('bug_harm',), flaws_only=('flaw_custom',)).items():
        f = lambda s: total(tree({**p, **{k: p[k] * s for k in keys}}, 'custom', **shape)['runaway'])
        lo, hi = 1e-6, 1.
        if f(lo) > goal: out[name] = None; continue
        for _ in range(60):
            m = math.sqrt(lo * hi); lo, hi = (m, hi) if f(m) < goal else (lo, m)
        out[name] = lo
    return out


def one_at_a_time(p, top='runaway'):
    """Swing of each option at one joint when one input goes from low to high."""
    out = {}
    for o in MAIN:
        rows = {k: [total(tree({**p, k: P[k][i]}, o)[top]) for i in (0, 2)] for k in P}
        out[o] = dict(sorted(rows.items(), key=lambda kv: -abs(kv[1][1] - kv[1][0]))[:6])
    return out


def fault_events(p, shape):
    """Times a bare-drive robot stops. Counts events, where tree() counts joints that lose torque."""
    t = tree(p, 'bought', **shape)['no_drive']
    return total(t) - t['runaway that was stopped'] + total(causes(p, 'bought', **shape))


def dead_break_even(p, shape=R24):
    """Chance that a bought drive's stop path is dead when needed, at which the first custom build has as few runaways."""
    goal = total(tree(p, 'custom', **shape)['runaway']); out = {}
    for o, k in {'bought+cut': 'card_dead', 'bought+reset': 'reset_dead'}.items():
        f = lambda x: total(tree({**p, k: x, 'test_finds': 0.}, o, **shape)['runaway'])
        lo, hi = 0., 1.
        for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < goal else (lo, m)
        out[o] = dict(break_even=lo, assumed=p[k] * (1 - p['test_finds']))
    return out


def reality(p, d):
    """Cross-checks against published field experience. Weak: different machines."""
    stops = fault_events
    r = {k: dict(likely_h=float(HOURS / stops(p, s)), p5_p50_p95_h=band(HOURS / stops(d, s))) for k, s in dict(r24=R24, r48=R48).items()}
    c = causes(p, 'bought', **R24); built_in = c['wrong setting'] + c['firmware bug, all axes'] + c['hardware design flaw, all axes']
    return dict(hours_between_drive_faults=r, published_field_robots_h=[6, 20], built_in_share_of_runaway_causes=built_in / total(c), hse_built_in_share=.44 + .15 + .06)


def wiring_case(p, target_h=13.):
    """Sensitivity case, not a check against field data. Raise wiring, overstress and hangs together until a 24-joint robot
    stops as often as published field robots did. We chose what to raise, so what then dominates is not a finding."""
    keys = ('wire', 'overstress', 'hang')
    def every(s): return HOURS / fault_events({**p, **{k: p[k] * s for k in keys}}, R24)
    lo, hi = 1., 1e4
    for _ in range(60): m = math.sqrt(lo * hi); lo, hi = (m, hi) if every(m) > target_h else (lo, m)
    q = {**p, **{k: p[k] * lo for k in keys}}
    return dict(scale=lo, hours_between=every(lo), wiring_failures_per_joint=q['wire'], runaway={o: total(tree(q, o, **R24)['runaway']) for o in OPTIONS})


def false_stop_limit(p, shape=ONE, option='bought+cut', **have):
    """False stops per branch in 500 h at which a watcher causes as many drops as it prevents runaways."""
    h = lambda o, rate: harms({**p, 'nuisance': rate}, o, shape, **have)[1]
    return (h('bought', 0.) - h(option, 0.)) / (h(option, 1.) - h(option, 0.))


def by_drive_mode(p):
    """The encoder-fault settings are checked in position mode only. A robot that sends current commands gets nothing from them."""
    run = lambda q, s, o='bought', **have: total(tree(q, o, **s, **have)['runaway'])
    return {name: {mode: dict(as_found=run(q, s), stand_and_written_test=run(q, s, procedure=True), those_plus_settings=run(q, s, **CHEAP), those_plus_reset_lead=run(q, s, 'bought+reset', **CHEAP))
                   for mode, q in dict(position_mode=p, current_mode={**p, 'self_enc': 0.}).items()} for name, s in dict(one=ONE, r24=R24).items()}


def handbook_share(p):
    """How much of what goes wrong on one joint do published part failure rates explain?"""
    t = tree(p, 'bought'); parts = 6 * fit(p['fet']) + fit(p['gatedrv']) + fit(p['cpu']) + fit(p['encchip'])
    return dict(part_failures=parts, everything=total(t['no_drive']) + total(t['runaway']), share=parts / (total(t['no_drive']) + total(t['runaway'])))


FMEA = [  # cause, rate, what the joint does, bought alone, bought + cut, bought + reset lead, certified, custom
    ('Transistor shorts', lambda p: shorts(p, 'bought')['transistor, random'] + shorts(p, 'bought')['transistor, overstressed'], 'Drags or locks. No sustained runaway', 'Fuse only', 'Fuse, then branch cut. Drag stays', 'Reset useless. Fuse, then main contactor. Drag stays', 'Fuse only. Maker warns of up to 180 electrical degrees', 'Gate stop useless. Branch cut. Drag stays'),
    ('Gate driver sticks on', lambda p: fit(p['gatedrv']) * p['gate_on'], 'As a shorted transistor', 'Fuse only', 'Branch cut', 'Reset useless. Fuse, then main contactor', 'Gate power removed, may help. Fuse', 'Enable may not reach the stage. Branch cut'),
    ('Processor stops', lambda p: fit(p['cpu']) + p['hang'], 'Jams within a few degrees if the load stays put. Slips and drops the load if the load rises', 'Person', 'Watcher and cut', 'Watcher and reset', 'Person presses stop', 'Own veto'),
    ('Firmware bug, every axis', lambda p: p['bug_vendor'], 'Any joint, or all, can run away', 'Person', 'Watcher and cut', 'Watcher and reset', 'Person presses stop', 'Own veto, same author unless open firmware is ported'),
    ('Position sensor slips or misreads', lambda p: fit(p['encchip']) * p['run_enc'], 'Runs away', 'Two settings, off as shipped, position mode only', 'Settings, then output sensor', 'Settings, then output sensor', 'Drive checks, then person', 'Own check, then output sensor'),
    ('Wire or connector', lambda p: p['wire'], 'Mostly limp or jammed', 'Settings, timeout', 'Settings, then output sensor', 'Settings, then output sensor', 'Drive checks', 'Own check'),
    ('Returned energy meets an open supply', lambda p: p['surge'], 'Drive can be destroyed', 'Firmware limit, may be too slow', 'Clamp', 'Clamp', 'Needs a clamp you add', 'Clamp'),
    ('Wrong setting', lambda p: p['settings'] * p['hep'], 'Can run away at first start', 'Set-up test', 'Watcher, unless it shares the mistake', 'Watcher, unless it shares the mistake', 'Set-up test, person', 'Veto, unless it shares the mistake'),
    ('Watcher or stop path dead', lambda p: p['card_dead'] * (1 - p['test_finds']), 'Nothing until a second fault', 'None fitted', 'Start-up test. Processor stall cuts power', 'Start-up test: drive must vanish from the bus', 'None fitted', 'Start-up test'),
    ('Watcher trips falsely', lambda p: p['nuisance'], 'Power goes. Load falls without a brake', 'None fitted', 'Every joint on the branch needs its brake', 'One joint needs its brake', 'None fitted', 'One joint needs its brake'),
    ('Operator command', lambda p: p['sessions'] * p['slip'] * p['slip_harm'], 'Moves as told, wrongly', 'Person', 'Speed and position limits', 'Speed and position limits', 'Person presses stop', 'Speed and position limits'),
    ('Flaw in a first supply cut or watcher board', lambda p: p['flaw_card'], 'Joints lose power. The cut card can also damage drives', 'None fitted', 'Brake, fuse', 'Brake. Carries no motor power', 'None fitted', 'Counted in the drive'),
    ('Unproven drive hardware', lambda p: p['flaw_custom'], 'Anything above, on every axis', 'Small', 'Small', 'Small', 'Smallest', 'Largest new hardware risk'),
]


def write_fmea(p):
    with open(HERE / 'fmea.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['cause', 'likely per joint or robot in 500 h', 'what the joint does', 'bought alone', 'bought with cut', 'bought with reset lead', 'certified', 'custom'])
        for r in FMEA: w.writerow([r[0], f'{r[1](p):.2g}', *r[2:]])


def report(count=20000):
    d = draw(count)
    return dict(label='estimate', unit=f'expected events in {HOURS:.0f} powered hours', inputs=len(P), judgement_inputs=sum(v[4].startswith('ours') for v in P.values()),
                one_joint=system(LIKELY, d, ONE), robot_24=system(LIKELY, d, R24), robot_48=system(LIKELY, d, R48), measures=measures(LIKELY, d), next_step=next_step(LIKELY, d), robot_24_value=robot_value(LIKELY), perfect_veto=dict(one=perfect_veto(LIKELY), r24=perfect_veto(LIKELY, R24)),
                money_USD=money(), break_even_scale=dict(one=break_even(LIKELY), r24=break_even(LIKELY, R24), r48=break_even(LIKELY, R48)), swings_one_joint=one_at_a_time(LIKELY), dead_stop_break_even_r24=dead_break_even(LIKELY), reality=reality(LIKELY, d), wiring_case=wiring_case(LIKELY),
                false_stop_limit_per_500h={name: {o: {k: false_stop_limit(LIKELY, s, o, **have) for k, s in dict(one=ONE, r24=R24, r48=R48).items()} for o in ('bought+cut', 'bought+modules', 'bought+reset')} for name, have in dict(as_found={}, same_cheap_steps=CHEAP).items()}, handbook=handbook_share(LIKELY), by_drive_mode=by_drive_mode(LIKELY))


def rounded(x):
    if isinstance(x, dict): return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rounded(v) for v in x]
    return float(f'{float(x):.3g}') if isinstance(x, (float, np.floating)) else x


if __name__ == '__main__':
    write_fmea(LIKELY); r = rounded(report()); (HERE / 'results.json').write_text(json.dumps(r, indent=1) + '\n')
    for s in ('one_joint', 'robot_24', 'robot_48'):
        print(s)
        for o in OPTIONS: print(f'  {o:16}', *(f"{t} {r[s][o][t]['likely']}" for t in ('runaway', 'drop', 'battery_short', 'drives_destroyed', 'several_joints_run_away')))
    print(json.dumps({k: r[k] for k in ('robot_24_value', 'perfect_veto', 'wiring_case', 'break_even_scale', 'false_stop_limit_per_500h', 'handbook')}, indent=1))
