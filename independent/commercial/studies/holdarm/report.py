"""Tables of topics/HOLDARM.md, from the stored rows. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.holdarm.report          writes the tables into the page, between its <!-- name --> marks"""
import json, math, re, statistics as st
from pathlib import Path
from ...joint.cases.scoring import exact
from . import parts, study
from .study import CASES, ADDED, FELL_MM, GEAR, HOLDING, LATE, LATER, NEW, OLD, PICK, TWO
R = Path(__file__).resolve().parent / 'results'; PAGE = Path(__file__).resolve().parents[4] / 'docs/independent-commercial/topics/HOLDARM.md'
BAD = ('falls', 'error', 'carries on')                             # what a stop must never end in
SKIP = ('spoiled', 'not possible', 'stopped early')                # says nothing about the fault. Counted and shown apart in false_stops()
FROZEN = 'gear slips, joint angle sensor frozen'
# Fittings nobody sells ready made, kg, all [est] from sizes: shaft with a 33 mm collar for a brake without hub (mayr catalogue pp. 8 and 9), aluminium brake plate, coupling to the gear's 1/2 inch hex output, bracket
cyl = lambda d, l, rho: math.pi / 4 * d * d * l * rho; STEEL, ALU = 7850., 2700.
FIT = dict(shaft=cyl(.033, .025, STEEL), plate=.09 * .09 * .008 * ALU, coupling=(math.pi / 4 * .03**2 - math.sqrt(3) / 2 * .0127**2) * .030 * STEEL, bracket=.15)


def fittings(name):
    """kg to add to the maker's masses, the same way for every holder. Belts already carry 0.45 kg of pulleys in parts.py."""
    return sum(FIT.values()) if name.startswith('second gear') else FIT['plate'] + FIT['bracket'] if 'brake on' in name or 'on a belt' in name else FIT['bracket'] if name.startswith(('ratchet', 'end stops')) else 0.


def rows(what, stream='confirmation'):
    f = R / f'{what}-{stream}.jsonl'; return [label(json.loads(l)) for l in f.read_text().splitlines()] if f.exists() else []


def label(r):
    """One label set right when read, for every way alike: nobody noticed, the drive still runs, and the hand stayed within FELL_MM of the UNDISTURBED run. That is joint/'s class 'missed', not a fall:
    the arm finished its planned move, and study.measure() had counted the whole move as 'beyond a healthy stop'."""
    c = (ADDED | CASES).get(r.get('case'))
    if r.get('outcome') in ('falls', 'held') and not (c and not math.isnan(c.ask_stop)) and 'into_ms' not in r and not r.get('log') and r.get('powered') and r['off_path_mm'] <= FELL_MM: r['outcome'] = 'missed'
    return r


mid = lambda v: '-' if not v else f'{st.median(v):.0f} / {max(v):.0f}'
bad = lambda g: sum(r['outcome'] in BAD for r in g)
big = lambda s: s[0].upper() + s[1:]
def of(v, way, cases): return [r for r in v if r['way'] == way and r['case'] in cases and r['outcome'] not in SKIP]
def count(v):
    f = sum(r['outcome'] in ('falls', 'error') for r in v); on = sum(r['outcome'] == 'carries on' for r in v); return (f'{f} of {len(v)}' + (f' ({on} went on working)' if on else '')) if v else '-'
def share(n, k):
    x = exact(n, k); return f"between {100 * x['at_least']:.0f} and {100 * x['at_most']:.0f} %" if n else f"at most {100 * x['at_most']:.0f} %"


def by_machine(v, way, cases):
    """(machines on which at least one of these faults let the arm fall, machines)"""
    g = of(v, way, cases); m = {r['machine'] for r in g}; return len({r['machine'] for r in g if r['outcome'] in BAD}), len(m)


same = lambda c: math.isnan((ADDED | CASES)[c].ask_stop)           # nobody ordered a stop, so there is no handover: the program is the old one, bit for bit (test_other_stops_are_untouched)


