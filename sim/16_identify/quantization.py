"""Why lesson 16 measures the two quickest motors' inductance 12 to 13 % high: the converter's steps.

Found on 2026-12-09 (sim/16_identify/README.md). The current converter has 12 bits and channel_core.v scales each
code by 16, so a reading moves in steps of 16 counts (about 80 mA). The simulated converter has no noise, so
nothing blurs those steps. identify.v's figure for L / R is

    tau = (n x i2 - sum of the readings) / (i2 - i1) - 1 period

and a rounding error d in the final current i2 enters n times: an error of n x d / (i2 - i1) periods. For the
quickest motor n is about 340 and i2 - i1 about 556 counts, so a whole step (16 counts) is worth 9.8 periods,
more than its whole L / R of 7.6. Most of that cancels, because the readings in the sum are rounded too, but what
is left depends on where i1 and i2 fall within their steps.

This script works identify.v's sum on a pure exponential, sampled once a period (the first sample before the
voltage step, as in the FPGA), with and without rounding to 16 counts, for the five motors of lesson 16.
It checks, with known answers:
  1. with no rounding the method is right: within 0.5 % for every motor (by hand: the residue is -1/(24 tau),
     under 0.1 %, once the half period to the PWM's update cancels the half period of the discrete sum);
  2. with rounding the error reaches at least 10 % for some placing of the two currents, for every motor: the
     method cannot meet lesson 16's 10 % on a converter with no noise, whatever the motor.
  3. (2026-12-10) THE FIX identify.v now has: the step made eight times, each 2 counts of current (an eighth of a
     converter step) higher than the last, and the eight added up before dividing. The error is then within 4 %
     for every motor and every placing tried. The placings are kept 0.3 counts clear of a step's edge: a current
     that ends EXACTLY on an edge creeps up to it for ever in this noiseless model and reads a step low for the
     whole run, which no real current does.
It does NOT cover: the real converter's noise (not read from the ADS7038 datasheet), or the rounding of phases B
and C, which feed into id (one rounded current is modelled).
"""
import sys

import numpy as np

LSB = 16.0
# name, L / R in periods, current step in counts, samples summed (from the run of 2026-12-09)
MOTORS = [("motor 1", 7.58, 556, 340), ("motor 2", 15.6, 475, 400), ("motor 3", 49.2, 240, 550),
          ("motor 4", 11.6, 450, 400), ("motor 5", 50.96, 304, 600)]


def fpga(tau, i1, di, n, lsb):
    i2 = i1 + di
    t = np.arange(n) - 0.5            # sample k is taken k - 0.5 periods after the voltage steps (k = 0 before it)
    i = np.where(t < 0, i1, i2 - di * np.exp(-np.maximum(t, 0) / tau))
    q = np.floor(i / lsb) * lsb
    q1 = np.floor(i1 / lsb) * lsb
    q2 = q[-32:].mean()               # identify.v's final current: the average of its last 32 readings
    return ((n * q2 - q.sum()) / (q2 - q1) - 1) / tau - 1


def fpga_parts(tau, i1, di, n, lsb):
    i2 = i1 + di
    t = np.arange(n) - 0.5
    i = np.where(t < 0, i1, i2 - di * np.exp(-np.maximum(t, 0) / tau))
    q = np.floor(i / lsb) * lsb
    q2 = q[-32:].mean()
    return n * q2 - q.sum(), q2 - np.floor(i1 / lsb) * lsb


def repeated(tau, i1, di, n, lsb, times=8, rise=2.0):
    parts = [fpga_parts(tau, i1 + k * rise, di, n, lsb) for k in range(times)]
    return (sum(a for a, d in parts) / sum(d for a, d in parts) - 1) / tau - 1


fails = 0
print("The converter's steps and identify.v's inductance figure (a model, no simulation)")
for name, tau, di, n in MOTORS:
    exact = fpga(tau, 1000.0, di, n, 1e-9)
    errs = np.array([fpga(tau, 1000 + p1, di - p1 + p2, n, LSB) for p2 in np.linspace(0.5, 15.5, 31) for p1 in (2.0, 8.0, 14.0)])
    ok1, ok2 = abs(exact) < 0.005, max(abs(errs.min()), abs(errs.max())) >= 0.10
    fails += (not ok1) + (not ok2)
    print(f"  {'PASS' if ok1 else 'FAIL'}  {name}, L / R {tau} periods: no rounding {exact:+.2%} (within 0.5 %)")
    print(f"  {'PASS' if ok2 else 'FAIL'}  {name}: rounded to 16 counts, {errs.min():+.0%} to {errs.max():+.0%} by where the currents fall "
          f"in their steps (at least 10 % somewhere: the method needs noise, or repeated steps, to meet 10 %)")
for name, tau, di, n in MOTORS:
    errs = np.array([repeated(tau, 1000 + p1, di - p1 + p2, n, LSB) for p2 in np.linspace(0.3, 15.8, 32) for p1 in np.linspace(0.3, 15.8, 7)])
    ok3 = max(abs(errs.min()), abs(errs.max())) < 0.04
    fails += not ok3
    print(f"  {'PASS' if ok3 else 'FAIL'}  {name}: the step made eight times, 2 counts apart, and added up: {errs.min():+.1%} to {errs.max():+.1%} (within 4 %)")
sys.exit(1 if fails else 0)
