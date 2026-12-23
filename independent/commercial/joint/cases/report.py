"""The one command: every fault, all healthy work, one drive. SPDX-License-Identifier: MIT

    QTIMEOUT=3000 independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report      (from the repository root)
        --drive image|host|chip|package.module:function    image: level 1 with every patch (default). chip: level 0, only the faults in faults.LEVEL0 and every third job. A function takes a machine and returns a parts.Drive: Revision E goes here
        --when random|fastest    one random moment a machine (default), or every machine at top speed downwards, the worst moment we know
        --stream development   --machines 8 (faults)   --healthy 14   --only TEXT (faults with TEXT in name or group; main: those of layers.py and the stuck brake switch)   --jobs 4   --out NAME
    ... report layers [--stream S --machines N --out NAME]   one protection taken away at a time: layers.py. Writes NAME.json and NAME.md
    ... report compare A.json B.json                       same faults, machines and moments on two drives
    ... report twin STREAM                                 after the level 0 report: level 1 on exactly the same runs, side by side. Writes levels-STREAM
    ... report patch A.json 'fault; fault' 'why.'           after a repair: only these faults and the new ones, and a random sample of the rest that must not change
    ... report page                                        puts the tables of the stored runs into VIRTUALJOINT.md
    ... report again A.json                                writes summary and table anew from the stored runs

Writes results/NAME.json and results/NAME.md. Work is cut into pieces of about a minute, at most four at once.
OUR SIMULATION around whatever the drive executes. It shows nothing about real hardware."""
import argparse, collections, concurrent.futures as cf, hashlib, importlib, json, os, random, statistics as st, subprocess as sp, sys, time
from pathlib import Path
from ..native import TOP
from . import layers, level1, play, scoring, work
from .faults import ALONE, CASES, LEVEL0
HERE = Path(__file__).resolve().parent; OUT = HERE / 'results'; ORDER = ('stopped', 'not stopped', 'missed', 'no effect', 'not tested', 'spoiled', 'error')


def chip(m):
    from ..image import chip as c
    return c.ChipDrive(m['joint'], 'joint')


def pick(name):
    if name in ('image', 'host', 'chip'): return dict(image=level1.image, host=level1.host, chip=chip)[name]
    a, b = name.split(':'); return getattr(importlib.import_module(a), b)


def piece(a):
    """One piece of work in its own process."""
    kind, drive, stream, x, names, off = a; d = pick(drive); t = time.time()
    if kind == 'fault': bay = play.Bay(stream, x, d, off=off); out = [dict(bay.play(CASES[n]), off=off) for n in names]
    elif kind == 'overload': out = [play.healthy(stream, x, work.Shift(j, 'as built'), d) for j in work.OVER]
    else: out = [dict(play.healthy(stream, x, s, d, off=off), off=off) for s in ([work.shifts(x)[names]] if names is not None else work.shifts(x)[::1 if off == 'nothing' else 3])]
    return kind, out, time.time() - t


def state_of():
    """Which files this was run with. Colleagues change parts of joint/ at the same time. Files that only start runs or read results are left out."""
    root = HERE.parent; f = sorted(p for p in root.rglob('*') if p.suffix in ('.py', '.c', '.cpp', '.rs', '.h') and 'results' not in p.parts and p not in (HERE / 'report.py', HERE / 'backups.py', root / 'run.py', root / 'predict.py', root / 'leg.py')); return hashlib.sha256(b''.join(p.read_bytes() for p in f)).hexdigest()[:12]


mid = lambda v: st.median(v) if v else None
top = lambda v: max(v) if v else None


def by_case(rows):
    out = {}
    for r in rows: out.setdefault(r['case'], []).append(r)
    z = {}
    for n, v in out.items():
        g = lambda k: [r[k] for r in v if r.get(k) is not None]; c = collections.Counter(r['outcome'] for r in v); ran = [r for r in v if r['outcome'] not in ('not tested', 'spoiled')]
        far = [r for r in ran if r['outcome'] in ('not stopped', 'missed', 'error') or (r.get('wrong_mm') or 0) > scoring.LIMIT_MM]; b = g('beyond_healthy_mm'); w = max((r for r in ran if r.get('wrong_mm') is not None), key=lambda r: r['wrong_mm'], default=None)
        z[n] = dict(group=v[0]['group'], machines=len(v), outcomes=dict(c), first=dict(collections.Counter(r['first'] for r in ran if r.get('first')).most_common()), noticed_ms=[mid(g('noticed_ms')), top(g('noticed_ms'))], past_plan_mm=[mid(g('past_plan_mm')), top(g('past_plan_mm'))], wrong_mm=[mid(g('wrong_mm')), top(g('wrong_mm'))], beyond_healthy_mm=[mid(b), top(b)], off_path_unnoticed_mm=top([r['off_path_mm'] for r in v if r['outcome'] in ('missed', 'no effect')]),
                    worst=dict(phase=w['phase'], job=w['job'], state=w['state']) if w else None, bad=scoring.exact(len(far), len(ran)) if ran else None)
    return z


ordered = lambda n: n in CASES and CASES[n].ask_stop == CASES[n].ask_stop


def three(rows):
    """The three questions, never mixed. itself: nobody asked for a stop, so the joint had to notice. ordered: the test ordered a planned stop around the fault, so a stop alone does not show that anybody noticed. falls: nothing is left that could hold the arm."""
    out = {}; c = lambda v, o: sum(r['outcome'] == o for r in v)
    for name, pick in (('itself', lambda n: n not in ALONE and not ordered(n)), ('ordered', lambda n: n not in ALONE and ordered(n)), ('falls', lambda n: n in ALONE)):
        a = [r for r in rows if pick(r['case'])]; v = [r for r in a if r['outcome'] not in ('not tested', 'spoiled')]; s = [r for r in v if r['outcome'] == 'stopped']
        out[name] = dict(faults=len({r['case'] for r in v}), runs=len(v), refused=c(a, 'not tested'), stopped=len(s), near=sum(r['wrong_mm'] <= scoring.LIMIT_MM for r in s), not_stopped=c(v, 'not stopped'), missed=c(v, 'missed'), no_effect=c(v, 'no effect'), error=c(v, 'error'), noticed=sum(bool(r.get('first')) for r in v), largest_missed_mm=top([r['off_path_mm'] for r in v if r['outcome'] == 'missed']))
    return out


