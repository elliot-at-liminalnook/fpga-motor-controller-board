"""Tables for STOPBOARD.md, made from the results so that the page cannot drift from them. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.stopspec.tables     (from independent/commercial. Prints them. A test compares them with the page)
"""
import csv, json
from pathlib import Path
from studies.stopspec import walk
HERE = Path(__file__).resolve().parent
read = lambda n: json.loads((HERE / n).read_text())
WHEN = {'at once': 'at once', 'when it next moves': 'next move', 'at the next start': 'next start', 'never': 'never'}


def wires():
    r = {(x['broken'], x['how']): x for x in read('walk.json')['rows']}
    cell = lambda w, h: f"{r[w, h]['stop']}, {WHEN[r[w, h]['noticed']]}" if (w, h) in r else 'normal state'
    return '\n'.join(['| Wire | Broken | To ground | To 3.3 V | To battery |', '|---|---|---|---|---|'] + [f'| {w} | ' + ' | '.join(cell(w, h) for h in walk.HARM) + ' |' for w in walk.WIRES])


def limits():
    f = lambda x: f'{x:.3g}'
    show = lambda v: f(v['value']) if v['low'] == v['high'] else f"{f(v['value'])} ({f(v['low'])}–{f(v['high'])})"
    return '\n'.join(['| Name | Value (range) | Unit | What | Label | Source |', '|---|---:|---|---|---|---|'] + [f"| {k.rsplit('_', 1)[0] if v['unit'] else k} | {show(v)} | {v['unit'] or 'share'} | {v['what']} | {v['kind']} | {v['source']} |" for k, v in read('limits.json')['limits'].items()])


def safeguards():
    s = read('sweep.json'); n = lambda v: f"{len(v['stop_newly_lost'])} | {len(v['worse'])} | {'yes' if v['holes'] else 'no'}"
    return '\n'.join(['| Left out | Stops newly lost | Breaks with a worse result | Opens a hole |', '|---|---:|---:|---|'] + [f"| {v['what']} | {n(v)} |" for v in s.values()])


def broken_parts():
    r = {}
    for x in read('walk.json')['rows']: r.setdefault(x['broken'], []).append(f"{x['how']}: {x['stop']}, {WHEN[x['noticed']]}")
    return '\n'.join(['| Part | How it broke: the stop afterwards, when noticed |', '|---|---|'] + [f"| {p} | {'. '.join(r[p])} |" for p in walk.PARTS])


def pins(joints):
    rows = list(csv.DictReader((HERE / 'signals.csv').read_text().splitlines())); width = lambda r: int(r['count']) * (2 if r['pin kind'] == 'two pins each' else 1)
    return sum(width(r) * (joints if r['per'] == 'joint' else 1) for r in rows)


if __name__ == '__main__': print(wires(), broken_parts(), limits(), safeguards(), f'processor pins: {pins(2)} for 2 joints, {pins(4)} for 4', sep='\n\n')
