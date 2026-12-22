"""Months, cash and hours for one learner on each route to a robot joint, a tested two-joint arm and 24 joints. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.schedule.model      (from independent/commercial; writes results.json)

One person does the work, so tasks queue for that person. Deliveries run in parallel with other work. All routes in a trial share the same
owner: the same skill and delivery luck. Headline results fix the owner's time at 15 hours a week, because nobody has stated it. Hours, chances
and most prices are ESTIMATES. Nothing here was measured. Every custom route is assumed to work in the end; the bought stop is not.

Corrected 2026-12-22 after a review: every route now pays for practice in the test environment, for both stop boards of STOPBOARD.md, and for our
own firmware where the drive's firmware is open. counts=OLD gives back the numbers published before. "Tested arm" is not "safe to stand near".
"""
from pathlib import Path
import csv, json, math, sys
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; WPM = 52 / 12
P = {r['name']: r for r in csv.DictReader((HERE / 'params.csv').read_text().splitlines(), delimiter='|')}
PRICE = {r['id']: tuple(float(r[k]) for k in ('low', 'likely', 'high')) for r in csv.DictReader((ROOT / 'architecture/prices.csv').read_text().splitlines())}
PLAN = json.loads((ROOT / 'measurement/plan.json').read_text()); KIT, SETS, TESTS, CH = PLAN['kit'], PLAN['sets'], PLAN['tests'], PLAN['chances']
ROBOT = json.loads((ROOT / 'architecture/model.json').read_text())['robots']['24 | 1']
ROUTES = {'actuators': 'Bought closed actuators and our stop boards', 'moteus': 'Bought moteus, our firmware and stop boards', 'fork': 'Changed copy of open moteus',
          'custom': 'Revision E, all custom', 'hybrid': 'moteus first, custom only if tests demand it', 'certified': 'Certified torque-off drives and our stop boards'}
EXTRA = {'bare_sto': 'Certified torque-off drives with nothing watching them. Not a tested arm'}
MAX_SPINS = 8; HOURS = 15.; AGAIN = .45                                         # one replaced stop board costs 45% of its hours again, STOPBOARD's hours.py
NEW = ('h_practice', 'h_addon', 'usd_addon', 'custom_watch') + tuple(f'h_{b}{x}' for b in ('logic', 'branch') for x in ('', '_up', '_test'))      # drawn from a stream of their own, so the old draws stay the same
ALL, OLD = frozenset(('practice', 'firmware', 'boards')), frozenset(); REVIEWER = frozenset(('firmware', 'boards', 'schedule hours'))      # what a run charges for
OWN_STOP = ('custom', 'fork', 'certified')                                      # drives with their own stop input: only custom_watch of the logic board is left


def schedule(tasks):
    """tasks: list of (name, work weeks, wait weeks, names it needs). One worker takes the first ready task in list order, but
    a task with no work, such as placing an order, never queues behind work. The wait starts when its work ends and does not occupy the worker. Returns {name: finish week}."""
    done, now, left = {}, 0.0, list(tasks)
    while left:
        ready = [t for t in left if all(done.get(n, math.inf) <= now + 1e-9 for n in t[3])]
        if ready:
            t = next((x for x in ready if x[1] == 0), ready[0]); now += t[1]; done[t[0]] = now + t[2]; left.remove(t)
        else:
            later = [max(done[n] for n in t[3]) for t in left if all(n in done for n in t[3])]
            if not later: raise ValueError('tasks wait for something that never happens')
            now = min(later)
    return done


def kit(names): return {k: sum(KIT[n]['usd'][i] for n in names) for i, k in enumerate(('low', 'likely', 'high'))}, sum(KIT[n]['hours'] for n in names)


BARE = SETS['bare'] + ['stream']; MOVE = SETS['moving']; FIVE = list(dict.fromkeys(MOVE + ['scope', 'cell', 'weights', 'wheel', 'debugger', 'stream']))
BENCH = [n for n in MOVE if n not in ('drive',)] + ['scope', 'debugger']         # what somebody testing his own board needs
ACT = ['link', 'supply', 'meter', 'stop', 'energy', 'rig']                        # an actuator with leads: no soldering, no separate motor
five_tests_h = sum(TESTS[t]['hours'] for t in ('latency', 'cut', 'freeze', 'noise', 'touch'))


