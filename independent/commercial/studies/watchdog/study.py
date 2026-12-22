#!/usr/bin/env python3
"""Every number of topics/WATCHDOG.md that comes from firmware.  SPDX-License-Identifier: Apache-2.0

  python3 -B studies/watchdog/study.py [PART ...]     (all parts if none is named; one short light job after another)
  WORKERS=4 bin/heavy python3 -B studies/watchdog/study.py [PART ...]     (four at a time)

Parts write results/PART.json. The emulator is ours only in the pieces listed in prepare.py.
"""
import json, math, os, pathlib, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]; OUT = HERE / 'results'; B = BASE / 'build/watchdog'
WD = B / 'emu-target/release/wd'; VESC = B / 'vesc/vesc_wd'
ELF = {'stock': BASE / 'build/firmware/moteus.elf', 'watchdog': B / 'watchdog.elf', 'first layout': B / 'first-layout.elf', 'five ms': B / 'fivems.elf'}
NUISANCE = 13     # cases in wd.rs
ALL, EVERYTHING = 'conf enumerate', '@conf;@tel;conf list;tel list'
FAST = ['main loop, interrupts off', 'control interrupt', 'timer interrupt', 'core lockup', 'hard fault', 'assertion', 'clock']


def progress(fw):
    return '0' if fw == 'stock' else f"{json.loads((OUT / 'build.json').read_text())[{'first layout': 'first_layout_', 'five ms': 'fivems_'}.get(fw, '') + 'g_ext_watchdog']:x}"


def wd(fw, board, pwm, *args):
    r = subprocess.run([BASE / 'bin/light', WD, ELF[fw], board, str(pwm), progress(fw), *map(str, args)], text=True, capture_output=True)
    rows = [dict(json.loads(l), firmware=fw, pwm_hz=pwm) for l in r.stdout.splitlines() if l.startswith('{')]
    if r.returncode: rows.append({'firmware': fw, 'board': board, 'args': [str(a) for a in args], 'error': r.stderr.strip()[-600:]})
    return rows


def pool(jobs):
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 1))) as p: return [r for rows in p.map(lambda j: wd(*j), jobs) for r in rows]


def q(x, p):
    x = sorted(x); k = (len(x) - 1) * p; i = int(k); return x[i] + (x[min(i + 1, len(x) - 1)] - x[i]) * (k - i)


def summary(rows):
    out = []
    keys = sorted({(r['firmware'], r['board'], r['pwm_hz'], r['case']) for r in rows if 'case' in r})
    for k in keys:
        g = [r for r in rows if 'case' in r and (r['firmware'], r['board'], r['pwm_hz'], r['case']) == k]
        s = dict(zip(('firmware', 'board', 'pwm_hz', 'case'), k), runs=len(g))
        off = [r.get('off_for_good_us', r.get('off_us')) for r in g]
        s['never_off'] = sum(v is None for v in off); s['came_back_on'] = sum(r.get('on_again_us') is not None for r in g)
        good = [v for v in off if v is not None]
        if good: s['off_us'] = {n: round(q(good, p), 2) for n, p in (('min', 0), ('median', .5), ('p95', .95), ('max', 1))}
        reset = [r['reset_us'] for r in g if r.get('reset_us') is not None]
        if reset: s['reset_us'] = {n: round(q(reset, p), 2) for n, p in (('min', 0), ('median', .5), ('max', 1))}; s['causes'] = sorted({r['cause'] for r in g if r.get('cause')})
        s['peak_A_max'] = max(r['peak_A'] for r in g); s['modes'] = sorted({(r['mode'], r['fault']) for r in g if 'mode' in r})
        out.append(s)
    return out


