"""How often does the check stop a healthy drive?  SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.currentcheck.stops bench tune|choose|score BOARD      from the repository root; hard electrical work on the bench
    bin/light python3 -B -m independent.commercial.studies.currentcheck.stops moves I/N                          hard random moves of the falling joints; slices
    bin/light python3 -B -m independent.commercial.studies.currentcheck.stops more again|motors|top|where             after the review: fresh machines, motors and boards exchanged, M83 at its real top speed
    bin/light python3 -B -m independent.commercial.studies.currentcheck.stops same                               the repaired patch against its first version, run for run
    bin/light python3 -B -m independent.commercial.studies.currentcheck.stops table                              results/stops.json

OUR SIMULATION. The maker's control code with 0004-current-check.patch runs in the loop at each board's delivered rate. Every machine has its own hidden errors
(bench/bm.py `device`: estimates). Ratio and steps are tuned on the development stream, chosen on selection and scored once on confirmation. A machine counts once.
`tune`, `choose`, `score` and `moves` were run with the first version of the patch, whose fault number was 67. The repaired one uses 68; `same` shows that nothing else differs.
"""
import json, math, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.watcher import sim as S, study as W
from independent.commercial.studies.currentcheck import joint as J
HERE = S.Path(__file__).resolve().parent; WORK = bm.TOP / 'build/currentcheck-r2'; PARTS = WORK / 'stops'
RATIOS = (1.1, 1.2, 1.3, 1.5, 2); STEPS = (1, 2, 3); USE = (1.5, 2); COUNT = dict(tune=('development', 24), choose=('selection', 40), score=('confirmation', 200))
GRID = dict(tune=[(q, s) for s in STEPS for q in RATIOS], choose=[(q, 2) for q in (1.2, 1.3, 1.5, 2)], score=[USE, (2, 2)]); FIRST = 7000
SMALL = {'motor': {'pole_pairs': 7, 'r_ohm': .094, 'l_h': 1e-4, 'kt_nm_a': .05}, 'bridge': {'rds_ohm': .006}, 'bus': {'v': 36}}      # the arm's middle motor, ../watcher/sim.py
BOARD = {'c1': dict(motors=('mj5208',), max=20, span=82.5, v=24), 'n1': dict(motors=('small', 'mj5208'), max=40, span=330, v=36), 'x1': dict(motors=('H', 'H-low', 'M83'), max=60, span=330, v=42)}
ABRUPT = ('steps', 'steps, supply at half', 'steps, factory current loop', 'steps, high speed', 'steps, voltage at its limit')      # from full current to full reversed current in one command
EASED = ('eased', 'eased, supply at half', 'eased, factory current loop', 'eased, high speed', 'eased, voltage at its limit')      # the same reversals spread over 4 ms, 0.1 ms at a time
WORKS = EASED + ABRUPT


