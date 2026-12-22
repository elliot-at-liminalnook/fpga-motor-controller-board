#!/usr/bin/env python3
"""Every number of topics/CURRENTCHECK.md that comes from the emulator.  SPDX-License-Identifier: Apache-2.0

  WORKERS=3 python3 -B studies/currentcheck/study.py [PART ...]      (all parts if none is named; short light jobs, three at a time)

VENDOR CODE EXECUTED with our patches, in our copy of the maker's emulator, on its own simulated motor. Parts write results/PART.json.
"""
import json, os, pathlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = HERE / 'results'; WORK = BASE / 'build/currentcheck-r2'; PROBE = WORK / 'emu-target/release/current'
BUILD = json.loads((OUT / 'build.json').read_text())
BOARDS = [('c1', 30000), ('n1', 0), ('x1', 0)]            # each at its default rate: 30, 20 and 15 kHz
MAX = {'c1': 20, 'n1': 40, 'x1': 60}                      # current limit an owner might set: c1's own, and what the joint studies use for the others
FULL = ['full voltage', 'full voltage reversed']
# what is planted; most are also run together with a full reversed voltage, to see whether they blind the check
SENSOR = ['channel A dead', 'channel B dead', 'channel C dead', 'two channels dead', 'all channels dead', 'channel A stuck at its last reading', 'all stuck at their last readings', 'channel A stuck at the top', 'channel A wrong sign', 'all wrong sign', 'all read half', 'all read a tenth',
          'channel A shifted by a quarter of the limit', 'channel A shifted by more than the limit']
MEMORY = ['scale in memory 0', 'scale in memory negative', 'scale in memory a tenth', 'zero point in memory wrong', 'current limit in memory 100 times higher', 'one number of the check wrong', 'step count of the check wrong', 'two numbers of the check wrong, sum right']
OTHER = ['nothing', 'half voltage reversed', 'position gain wrong sign', 'angle sensor slips half a magnet pair', 'driver ignores off', 'bridge dead']
WORKS = ['torque steps between both limits', 'same, supply at 10 V', 'supply jumps between 10 and 40 V at full torque', 'full torque up to the highest speed', 'field weakening, there and back', 'load torque hits, position held', 'set-up: resistance, inductance, turning field', 'settings written while moving', 'limit lowered to a third under load']


def j(image, board, pwm, *args, **env): return image, board, pwm, args, env


def run(job):
    image, board, pwm, args, env = job; plain = image in ('alone', 'image', 'image+check'); env = {k: str(v) for k, v in env.items()}
    r = subprocess.run([BASE / 'bin/light', PROBE, WORK / f'{image}.elf', board, str(pwm), f"{BUILD[image].get('g_ext_watchdog', 0):x}", *map(str, args)], text=True, capture_output=True, env={**os.environ, 'RTIMEOUT': '600', **({'WIRES': '0'} if plain else {}), **env})
    rows = [{'image': image, 'pwm_arg': pwm, **env, **json.loads(l)} for l in r.stdout.splitlines() if l.startswith('{')]
    if r.returncode: rows.append({'image': image, 'pwm_arg': pwm, **env, 'kind': 'error', 'board': board, 'args': [str(a) for a in args], 'stderr': r.stderr.strip()[-400:]})
    return rows