def detect(fw, seeds):
    jobs = []
    for board, hz, n in (('c1', 30000, seeds), ('n1', 30000, seeds // 3), ('x1', 30000, seeds // 3), ('c1', 15000, seeds // 3), ('c1', 60000, seeds // 3)):
        for c in FAST:
            for s in range(1, n + 1, 10): jobs.append((fw, board, hz, 'stuck', c, 0.5, 0.0, 0.004, s, min(10, n + 1 - s)))
        for s in range(1, 1 + max(3, n // 10)): jobs.append((fw, board, hz, 'stuck', 'main loop', 0.5, 0.0, 0.25, s, 1))
    jobs += [(fw, 'c1', 30000, 'stuck', 'wrong gain sign', 0.0, 0.0, 0.3, s, 1) for s in (1, 2, 3)]
    jobs += [(fw, 'c1', 30000, 'stuck', 'control interrupt disabled', 0.5, 0.0, 0.15, s, 1) for s in range(1, 7)]
    if fw == 'watchdog': jobs += [(fw, 'c1', 30000, 'stuck', 'main loop, interrupts off briefly', 0.5, 0.0, 0.05, s, 1) for s in range(1, 11)]
    rows = pool(jobs)
    return {'summary': summary(rows), 'errors': [r for r in rows if 'error' in r], 'rows': [r for r in rows if 'error' not in r]}


ENCODERS = {   # settings of a second encoder whose tables the control interrupt reads
    'hall': 'aux2.uart.mode 0;aux2.pins.0.mode 6;aux2.pins.1.mode 6;aux2.pins.2.mode 6;aux2.hall.enabled 1;motor_position.sources.1.aux_number 2;motor_position.sources.1.type 4',
    'orbis': 'aux2.uart.mode 0;aux2.pins.0.mode 1;aux2.pins.1.mode 1;aux2.pins.2.mode 1;aux2.pins.3.mode 2;aux2.spi.mode 9;motor_position.sources.1.aux_number 2;motor_position.sources.1.type 1',
    'biss-c': 'aux1.uart.mode 0;aux1.rs422 1;aux1.pins.3.mode 18;aux1.pins.4.mode 18;aux1.bissc.enabled 1;motor_position.sources.1.aux_number 1;motor_position.sources.1.type 9',
}


def save():
    """Settings saved over earlier ones: stock, our patch, and our first patch which left the vendor's memory layout alone."""
    kinds = (('c1', 30000), ('n1', 30000), ('x1', 30000), ('c1', 15000), ('c1', 60000))
    jobs = [(f, b, hz, 'save', h, ms) for f in ('stock', 'watchdog', 'first layout') for b, hz in kinds for h in (0, 1) for ms in (22.02, 24.47)]       # DS12288 Rev 6 p. 124: typical, slowest
    return pool(jobs + [('watchdog', b, 30000, 'save', h, 24.47, e) for b in ('n1', 'x1') for h in (0, 1) for e in ENCODERS.values()])


def save_stock(n=24):
    """Stock firmware over the whole range of erase times: what a save leaves behind depends on when the wait ends."""
    return pool([('stock', 'n1', 30000, 'save', h, round(22.02 + 2.45 * i / (n - 1), 4)) for h in (0, 1) for i in range(n)])


def vesc(n=2000):
    r = random.Random(5); out = {}
    for lsi in (17000, 32000, 47000):
        for c in ('chip', 'foc', 'can', 'flash'):
            t = subprocess.run([VESC, c, str(lsi), *(f'{1 + .01 * r.random():.6f}' for _ in range(n if c != 'flash' else 20))], text=True, capture_output=True, check=True).stdout.split()
            v = [float(x) * 1e3 for x in t]
            out[f'{c} {lsi}'] = {'runs': len(v), 'min_ms': round(min(v), 3), 'median_ms': round(q(v, .5), 3), 'max_ms': round(max(v), 3)}
    return out


PARTS = {
    'selftest': lambda: json.loads(subprocess.run([WD, 'selftest'], text=True, capture_output=True, check=True).stdout),
    'stock': lambda: detect('stock', 40), 'watchdog': lambda: detect('watchdog', 60),
    'nuisance': lambda: pool([('watchdog', b, hz, 'nuisance', i) for b, hz in (('c1', 30000), ('n1', 30000), ('x1', 30000), ('c1', 15000), ('c1', 60000)) for i in range(NUISANCE)]),
    'unlucky': lambda: pool([(f, b, 30000, 'stuck', 'clock, unlucky moment', 0.5, 0.0, 0.004, 1, 10) for f in ('stock', 'watchdog') for b in ('c1', 'n1', 'x1')]),
    # Page erases made instant, so that only the word writes of our first layout are left (not a real chip).
    'words': lambda: pool([('first layout', 'c1', hz, 'save', h, 0.001) for hz in (15000, 30000, 60000) for h in (0, 1)]),
    'save': save, 'save_stock': save_stock,
    'timing': lambda: pool([(f, b, 30000, 'timing') for f in ('stock', 'watchdog') for b in ('c1', 'n1', 'x1')]),
    # Every list read to its end, holding and in the most demanding mode; 5 ms is our first limit, kept as a failure. PWM 0: the board's own rate.
    'listing': lambda: pool([(f, b, hz, 'listing', 1000, l, *h) for b, hz in (('c1', 30000), ('n1', 0), ('x1', 0), ('c1', 15000), ('c1', 60000)) for f, l, h in (('watchdog', ALL, ()), ('watchdog', ALL, ('hard',)), ('watchdog', EVERYTHING, ()), ('five ms', ALL, ()), ('stock', ALL, ()))]),
    'restart': lambda: pool([('watchdog', b, 30000, 'restart') for b in ('c1', 'n1', 'x1')] + [(f, 'c1', 30000, 'update') for f in ('stock', 'watchdog')]),
    'vesc': vesc,
}

if __name__ == '__main__':
    for part in sys.argv[1:] or PARTS:
        t = time.time(); r = PARTS[part]()
        text = json.dumps({'command': f'python3 -B studies/watchdog/study.py {part}', 'data': r}, indent=None if part in ('stock', 'watchdog') else 1).replace('}, {', '},\n{')
        (OUT / f'{part}.json').write_text(text + '\n'); print(part, round(time.time() - t), 's', flush=True)
