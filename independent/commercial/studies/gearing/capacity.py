"""How much phase current a stock moteus drive holds at a standstill, warm.

Runs the project's own drive heat model at the pin (revc/junction.py, built on
mjbots' published loss and heat numbers). Our simulation, no vendor firmware.
For each supply, switching rate and cooler it finds
  hold_A   the largest standing current h for which h forever, then 2h for
           200 ms, is delivered in full below the 125 C / 100 C study screens
  steady_A the largest standing current alone (firmware heat limit).
Writes capacity.csv. Takes about a minute, so tests read the stored table.
"""
import csv, os, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PIN = 'b4a964611aa18faf94900b588df1fafdd03a2535'
WORK = ROOT/'independent/commercial/build/gearing/pin'
# c1 board limit is 60 C in the model; the other boards use the 100 C study screen.
CASES = [('c1', 'none', 30000), ('c1', 'heatspreader', 30000),
         ('n1', 'heatspreader', 20000), ('n1', 'heatspreader', 30000), ('n1', 'fan_5v', 20000), ('n1', 'fan_5v', 30000),
         ('x1', 'heatspreader', 15000), ('x1', 'heatspreader', 20000), ('x1', 'fan_12v', 15000), ('x1', 'fan_12v', 20000)]
VOLTS = (29.4, 37.8, 42.0, 50.4)


def junction():
    if not (WORK/'revc/junction.py').exists():
        WORK.mkdir(parents=True, exist_ok=True)
        a = subprocess.run(['git', '-C', str(ROOT), 'archive', PIN, 'revc', 'revb', 'docs/datasheets'],
                           capture_output=True)
        if a.returncode:
            a = subprocess.run(['git', '-C', str(ROOT), 'archive', PIN, 'revc', 'revb'], capture_output=True, check=True)
        subprocess.run(['tar', 'x', '-C', str(WORK)], input=a.stdout, check=True)
    sys.path.insert(0, str(WORK))
    from revc import junction as j
    return j


def pulse_ok(j, model, v, hz, cool, h, air, k=2.0, path=.03):
    """h amperes forever, then k*h for 200 ms at the worst locked angle."""
    peak = k*h
    if peak > j.M[model]['maxCurrent']:
        return False
    try:
        r = j.timed(model, v, hz, cool, True, h, peak, air, angles=48, dt=.002, coupled=True, keep=True, path=path)
    except ValueError:
        return False                                  # firmware would cut off
    if type(r) is dict:
        return False                                  # standing current refused
    z, wave = r
    lim = min(100., j.M[model]['maxTemp'])
    # REDUCTION.md screens: hottest switch 125 C, board sensor 100 C (c1, n1: 60 C maker limit).
    return z['state'] == 'full request' and max(w['high_C'] for w in wave) <= 125 and max(w['sensor_C'] for w in wave) <= lim


def bisect(f, hi):
    lo = 0.5
    if not f(lo):
        return 0.
    for _ in range(9):
        m = (lo+hi)/2
        lo, hi = (m, hi) if f(m) else (lo, m)
    return lo


def main():
    j = junction()
    rows = []
    for model, cool, hz in CASES:
        for v in VOLTS:
            if v > j.M[model]['maxVoltage']-.5 or (model == 'c1' and v > 48):      # c1 loss data stop at 48 V
                continue
            for air in (25., 40.):
                top = j.M[model]['maxCurrent']
                rows.append(dict(drive=model, cooling=cool, pwm_hz=hz, bus_V=v, air_C=air,
                    steady_A=round(j.sustainable(model, v, hz, cool, air, True, 48), 2),
                    hold_A=round(bisect(lambda h: pulse_ok(j, model, v, hz, cool, h, air), top/2), 2),
                    power_W=round(__import__('revc.commercial', fromlist=['x']).power_limit(model, v, hz), 1)))
        print(rows[-1], flush=True)
    # Reproduce REDUCTION.md: x1, fan, 15 kHz, 37.8 V, 40 C. 30/60 A fails, 28.24/56.47 A passes.
    chk = [pulse_ok(j, 'x1', 37.8, 15000, 'fan_12v', h, 40., path=.0439) for h in (30., 28.24)]
    print('REDUCTION.md check (want False, True):', chk)
    assert chk == [False, True]
    with open(HERE/'capacity.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, rows[0], lineterminator='\n'); w.writeheader(); w.writerows(rows)


if __name__ == '__main__':
    main()
