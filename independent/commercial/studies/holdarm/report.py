"""Tables of topics/HOLDARM.md, from the stored rows. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.holdarm.report          writes the tables into the page, between its <!-- name --> marks"""
import json, math, re, statistics as st
from pathlib import Path
from ...joint.cases.scoring import exact
from . import parts, study
R = Path(__file__).resolve().parent / 'results'; PAGE = Path(__file__).resolve().parents[4] / 'docs/independent-commercial/topics/HOLDARM.md'; PICK = 'second gear with its own brake'
SHORT = {study.OLD: 'Old board', study.NEW: 'Handover only', PICK: 'Handover + second gear with brake'}


BAD = ('falls', 'error', 'carries on')                             # what a stop must never end in


def rows(what, stream='confirmation'):
    f = R / f'{what}-{stream}.jsonl'; return [label(json.loads(l)) for l in f.read_text().splitlines()] if f.exists() else []


def label(r):
    """One label set right when read, for every way alike: nobody noticed, the drive still runs, and the hand stayed within FELL_MM of the UNDISTURBED run. That is joint/'s class 'missed', not a fall:
    the arm finished its planned move, and study.measure() had counted the whole move as 'beyond a healthy stop'. Found on the confirmation rows; no rule of the board was changed."""
    c = (study.ADDED | study.CASES).get(r.get('case'))
    if r.get('outcome') in ('falls', 'held') and not (c and not math.isnan(c.ask_stop)) and 'into_ms' not in r and not r.get('log') and r.get('powered') and r['off_path_mm'] <= study.FELL_MM: r['outcome'] = 'missed'
    return r


mid = lambda v: '-' if not v else f'{st.median(v):.0f} / {max(v):.0f}'
def count(v):
    c = [r['outcome'] for r in v if r['outcome'] != 'spoiled']; f = c.count('falls') + c.count('error'); on = c.count('carries on'); return (f'{f} of {len(c)}' + (f' ({on} went on working)' if on else '')) if c else '-'


def holding():
    """One line a fault: how many arms fell, and how far the held ones went."""
    v = rows('hold'); L = ['| What breaks | Old board: arms that fell | Handover only: fell | Hand moved further than a healthy stop, mm | With the second gear and brake: fell | Hand moved further, mm |', '|---|---:|---:|---:|---:|---:|']
    same = lambda c: math.isnan((study.ADDED | study.CASES)[c].ask_stop)      # nobody ordered a stop, so there is no handover: the program is the old one, bit for bit (test_other_stops_are_untouched)
    for c in [*study.HOLDING, *study.ADDED]:
        g = {w: [r for r in v if r['case'] == c and r['way'] == w and r['outcome'] != 'not possible'] for w in SHORT}
        if not any(g.values()): continue
        far = lambda w: mid([r['beyond_mm'] for r in g[w] if r['outcome'] in ('held', 'works on')]); L.append(f"| {c[0].upper() + c[1:]} | {count(g[study.OLD])} | {('as old' if c in study.HOLDING else '-') if same(c) and not g[study.NEW] else count(g[study.NEW])} | {far(study.NEW)} | {count(g[PICK])} | {far(PICK)} |")
    return '\n'.join(L)


def inside():
    """Drive faults planted inside a handover, apart for a good brake and for a dead one. Time until the drive is off, movement beyond the healthy stop."""
    v = rows('window'); L = ['| Drive fault inside a handover | Good brake: arm fell | Drive off after, ms: middle / worst | Hand further, mm: worst | Brake dead, drive keeps the arm: drive off after, ms, both arrangements | Fell, handover only | Fell, with the second gear and brake |', '|---|---:|---:|---:|---:|---:|---:|']
    for c in study.WINDOW:
        g = [r[study.NEW] for r in v if r['case'] == c and r['into_ms'] < 300]; d = [r for r in v if r['case'] == c and r['into_ms'] > 300]; off = [r[w]['off_ms'] for r in d for w in (study.NEW, PICK) if w in r]; on = off.count(None); fell = lambda w: f"{sum(r[w]['outcome'] == 'falls' for r in d)} of {len(d)}"
        if g: L.append(f"| {c[0].upper() + c[1:]} | {sum(x['outcome'] == 'falls' for x in g)} of {len(g)} | {mid([x['off_ms'] for x in g if x['off_ms'] is not None])} | {max(x['beyond_mm'] for x in g):.0f} | {mid([x for x in off if x is not None])}{f', {on} stay on' if on else ''} | {fell(study.NEW)} | {fell(PICK)} |")
    return '\n'.join(L)


