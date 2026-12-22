"""One whole draw of the shake study worked out again with plain arithmetic, for tests/test_shake.py. SPDX-License-Identifier: MIT

Written from SHAKE.md, STOPBOARD.md and the comments in params.csv, not from model.py. It imports nothing from the study: every constant is typed in here, and distances are read from the source studies.
It covers two whole-robot plans: the bought drive on every joint, and Revision E on every joint.
"""
import json, math
from pathlib import Path
S = Path(__file__).resolve().parent.parent; load = lambda p: json.loads((S / p).read_text()); MONTH = 52 / 12


def distances():
    """Worst distance off the planned curve with a 20 ms brake, mm, for (joint, drive, what works). Slowest-noticed fault (frozen sensor) kept apart, because it is stretched by the time to notice."""
    live, check, wired = load('faultwire/results/live.json'), load('faultwire/results/check.json'), load('faultwire/results/summary.json'); watch = load('watcher/results/summary.json'); part = load('currentcheck/results/partial.json')['gears']['8:1']; arm = load('shake/arm_weak.json')['ways']; out = {}
    for joint, kind, runs, weak in (('leg', 'heavy', 'third_heavy', part), ('arm', 'arm', 'third_arm', arm)):
        g = {}
        for r in load(f'guard/results/{runs}.json')['runs']: g[r['arrangement'], r['fault']] = max(g.get((r['arrangement'], r['fault']), 0), r['off_path_mm'])
        card = {f: x for (a, f), x in g.items() if a == 'd'}; full = {f: x for (a, f), x in g.items() if a == 'f'}; own = {f: x for (a, f), x in g.items() if a == 'e'}
        if not own:      # GUARD ran no Revision E arm: FAULTWIRE's three faults replace f's
            own = dict(full); w = wired['arm']['ways']['Revision E with its wire']
            for a, b in (('processor frozen', 'processor freezes'), ('stuck at full voltage', 'stuck at full voltage'), ('stuck at full voltage, reversed', 'stuck at full voltage, reversed')): own[b] = w[a]['20']['worst_past_plan_mm']
        alive = lambda way: max(x[way]['20']['worst_past_plan_mm'] for f, x in live[kind]['faults'].items() if 'program alive' in f); top = lambda way: max(x['worst_past_plan_mm'] for s, x in weak[way].items() if s != 'healthy stop')
        bare, moteus, reve = max(alive('wire and reset lead, 100 ms'), top('as sold')), max(max(x['worst_past_plan_mm'] for x in check[kind]['faults'].values()), top('current check 2')), max(alive('Revision E with its wire'), top('Revision E'))
        late = max(x['hand_mm'] for f, x in watch['wire_' + kind].items() if f.startswith('Revision E | ') and 'healthy' not in f)      # it stops itself, its wire fails
        frozen = 'motor angle sensor freezes'; rest = lambda t: max(x for f, x in t.items() if f != frozen)
        out[joint, 'stock'] = dict(all=(max(rest(full), moteus), full[frozen]), checks=(max(rest(full), bare), full[frozen]), card=(max(rest(card), bare), card[frozen]))
        out[joint, 'custom'] = dict(all=(max(rest(own), reve), own[frozen]), checks=(max(rest(own), bare), own[frozen]), card=(max(rest(card), top('as sold'), late), card[frozen]))
    return out