def case(board, stream, i, work, check, first=None, spec=None, cap=1e3):
    """One machine, one kind of work: full current reversed every few milliseconds. Noise 0.6 to 9.4 codes: up to the pessimistic c1 of SHOWDOWN.md. Real inductance 20 % less to 10 % more than told.
    cap: no motor turns faster than this many electrical turns a second. It holds M83 to 72 % of its top speed at 42 V, and mj5208 to 79 % at 36 V."""
    first = FIRST if first is None else first
    rev = board == 'reve'; board = 'x1' if rev else board; B = spec or BOARD[board]; g = np.random.default_rng([bm.SEEDS[stream], first + i, sum(map(ord, board))]); motor = B['motors'][i % len(B['motors'])]; m = {**bm.MOTORS['H' if motor == 'small' else motor], **(SMALL['motor'] if motor == 'small' else {})}; v = B['v'] * (.5 if 'supply at half' in work else 1)
    flux = m['kt_nm_a'] / 1.5 / m['pole_pairs']; base = v / math.sqrt(3) / (flux * m['pole_pairs']); share = {'voltage at its limit': g.uniform(.85, .98), 'high speed': g.uniform(.6, .8)}.get(work.split(', ')[-1], g.uniform(0, .35)); speed = min(share * base, 2 * math.pi * cap / m['pole_pairs']) * (-1 if g.random() < .5 else 1)
    t, cs, sign = 0., [], 1; end = .06
    while t < end:
        for k in (range(1, 41) if work in EASED else (40,)): cs.append(dict(t=round(t + (1e-4 * k if work in EASED else 0), 7), mode='current', iq_a=float(sign * B['max'] * (k / 20 - 1))))
        sign = -sign; t += g.uniform(.001, .006) + (.004 if work in EASED else 0)
    more = bm.merge(bm.merge(SMALL if motor == 'small' else {}, bm.device(stream, first + i, B['span'])), dict(bus=dict(v=v), sense=dict(noise_codes=float(g.choice([.6, 4.7, 9.4]))), config=dict(i_max_a=B['max'], current_bw_hz=100 if 'factory' in work else float(g.choice([500, 1100, 2000])), l_err=float(g.uniform(-.1, .25))), commands=cs,
        options={'servo.max_voltage': v + 15, 'servo.max_current_A': B['max'], **({'ext_current.ratio': check[0], 'ext_current.steps': check[1]} if check else {})}))
    if rev:      # Revision E with its own checks: the same machine, motor, orders, noise in codes; its converter spans 200 A
        more.pop('options'); more['sense'] = {**bm.device(stream, first + i, 200.)['sense'], 'noise_codes': more['sense']['noise_codes']}
    return bm.case('reve_heavy' if rev else str(WORK / f'cc_{board}.so'), 'H' if motor == 'small' else motor, speed=speed, duration=end, more=more)


def bench(what, board):
    stream, n = COUNT[what]; grid = [None] + (GRID[what] if board != 'reve' else [])
    def machine(i):
        rows = []
        for w in WORKS:
            stopped = {}
            for ch in grid:
                # a wider limit or more steps stops no more often: once a ratio passes, higher ones at the same number of steps pass
                if ch and any(not f and ch[1] == s and ch[0] > r for (r, s), f in stopped.items()): stopped[ch] = 0; continue
                r = bm.run(case(board, stream, i, w, ch)); f = -1 if r.err else int(r['tele_fault'] or 0)
                if ch is None: rows.append(dict(board=board, machine=i, work=w, ratio=0, steps=0, fault=f, err=r.err[-160:], peak_a=round(r.get('i_peak_a', 0), 1)))
                else: stopped[ch] = f; rows.append(dict(board=board, machine=i, work=w, ratio=ch[0], steps=ch[1], fault=f, err=r.err[-160:], peak_a=round(r.get('i_peak_a', 0), 1)))
        return rows
    with ThreadPoolExecutor(bm.workers()) as ex: rows = sum(ex.map(machine, range(n)), [])
    PARTS.mkdir(parents=True, exist_ok=True); (PARTS / f'bench_{what}_{board}.json').write_text(json.dumps(rows)); print(what, board, len(rows), 'runs')


TRIP = (67, 68)      # first version, repaired version
SMALL_ONES = dict(motors=('small', 'mj5208'), max=40, span=330, v=36); LEGS = dict(motors=('H', 'H-low'), max=40, span=330, v=42); TOP = dict(motors=('M83',), max=60, span=330, v=42)
# name: board, motors and limit, machines, their first number (confirmation stream, used nowhere else), checks, kinds of work, cap in electrical turns a second
MORE = {'again': {'x1, own motors': ('x1', None, 200, 23000, (None, (2, 2)), WORKS, 1e3)},
        'motors': {'n1, small motors': ('n1', SMALL_ONES, 60, 24000, (None, (2, 2)), WORKS, 1e3), 'x1, small motors': ('x1', SMALL_ONES, 60, 24000, (None, (2, 2)), WORKS, 1e3), 'n1, heavy motors': ('n1', LEGS, 60, 24000, (None, (2, 2)), WORKS, 1e3), 'x1, heavy motors': ('x1', LEGS, 60, 24000, (None, (2, 2)), WORKS, 1e3), 'Revision E, small motors': ('reve', SMALL_ONES, 60, 24000, (None,), WORKS, 1e3)},
        'top': {'x1, M83 at 85-98 %': ('x1', TOP, 60, 25000, (None, (2, 2)), ('eased, voltage at its limit', 'steps, voltage at its limit'), 9e9), 'Revision E, M83 at 85-98 %': ('reve', TOP, 60, 25000, (None,), ('eased, voltage at its limit', 'steps, voltage at its limit'), 9e9)},
        # where does it begin? The same M83 machines held to 72, 79 and 86 % of their top speed
        'where': {f'x1, M83 held to {k} electrical turns a second': ('x1', TOP, 60, 25000, (None, (2, 2)), ('eased, voltage at its limit', 'steps, voltage at its limit'), k) for k in (1000., 1100., 1200.)}}


