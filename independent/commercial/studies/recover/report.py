"""Tables of RECOVER.md: the first score (confirmation robots) and the second, after the review (second robots). SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.recover.report      (from the repository root)
"""
import json, math
from . import runs as R
def load(who='confirmation'): return {int(p.stem.split('-')[1]): json.loads(p.read_text()) for p in sorted(R.OUT.glob(f'{who}-*.json'))}
def bounds(k, n, conf=.95):
    """Clopper-Pearson: the range of true shares that k out of n does not rule out."""
    a = (1 - conf) / 2; tail = lambda p: sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))
    def solve(f):
        lo, hi = 0., 1.
        for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) else (lo, m)
        return lo
    return (0. if k == 0 else solve(lambda p: tail(p) < a)), (1. if k == n else solve(lambda p: 1 - tail(p) + math.comb(n, k) * p**k * (1 - p)**(n - k) > a))
def cell(v, key='up'): k = sum(x[key] for x in v); lo, hi = bounds(k, len(v)); return f'{k} of {len(v)} ({100 * lo:.0f} to {100 * hi:.0f}%)' if v else '-'
def pick(D, case, way, keep=lambda x: True): return [d['results'][f'{case} | {way}'] for d in D.values() if keep(d['results'][f'{case} | {way}'])]
ROWS = {'nofault': ['no fault, deep crouch', f'no fault, {R.ONE}', 'no fault, fast crouch', 'no fault, three lifts of 1 kg'],
        'knee': ['knee slip +0.5 at once', 'knee slip -0.5 at once', 'knee slip +0.25 at once', 'knee slip -0.25 at once', 'knee slip, slow'],
        'other': ['leg bus lost in a fast crouch', 'any bus lost', 'knee motor sensor freezes', 'knee drive hangs']}
def tables(D):
    o = {}
    for t, rows in ROWS.items(): o[t] = [(r, cell(pick(D, r, 'now'), 'finished' if t == 'nofault' else 'up'), cell(pick(D, r, 'new'), 'finished' if t == 'nofault' else 'up')) for r in rows]
    o['parts'] = [(w, cell(pick(D, ROWS['nofault'][1], w), 'finished')) for w in ('now', 'trim', 'stiff', 'new')]; o['bus'] = [(w, cell(pick(D, ROWS['other'][0], w))) for w in ('now', 'both', 'new')]
    s = lambda way, keep: [x for n in R.LEGS for x in pick(D, f'slip {n}', way, keep)]
    o['joint'] = [(n, cell(pick(D, f'slip {n}', 'now')), cell(pick(D, f'slip {n}', 'new')), cell(pick(D, f'slip {n}', 'new'), 'finished')) for n in R.LEGS]
    o['when'] = [(w, cell(s('now', lambda x: x['note'][0] == w)), cell(s('new', lambda x: x['note'][0] == w))) for w in ('standing', 'lifting', 'lowering', 'one arm loaded')]
    o['size'] = [(z, cell(s('now', lambda x: abs(x['note'][1]) == z)), cell(s('new', lambda x: abs(x['note'][1]) == z))) for z in (.5, .25, .083)]
    o['single'] = [(c, cell(pick(D, c, 'new')), cell(pick(D, c, 'new'), 'finished')) for c in ('push', 'busy', "card's sensor slips")]
    v = [x for n in R.LEGS for x in pick(D, f'slip {n}', 'new')]
    o['seen'] = [(n, *seen(pick(D, f'slip {n}', 'new'))) for n in R.LEGS] + [('all six', *seen(v))] + [(f'{a} at once' if d == 0 else f'{a} over {1000 * d:.0f} ms', *seen([x for x in v if abs(x['note'][1]) == z and x['note'][2] == d])) for z, a in ((.5, '½ turn'), (.25, '¼ turn'), (.083, '1/12 turn')) for d in (0., .02, .1)]
    return o
