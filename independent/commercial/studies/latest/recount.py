"""Do Revision E's newest headline numbers come out of its own stored rows? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.latest.recount          (from independent/commercial, about 15 s) -> recount.json

A RECOUNT of stored result rows at pin.NEW with our own code. It catches counting and copying errors, never a wrong model: we did not rerun their simulations.
Each claim: commit, document, words, number as printed, how we rebuilt it. `within` is half of the last printed digit unless the text says otherwise.
"""
import json
from collections import defaultdict
from .pin import HERE, NEW, num as n, pick, table as T
CLAIMS = []
def claim(commit, doc, words, said, got, within=0.): CLAIMS.append(dict(commit=commit, doc=doc, words=words, said=said, got=round(float(got), 5), ok=abs(got - said) <= within + 1e-9))
def mean(x): x = list(x); return sum(x) / len(x)


def hot():
    c, d = 'ba4f725b', 'HOT.md'; cases = {r['id']: r for r in T('hot-cases')}; parts = T('hot-parts')
    claim(c, d, 'million commutation events', 56.67, sum(int(float(r['edge_count'] or 0)) for r in cases.values()) / 1e6, .005)
    claim(c, d, 'executions', 329, len(cases)); claim(c, d, 'control intervals', 3148476, sum(int(float(r['ticks'] or 0)) for r in cases.values()))
    pull = lambda s, g, k, v='0.0': mean(n(r, k) for r in parts if r['part'] == 'push' and (q := cases[r['id']])['title'] == 'paths' and (q['stage'], q['gear'], q['velocity']) == (s, g, v))
    claim(c, d, 'winding heat 60 A, 8:1, W', 210.6, pull('G', '8', 'winding_W'), .05); claim(c, d, 'winding heat 40 A, 12:1, W', 93.7, pull('G', '12', 'winding_W'), .05)
    for s, w in (('S', 63.7), ('I', 52.4), ('G', 25.5)): claim(c, d, f'drive subtotal, stage {s}, 8:1, W', w, pull(s, '8', 'drive_W'), .05)
    foot = [r for r in cases.values() if r['title'] == 'foot' and r['stage'] == 'G']; claim(c, d, 'landings that settled, of 27', 18, sum(r['good'] == '1' for r in foot)); claim(c, d, 'landings past the impact mark, of 27', 9, sum(r['impact'] == '1' for r in foot))
    claim(c, d, 'joules returned by the 16:1 landing', 5.88, next(n(r, 'returned_J') for r in foot if (r['motor'], r['gear'], r['device']) == ('M83', '16', '9780')), .005)
    g = pick(T('cooling-groups'), profile='eight', method='bridge'); f = lambda ph: [r for r in g if r['phase'] == ph]; av = lambda q: sum(n(r, 'mean_abs_K') * n(r, 'count') for r in q) / sum(n(r, 'count') for r in q)
    claim(c, 'SURFACE.md', 'mean error at the held-out frequencies, C', 2.36, av(f('frequency')), .005); claim(c, 'SURFACE.md', 'mean error with the other board\'s fit, C', 7.16, av(f('other')), .005); claim(c, 'SURFACE.md', 'worst overestimate, C', 38.52, max(n(r, 'over_K') for r in f('other')), .005)
    for t, k, lo in (('stress', 29, 3.547), ('typical', 0, 4.375)):
        low = defaultdict(lambda: 9.)
        for r in pick(T('floating-duties'), test=t, method='center'): low[r['id']] = min(low[r['id']], n(r, 'lowest_V'))
        claim(c, 'FLOATING.md', f'episodes under 3.8 V, {t}, of 122', k, sum(v < 3.8 for v in low.values())); claim(c, 'FLOATING.md', f'lowest gate supply, {t}, V', lo, min(low.values()), .0005)