def robot(v, route, fit, brake, slow_arm):
    """USD for one draw v (plain floats). fit: the finger curves. brake: the fitted healthy stop, three numbers. slow_arm: the arm's share of the heavy joint's travel with a 60 ms brake."""
    own = route == 'custom'; usd = 0.
    # wishes and parts, whole robot
    usd += v['w_open'] * (0. if own else .25) + v['w_sim'] * (.40 if own else .15) + (v['custom_robot'] if own else 0.)
    # fingers
    quiet = math.sqrt(1 - v['common'])
    if own: reading, spread, loop, age = v['reve_codes'] * 4.9 / (4 if v['sense_ok'] else 1), math.sqrt(75), min(v['loop'], .25), 0.
    else: reading, spread, loop, age = v['codes'] * 20.2 * (.5 + .5 * v['before']), 1., v['loop'], v['read_delay']
    slow, fast = reading * v['slow_share'] * quiet, reading * math.sqrt(1 - v['slow_share'] ** 2) / spread; x = math.hypot(slow, fast / fit['fast_per_slow'])
    curve = lambda c: c['top'] * x ** c['steep'] / (x ** c['steep'] + c['half'] ** c['steep']); quick, lazy = fit['0.25'], fit['1.0']; t = min(1., max(0., math.log(loop / .25) / math.log(4)))
    lost = v['fine'] * ((1 - t) * 100 * curve(quick) + t * 100 * (1 - (1 - curve(lazy)) * lazy['perfect'] / quick['perfect']) + .7 * age / .64); lost = min(100., max(0., lost)); usd += v['v_hand'] * min(1., max(0., (lost - 5) / (v['useless_at'] - 5)))
    # arms and legs
    healthy = lambda ms: brake[0] * ms * ms + brake[1] * ms + brake[2]; ms = v['brake_ms']; reset_fails = not own and not v['reset_ok']
    for joint, hold, step, rest, branches in (('arm', 3.2, .0039, .117, 2), ('leg', 17.3, .013, .39, 4)):
        near = 16.4 / 30.5 if joint == 'arm' else 1.; size = near if joint == 'leg' or ms <= 20 else slow_arm if ms >= 60 else near + (slow_arm - near) * (ms - 20) / 40
        works = 'card' if not v['guard_ok'] else 'all' if v['own_ok' if own else 'check_ok'] else 'checks'; most, frozen = distances_()[joint, route][works]
        go = size * healthy(ms) * (1 + .03 * (v['inertia'] - .00031) / .00028) + (1 + .0036 * (ms - 20)) * (max(most, frozen * v['notice']) - near * healthy(20.)) + (28 * near if reset_fails else 0.)
        dead = go > v['allow_mm'] or reset_fails and not v['fix_ok']; rub = rest * v['friction']; blur = min(1., (math.hypot(rub, step * slow / 20) - rub) / (.05 * hold)); usd += v['v_loaded'] * (1. if dead else blur)
        seen = .1 if own else 0.; f = v['common_faults']; bug = .01 + .0576 * v['custom_bugs'] if own else .013; flaw = .0225 * v['custom_flaws'] if own else .00075
        miss = lambda on: .9 * (f * (.0384 * (1 - .81 * .976 * on) + .0060 * (1 - .4 * .976 * on) + .00285 * (1 - .9 * .976 * on)) + bug * (1 - .9 * (1 - seen) * .976 * on) + flaw * (1 - .855 * .976 * on)) * (1 - v['self_catch'] if own and not on else 1)
        span = v['powered_h'] / 500; usd += min(span * (v['false_stop'] * branches * v['stop_usd'] + v['harm_usd'] * miss(1) / 2), span * v['harm_usd'] * miss(0) / 2)
    # work: both stop boards once. STOPBOARD.md: logic 214 desk + 231 bench hours, branch 79 + 83, at a beginner's pace of 1.4 and 0.9; 45% again with chance 0.5 and 0.55
    logic, branch = (a * (d * v['paper'] / .9 + b * v['learner'] / 1.4) * v['stop_h'] for a, d, b in ((1.225, 214, 231), (1.2475, 79, 83))); part = v['custom_watch'] if own else 1.; hours, cash, weeks = logic * part + branch, 1350 * part + 2015, 0.
    if own:
        again = 1 / v['custom_first'] - 1; hours += v['custom_h'] * (1220 * v['paper'] + 490 * v['learner'] + 2 * 250 * v['learner']) + again * 100 * v['learner'] + 26; cash += v['custom_usd'] * (3 + again) + 1000; weeks += v['board_weeks'] * (1 + again)
    else: hours += 72 + 150 * v['addon_h'] * v['paper'] + (60 * v['learner'] if reset_fails else 0); cash += 194 + (200 if reset_fails else 0); weeks += 3 if reset_fails else 0
    if not v['in_stock']: weeks += v['out_months'] * MONTH * (v['same_chip'] if own else 1.)
    return usd + hours * (v['hour_usd'] + v['month_usd'] / (v['hours_week'] * MONTH)) + cash + weeks / MONTH * v['month_usd']


_kept = {}
def distances_():
    if not _kept: _kept.update(distances())
    return _kept
