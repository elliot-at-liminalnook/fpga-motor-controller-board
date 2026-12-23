"""From runs to the stored numbers the page quotes. SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.watchmore.numbers piece 0      healthy work of fresh machines in the small model, pieces 0 to 31, under a minute each
    bin/light ... numbers small       all pieces -> results/hours.json (false stops) and results/sweep.json (drifted force sensor, stiffer grease)
    bin/light ... numbers score       rows of `study score` -> results/score.json
    bin/light ... numbers dev         development recordings: what each rule adds, results/dev.json
    bin/light ... numbers agree       small model against the big one, results/agree.json
    bin/light ... numbers page        prints the tables of the page"""
import collections, hashlib, json, math, os, sys, time
import numpy as np
from ...joint.cases import scoring, work
from . import offline, quick, rules as R, runs, study
RES = study.RESULTS; chosen = lambda: json.loads((RES / 'chosen.json').read_text())['rules']; NAMES = R.RULES
HOURS0 = dict(development=20000, confirmation=30000)                # machine numbers for the small model
# what one press on "drifted" or "greasy" means
DRIFT = (0., 1., 2., 3., 4., 6., 8.); FRICTION = (1., 1.25, 1.5, 2., 3.)


def save(name, d): RES.mkdir(exist_ok=True); (RES / f'{name}.json').write_text(json.dumps(d, indent=0, default=float) + '\n')
def stamp(): return dict(made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), joint_files=study.joint_files(), rules=chosen())


def _part(a): stream, first, n, c, k = a; return [(u, h, f.tolist(), x.tolist(), off, today) for u, h, f, x, off, today in quick.hours(stream, first, n, c, **k)]


def tally(rows):
    """Machines are counted, not hours. The rate limit follows from the share of machines: -ln(1-p) / hours of each."""
    n, h = len(rows), sum(r[1] for r in rows); out = dict(machines=n, hours=h, ended_by_todays_board=sum(r[5] for r in rows))
    for k, name in enumerate(NAMES): out[name] = dict(scoring.exact(sum(r[2][k] for r in rows), n), nearest=max(r[3][k] for r in rows), nearest_99=float(np.quantile([r[3][k] for r in rows], .99)))
    x = scoring.exact(sum(any(r[2]) for r in rows), n); return dict(out, any=dict(x, per_hour_at_most=-math.log1p(-x['at_most']) / (h / n)))


MACHINES, DAYS, SWEPT = 1000, 60, 160                              # healthy hours: machines, minutes each. Sweep: machines, 4 minutes each, the same machines for every value
def pieces(): return [('hours', i, 50) for i in range(0, MACHINES, 50)] + [(k, x, SWEPT) for k, xs in (('drift', DRIFT), ('friction', FRICTION)) for x in xs]


def piece(k):
    """One piece of the small model's work, under a minute on one core. Kept in build/ under the checksum of rules and model, so a stopped job can go on."""
    kind, x, n = pieces()[k]; c = chosen(); d = R.OUT / ('small-' + hashlib.sha256(json.dumps(c, sort_keys=True).encode() + b''.join((R.HERE / f).read_bytes() for f in ('quick.c', 'quick.py', 'rules.c', 'rules.h'))).hexdigest()[:12]); f = d / f'{k}.json'
    if not f.exists():
        rows = _part(('confirmation', HOURS0['confirmation'] + x, n, c, dict(days=DAYS))) if kind == 'hours' else _part(('confirmation', HOURS0['confirmation'] + 5000, n, c, {kind: x}))
        d.mkdir(parents=True, exist_ok=True); t = f.with_suffix('.part'); t.write_text(json.dumps(rows, default=float)); os.replace(t, f)
    return kind, x, n, json.loads(f.read_text())


def small():
    """All pieces -> results/hours.json and results/sweep.json"""
    g = NAMES.index('force and motor torque disagree'); rows, out = [], dict(stamp(), drift=[], friction=[])
    for k in range(len(pieces())):
        kind, x, n, r = piece(k)
        if kind == 'hours': rows += r; continue
        out[kind].append(dict(value=x, hours=sum(a[1] for a in r), gap=scoring.exact(sum(a[2][g] for a in r), n), other=scoring.exact(sum(any(b for k, b in enumerate(a[2]) if k != g) for a in r), n)))
    save('hours', dict(stamp(), what='healthy work in quick.c, fresh machines', **tally(rows), stopped=[[r[0], [NAMES[k] for k, f in enumerate(r[2]) if f]] for r in rows if any(r[2])])); save('sweep', out)