def tri(rng, a, b, c): return b if a == c else float(rng.triangular(a, b, c))


def draw(rng, fixed=None):
    v = {k: tri(rng, *(float(r[x]) for x in ('low', 'likely', 'high'))) for k, r in P.items() if k not in NEW}
    v |= {'$' + k: tri(rng, *PRICE[k]) for k in ('motor_A', 'r4', 'enc_out', 'enc_two', 'force_A', 'brake_motor', 'bank', 'adc', 'mount')}
    v |= {'kit_' + k: tri(rng, *x['usd']) for k, x in KIT.items()}
    for s in ('smart', 'moteus', 'sto', 'custom as costed'):             # split normal through the architecture study's 5, 50 and 95% points
        lo, mid, hi = ROBOT[s]['p5_p50_p95']; z = rng.standard_normal(); v['robot_' + s] = mid + z * ((hi - mid) if z > 0 else (mid - lo)) / 1.645
    v |= {'u_spin': rng.random(MAX_SPINS), 'u_stop': rng.random(MAX_SPINS), 'u_block': rng.random(), 'u_need': rng.random(4), 'u_fix': rng.random(3)}
    own = rng.spawn(1)[0]; v |= {k: tri(own, *(float(P[k][x]) for x in ('low', 'likely', 'high'))) for k in NEW} | {'u_card': own.random(MAX_SPINS)}
    return v | (fixed or {})


def likely():
    v = {k: float(r['likely']) for k, r in P.items()} | {'$' + k: PRICE[k][1] for k in PRICE} | {'kit_' + k: x['usd'][1] for k, x in KIT.items()}
    v |= {'robot_' + s: ROBOT[s]['p5_p50_p95'][1] for s in ROBOT}
    return v | dict(u_spin=np.ones(MAX_SPINS), u_stop=np.ones(MAX_SPINS), u_card=np.ones(MAX_SPINS), u_block=1.0, u_need=np.ones(4), u_fix=np.zeros(3))


def spins(q, u):
    """Boards replaced before one is good enough: each has chance q of needing another. Capped at MAX_SPINS."""
    n = 0
    while n < MAX_SPINS and u[n] < q: n += 1
    return n


def p_need(v=None):
    """Chance custom is still needed after the bench tests, from the chances in plan.json and the rule in MEASURE.md."""
    g = {k: x[0] for k, x in CH.items()}; v = v or likely(); bad = 1 - v['fix_works']
    stands = dict(sensing=(1 - g['noise.noise']) * (1 - g['touch.works']) * (1 - g['touch.insensitive']), reaction=1 - g['latency.fast'] * g['latency.reaction'],
                  stop=(1 - g['cut.stops']) * (1 - g['freeze.frozen']))
    ok = 1 - v['later']
    for s in stands.values(): ok *= 1 - s * bad
    return 1 - ok, stands


STANDS = p_need()[1]


def need(v):
    """What the bench tests show in this trial. The stop is settled before the arm, the other reasons after it.
    Returns (stop needs its fix, that fix fails too, another reason needs a fix, custom needed after the arm)."""
    if 'force' in v: return False, False, bool(v['force']), bool(v['force'])      # to compare the same trial with and without the need
    real = {k: v['u_need'][i] < x for i, (k, x) in enumerate(STANDS.items())}; dead = {k: r and v['u_fix'][i] > v['fix_works'] for i, (k, r) in enumerate(real.items())}
    return real['stop'], dead['stop'], real['sensing'] or real['reaction'], dead['sensing'] or dead['reaction'] or v['u_need'][3] < v['later']


