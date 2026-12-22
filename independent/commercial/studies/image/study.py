"""Every number of topics/IMAGE.md which comes from running firmware.  SPDX-License-Identifier: Apache-2.0

  python3 -B studies/image/study.py [PART ...]                       (one short light job after another, all parts if none is named)
  WORKERS=4 bin/heavy python3 -B studies/image/study.py [PART ...]   (four at a time)

Each run is one short single thread process under bin/light. Parts write results/PART.json. The same image and program
give the same numbers, so finished runs are kept in build/image/cache under the hashes of both.
"""
import hashlib, json, os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = HERE / 'results'; WORK = BASE / 'build/image'
PROBE = WORK / 'emu-target/release/image'
ELF = {'stock': BASE / 'build/firmware/moteus.elf', **{n: WORK / f'{n}.elf' for n in ('full', 'counter', 'lowtrip', 'nocheck', 'fivems')}}
SIZE = json.loads((OUT / 'size.json').read_text())
SIX = 'torque,reflex,recorder,supervisor,deadtime,sync'     # the encoder check runs with limits too wide to trip
ON = SIX + ',limits,trip'                                   # with limits which act, and the lower trip level set
BOARDS = [('c1', 30000), ('n1', 0), ('x1', 0)]              # each at its default rate: 30, 20 and 15 kHz
FAST = ['main loop, interrupts off', 'control interrupt', 'timer interrupt', 'core lockup', 'hard fault', 'assertion', 'clock']
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
HASH = {p: sha(p) for p in (*ELF.values(), PROBE) if p.exists()}


def run(job):
    image, board, pwm, on, *args = job
    key = hashlib.sha256(repr((HASH[PROBE], HASH[ELF[image]], job)).encode()).hexdigest(); kept = WORK / 'cache' / f'{key}.json'
    if kept.exists(): return json.loads(kept.read_text())
    args = [str(ELF[a[1:]]) if str(a).startswith('@') and a[1:] in ELF else str(a) for a in args]
    r = subprocess.run([BASE / 'bin/light', PROBE, ELF[image], board, str(pwm), f"{SIZE.get(image, {}).get('g_ext_watchdog', 0):x}", *args], text=True, capture_output=True, env={**os.environ, 'ON': on, 'RTIMEOUT': '900'})
    rows = [{'image': image, 'on': on, 'pwm_arg': pwm, **json.loads(l)} for l in r.stdout.splitlines() if l.startswith('{')]
    if r.returncode and 'did not receive a CAN frame' in r.stderr:      # a full receive queue: a result
        rows.append({'image': image, 'on': on, 'pwm_arg': pwm, 'kind': 'queue full', 'board': f'moteus-{board}', 'what': args[-1]}); r.returncode = 0
    if r.returncode: rows.append({'image': image, 'on': on, 'pwm_arg': pwm, 'kind': 'error', 'board': f'moteus-{board}', 'args': args, 'stderr': r.stderr.strip()[-500:]})
    else: kept.parent.mkdir(exist_ok=True); kept.write_text(json.dumps(rows))
    return rows


