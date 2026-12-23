"""The tables of topics/WHOLELEG.md, from the stored results only. Not part of the results' stamp, so wording can change without a new run. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.wholeleg.page          fills the page
    python3 -B -m independent.commercial.studies.wholeleg.page show     prints the tables and the numbers the text quotes"""
import json, sys
import numpy as np
from scipy.stats import beta
from . import body as B, rig as R
from .study import EACH, HELD_ON, LOADS, OUT, SHORT, WHOLE, native
NICE = {'drive program frozen': 'Drive program frozen', 'strong wrong voltage': 'Strong wrong voltage', HELD_ON: 'Weak wrong voltage that neither "off" nor reset ends', 'motor angle sensor slipped': 'Motor angle sensor slipped', 'gear slips': 'Gear slips', 'brake does not grip': 'Brake does not grip, then a planned stop', 'robot computer silent': 'Robot computer silent', 'battery lost': 'Battery lost', 'planned stop': 'Planned stop, nothing broken'}
SAY = {'as the joint': 'Today: cut after 10 ms', 'cut later': 'Cut after 1 s', 'never cut': 'Never cut', 'let go': 'No brake, only switched off'}; UP = ('stands', 'rocks'); J = B.JOINTS; TWO = ('as the joint', 'cut later')


def load(name): return json.loads((OUT / f'{name}.json').read_text())
def ended(r):
    """One rule: a leg stands if its mean lean changed by less than half a degree in the last half second. 'rocks': by more. 'tipping': not down yet when the run ended, but the centre of mass is on its way past heel or toe."""
    if r['fell'] or (r['error'] and r.get('sunk_mm', 0) > 100): return 'fell'
    if r['error']: return 'error'
    return 'tipping' if not R.FOOT[0] < r['reach_mm'] < R.FOOT[1] else 'stands' if r['drift_deg'] < .5 else 'rocks'
def mid(x, d=0):
    """middle / worst"""
    x = sorted(v for v in x if v is not None); return '-' if not x else f'{np.median(x):.{d}f} / {x[-1]:.{d}f}'
def low(x, d=0): x = sorted(x); return f'{np.median(x):.{d}f} / {x[0]:.{d}f}' if x else '-'      # middle / smallest
def least(bad, n): return 100 * float(beta.ppf(.95, bad + 1, n - bad)) if bad < n else 100.      # exact: the share of legs that is at most bad, 95 % sure
def legs(x): return len({r['leg'] for r in x})
def worst(x):
    """Each leg by its worst end -> [legs that always stood, rocked at least once, fell at least once]."""
    e = {}; [e.setdefault(r['leg'], set()).add(ended(r)) for r in x]; f = sum(not v <= set(UP) for v in e.values()); k = sum(v <= set(UP) and 'rocks' in v for v in e.values()); return [len(e) - f - k, k, f]
def worst_runs(x): return [sum(ended(r) == 'stands' for r in x), sum(ended(r) == 'rocks' for r in x), sum(ended(r) not in UP for r in x)]
def three(x): return ' / '.join(map(str, worst(x))) if x else '-'
def standing(d): return [r for r in d['rows'] if r['job'] != 'swing' and r['case'] != 'run up']
def grid(*rows): return '\n'.join('| ' + ' | '.join(map(str, r)) + ' |' for r in rows)
def head(words, *names): return [*words, *names], ['---'] * len(words) + ['---:'] * len(names)