def own_board(v, T, C, who, start, scale=1.0, kit_task=None):
    """Tasks and cash for a motor board of our own, up to 'proven'. who is 'custom' or 'fork'. Returns the number replaced."""
    L, D, W = v['learner'], v['paper'], v['w_board']; block = v['u_block'] < v['b_' + who]; n = max(spins(v['q_' + who], v['u_spin']), int(block))
    T.append((who + ' order', (v['h_' + who] * D + v[f'h_{who}_fw'] * D) * scale, W, start)); C.append((who + ' order', v['usd_' + who]))
    T.append((who + ' up', v[f'h_{who}_up'] * L * scale, 0, [who + ' order'] + (kit_task or []))); last = who + ' up'
    for i in range(n):
        T.append((f'{who} redo {i+1}', v['h_respin'] * L * scale, W, [last])); C.append((f'{who} redo {i+1}', v['usd_' + who]))
        T.append((f'{who} up {i+2}', v['h_respin_up'] * L * scale, 0, [f'{who} redo {i+1}'])); last = f'{who} up {i+2}'
        if i == 0 and block: T.append((who + ' turns', 0, 0, [last]))
    if not block: T.insert([t[0] for t in T].index(who + ' up') + 1, (who + ' turns', 0, 0, [who + ' up']))
    more = v[f'h_{who}_test'] * L + (v['h_custom_fw2'] * D if who == 'custom' else 0)
    T.append((who + ' proven', more * scale, 0, [last])); return n


def stop_board(v, T, C, kind, start, share=1.0):
    """One board of ours: 'stop' (logic: watcher, reset leads, brakes) or 'card' (branch: fuse, supply cut, clamp). Returns the number replaced."""
    counts = v.get('counts', ALL); new = 'boards' in counts and 'schedule hours' not in counts; L, D, W = v['learner'], v['paper'], v['w_board']
    if new:         # STOPBOARD's hours are already a beginner's. Divide by the likely pace before this trial's pace is applied
        h = 'h_' + dict(stop='logic', card='branch')[kind]; L, D = L / float(P['learner']['likely']), D / float(P['paper']['likely'])
        design, up, test = v[h] * D * share, v[h + '_up'] * L * share, v[h + '_test'] * L * share; again, reup = AGAIN * design, AGAIN * (up + test)
    else: design, up, test, again, reup = v['h_' + kind] * D * share, v[f'h_{kind}_up'] * L * share, v[f'h_{kind}_test'] * L * share, v['h_respin'] * L, v['h_respin_up'] * L
    n = spins(v['q_' + kind], v['u_card' if kind == 'card' and 'boards' in counts else 'u_stop'])
    T.append((kind + ' order', design, W, start)); C.append((kind + ' order', v['usd_' + kind])); T.append((kind + ' up', up, 0, [kind + ' order'])); last = kind + ' up'
    for i in range(n):
        T.append((f'{kind} redo {i+1}', again, W, [last])); C.append((f'{kind} redo {i+1}', v['usd_' + kind]))
        T.append((f'{kind} up {i+2}', reup, 0, [f'{kind} redo {i+1}'])); last = f'{kind} up {i+2}'
    T.append((kind + ' proven', test, 0, [last])); return n


def outside_stop(v, T, C, name, start, old):
    """Everything outside the drive that stops a joint. Both boards when they are counted, else the one board the first version charged. Returns (replaced, tasks the arm waits for)."""
    if 'boards' not in v.get('counts', ALL): return (stop_board(v, T, C, old, start), [old + ' proven']) if old else (0, [])
    n = stop_board(v, T, C, 'stop', start, v['custom_watch'] if name in OWN_STOP else 1.0); return n + stop_board(v, T, C, 'card', start), ['stop proven', 'card proven']