def holding():
    """One line a fault: how many arms fell, and how far the held ones went."""
    v = rows('hold'); L = ['| What breaks | Old board: arms that fell | Handover only | Second gear, both brakes at once | Second gear, both at once, then handover | Held by the second gear: hand further than a healthy stop, mm | The same from the fault itself, mm, worst |', '|---|---:|---:|---:|---:|---:|---:|']
    far = lambda g, k=None: [max(r['beyond_mm'], r.get('beyond_from_fault_mm') or 0.) if k else r['beyond_mm'] for r in g if r['outcome'] == 'held']           # an arm nobody stopped goes on with its planned move: 155 mm of that once stood here as if a held arm had sunk so far
    for c in [*HOLDING, *ADDED]:
        g = {w: of(v, w, (c,)) for w in (OLD, NEW, TWO, PICK)}
        if not any(g.values()): continue
        w = far(g[TWO], 1); L.append(f"| {big(c)} | {count(g[OLD])} | {count(g[NEW]) if g[NEW] else 'as old' if c in HOLDING and same(c) else '-'} | {count(g[TWO])} | {count(g[PICK])} | {mid(far(g[TWO]))} | {f'{max(w):.0f}' if w else '-'} |")
    return '\n'.join(L)


NAMES = {OLD: 'Old board', NEW: 'Handover only', LATE: 'Our first version: second brake waits', TWO: 'Second gear, both brakes at once', PICK: 'Second gear, both at once, then handover'}
def arm():
    """The holding part breaks at a random moment of a planned stop."""
    v = [r for r in rows('during') if r['group'] == 'arm']; cs = ['coupling broken', 'gear slips', 'brake lets go', LATER]; L = ['| Arrangement | ' + ' | '.join(big(c) + ', fell' for c in cs) + ' |', '|---|' + '---:|' * len(cs)]
    for w, n in NAMES.items():
        cell = []
        for c in cs: g = of(v, w, (c,)); h = [r['beyond_mm'] for r in g if r['outcome'] == 'held']; cell.append(f"{count(g)}{f', held {mid(h)} mm' if h else ''}" if g else '-')
        L.append(f'| {n} | ' + ' | '.join(cell) + ' |')
    return '\n'.join(L)


