"""Two controllers, one physical task, the same simulated joints. SPDX-License-Identifier: MIT

From the repository root:
  python3 -B -m independent.commercial.studies.fresh.compare                                 list drives and tasks
  python3 -B -m independent.commercial.studies.fresh.compare force/tendon/pad "moteus, own task loop" "Revision E, 400 ns"
  ... force/tendon/pad ./mine.so "moteus, own task loop"                                     your own controller library
  ... force/tendon/pad "moteus, newer settings" "Revision E, newer settings" --units 48      enough joints to rank two drives

Vendor or project code executed on OUR simulated motor, board and joint. No hardware.
Settings are the ones studies/tasks tuned on other units and stored in drives.json. A library of your own gets the
settings tuned for a perfect torque source: nobody tuned them for it, so a poor score may be the settings' fault.
"finest range" is moteus with csa_gain 40 and otherwise the stored settings. "newer settings" (tendon force only) are the ones
SHOWDOWN's later, wider search chose: the same force law for both drives, and csa_gain 40 on moteus. Copied in newer.json.
"""
import argparse, json, math, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from independent.commercial.bench import bm
from independent.commercial.studies.tasks import drives as D, study as S, tasks as T

NEWER = json.loads((Path(__file__).resolve().parent / 'newer.json').read_text())
MOTEUS, REVE = 'moteus, own task loop', 'Revision E, 400 ns'
VARIANT = {'moteus, finest range': (MOTEUS, 40, {}), 'moteus, newer settings': (MOTEUS, 40, NEWER['law']), 'moteus, newer settings, coarse range': (MOTEUS, None, NEWER['law']), 'Revision E, newer settings': (REVE, None, NEWER['law'])}

ROWS = {(r['task'], r['joint'], r['set'], r['drive']): r for r in json.loads((T.HERE / 'drives.json').read_text())['rows']}
WHAT = dict(force='N/1000 error of steady force', slip='mm slipped', detect='ms to notice touch', wall='N error after contact', soft='N error after contact',
            track='mrad tracking error', hold='mm sag', balance='degrees', land='rad of travel')


def own(path):
    """Wrap a controller library so the task law can drive it, and register it."""
    so = Path(path).resolve()
    if not so.exists(): raise SystemExit(f'no such library: {so}')
    name = 'own_' + so.stem; T.OUT.mkdir(parents=True, exist_ok=True)
    sp.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-shared', '-fPIC', f'-DINNER="{so}"', str(T.HERE / 'wrap.cpp'), '-o', str(T.OUT / f'task_{name}.so'), '-ldl'], check=True)
    D.DRIVES[path] = (name, D.LOCAL, None, None, {}, {}, 20000)
    return path


def settings(task, joint, tag, drive):
    if tag not in ('none', 'pad', 'trim'): raise SystemExit('only the sets none, pad and trim can be re-run here')
    r = ROWS.get((task, joint, tag, drive)) or (ROWS.get((task, joint, tag, 'ideal')) if drive.endswith('.so') else None)
    if r is None: raise SystemExit(f'no stored settings for {task}/{joint}/{tag} with {drive!r}. Run without arguments for the list.')
    b = dict(sensor='ads1220_1k') if tag == 'pad' else dict(comp=1) if task in S.CONTACT + ('track',) else {}   # as in drives.main
    if tag == 'trim': b['trim'] = True
    _, place, _, _, rate = D.setup(drive, task, joint)
    return {**S.IDEAL, **b, **place, 'loop_hz': rate, **r['gains']}, r['thr']


def variant(cell, name, i, stream='confirmation'):
    """One unit with a finer current range or the newer force settings. Everything else is as in D.bench_rows."""
    drive, gain, law = VARIANT[name]; task, joint, tag = cell
    if law and '/'.join(cell) != NEWER['cell']: raise SystemExit(f"{name!r} exists only for {NEWER['cell']}")
    lw, thr = settings(task, joint, tag, drive); lib, _, kw, _, _ = D.setup(drive, task, joint); fault = []
    if gain: kw['more'] = bm.merge(kw['more'], {'options': {'csa_gain': gain}})
    def go(x, p, free): r = T.bench(lib, x, p, free=free, **kw); fault.append(r.get('fault')); return r
    x = T.unit(task, joint, stream, i); s = T.trial(task, x, {**T.law(task, joint, x=x, thr=thr, **lw), **law}, go); s['fault'] = fault[0]; return s


