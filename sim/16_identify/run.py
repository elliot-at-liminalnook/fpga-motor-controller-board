#!/usr/bin/env python3
"""Lesson 16: the board finds out what motor is connected, then controls it. Five motors.

The FPGA's own code (fpga/dual/rtl/identify.v) is told one thing about each motor, a current that is safe to test it
with, and measures the rest: resistance, inductance, pole pairs, which way the sensor counts, where the sensor's zero
is, and the back-EMF constant. It sets its own current-loop gains from those. Then the host asks for a torque and
this script checks the motor makes it.

Everything runs in the simulation of lesson 14 (sim/14_closed_loop): the real Verilog, the board as drawn, a motor
model. README.md says what that does not cover.

THE FIVE MOTORS ARE MADE UP. The first is the ODrive D5065 the earlier lessons use (docs/system-map.md). The other
four are round figures typical of a kind of motor, not any maker's: nothing here is a datasheet value.

The check for each: what the board measured against what the motor model was built with, within a stated tolerance.

usage: run.py
"""
import math
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "14_closed_loop"))
import rig  # noqa: E402
from rig import FS_I, CPR, T_PWM, amps  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


KT_PER_KV = 8.27            # N m per A = 8.27 / (rpm per volt): the convention sim/05_motor_plant uses
BOARD_R = 0.0027 + 0.0005   # ohm in series with each winding on the board: one MOSFET (at most) and the shunt
# name, resistance (ohm), inductance (H), pole pairs, N m per A, rotor inertia (kg m2), friction (N m s/rad), dry friction (N m),
# test current (A), where the rotor starts (rad), sensor direction
MOTORS = [
    ("5065 outrunner, 270 rpm/V (ODrive D5065)", 0.039, 16e-6, 7, KT_PER_KV / 270, 1.0e-4, 1e-4, 0.002, 10, 1.234, +1),
    ("6374 outrunner, 170 rpm/V, sensor fitted backwards", 0.025, 22e-6, 7, KT_PER_KV / 170, 2.5e-4, 1e-4, 0.004, 10, 4.4, -1),
    ("wheel hub motor, 30 pole", 0.20, 0.50e-3, 15, 0.50, 3.0e-3, 1e-3, 0.02, 5, 0.3, +1),
    ("flat robot-joint motor, 42 pole, 100 rpm/V", 0.10, 60e-6, 21, KT_PER_KV / 100, 2.0e-4, 2e-4, 0.005, 8, 2.9, +1),
    ("small servo motor, 8 pole", 0.35, 0.90e-3, 4, 0.060, 3.0e-5, 5e-5, 0.003, 5, 5.5, -1),
]
T_IDENT, T_TORQUE, T_END = 20e-3, 1.24, 1.28     # the board measures its zero-current readings in its first 13 ms


def scenario(pair, ceiling=None):
    """pair: (channel, motor) for each motor on this board. The board has one identify.v for both channels."""
    s = rig.Scenario(T_END)
    for ch, m in pair:
        name, R, L, pairs, kt, J, B, drag, i_test, theta, sensor = m
        s.motor(ch, R=R, L=L, flux=kt / (1.5 * pairs), pairs=pairs, J=J, B=B, drag=drag, theta=theta, sensor=sensor)
        if ceiling is not None:
            s.write(2e-3, ch, 38, ceiling)  # set while OFF, takes effect after flux calibration
        s.write(1e-3, ch, 17, amps(i_test)); s.write(1e-3, ch, 5, 0); s.write(15e-3, ch, 0, 2); s.write(16e-3, ch, 0, 1)
    for ch, m in pair:
        s.write(T_IDENT, ch, 16, 1)                 # "find out the motor": nothing else is said about it
    for ch, m in pair:
        s.write(T_TORQUE, ch, 1, amps(m[8] / 2))    # afterwards: half the test current as torque, with whatever the board set up
    for ch in (1, 2):
        if ch not in [c for c, m in pair]:
            s.event(0, f"locked{ch}", 1)
    s.heartbeats(T_END)
    return s


print("Lesson 16: the board finds out what motor is connected, then controls it")
print("1. Build, and run the five motors (one motor per simulated board)")
rig.build()
# One motor to a board: the board finds out one motor at a time. Two of the five are on channel 2.
groups = [[(1, MOTORS[0])], [(2, MOTORS[1])], [(1, MOTORS[2])], [(2, MOTORS[3])], [(1, MOTORS[4])]]
# This low-inertia servo reaches the default 409 counts/ms during
# the torque window. Run it both with the default and a commissioned
# limit of 545 counts/ms (~3992 rpm). Never change the RTL default.
groups.append([(1, MOTORS[4])])
with ThreadPoolExecutor(rig.workers(6)) as pool:
    results = list(pool.map(lambda g: scenario(g[1], 545 if g[0]==4 else None).run(f"identify{g[0]}"), enumerate(groups)))