def more(what):
    out = {}
    for name, (board, spec, n, first, checks, works, cap) in MORE[what].items():
        def one(a):
            i, w, ch = a; r = bm.run(case(board, 'confirmation', i, w, ch, first, spec, cap)); m = (spec or BOARD[board])['motors']
            return dict(machine=i, motor=m[i % len(m)], work=w, ratio=ch[0] if ch else 0, fault=-1 if r.err else int(r['tele_fault'] or 0), err=r.err[-60:], peak_a=round(r.get('i_peak_a', 0), 1))
        with ThreadPoolExecutor(1) as ex: out[name] = list(ex.map(one, [(i, w, ch) for i in range(n) for w in works for ch in checks]))
    PARTS.mkdir(parents=True, exist_ok=True); (PARTS / f'more_{what}.json').write_text(json.dumps(out)); print(what, 'done')


def more_table():
    """A crashed run is not a run without a stop. The simulator gives up in the moment after the transistors go off at speed, so most crashes hide a stop."""
    out = {}
    for what in MORE:
        f = PARTS / f'more_{what}.json'
        if not f.exists(): continue
        for name, rows in json.loads(f.read_text()).items():
            board, spec, n, first, checks, works, cap = MORE[what][name]; rev = board == 'reve'; z = [r for r in rows if rev or r['ratio']]; plain = [r for r in rows if not r['ratio']]; hit = [r for r in z if (r['fault'] > 0 if rev else r['fault'] in TRIP)]; one = lambda q: len({r['machine'] for r in q})
            out[name] = dict(of=one(rows), first=first, limit_a=(spec or BOARD['x1'])['max'], any=one(hit), eased=one([r for r in hit if r['work'] in EASED]), abrupt=one([r for r in hit if r['work'] in ABRUPT]), by_work={w: k for w in works if (k := one([r for r in hit if r['work'] == w]))}, by_motor={m: k for m in dict.fromkeys(r['motor'] for r in rows) if (k := one([r for r in hit if r['motor'] == m]))},
                crashed_runs=sum(r['fault'] == -1 for r in z), crashed_or_stopped=one(hit + [r for r in z if r['fault'] == -1]), crashed_runs_without_check=sum(r['fault'] == -1 for r in plain), highest_peak_a={k: max((r['peak_a'] for r in plain if r['work'] in g), default=None) for k, g in (('eased', EASED), ('eased, voltage at its limit', EASED[4:]), ('abrupt', ABRUPT))}, other_faults=sorted({r['fault'] for r in z} - {0, -1, *TRIP}))
    return out