def active(r):
    """Seconds of a healthy run after its first move or push. The wait before it belongs to the simulator's start."""
    j = work.JOBS[r['job']]; t = [a for a, _, _ in j.moves[0]] + [a for a, _, _ in j.push]; return max(0., r['seconds'] - min(t)) if t else 0.


def summary(faults, healthy):
    acted = [r for r in faults if r.get('acts')]; s = dict(three=three(faults), cases=by_case(faults), layers={n: dict(first=sum(r['first'] == n for r in acted), acted=sum(any(a[1] == n for a in r['acts']) for r in acted)) for n, _ in scoring.LAYERS}, phases={}, unrecorded=sum(r.get('recorded_before_ms') is not None and r['recorded_before_ms'] < min(400., 1e3 * r['t'] - 5) for r in faults))
    for p in ('still', 'slow', 'fast'):
        v = [r for r in faults if r['phase'] == p and r['outcome'] not in ('not tested', 'spoiled')]; b = [r['beyond_healthy_mm'] for r in v if r.get('beyond_healthy_mm') is not None]; s['phases'][p] = dict(runs=len(v), machines=len({r['machine'] for r in v}), outcomes=dict(collections.Counter(r['outcome'] for r in v)), past_plan_mm=top([r['past_plan_mm'] for r in v if r.get('past_plan_mm') is not None]), beyond_healthy_mm=[mid(b), top(b)])
    if healthy:
        s['healthy'] = dict(scoring.false_stops(healthy), active_hours=sum(active(r) for r in healthy) / 3600, contact={k: dict(runs=len(v), stopped=sum(r['stopped'] for r in v), machines=scoring.exact(len({r['machine'] for r in v if r['stopped']}), len({r['machine'] for r in v})), active_s=sum(active(r) for r in v)) for k, v in (('contact', [r for r in healthy if work.JOBS[r['job']].push]), ('free', [r for r in healthy if not work.JOBS[r['job']].push])) if v}, jobs={j: scoring.exact(sum(r['stopped'] for r in healthy if r['job'] == j), sum(r['job'] == j for r in healthy)) for j in work.WORK if any(r['job'] == j for r in healthy)}, stops=[[r['machine'], r['job'], r['state'], r['why']] for r in healthy if r['stopped']], not_done=[[r['machine'], r['job'], r['state'], r.get('off_plan_mm')] for r in healthy if not r['done'] and not r['stopped']], worst_off_plan_mm=top([r['off_plan_mm'] for r in healthy if r['done']]), worst_unexplained_energy=top([r['unexplained_energy'] for r in healthy if 'unexplained_energy' in r]))
    return s


num = lambda x: '-' if x is None else f'{x:.0f}' if abs(x) >= 10 else f'{x:.1f}'
pair = lambda v: '-' if v[1] is None else f'{num(v[0])} / {num(v[1])}'