def seen(v): return f"{sum(x['slip'] is not None for x in v)} of {len(v)}", f"{sum(x['slip'] is None and bool(x['stops']) for x in v)}", f"{sum(x['slip'] is None and not x['stops'] for x in v)}"
def flagged(x): return abs(x['check'].get(x['note'][3], 0.)) > R.CHECK
SLOW = 'slow crouch, 1 kg in the left hand'
def second_tables(S):
    """The second score. any: random size (0.05 to 1 turn), length, moment, side and job. Noticed: the drive reported a slip, or the card stopped the robot, or a second move showed it."""
    o = {'slow': [(w, cell(pick(S, f'no fault, {SLOW}', w), 'finished')) for w in ('now', 'first', 'second')], 'healthy2': [(c, cell(pick(S, c, 'second'), 'finished')) for c in ('no fault, deep crouch', 'no fault, slow crouch', 'no fault, fast crouch', 'no fault, one lift of 1 kg', f'no fault, {R.ONE}', 'no fault, slow crouch, 2 kg in the left hand', 'busy', 'no fault, 1 kg the plan does not know of, 3 s each way')]}
    o['band'] = [(w, cell(pick(S, 'knee slips 0.13 to 0.19 turn', w)), cell(pick(S, 'knee slips 0.13 to 0.19 turn', w), 'finished')) for w in ('first', 'second')]
    def line(v): a = [x for x in v if x['slip'] is None]; b = [x for x in a if not x['stops']]; return f"{sum(x['slip'] is not None for x in v)}", f'{len(a) - len(b)}', f'{sum(map(flagged, b))}', f'{sum(not flagged(x) for x in b)}'
    V = {n: pick(S, f'any slip {n}', 'second') for n in R.LEGS}; o['any'] = [(n, cell(v), cell(v, 'finished'), *line(v)) for n, v in V.items()] + [('all six', f"{sum(x['up'] for v in V.values() for x in v)} of {sum(map(len, V.values()))}", f"{sum(x['finished'] for v in V.values() for x in v)} of {sum(map(len, V.values()))}", *line([x for v in V.values() for x in v]))]
    bend, quick = ('hip_pitch', 'knee', 'ankle_pitch'), lambda j: j != 'slow crouch'; o['byjob'] = []
    for name, js, fast in (('Hip pitch, knee, ankle pitch. 1 s each way', bend, True), ('The same, 3 s each way', bend, False), ('Hip yaw, hip roll, ankle roll. Both speeds', [n for n in R.LEGS if n not in bend], None)):
        v = [d['results'][f'any slip {n} | second'] for i, d in S.items() for n in js if fast is None or quick(R.second(i)[f'any slip {n}'][1]) == fast]; a = line(v); o['byjob'].append((name, str(len(v)), str(sum(not x['up'] for x in v)), a[3]))
    o['faults2'] = [(c, cell(pick(S, c, 'second'))) for c in ('knee goes limp, stand', 'knee goes limp, deep crouch', 'knee goes limp, fast crouch', 'leg bus lost in a fast crouch', 'knee motor sensor freezes', 'knee drive hangs')]
    return o
def falls(D, way='new'): return [(i, k, v) for i, d in D.items() for k, v in d['results'].items() if isinstance(v, dict) and k.endswith(f'| {way}') and not v['up']]
def healthy(D, way='new'): return [(i, k, v) for i, d in D.items() for k, v in d['results'].items() if isinstance(v, dict) and k.endswith(f'| {way}') and k.split(' |')[0].split(',')[0] in ('no fault', 'push', 'busy')]
HEAD = dict(nofault='| Finished without a stop | Present rules | New rules |\n|---|---:|---:|', knee='| Left or right knee slips while lowering | Present rules | New rules |\n|---|---:|---:|', other='| Fault | Present rules | New rules |\n|---|---:|---:|', parts='| What the robot has | Finished |\n|---|---:|',
            bus='| What the robot has | Stayed up |\n|---|---:|', joint='| Joint that slips | Present rules, stayed up | New rules, stayed up | New rules, also finished the move |\n|---|---:|---:|---:|', when='| When | Present rules | New rules |\n|---|---:|---:|', size='| Size of the slip, electrical turns | Present rules | New rules |\n|---|---:|---:|', single='| New rules only | Stayed up | Finished without a stop |\n|---|---:|---:|',
            seen='| Slip | Drive or card reported it | Card stopped the robot | Nobody noticed |\n|---|---:|---:|---:|', slow='| 1 kg in one hand, deep crouch, 3 s each way, no fault | Finished |\n|---|---:|', healthy2='| Corrected rules, no fault | Finished |\n|---|---:|', band='| Knee slips 0.13 to 0.19 turn in 5 to 50 ms | Stayed up | Finished |\n|---|---:|---:|',
            any='| Joint that slips | Stayed up | Finished both moves | Drive or card reported it | Card stopped the robot | Only the check move showed it | Nobody noticed |\n|---|---:|---:|---:|---:|---:|---:|', byjob='| Slip in | Slips | Falls | Nobody noticed |\n|---|---:|---:|---:|', faults2='| Fault, corrected rules | Stayed up |\n|---|---:|')