def same():
    """First version of the patch against the repaired one: the same machines, every number the bench gives back except its running time. Only the fault number may differ."""
    old = bm.TOP / 'build/currentcheck'; from hashlib import sha256; h = lambda p: sha256(p.read_bytes()).hexdigest(); n = dict(bench=0, stopped=0, joint=0); differ = []
    clean = lambda r: {k: v for k, v in r.items() if k not in ('tele_fault', 'wall_s')}
    for b in BOARD:
        for i in range(8):
            for w in WORKS:
                c = case(b, 'development', i, w, (1.5, 2)); x = bm.run(c); d = json.loads(json.dumps(c, default=str)); t = json.dumps(c); assert str(WORK) in t; y = bm.run(json.loads(t.replace(str(WORK), str(old)))); n['bench'] += 1
                if x.err or y.err: ok = x.err == y.err
                else: ok = clean(x) == clean(y) and (int(y['tele_fault']), int(x['tele_fault'])) in ((a, 68 if a == 67 else a) for a in (0, 67, 51, 50, int(y['tele_fault']))); n['stopped'] += int(y['tele_fault']) == 67
                if not ok: differ.append([b, i, w])
    J.L.build(); keep = J.WORK
    for u in range(12):
        z = []
        for J.WORK in (keep, old): r = J.one('heavy', dict(unit=u, motion=list(W.WHEN['heavy'])[u % 3], t=.38 if u % 3 != 2 else .5, joint=0, way=('current check 1.5', 'current check 2')[u % 2], fault='full voltage reversed')); r.pop('code'); z.append(r)
        n['joint'] += 1
        if z[0] != z[1]: differ.append(['joint', u])
    J.WORK = keep; out = dict(label='our simulation; vendor control code with our patch executed', command='bin/light python3 -B -m independent.commercial.studies.currentcheck.stops same', runs=n, differ=differ, first={b: h(old / f'cc_{b}.so') for b in BOARD}, repaired={b: h(WORK / f'cc_{b}.so') for b in BOARD})
    (HERE / 'results/same_rule.json').write_text(json.dumps(out, indent=1) + '\n'); print(out)


def moves(i, n, kinds=(('heavy', 60), ('arm', 30))):
    """Five hard random moves per machine, all drives with the check at 1.5 and 2 steps. Units nothing else used."""
    J.L.build(); rows = []
    for kind, m in kinds:
        for u in range(m)[i::n]:
            g = np.random.default_rng([bm.SEEDS['confirmation'], u, 6161 + len(kind)])
            for k in range(5):
                a, b, T, load = W.random_move(g, kind); plan = dict(joint_space=1, start=a.tolist(), moves=[dict(t=.2, dur=T, to=b.tolist())])
                c = S.case(kind, 'moteus', S.unit('confirmation', 400 + u, kind), plan, .2 + T + .1, payload=load); J.dress(kind, c, 'current check 1.5'); r = S.run(c)
                rows.append(dict(kind=kind, machine=u, move=k, seconds=round(.3 + T, 3), err=r.err[-160:], fault=None if r.err else r['drive_fault'], supervisor=None if r.err else r['trip_why'], peak_a=None if r.err else [round(x, 1) for x in r['i_peak_a']]))
    PARTS.mkdir(parents=True, exist_ok=True); (PARTS / f'moves.{i}.{n}.json').write_text(json.dumps(rows))


def upper(k, n):
    """Clopper-Pearson: 95 % sure the true share of machines is below this. For k = 0 it is 1 - 0.05^(1/n), about 3/n."""
    lo, hi = k / n, 1.
    for _ in range(60):
        p = (lo + hi) / 2; tail = sum(math.comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k + 1)); lo, hi = (p, hi) if tail > .05 else (lo, p)
    return hi