def table():
    """The tables of topics/WHOLELEG.md -> {marker: text}. Legs are counted, never runs: three faults on one leg are one leg."""
    out = {}; H = load('healthy')['rows']; t = [*head(['Healthy job'], 'Legs', 'Stopped for no reason', 'Then fell', 'First round, 24 other legs: stopped', 'Then fell', 'Hardest gear load, N\u00b7m', 'Highest current, A')]
    W, A = load('well-confirmation')['rows'], load('again')['rows']
    for j in R.JOBS: x = [r for r in H if r['job'] == j]; a = [r for r in A if r['job'] == j]; y = [r for r in x if not r['stopped']]; t.append([j, legs(x), sum(r['stopped'] for r in x), sum(ended(r) not in UP for r in x) if j != 'swing' else 'held', sum(r['stopped'] for r in W if r['job'] == j), sum(ended(r) not in UP for r in a) if j != 'swing' else 'held', mid(max(r['gear_nm']) for r in y), mid(max(r['peak_a']) for r in y)])
    out['healthy'] = grid(*t); d = load('faults'); up = standing(d); t = [*head(['Fault', 'Joint'], 'Legs', 'Today: stood / rocked / fell', 'Cut after 1 s: stood / rocked / fell', 'Hip below the plan, today, mm', 'Same, cut after 1 s, mm')]
    for c in ('planned stop', *EACH, *WHOLE):
        for j in range(3) if c in EACH else (None,):
            x = [[r for r in up if r['case'] == c and r['joint'] == j and r['stop'] == s] for s in TWO]; t.append([NICE[c], 'all' if j is None else J[j], legs(x[0]), *map(three, x), *(mid(r['below_plan_mm'] for r in y if ended(r) in UP) for y in x)])
    out['faults'] = grid(*t); t = [*head(['Failed joint', 'How it stops'], 'Legs', 'Stood / rocked / fell', 'At most, % fall', 'Closest to the edge of the foot, mm')]
    for j in range(3):
        for s in (*TWO, 'let go'): x = [r for r in up if r['case'] in (SHORT if s != 'let go' else SHORT[:1]) and r['joint'] == j and r['stop'] == s]; w = worst(x); t.append([J[j], SAY[s], legs(x), three(x), f'{least(w[2], sum(w)):.0f}', low([r['edge_mm'] for r in x if ended(r) in UP])])
    out['stops'] = grid(*t); t = [*head(['Joint'], 'Legs', 'Today: current at the end, A', 'Cut after 1 s: just before the cut, A', 'Same: at the end, A', 'Never cut: at the end, A', 'Never cut: legs over 40 A', 'Never cut: heat, W')]
    for j in range(3): x = {s: [r for r in up if r['case'] == HELD_ON and r['joint'] == j and r['stop'] == s] for s in (*TWO, 'never cut')}; a = lambda s, k: [r[k][j] for r in x[s]]; n = a('never cut', 'amps_end'); t.append([J[j], legs(x['never cut']), mid(a(TWO[0], 'amps_end')), mid(a('cut later', 'amps_before_cut')), mid(a('cut later', 'amps_end')), mid(n), sum(v is not None and v > 40 for v in n), mid(1.5 * R.data.heavy()['joint']['motor']['r_ohm'] * v * v for v in n if v is not None)])
    out['current'] = grid(*t); t = [*head(['What the leg carries'], 'Above the hip, kg', 'Legs', 'Stopped before the fault', 'Of those fell', 'Undisturbed: fell', 'Planned stop: stood / rocked / fell', 'Frozen knee, today', 'Frozen knee, cut after 1 s')]
    every = [dict(r, share=.5) for r in d['rows'] if r['job'] in ('stand', 'crouch')] + load('load')['rows']
    for share, text in ((.5, 'half of the body'), *((k / 100, v) for k, v in LOADS.items())):
        x = [r for r in every if r['share'] == share]; pick = lambda c, s, j=None: [r for r in x if r['case'] == c and r['stop'] == s and r['joint'] == j]; y, f = pick('run up', ''), pick('undisturbed', ''); down = lambda z: sum(ended(r) not in UP for r in z)
        t.append([text, f"{B.shape(share)['body']['m']:.1f}", legs(x), len(y), down(y), f'{down(f)} of {len(f)}', three(pick('planned stop', TWO[0])), *(three(pick(SHORT[0], s, 1)) for s in TWO)])
    out['load'] = grid(*t); t = [*head(['Fault while the leg swings'], 'Legs', 'Runs', 'Foot off the plan, mm', 'Foot past a planned stop, mm')]
    for c in (*EACH, *WHOLE): x = [r for r in d['rows'] if r['job'] == 'swing' and r['case'] == c and r['stop'] == TWO[0]]; t.append([NICE[c], legs(x), len(x), mid(r['foot_off_plan_mm'] for r in x), mid(r['foot_beyond_stop_mm'] for r in x)])
    out['swing'] = grid(*t); D = load('drops')['rows']; t = [*head([], 'Falls from, mm', 'Legs', 'Fell', 'Passed a watcher limit', 'A joint furthest from its plan, rad', 'Hardest gear load, N\u00b7m', 'Highest current, A', 'Floor pushes with, N')]
    for h in sorted({r['drop_mm'] for r in D}): x = [r for r in D if r['drop_mm'] == h]; y = [r for r in x if 'gear_nm' in r]; t.append([f'{h:.0f}', legs(x), sum(ended(r) not in UP for r in x), sum(r['most_track'] > .10 or r['most_fast'] > R.LEG['fast'] or r['most_cross'] > .065 for r in y), mid((1e-3 * max(r['off_plan_mrad']) for r in y), 3), mid(max(r['gear_nm']) for r in y), mid(max(r['peak_a']) for r in y), mid(r['floor_n'] for r in y)])
    out['drops'] = grid(*t); return out