def route(name, v):
    """One trial of one route. Work is built in hours and turned into weeks once, by hours_week."""
    counts = v.get('counts', ALL); T, C = [], []; buy = lambda names: sum(v['kit_' + n] for n in names); hrs = lambda names: sum(KIT[n]['hours'] for n in names); motor = power = 0
    joint = {k: v['$' + k] for k in ('motor_A', 'r4', 'enc_out', 'enc_two', 'force_A', 'brake_motor', 'bank', 'adc', 'mount')}
    sense = joint['force_A'] + joint['adc'] + joint['brake_motor'] + joint['bank'] + joint['mount']; learn = None
    stop_bad, stop_dead, fix, trig = need(v); reset = name in ('moteus', 'hybrid') or name == 'fork' and 'boards' not in counts; stop_bad &= reset; stop_dead &= reset      # these rely on the drive's reset line. A changed copy has its own stop input
    def stop_fix(after):
        """The reset line and the supply cut both failed on the bench: try the smaller fix before designing the stop board."""
        if not stop_bad: return after
        T.append(('stop fix', v['h_fix'] * v['learner'], v['w_fix'], after)); C.append(('stop fix', v['usd_fix'])); return ['stop fix']
    def firmware(after):
        """Our own checks in open drive firmware. Closed drives cannot take them, and Revision E's own firmware hours already hold them."""
        if 'firmware' in counts: T.append(('firmware', v['h_addon'] * v['paper'], 0, after)); C.append(('addon', v['usd_addon'])); safe.append('firmware')
    safe = []
    if name in ('moteus', 'hybrid', 'certified', 'bare_sto'):
        C += [('bare kit', buy(BARE)), ('motor kit', buy([n for n in MOVE if n not in BARE])), ('test kit', buy([n for n in FIVE if n not in MOVE + BARE]))]
        T += [('buy bare', 0, v['w_drive'], []), ('bare drive', hrs(BARE) + TESTS['noise']['hours'], 0, ['buy bare']), ('buy motor', 0, v['w_drive'], ['bare drive']),
              ('turns', hrs([n for n in MOVE if n not in BARE]), 0, ['buy motor']), ('bench', max(0.0, v['h_bench'] - hrs(['stream']) - TESTS['noise']['hours']), 0, ['turns'])]
        learn = ('bare drive', ['bare kit']); first = 'turns'
        sto = name in ('certified', 'bare_sto')
        if sto: T += [('buy sto', 0, v['w_drive'], ['bench']), ('sto wired', v['h_sto'] * v['learner'], 0, ['buy sto'])]; C += [('sto drives', 2 * v['usd_sto'])]
        if sto: safe += ['sto wired']
        else: firmware(['bench'])
        if name == 'bare_sto': C += [('clamp', v['usd_clamp'])]
        elif name == 'hybrid' and stop_dead: start = stop_fix(['bench']); motor = own_board(v, T, C, 'custom', start, scale=v['carry']); power, more = outside_stop(v, T, C, 'custom', ['custom turns'], None); safe += ['custom proven'] + more; trig = True
        else: power, more = outside_stop(v, T, C, name, stop_fix(['bench']), 'stop'); safe += more      # it carries the clamp. A certified drive still needs something to notice the fault
        h_arm, h_joint, w24 = 'h_arm', 'h_joint', 'w_24'; C += [('arm', 2 * (joint['motor_A'] + (0 if sto else joint['r4']) + joint['enc_out'] + sense))]
    elif name == 'actuators':
        C += [('first actuator', v['usd_actuator'] + buy(ACT))]; T += [('buy actuator', 0, v['w_actuator'], []), ('turns', v['h_actuator_on'], 0, ['buy actuator'])]
        T += [('bench', v['h_bench'], 0, ['turns'])]; C += [('test kit', buy([n for n in FIVE if n not in ACT + ['drive', 'finger', 'stream', 'solder']]) + buy(['solder']))]
        learn = ('turns', ['first actuator']); first = 'turns'; power, more = outside_stop(v, T, C, name, ['bench'], 'card'); safe += more; h_arm, h_joint, w24 = 'h_arm_act', 'h_joint_act', 'w_24'
        C += [('arm', v['usd_actuator'] + 2 * (joint['enc_out'] + sense))]
    else:
        C += [('bench', buy(BENCH))]; T += [('buy bench', 0, v['w_drive'], []), ('bench ready', hrs(BENCH), 0, ['buy bench'])]
        motor = own_board(v, T, C, name, [], kit_task=['bench ready'])
        if name == 'fork': firmware(['fork turns'])
        power, more = outside_stop(v, T, C, name, stop_fix([name + ' turns']), 'stop' if name == 'fork' else None); safe += [name + ' proven'] + more
        learn = (name + ' up', ['bench', name + ' order']); first = name + ' turns'; h_arm, h_joint, w24 = 'h_arm', 'h_joint', 'w_24_board'
        C += [('test kit', buy([n for n in FIVE if n not in BENCH + ['drive', 'stream']])), ('arm', 2 * (joint['motor_A'] + joint['enc_two'] + sense))]
    C += [('frame', v['usd_frame'] + v['usd_power'])]
    T += [('buy arm', 0, v['w_mech'], [first]), ('build arm', v[h_arm], 0, ['buy arm'])]
    T += [('tested arm', v['h_soft'] * v['learner'], 0, ['build arm'] + safe)]
    ready = ['tested arm']; early = name == 'hybrid' and stop_dead; trig = trig and name == 'hybrid'
    if name == 'hybrid' and not early:
        if fix or trig: T += [('small fix', v['h_fix'] * v['learner'], v['w_fix'], ['tested arm'])]; C += [('small fix', v['usd_fix'])]; ready = ['small fix']
        if trig: motor = own_board(v, T, C, 'custom', ready, scale=v['carry']); ready = ['custom proven']
    ours = 'custom' if name == 'custom' or trig else 'fork' if name == 'fork' else None
    if ours: T += [('versions', v[f'h_{ours}_more'] * v['learner'], v['w_board'], ready)]; C += [('versions', 2 * v['usd_' + ours] + v['usd_test'])]; ready = ['versions']; w24 = 'w_24_board'
    base = {'actuators': 'smart', 'custom': 'custom as costed', 'certified': 'sto', 'bare_sto': 'sto'}.get(name, 'moteus')
    if trig: base = 'custom as costed'
    C += [('robot', v['robot_' + base] + (v['usd_fork_robot'] if name == 'fork' else 0))]
    T += [('buy 24', 0, v[w24], ready), ('24 joints', 24 * v[h_joint] + v['h_fleet'] * v['learner'], 0, ['buy 24'])]
    if 'practice' in counts: T = [('practice', v['h_practice'], 0, [])] + [(a, h, w, p or ['practice']) for a, h, w, p in T]      # step 1: nothing is bought or designed until it is done
    done = schedule([(a, h / v['hours_week'], w, p) for a, h, w, p in T]); hours = {a: h for a, h, _, _ in T}; cash = dict(C)
    upto = lambda name: sum(h for a, h in hours.items() if done[a] <= done[name] + 1e-9); never = math.inf if stop_dead and name != 'hybrid' else 0     # no working stop, so no tested arm on this route
    return dict(first=done[first] / WPM, arm=done['tested arm'] / WPM + never, all24=done['24 joints'] / WPM + never, learn=done[learn[0]] / WPM, learn_cash=sum(cash[c] for c in learn[1]), learn_hours=upto(learn[0]),
                arm_hours=upto('tested arm'), arm_wait=done['tested arm'] / WPM + never - upto('tested arm') / v['hours_week'] / WPM, hours=sum(hours.values()), arm_cash=sum(c for a, c in C if a not in ('robot', 'versions', 'small fix') and not (name == 'hybrid' and not early and a.startswith('custom'))), cash=sum(c for _, c in C),
                motor_respins=motor, power_respins=power, triggered=trig, stop_fixed=stop_bad, no_stop=bool(never) or early)