n = 1
for index, (group, (data, summary, events)) in enumerate(zip(groups, results)):
    trip = any(k.endswith("_TRIP") and v == 1 and t > 5e-3 for t, k, v in events)
    report(summary["acks"] == summary["frames"] and not trip,
           f"board {index+1}: {summary['acks']:.0f}/{summary['frames']:.0f} CAN FD frames acknowledged, trip {trip}")
    for ch, m in group:
        name, R, L, pairs, kt, J, B, drag, i_test, theta0, sensor = m
        r = summary["ident"][ch]
        flux = kt / (1.5 * pairs)
        n += 1
        print(f"{n}. {name}")
        print(f"        told: test current {i_test} A.   The model: {R * 1e3:.0f} mohm, {L * 1e6:.0f} uH, {pairs} pole pairs, {kt:.4f} N m/A")
        flags = int(r["flags"])
        slower = (flags >> 5) & 7                    # bits 7:5; bit 8 is "did not settle" (identify.v, 2026-12-10)
        report(flags & 1 and not flags & 0b1_0001_1110, f"the run finished with no complaint (flags {flags & 31:05b}, did not settle {flags >> 8}); the loop was made slower {slower} times to fit its gain register"
               f" ({1000 / 2 ** slower:.0f} Hz)")
        # what the host works out from the board's raw figures
        v_half = r["vbus_code"] / 4096 * 3.3 * (41.2 + 41.2 + 3.3) / 3.3 / math.sqrt(3)   # volts in 1.0 of the loop's voltage: bus / sqrt 3, from the bus divider backwards
        r_seen = r["dv"] / r["di"] * v_half / FS_I if r["di"] else float("nan")
        l_seen = r_seen * r["tau"] / 16 * T_PWM
        speed = abs(r["ds"]) * 2 * math.pi / CPR / (128 * T_PWM) * r["pairs"]         # electrical rad/s between the two points
        flux_seen = r["dvq"] / 32768 * v_half / speed if speed else float("nan")
        r_true, l_true = R + BOARD_R, L
        report(abs(r_seen / r_true - 1) < 0.05, f"resistance: {r_seen * 1e3:.1f} mohm measured, {r_true * 1e3:.1f} in the model with the board's own {BOARD_R * 1e3:.1f} (within 5 %)")
        report(abs(l_seen / l_true - 1) < 0.10, f"inductance: {l_seen * 1e6:.1f} uH measured, {l_true * 1e6:.1f} in the model (within 10 %: it is L / R that is measured, in PWM periods, and this one's is {l_true / r_true / T_PWM:.0f} of them)")
        report(r["pairs"] == pairs, f"pole pairs: {r['pairs']:.0f} measured ({r['moved']:.0f} counts in 6 electrical turns; {6 * CPR / pairs:.0f} would be exact)")
        report(r["dir"] == (sensor < 0), f"sensor direction: {'backwards' if r['dir'] else 'forwards'}, as the model")
        # the offset, judged where it matters: the electrical angle the FPGA would work out at the end of the run
        counts = (math.floor(sensor * data[f"theta{ch}"][-1] / (2 * math.pi) * CPR) - math.floor(sensor * theta0 / (2 * math.pi) * CPR)) % CPR
        believed = ((counts - r["offset"]) % CPR) * r["pairs"] * 2 * math.pi / CPR * (-1 if r["dir"] else 1)
        error = math.degrees((believed - pairs * data[f"theta{ch}"][-1] + math.pi) % (2 * math.pi) - math.pi)
        report(abs(error) < 8, f"sensor offset: {r['offset']:.0f} counts. With it the FPGA's electrical angle is {error:+.1f} degrees from the true one (within 8)")
        report(abs(flux_seen / flux - 1) < 0.06, f"back-EMF constant: {flux_seen * 1e3:.3f} mV s measured, {flux * 1e3:.3f} in the model (within 6 %). "
               f"As torque: {1.5 * r['pairs'] * flux_seen:.4f} N m/A against {kt:.4f}")
        # the gains it set for itself, against the rule they come from
        ki_hand = r_true * FS_I / v_half * 2 * math.pi * 1000 * T_PWM * 32768 / 2 ** slower
        kp_hand = l_true * FS_I / v_half * 2 * math.pi * 1000 * 4096 / 2 ** slower
        report(abs(r["ki"] / ki_hand - 1) < 0.06 and abs(r["kp"] / kp_hand - 1) < 0.11, f"its own gains: kp {r['kp']:.0f}, ki {r['ki']:.0f}. By hand from the model's figures: {kp_hand:.0f}, {ki_hand:.0f} (within 11 % and 6 %)")
        # then control: half the test current as torque
        keep = (data["t"] > T_TORQUE + 15e-3) & (data["t"] < T_END - 1e-3)
        iq, idd = float(np.mean(data[f"iq_true{ch}"][keep])), float(np.mean(data[f"id_true{ch}"][keep]))
        want = i_test / 2
        if index==5:
            late = data["t"]>T_END-1e-3
            cross = keep & (data["speed1"]>=409)
            report(np.any(cross) and np.all(data["iq_ref1"][late]==0)
                   and np.all(data["state1"][late]==1) and np.max(data["speed1"][keep])<450,
                   f"default servo ceiling reached, demand cut in RUN, peak {max(data['speed1'][keep]):.0f} counts/ms, "
                   f"mean {iq:.2f} A over the same window")
            continue
        if index==4:
            report(409<max(data["speed1"][keep])<545 and np.all(data["iq_ref1"][keep]>0),
                   "servo at commissioned ceiling setting passes the default threshold under torque")
        report(abs(iq / want - 1) < 0.05 and abs(idd) < 0.08 * want,
               f"then asked for {want:.1f} A of torque: {iq:.2f} A across the magnets, {idd:+.2f} A along them (within 5 % and 8 % of it): {kt * iq:.3f} N m, {kt * want:.3f} asked")
print("NOT covered: see README.md. In short: a motor that cannot turn freely, noise, a sensor other than 8192 counts, reading the results back over CAN (they are read from inside the simulation).")
sys.exit(0 if ok else 1)