def inside():
    """Drive faults at a random moment of a planned stop. How long the drive stays on after the fault, and movement beyond the healthy stop."""
    v = rows('during'); L = ['| Drive fault at a random moment of a planned stop | Machines | Good brake: arms that fell, all three | Drive off after, ms, worst: handover only | second gear, both at once | with handover | Hand further, mm, worst of the three | Dead brake: fell, handover only | fell, second gear with handover |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    off = lambda g: '-' if not g else (f"{max([r['off_ms'] for r in g if r['off_ms'] is not None], default=0):.0f}" + (f", {n} stay on" if (n := sum(r['off_ms'] is None for r in g)) else ''))
    for c in study.WINDOW:
        g = {w: [r for r in of(v, w, (c,)) if r['group'] == 'drive'] for w in (NEW, TWO, PICK)}; d = {w: [r for r in of(v, w, (c,)) if r['group'] == 'drive, brake dead'] for w in (NEW, PICK)}; a = [r for x in g.values() for r in x]
        if a: L.append(f"| {big(c)} | {len({r['machine'] for r in a})} | {count(a)} | {off(g[NEW])} | {off(g[TWO])} | {off(g[PICK])} | {max(r['beyond_mm'] for r in a):.0f} | {count(d[NEW])} | {count(d[PICK])} |")
    return '\n'.join(L)


def ways():
    d = json.loads((R / 'compare.json').read_text()); L = ['| After the gears | Mass with fittings, kg (makers\' parts alone) | Published price, without fittings | Torque at the joint, N·m | Grips after, ms | Coupling breaks: hand drops, mm, middle / 9 in 10 / worst | Held within 100 mm, coupling breaks | Held within 100 mm, gear slips | Peak on the holder, N·m |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for n, r in d['ways'].items():
        w = parts.WAYS.get(n, {}); c, g = r['coupling broken'], r['gear slips']; usd = r.get('price') or {0.: '0', None: 'ask'}.get(r['usd'], f"${r['usd'] or 0:.0f}"); N = d['made']['machines']; far = lambda x: 'never stops' if x['rests'] < .5 * N or r is d['ways']['nothing after the gears'] else f"{x['middle_mm']:.0f} / {x['nine_in_ten_mm']:.0f} / {x['worst_mm']:.0f}"; kg = r['kg'] or 0
        L.append(f"| {big(n)} | {kg + fittings(n):.1f} ({kg:.1f}) | {usd} | {format(w['nm'], '.0f') if 'nm' in w else '-'} | " + (f"{1e3 * w['grip_s'][0]:.0f} to {1e3 * w['grip_s'][1]:.0f}" if 'grip_s' in w else '-') + f" | {far(c)} | {c['stays']} of {N} | {g['stays']} of {N} | {c['holder_peak_nm']:.0f} |")
    return '\n'.join(L)


def whole():
    v = [r for r in rows('all') if r['way'] == TWO and r['outcome'] not in SKIP]
    if not v: return 'Not run yet.'
    g = {}
    for r in v: g.setdefault(r['group'], []).append(r)
    L = ['| Kind of fault | Runs | Faults | Arm fell | Nobody noticed | Then hand off its path by at most, mm | Held arms: hand moved further than a healthy stop, mm: middle / worst |', '|---|---:|---:|---:|---:|---:|---:|'] + [f"| {big(k)} | {len(x)} | {len({r['case'] for r in x})} | {bad(x)} | {sum(r['outcome'] in ('works on', 'missed') for r in x)} | {max([r['off_path_mm'] for r in x if r['outcome'] in ('works on', 'missed')], default=0):.0f} | {mid([r['beyond_mm'] for r in x if r['outcome'] == 'held'])} |" for k, x in g.items()]
    f = {}
    for r in v:
        if r['outcome'] in BAD: f.setdefault(r['case'], []).append(r)
    n, m = by_machine(v, TWO, list(CASES)); L += ['', f"**What still falls:** {bad(v)} of {len(v)} runs, on {n} of {m} machines. " + '; '.join(f"{c} ({len(x)}" + ('' if all(r['outcome'] == 'falls' for r in x) else ', ' + ', '.join(sorted({r['outcome'] for r in x}))) + f", {min(r.get('beyond_mm') or 0 for r in x):.0f} to {max(r.get('beyond_mm') or 0 for r in x):.0f} mm)" for c, x in f.items()) + '.']
    return '\n'.join(L)


def false_stops():
    """Healthy work, old board against second gear, the same machines and jobs."""
    L = ['| Healthy work | Old board: runs stopped | on machines | With the second gear: runs stopped | on machines |', '|---|---:|---:|---:|---:|']
    for what, n in (('work', 'A mix of all jobs and states'), ('hard', 'Lifting fast against a 25 N push, cold'), ('first/hard-before-final-joint', 'The same on development machines, joint before its last changes')):
        v = rows(what, 'development' if 'first' in what else 'confirmation'); c = []
        for w in (OLD, TWO): g = [r for r in v if r['way'] == w]; c += [f"{sum(r['stopped'] for r in g)} of {len(g)}", f"{len({r['machine'] for r in g if r['stopped']})} of {len({r['machine'] for r in g})}"]
        L.append(f'| {n} | ' + ' | '.join(c) + ' |')
    return '\n'.join(L)


def short():
    """The sentences with numbers at the top of the page."""
    v, s = rows('hold'), rows('stops'); u = [r for r in rows('during') if r['group'] == 'arm']; L = []
    if not v: return 'Not run yet.'
    c = ('brake does not grip',); o, n = of(v, OLD, c), of(v, NEW, c); L.append(f"- **One brake, and it does not grip:** the arm fell on {bad(o)} of {len(o)} machines with the old board and on {bad(n)} of {len(n)} with the careful handover ({share(bad(n), len(n))} of such machines). The hand sank {mid([r['beyond_mm'] for r in n if r['outcome'] == 'held'])} mm (middle / worst).")
    l = of(u, NEW, (LATER,)); L.append(f"- **But only if the brake is dead when it is tested.** A brake that lets go 0.3 to 0.5 s after the order, when the drive has already gone, dropped {bad(l)} of {len(l)} arms."); d = [r for r in n if r['outcome'] in BAD]; has = lambda t: sum(any(t in w for _, w in r['log']) for r in d); L.insert(1, f"- **Why {len(d)} still fell:** {has('the drive pushes the arm away')} were pushed by a person, a table or a knock while the drive held them, and our board blamed the drive and switched it off. {has('load too small')} hung almost straight down, where the brake cannot be tested, and swung to the bottom.")
    x = {w: of(v, w, HOLDING) for w in (OLD, TWO, PICK)}; soft = bad(of(v, NEW, HOLDING)) + bad([r for r in x[OLD] if same(r['case'])]); a, b = by_machine(v, TWO, HOLDING); f = of(v, TWO, (FROZEN,))
    L.append(f"- **Nine ways to break the holding part, with a second gear and its own brake:** bad runs went from {bad(x[OLD])} of {len(x[OLD])} to {bad(x[TWO])} of {len(x[TWO])}. The software alone brings them to {soft}. Even so, {a} of {b} machines dropped the arm at least once ({share(a, b)} of such machines).")
    L.append(f"- **{bad(f)} of those {bad(x[TWO])} are one double fault:** a gear that slips while the arm's angle sensor is frozen, {bad(f)} of {len(f)}. Nobody sees the arm sink.")
    k = {w: of(u, w, ('coupling broken',)) for w in (LATE, TWO, PICK)}; L.append(f"- **A mistake of ours, found by a reviewer and fixed:** our first version left the second brake open until the handover had failed. A coupling that broke during the stop then dropped {bad(k[LATE])} of {len(k[LATE])} arms. With both brakes closing at the order it is {bad(k[TWO])} of {len(k[TWO])}, and {bad(k[PICK])} of {len(k[PICK])} with a handover after that.")
    d = [r for r in s if r['way'] == NEW and r['outcome'] != 'stopped early']; g = [r for r in d if r['held_by'] == 'let go']; t = [r['off_ms'] for r in s if r['way'] == TWO and r['off_ms'] is not None and r['outcome'] != 'stopped early']
    L.append(f"- **Healthy planned stops:** the handover ended well on {len(g)} of {len(d)} machines. The drive stays on for {mid([r['off_ms'] for r in g])} ms (middle / worst). Without a handover it is {mid(t)}.")
    return '\n'.join(L)


def cost():
    w, a = parts.WAYS[GEAR], parts.WAYS['second gear, ATO 3.2 N.m brake']; f = fittings(GEAR); return '\n'.join(['| Extra part for one joint | Mass, kg | Price |', '|---|---:|---|', '| Second REV gear kit, 15:1 | 0.58 | $100 |', '| mayr ROBA-servostop Cobot size 80: 4 N·m, grips in 20 ms (catalogue pp. 8 and 10) | 0.52 | ask the maker |',
        *(f"| {t} (estimate) | {FIT[k]:.2f} | turned or milled, not priced |" for k, t in (('shaft', 'Shaft with a 33 mm collar: this brake comes without a hub'), ('plate', 'Plate that carries the brake'), ('coupling', 'Coupling to the hex output'), ('bracket', 'Bracket'))), '| Two switches in series and a clamp for the coil | not weighed | not priced |', f"| **Sum** | **about {w['kg'] + f:.1f}** | **$100 + the brake + turned parts** |", f"| The same with a cheaper, slower brake (ATO, 3.2 N·m) | about {a['kg'] + f:.1f} | ${a['usd']:.0f} + turned parts |"])


def tables(): return dict(short=short(), holding=holding(), arm=arm(), inside=inside(), ways=ways(), cost=cost(), falsestops=false_stops(), whole=whole())


def main():
    s = PAGE.read_text()
    for n, t in tables().items():
        s, k = re.subn(rf'<!-- {n} -->.*?<!-- /{n} -->', lambda m: f'<!-- {n} -->\n{t}\n<!-- /{n} -->', s, flags=re.S)
        if k != 1: raise SystemExit(f'the page has no place for {n}')
    PAGE.write_text(s)


if __name__ == '__main__': main()