def ways():
    d = json.loads((R / 'compare.json').read_text()); L = ['| After the gears | Mass, kg | Published price | Torque at the joint, N·m | Grips after, ms | Coupling breaks: hand drops, mm, middle / 9 in 10 / worst | Held within 100 mm, coupling breaks | Held within 100 mm, gear slips | Peak on the holder, N·m |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for n, r in d['ways'].items():
        w = parts.WAYS.get(n, {}); c, g = r['coupling broken'], r['gear slips']; usd = r.get('price') or {0.: '0', None: 'ask'}.get(r['usd'], f"${r['usd'] or 0:.0f}"); N = d['made']['machines']; far = lambda x: 'never stops' if x['rests'] < .5 * N or r is d['ways']['nothing after the gears'] else f"{x['middle_mm']:.0f} / {x['nine_in_ten_mm']:.0f} / {x['worst_mm']:.0f}"
        L.append(f"| {n[0].upper() + n[1:]} | {r['kg'] or 0:.1f} | {usd} | {format(w['nm'], '.0f') if 'nm' in w else '-'} | " + (f"{1e3 * w['grip_s'][0]:.0f} to {1e3 * w['grip_s'][1]:.0f}" if 'grip_s' in w else '-') + f" | {far(c)} | {c['stays']} of {N} | {g['stays']} of {N} | {c['holder_peak_nm']:.0f} |")
    return '\n'.join(L)


def whole():
    v = [r for r in rows('all') if r['way'] == PICK and r['outcome'] not in ('not possible', 'spoiled')]
    if not v: return 'Not run yet.'
    g = {}
    for r in v: g.setdefault(r['group'], []).append(r)
    L = ['| Kind of fault | Runs | Faults | Arm fell | Nobody noticed | Then hand off its path by at most, mm | Held arms: hand moved further than a healthy stop, mm: middle / worst |', '|---|---:|---:|---:|---:|---:|---:|'] + [f"| {k[0].upper() + k[1:]} | {len(x)} | {len({r['case'] for r in x})} | {sum(r['outcome'] in BAD for r in x)} | {sum(r['outcome'] in ('works on', 'missed') for r in x)} | {max([r['off_path_mm'] for r in x if r['outcome'] in ('works on', 'missed')], default=0):.0f} | {mid([r['beyond_mm'] for r in x if r['outcome'] == 'held'])} |" for k, x in g.items()]
    return '\n'.join(L)


def short():
    """The sentences with numbers at the top of the page."""
    v = rows('hold'); of = lambda w, cs: [r for r in v if r['way'] == w and r['case'] in cs and r['outcome'] not in ('spoiled', 'not possible')]; bad = lambda g: sum(r['outcome'] in BAD for r in g); L = []
    if not v: return 'Not run yet.'
    c = ('brake does not grip',); o, n = of(study.OLD, c), of(study.NEW, c); h = [r['beyond_mm'] for r in n if r['outcome'] == 'held']
    L.append(f"- **A brake that does not grip:** the arm fell on {bad(o)} of {len(o)} machines with the old board and on {bad(n)} of {len(n)} with the careful handover. The hand sank {mid(h)} mm (middle / worst), then the drive had it again.")
    c = [x for x in study.HOLDING if 'sensor frozen' not in x]; o, p = of(study.OLD, c), of(PICK, c); x = limits(c)[PICK]; L.append(f"- **Eight ways to break the holding part, with a second gear and brake on the arm's side:** the arm fell in {bad(p)} of {len(p)} runs. With the old board it fell, or ignored the stop, in {bad(o)} of {len(o)}. By machine: {x['bad']} of {x['machines']} let the arm fall at least once, so between {100 * x['at_least']:.1f} and {100 * x['at_most']:.0f} % of such machines may (exact limits, 95 %).")
    c = ('gear slips, joint angle sensor frozen',); p = of(PICK, c); L.append(f"- **Still open:** a slipping gear while the arm's angle sensor is frozen. Nobody sees the arm sink: {bad(p)} of {len(p)} fell even with the second holder.")
    s = [r for r in rows('stops') if r['way'] == study.NEW]; g = [r for r in s if r['held_by'] == 'let go']; L.append(f"- **Healthy planned stops:** the handover ended well on {len(g)} of {len(s)} machines. The hand went at most {max(r['beyond_mm'] for r in s):.1f} mm further. The drive stays on for {mid([r['off_ms'] for r in g])} ms (middle / worst) instead of 45.")
    k = [r for r in rows('work') if r.get('seconds')]
    if k: L.append(f"- **Healthy work with the second brake fitted:** {sum(r['stopped'] for r in k)} of {len(k)} runs were stopped, on {len({r['machine'] for r in k if r['stopped']})} of {len({r['machine'] for r in k})} machines, in {sum(r['seconds'] for r in k):.0f} simulated seconds. That is far too little to promise a low rate.")
    wild = 'current limit lost and wild orders'; quiet = ('motor angle sensor frozen', 'motor angle sensor slipped', 'current sensors read too little')
    w = [(r['case'], r[k]) for r in rows('window') for k in (study.NEW, PICK) if k in r]; u = [x['off_ms'] for c, x in w if c not in (wild, *quiet)]; y = [x for c, x in w if c == wild]; z = [x['off_ms'] for c, x in w if c in quiet]; assert None not in u and all(x['off_ms'] is not None for x in y)
    L.append(f"- **It does not protect a broken drive:** {len(w)} runs had a drive fault planted inside a handover. Eight of the twelve kinds stop the drive's pulses or answers, and there it was off within {max(u):.0f} ms, every time. A lost current limit was caught where it pushed, otherwise the drive let go as planned: off within {max(x['off_ms'] for x in y):.0f} ms. Three kinds show nothing while the arm stands still. There the drive was off when the handover ended, {max(x for x in z if x is not None):.0f} ms at the latest, or it went on holding an arm whose brake was dead ({z.count(None)} runs).")
    return '\n'.join(L)


def cost():
    w, a = parts.WAYS[PICK], parts.WAYS['second gear, ATO 3.2 N.m brake']; return '\n'.join(['| Extra part for one joint | Mass, kg | Price |', '|---|---:|---|', '| Second REV gear kit, 15:1 | 0.58 | $100 |', '| mayr ROBA-servostop Cobot size 80: 4 N·m, grips in 20 ms (catalogue pp. 8 and 10) | 0.52 | ask the maker |', f"| **Sum** | **{w['kg']:.2f}** | **$100 + the brake** |", f"| The same with a cheaper, slower brake (ATO, 3.2 N·m) | {a['kg']:.2f} | ${a['usd']:.0f} |"])


def tables(): return dict(short=short(), holding=holding(), inside=inside(), ways=ways(), cost=cost(), whole=whole())


def limits(cases=None):
    """Exact limits by machine for the sentence in the page: machines on which at least one holding fault let the arm fall."""
    v = [r for r in rows('hold') if r['case'] in (cases or study.HOLDING)]; return {w: exact(sum(any(r['outcome'] in BAD for r in v if r['way'] == w and r['machine'] == m) for m in {r['machine'] for r in v if r['way'] == w}), len({r['machine'] for r in v if r['way'] == w})) for w in SHORT if any(r['way'] == w for r in v)}


def main():
    s = PAGE.read_text()
    for n, t in tables().items():
        s, k = re.subn(rf'<!-- {n} -->.*?<!-- /{n} -->', lambda m: f'<!-- {n} -->\n{t}\n<!-- /{n} -->', s, flags=re.S)
        if k != 1: raise SystemExit(f'the page has no place for {n}')
    PAGE.write_text(s); print(limits())


if __name__ == '__main__': main()