def supply_loss():
    c, d = 'd54b405a', 'SAG.md'; s = [r for r in T('slew-responses') if r['mesh'] == '1' and r['admit'] == '1']; f = lambda fl, fa, p, k: sum(r[k] == '1' for r in s if (r['floor'], r['fall'], r['policy']) == (fl, fa, p))
    claim(c, d, 'over 72 A into a dead supply, still connected, of 28', 22, f('8.0', '0.0', 'fast', 'fed_over')); claim(c, d, 'same, isolated in 2 us', 0, f('8.0', '0.0', 'fast', 'open_over')); claim(c, d, 'same, ordinary sampled stop, isolated', 26, f('8.0', '0.0', 'sampled', 'open_over'))
    claim(c, d, 'closest isolated case, A', 71.63, max(n(r, 'open_peak') for r in s if (r['floor'], r['fall'], r['policy']) == ('8.0', '0.0', 'fast')), .005)
    o = pick(T('overrun-runs'), lot='confirmation'); claim(c, 'OVERRUN.md', 'motions inside the current and tracking limits, of 456', 241, sum(r['bad'] == '0' for r in o)); claim(c, 'OVERRUN.md', 'crossings of 72 A, of 456', 131, sum(n(r, 'peak') > 72 for r in o))
    r = [x for x in T('rebase-comparison') if x['mode'] == 'warm' and x['eligible'] == '1' and x['allowed'] == '1']; new = [x for x in r if x['device'] != '9827']
    claim(c, 'REBASE.md', 'low-demand error before refresh, A', .352, mean(n(x, 'first_small') for x in new), .0005); claim(c, 'REBASE.md', 'low-demand error after refresh, A', .090, mean(n(x, 'after_small') for x in new), .0005)


def temperature():
    c = 'de2431eb'; lev = {r['id']: r for r in T('hot_cycle-levels')}; u = [r for r in T('bursts-units') if (r['bin'], r['terms']) == ('1', '32') and lev[r['id']]['on'] == '0.24']
    f = lambda g, move, mount, s, p: max(n(r, 'peak_C_50') for r in u if (q := lev[r['id']])['gear'] == g and (n(q, 'motion') > 0) == move and (r['mount'], r['surface'], float(r['period'])) == (mount, s, p))
    for a, w in ((('8', False, 'shared', 'board+5', 2.), 126.2), (('8', True, 'shared', 'board+5', 2.), 127.2), (('12', True, 'shared', 'board+5', 2.), 98.6), (('8', True, 'private', 'board+5', .5), 153.2)): claim(c, 'BURSTS.md', 'hottest switch, C: ' + ' '.join(map(str, a)), w, f(*a), .05)
    t = pick(T('thermometer-cases'), law='meter')
    for s, w in (('quiet', 64), ('cold', 64), ('slow', 26), ('contact', 16), ('unreported', 19), ('blocked', 0)): claim(c, 'THERMOMETER.md', f'histories over 125 C, {s}', w, sum(n(r, 'above') > 0 for r in t if r['scenario'] == s))


def sharing():
    c, d = 'be20efb9', 'SHARING.md'; r = T('idle-response'); hold = [x for x in r if n(x, 'speed') == 0]; f = lambda m, k: mean(n(x, k) for x in hold if x['method'] == m)
    claim(c, d, 'hottest switch, mean loss before, W', 4.502, f('0', 'average'), .0005); claim(c, d, 'hottest switch, mean loss after, W', 3.882, f('5', 'average'), .0005); claim(c, d, 'peak current after, A', 55.20, f('5', 'peak'), .005)


def feeder():
    c, d = '5188e407', 'BRANCH.md'; z = [r for r in T('cable-shots') if (r['trip'], r['use_oc'], r['scene'], r['gate'], r['mesh']) == ('50.0', '1', 'front', 'nominal', '1')]; f = lambda l: [abs(n(r, 'cut_A')) for r in z if r['line'] == l]
    for l, w in (('near', 638.80), ('bus', 181.61), ('base', 174.77), ('thick', 82.89), ('remote', 80.26)): claim(c, d, f'highest opening current, {l} lead, A', w, max(f(l)), .005)
    t = [r for r in T('feed-test') if r['matched'] == '0' and r['refine'] == '1']; claim(c, d, 'worst phase peak in ordinary runs, A', 63.30, max(n(r, 'peak') for r in T('feed-test')), .005)


