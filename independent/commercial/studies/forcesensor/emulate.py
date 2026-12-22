#!/usr/bin/env python3
"""Drive fsprobe (unmodified moteus firmware, vendor emulator) through every case.

for g in boards n1 x1 delay c1 damping faster slower loss guard finger_helper finger_bus jitter jitter2 fault; do RTIMEOUT=280 bin/light python3 -B studies/forcesensor/emulate.py $g; done
Results are merged into studies/forcesensor/emulated.json, one group at a time.
Label: vendor code executed; motor, spring contact, converter and serial port are our simulation.
"""
import json, pathlib, subprocess, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
EXE, ELF = BASE/'build/forcesensor/fsprobe', BASE/'build/firmware/moteus.elf'
PATHS = {'analog': 0, 'encoder': 1, 'serial': 2, 'can': 3}
# Sensor and loop timing used for each path. ts/sdelay: sensor period and delay, us. noise: N.m rms per reading.
# 1.86e-4 is 0.62% of the 0.03 N.m hold: a TAL221 on an ADS131M02 at a 100 gf hold (model.json, 0.619 gf per reading).
# The analog path has converter noise (0.65 counts, 0.54% of the hold) by default.
NOISE = ' noise=1.86e-4'
TIMING = {'analog': 'ts=33.3', 'encoder': 'ts=62.5 sdelay=94 poll=100'+NOISE,
          'serial': 'ts=62.5 sdelay=94 period=250 cdelay=30 share=0.5'+NOISE,
          'can': 'ts=62.5 sdelay=94 period=1000 cdelay=1000 share=1'+NOISE}
FINGER = 'k=2.74 move=0.0011 sdelay=139 f=44.6 ki=0.1 fpll=6000 '
HELPER, HOST = FINGER+'z=0.8 share=0.35', FINGER+'z=0.5 share=0.5 cdelay=300'
FSS = ' noise=8.4e-6'
FORCE_ONLY, SPEED_ONLY, SAME = 'share=0', 'share=1', 'cdelay=300 share=0.5'


def probe(board, case, path=None, extra=''):
    args = [str(EXE), str(ELF), board, case]
    if path is not None:
        args += [f'path={PATHS[path]}'] + TIMING[path].split()
    # later values win
    args += extra.split()
    p = subprocess.run(args, capture_output=True, text=True, timeout=200)
    if p.returncode:
        return {'case': case, 'board': board, 'error': (p.stderr or 'died').strip()[-300:]}
    d = json.loads(p.stdout)
    if 'log' in d:
        d['log'] = np.array(d['log'])
    return d


def summary(d, target):
    """Numbers from one trace. Everything in % of the held contact torque."""
    g = d.pop('log')
    t, tc, speed = g[:, 0], g[:, 1], g[:, 3]
    a, b = tc[t < 0], tc[t >= 0]
    ta = t[t >= 0]
    d['held_before'] = float(a.mean())
    d['rms_before_pct'] = float(100*a.std()/target)
    d['peak_error_pct'] = float(100*np.abs(b-target).max()/target)
    bad = np.nonzero(np.abs(b-target) > .05*target)[0]
    d['settled_ms'] = float(1e3*ta[bad[-1]]) if len(bad) else 0.
    d['late_rms_pct'] = float(100*np.sqrt(np.mean((b[ta > .08]-target)**2))/target) if ta[-1] > .09 else None
    d['top_speed_rev_s'] = float(np.abs(speed[t >= 0]).max())
    return d


