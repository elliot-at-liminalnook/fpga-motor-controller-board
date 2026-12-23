"""The tables of topics/WHOLELEG.md, from the stored results only. Not part of the results' stamp, so wording can change without a new run. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.wholeleg.page          fills the page
    python3 -B -m independent.commercial.studies.wholeleg.page show     prints the tables"""
import json, sys
import numpy as np
from scipy.stats import beta
from . import body as B, rig as R
from .study import EACH, OUT, SHORT, WAYS, WHOLE, native


def load(name): return json.loads((OUT / f'{name}.json').read_text())
def ended(r):
    """'rocks': nothing is past the edge of the foot, but the lean still swings by over half a degree. 'tipping': not down yet when the run ended, but the centre of mass is on its way past heel or toe."""
    if r['fell'] or (r['error'] and r.get('sunk_mm', 0) > 100): return 'fell'
    if r['error']: return 'error'
    return 'tipping' if not R.FOOT[0] < r['reach_mm'] < R.FOOT[1] else 'stands' if r['still'] or r['drift_deg'] < .5 else 'rocks'
def mid(x, d=0): x = sorted(v for v in x if v is not None); return '-' if not x else f'{np.median(x):.{d}f} / {x[-1]:.{d}f}'
def least(bad, n): return 100 * float(beta.ppf(.95, bad + 1, n - bad)) if bad < n else 100.      # exact: the share of legs that is at most bad, 95 % sure
NICE = {'drive program frozen': 'Drive program frozen', 'strong wrong voltage': 'Strong wrong voltage', 'motor angle sensor slipped': 'Motor angle sensor slipped', 'gear slips': 'Gear slips', 'brake does not grip': 'Brake does not grip, then a planned stop', 'strong wrong voltage, output stage ignores off': 'Strong wrong voltage, stage ignores off', 'robot computer silent': 'Robot computer silent', 'battery lost': 'Battery lost', 'planned stop': 'Planned stop, nothing broken'}
SAY = {'as the joint': 'Faulty joint brakes, 10 ms later the branch is cut and all brake', 'never cut': 'Only the faulty joint brakes, the others keep balance', 'all brakes, never cut': 'One wire closes all three brakes', 'let go': 'No brake, only switched off'}


def table(name='fault-confirmation', sound='well-confirmation'):
    """The tables of topics/WHOLELEG.md, from the stored results only -> {marker: text}."""
    R_ = load(name)['rows']; up = [r for r in R_ if r['job'] != 'swing' and r['case'] != 'run up']; out = {}; J = B.JOINTS; legs = lambda x: len({r['leg'] for r in x}); count = lambda x, *k: sum(ended(r) in k for r in x); say = lambda x: [str(count(x, 'stands')), str(count(x, 'rocks')), str(count(x, 'fell', 'tipping')) + (f", {count(x, 'error')} broke off" if count(x, 'error') else '')]
    t = ['| Fault | Joint | Legs | Stands | Still rocks after 3 s | Fell or going over | Hip sinks, mm | Leans further than in a planned stop, degrees |', '|---|---|---:|---:|---:|---:|---:|---:|']
    for c in ('planned stop', *EACH, *WHOLE):
        for j in range(3) if c in EACH else (None,):
            x = [r for r in up if r['case'] == c and r['joint'] == j and r['stop'] == 'as the joint']; ok = [r for r in x if ended(r) in ('stands', 'rocks')]; t.append(f"| {NICE[c]} | {'all' if j is None else J[j]} | {legs(x)} | " + ' | '.join(say(x)) + f" | {mid(r['below_stop_mm'] for r in ok) if c != 'planned stop' else mid(r['below_plan_mm'] for r in ok)} | {mid(r['tilt_beyond_deg'] for r in ok)} |")
    out['faults'] = '\n'.join(t); t = ['| How it stops | Joint that failed | Runs | Stands | Still rocks after 3 s | Fell or going over | Hip sinks, mm | Leans further than in a planned stop, degrees | Closest to the edge of the foot, mm (middle / worst) |', '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for s in ('as the joint', *WAYS, 'let go'):
        for j in range(3):
            x = [r for r in up if r['case'] in (SHORT if s != 'let go' else SHORT[:1]) and r['joint'] == j and r['stop'] == s]; ok = [r for r in x if ended(r) in ('stands', 'rocks')]; edge = sorted(r['edge_mm'] for r in ok); t.append(f"| {SAY[s]} | {J[j]} | {len(x)} | " + ' | '.join(say(x)) + f" | {mid(r['below_stop_mm'] for r in ok)} | {mid(r['tilt_beyond_deg'] for r in ok)} | " + (f'{np.median(edge):.0f} / {edge[0]:.0f}' if edge else '-') + ' |')
    out['stops'] = '\n'.join(t); sw = [r for r in R_ if r['job'] == 'swing' and r['case'] in (*EACH, *WHOLE) and r['stop'] == 'as the joint']; t = ['| Fault while the leg swings | Runs | Foot past a planned stop, mm |', '|---|---:|---:|']
    for c in (*EACH, *WHOLE): x = [r for r in sw if r['case'] == c]; t.append(f"| {NICE[c]} | {len(x)} | {mid(r['foot_beyond_stop_mm'] for r in x)} |")
    out['swing'] = '\n'.join(t); H = load(sound)['rows']; t = ['| Healthy job | Legs | Stopped | Fell | Hardest gear load, N\u00b7m | Highest current, A | Largest lean, degrees |', '|---|---:|---:|---:|---:|---:|---:|']
    for j in R.JOBS: x = [r for r in H if r['job'] == j]; y = [r for r in x if 'gear_nm' in r]; t.append(f"| {j} | {legs(x)} | {sum(r['stopped'] for r in x)} | {sum(bool(r.get('fell')) for r in x)} | {mid(max(r['gear_nm']) for r in y)} | {mid(max(r['peak_a']) for r in y)} | {mid((r['tilt_deg'] for r in y), 1)} |")
    out['healthy'] = '\n'.join(t); D = load('drop-development')['rows']; t = ['| Falls from, mm | Legs | Fell | Fastest joint, rad/s | Furthest off its path, rad | Hardest gear load, N\u00b7m | Floor pushes with, N |', '|---:|---:|---:|---:|---:|---:|---:|']
    for d in sorted({r['drop_mm'] for r in D}): x = [r for r in D if r['drop_mm'] == d]; y = [r for r in x if 'gear_nm' in r]; t.append(f"| {d:.0f} | {legs(x)} | {sum(bool(r.get('fell')) or 'gear_nm' not in r for r in x)} | {mid((r['most_fast'] for r in y), 1)} | {mid((r['most_track'] for r in y), 3)} | {mid(max(r['gear_nm']) for r in y)} | {mid(r['floor_n'] for r in y)} |")
    out['drops'] = '\n'.join(t); return out


def fill(text, t):
    """The page with the text between <!-- name --> and the next <!-- end --> replaced by table `name`. Every table must have its place."""
    for k, v in t.items():
        a = text.index(f'<!-- {k} -->') + len(f'<!-- {k} -->'); b = text.index('<!-- end -->', a); text = text[:a] + '\n' + v + '\n' + text[b:]
    return text
def page(): p = native.TOP.parents[1] / 'docs/independent-commercial/topics/WHOLELEG.md'; p.write_text(fill(p.read_text(), table()))
def show(*a): [print(f'<!-- {k} -->\n{v}\n<!-- end -->\n') for k, v in table(*a).items()]


if __name__ == '__main__': show() if 'show' in sys.argv else page()