def replay(H, c, times=200, seed=1):
    """Recorded healthy readings of the big model with fresh force sensor and voltage errors, `times` draws each. Shows what the sensors' errors can do. The mechanics, the people and the drive stay the recorded ones."""
    g = np.random.default_rng(seed); stops = collections.Counter(); secs = 0.; hit = set()
    for r, h in H:
        n = len(h) if not r['stopped'] else int(np.searchsorted(h[:, 0], (r['at_s'] or 0) - 2e-3)); h = h[:n]
        for _ in range(times):
            x = h.copy(); F = x[:, 6]; x[:, 6] = F * (1 + .005 * g.uniform(-1, 1)) + 1.2 * g.uniform(-1, 1) * F / 100 * (1 - abs(F) / 100) + .4 * g.uniform(-1, 1) + .02 * g.standard_normal(n); x[:, 2] += .1 * g.standard_normal() + .02 * g.standard_normal(n); x[:, 18] += .3 * g.uniform(-1, 1)
            f, _n = R.over(x, c); secs += n * 1e-3
            for k, i in enumerate(f):
                if i >= 0: stops[NAMES[k]] += 1; hit.add((r['machine'], NAMES[k]))
    return dict(hours=secs / 3600, machines=len({r['machine'] for r, _ in H}), runs=len(H), draws=times, stops=dict(stops), machines_hit=sorted(hit))


def drifted(H, c, offs=(-6., -4., -2., 2., 4., 6.)):
    """The recorded healthy readings of the big model with a force sensor whose zero is off by so many N.m. -> machines the force rule would stop."""
    g = NAMES.index('force and motor torque disagree'); out = []
    for o in offs:
        hit = set()
        for r, h in H:
            x = h[:len(h) if not r['stopped'] else int(np.searchsorted(h[:, 0], (r['at_s'] or 0) - 2e-3))].copy(); x[:, 6] += o
            if len(x) and R.over(x, c)[0][g] >= 0: hit.add(r['machine'])
        out.append(dict(off_nm=o, stopped=len(hit), machines=len({r['machine'] for r, _ in H})))
    return out


TIGHT = (dict(gap=1.5, gap_share=.15, gap_acc=.05, gap_sum=1.), dict(gap=2., gap_share=.2, gap_acc=.08, gap_sum=1.))      # limits healthy work does come close to, so that the two models can be compared at all


def agree(d):
    """Is the small model as close to an alarm as the big one? Same development machines, jobs and states. The maker's code is executed only in the big one."""
    _, H = offline.load(d); g, q = NAMES.index('force and motor torque disagree'), NAMES.index('torque far from the plan'); H = [x for x in H if not x[0]['stopped']]; out = dict(stamp(), directory=d.name, runs=len(H), machines=len({r['machine'] for r, _ in H}), limits=[])
    for t in TIGHT:
        c = {**t, 'torque': chosen()['torque']}; a = np.array([R.over(h, c)[1] for _, h in H]); b = np.array([quick.run(quick.joint(quick.machine('development', r['machine'], r['state'])), c, *quick.job(r['job']))['near'] for r, _ in H])
        out['limits'].append(dict(t, correlation=float(np.corrcoef(a[:, g], b[:, g])[0, 1]), big_99=float(np.quantile(a[:, g], .99)), small_99=float(np.quantile(b[:, g], .99)), big_most=float(a[:, g].max()), small_most=float(b[:, g].max()), torque_big=float(a[:, q].max()), torque_small=float(b[:, q].max())))
    save('agree', out); return out


def frozen_force(H, c, seed=2):
    """The force sensor freezes at a random moment of healthy work: how often does the new rule stop the joint? A frozen sensor is a broken sensor, so this stop is wanted by some and a nuisance to others."""
    g = np.random.default_rng(seed); n = stopped = 0
    for r, h in H:
        if r['stopped']: continue
        i = int(g.integers(200, len(h) - 200)); x = h.copy(); x[i:, 6] = x[i, 6]; n += 1; stopped += R.over(x, c)[0][NAMES.index('force and motor torque disagree')] >= 0
    return dict(runs=n, stopped=stopped)


ALONE = {'force and motor torque disagree': ('gap',), 'torque far from the plan': ('torque',), 'drive volts are not the board volts': ('volts',), 'order jumps': ('jump',), 'order number stands still': ('same',), 'force far from the plan': ('force',), 'supply power unexplained': ('power',)}
TRIED = dict(force=45., power=60.)                                  # limits at which the two rules we dropped were still quiet, or nearly, on healthy development machines