def inlet():
    c, d = '0a4d99d9', 'INLET.md'; e = T('inlet-events'); f = lambda **k: [r for r in pick(e, **k)]; top = lambda q: max(abs(n(r, 'cut_A')) for r in q)
    a = f(uv='40.0', delay='2.0', use_oc=1, scene='fault', mesh=1, corner='low', detector=1); claim(c, d, 'faults interrupted at 2 us, at or below 100 A, of 144', 144, sum(r['test100'] == '1' for r in a)); claim(c, d, 'largest, 2 us, A', 99.25, top(a), .005)
    claim(c, d, 'largest, 3 us, A', 121.68, top(f(delay='3.0')), .005); claim(c, d, 'largest, half inductance, A', 126.77, top(f(corner='thin')), .005)
    m = T('inlet-motion'); claim(c, d, 'M83 at 8:1 inside the electrical limits, of 54', 43, sum(r['ok'] == '1' for r in m if (r['motor'], r['gear']) == ('M83', '8'))); claim(c, d, 'largest line current, A', 45.62, max(n(r, 'largest') for r in m), .005)


def resonance():
    c, d = 'd21a6fb5', 'BEAT.md'; b = [r for r in T('beat-tests') if r['scope'] == '']; f = lambda m: sum(r['ok'] == '1' for r in b if r['mode'] == m)
    for m, w in (('original', 52), ('gentle', 52), ('three', 54), ('five', 55)): claim(c, d, f'60 A runs passed, {m}, of 66', w, f(m))
    claim(c, d, '60 A runs missed with the remote lead, of 66', 48, 66 - f('remote')); claim(c, d, 'fastest of those runs, rad/s', 27, max(n(r, 'velocity') for r in b if r['mode'] == 'original'))
    w = pick(T('weight-jobs'), fresh=1)
    for m, both, sixth, line in (('-2', 170, 11.25, 35.46), ('-1', 260, 1.69, 37.83), ('25', 264, 2.91, 35.01), ('50', 264, 4.26, 32.55)):
        q = pick(w, mode=m); claim(c, d, f'both criteria, program {m}, of 264', both, sum(r['combined'] == '1' for r in q)); claim(c, d, f'torque ripple, program {m}, %', sixth, max(n(r, 'drive_percent') for r in q), .005); claim(c, d, f'peak line, program {m}, A', line, max(n(r, 'cable') for r in q), .005)


def isolation():
    c, d = '1a6bb999', 'INTERRUPT.md'; r = T('interrupt_branch-runs'); claim(c, d, 'attempts', 78, len(r)); claim(c, d, 'completed', 69, sum(x['completed'] == '1' for x in r))
    s = T('interrupt_branch-summary'); claim(c, d, 'groups where two programs agree', 23, sum(x['comparison'] == 'agree' for x in s)); b = T('bypass-cases'); claim(c, d, 'bypass runs with every pin slower than the driver allows', 0, sum(x['slope_ok'] == '1' for x in b))


def hub():
    c, d = 'ce934366', 'HUB.md'; h = T('hub-cases'); r = {x['id']: x for x in h}
    for i, k, w, e, words in ((18, 'maximum', 42.33, .005, 'three brake while one pulls, V'), (21, 'maximum', 48.76, .005, 'the puller stops, 2 ohm, V'), (22, 'maximum', 44.66, .005, 'the puller stops, 1 ohm, V'), (20, 'cut_us', 912, .5, 'no brake: time to 47 V, us'), (9, 'maximum', 56.32, .005, 'four brake, 2 ohm, V'),
                              (10, 'maximum', 44.70, .005, 'four brake, 1 ohm, V'), (7, 'minimum', 39.35, .005, 'four push, lowest V'), (7, 'source_max', 118.02, .005, 'four push, supply A'), (22, 'dump', 34.92, .005, 'brake energy, 1 ohm, J'), (14, 'cut_us', 6297, .5, 'cut-out at 59 ms: time to 47 V after braking starts, us')):
        claim(c, d, words, w, n(r[str(i)], k), e)
    claim(c, d, 'runs completed, of 228', 178, sum(x['code'] == '0' for x in h)); base = [x for x in h if x['lot'] == 'selection' and x['slices'] == '100']; claim(c, d, 'base jobs', 162, len(base)); claim(c, d, 'base jobs refused by the speed screen', 51, sum(x['eligible'] == '0' for x in base))