on = lambda b, ratio=1.5, **k: dict(RATIO=ratio, MAX_A=MAX[b], **k)
IMG = [('c1', 25000), ('n1', 0), ('x1', 0)]              # the image with every addition runs c1 at 25 kHz, topics/IMAGE.md
PARTS = {
    # the two files an owner would load, ../patchreview/combined/*-and-check.patch, at the limit we suggest
    'combined': [j(i, b, p, 'fault', f, .5, 0., .004, 1, 10, **on(b, 2)) for i in ('first+check', 'motor+check') for b, p in BOARDS for f in FULL] + [j(i, b, p, 'latch', **on(b, 2)) for i in ('first+check', 'motor+check') for b, p in BOARDS],
    # fault NAME SPIN LOAD_NM SECONDS FIRST_SEED COUNT
    'notice': [j('wire+check', b, p, 'fault', f, .5, 0., .004, s, 10, **on(b, ratio)) for b, p in BOARDS for f in FULL for ratio in (1.5, 2) for s in (1, 11)] 
        + [j('alone', b, p, 'fault', FULL[1], .5, 0., .004, 1, 5, **on(b)) for b, p in BOARDS] + [j('wire+check', b, p, 'latch', **on(b)) for b, p in BOARDS],
    'full': [j('image+wire+check', b, p, 'fault', f, .5, 0., .004, 1, 10, **on(b)) for b, p in IMG for f in FULL] + [j('image+wire+check', b, p, 'latch', **on(b)) for b, p in IMG],
    # stock: no check; its own limits as an owner could set them
    'stock': [j('wire', b, p, 'fault', f, .5, 0., .03, 1, 3, MAX_A=a) for b, p in BOARDS for f in FULL for a in (MAX[b], 5)]
        + [j('wire', b, p, 'fault', f, .5, 0., .03, 1, 3, MAX_A=MAX[b], LIMITS=1) for b, p in BOARDS for f in FULL] + [j('wire+check', b, p, 'fault', f, .5, 0., .03, 1, 3, LIMITS=1, **on(b)) for b, p in BOARDS for f in FULL],
    'seen': [j(i, b, p, 'fault', f, .5, -.15, .02, 1, 2, **e) for b, p in BOARDS for f in SENSOR + MEMORY + OTHER for i, e in (('wire+check', on(b)), ('wire', dict(MAX_A=MAX[b]))) if not (i == 'wire' and 'the check' in f)],
    'blind': [j('wire+check', b, p, 'fault', f + '+full voltage reversed', .5, 0., .01, 1, 2, **on(b)) for b, p in BOARDS for f in SENSOR + MEMORY + ['driver ignores off']],
    # the maker's own current limits, and c1 with its finest range: can the limit be reached at all?
    'range': [j('wire+check', b, p, 'fault', FULL[1], .5, 0., .004, 1, 3, RATIO=1.5, MAX_A=a, **({'GAIN': g} if g else {})) for (b, p), a, g in ((BOARDS[0], 20, 0), (BOARDS[0], 33, 0), (BOARDS[0], 16, 40), (BOARDS[0], 10, 40), (BOARDS[1], 100, 0), (BOARDS[2], 120, 0))],
    'timing': [j(i, b, p, 'timing', **(dict(RATIO=1.5) if 'check' in i else {})) for i in ('wire', 'wire+check') for b, p in BOARDS] + [j(i, b, p, 'timing', **(dict(RATIO=1.5) if 'check' in i else {})) for i in ('image', 'image+check') for b, p in (*BOARDS, ('c1', 25000))],
    'timing_full': [j('image+wire+check', b, p, 'timing', RATIO=1.5) for b, p in (*BOARDS, ('c1', 25000))],
    'nuisance': [j('wire+check', b, p, 'nuisance', k, RATIO=1.5) for b, p in BOARDS for k in range(13)] + [j('wire+check', b, p, 'save', 1, 24.47, RATIO=1.5) for b, p in BOARDS] + [j('wire+check', b, p, 'listing', 1000, 'conf enumerate', RATIO=1.5) for b, p in BOARDS] + [j('wire+check', b, p, 'restart', RATIO=1.5) for b, p in BOARDS],
    # the three kinds of work above that stopped at 1.5: again at 2, and with the check off, to see how high the current goes
    'healthy2': [j('wire+check', b, p, 'healthy', w, 1, 2, NOISE=n, SLOW=sl, LOOP_HZ=lh, **on(b, q)) for b, p in BOARDS for w in WORKS[2:5] for n, sl, lh in ((.6, 0, 100), (9.4, 9.4, 1000)) for q in (2, 0)],
    # NOISE: fast, codes RMS. SLOW: below 100 Hz, codes RMS. SHOWDOWN.md: c1 may have 95 mA at gain 40, 9.4 codes; the maker's plots show up to 4.7 codes at gain 20
    'healthy': [j('wire+check', b, p, 'healthy', w, s, 2, NOISE=n, SLOW=sl, LOOP_HZ=lh, **on(b)) for b, p in BOARDS for w in WORKS for n, sl, lh in ((.6, 0, 100), (9.4, 9.4, 1000)) for s in (1,)],
}


def main():
    OUT.mkdir(exist_ok=True); bad = 0
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 1))) as pool:
        for part in sys.argv[1:] or PARTS:
            t = time.time(); rows = [r for rs in pool.map(run, PARTS[part]) for r in rs]; bad += sum(r['kind'] == 'error' for r in rows)
            head = {'label': 'vendor code executed with our patches, in the emulator', 'command': f'python3 -B studies/currentcheck/study.py {part}', 'images': {i: BUILD[i]['sha256'] for i in sorted({x[0] for x in PARTS[part]})}}
            (OUT / f'{part}.json').write_text('{' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in head.items()) + ',\n"rows": [\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]}\n')
            print(part, len(rows), 'rows,', bad, 'errors so far,', round(time.time() - t), 's', flush=True)
    return bad != 0


if __name__ == '__main__': sys.exit(main())