def table(d):
    m, s = d['made'], d['summary']; o = collections.Counter(r['outcome'] for r in d['faults']); ran = sum(o[k] for k in ORDER[:4]) + o['error']; x, y, z = (s['three'][k] for k in ('itself', 'ordered', 'falls')); L = [f"# Every fault on one joint: it stopped itself in {x['stopped']} of {x['runs']} runs", '', f"- **Nobody asked for a stop** ({x['faults']} faults, {x['runs']} runs): {x['stopped']} stopped, {x['near']} of them within {scoring.LIMIT_MM:.0f} mm of wrong motion; {x['missed']} went unnoticed{', by up to ' + num(x['largest_missed_mm']) + ' mm' if x['missed'] else ''}; {x['not_stopped']} were not stopped; {x['no_effect']} showed no effect.", f"- **A planned stop was ordered** and the broken part is one the stop needs or a sensor ({y['faults']} faults, {y['runs']} runs): {y['stopped']} stopped, {y['near']} within {scoring.LIMIT_MM:.0f} mm, {y['not_stopped']} did not. In only {y['noticed']} did anybody notice the broken part.", f"- **Nothing left to hold the arm** ({z['faults']} faults, {z['runs']} runs): {z['stopped']} stopped.", *([f"- **This drive's class refused {n} runs.** Counted against it: {x['stopped']} of {x['runs'] + x['refused']} stopped by itself."] if (n := x['refused'] + y['refused'] + z['refused']) else []), '']
    L += [f"All {ran} runs together: {o['stopped']} stopped, {o['not stopped']} were not stopped, {o['missed']} went unnoticed while the hand left its path by {scoring.SEEN_MM:.0f} mm or more, {o['no effect']} had no visible effect, in {o['error']} the motor model gave up too early to say. {o['not tested']} could not be tested on this drive and {o['spoiled']} were spoiled because the healthy run was stopped.", '',
          f"Drive `{m['drive']}`: {m['label']}. Everything around it is **OUR SIMULATION**. Stream {m['stream']}, {m['machines']} machines, {'all struck at top speed downwards' if m.get('when') == 'fastest' else 'one random moment each over the whole work' + (', the last machine at top speed downwards' if m['drive'] == 'chip' and m['machines'] == 4 else '')}, the same for every fault. Made {m['made_utc']} with joint/ files `{m['files']}`.", '', f"    {m['command']}", '', *patched(m),
          'Pairs of numbers are middle / worst over the machines. **Past the plan**: outside every angle the plan still had to pass. **Beyond**: further than the same machine goes in a planned stop at the same moment, along the path too. **Wrong motion**: the same, but where the hand was still on its plan until somebody noticed, counted from that moment: before it, the joint only did its work. All in mm at the hand, 0.4 m from the joint. The model has no end stops, so a joint that falls goes on falling, and the motor model gives up when it spins far too fast: such a run counts as not stopped and its distance is a lower limit.', '',
          'Stop parts and joint sensors are broken first, then a planned stop is asked 50 ms later: most of them matter only then.', '', '| Fault | Stopped | Not stopped | Missed | No effect | Error | First to act | Noticed, ms | Past the plan, mm | Beyond, mm | Wrong motion, mm | Off its path, nobody acting, mm | Worst while |', '|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|']
    group = None
    for n, c in s['cases'].items():
        if c['group'] != group: group = c['group']; L.append(f'| **{group}** | | | | | | | | | | | | |')
        k = c['outcomes']
        if k.get('not tested', 0) and k.get('not tested', 0) + k.get('spoiled', 0) == c['machines']: L.append(f'| {n} | **not tested** | | | | | | | | | | | |'); continue
        w = c['worst']; L.append(f"| {n} | " + ' | '.join(str(k.get(x, 0)) for x in (*ORDER[:4], 'error')) + f" | {', '.join(f'{a} {b}' for a, b in c['first'].items()) or 'nobody'} | {pair(c['noticed_ms'])} | {pair(c['past_plan_mm'])} | {pair(c['beyond_healthy_mm'])} | {pair(c['wrong_mm'])} | {num(c['off_path_unnoticed_mm'])} | {w['phase'] + ', ' + w['job'] if w else '-'} |")
    n = m['machines']; L += ['', f"With {n} machines, even a fault that was handled {n} times out of {n} may still go wrong on {100 * scoring.exact(0, n)['at_most']:.0f} % of machines (exact limit, 95 %).", '', '## Which part acted', '', '| Part | First | Acted at all |', '|---|---:|---:|'] + [f"| {a}{' (' + b + ')' if (b := dict(scoring.LAYERS)[a]) else ''} | {v['first']} | {v['acted']} |" for a, v in s['layers'].items()]
    L += ['', '## Moving fast, slowly or not at all when it struck', '', '| Joint | Runs | Machines | Stopped | Not stopped | Missed | No effect | Past the plan, worst | Beyond a healthy stop |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|'] + [f"| {p} | {v['runs']} | {v['machines']} | " + ' | '.join(str(v['outcomes'].get(x, 0)) for x in ORDER[:4]) + f" | {num(v['past_plan_mm'])} | {pair(v['beyond_healthy_mm'])} |" for p, v in s['phases'].items()]
    if 'healthy' in s:
        h = s['healthy']; x = h['machines']; lim = lambda v: 'no upper limit' if v == float('inf') else f'{v:.0f}'
        L += ['', f"## Healthy work: {x['bad']} of {x['machines']} machines were stopped for nothing", '', f"{h['runs']} runs, {h['simulated_hours']:.3f} simulated hours, {h['runs_stopped']} runs stopped. Exact limits by machine, each 95 %: between {100 * x['at_least']:.0f} and {100 * x['at_most']:.0f} % of machines are stopped at least once in {3600 * h['hours_each_machine']:.0f} s of this work, "
              f"which is {lim(h['per_hour_at_least_95'])} to {lim(h['per_hour_at_most_95'])} stops an hour. **So few hours cannot show a low rate.** Waiting before the first move or push left out: {3600 * h['active_hours']:.0f} s of real work, the holding jobs not counted." + ''.join(f" {k.capitalize()} jobs: {v['machines']['bad']} of {v['machines']['machines']} machines stopped, {v['active_s']:.0f} s." for k, v in h['contact'].items()) + f" Worst distance from the plan {num(h['worst_off_plan_mm'])} mm. {len(h['not_done'])} runs did not do their work, though nobody stopped them.", '']
        L += ['| Job | Machines stopped | At most, exact 95 % limit |', '|---|---:|---:|'] + [f"| {j} | {e['bad']} of {e['machines']} | {100 * e['at_most']:.0f} % |" for j, e in h['jobs'].items()] + ['']
        for t, v in (('Stopped', h['stops']), ('Did not do its work', h['not_done'])): L += [f'- {t}: machine {a}, {b}, {c}: {e if isinstance(e, str) else num(e) + " mm off"}' for a, b, c, e in v]
    if d.get('overload'): o = d['overload']; L += ['', f"**Asked for more than the drive can do** (job 'overload', not counted above): {sum(r['stopped'] for r in o)} of {len(o)} machines were stopped, as they should be. {collections.Counter(r['why'] for r in o if r['why']).most_common(3)}"]
    why = {}
    for r in d['faults']:
        if r.get('why'): why.setdefault((r['outcome'], f"machine {r['machine']}, {r['job']}: {r['why']}" if r['outcome'] == 'spoiled' else r['why']), []).append(r)
    L += ['', '## Not tested, spoiled or broken down', ''] if why else []
    for (o, w), v in sorted(why.items()): n = list(dict.fromkeys(r['case'] for r in v)); m = [r['moved_mm'] for r in v if 'until_ms' in r]; L.append(f"- {o}, {len(v)} runs, {w}" + (f". The hand had gone {num(min(m))} to {num(max(m))} mm by then, a lower limit" if m else '') + (f": {'; '.join(n)}" if len(n) < 12 else f': all {len(n)} faults'))
    return '\n'.join(L + ['', '## What this does not show', '', '- Anything about real hardware. Friction, play, battery and the sizes of the faults are estimates or our choices.', '- Faults that are not on the list, and other moments: one moment a machine.', "- The transistors' own short-circuit trip in the drive, so high currents are pessimistic.", '- Two faults that strike at different times. Pairs strike together.', '']) 


