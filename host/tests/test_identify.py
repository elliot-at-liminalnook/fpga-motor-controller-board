#!/usr/bin/env python3
"""Registers 21 to 29 into ohms, henries, pole pairs and volt-seconds: against a hand calculation, and against
the very lines of sim/16_identify/run.py.

Two separate checks of motorctl/identify.py's convert():

 1. A hand calculation, for one set of raw figures (those a 5065 motor of 39 mohm, 16 uH, 7 pole pairs and
    270 rpm/V would give at 50.4 V). Tolerance 0.1 %: the hand figures below are rounded to six digits.

        bus      = 2409 x 85.7 / 4096                = 50.4031 V       (85.7 = 41.2 + 41.2 + 3.3 kohm of divider over 3.3)
        v_half   = bus / sqrt 3                      = 29.1003 V       (the volts in "1.0" of the loop's voltage)
        R        = dv / di x v_half / 165            = 119 / 496 x 29.1003 / 165   = 0.0423134 ohm
        winding  = R - 0.0032                        = 0.0391134 ohm   (less the board's own MOSFET and shunt)
        L        = R x tau / 16 x 50 us              = 0.0423134 x 121 / 16 x 50e-6 = 15.9998 uH
        speed    = |ds| x 2 pi / 8192 / 6.4 ms x 7   = 2378 x 0.000766990 / 0.0064 x 7 = 1994.89 rad/s (electrical)
        flux     = dvq / 32768 x v_half / speed      = 0.200012 x 29.1003 / 1994.89 = 0.00291765 V s
        torque   = 1.5 x 7 x flux                    = 0.0306354 N m/A (the model's: 8.27 / 270 = 0.0306296)
        gains by the board's rule, 1 kHz:  ki = R x 165 / v_half x 2 pi x 1000 x 50e-6 x 32768 = 2469.82
                                           kp = L x 165 / v_half x 2 pi x 1000 x 4096          = 2334.75

 2. The lines of sim/16_identify/run.py that do these sums ("what the host works out from the board's raw
    figures") are READ FROM THAT FILE AND RUN, on 2000 random sets of raw figures. convert() must agree to
    1 part in 10^12 (the only room is the order of the multiplications). If run.py's sums change, or its lines
    can no longer be found, this fails.

usage: test_identify.py
"""
import math
import random
import sys

from common import ROOT, Report
from motorctl import identify as I
from motorctl import registers as R

report = Report("motorctl: identification results in physical units")

# ---------------------------------------------------------------------------------------------------------------
print("1. One set of raw figures against the hand calculation (within 0.1 %)")
r = I.convert(dv=119, di=496, tau=121, moved_low16=7021, dvq=6554, ds=-2378, flags=0b00000001, vbus_code=2409, pole_pairs=7,
              sensor_offset=6583, sensor_reversed=False, kp=2334, ki=2463, kff=1612)
HAND = [("bus voltage", r.bus_volts, 50.4031, "V"), ("volts in 1.0", r.v_half, 29.1003, "V"),
        ("resistance as measured", r.resistance_ohm, 0.0423134, "ohm"), ("winding alone", r.winding_resistance_ohm, 0.0391134, "ohm"),
        ("inductance", r.inductance_h, 15.9998e-6, "H"), ("back-EMF constant", r.flux_vs, 0.00291765, "V s"),
        ("torque constant", r.torque_constant, 0.0306354, "N m/A")]
for name, got, hand, unit in HAND:
    report(abs(got / hand - 1) < 1e-3, f"{name}: {got:.6g} {unit}, by hand {hand:.6g} ({(got / hand - 1) * 100:+.4f} %)")
kp, ki = I.gains_by_rule(r.resistance_ohm, r.inductance_h, r.v_half)
report(abs(kp / 2334.75 - 1) < 1e-3 and abs(ki / 2469.82 - 1) < 1e-3, f"gains by the board's rule: kp {kp:.2f}, ki {ki:.2f}; by hand 2334.75, 2469.82")
kp2, ki2 = I.gains_by_rule(r.resistance_ohm, r.inductance_h, r.v_half, slower=2)
report(abs(kp2 * 4 / kp - 1) < 1e-12 and abs(ki2 * 4 / ki - 1) < 1e-12, "made slower twice: both a quarter")
report(r.ok and r.complaints == [] and r.loop_slower == 0 and r.pole_pairs == 7, "flags 00000001: finished, no complaint")
report(len(r.lines()) == 8 and "42.3 mohm" in r.lines()[2] and "16.0 uH" in r.lines()[3] and "2.918 mV s" in r.lines()[6], "the printed form shows 42.3 mohm, 16.0 uH, 2.918 mV s")

# ---------------------------------------------------------------------------------------------------------------
print("2. The flags (identify.v: 0 done, 1 no current, 2 did not turn, 3 never reached speed, 4 abandoned or refused, 7:5 slower, 8 did not settle)")
text = (ROOT / "fpga/dual/rtl/identify.v").read_text()
report("// 0 done, 1 no current, 2 did not turn, 3 never reached speed, 4 abandoned or refused, 7:5 slower, 8 did not settle" in text, "identify.v still describes its flags so")
base = dict(dv=119, di=496, tau=121, moved_low16=0, dvq=6554, ds=2378, vbus_code=2409, pole_pairs=7)
for flags, ok, words, slower in ((0x141, False, ['did not settle'], 2), (0b00000011, False, ["no current"], 0), (0b00000101, False, ["did not turn"], 0), (0b00001001, False, ["never reached"], 0),
                                 (0b00010000, False, ["abandoned"], 0), (0b01000001, True, [], 2), (0b00000000, False, [], 0), (0b11101111, False, ["no current", "did not turn", "never reached"], 7)):
    x = I.convert(flags=flags, **base)
    report(x.ok == ok and len(x.complaints) == len(words) and all(any(w in c for c in x.complaints) for w in words) and x.loop_slower == slower,
           f"flags {flags:09b}: {'good' if x.ok else 'not good'}; {'; '.join(c.split(' (')[0].split(':')[0] for c in x.complaints) or 'no complaint'}; slower {x.loop_slower}")
