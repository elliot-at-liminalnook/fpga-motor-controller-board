"""The tables of topics/WHOLELEG.md, from the stored results only. Not part of the results' stamp, so wording can change without a new run. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.wholeleg.page          fills the page
    python3 -B -m independent.commercial.studies.wholeleg.page show     prints the tables"""
import json, sys
import numpy as np
from scipy.stats import beta
from . import body as B, rig as R
from .study import EACH, OUT, SHORT, WHOLE, native
WAYS = ('cut later',)


def load(name): return json.loads((OUT / f'{name}.json').read_text())
def ended(r):
    """'rocks': nothing is past the edge of the foot, but the lean still swings by over half a degree. 'tipping': not down yet when the run ended, but the centre of mass is on its way past heel or toe."""
    if r['fell'] or (r['error'] and r.get('sunk_mm', 0) > 100): return 'fell'
    if r['error']: return 'error'
    return 'tipping' if not R.FOOT[0] < r['reach_mm'] < R.FOOT[1] else 'stands' if r['drift_deg'] < .5 else 'rocks'
def mid(x, d=0):
    """middle / worst"""
    x = sorted(v for v in x if v is not None); return '-' if not x else f'{np.median(x):.{d}f} / {x[-1]:.{d}f}'
def least(bad, n): return 100 * float(beta.ppf(.95, bad + 1, n - bad)) if bad < n else 100.      # exact: the share of legs that is at most bad, 95 % sure
NICE = {'drive program frozen': 'Drive program frozen', 'strong wrong voltage': 'Strong wrong voltage', 'motor angle sensor slipped': 'Motor angle sensor slipped', 'gear slips': 'Gear slips', 'brake does not grip': 'Brake does not grip, then a planned stop', 'strong wrong voltage, output stage ignores off': 'Strong wrong voltage, stage ignores off', 'robot computer silent': 'Robot computer silent', 'battery lost': 'Battery lost', 'planned stop': 'Planned stop, nothing broken'}
SAY = {'as the joint': 'Faulty joint brakes, 10 ms later the branch is cut and all brake', 'never cut': 'Only the faulty joint brakes, the others keep balance', 'all brakes, never cut': 'One wire closes all three brakes', 'let go': 'No brake, only switched off'}


