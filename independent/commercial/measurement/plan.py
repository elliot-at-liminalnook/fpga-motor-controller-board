"""Order the tests by how much each is expected to settle the final call, and turn verdicts into that call. SPDX-License-Identifier: MIT

    bin/light python3 -B -m measurement.plan       (from independent/commercial; writes order.json)

The value of a test is counted in bits of doubt about the FINAL CALL of decide(), not about the test's own question. A test
whose verdict can never change the call scores exactly zero, however interesting it is. Hours are charged at the project's
rate. Kit already bought for an earlier test costs nothing again.
"""
from pathlib import Path
import itertools, json, math
import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / 'plan.json').read_text())
REASONS = ('finer current sensing', 'a faster local reaction', 'a stop that works when the drive program has frozen')
V = ('PASS', 'FAIL', 'UNCLEAR')
FIRST = dict(zip(REASONS, ('a drive with quieter current sensing, or a better force sensor', "run the reaction in the drive's own firmware or on a small processor board beside it, not on an ordinary computer", 'a drain resistor on the supply cut, or a drive with a certified torque-off input')))


def decide(v, bus_v=24):
    """v maps 'test.question' to a verdict. Missing, UNCLEAR and INVALID all count as not known. The rule was fixed before any data."""
    g = lambda k: v.get(k, 'missing'); out = {}; both = (g('latency.fast'), g('latency.reaction')); current = [g(k) for k in ('noise.noise', 'noise.zero', 'noise.drift')]
    # Only doing the job drops this reason. 'Worse current changed nothing' never does so by itself.
    out[REASONS[0]] = 'not a reason' if g('touch.works') == 'PASS' else 'stands' if g('touch.works') == g('touch.insensitive') == 'FAIL' and 'FAIL' in current else 'open'
    out[REASONS[1]] = 'stands' if 'FAIL' in both else 'not a reason' if both == ('PASS', 'PASS') else 'open'
    out[REASONS[2]] = 'not a reason' if g('freeze.frozen') == 'PASS' else 'stands' if g('freeze.frozen') == g('cut.stops') == 'FAIL' else 'open'
    stands = [k for k, x in out.items() if x == 'stands']; clear = [out[k] == 'not a reason' for k in REASONS]; also = []; where = f'on this small joint at {bus_v:g} V'
    if g('touch.works') == 'FAIL' and out[REASONS[0]] == 'open': also.append('the force job fails, but nothing yet shows that better current sensing would fix it')
    for k in stands: also.append('try the smaller fix first: ' + FIRST[k])
    if g('cut.stops') == 'FAIL': also.append('cutting the supply alone is too slow, so add a drain resistor or a reset lead')
    if g('cut.contained') == 'FAIL': also.append('the supply branch needs a voltage clamp')
    if g('heat.cool') == 'FAIL': also.append('use a larger bought drive, more cooling or more gearing')
    if g('torque.linear') == 'FAIL': also.append('choose the motor and gear again, whoever makes the controller')
    if g('friction.hidden') == 'FAIL': also.append('this gear is smooth enough for current accuracy to reach the output')
    call = f'A reason for extra hardware stands {where}: ' + ', '.join(stands) if stands else f'No reason for custom hardware found {where}' if all(clear) else \
        f'No reason found for finer sensing or a faster reaction {where}. Stopping a frozen drive is still open' if clear[0] and clear[1] else 'Not decided yet'
    return dict(call=call, reasons=out, also=also)


def combine(results):
    """Decide from score() results. Refuses to mix drives, units or limit files, because then no single drive has passed anything."""
    same = {(r['drive'], r['unit_id'], r['limits_sha256']) for r in results}; v = {f"{r['test']}.{q}": x for r in results for q, x in r['verdicts'].items()}
    if len(same) != 1 or len({r['test'] for r in results}) != len(results): return dict(call='Not decided: these results come from different drives, units or limits, or repeat a test', reasons={}, also=[])
    d = decide(v, min(float(r['bus_v']) for r in results))           # the lowest voltage tested is the one the whole call is good for
    if any(r['synthetic'] for r in results): d['call'] = 'SYNTHETIC DATA, no decision. Rehearsal says: ' + d['call']
    return d


def changes(q, among=None):
    """In how many combinations of the other deciding verdicts can question q change the call? Returns (changes, combinations)."""
    keys = [k for k in (among or PLAN['chances']) if k != q]; hit = [len({decide({**dict(zip(keys, v)), q: x})['call'] for x in V}) > 1 for v in itertools.product(V, repeat=len(keys))]
    return sum(hit), len(hit)


class Doubt:
    """Exact doubt about the final call, from every combination of verdicts and our chances."""
    def __init__(s, power, shift=None):
        s.keys = list(PLAN['chances']); s.combos = list(itertools.product(range(3), repeat=len(s.keys))); calls = [s.call(c) for c in s.combos]; s.ids = np.unique(calls, return_inverse=True)[1]; s.C = np.array(s.combos); s.set(power, shift)
    _calls = {}
    def call(s, c):
        if c not in s._calls: s._calls[c] = decide(dict(zip(PLAN['chances'], (V[i] for i in c))))['call']
        return s._calls[c]
    def set(s, power, shift):
        p = np.ones(len(s.C)); s.marg = {}
        for i, k in enumerate(s.keys):
            chance, entry, size, good, bad, _ = PLAN['chances'][k]; chance = min(max(chance + (shift or {}).get(k, 0.), .02), .98); c = power[entry]['cells']
            m = np.array([chance * c[good][size][v] + (1 - chance) * c[bad][size][v] for v in V]); p = p * m[s.C[:, i]]; s.marg[k] = m
        s.p = p / p.sum()
    def left(s, tests):
        """Bits of doubt about the final call once these tests are done."""
        cols = [i for i, k in enumerate(s.keys) if k.split('.')[0] in tests]; seen = np.zeros(len(s.C), int)
        for i in cols: seen = seen * 3 + s.C[:, i]
        n = s.ids.max() + 1; t = np.bincount(seen * n + s.ids, s.p); h = lambda x: float(-(x[x > 0] * np.log2(x[x > 0])).sum()); return h(t) - h(np.bincount(seen, s.p))