def quartet():
    c, d = '7d192f31', 'QUARTET.md'; q = pick(T('quartet_fresh-groups'), lot='confirmation', slices=100, speed='24.0', effort='38.4', mix='0.25', lead='base'); f = lambda R: pick(q, src_resistance=R)
    for R, w, v in (('0.005', 8, 40.47), ('0.01', 8, 40.019), ('0.012', 0, 39.85), ('0.015', 0, 39.57)): claim(c, d, f'groups that pass, supply {R} ohm, of 8', w, sum(x['passed'] == '1' for x in f(R))); claim(c, d, f'lowest V, supply {R} ohm', v, min(n(x, 'minimum') for x in f(R)), .0005 if R == '0.01' else .0051)
    claim(c, d, 'worst torque variation corrected, %', 1.85, 100 * max(n(x, 'spread') for x in f('0.01')), .005); y = pick(T('quartet_fresh-groups'), lot='challenge', slices=100); claim(c, d, 'challenges that pass, of 64', 43, sum(x['passed'] == '1' for x in y)); claim(c, d, 'challenges', 64, len(y))


def giving_up():
    c, d = '4078c949', 'RETURN.md'; b = pick(T('brake_trials-cases'), lot='confirmation', grid=100, step=25)
    for e, v, k, s in (('intact', 44.76, 97.6, 66.8), ('missing', 45.81, 48.1, 144.5), ('hot', 46.76, 19.3, 117.1), ('total', 46.74, 1.1, 125.8)):
        q = pick(b, event=e); claim(c, d, f'worst V, {e}', v, max(n(x, 'maximum') for x in q), .005); claim(c, d, f'smallest braking kept, {e}, %', k, 100 * min(n(x, 'retained') for x in q), .05); claim(c, d, f'largest command movement, {e}, A', s, max(n(x, 'total_motion') for x in q), .051)
    z = pick(T('brake_trials-cases'), lot='challenge'); one = pick(z, fault=5); claim(c, d, 'one stuck sensor reaches the cutoff, of 16', 8, sum(x['code'] == '8058' for x in one)); claim(c, d, 'challenge runs', 264, len(z))


def pacing():
    c, d = '173ec1f6', 'PACING.md'; s = T('slip_clock-cases'); ok = lambda g: sum(x['off'] == '-1' for x in s if x['mode'] == 'track' and x['group'] == g); claim(c, d, 'fixed rates that keep running, of 9', 9, ok('fixed_rate')); claim(c, d, 'uneven schedules that keep running, of 24', 24, ok('sweep'))
    claim(c, d, 'old design: rates that lose permission, of 9', 6, sum(x['off'] != '-1' for x in s if x['mode'] == 'fixed')); f = T('pacing-fit'); claim(c, d, 'placements that meet the clock, of 6', 6, sum(x['timing'] == '1' or n(x, 'achieved_MHz') >= n(x, 'screen_MHz') for x in f)); claim(c, d, 'slowest small-chip clock, MHz', 31.69, min(n(x, 'achieved_MHz') for x in f), .005)


def run():
    CLAIMS.clear()
    for f in (hot, supply_loss, temperature, sharing, feeder, inlet, resonance, isolation, hub, quartet, giving_up, pacing): f()
    return CLAIMS


if __name__ == '__main__':
    r = run(); by = defaultdict(lambda: [0, 0])
    for x in r: by[x['commit']][0] += x['ok']; by[x['commit']][1] += 1
    (HERE / 'recount.json').write_text(json.dumps(dict(pin=NEW, label='recount of stored rows; their simulations were not rerun', matched=sum(x['ok'] for x in r), checked=len(r), by_commit=by, claims=r), indent=1) + '\n')
    print(sum(x['ok'] for x in r), 'of', len(r), dict(by))
    for x in r:
        if not x['ok']: print('MISS', x)