def run(n=4000, seed=20261221, fixed=None, names=ROUTES, hours=HOURS):
    """hours=None draws the weekly hours from params.csv instead of fixing them. The other draws stay the same."""
    fixed = ({'hours_week': hours} if hours else {}) | (fixed or {}); rng = np.random.default_rng(seed); out = {k: [] for k in names}
    for _ in range(n):
        v = draw(rng, fixed)
        for k in names: out[k].append(route(k, v))
    return {k: {f: np.array([r[f] for r in rs], float) for f in rs[0]} for k, rs in out.items()}


def rework_gap(hours_week, learner=1.0, v=None):
    """Weeks from ordering one motor board to ordering its replacement, at likely values: delivery, bring-up, then redesign."""
    v = v or likely(); return v['w_board'] + (v['h_respin_up'] + v['h_respin']) * learner / hours_week


def band(x): return [round(float(q), 1 if q < 200 else 0) for q in np.percentile(x, [10, 50, 90])]


def summary(R):
    out = {}
    for k, r in R.items():
        paid = r['learn_cash'] + PLAN['hour_usd'] * r['learn_hours']
        out[k] = dict(name=(ROUTES | EXTRA)[k], months_to_first_joint=band(r['first']), months_to_tested_arm=band(r['arm']), months_to_24=band(r['all24']), cash_before_first_learning=band(r['learn_cash']), hours_before_first_learning=band(r['learn_hours']),
                      months_before_first_learning=band(r['learn']), cash_and_time_at_45_before_first_learning=band(paid), cash_to_tested_arm=band(r['arm_cash']), hours_to_tested_arm=band(r['arm_hours']), months_only_waiting_before_arm=band(r['arm_wait']), cash_to_24=band(r['cash']), hours_to_24=band(r['hours']),
                      chance_any_respin=round(float(np.mean(r['motor_respins'] + r['power_respins'] > 0)), 2), chance_motor_board_respin=round(float(np.mean(r['motor_respins'] > 0)), 2),
                      chance_stop_fails_its_bench_test=round(float(np.mean(r['stop_fixed'])), 3), chance_no_working_stop_without_custom=round(float(np.mean(r['no_stop'])), 3),
                      mean_respins=round(float(np.mean(r['motor_respins'] + r['power_respins'])), 1))
        if k in ('certified', 'bare_sto'):        # the arm only: a 24-joint robot mixes these with cheaper drives that need another stop
            for f in ('months_to_24', 'cash_to_24', 'hours_to_24'): out[k][f] = None
    return out