def kit(t): return PLAN['sets'][PLAN['tests'][t]['set']] + PLAN['tests'][t]['kit']


def order(price=1, power=None, scale=None, doubt=None):
    """Greedy: the test, or a test with the ones it needs first, that removes most doubt per dollar. price: 0 low, 1 likely, 2 high. Tests worth nothing go last, cheapest first."""
    power = power or json.loads((HERE / 'power.json').read_text()); d = doubt or Doubt(power, scale); have, done, out, total, hours = set(), [], [], 0., 0.; T = PLAN['tests']
    f = lambda t: (scale or {}).get((t, 'hours'), 1.)
    def cost(ts):
        new = [k for k in dict.fromkeys(k for t in ts for k in kit(t)) if k not in have]; return sum(PLAN['kit'][k]['usd'][price] for k in new), sum(T[t]['hours'] * f(t) for t in ts) + sum(PLAN['kit'][k]['hours'] for k in new)
    def group(t): return [x for a in T[t]['after'] if a not in done for x in group(a)] + [t]
    while len(done) < len(T):
        best = None; now = d.left(done)
        for t in T:
            if t in done: continue
            g = group(t); usd, h = cost(g); b = max(0., now - d.left(done + g)); bill = usd + PLAN['hour_usd'] * h; key = (b / bill if b > 1e-9 else 0., -bill)
            if best is None or key > best[0]: best = (key, g)
        for t in best[1]:
            before = d.left(done); usd, h = cost([t]); have |= set(kit(t)); done.append(t); total += usd; hours += h
            out.append(dict(test=t, doubt_removed_bits=round(max(0., before - d.left(done)), 3), added_usd=round(usd), added_hours=round(h, 1), total_usd=round(total), total_hours=round(hours, 1), can_change_the_call=any(changes(k)[0] for k in PLAN['chances'] if k.startswith(t + '.'))))
    return out


def shaken(n=200, seed=5):
    """How often each test keeps its place when our judgments are wrong: hours by up to a factor of two either way, chances by 0.25."""
    g = np.random.default_rng(seed); power = json.loads((HERE / 'power.json').read_text()); place = {t: [] for t in PLAN['tests']}; d = Doubt(power)
    for _ in range(n):
        s = {(t, 'hours'): 2**g.uniform(-1, 1) for t in PLAN['tests']} | {k: g.uniform(-.25, .25) for k in PLAN['chances']}; d.set(power, s)
        for i, r in enumerate(order(power=power, scale=s, doubt=d)): place[r['test']].append(i + 1)
    return {t: dict(median=float(np.median(v)), nine_in_ten=[float(np.percentile(v, 5)), float(np.percentile(v, 95))]) for t, v in place.items()}


def bill(tests, price=1, drive=None):
    """drive: another entry of plan.json to buy instead of the kit's drive."""
    k = list(dict.fromkeys(x for t in tests for x in kit(t))); usd = sum((PLAN[drive] if drive and x == 'drive' else PLAN['kit'][x])['usd'][price] for x in k); h = sum(PLAN['kit'][x]['hours'] for x in k) + sum(PLAN['tests'][t]['hours'] for t in tests)
    return dict(equipment_usd=usd, hours=h, with_labour_usd=round(usd + h * PLAN['hour_usd']))


if __name__ == '__main__':
    power = json.loads((HERE / 'power.json').read_text()); rows = order(); d = Doubt(power); deciding = [r['test'] for r in rows if r['can_change_the_call']]
    out = dict(_about='OUR JUDGMENT turned into an order by measurement/plan.py. Prices estimated unless plan.json names a source.', order=rows, doubt_at_start_bits=round(d.left([]), 3),
        changes_the_call={k: changes(k) for k in PLAN['chances']}, chance_of_each_call={c: round(float(p), 3) for c, p in sorted(((d.call(tuple(d.C[np.flatnonzero(d.ids == i)[0]])), d.p[d.ids == i].sum()) for i in range(d.ids.max() + 1)), key=lambda x: -x[1])},
        first_test={k: bill(rows[:1] and [rows[0]['test']], i) for i, k in enumerate(('low', 'likely', 'high'))}, noise_alone=bill(['noise']), noise_first_on_a_c1=bill(['noise'], drive='drive_c1'), deciding_set_on_a_c1=bill(deciding, drive='drive_c1'), deciding_set={k: bill(deciding, i) for i, k in enumerate(('low', 'likely', 'high'))}, everything=bill(list(PLAN['tests'])),
        places_when_judgments_are_shaken=shaken(), order_at_low_prices=[r['test'] for r in order(price=0)], order_at_high_prices=[r['test'] for r in order(price=2)])
    (HERE / 'order.json').write_text(json.dumps(out, indent=1) + '\n')
    for r in rows: print(r)
    print(json.dumps({k: v for k, v in out.items() if k not in ('order', '_about')}, indent=1))
