"""The slowest control step of each image against the time it has. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.joint.image.timing          under two minutes -> results/timing.json

VENDOR CODE EXECUTED on the maker's processor model with the maker's small simulated motor: idle, holding, moving, limited moves, field weakening. All our rules are switched on except the demand
for a permission, because this bench gives its orders over the console, which has none; the joint runs (results/levels.json, `cycles`) have it on. The processor model's clock counts are not a measurement."""
import concurrent.futures, json, os, subprocess as sp
from . import chip, prepare, settings
OUT = settings.Path(__file__).resolve().parent / 'results/timing.json'; RATE = {'x1': (15000, 20000), 'n1': (20000, 30000), 'c1': (30000,)}


def one(image, board, hz):
    conf = {**settings.rules(board if board != 'c1' else 'n1'), 'ext_reflex.require_lease': 0} if image == 'joint' else {}; conf = {k: v for k, v in conf.items() if not k.startswith('ext_wire')}
    r = sp.run([str(chip.TOP / 'bin/light'), str(prepare.TIMER), str(chip.IMAGES[image]), board, str(hz), *(f'{k}={v:g}' for k, v in conf.items())], capture_output=True, text=True, env=dict(os.environ, WIRES='0' if image == 'stock' else '1'))
    if r.returncode: raise RuntimeError(r.stderr[-400:])
    rows = [json.loads(l) for l in r.stdout.splitlines()]; top = max(rows, key=lambda x: x['isr_cycles']['max']); return dict(image=image, board=board, pwm_hz=hz, period=top['period_cycles'], longest=top['isr_cycles']['max'], where=top['mode_name'], share=round(top['isr_cycles']['max'] / top['period_cycles'], 3), faults=sorted({x['fault'] for x in rows}), all_modes_reached=all(x['mode_ok'] for x in rows), by_mode={x['mode_name']: x['isr_cycles']['max'] for x in rows})


def main():
    with concurrent.futures.ThreadPoolExecutor(2) as p: rows = list(p.map(lambda k: one(*k), [(i, b, hz) for b in RATE for hz in RATE[b] for i in ('stock', 'repaired', 'joint')]))
    OUT.write_text(json.dumps(dict(label=' '.join(__doc__.split('\n\n')[2].split()), command='python3 -B -m independent.commercial.joint.image.timing', rows=rows), indent=1) + '\n')
    for r in rows: print({k: v for k, v in r.items() if k != 'by_mode'})


if __name__ == '__main__': main()