def tidy(x): return round(x, 4) if isinstance(x, float) else {k: tidy(v) for k, v in x.items()} if isinstance(x, dict) else [tidy(v) for v in x] if isinstance(x, (list, tuple)) else x


OLD = TOP / 'build/joint/pieces'


def drives():
    from ..image import level1 as I
    return ''.join(hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in (I.library('x1'), I.WORK / 'joint.elf') if p.exists())


def small(a):
    """One piece as its own job in the light queue: one thread, about a minute of processor time. On a busy machine it may take longer, hence RTIMEOUT.
    Finished pieces are kept in build/joint/pieces under a name made from the piece, joint/'s files and the compiled drives, so a stopped run goes on where it was. Any change makes new names."""
    kind, drive, stream, x, names, off = a; j = json.dumps([kind, drive, stream, x.__dict__ if isinstance(x, play.Strike) else x, names, off]); env = {**os.environ, 'RTIMEOUT': '1500'}; key = hashlib.sha256((state_of() + drives() + j).encode()).hexdigest()[:20]; f = OLD / f'{key}.json'
    if f.exists(): return json.loads(f.read_text())
    r = sp.run([str(TOP / 'bin/light'), sys.executable, '-B', '-m', 'independent.commercial.joint.cases.report', 'piece', j], cwd=HERE.parents[3], env=env, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f'a piece failed: {j}\n{r.stderr[-1500:]}')
    z = r.stdout.splitlines()[-1]; OLD.mkdir(parents=True, exist_ok=True); q = f.with_suffix(f'.{os.getpid()}'); q.write_text(z); q.replace(f); return json.loads(z)


def everything(todo, jobs, say):
    out = dict(fault=[], healthy=[], overload=[])
    with cf.ThreadPoolExecutor(min(jobs, 4)) as ex:
        for k, f in enumerate(cf.as_completed([ex.submit(small, a) for a in todo])): kind, r, s = f.result(); out[kind].extend(r); say(f'{k + 1}/{len(todo)} {kind} {s:.0f} s', flush=True)
    return out['fault'], out['healthy'], out['overload']


def compare_layers(stream='development', machines=3, healthy=1, jobs=4, out=None, say=print, only=''):
    """The same faults on the same machines, each time with one protection taken away."""
    before = state_of(); t = time.time(); chosen = [o for o in layers.OFF if o == 'nothing' or not only or o in only.split(';')]; todo = [('fault', 'image', stream, s, layers.CASES[a:a + 11], off) for s in play.moving(stream, machines) for off in chosen for a in (0, 11)] + [('healthy', 'image', stream, i, None, off) for i in range(2000, 2000 + healthy) for off in chosen]
    F, H, _ = everything(todo, jobs, say); order = {n: i for i, n in enumerate(layers.CASES)}; F.sort(key=lambda r: (list(layers.OFF).index(r['off']), order[r['case']], r['machine'])); H.sort(key=lambda r: (r['off'], r['machine'], r['job']))
    d = dict(made=dict(layers=True, moving=True, drive='image', stream=stream, machines=machines, healthy_machines=healthy, files=before + (' and then changed while it ran' if state_of() != before else ''), command='independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report ' + ' '.join(sys.argv[1:]), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), seconds=round(time.time() - t)), faults=F, healthy=H)
    return write(json.loads(json.dumps(tidy(d), default=float)), out or f'layers-{stream}')


far = lambda r: r['outcome'] in ('not stopped', 'missed', 'error') or (r.get('wrong_mm') or 0) > scoring.LIMIT_MM


def layer_summary(rows, healthy):
    """Only runs that are usable with nothing taken away AND with the layer taken away are compared, pair by pair."""
    ok = lambda r: r['outcome'] not in ('not tested', 'spoiled', 'error'); K = lambda r: (r['case'], r['machine']); base = {K(r): r for r in rows if r['off'] == 'nothing' and ok(r)}; out = {}
    for off in [o for o in layers.OFF if any(r['off'] == o for r in rows)]:
        v = {K(r): r for r in rows if r['off'] == off and ok(r) and K(r) in base}; worse = [k for k, r in v.items() if far(r) and not far(base[k])]; better = [k for k, r in v.items() if not far(r) and far(base[k])]; more = [(r.get('wrong_mm') or r.get('off_path_mm') or 0) - (base[k].get('wrong_mm') or base[k].get('off_path_mm') or 0) for k, r in v.items()]
        h = [r for r in healthy if r['off'] == off]; out[off] = dict(runs=len(v), far=sum(far(r) for r in v.values()), worse=len(worse), worse_machines=len({k[1] for k in worse}), better=len(better), worse_cases=dict(collections.Counter(k[0] for k in worse).most_common()), better_cases=dict(collections.Counter(k[0] for k in better).most_common()), mean_more_mm=st.mean(more) if more else None, most_more_mm=top(more), peak_v=top([r['peak_v'] for r in v.values()]), healthy_stopped=sum(r['stopped'] for r in h), healthy_runs=len(h), lost=len(base) - len(v))
    return out