WORDS = {'now': 'Present rules', 'trim': 'Twist added to the commands, 400 N·m/rad', 'stiff': '800 N·m/rad, no twist added', 'both': 'Twist added and 800 N·m/rad', 'new': 'All new rules', 'busy': 'Random healthy motion, 16 s, 1 kg in each hand', 'push': 'Push of 5 N·s from front or back, or 8 N·s from a side', R.ONE: 'deep crouch, 1 kg in one hand',
         'knee slip +0.5 at once': 'Half an electrical turn, forward', 'knee slip -0.5 at once': 'Half, backward', 'knee slip +0.25 at once': 'A quarter, forward', 'knee slip -0.25 at once': 'A quarter, backward', 'knee slip, slow': 'Any of these four, spread over 20 or 100 ms', .5: '½', .25: '¼', .083: '1/12',
         'leg bus lost in a fast crouch': 'Leg bus lost in a fast crouch, 0.5 s', 'any bus lost': 'Any limb\'s bus lost, any job, any moment', 'knee motor sensor freezes': 'Knee motor sensor freezes while lowering', 'knee drive hangs': 'Knee drive stops answering while lowering', "card's sensor slips": "Card's own sensor slips 0.1 rad while lowering", 'first': 'First new rules', 'second': 'Corrected rules', 'slow crouch, 1 kg in the left hand': '1 kg in one hand, 3 s each way', 'slow crouch, 2 kg in the left hand': 'Deep crouch, 2 kg in one hand, 3 s each way', 'slow crouch': 'Deep crouch, 3 s each way',
         '1 kg the plan does not know of, 3 s each way': '**1 kg in one hand that the plan does not know of, 3 s each way**', 'knee goes limp, stand': 'Knee drive goes limp, standing', 'knee goes limp, deep crouch': 'Knee drive goes limp, 1 s crouch', 'knee goes limp, fast crouch': '**Knee drive goes limp, half-second crouch**'}
def words(x): x = x.replace('no fault, ', '') if isinstance(x, str) else x; x = WORDS.get(x, x); return x[0].upper() + x[1:].replace('_', ' ')
def fill(D):
    """Write the tables into RECOVER.md, between its markers."""
    p = R.P.TOP.parents[1] / 'docs/independent-commercial/topics/RECOVER.md'; s = p.read_text()
    for t, rows in (tables(D) | second_tables(load('second'))).items():
        a, b = s.split(f'<!-- {t} -->\n'); s = a + f'<!-- {t} -->\n' + HEAD[t] + '\n' + ''.join('| ' + ' | '.join([words(r[0]), *r[1:]]) + ' |\n' for r in rows) + '<!-- end -->' + b.split('<!-- end -->', 1)[1]
    p.write_text(s)
if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['fill']: fill(load()); sys.exit()
    D = load(); print(len(D), 'robots; code', {d['code'] for d in D.values()})
    for t, rows in tables(D).items(): print('\n' + t); [print('  ', ' | '.join(r if isinstance(r, str) else str(r) for r in row)) for row in rows]
    S = load('second')
    if S:
        print('\nSECOND SCORE', len(S), 'robots; code', {d['code'] for d in S.values()}); [(print('\n' + t), [print('  ', ' | '.join(map(str, row))) for row in rows]) for t, rows in second_tables(S).items()]
        h = healthy(S, 'second'); print('healthy runs', len(h), 'highest reading', max(v['top'] for *_, v in h), 'false slips', sum(v['slip'] is not None for *_, v in h), 'not finished', [(i, k, v['stops'], v['up']) for i, k, v in h if not v['finished']]); print('falls'); [print('  ', i, S[i]['results']['softest_knee'], k, v['fell'], v['slip'], v['stops'][:1], v.get('note')) for i, k, v in falls(S, 'second')]
    print('\nfalls with the new rules'); [print('  ', i, D[i]['results']['softest_knee'], k, {a: v[a] for a in ('fell', 'tilt', 'stops', 'faults', 'amps')}, v.get('note')) for i, k, v in falls(D)]
    h = healthy(D); print('healthy runs', len(h), 'stops', [(i, k, v['stops'], v['faults']) for i, k, v in h if v['stops'] or v['faults']], 'voltage check, highest', max(v['top'] for *_, v in h), 'false slips', sum(v['slip'] is not None for *_, v in h))
    c = 'no fault, deep crouch | now'; print('present rules, deep crouch, softest knee >= 0.7:', cell([d['results'][c] for d in D.values() if d['results']['softest_knee'] >= .7], 'finished'), 'below:', cell([d['results'][c] for d in D.values() if d['results']['softest_knee'] < .7], 'finished'))