def table(name='fault-confirmation', sound='well-confirmation'):
    """The tables of topics/WHOLELEG.md, from the stored results only -> {marker: text}. Legs are counted, never runs: three faults on one leg are one leg."""
    R_ = load(name)['rows']; up = [r for r in R_ if r['job'] != 'swing' and r['case'] != 'run up']; out = {}; J = B.JOINTS; legs = lambda x: len({r['leg'] for r in x}); up_ = ('stands', 'rocks')
    def worst(x):
        """Each leg by its worst end -> [legs that always stood, rocked at least once, fell at least once]."""
        e = {}; [e.setdefault(r['leg'], set()).add(ended(r)) for r in x]; f = sum(not v <= set(up_) for v in e.values()); k = sum(v <= set(up_) and 'rocks' in v for v in e.values()); return [len(e) - f - k, k, f]
    head = 'Legs | Stood | Rocked | Fell |'
    t = [f'| Fault | Joint | {head} Below the plan, mm | Below a planned stop, mm |', '|---|---|---:|---:|---:|---:|---:|---:|']
    for c in ('planned stop', *EACH, *WHOLE):
        for j in range(3) if c in EACH else (None,):
            x = [r for r in up if r['case'] == c and r['joint'] == j and r['stop'] == 'as the joint']; ok = [r for r in x if ended(r) in up_]; t.append(f"| {NICE[c]} | {'all' if j is None else J[j]} | {legs(x)} | " + ' | '.join(map(str, worst(x))) + f" | {mid(r['below_plan_mm'] for r in ok)} | {mid(r['below_stop_mm'] for r in ok) if c != 'planned stop' else '-'} |")
    out['faults'] = '\n'.join(t); t = [f'| How it stops | Failed joint | {head} At most, % fall | Hip below the plan, mm | Closest to the edge of the foot, mm |', '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for s in ('as the joint', *WAYS, 'let go'):
        for j in range(3):
            x = [r for r in up if r['case'] in (SHORT if s != 'let go' else SHORT[:1]) and r['joint'] == j and r['stop'] == s]; ok = [r for r in x if ended(r) in up_]; w = worst(x); edge = sorted(r['edge_mm'] for r in ok); t.append(f"| {SAY[s]} | {J[j]} | {legs(x)} | " + ' | '.join(map(str, w)) + f" | {least(w[2], sum(w)):.0f} | {mid(r['below_plan_mm'] for r in ok)} | " + (f'{np.median(edge):.0f} / {edge[0]:.0f}' if edge else '-') + ' |')
    out['stops'] = '\n'.join(t); sw = [r for r in R_ if r['job'] == 'swing' and r['case'] in (*EACH, *WHOLE) and r['stop'] == 'as the joint']; t = ['| Fault while the leg swings | Legs | Runs | Foot off the plan, mm | Foot past a planned stop, mm |', '|---|---:|---:|---:|---:|']
    for c in (*EACH, *WHOLE): x = [r for r in sw if r['case'] == c]; t.append(f"| {NICE[c]} | {legs(x)} | {len(x)} | {mid(r['foot_off_plan_mm'] for r in x)} | {mid(r['foot_beyond_stop_mm'] for r in x)} |")
    out['swing'] = '\n'.join(t); H = load(sound)['rows']; t = ['| Healthy job | Legs | Stopped for no reason | Fell | Hardest gear load, N\u00b7m | Highest current, A | Largest lean, degrees |', '|---|---:|---:|---:|---:|---:|---:|']
    for j in R.JOBS: x = [r for r in H if r['job'] == j]; y = [r for r in x if 'gear_nm' in r]; t.append(f"| {j} | {legs(x)} | {sum(r['stopped'] for r in x)} | {sum(bool(r.get('fell')) for r in x)} | {mid(max(r['gear_nm']) for r in y)} | {mid(max(r['peak_a']) for r in y)} | {mid((r['tilt_deg'] for r in y), 1) if j != 'swing' else 'held'} |")
    out['healthy'] = '\n'.join(t); D = load('drop-development')['rows']; t = ['| Falls from, mm | Legs | Fell | Passed a watcher limit | A joint furthest from its plan, rad | Hardest gear load, N\u00b7m | Highest current, A | Floor pushes with, N |', '|---:|---:|---:|---:|---:|---:|---:|---:|']
    for d in sorted({r['drop_mm'] for r in D}): x = [r for r in D if r['drop_mm'] == d]; y = [r for r in x if 'gear_nm' in r]; t.append(f"| {d:.0f} | {legs(x)} | {sum(bool(r.get('fell')) or 'gear_nm' not in r for r in x)} | {sum(r['most_track'] > .10 or r['most_fast'] > R.LEG['fast'] or r['most_cross'] > .065 for r in y)} | {mid((1e-3 * max(r['off_plan_mrad']) for r in y), 3)} | {mid(max(r['gear_nm']) for r in y)} | {mid(max(r['peak_a']) for r in y)} | {mid(r['floor_n'] for r in y)} |")
    out['drops'] = '\n'.join(t); return out


def facts(name='fault-confirmation', sound='well-confirmation'):
    """The numbers the text of the page quotes, each from the stored results."""
    R_ = load(name)['rows']; up = [r for r in R_ if r['job'] != 'swing' and r['case'] in SHORT]; ed = lambda s, l: min(r['edge_mm'] for r in up if r['stop'] == s and r['joint'] == 1 and r['leg'] == l); ls = sorted({r['leg'] for r in up}); H = load(sound)['rows']; bad = {r['leg'] for r in H if r['stopped']}
    fallen = lambda s: sorted({r['leg'] for r in up if r['stop'] == s and ended(r) not in ('stands', 'rocks')}); return dict(knee_legs=len(ls), knee_further_from_the_edge_uncut=sum(ed('never cut', l) > ed('as the joint', l) for l in ls), fell={s: fallen(s) for s in ('as the joint', *WAYS)}, healthy_legs=len({r['leg'] for r in H}), stopped_legs=len(bad), stopped_at_most=round(least(len(bad), len({r['leg'] for r in H}))), seconds=round(sum(r['seconds'] for r in H)), spoiled=[r['leg'] for r in R_ if r['case'] == 'run up'])


def fill(text, t):
    """The page with the text between <!-- name --> and the next <!-- end --> replaced by table `name`. Every table must have its place."""
    for k, v in t.items():
        a = text.index(f'<!-- {k} -->') + len(f'<!-- {k} -->'); b = text.index('<!-- end -->', a); text = text[:a] + '\n' + v + '\n' + text[b:]
    return text
def page(): p = native.TOP.parents[1] / 'docs/independent-commercial/topics/WHOLELEG.md'; p.write_text(fill(p.read_text(), table()))
def show(*a): [print(f'<!-- {k} -->\n{v}\n<!-- end -->\n') for k, v in table(*a).items()]


if __name__ == '__main__': show() if 'show' in sys.argv else page()