def layer_table(d):
    m, s = d['made'], d['summary']; L = ['# What gets worse when one protection is taken away', '', f"{len(layers.CASES)} faults, {m['machines']} machines of the {m['stream']} stream, {'all in motion when the fault struck' if m.get('moving') else 'two of them standing still when the fault struck'}, the same for every row. Drive: level 1, the maker's control source with our additions, **executed**. Everything around it is **OUR SIMULATION**. Made {m['made_utc']} with joint/ files `{m['files']}`.", '', f"    {m['command']}", '', *patched(m),
        f"**Bad**: not stopped, not noticed while the hand left its path, or over {scoring.LIMIT_MM:.0f} mm of wrong motion. **Turned bad**: fine with everything in place, bad without this layer.", '', '| Taken away | Bad runs | Turned bad | On how many machines | Got better | Faults that turned bad | More wrong motion, mean, mm | Most, mm | Highest branch voltage, V | Healthy runs stopped |', '|---|---:|---:|---:|---:|---|---:|---:|---:|---:|']
    for off, v in s.items(): L.append(f"| {off} | {v['far']} of {v['runs']} | {v['worse']} | {v['worse_machines']} | {v['better']} | {', '.join(f'{a} {b}' for a, b in v['worse_cases'].items()) or '-'} | {num(v['mean_more_mm'])} | {num(v['most_more_mm'])} | {num(v['peak_v'])} | {str(v['healthy_stopped']) + ' of ' + str(v['healthy_runs']) if v['healthy_runs'] else 'not run'} |")
    b = [f"{off}: {', '.join(f'{a} {n}' for a, n in v['better_cases'].items())}" for off, v in s.items() if v['better']]
    return '\n'.join(L + ['', 'Got better without the layer: ' + ('; '.join(b) or 'nothing') + '.', '', f"A layer that changes nothing here is not useless: these are {len(layers.CASES)} faults, one moment a machine, and one or two faults at a time. Distances after a joint was not stopped have no upper end, so means with such runs only say 'much worse'.", ''])


def make(drive='image', stream='development', machines=8, healthy=14, only='', jobs=4, out=None, say=print, when='random'):
    names = [n for n in CASES if n in layers.CASES or 'minus switch' in n] if only == 'main' else [n for n, c in CASES.items() if only.lower() in n.lower() or only.lower() in c.group.lower()] if only else list(LEVEL0) if drive == 'chip' else list(CASES); before = state_of(); t = time.time(); size = 3 if drive == 'chip' else 14      # level 0 needs about 30 s a run
    todo = [('fault', drive, stream, s, names[a:a + size], 'nothing') for s in (play.few if drive == 'chip' else play.fastest if when == 'fastest' else play.strikes)(stream, machines) for a in range(0, len(names), size)] if machines else []; todo += [('healthy', drive, stream, i, j, 'nothing') for i in range(1000, 1000 + healthy) for j in range(i % 3, len(work.WORK), 3)] if drive == 'chip' else [(k, drive, stream, i, None, 'nothing') for i in range(1000, 1000 + healthy) for k in ('healthy', *(('overload',) if i % 2 == 0 else ()))]      # level 0: every third job, one piece each      # other machines than the faults
    F, H, O = everything(todo, jobs, say)
    place = {n: i for i, n in enumerate(CASES)}; F.sort(key=lambda r: (place[r['case']], r['machine'])); H.sort(key=lambda r: (r['machine'], r['job']))
    m = play.machine(stream, 0); x = pick(drive)(m); label = x.label; x.close(); mixed = state_of() != before
    d = dict(made=dict(label=label, drive=drive, stream=stream, when=when, machines=len({r['machine'] for r in F}), healthy_machines=healthy, only=only, files=before + (' and then changed while it ran' if mixed else ''), command='independent/commercial/bin/heavy python3 -B -m independent.commercial.joint.cases.report ' + ' '.join(sys.argv[1:]), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), seconds=round(time.time() - t)), faults=F, healthy=H, overload=O)
    d = json.loads(json.dumps(tidy(d), default=float)); return write(d, out or f'{drive.replace(":", "-")}-{stream}' + ('-fastest' if when == 'fastest' else ''))


def renamed(r):
    """Rows from before the permission had a name of its own."""
    a = [[t, 'permission' if w == 'error 67' else n, w] for t, n, w in r.get('acts') or []]; return dict(r, acts=a, first='permission' if r.get('first_text') == 'error 67' else r.get('first')) if a else r


def patch(old, redo, why, sample=3, jobs=4, out=None, say=print):
    """After a repair that touches only some faults: runs those and the ones that are new in the list, puts them into the stored table, and plays `sample` other rows of every machine again. Those must come back digit for digit, or nothing is written."""
    d = json.loads(Path(old).read_text()); m = d['made']; lay, stream, drive = m.get('layers'), m['stream'], m['drive']; t = time.time(); have = list(dict.fromkeys(r['case'] for r in d['faults'])); todo = []; K = lambda r: (r.get('off', 'nothing'), r['case'], r['machine']); base = {K(r): renamed(r) for r in d['faults']}
    st = {s.unit: s for s in ([*play.mixed(stream, m['machines'])] if lay else play.few(stream, m['machines']) if drive == 'chip' else play.strikes(stream, m['machines']))}; units = sorted({r['machine'] for r in d['faults']} | (set(st) if drive == 'chip' else set())); offs = list(layers.OFF) if lay else ['nothing']; every = layers.CASES if lay else list(LEVEL0) if drive == 'chip' else have if len(have) < 5 else list(CASES); size = 3 if drive == 'chip' else 7; again = []
    for u in units:
        for off in offs:
            new = [n for n in every if n in redo or (off, n, u) not in base]; new = [n for n in new if n in every]; rest = [n for n in every if n not in new]; g = random.Random(f'{u} {off}'); check = g.sample(rest, min(len(rest), sample if off == 'nothing' else 0)); again += [(off, n, u) for n in check]; names = new + check
            todo += [('fault', drive, stream, st[u], names[a:a + size], off) for a in range(0, len(names), size)]
    F, _, _ = everything(todo, jobs, say); F = {K(r): r for r in json.loads(json.dumps(tidy(F), default=float))}; bad = [(k, x, base[k][x], F[k].get(x)) for k in again for x in base[k] if x not in ('acts', 'off') and F[k].get(x) != base[k][x]]
    if bad: raise SystemExit(f'{len(bad)} values of rows that should not have changed did change, nothing written: {bad[:5]}')
    base.update(F); order = {n: i for i, n in enumerate(every if lay else CASES)}; d['faults'] = sorted(base.values(), key=lambda r: (offs.index(r.get('off', 'nothing')), order[r['case']], r['machine']))
    d['made'] = dict(m, machines=len(units), patched=dict(why=why, files=state_of(), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), seconds=round(time.time() - t), new_rows=len(F) - len(again), replayed=len(again), cases=[n for n in every if n in redo or n not in have]))
    return write(d, out or Path(old).stem)