def cell(b): return '–' if b is None else f'{b[1]:.0f} ({b[0]:.0f}–{b[2]:.0f})'
def k3(x): return float(f'{x:.2g}')
def usd(x): return '–' if x is None else f'${k3(x[1]):,.0f}'
def hrs_(x): return '–' if x is None else f'{k3(x[1]):,.0f} h'


def rows(s):
    """The two tables of the headline trials printed in SCHEDULE.md. A test compares them."""
    a = [f"| {r['name']} | {cell(r['months_to_first_joint'])} | {cell(r['months_to_tested_arm'])} | {cell(r['months_to_24'])} |" for r in s.values()]
    b = [f"| {r['name']} | {hrs_(r['hours_to_tested_arm'])} | {usd(r['cash_to_tested_arm'])} | {hrs_(r['hours_to_24'])} | {usd(r['cash_to_24'])} | {r['chance_any_respin']:.0%} | {r['chance_motor_board_respin']:.0%} |" for r in s.values()]
    return a, b


def pace_rows(p):
    """First joint / tested arm / 24 joints at 8, 15 and 30 hours a week, middle trial."""
    f = lambda x: '–' if x is None else f'{x[1]:.0f}'
    return ['| ' + (ROUTES | EXTRA)[k] + ' | ' + ' | '.join(' / '.join(f(p[h]['months'][k][m]) for m in ('first', 'arm', 'all24')) for h in ('8', '15', '30')) + ' |' for k in ROUTES]


def share_rows(p):
    f = lambda x: '–' if x is None else f'{x:.0%}'
    return ['| ' + ROUTES[k] + ' | ' + ' | '.join(f(p['15']['share_first'][m].get(k)) for m in ('arm', 'arm, open boards only', 'all24')) + ' |' for k in ROUTES if k != 'hybrid']


def share_first(R, field, names):
    """Share of trials in which each route finishes first. Equal finishes split the point. No finish never wins."""
    x = np.stack([R[k][field] for k in names]); best = x.min(0); win = (x <= best + 1e-9) & np.isfinite(x); return {k: round(float(z), 3) for k, z in zip(names, (win / np.maximum(win.sum(0), 1)).mean(1))}


def pace(hours, R=None):
    R = R or run(hours=hours); m = {k: {f: None if k == 'certified' and f == 'all24' else band(r[f]) for f in ('first', 'arm', 'all24')} for k, r in R.items()}; real = [k for k in ROUTES if k != 'hybrid']; no = [k for k in real if k != 'certified']; opened = ('moteus', 'fork', 'custom')
    return dict(months=m, share_first={'first': share_first(R, 'first', real), 'arm': share_first(R, 'arm', real), 'arm, open boards only': share_first(R, 'arm', opened), 'all24': share_first(R, 'all24', no), 'all24, open boards only': share_first(R, 'all24', opened)},
                moteus_before_custom={f: round(float(np.mean(R['moteus'][f] < R['custom'][f])), 3) for f in ('first', 'arm', 'all24')})