def run(task, joint, tag, drive, units, stream='confirmation'):
    if drive in VARIANT: return [variant((task, joint, tag), drive, i, stream) for i in units]
    lw, thr = settings(task, joint, tag, drive)
    return D.bench_rows(drive, task, joint, lw, thr, stream, units)


def compare(cell, names, n=6, stream='confirmation', first=0, jobs=None):
    task, joint, tag = cell.split('/')
    names = [own(x) if x.endswith('.so') else x for x in names]
    for x in names: settings(task, joint, tag, VARIANT[x][0] if x in VARIANT else x)
    todo = [(x, i) for x in names for i in range(first, first + n)]
    with ThreadPoolExecutor(jobs or bm.workers()) as ex: got = list(ex.map(lambda j: run(task, joint, tag, j[0], [j[1]], stream)[0], todo))
    return {x: got[k * n:(k + 1) * n] for k, x in enumerate(names)}


def chance(a, b):
    """Exact two-sided chance of so lopsided a split if both drives were equally good. Paired: only units where they differ count."""
    p, q = sum(x and not y for x, y in zip(a, b)), sum(y and not x for x, y in zip(a, b)); n = p + q
    return p, q, min(1., 2 * sum(math.comb(n, k) for k in range(min(p, q) + 1)) / 2**n) if n else 1.


def save(path, cell, first, got):
    """Merge one result into a small tracked file: passes, scores and faults of every joint."""
    f = Path(path); d = json.loads(f.read_text()) if f.exists() else dict(label='vendor or project code executed on our simulated motor; joints are confirmation units', rows=[])
    new = [dict(cell=cell, drive=x, first=first, ok=[int(s['ok']) for s in r], err=[round(s['err'], 4) if math.isfinite(s['err']) else None for s in r]) for x, r in got.items()]
    have = {(r['cell'], r['drive'], r['first']) for r in new}; d['rows'] = [r for r in d['rows'] if (r['cell'], r['drive'], r['first']) not in have] + new
    f.write_text(json.dumps(d, separators=(',', ':')).replace('},{', '},\n{') + '\n')


def main():
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0]); a.add_argument('cell', nargs='?'); a.add_argument('drive', nargs='*')
    a.add_argument('--units', type=int, default=12, help='simulated joints, the same ones for every drive. Use 48 to rank drives'); a.add_argument('--first', type=int, default=0, help='number of the first joint')
    a.add_argument('--jobs', type=int, default=4, help='simulations at once'); a.add_argument('--out', help='also store every joint in this JSON file'); a = a.parse_args()
    if not a.cell or len(a.drive) < 1:
        for c in sorted({k[:3] for k in ROWS if k[2] in ('none', 'pad', 'trim')}): print('/'.join(c), ' ', '; '.join(k[3] for k in ROWS if k[:3] == c and k[3] != 'ideal'))
        return
    got = compare(a.cell, a.drive, a.units, first=a.first, jobs=a.jobs); task = a.cell.split('/')[0]
    print(f'\n{a.cell}: our simulation, controller code executed, {a.units} simulated joints\n')
    print(f'| Controller | Joints passed | Middle score ({WHAT[task]}) | Joints passed when tuned and recorded |\n|---|---:|---:|---:|')
    for x, r in got.items():
        old = ROWS.get((*a.cell.split('/'), x)); e = [s['err'] for s in r if math.isfinite(s['err'])]
        print(f"| {x} | {sum(s['ok'] for s in r)} of {len(r)} | {f'{np.median(e):.3g}' if e else 'none finished'} | {str(old['ok']) + ' of ' + str(old['n']) if old else 'never recorded'} |")
    if len(got) == 2:
        (x, r), (y, s) = got.items(); p, q, c = chance([z['ok'] for z in r], [z['ok'] for z in s])
        print(f'\nOnly {x} passed: {p}. Only {y} passed: {q}. Chance of such a split between equal drives: {c:.2g}.')
        if c > .05: print('This does not show that the drives are equal.' + (f' {a.units} joints are too few to rank them; try --units 48.' if a.units < 48 else ''))
    if a.out: save(a.out, a.cell, a.first, got)
    for x, r in got.items():
        for i, s in enumerate(r):
            if s.get('why') or s.get('fault'): print(f'{x}, joint {i}: {s.get("why") or s["fault"]}')


if __name__ == '__main__': main()
