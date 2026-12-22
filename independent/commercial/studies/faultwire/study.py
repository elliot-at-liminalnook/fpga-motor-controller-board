#!/usr/bin/env python3
"""Every number of topics/FAULTWIRE.md that comes from firmware.  SPDX-License-Identifier: Apache-2.0

  python3 -B studies/faultwire/study.py [PART ...]                      (all parts if none is named; one short light job after another)
  WORKERS=3 bin/heavy python3 -B studies/faultwire/study.py [PART ...]  (three at a time)

VENDOR CODE EXECUTED with our patches, in our copy of the maker's emulator. Parts write results/PART.json.
"""
import json, os, pathlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = HERE / 'results'; WORK = BASE / 'build/faultwire'; PROBE = WORK / 'emu-target/release/wire'
BUILD = json.loads((OUT / 'build.json').read_text())
BOARDS = [('c1', 30000), ('n1', 0), ('x1', 0)]            # each at its default rate: 30, 20 and 15 kHz
FROZEN = ['main loop, interrupts off', 'control interrupt', 'timer interrupt', 'core lockup', 'hard fault', 'assertion', 'clock']
NOTICED = ['none', 'driver chip reports a fault', 'supply too high', 'supply too low', 'angle sensor slips, limits set', 'angle sensor freezes, limits set', 'angle sensor freezes', 'host sends stop', 'commands stop coming', 'stop wire opens']


def run(job):
    image, board, pwm, *args = job
    r = subprocess.run([BASE / 'bin/light', PROBE, WORK / f'{image}.elf', board, str(pwm), f"{BUILD[image].get('g_ext_watchdog', 0):x}", *map(str, args)], text=True, capture_output=True, env={**os.environ, 'RTIMEOUT': '600', 'WIRES': str(int(image != 'watchdog'))})
    rows = [{'image': image, 'pwm_arg': pwm, **json.loads(l)} for l in r.stdout.splitlines() if l.startswith('{')]
    if r.returncode: rows.append({'image': image, 'pwm_arg': pwm, 'kind': 'error', 'board': board, 'args': [str(a) for a in args], 'stderr': r.stderr.strip()[-400:]})
    return rows


PARTS = {
    'setup': [('wire', b, p, 'setup') for b, p in BOARDS],
    'stops': [('wire', b, p, 'stops', 20) for b, p in (*BOARDS, ('c1', 15000))] + [('all', b, p, 'stops', 5) for b, p in BOARDS],
    'timing': [(i, b, p, 'timing') for i in ('watchdog', 'wire') for b, p in BOARDS] + [('all', 'c1', 30000, 'timing')],
    # stuck CASE SPIN LOAD SECONDS FIRST_SEED COUNT
    'frozen': [('wire', b, p, 'stuck', c, .5, 0., .004, s, 10) for b, p in BOARDS for c in FROZEN for s in (1, 11)] + [('wire', b, p, 'stuck', 'clock, unlucky moment', .5, 0., .004, 1, 5) for b, p in BOARDS]
        + [('wire', b, p, 'stuck', 'main loop', .5, 0., .25, s, 1) for b, p in BOARDS for s in (1, 2, 3)] + [('wire', b, p, 'stuck', 'control interrupt disabled', .5, 0., .15, s, 1) for b, p in BOARDS for s in (1, 2, 3)]
        + [('wire', 'c1', 30000, 'stuck', 'main loop, interrupts off briefly', .5, 0., .05, s, 1) for s in (1, 2, 3)] + [('wire', 'c1', 30000, 'stuck', 'wrong gain sign', 0., 0., .3, s, 1) for s in (1, 2, 3)]
        + [('all', b, p, 'stuck', c, .5, 0., .004, 1, 3) for b, p in BOARDS for c in ('main loop, interrupts off', 'core lockup', 'clock')],
    # The two wires without the watchdog patch: does the wire still tell the truth?
    'alone': [('alone', b, p, 'stuck', c, .5, 0., .004, 1, 5) for b, p in BOARDS for c in FROZEN] + [('alone', 'c1', 30000, 'stuck', c, .5, 0., .25, 1, 1) for c in ('main loop', 'control interrupt disabled')] + [('alone', 'c1', 30000, 'save', 1, 24.47)],
    # The same without the watchdog patch in ordinary work, and with a stuck main loop on every board. The first report ran only one save and one stuck loop.
    'alone_work': [('alone', b, p, 'nuisance', k) for b, p in BOARDS for k in range(13)] + [('alone', b, p, 'listing', 1000, 'conf enumerate', *h) for b, p in BOARDS for h in ((), ('hard',))] + [('alone', b, p, 'save', 1, 24.47) for b, p in BOARDS]
        + [('alone', b, p, 'stuck', 'main loop', .5, 0., .25, s, 1) for b, p in BOARDS for s in (1, 2, 3)],
    # noticed CASE FIRST_SEED COUNT
    'noticed': [('wire', b, p, 'noticed', c, 1, 3) for b, p in BOARDS for c in NOTICED],
    'nuisance': [('wire', b, p, 'nuisance', k) for b, p in BOARDS for k in range(13)] + [('wire', b, p, 'save', 1, 24.47) for b, p in BOARDS] + [('wire', b, p, 'listing', 1000, 'conf enumerate', *h) for b, p in BOARDS for h in ((), ('hard',))],
    'restart': [('wire', b, p, 'restart') for b, p in BOARDS],
}


def main():
    OUT.mkdir(exist_ok=True); bad = 0
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 1))) as pool:
        for part in sys.argv[1:] or PARTS:
            t = time.time(); rows = [r for rs in pool.map(run, PARTS[part]) for r in rs]; bad += sum(r['kind'] == 'error' for r in rows)
            head = {'command': f'python3 -B studies/faultwire/study.py {part}', 'images': {i: BUILD[i]['sha256'] for i in sorted({j[0] for j in PARTS[part]})}}
            (OUT / f'{part}.json').write_text('{' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in head.items()) + ',\n"rows": [\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]}\n')
            print(part, len(rows), 'rows,', bad, 'errors so far,', round(time.time() - t), 's', flush=True)
    return bad != 0


if __name__ == '__main__': sys.exit(main())