STEPS = {'as first published': OLD, 'both stop boards, counted alike': frozenset(('boards',)), 'and our firmware': frozenset(('boards', 'firmware')), 'and practice first (now)': ALL, "the reviewer's sum: both boards at this study's older hours, firmware, no practice": REVIEWER}


def compare(R, Y, N):
    """Y and N hold the same trials with the need for custom forced on and off, so only the need differs."""
    h, c = R['moteus'], R['custom']; early, late = c['all24'] - N['hybrid']['all24'], Y['hybrid']['all24'] - c['all24']; e, l = float(np.median(early)), float(np.median(late)); first = lambda a, b: round(float(np.mean(R[a]['arm'] < R[b]['arm'])), 3)
    return dict(share_of_trials_custom_still_needed=round(float(np.mean(R['hybrid']['triggered'])), 2), months_saved_if_not_needed=band(early), months_lost_if_needed=band(late),
                chance_of_need_where_starting_custom_now_is_as_quick=round(e / (e + l), 2), same_from_means=round(float(early.mean() / (early.mean() + late.mean())), 2),
                moteus_arm_before_custom_arm=first('moteus', 'custom'), hybrid_arm_before_custom_arm=first('hybrid', 'custom'), actuator_arm_before_custom_arm=first('actuators', 'custom'), moteus_arm_before_fork_arm=first('moteus', 'fork'),
                months_custom_arm_minus_moteus_arm=band(c['arm'] - h['arm']), note='Custom is assumed to work in the end. moteus counts as losing where its stop and the smaller fix both fail')


CUSTOM_H = ('h_custom', 'h_custom_fw', 'h_custom_up', 'h_custom_test', 'h_custom_fw2', 'h_custom_more'); STOP_H = ('h_stop', 'h_stop_up', 'h_stop_test'); CARD_H = ('h_card', 'h_card_up', 'h_card_test'); PAPER_H = ('h_custom', 'h_custom_fw', 'h_custom_fw2')      # STOP_H and CARD_H: the older hours, used only by OLD and REVIEWER


def charged(v, names, q, u):
    """Hours a trial really charges for our own motor board, after both multipliers and every replacement."""
    return sum(v[k] * v['paper' if k in PAPER_H else 'learner'] for k in names) + spins(v[q], v[u]) * (v['h_respin'] + v['h_respin_up']) * v['learner']


def board_hours(v, kind):
    """Hours a trial charges for one stop board, replacements included."""
    T = []; stop_board(v, T, [], kind, []); return sum(t[1] for t in T)


def hours_charged(n=4000, seed=20261221):
    rng = np.random.default_rng(seed); V = [draw(rng) for _ in range(n)]; out = {}
    for k, plan, x in (('custom', PRICE['h_custom'][1], [charged(v, CUSTOM_H, 'q_custom', 'u_spin') for v in V]), ('logic', 545., [board_hours(v, 'stop') for v in V]), ('branch', 202., [board_hours(v, 'card') for v in V])):
        out[k] = dict(earlier_estimate=plan, charged=[round(float(z)) for z in np.percentile(x, [10, 50, 90])], ratio_at_middle=round(float(np.median(x)) / plan, 2))
    return out


NO_BOARD = {k: 0. for k in NEW if k.startswith(('h_logic', 'h_branch'))} | dict(q_stop=0., q_card=0., w_board=0.)


SWEEP = dict(hours_week=(8, 15, 30, 45), learner=(1, 2.5), paper=(0.1, 0.2, 0.4, 1.5), q_custom=(0.1, 0.9), q_stop=(0.1, 0.8), w_board=(3, 10), h_custom=(150, 1000), h_custom_fw2=(200, 1500), h_custom_test=(150, 1000), h_logic=(115, 483), h_practice=(0, 200), h_addon=(60, 400), custom_watch=(0.3, 1))


def gates():
    """Cash and hours at each gate, from measurement/plan.json where that plan has them."""
    b, hb = kit(BARE); f, hf = kit(FIVE); L = likely()
    return [dict(gate='G1', cash=b, hours=hb + TESTS['noise']['hours']), dict(gate='G2', cash=f, hours=hf + five_tests_h), dict(gate='G3', added_cash=[float(P['usd_stop'][k]) + float(P['usd_card'][k]) for k in ('low', 'likely', 'high')], added_hours=board_hours(L, 'stop') + board_hours(L, 'card'), certified_drives=2 * L['usd_sto'], certified_drives_low=2 * float(P['usd_sto']['low']))]