def table():
    out = dict(label='our simulation; vendor control code with our patch executed', command='studies/currentcheck/stops.sh', chosen=dict(ratio=2, steps=2, note='x1 only. First 1.5; changed to 2 after the confirmation scores below were seen, so `more` holds a second, fresh set of machines for it'))
    for what in COUNT:
        rows = sum((json.loads(p.read_text()) for p in sorted(PARTS.glob(f'bench_{what}_*.json'))), [])
        if not rows: continue
        t = {}; plain = {(r['board'], r['machine'], r['work']): r for r in rows if not r['ratio']}; other = [r for r in rows if r['fault'] not in (0, *TRIP) and r['board'] != 'reve']
        for b in BOARD:
            for s in STEPS:
                for q in RATIOS:
                    z = [r for r in rows if r['board'] == b and r['ratio'] == q and r['steps'] == s]
                    if (q, s) not in GRID[what]: continue
                    n = len({r['machine'] for r in rows if r['board'] == b}); by = {w: len({r['machine'] for r in z if r['fault'] in TRIP and r['work'] == w}) for w in WORKS}
                    if n: t.setdefault(b, {})[f'{q} x, {s}'] = dict(of=n, any=len({r['machine'] for r in z if r['fault'] in TRIP}), eased=len({r['machine'] for r in z if r['fault'] in TRIP and r['work'] in EASED}), abrupt=len({r['machine'] for r in z if r['fault'] in TRIP and r['work'] in ABRUPT}), by_work={w: k for w, k in by.items() if k})
            m = BOARD[b]['max']; z = [r for r in plain.values() if r['board'] == b]
            if z: t.setdefault(b, {})['no check: highest true peak over the set limit'] = {w: round(max(r['peak_a'] for r in z if r['work'] == w) / m, 2) for w in WORKS}
        out[what] = dict(stream=COUNT[what][0], machines_per_board=COUNT[what][1], other_faults=[{k: r[k] for k in ('board', 'machine', 'work', 'ratio', 'fault', 'err')} for r in other][:20], other_faults_count=len(other), boards=t)
        if what == 'score':
            out[what]['crashed_runs'] = {b: {str(q): sum(r['fault'] == -1 for r in rows if r['board'] == b and r['ratio'] == q) for q in (0, *USE)} for b in BOARD}
            hot = lambda b, works, a: len({r['machine'] for r in plain.values() if r['board'] == b and r['work'] in works and r['peak_a'] > a}); tuned = tuple(w for w in WORKS if 'factory' not in w)
            # The levels at which the driver chip may trip at its lowest usable setting, and at the next marks: topics/RESETSTOP.md and joint.py
            out['machines whose healthy current passed'] = {b: {f'{a} A': {'any work': hot(b, WORKS, a), 'tuned current loop': hot(b, tuned, a), 'eased, tuned current loop': hot(b, [w for w in tuned if w in EASED], a)} for a in levels} for b, levels in (('x1', (81, 100, 144, 208)), ('n1', (48, 116)))}
            z = [r for r in rows if r['board'] == 'reve']; by = {w: len({r['machine'] for r in z if r['fault'] and r['work'] == w}) for w in WORKS}
            out['revision_e'] = dict(label='our simulation; project code at b4a9646', of=len({r['machine'] for r in z}), eased=len({r['machine'] for r in z if r['fault'] and r['work'] in EASED}), abrupt=len({r['machine'] for r in z if r['fault'] and r['work'] in ABRUPT}), by_work={w: k for w, k in by.items() if k}, numbers=sorted({r['fault'] for r in z}))
            [v.update(eased_upper_95=round(upper(v['eased'], v['of']), 4)) for b in t for v in t[b].values() if 'of' in v]
    out['more'] = more_table()
    rows = sum((json.loads(p.read_text()) for p in sorted(PARTS.glob('moves.*.json'))), [])
    if rows:
        out['moves'] = {k: dict(machines=len({r['machine'] for r in z}), moves=len(z), seconds=round(sum(r['seconds'] for r in z), 1), errors=sum(bool(r['err']) for r in z), drives_stopped=sum(bool(r['fault']) for r in z), supervisor_stopped=sum(bool(r['supervisor']) for r in z), highest_peak_a=[max(r['peak_a'][j] for r in z if r['peak_a']) for j in range(3 if k == 'arm' else 1)], upper_95_machines=round(upper(len({r['machine'] for r in z if r['fault']}), len({r['machine'] for r in z})), 4)) for k in ('heavy', 'arm') if (z := [r for r in rows if r['kind'] == k])}
    (HERE / 'results/stops.json').write_text(json.dumps(out, indent=1) + '\n'); return out


if __name__ == '__main__':
    if sys.argv[1] == 'bench': bench(*sys.argv[2:])
    elif sys.argv[1] == 'more': more(sys.argv[2])
    elif sys.argv[1] == 'same': same()
    elif sys.argv[1] == 'moves': moves(*map(int, sys.argv[2].split('/')))
    else: print(json.dumps(table(), indent=1))