ALL, EVERYTHING = 'conf enumerate', '@conf;@tel;conf list;tel list'
without = lambda *names: ','.join(f for f in SIX.split(',') if f not in names)
FITTED = [('full', 'n1', 0, ON), ('full', 'x1', 0, ON), *(('full', 'c1', p, ON) for p in (30000, 25000, 20000)), ('nocheck', 'c1', 30000, without('supervisor') + ',trip')]
C1 = [('stock', 30000, ''), ('full', 30000, SIX), ('full', 25000, SIX), ('full', 20000, SIX), ('nocheck', 30000, without('supervisor'))]
PARTS = {
    'asked': [('stock', b, p, '', 'asked', 500, 'plain') for b, p in BOARDS] + [('full', b, p, SIX, 'asked', 500, w) for b, p in BOARDS for w in ('counter', 'lease and clock')]
        + [('full', 'c1', p, SIX, 'asked', 500, 'lease and clock') for p in (25000, 20000)] + [('full', 'c1', 30000, on, 'asked', 500, 'counter') for on in ('', without('supervisor'), without('supervisor', 'recorder'))]
        + [('nocheck', 'c1', 30000, without('supervisor'), 'asked', 500, w) for w in ('counter', 'lease and clock')],
    'timing': [('full', b, p, SIX, 'timing') for b, p in BOARDS] + [('stock', b, p, '', 'timing') for b, p in BOARDS] + [('nocheck', 'c1', 30000, without('supervisor'), 'timing'), ('full', 'c1', 30000, '', 'timing'), ('full', 'c1', 30000, SIX, 'ram')],
    'save': [('full', b, p, ON, 'save', 1, 24.47) for b, p in BOARDS] + [('full', 'c1', 30000, ON, 'keep'), ('full', 'c1', 30000, ON, 'save', 0, 24.47), ('stock', 'c1', 30000, '', 'save', 1, 24.47)]
        + [(i, b, p, '', 'update_from', '@stock') for i in ('full', 'lowtrip') for b, p in BOARDS[:2]] + [('stock', 'c1', 30000, '', 'update_from', '@full')],
    'reflex': [('full', b, p, ON, 'reflex') for b, p in BOARDS],
    'counter': [('counter', b, p, '', 'counter', 20) for b, p in BOARDS],
    'record': [('full', b, p, ON, 'record') for b, p in BOARDS] + [('full', 'c1', 30000, on, 'record') for on in ('torque', without('torque'))],
    'freeze': [('full', 'c1', 30000, ON, 'stuck', c, .5, 0., .004, 1, 5) for c in FAST] + [('full', b, p, ON, 'stuck', c, .5, 0., .004, 1, 3) for b, p in BOARDS[1:] for c in ('main loop, interrupts off', 'core lockup', 'clock')]
        + [('full', b, p, ON, 'stuck', c, .5, 0., s, 1, 1) for b, p in BOARDS for c, s in (('main loop', .25), ('control interrupt disabled', .15))]
        + [('stock', 'c1', 30000, '', 'stuck', 'control interrupt disabled', .5, 0., .15, 1, 1)] + [('full', 'c1', 30000, '', w) for w in ('restart', 'update')],
    'trip': [(i, b, p, '', 'trip', hi, lo) for i in ('stock', 'full') for (b, p), hi, lo in zip(BOARDS, (940, 700, 700), (260, 200, 200))],
    'settings': [(i, 'c1', 30000, '', 'settings') for i in ('stock', 'full')],
    'nuisance': [('full', 'c1', 30000, ON, 'nuisance', k) for k in range(13)] + [('full', b, p, ON, 'nuisance', 12) for b, p in BOARDS[1:]]
        + [('full', b, p, on, 'nuisance', 6) for b, p, on in (('n1', 0, ON), ('x1', 0, ON), ('c1', 25000, ON), ('c1', 20000, ON), ('c1', 30000, ''))] + [('nocheck', 'c1', 30000, without('supervisor'), 'nuisance', 6), ('nocheck', 'c1', 30000, without('supervisor'), 'save', 1, 24.47)],
    'script': [('stock', 'c1', 30000, '', 'script', s) for s in (0, 1300, 2600, 3900)] + [('full', 'c1', 30000, '', 'script', s) for s in (0, 2600)] + [(i, b, p, '', 'script', s) for b, p in BOARDS[1:] for i, s in (('stock', 0), ('stock', 2600), ('full', 0))] + [('full', 'c1', 30000, 'torque', 'script', 0)],
    # The two ways to make the finger board fit: a slower control rate, or no encoder check in the image.
    'finger': [(i, 'c1', p, on, *a) for i, p, on in (('full', 25000, ON), ('nocheck', 30000, without('supervisor') + ',trip'))
        for a in (('save', 1, 24.47), ('reflex',), ('record',), *(('stuck', c, .5, 0., .004, 1, 3) for c in ('main loop, interrupts off', 'core lockup', 'clock')))],
    'encoder': [('full', 'c1', 30000, SIX, 'raised')],
    # Added after a review. Every list read to its end, with the motor holding and in its most demanding mode.
    'listing': [(i, b, p, on, 'listing', 1000, l, *h) for i, b, p, on in FITTED for l, h in ((ALL, ()), (EVERYTHING, ()), (ALL, ('hard',)))] + [('full', b, p, ON, 'listing', 0, ALL) for b, p in (('c1', 25000), ('n1', 0))]
        + [('fivems', b, p, ON, 'listing', 1000, ALL) for b, p in (('n1', 0), ('x1', 0), ('c1', 30000), ('c1', 25000), ('c1', 20000))] + [('stock', b, p, '', 'listing', 1000, ALL) for b, p in BOARDS],
    'modes': [(i, 'c1', p, on, 'steady', how, 1000, 1000, 1, 'reply+lease+count' if on else 'reply') for i, p, on in C1 for how in ('hold', 'torque', 'trajectory', 'field weakening')],
    'rate': [(i, b, p, on, 'steady', 'torque', us, 2000, 1, w) for i, b, p, on in [(i, 'c1', p, on) for i, p, on in (*C1, ('stock', 20000, ''))] + [('stock', 'n1', 0, ''), ('full', 'n1', 0, SIX), ('full', 'x1', 0, SIX)]
        for us, w in ((500, 'reply'), (333, 'reply'), (250, 'reply'), (250, 'no reply'))],
    'delays': [(i, 'c1', p, on, 'steady', 'torque', 250, 2000, s, 'reply', 'keep') for i, p, on in (('stock', 30000, ''), ('stock', 20000, ''), ('full', 25000, SIX), ('full', 20000, SIX)) for s in (2, 3)],
    'busy': [('full', b, p, SIX, 'steady', 'field weakening', 1000, 1000, 1, 'reply+lease+timed') for b, p in (('c1', 30000), ('c1', 25000), ('c1', 20000), ('n1', 0), ('x1', 0))],
    'function': [('full', b, p, SIX, w) for w in ('sync', 'friction', 'deadtime') for b, p in (('c1', 25000), ('n1', 0), ('x1', 0))],
}


def main():
    OUT.mkdir(exist_ok=True); bad = 0
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 1))) as pool:
        started = {part: [pool.submit(run, j) for j in PARTS[part]] for part in sys.argv[1:] or PARTS}
        for part in started:
            rows = [r for f in started[part] for r in f.result()]; bad += sum(r['kind'] == 'error' for r in rows)
            head = {'command': f'python3 -B studies/image/study.py {part}', 'images': {i: HASH[ELF[i]] for i in sorted({j[0] for j in PARTS[part]})}, 'program': HASH[PROBE]}
            (OUT / f'{part}.json').write_text('{' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in head.items()) + ',\n"rows": [\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]}\n')
            print(part, len(rows), 'rows', bad, 'errors', flush=True)
    return bad != 0


if __name__ == '__main__': sys.exit(main())