def patched(m):
    p = m.get('patched'); return [f"**Repaired {p['made_utc']}** with files `{p['files']}`: {p['why']} {p['new_rows']} rows were run anew ({'; '.join(p['cases']) or 'a new row of the table'}). The others are from the first run. {p['replayed']} of them, drawn at random, were played again with the repaired files and came back digit for digit.", ''] if p else []


def write(d, out):
    is_layers = d['made'].get('layers'); d['summary'] = tidy(json.loads(json.dumps((layer_summary if is_layers else summary)(d['faults'], d['healthy']), default=float))); OUT.mkdir(exist_ok=True)
    for suffix, text in (('.json', json.dumps(d, indent=0)), ('.md', (layer_table if is_layers else table)(d))): p = OUT / (out + suffix); q = p.with_suffix('.tmp'); q.write_text(text + '\n'); q.replace(p)
    return d, OUT / out


def twin(stream, say=print):
    """Level 1 on exactly the machines, moments and values of the level 0 table, then the two side by side -> levels-STREAM.json and .md."""
    A = json.loads((OUT / f'level0-{stream}.json').read_text()); names = list(dict.fromkeys(r['case'] for r in A['faults'])); n = A['made']['machines']
    todo = [('fault', 'image', stream, s, names[a:a + 7], 'nothing') for s in play.few(stream, n - 1) for a in range(0, len(names), 7)] + [('healthy', 'image', stream, i, j, 'nothing') for i, j in dict.fromkeys((r['machine'], work.WORK.index(r['job'])) for r in A['healthy'])]; F, H, _ = everything(todo, 4, say); k = lambda r: (r['case'], r['machine']); y = {k(r): r for r in tidy(F)}; rows = []
    for r in A['faults']: q = y[k(r)]; rows.append(dict(case=r['case'], machine=r['machine'], phase=r['phase'], level0=[r['outcome'], r.get('first'), r.get('noticed_ms'), r.get('moved_mm'), r.get('wrong_mm')], level1=[q['outcome'], q.get('first'), q.get('noticed_ms'), q.get('moved_mm'), q.get('wrong_mm')], same_values=r['values'] == q['values'] and r['t'] == q['t']))
    h = {(r['machine'], r['job']): r for r in H}; d = dict(stream=stream, made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), files=[A['made']['files'], state_of()], rows=rows, healthy=[dict(machine=r['machine'], job=r['job'], state=r['state'], level0=[r['stopped'], r.get('off_plan_mm')], level1=[h[r['machine'], r['job']]['stopped'], h[r['machine'], r['job']].get('off_plan_mm')]) for r in A['healthy']]); d = json.loads(json.dumps(tidy(d), default=float))
    (OUT / f'levels-{stream}.json').write_text(json.dumps(d, indent=0) + '\n'); (OUT / f'levels-{stream}.md').write_text(levels_table(d) + '\n'); print(levels_table(d)); return d


def levels_table(d):
    r = d['rows']; ok = [x for x in r if 'not tested' not in (x['level0'][0], x['level1'][0]) and 'spoiled' not in (x['level0'][0], x['level1'][0])]; same = sum(x['level0'][0] == x['level1'][0] for x in ok); who = sum(x['level0'][1] == x['level1'][1] for x in ok); gap = [abs(x['level0'][3] - x['level1'][3]) for x in ok if x['level0'][0] == x['level1'][0] == 'stopped']
    L = [f"# Level 0 against level 1: same outcome in {same} of {len(ok)} fault runs", '', f"The maker's compiled firmware on the maker's processor model (level 0) and the same patched source compiled for this computer (level 1), both **executed**, on the same machines, moments and fault values. The joint around them is **OUR SIMULATION**, the same for both, so agreement says nothing about friction or motor data. Stream {d['stream']}, made {d['made_utc']}.", '',
         f"The same part acted first in {who} of {len(ok)}. Where both stopped, the hand's movement differs by {num(mid(gap))} mm in the middle and {num(top(gap))} mm at most.", '', '| Fault | Machine | Outcome 0 / 1 | First to act 0 / 1 | Noticed, ms | Moved, mm |', '|---|---:|---|---|---:|---:|']
    L += [f"| {x['case']} | {x['machine']}, {x['phase']} | {x['level0'][0]} / {x['level1'][0]} | {x['level0'][1] or 'nobody'} / {x['level1'][1] or 'nobody'} | {num(x['level0'][2])} / {num(x['level1'][2])} | {num(x['level0'][3])} / {num(x['level1'][3])} |" for x in r]; h = d['healthy']
    return '\n'.join(L + ['', f"Healthy work: stopped at level 0 in {sum(x['level0'][0] for x in h)} and at level 1 in {sum(x['level1'][0] for x in h)} of {len(h)} runs. Furthest from the plan: {num(top([x['level0'][1] for x in h if x['level0'][1] is not None]))} and {num(top([x['level1'][1] for x in h if x['level1'][1] is not None]))} mm.", ''])


PAGE = TOP.parents[1] / 'docs/independent-commercial/topics/VIRTUALJOINT.md'
KINDS_ = {'motor angle': 'Motor angle sensor', 'current': 'Current sensor', 'voltage': 'Wrong voltage', 'program': 'Drive program', 'messages': 'Messages', 'supply': 'Supply', 'machine': 'Hot winding', 'slipped while off': 'Joint sensor slipped while off', 'brake in the way': 'Brake closes or stays closed', 'pairs': 'Two or three at once', 'during a stop': 'During a planned stop', 'stop parts': 'Stop parts', 'joint sensors': 'Joint sensors'}
get = lambda name: json.loads((OUT / f'{name}.json').read_text())
row_ = lambda *a: '| ' + ' | '.join(map(str, a)) + ' |'