# Small groups, each about a minute on one thread, so no group needs the heavy queue.
GROUPS = {
 'boards': [(b, 'pins', None, '') for b in ('c1', 'n1', 'x1')],
 'n1': [('n1', 'push', p, 'f=60 time=0.05') for p in PATHS],
 'x1': [('x1', 'push', p, 'f=60 time=0.05') for p in PATHS],
 'delay': [('c1', 'latency', 'serial', 'n=60'), ('c1', 'latency', 'can', 'n=60'), ('c1', 'latency', 'serial', 'n=60 baud=921600 period=500')],
 'c1': [('c1', 'push', p, 'f=60') for p in PATHS] + [('c1', 'push', 'can', 'f=60 '+SAME)],
 'damping': [('c1', c, 'serial', f'{t} {d}') for d in (FORCE_ONLY, SPEED_ONLY) for c, t in (('push', 'f=60'), ('loss', 'time=0.11'))],
 'faster': [('c1', 'push', p, f'f={f} time=0.05') for p, F in (('analog', (85, 110, 160)), ('encoder', (85, 110))) for f in F],
 'slower': [('c1', 'push', 'serial', 'f=85 time=0.05'), ('c1', 'push', 'serial', 'f=110 time=0.05'), ('c1', 'push', 'can', 'f=45 time=0.09'),
            ('c1', 'push', 'can', 'f=80 time=0.05'), ('c1', 'push', 'can', 'f=110 time=0.05')],
 'loss': [('c1', 'loss', p, 'time=0.11') for p in PATHS] + [('c1', 'loss', 'can', 'time=0.11 '+SAME), ('c1', 'loss', 'analog', 'time=0.11 trip=0.04')],
 # the helper notices that force is gone and asks for no torque; the same guard must not fire on a push
 'guard': [('c1', 'loss', 'serial', 'time=0.11 guard=0.003'), ('c1', 'loss', 'serial', 'time=0.11 guard=0.003 '+FORCE_ONLY), ('c1', 'push', 'serial', 'f=60 guard=0.003')],
 # The finger settings model.py picked, on a contact with the finger's own 35.2 Hz bounce (k = 5.6e-5 x (2 pi 35.2)^2),
 # a bump of 10% of the hold, and the object half, once and twice as stiff as the settings expect.
 'finger_helper': [('c1', 'push', 'serial', f'{HELPER} stiff={m} time=0.1') for m in (.5, 1, 2)] + [('c1', 'loss', 'serial', HELPER+' time=0.11'), ('c1', 'loss', 'serial', HELPER+' time=0.11 guard=0.003')],
 'finger_bus': [('c1', 'push', 'can', f'{HOST} stiff={m} time=0.1') for m in (.5, 1, 2)] + [('c1', 'loss', 'can', HOST+' time=0.11')],
 # How much the held force shakes, after 0.4 s of settling (shorter runs still creep and look noisier than they are).
 # noise: FSS005 0.028% of the hold per reading, TAL221 0.62% (ADS131M02) or 0.15% (ADS1220). 2 kHz and ADS1220 use the settings model.py picked for them.
 'jitter': [('c1', 'hold', p, c+' settle=0.4 time=0.2') for p, c in (('serial', HELPER+' noise=0'), ('serial', HELPER+FSS), ('serial', HELPER), ('serial', HELPER+' period=500'))],
 'jitter2': [('c1', 'hold', p, c+' settle=0.4 time=0.2') for p, c in (('can', HOST+FSS), ('can', HOST), ('serial', FINGER+'z=0.5 ki=0.25 share=0.75 fpll=2500 ts=1000 sdelay=500 noise=4.6e-5'),
             ('analog', FINGER+'z=0.8 pll=2500 amp=12169'))],
 'fault': [('c1', 'fault', 'analog', 'time=0.11'), ('c1', 'fault', 'analog', 'time=0.11 trip=0.04'), ('c1', 'fault', 'encoder', 'time=0.25'), ('c1', 'fault', 'serial', 'time=0.25')],
}


def main():
    group = sys.argv[1]
    jobs = GROUPS[group]

    def one(j):
        d = probe(*j)
        d['path'], d['extra'] = j[2], j[3]
        if 'log' in d:
            if j[1] in ('loss', 'fault'):
                g = d.pop('log'); a = g[g[:, 0] >= 0]
                d['held_before'] = float(g[g[:, 0] < 0, 1].mean())  # a loss test means nothing if contact was never made
                d['speed_rev_s_at_ms'] = {ms: float(a[min(len(a)-1, np.searchsorted(a[:, 0], ms/1e3)), 3]) for ms in (5, 10, 20, 50, 100)}
                d['tc_at_end'], d['tm_at_end'] = float(a[-1, 1]), float(a[-1, 2])
                quiet = np.nonzero(np.abs(a[:, 2]) > 1e-3)[0]
                d['torque_last_ms'] = float(1e3*a[quiet[-1], 0]) if len(quiet) else 0.
                d['max_tc'] = float(a[:, 1].max())
            elif j[1] == 'latency':
                d.pop('log')
            elif j[1] == 'hold':
                g = d.pop('log'); x = 100*g[g[:, 0] >= 0, 1]/.03
                d['held_pct'], d['jitter_rms_pct'], d['jitter_pp_pct'] = float(x.mean()), float(x.std()), float(np.ptp(x))
            else:
                summary(d, .03)
        return d
    rows = [dict(one(j), group=group) for j in jobs]
    out = HERE/'emulated.json'
    old = [r for r in (json.loads(out.read_text()) if out.exists() else []) if r['group'] != group]
    out.write_text('[\n' + ',\n'.join(json.dumps(r) for r in old + rows) + '\n]\n')
    for r in rows:
        print({k: v for k, v in r.items() if k not in ('args', 'kp', 'sent', 'timer', 'source', 'sets', 'case_args')})


if __name__ == '__main__':
    main()