def dev(d):
    """Development machines only: what each rule does alone, and what is lost without it."""
    F, H = offline.load(d); c = {**TRIED, **chosen()}; out = dict(stamp(), directory=d.name, tried=TRIED, fault_runs=len(F), fault_machines=len({f[1] for f in F}), healthy_runs=len(H), healthy_machines=len({r['machine'] for r, _ in H}), rules={}, sum_of_currents={})
    first = []
    for n, u, r, h, t in F:
        a, _ = offline.alarm(h, c, r['t']); end = r['noticed_ms'] if r['noticed_ms'] is not None else math.inf; first.append({k: v for k, v in a.items() if v < end - 1.})
    near = np.array([R.over(h if not r['stopped'] else h[:max(1, int(np.searchsorted(h[:, 0], (r['at_s'] or 0) - 2e-3)))], c)[1] for r, h in H])
    for name in NAMES:
        got = [k for k, a in enumerate(first) if name in a]; only = [k for k in got if min(first[k], key=first[k].get) == name and (len(first[k]) == 1 or sorted(first[k].values())[1] - first[k][name] > 5.)]; unseen = [k for k in got if F[k][2]['noticed_ms'] is None]
        out['rules'][name] = dict(limit={x: c.get(x) for x in ALONE[name]}, sooner=len(got), unseen_until_now=len(unseen), alone_or_5ms_sooner=len(only), faults=dict(collections.Counter(F[k][0] for k in only)), before_the_fault=sum(any(v < 0 for v in [a.get(name, 1)]) for a in first), nearest_healthy=float(near[:, NAMES.index(name)].max()))
    for n, u, r, h, t in F:
        if n in runs.AIMED[:4]:
            x = np.nonzero(abs(offline.phase_sum(t, n, r['values'], r['t'])) > 4.)[0]; out['sum_of_currents'].setdefault(n, []).append(None if not len(x) else 1e3 * float(t[0, x[0]] - r['t']))
    save('dev', out); return out


KEEP = ('outcome', 'first_text', 'noticed_ms', 'past_plan_mm', 'moved_mm', 'beyond_healthy_mm', 'wrong_mm', 'off_path_mm', 'peak_a')


def score(d):
    c = chosen(); pairs, healthy = [], []
    for f in sorted(d.glob('f*.json')):
        for a, b in json.loads(f.read_text())['rows']: pairs.append(dict(case=a['case'], machine=a['machine'], job=a['job'], state=a['state'], t=a['t'], phase=a.get('phase'), values=a['values'], repeated=b['repeated'], early=b['early'], today={k: a.get(k) for k in KEEP}, more={k: b.get(k) for k in KEEP}))
    _, H = offline.load(d)
    for r, h in H:
        n = len(h) if not r['stopped'] else int(np.searchsorted(h[:, 0], (r['at_s'] or 0) - 2e-3)); f, near = R.over(h[:n], c); healthy.append(dict(machine=r['machine'], job=r['job'], state=r['state'], seconds=n * 1e-3, today=r['why'] if r['stopped'] else None, new=[NAMES[k] for k, i in enumerate(f) if i >= 0], near=near.round(3).tolist(), off_plan_mm=r.get('off_plan_mm')))
    m = collections.defaultdict(lambda: [0, 0])
    for r in healthy: m[r['machine']][0] += r['today'] is not None; m[r['machine']][1] += bool(r['new'])
    save('score', dict(stamp(), directory=d.name, faults=pairs, healthy=healthy, healthy_summary=dict(runs=len(healthy), hours=sum(r['seconds'] for r in healthy) / 3600, today=scoring.exact(sum(a > 0 for a, _ in m.values()), len(m)), new=scoring.exact(sum(b > 0 for _, b in m.values()), len(m))), replay=replay(H, c), drifted=drifted(H, c), frozen_force=frozen_force(H, c)))


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'piece': [piece(int(k)) for k in sys.argv[2:]]
    elif a == 'small': small()
    elif a == 'dev': print(json.dumps(dev(sorted(R.OUT.glob('dev2-*'), key=lambda p: p.stat().st_mtime)[-1]), indent=1))
    elif a == 'agree': print(json.dumps(agree(sorted(R.OUT.glob('dev2-*'), key=lambda p: p.stat().st_mtime)[-1]), indent=1))
    elif a == 'score': score(sorted(R.OUT.glob('score-*'), key=lambda p: p.stat().st_mtime)[-1])
    elif a == 'page':
        from . import page
        print(page.everything())