def runs(stream='confirmation'):
    """Every fault once: the repaired drive's table, and the one fault that only the older library can play. `library` marks that one."""
    return [r for r in get(f'level1-{stream}')['faults'] if r['outcome'] != 'not tested'] + [dict(r, library='older') for r in get(f'believed-{stream}')['faults']]


def blocks():
    """name -> text of every table in VIRTUALJOINT.md, from the stored runs alone."""
    F = runs(); q = lambda v, o: sum(r['outcome'] == o for r in v); out = {}; g = lambda v, k: [r[k] for r in v if r['outcome'] == 'stopped' and r.get(k) is not None]
    def lines(rows, name):
        s = [r for r in rows if r['outcome'] == 'stopped']; return row_(name, len({r['case'] for r in rows}), len(rows), len(s), sum(r['wrong_mm'] <= scoring.LIMIT_MM for r in s), q(rows, 'not stopped'), q(rows, 'missed'), q(rows, 'no effect'), pair([mid(g(rows, 'past_plan_mm')), top(g(rows, 'past_plan_mm'))]), pair([mid(g(rows, 'beyond_healthy_mm')), top(g(rows, 'beyond_healthy_mm'))]))
    L = ['| Kind of fault | Faults | Runs | Stopped | Of these within 25 mm | Not stopped | Unnoticed, off its path | No effect | Past the plan, mm | Beyond a healthy stop, mm |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for title, pick in (('Nobody asked for a stop', lambda n: n not in ALONE and not ordered(n)), ('A planned stop was ordered', lambda n: n not in ALONE and ordered(n))):
        v = [r for r in F if pick(r['case'])]; L.append(lines(v, f'**{title}, all**')); L += [lines([r for r in v if r['group'] == k], n) for k, n in KINDS_.items() if any(r['group'] == k for r in v)]
    v = [r for r in F if r['case'] in ALONE]; L.append(row_('**Nothing left to hold the arm**', len({r['case'] for r in v}), len(v), q(v, 'stopped'), '-', q(v, 'not stopped'), q(v, 'missed'), q(v, 'no effect'), 'arm falls', 'arm falls')); out['kinds'] = '\n'.join(L)
    fast = get('fastest-confirmation')['faults']; u = three(fast)['itself']; v = three([r for r in F if r['case'] in {q['case'] for q in fast}])['itself']; x, y, z = (three(F)[k] for k in ('itself', 'ordered', 'falls'))
    out['points'] = '\n'.join([f"- **When nobody asked for a stop, the joint stopped itself in {x['stopped']:,} of {x['runs']:,} runs.** In {x['near']:,} of those the wrong motion stayed within {scoring.LIMIT_MM:.0f} mm. {x['missed']} runs went unnoticed, {x['not_stopped']} were noticed but not stopped, and {x['no_effect']} had no visible effect.", f"- **At top speed downwards the stops are much longer.** {u['faults']} of these faults were also struck at that moment. {u['stopped']} of {u['runs']} runs stopped, but only {u['near']} within {scoring.LIMIT_MM:.0f} mm. At random moments the same faults gave {v['near']}.", f"- **When a part of the stop system or a joint sensor was broken and a planned stop was ordered, {y['stopped']} of {y['runs']} stops still worked.** We ordered those stops, so they do not show that anybody noticed the fault. The broken part itself was noticed in only {y['noticed']}.", f"- **When nothing is left that could hold the arm, it falls:** {z['runs'] - z['stopped']} of {z['runs']} such runs were not stopped or not even noticed."])
    names = [n for n in layers.CASES + ['frozen, brake minus switch stuck on', 'brake minus switch stuck on'] if any(r['case'] == n for r in fast)]; L = ['| Fault | Random moment: stopped | Beyond a healthy stop, mm | Top speed downwards: stopped | Beyond a healthy stop, mm |', '|---|---:|---:|---:|---:|']; two = lambda v: pair([mid(g(v, 'beyond_healthy_mm')), top(g(v, 'beyond_healthy_mm'))])
    both = [(n, [r for r in F if r['case'] == n], [r for r in fast if r['case'] == n]) for n in names]; L += [row_(n, f"{q(a, 'stopped')} of {len(a)}", two(a), f"{q(b, 'stopped')} of {len(b)}", two(b)) for n, a, b in sorted(both, key=lambda x: -(top(g(x[2], 'beyond_healthy_mm')) or 0.))[:10]]; out['fastest'] = '\n'.join(L)
    miss = {}
    for r in F:
        if r['outcome'] == 'missed' and r['case'] not in ALONE: miss.setdefault(r['case'], []).append(r['off_path_mm'])
    L = ['| Fault that nobody noticed | Machines, of 16 | Hand off its path, middle / worst, mm |', '|---|---:|---:|'] + [row_(n, len(v), pair([mid(v), top(v)])) for n, v in sorted(miss.items(), key=lambda x: -max(x[1]))]; out['missed'] = '\n'.join(L)
    L = ['| Broken part, then a planned stop | Stopped, of 16 | Broken part noticed, of 16 | Beyond a healthy stop, middle / worst, mm |', '|---|---:|---:|---:|']
    for n in dict.fromkeys(r['case'] for r in F if ordered(r['case']) and r['group'] in ('stop parts', 'joint sensors') and r['case'] not in ALONE): v = [r for r in F if r['case'] == n]; L.append(row_(n, q(v, 'stopped'), sum(bool(r.get('first')) for r in v), two(v)))
    out['ordered'] = '\n'.join(L)
    A, M = get('layers-selection')['summary'], get('layers-moving-selection'); B = M['summary']; count = len({r['machine'] for r in M['faults'] if r['off'] == 'nothing' and r['outcome'] != 'spoiled'}); n = lambda s, k: '-' if k not in s else f"{s[k]['worse']} of {s[k]['runs']}, on {s[k]['worse_machines']}" if k != 'nothing' else f"bad already: {s[k]['far']} of {s[k]['runs']}"
    out['layers'] = '\n'.join([f'| Taken away | {count} moving machines: runs that turned bad, on how many machines | 3 machines, two of them at rest |', '|---|---:|---:|'] + [row_(k[0].upper() + k[1:], n(B, k), n(A, k)) for k in layers.OFF if k in A])
    d = get('levels-confirmation'); r = d['rows']; gap = [abs(w['level0'][3] - w['level1'][3]) for w in r if w['level0'][0] == w['level1'][0] == 'stopped']; h = d['healthy']
    out['levels'] = '\n'.join(['| Compared | Result |', '|---|---|', row_('Same outcome', f"{sum(w['level0'][0] == w['level1'][0] for w in r)} of {len(r)} fault runs"), row_('Same part acted first', f"{sum(w['level0'][1] == w['level1'][1] for w in r)} of {len(r)}"), row_('Hand movement differs by', f'{num(mid(gap))} mm in the middle, {num(top(gap))} mm at most'), row_('Healthy runs stopped', f"{sum(w['level0'][0] for w in h)} and {sum(w['level1'][0] for w in h)} of {len(h)}")])
    H = get('level1-confirmation')['summary']['healthy']; c = H['contact']; out['healthy'] = '\n'.join(['| Work | Runs | Seconds of real work | Machines stopped | At most, exact 95 % limit |', '|---|---:|---:|---:|---:|'] + [row_(n, c[k]['runs'], num(c[k]['active_s']), f"{c[k]['machines']['bad']} of {c[k]['machines']['machines']}", f"{100 * c[k]['machines']['at_most']:.0f} %") for k, n in (('free', 'Free motion and holding'), ('contact', 'Somebody or something pushes'))])
    return out


def fill(text):
    for n, b in blocks().items():
        a, z = f'<!-- {n} -->', f'<!-- /{n} -->'
        if text.count(a) != 1 or text.count(z) != 1: raise ValueError(f'the page has no place for {n}')
        text = text[:text.index(a) + len(a)] + '\n' + b + '\n' + text[text.index(z):]
    return text


def compare(a, b):
    """Row by row: only runs of the same fault, machine and moment."""
    A, B = (json.loads(Path(p).read_text()) for p in (a, b)); k = lambda r: (r['case'], r['machine'], r['t'], tuple(r['values'])); y = {k(r): r for r in B['faults']}; both = [(r, y[k(r)]) for r in A['faults'] if k(r) in y]; gone = [sum(z['outcome'] == 'not tested' for z in v) for v in zip(*both)] or [0, 0]; both = [(p, q) for p, q in both if 'not tested' not in (p['outcome'], q['outcome'])]
    print(f"{A['made']['drive']} against {B['made']['drive']}: {len(both)} runs in common, same outcome in {sum(p['outcome'] == q['outcome'] for p, q in both)}. Refused by the first {gone[0]}, by the second {gone[1]}: left out here, so say so beside any score")
    for p, q in both:
        u, v = p.get('beyond_healthy_mm'), q.get('beyond_healthy_mm')
        if p['outcome'] != q['outcome'] or u is not None and v is not None and abs(u - v) > 5: print(f"  {p['case']} | machine {p['machine']} {p['phase']}: {p['outcome']} / {q['outcome']}, first {p.get('first')} / {q.get('first')}, beyond {num(u)} / {num(v)} mm")


if __name__ == '__main__':
    if sys.argv[1:2] == ['compare']: compare(*sys.argv[2:4]); sys.exit()
    if sys.argv[1:2] == ['piece']: a = json.loads(sys.argv[2]); a[3] = play.Strike(**a[3]) if isinstance(a[3], dict) else a[3]; print(json.dumps(tidy(piece(a)), default=float)); sys.exit()
    if sys.argv[1:2] == ['twin']: twin(sys.argv[2]); sys.exit()
    if sys.argv[1:2] == ['page']: q = PAGE.with_suffix('.tmp'); q.write_text(fill(PAGE.read_text())); q.replace(PAGE); sys.exit()
    if sys.argv[1:2] == ['again']: f = Path(sys.argv[2]); write(json.loads(f.read_text()), f.stem); sys.exit()
    if sys.argv[1:2] == ['patch']:                                 # patch OLD.json 'case; case' 'why, one sentence.' [rows a machine to play again] [jobs]
        a = sys.argv[2:]; d, f = patch(a[0], [n.strip() for n in a[1].split(';') if n.strip()], a[2], *(int(x) for x in a[3:5])); print(f"{f}.md and .json"); sys.exit()
    lay = sys.argv[1:2] == ['layers']
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); add = p.add_argument; add('--drive', default='image'); add('--stream', default='development', choices=('development', 'selection', 'confirmation')); add('--machines', type=int, default=8); add('--healthy', type=int, default=0 if lay else 14); add('--only', default=''); add('--when', default='random', choices=('random', 'fastest')); add('--jobs', type=int, default=4); add('--out')
    if lay: a = vars(p.parse_args(sys.argv[2:])); a = {k: a[k] for k in ('stream', 'machines', 'healthy', 'jobs', 'out', 'only')}; d, f = compare_layers(**a); print(layer_table(d)); sys.exit()
    d, f = make(**vars(p.parse_args())); print(f"{f}.md and .json, {d['made']['seconds']} s"); print('\n'.join(table(d).split('\n')[:3]))