def facts():
    """The numbers the text of the page quotes, each from the stored results."""
    d = load('faults'); up = [r for r in standing(d) if r['case'] in SHORT]; H = load('healthy')['rows']; A = load('again')['rows']; bad = {r['leg'] for r in H if r['stopped']}; ran = [r for r in d['rows'] if r['case'] == 'run up' and r['job'] != 'swing']; o = {}; down = lambda x: sorted({r['leg'] for r in x if ended(r) not in UP})
    for j in range(3):
        a, b = ([r for r in up if r['joint'] == j and r['stop'] == s] for s in TWO); near = lambda x, l: min(r['edge_mm'] for r in x if r['leg'] == l); ls = sorted({r['leg'] for r in a})
        o[J[j]] = dict(legs=len(ls), further_from_the_edge_cut_later=sum(near(b, l) > near(a, l) for l in ls), fell_today=down(a), fell_cut_later=down(b))
    land = [r for r in A if r['job'] == 'step down']; W = load('well-confirmation')['rows']; n = legs(H) + legs(W); both = len(bad) + legs([r for r in W if r['stopped']]); fell = len(down(land)) + len(down([r for r in H if r['job'] != 'swing'])); first = [r for r in load('fault-confirmation')['rows'] if r.get('stop') == 'all brakes, never cut' and r['joint'] == 1 and r['job'] != 'swing']; every = load('load')['rows']; knee = lambda s, k: [r for r in every if r['share'] == k / 100 and r['case'] == SHORT[0] and r['stop'] == s]
    return dict(o, standing_legs=legs(standing(d)) + len(ran), spoiled=[r['leg'] for r in ran], spoiled_fell=down(ran), healthy_legs=legs(H), stopped_legs=len(bad), stopped_at_most=round(least(len(bad), legs(H))), stopped_and_fell=down([r for r in H if r['stopped'] and r['job'] != 'swing']), fell_unstopped=down([r for r in H if not r['stopped'] and r['job'] != 'swing']), why=sorted({(r['job'], r['why']) for r in H if r['stopped']}), seconds=round(sum(r['seconds'] for r in H)),
                both_rounds=dict(legs=n, stopped=both, stopped_at_most=round(least(both, n)), landed_stopped=len(land) + sum(r['stopped'] for r in H if r['job'] == 'step down'), fell=fell, fell_at_most=round(least(fell, n))), first_round_wire=[len(down(first)), legs(first)], heavy_stopped={k: sorted({r['leg'] for r in every if r['share'] == k / 100 and (r['case'] == 'run up' or r['case'] == 'undisturbed' and r['noticed_ms'] is not None)}) for k in LOADS}, taken_for_a_stuck_clamp=[legs([r for r in up if r['case'] == HELD_ON and r['joint'] == j and r['stop'] == 'cut later' and any(w == 'clamp on without cause' and t < 1000 for t, _, w in r['log'])]) for j in range(3)], waits={w: worst_runs([r for r in load('waits-development')['rows'] if r['wait'] == w and r['joint'] == 1]) for w in (.3, 1., 2.)}, heavy_saved_and_lost=[len(set(down(knee(TWO[0], k))) - set(down(knee(TWO[1], k)))) for k in LOADS] + [len(set(down(knee(TWO[1], k))) - set(down(knee(TWO[0], k)))) for k in LOADS], again_landings=len(land), again_fell=down(land), again_fell_ms=sorted(round(r['fell_ms']) for r in land if r['fell']))


def fill(text, t):
    """The page with the text between <!-- name --> and the next <!-- end --> replaced by table `name`. Every table must have its place."""
    for k, v in t.items():
        a = text.index(f'<!-- {k} -->') + len(f'<!-- {k} -->'); b = text.index('<!-- end -->', a); text = text[:a] + '\n' + v + '\n' + text[b:]
    return text
def page(): p = native.TOP.parents[1] / 'docs/independent-commercial/topics/WHOLELEG.md'; p.write_text(fill(p.read_text(), table()))
def show():
    for k, v in table().items(): print(f'<!-- {k} -->\n{v}\n<!-- end -->\n')
    for k, v in facts().items(): print(k, v)


if __name__ == '__main__': show() if 'show' in sys.argv else page()