def everything():
    """The headline trials and the same trials with the need for custom forced on and off."""
    R = run(); Y, N = (run(fixed={'force': x}, names=('hybrid',)) for x in (1, 0)); return R, summary(R), compare(R, Y, N)


def main():
    R, s, cmp = everything(); pn, st_ = p_need(); med = lambda x: round(float(np.median(x)), 1); L = likely()
    pair = ('moteus', 'custom'); first = lambda q: round(float(np.mean(q['moteus']['arm'] < q['custom']['arm'])), 3)
    sweep = {k: {str(x): {r: [med(q[r][f]) for f in ('first', 'arm', 'all24')] for r in pair} | dict(moteus_arm_first=first(q)) for x in xs for q in [run(4000 if k == 'hours_week' else 1000, 20261221 if k == 'hours_week' else 7, {k: float(x)}, pair)]} for k, xs in SWEEP.items()}
    kind = run(1500, 11, dict(h_custom=150., h_custom_fw=80., h_custom_up=30., h_custom_test=150., h_custom_fw2=200., q_custom=0.3, b_custom=0.05), pair)
    bare = run(names=('bare_sto',)); free = run(names=pair, hours=None); none = run(fixed=NO_BOARD, names=('moteus',))['moteus']; plain = {k: route(k, L) for k in ROUTES}
    steps = {k: {r: [med(q[r][f]) for f in ('first', 'arm', 'all24')] + [round(float(np.median(q[r]['arm_hours'])))] for r in pair} | dict(moteus_arm_first=first(q)) for k, c in STEPS.items() for q in [run(fixed=dict(counts=c), names=pair)]}
    old = run(fixed=dict(counts=OLD)); paces = {str(h): pace(h, R if h == 15 else None) for h in (8, 15, 30)}
    out = dict(label='estimate', trials=4000, percentiles='10, 50, 90', hours_week=HOURS, routes=s, comparison=cmp, by_weekly_hours=paces, what_each_correction_does_months_first_arm_24_hours_to_arm=steps, replaced_2026_12_22=dict(routes=summary(old), weekly_hours={str(h): {k: [med(q[k][f]) for f in ('first', 'arm', 'all24')] for k in pair} for h in (8, 15, 30, 45) for q in [run(fixed=dict(counts=OLD), names=pair, hours=h)]}), chance_custom_needed_at_likely=round(pn, 3), chance_each_reason_stands={k: round(x, 3) for k, x in st_.items()},
               sweep_median_months_first_arm_24=sweep, certified_without_a_watcher=summary(bare)['bare_sto'], if_weekly_hours_drawn_from_8_15_30={k: dict(first=band(r['first']), arm=band(r['arm']), all24=band(r['all24'])) for k, r in free.items()} | dict(moteus_arm_first=first(free)),
               every_input_at_its_likely_value_no_replacements={k: [round(r[f], 1) for f in ('first', 'arm', 'all24')] for k, r in plain.items()}, own_board_hours=hours_charged(),
               moteus_arm_without_own_stop_boards=dict(months=band(none['arm']), share_of_months_removed=round(1 - med(none['arm']) / med(R['moteus']['arm']), 2)),
               custom_at_its_best=dict(what='every custom hour at its lowest, 30% respins, bought route unchanged', custom_arm=band(kind['custom']['arm']), moteus_arm=band(kind['moteus']['arm']), moteus_first=first(kind)),
               gates=gates(), weeks_between_motor_boards=dict(practised_40_h_week=round(rework_gap(40), 1), beginner_15_h_week=round(rework_gap(15, 1.4), 1)))
    (HERE / 'results.json').write_text(json.dumps(out, indent=1, allow_nan=False) + '\n'); return out


if __name__ == '__main__':
    o = main(); print(json.dumps(o, indent=1)); [print('\n'.join(t) + '\n') for t in (*rows(o['routes']), pace_rows(o['by_weekly_hours']), share_rows(o['by_weekly_hours']))]
