"""Tables of topics/HOLDARM.md, from the stored rows. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.holdarm.report          writes the tables into the page, between its <!-- name --> marks"""
import json, re, statistics as st
from pathlib import Path
from ...joint.cases.scoring import exact
from . import parts, study
R = Path(__file__).resolve().parent / 'results'; PAGE = Path(__file__).resolve().parents[4] / 'docs/independent-commercial/topics/HOLDARM.md'; PICK = 'second gear with its own brake'
SHORT = {study.OLD: 'Old board', study.NEW: 'Handover only', PICK: 'Handover + second gear with brake'}


BAD = ('falls', 'error', 'carries on')                             # what a stop must never end in


def rows(what, stream='confirmation'):
    f = R / f'{what}-{stream}.jsonl'; return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []


mid = lambda v: '-' if not v else f'{st.median(v):.0f} / {max(v):.0f}'
def count(v):
    c = [r['outcome'] for r in v if r['outcome'] != 'spoiled']; f = c.count('falls') + c.count('error'); on = c.count('carries on'); return (f'{f} of {len(c)}' + (f' ({on} went on working)' if on else '')) if c else '-'


def holding():
    """One line a fault: how many arms fell, and how far the held ones went."""
    v = rows('hold'); L = ['| What breaks | Old board: arms that fell | Handover only: fell | Hand moved further than a healthy stop, mm | With the second gear and brake: fell | Hand moved further, mm |', '|---|---:|---:|---:|---:|---:|']
    same = lambda c: c in ('gear slips', 'coupling broken')
    for c in [*study.HOLDING, *study.ADDED]:
        g = {w: [r for r in v if r['case'] == c and r['way'] == w and r['outcome'] != 'not possible'] for w in SHORT}
        if not any(g.values()): continue
        far = lambda w: mid([r['beyond_mm'] for r in g[w] if r['outcome'] in ('held', 'works on')]); L.append(f"| {c[0].upper() + c[1:]} | {count(g[study.OLD])} | {'as old' if same(c) and not g[study.NEW] else count(g[study.NEW])} | {far(study.NEW)} | {count(g[PICK])} | {far(PICK)} |")
    return '\n'.join(L)


def inside():
    """Drive faults planted inside a handover: time until the drive is off, and movement beyond the healthy stop."""
    v = rows('window'); L = ['| Drive fault, planted 100, 230 or 320 ms after the stop was ordered | Runs | Arm fell | Drive off after, ms: middle / worst | Never switched off | Hand moved further than a healthy stop, mm: middle / worst |', '|---|---:|---:|---:|---:|---:|']
    for c in study.WINDOW:
        g = [r[study.NEW] for r in v if r['case'] == c]
        if g: L.append(f"| {c[0].upper() + c[1:]} | {len(g)} | {sum(x['outcome'] == 'falls' for x in g)} | {mid([x['off_ms'] for x in g if x['off_ms'] is not None])} | {sum(x['off_ms'] is None for x in g)} | {mid([x['beyond_mm'] for x in g])} |")
    return '\n'.join(L)


def ways():
    d = json.loads((R / 'compare.json').read_text()); L = ['| After the gears | Mass, kg | Published price | Torque at the joint, N·m | Grips after, ms | Coupling breaks: hand drops, mm, middle / 9 in 10 / worst | Held within 100 mm, coupling breaks | Held within 100 mm, gear slips | Peak on the holder, N·m |', '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for n, r in d['ways'].items():
        w = parts.WAYS.get(n, {}); c, g = r['coupling broken'], r['gear slips']; usd = r.get('price') or {0.: '0', None: 'ask'}.get(r['usd'], f"${r['usd'] or 0:.0f}"); N = d['made']['machines']; far = lambda x: 'falls' if x['stays'] < .1 * N else f"{x['middle_mm']:.0f} / {x['nine_in_ten_mm']:.0f} / {x['worst_mm']:.0f}"
        L.append(f"| {n[0].upper() + n[1:]} | {r['kg'] or 0:.1f} | {usd} | {format(w['nm'], '.0f') if 'nm' in w else '-'} | " + (f"{1e3 * w['grip_s'][0]:.0f} to {1e3 * w['grip_s'][1]:.0f}" if 'grip_s' in w else '-') + f" | {far(c)} | {c['stays']} of {N} | {g['stays']} of {N} | {c['holder_peak_nm']:.0f} |")
    return '\n'.join(L)


def whole():
    v = [r for r in rows('all') if r['way'] == PICK and r['outcome'] not in ('not possible', 'spoiled')]
    if not v: return 'Not run yet.'
    g = {}
    for r in v: g.setdefault(r['group'], []).append(r)
    L = ['| Kind of fault | Runs | Faults | Arm fell | Went on as if nothing had happened | Hand moved further than a healthy stop, mm: middle / worst |', '|---|---:|---:|---:|---:|---:|'] + [f"| {k[0].upper() + k[1:]} | {len(x)} | {len({r['case'] for r in x})} | {sum(r['outcome'] in ('falls', 'error') for r in x)} | {sum(r['outcome'] == 'works on' for r in x)} | {mid([r['beyond_mm'] for r in x if r['outcome'] == 'held'])} |" for k, x in g.items()]
    return '\n'.join(L)


def tables(): return dict(holding=holding(), inside=inside(), ways=ways(), whole=whole())


def limits():
    """Exact limits by machine for the sentence in the page: machines on which at least one holding fault let the arm fall."""
    v = rows('hold'); return {w: exact(sum(any(r['outcome'] in BAD for r in v if r['way'] == w and r['machine'] == m) for m in {r['machine'] for r in v if r['way'] == w}), len({r['machine'] for r in v if r['way'] == w})) for w in SHORT if any(r['way'] == w for r in v)}


def main():
    s = PAGE.read_text()
    for n, t in tables().items():
        s, k = re.subn(rf'<!-- {n} -->.*?<!-- /{n} -->', lambda m: f'<!-- {n} -->\n{t}\n<!-- /{n} -->', s, flags=re.S)
        if k != 1: raise SystemExit(f'the page has no place for {n}')
    PAGE.write_text(s); print(limits())


if __name__ == '__main__': main()
