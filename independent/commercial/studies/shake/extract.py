"""Copies the numbers this study needs out of other studies, once, with a hash of each source. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.shake.extract     (from independent/commercial; writes data.json)
Those studies may change. This copy does not, so our results stay reproducible. check() says what has moved since.
"""
import collections, csv, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = HERE.parent
SOURCES = {'showdown': 'showdown/results.json', 'watcher': 'watcher/results/summary.json', 'schedule': 'schedule/params.csv',
           'guard_leg': 'guard/results/third_heavy.json', 'guard_arm': 'guard/results/third_arm.json', 'short': 'short/summary.json', 'fresh': 'fresh/ranked.json',
           'wired': 'faultwire/results/summary.json', 'wired_arm': 'faultwire/results/joint_arm.json', 'live': 'faultwire/results/live.json', 'check': 'faultwire/results/check.json',
           'weak_leg': 'currentcheck/results/partial.json', 'weak_arm': 'shake/arm_weak.json', 'stop_hours': 'stopspec/hours.csv'}
sha = lambda p: hashlib.sha256((S / p).read_bytes()).hexdigest()
STEP = {'moteus': 10.1, 'reve': 4.9}            # mA per converter step, SHOWDOWN.md terms


def collect():
    rows = json.loads((S / SOURCES['showdown']).read_text())['rows']; c = collections.defaultdict(list)
    for x in rows:
        if len(x['cell']) == 5: c[tuple(map(str, x['cell'][:3]))].append(sum(x['ok']) / len(x['ok']) * 100)
    score = {}
    for (who, noise, loop), v in c.items():
        kind, level = (None, 0) if who == 'perfect' else eval(noise, {'__builtins__': {}})
        score[f'{who} {kind} {level} {float(loop)}'] = dict(drive=who, kind=kind, mA=round(level * STEP.get(who, 0), 2), loop_ms=float(loop), percent=round(sum(v) / len(v), 2), cells=len(v))
    w = json.loads((S / SOURCES['watcher']).read_text()); brakes = {}
    for who in ('moteus', 'reve'):
        for k, v in w['brakes_' + who].items():
            fault, inertia, ms = k.split(' | '); brakes[f'{who} | {k}'] = dict(drive=who, fault=fault, inertia=float(inertia), brake_ms=float(ms), hand_mm=v['hand_mm'], extra_mm=v['extra_mm'], notice_ms=v['notice_ms']['worst'])
    wire = {j: {k: dict(hand_mm=v['hand_mm'], extra_mm=v['extra_mm']) for k, v in w['wire_' + j].items()} for j in ('heavy', 'arm')}
    guard = {}      # worst of holding, lifting and lowering, 20 ms brake. mm: beyond a planned pause, in which the drive goes on holding. off_mm: distance off the plan, which is what an allowance 'past the plan' means
    for c in ('leg', 'arm'):
        d = json.loads((S / SOURCES['guard_' + c]).read_text()); off = collections.defaultdict(float)
        for x in d['runs']: k = x['arrangement'], x['fault']; off[k] = max(off[k], x['off_path_mm'])
        guard[c] = {a: {f: dict(mm=round(max(x['hold_mm'], x['lift_mm'], x['lower_mm']), 2), off_mm=round(off[a, f], 2), notice_ms=x['notice_worst_ms'] and round(x['notice_worst_ms'], 2)) for f, x in t.items()} for a, t in d['table'].items()}
    get = lambda k: json.loads((S / SOURCES[k]).read_text()); row = lambda x: dict(mm=x['worst_extra_mm'], off_mm=x['worst_past_plan_mm']); faultwire = {}      # mm here: beyond a healthy stop
    for c, j in (('leg', 'heavy'), ('arm', 'arm')):
        alive = {f: w for f, w in get('live')[j]['faults'].items() if 'program alive' in f}; ways = get('wired')[j]['ways']
        faultwire[c] = dict(alive_bought={f: row(w['wire and reset lead, 100 ms']['20']) for f, w in alive.items()}, alive_reve={f: row(w['Revision E with its wire']['20']) for f, w in alive.items()}, alive_checked={f: row(x) for f, x in get('check')[j]['faults'].items()},
                            reve={f: row(x['20']) for f, x in ways['Revision E with its wire'].items()}, sweep={w: {b: x['worst_past_plan_mm'] for b, x in ways[w]['stuck at full voltage, reversed'].items()} for w in ('moteus, watchdog and wire', 'moteus, wire and reset lead, no watchdog', 'Revision E with its wire')})
    healthy = collections.defaultdict(float)      # arm, distance off the plan after a healthy stop, by brake time
    for x in get('wired_arm')['rows']:
        if x['fault'] == 'healthy stop' and x['way'] == 'moteus as sold': b = str(x['brake_ms']); healthy[b] = max(healthy[b], round(x['hand_mm'], 1))
    faultwire['arm']['healthy'] = dict(healthy)
    s = json.loads((S / SOURCES['short']).read_text())['worst']; short = {n: {f: s[k][f] for f in ('cases', 'fails_amplifier', 'fails_phase', 'fails_limit', 'fet_A')} for n, k in {
        'c1 20 mOhm bare': 'c1 | c1_best | none | 20.0 | lead', 'c1 20 mOhm, two small diodes': 'c1 | c1_best | rc diode | 20.0 | lead', 'c1 20 mOhm, small diodes and power diode': 'c1 | c1_best | rc diode + phase power diode | 20.0 | lead',
        'Revision E 20 mOhm in the motor lead': 'reve_in | reve_fast | none | 20.0 | lead'}.items()}
    fresh = {x['drive']: [sum(x['ok']), len(x['ok'])] for x in json.loads((S / SOURCES['fresh']).read_text())['rows'] if x['first'] == 48}
    # Wrong output at part of full voltage, program alive, 20 ms brake. off_mm is the same measure as everywhere above: distance off the planned curve, everything counted
    weak = {}; ways = {'bought': 'as sold', 'checked': 'current check 2', 'reve': 'Revision E'}
    for c, t in (('leg', get('weak_leg')['gears']['8:1']), ('arm', get('weak_arm')['ways'])): weak[c] = {k: {s: dict(mm=x['worst_extra_mm'], off_mm=x['worst_past_plan_mm']) for s, x in t[w].items() if s != 'healthy stop'} for k, w in ways.items()}
    boards = {b: dict(design=sum(float(r['design_likely']) for r in z), bench=sum(float(r['bringup_likely']) + float(r['test_likely']) for r in z)) for b in ('logic', 'branch') if (z := [r for r in csv.DictReader((S / SOURCES['stop_hours']).read_text().splitlines()) if r['board'] == b])}
    return dict(showdown=score, brakes=brakes, wire=wire, guard=guard, faultwire=faultwire, short=short, fresh=fresh, weak=weak, stop_boards=boards)


def check(): 
    old = json.loads((HERE / 'data.json').read_text())['sources']; return [p for p, h in old.items() if not (S / p).exists() or sha(p) != h]


if __name__ == '__main__':
    d = dict(label='copied from our own studies: showdown, watcher, guard, faultwire, currentcheck, short, fresh and arm_weak (our simulation; stop board hours are estimates; moteus rows run vendor code)', sources={p: sha(p) for p in SOURCES.values()}, **collect())
    (HERE / 'data.json').write_text(json.dumps(d, indent=1)); print(len(d['showdown']), 'finger cells,', len(d['brakes']), 'brake cells')
    for k, v in d['showdown'].items(): print(k, v['mA'], v['percent'])