x = I.convert(flags=0b00000011, dv=0, di=0, tau=0, moved_low16=0, dvq=0, ds=0, vbus_code=2409, pole_pairs=7)
report(math.isnan(x.resistance_ohm) and math.isnan(x.inductance_h) and math.isnan(x.flux_vs) and "not measured" in x.lines()[2],
       "no current difference and no speed difference: 'not measured', not a division by zero")

# ---------------------------------------------------------------------------------------------------------------
print("3. The same sums as sim/16_identify/run.py: its own lines, read from the file and run")
sys.path.insert(0, str(ROOT / "sim" / "14_closed_loop"))
import rig                                              # noqa: E402   (constants only: importing it builds nothing)
report((rig.FS_I, rig.CPR, rig.T_PWM) == (R.FS_I, R.CPR, R.T_PWM), f"the library's constants are rig.py's: {rig.FS_I} A full scale, {rig.CPR} counts a turn, {rig.T_PWM * 1e6:.0f} us a PWM period")
source = (ROOT / "sim/16_identify/run.py").read_text().splitlines()
STARTS = ["v_half = ", "r_seen = ", "l_seen = ", "speed = abs(", "flux_seen = "]
lines = [next((ln.strip() for ln in source if ln.strip().startswith(s)), None) for s in STARTS]
board_r = next((ln for ln in source if ln.startswith("BOARD_R = ")), None)
gains = [next((ln.strip() for ln in source if ln.strip().startswith(s)), None) for s in ("slower = ", "ki_hand = ", "kp_hand = ")]
found = report(all(lines) and board_r and all(gains), "run.py's five lines for the sums, its BOARD_R and its gain calculation are found")
if found:
    program = compile("\n".join(lines), "run.py's sums", "exec")
    gain_program = compile("\n".join(gains), "run.py's gains", "exec")
    names = {}
    exec(board_r, {}, names)
    report(names["BOARD_R"] == I.BOARD_R, f"the board's own resistance: {I.BOARD_R * 1e3:.1f} mohm in both")
    rng = random.Random(16)
    worst, bad, n_nan = 0.0, [], 0
    for k in range(2000):
        raw = dict(vbus_code=rng.randrange(1, 4096), dv=rng.randrange(-32768, 32768), di=rng.choice([0, rng.randrange(-32768, 32768)]) if k % 50 == 0 else rng.randrange(1, 32768),
                   tau=rng.randrange(0, 65536), dvq=rng.randrange(-32768, 32768), ds=0 if k % 77 == 0 else rng.randrange(-32768, 32768), pairs=rng.randrange(1, 64))
        flags = rng.randrange(16) << 5 | 1
        space = {"r": raw, "math": math, "FS_I": rig.FS_I, "CPR": rig.CPR, "T_PWM": rig.T_PWM}
        exec(program, space)
        mine = I.convert(dv=raw["dv"], di=raw["di"], tau=raw["tau"], moved_low16=0, dvq=raw["dvq"], ds=raw["ds"], flags=flags, vbus_code=raw["vbus_code"], pole_pairs=raw["pairs"])
        space.update(r_true=mine.resistance_ohm, l_true=mine.inductance_h, flags=flags)
        pairs_ = [(mine.v_half, space["v_half"]), (mine.resistance_ohm, space["r_seen"]), (mine.inductance_h, space["l_seen"]), (mine.flux_vs, space["flux_seen"])]
        if not any(math.isnan(v) for v in (mine.resistance_ohm, mine.inductance_h)):
            exec(gain_program, space)
            kp_, ki_ = I.gains_by_rule(mine.resistance_ohm, mine.inductance_h, mine.v_half, slower=(flags >> 5) & 7)
            pairs_ += [(kp_, space["kp_hand"]), (ki_, space["ki_hand"])]
        for a, b in pairs_:
            if math.isnan(a) or math.isnan(b):
                n_nan += 1
                if not (math.isnan(a) and math.isnan(b)):
                    bad.append((raw, a, b))
            elif a != b:
                err = abs(a - b) / max(abs(a), abs(b))
                worst = max(worst, err)
                if err > 1e-12:
                    bad.append((raw, a, b))
    report(not bad, f"2000 random sets of raw figures: the library and run.py's own lines agree (largest difference {worst:.1e} of the figure; "
           f"limit 1e-12; {n_nan} figures 'not measured' in both)" + (f"; {len(bad)} DIFFER, first {bad[0]}" if bad else ""))

report.finish("whether the board's raw figures are RIGHT for a motor (lesson 16 checks that, five made-up motors, in simulation only); "
              "the bus voltage is read when the results are read, not when they were measured, so a battery that sags during the "
              "run shifts R, L and the back-EMF constant by the same fraction; no real motor has been measured.")
