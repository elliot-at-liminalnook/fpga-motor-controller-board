#!/usr/bin/env python3
"""Lesson 21: faults at speed. What the board and the FPGA do, together, when something breaks while the motor turns.

Twenty-three runs in the simulation of lesson 14 (sim/14_closed_loop): the real Verilog, the board as drawn, two motors
(ODrive D5065 figures, as lesson 15), a battery of 50.4 V with 0.05 ohm. scenarios.py says what is done in each.

  2. the board's trip at top speed, battery connected and battery lead open; a short across two motor wires
  3. the stop line and the watchdog at top speed
  4. the heartbeat lost at top speed; braking with the battery lead open
  5. the position sensor: cable out, one wire stuck, counts that were never made
  6. a converter's data wire stuck, a current amplifier stuck
  7. the battery sagging to 18 V and coming back; the battery lost while driving
  8. starting again after each fault

Each figure is checked against one worked out by hand here, within a stated tolerance. WHERE THE OUTCOME IS UNSAFE OR A
RATING IS EXCEEDED THE CHECK IS LEFT FAILING, and README.md says what should change. So this script fails as a whole
until those changes are made (or the owner decides they are not wanted and the check is rewritten to say so).

usage: run.py           (five to eight minutes; FAULTS_REUSE=1 reads the last run's results instead of running again)
"""
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import scenarios as sc
from scenarios import (B, BATTERY, FLUX, J, KT, L_MOTOR, PAIRS, R_MOTOR, SUPPLY_R, T_C, T_F, T_GO, rig)

from rig import CLK, FS_I, T_PWM  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"        {text}")


# ---- the board's figures, each with where it comes from
R = R_MOTOR + 0.0027 + 0.0005           # ohm in series with each winding: the motor, one MOSFET, the shunt (lesson 15)
C_BUS = 14 * 100e-6 + 24 * 1.5e-6 + 2 * 100e-9       # F: the bulk capacitors and the ceramics on the bus (board/dual/circuit.py)
V_OV = 3.3 * 23.7 / 33.7 * (41.2 + 41.2 + 3.3) / 3.3      # V: the over-voltage trip, 60.3 V (lesson 15)
TAU_OV = (82.4e3 * 3.3e3 / 85.7e3) * 100e-9               # s: the bus reading's filter, 3.17 kohm and 100 nF: 0.32 ms
I_TRIP = 80.0                           # A: the overcurrent comparators
V_DIODE = 0.70                          # V: a MOSFET's own diode, as the rig models it (netlist.py)
DEAD = rig.timing_fraction()  # linear modulation estimate, excludes clipping near the rails
# What is on the bus and what each stands. ABSOLUTE maximum unless said.
RATINGS = [
    (80.0, "the gate driver's supply pin VM (DRV8353, SLVSDY6A p10: 80 V absolute maximum)"),
    (80.0, "the fourteen bulk capacitors (100 uF 80 V B40910A0107M100: TDK B40910 p9, no surge credit)"),
    (100.0, "the MOSFETs (IPB027N10N5, Rev. 2.4 p4: 100 V breakdown at least)"),
    (100.0, "the 12 V regulator's input (LM5164, SNVSAU4D p4: 100 V absolute maximum)"),
    (100.0, "the bus ceramics (100 V: the value in circuit.py)"),
    (102.0, "the gate driver's VDRAIN pin (SLVSDY6A p10)"),
]
V_ABS = min(v for v, _ in RATINGS)      # 80 V
V_DRV_REC = 75.0                        # V: the most the gate driver's VM is meant to work at (SLVSDY6A p11, recommended)
TVS_FIRST, TVS_LAST = 64.4, 71.2        # V: the surge diode's breakdown, least and most (Vishay SMBJ58A, doc. 88392 p2)
TVS_STEADY_W = 5.0                      # W: all it can lose for more than an instant, on an infinite heatsink (p1)
FET_PULSE_A, FET_A_HOT = 664.0, 127.0   # A: the MOSFET's pulsed current, and its steady current with its case at 100 C (p3)
DRV_SLEEP = 1e-3                        # s: ENABLE low to "sleep", at most (SLVSDY6A p12, tSLEEP). No least figure is given.
WDT = 1.0e-3                            # s: the watchdog's time as the rig has it (netlist.py: the shorter of 1.0 to 1.1 ms)
DRV_UVLO = 8.8                          # V: the gate driver stops below 8.0 to 8.8 V on VM (SLVSDY6A p15)
WAKE, ZERO, I_SLEW = 24 * T_PWM, 40 * T_PWM, 8.0 / T_PWM        # channel_core.v: 1.2 ms, 2.0 ms, 8 A a period
RAMP_A = 60 / 32768 * FS_I / T_PWM      # A/s: safety.v's ramp, 60 counts a period


def e_ll(w):
    """The motor's own voltage between two of its wires, at its peak, at w rad/s."""
    return math.sqrt(3) * FLUX * PAIRS * w


def z(w):
    return math.hypot(R, w * PAIRS * L_MOTOR)


def when(events, name, value=None, after=0.0):
    for t, key, v in events:
        if key == name and t >= after and (value is None or v == value):
            return t
    return None


def mean(data, name, t0, t1):
    keep = (data["t"] >= t0) & (data["t"] < t1)
    return float(np.mean(data[name][keep]))


def at(data, name, t):
    return float(data[name][min(int(np.searchsorted(data["t"], t)), len(data["t"]) - 1)])


def window(run, key, i):
    """The largest (or lowest) figure between mark i and the next one (or the end): sim.cpp keeps it clock by clock."""
    (data, summary, events), s = run
    marks = s.marks
    if i + 1 < len(marks):
        got = [v for t, k, v in events if k == key and abs(t - marks[i + 1]) < 2e-6]
        return got[0]
    return summary[{"PEAK1": "peak1", "PEAK2": "peak2", "VBUS_MAX": "vbus_max", "VBUS_MIN": "vbus_min", "TVS_J": "tvs_joules", "TVS_PEAK": "tvs_peak"}[key]]


def state(data, ch, t):
    """The FPGA's status register at t: (state 0 off 1 run 2 ramp, over, link, sense, tripped)."""
    st = int(at(data, f"status{ch}", t))
    return st & 3, (st >> 3) & 1, (st >> 4) & 1, (st >> 6) & 1, (st >> 7) & 1


def rpm(w):
    return w * 30 / math.pi


def over(v):
    """What on the bus v volts is over."""
    return [what for limit, what in RATINGS if v > limit]


def hand_ov(v0, power, c_filter=100e-9, c_bus=C_BUS):
    """By hand, stepped in time because it has no closed form: a steady power into the bus capacitors from v0, the bus
    reading's filter behind it, and the trip when the filtered reading passes 60.3 V. Returns (time, bus voltage then)."""
    tau, v, y, t, h = TAU_OV * c_filter / 100e-9, v0, v0, 0.0, 1e-7
    while y < V_OV and t < 0.05:
        v += power / (c_bus * v) * h
        y += (v - y) / tau * h
        t += h
    return t + 0.6e-6, v                 # the comparator's own delay (LM339LV, netlist.py)


def top(data, ch=1):
    """Speed, bus and currents just before the fault."""
    return (mean(data, f"omega{ch}", T_F - 4e-3, T_F), mean(data, "vbus", T_F - 4e-3, T_F), mean(data, f"id_true{ch}", T_F - 4e-3, T_F), mean(data, f"iq_true{ch}", T_F - 4e-3, T_F))


def power_back(data, chans, t0, t1):
    """By hand, what the motors push into the bus: torque x speed less the heat in the windings, from the currents and speeds of the run."""
    return sum(-KT * mean(data, f"iq_true{c}", t0, t1) * mean(data, f"omega{c}", t0, t1)
               - 1.5 * R * (mean(data, f"iq_true{c}", t0, t1) ** 2 + mean(data, f"id_true{c}", t0, t1) ** 2) for c in chans)


print("Lesson 21: faults at speed")
print(f"1. Build, and run the {len(sc.RUNS)} cases (sixteen at a time; five to eight minutes)")
t_start = time.time()
rig.build()
if os.environ.get("FAULTS_REUSE"):
    rig.Scenario.run = lambda self, name: rig.load(name)
order = sorted(sc.RUNS, key=lambda n: n not in ("heartbeat", "enc_drift", "trip_batt", "stop", "watchdog"))      # the longest first
with ThreadPoolExecutor(rig.workers(16)) as pool:
    jobs = {n: pool.submit(sc.RUNS[n]) for n in order}
    run = {n: j.result() for n, j in jobs.items()}
report(all(r[0][1]["acks"] == r[0][1]["frames"] for r in run.values()) and all(r[0][1]["shoot_through_clocks"] == 0 for r in run.values()),
       f"every CAN FD frame of the {len(run)} runs was acknowledged, and at no time in any run were both MOSFETs of a leg on")

# ================================================================================================ 2
print("2. The board's trip at top speed, with field weakening at work (30 A of it): the bridge goes off at once")
(data, summary, events), s = run["trip_batt"]
w, vbus, id0, iq0 = top(data)
e = e_ll(w)
report(e > 1.1 * vbus, f"before the trip: {rpm(w):.0f} rpm, {iq0:.1f} A of torque and {-id0:.1f} A against the magnets, bus {vbus:.1f} V. The motor's own voltage between two wires is "
       f"sqrt 3 x flux x speed = {e:.1f} V at its peak: {100 * (e / vbus - 1):.0f} % ABOVE the bus (wanted: at least 10 %, or this is not the case the lesson is about)")
t_off = when(events, "M1_GATES_OFF", 1, T_F)
report(t_off is not None and t_off - T_F < 0.25e-6 + 2 / CLK, f"trip latch set: every gate is off {(t_off - T_F) * 1e9:.0f} ns later in the rig, which gives the path from the latch to the gates no delay of its own. By hand, the gate driver's 200 ns "
       f"(SLVSDY6A p12) and the trip gates' few ns: the check allows up to 0.31 us")
# (a) battery connected
peak, vmax = window(run["trip_batt"], "PEAK1", 1), max(window(run["trip_batt"], "VBUS_MAX", 0), window(run["trip_batt"], "VBUS_MAX", 1))
hand_i = (e - BATTERY - 2 * V_DIODE) / (2 * z(w))
back = -mean(data, "ibatt", T_F + 0.5e-3, T_F + 2.5e-3)
report(0.5 * hand_i < peak < 1.1 * hand_i, f"(a) battery connected: current flows back through the MOSFETs' diodes, unasked: at most {peak:.1f} A in a winding. By hand, (motor's {e:.1f} V - battery {BATTERY} V - two diodes) "
       f"/ (two windings' {2 * z(w) * 1e3:.0f} mohm at this speed) = {hand_i:.1f} A if it flowed all the time (allowed: from half of that to 10 % over)")
report(abs(vmax - (BATTERY + back * SUPPLY_R)) < 0.5 and not over(vmax) and vmax < V_OV, f"    the bus rises to {vmax:.2f} V at most. By hand, battery + the {back:.1f} A going back x {SUPPLY_R} ohm = {BATTERY + back * SUPPLY_R:.2f} V (within 0.5 V). "
       f"Nothing is near its limit: the trip is at {V_OV:.1f} V, the lowest rating {V_ABS:.0f} V")
# (b) battery lead open at that instant
(data_o, summary_o, events_o), s_o = run["trip_open"]
w_o, vbus_o, id_o, iq_o = top(data_o)
vmax_o = window(run["trip_open"], "VBUS_MAX", 1)
hand_v = e_ll(w_o) - 2 * V_DIODE
kinetic, magnetic = 0.5 * J * w_o ** 2, 0.75 * L_MOTOR * (id_o ** 2 + iq_o ** 2)
took = 0.5 * C_BUS * (vmax_o ** 2 - vbus_o ** 2)
report(hand_v - 1.5 < vmax_o < hand_v + 0.3, f"(b) battery lead OPEN at that instant (bus = {C_BUS * 1e3:.2f} mF and nothing else): the bus rises to {vmax_o:.1f} V and stays. By hand it can rise only until it equals "
       f"the motor's own voltage less two diodes: {hand_v:.1f} V (within -1.5 and +0.3 V: the charging gets weaker as the bus nears that, while the rotor slows)")
note(f"The energy sum gives no useful limit: the rotor holds 1/2 J w2 = {kinetic:.0f} J and the windings 3/4 L I2 = {magnetic * 1e3:.0f} mJ; all of it in the capacitors would be "
     f"{math.sqrt(vbus_o ** 2 + 2 * (kinetic + magnetic) / C_BUS):.0f} V. Only {took:.2f} J went in: the diodes pass current only while the motor's voltage is above the bus.")
report(not over(vmax_o) and vmax_o < V_OV and summary_o["tvs_joules_all"] == 0, f"    {vmax_o:.1f} V is under the {V_OV:.1f} V trip, under the surge diode's earliest {TVS_FIRST} V (it took no current), under the gate driver's {V_DRV_REC:.0f} V working limit "
       f"and the {V_ABS:.0f} V of the gate driver and bulk capacitors. NOTHING EXCEEDS ITS RATING with 30 A of field weakening")
# the rule, and where it stops being safe
per_rpm = e_ll(1.0) * math.pi / 30
note(f"THE RULE (there is no brake resistor: board/features.md, cut 5): with the bridge off and the battery gone, bus = {per_rpm * 1e3:.2f} mV per rpm - {2 * V_DIODE:.1f} V for this motor,")
note("whatever the rotor's inertia; inertia only sets how long it lasts. Speeds at which that reaches: " + ", ".join(f"{name} {(v + 2 * V_DIODE) / per_rpm:.0f} rpm" for v, name in
     ((V_OV, f"the trip's {V_OV:.1f} V"), (TVS_FIRST, f"the surge diode's {TVS_FIRST} V"), (V_DRV_REC, f"the gate driver's {V_DRV_REC:.0f} V"), (V_ABS, f"the {V_ABS:.0f} V parts"))))
(data_d, summary_d, events_d), s_d = run["trip_open_deep"]
w_d, vbus_d, id_d, iq_d = top(data_d)
vmax_d, joules = window(run["trip_open_deep"], "VBUS_MAX", 1), summary_d["tvs_joules_all"]
hand_d = e_ll(w_d) - 2 * V_DIODE
watts = joules / (data_d["t"][-1] - T_F)
report(TVS_FIRST < vmax_d < hand_d + 0.3, f"the same with {sc.FW_DEEP} A of field weakening (lesson 15 ran this; the FPGA allows it): {rpm(w_d):.0f} rpm, and after the trip with the battery open the bus goes to {vmax_d:.1f} V. "
       f"By hand {hand_d:.1f} V with no surge diode; with one that starts at its earliest, {TVS_FIRST} V, between the two")
report(watts < TVS_STEADY_W, f"    THE SURGE DIODE then carries the motor's current for as long as the rotor is above {(TVS_FIRST + 2 * V_DIODE) / per_rpm:.0f} rpm: {joules:.2f} J in the {(data_d['t'][-1] - T_F) * 1e3:.0f} ms run, {watts:.0f} W, "
       f"and still going. It can lose {TVS_STEADY_W:.0f} W (SMBJ58A p1). EXCEEDED, by a rotor with no load on it; a real load's inertia makes it last longer. A surge diode that fails, fails as a short across the bus")
# a short across two motor wires at top speed
(data_s, summary_s, events_s), s_s = run["short_speed"]
t80, t_off = when(events_s, "M1_OVER_80A", 1, T_F), when(events_s, "M1_GATES_OFF", 1, T_F)
peak_s = window(run["short_speed"], "PEAK1", 0)
hand_peak = I_TRIP + (t_off - t80) * 50.4 / 2e-6 if t80 and t_off else float("nan")
report(t80 is not None and t_off is not None and t_off - t80 < 2.5e-6 and peak_s < 1.1 * hand_peak and peak_s < FET_PULSE_A,
       f"two motor wires shorted at top speed (10 mohm, 2 uH of cable): 80 A is passed {(t80 - T_F) * 1e6:.1f} us later and every gate is off {(t_off - t80) * 1e6:.2f} us after that (by hand under 2.5 us: filter, comparator, driver). "
       f"Peak in the bridge {peak_s:.0f} A; by hand 80 A + {(t_off - t80) * 1e6:.2f} us x bus / 2 uH = {hand_peak:.0f} A (within +10 %). The MOSFET's pulse rating is {FET_PULSE_A:.0f} A")
amp = float(np.max(np.abs(data_s["ia1"][(data_s["t"] > T_F + 1e-3) & (data_s["t"] < T_F + 6e-3)])))
w_s = mean(data_s, "omega1", T_F + 1e-3, T_F + 6e-3)
hand_amp = e_ll(w_s) / math.hypot(2 * R_MOTOR + 0.010, w_s * PAIRS * (2 * L_MOTOR + 2e-6))
report(abs(amp / hand_amp - 1) < 0.05, f"    the short then carries the MOTOR's own current, which the board cannot see or stop: {amp:.0f} A peak. By hand, its voltage / (two windings and the cable) = {hand_amp:.0f} A (within 5 %). "
       f"The bus: {window(run['short_speed'], 'VBUS_MAX', 0):.1f} V at most")

# ================================================================================================ 3
print("3. The stop line and the watchdog at top speed, both channels")
(data, summary, events), s = run["stop"]
t_off = [when(events, f"M{c}_GATES_OFF", 1, T_F) for c in (1, 2)]
t_off_s = when(run["stop_sleep"][0][2], "M1_GATES_OFF", 1, T_F)
report(all(t is not None and t - T_F <= DRV_SLEEP + 1e-6 for t in t_off + [t_off_s]),
       f"stop line low: the gates are off {(max(t_off) - T_F) * 1e6:.2f} us later if the gate driver obeys its ENABLE pin at once (lesson 14's rig), {(t_off_s - T_F) * 1e3:.2f} ms later if it takes all the time its "
       f"datasheet allows ('at most 1 ms', SLVSDY6A p12: the ONLY figure given). So: somewhere between 0 and 1 ms. The stop line acts on ENABLE alone; the six commands are not taken low")
vmax = max(window(run["stop"], "VBUS_MAX", 0), window(run["stop"], "VBUS_MAX", 1))
back = -mean(data, "ibatt", T_F + 1.5e-3, T_F + 3.5e-3)
peaks = [window(run["stop"], f"PEAK{c}", 1) for c in (1, 2)]
w, vb, _, _ = top(data)
hand_i = (e_ll(w) - BATTERY - 2 * V_DIODE) / (2 * z(w))
report(abs(BATTERY + back * SUPPLY_R - mean(data, "vbus", T_F + 1.5e-3, T_F + 3.5e-3)) < 0.5 and vmax < V_OV and all(0.4 * hand_i < p < 1.1 * hand_i for p in peaks),
       f"both bridges off at {rpm(w):.0f} rpm: {back:.1f} A goes back into the battery, the bus sits at {mean(data, 'vbus', T_F + 1.5e-3, T_F + 3.5e-3):.2f} V (by hand battery + current x {SUPPLY_R} ohm = {BATTERY + back * SUPPLY_R:.2f} V, within 0.5 V) "
       f"and never passes {vmax:.1f} V. In a winding at most {peaks[0]:.1f} and {peaks[1]:.1f} A (by hand under {hand_i:.1f} A, as part 2). With the battery open, part 2's rule holds for two motors as for one")
(data_w, summary_w, events_w), s_w = run["watchdog"]
t_wdt, t_gate = when(events_w, "WDT_OK", 0, T_F), when(events_w, "M1_GATES_OFF", 1, T_F)
report(t_wdt is not None and T_PWM < t_wdt - T_F <= WDT + 2 / CLK and t_gate - T_F <= WDT + DRV_SLEEP + 1e-6,
       f"the watchdog's line stops changing: 'fed' goes low {(t_wdt - T_F) * 1e3:.2f} ms later (by hand its {WDT * 1e3:.1f} ms, less the time since the last edge), and with the gate driver at its slowest the gates are off "
       f"{(t_gate - T_F) * 1e3:.2f} ms after the line stopped (by hand at most {(WDT + DRV_SLEEP) * 1e3:.1f} ms). Bus at most {max(window(run['watchdog'], 'VBUS_MAX', 0), window(run['watchdog'], 'VBUS_MAX', 1)):.1f} V")
# does it start again by itself?
for name, title, t_back in (("stop", "the stop line goes high again 20 ms later, at speed", T_F + 20e-3), ("stop_still", "the same with the rotors clamped at 30 A, stop line low for 10 ms", T_C + 10e-3),
                            ("watchdog", "the watchdog's line starts changing again", T_F + 20e-3)):
    (d2, su2, ev2), s2 = run[name]
    again = when(ev2, "M1_GATES_OFF", 0, t_back)
    trip = when(ev2, "M1_TRIP", 1, t_back)
    st = state(d2, 1, t_back - 1e-3)[0]
    report(again is None, f"{title}: " + ("the bridge stays off until the host asks" if again is None else
           f"THE BRIDGE STARTS AGAIN BY ITSELF {(again - t_back) * 1e3:.2f} ms later. The FPGA never knew it was stopped (its state read {'run' if st == 1 else st} throughout; the stop line and the watchdog do not reach it), "
           f"so its sums ran up against a dead bridge" + (f", and the first pulses reach {window(run[name], 'PEAK1', len(s2.marks) - 1):.0f} A: the overcurrent trip ends it {(trip - again) * 1e6:.0f} us after the restart" if trip else ", and the motor is driven again")))

# ================================================================================================ 4
print("4. The heartbeat lost at top speed: the FPGA brakes first, then switches off")
(data, summary, events), s = run["heartbeat"]
w, vb, id0, iq0 = top(data)
last_beat = 2e-4 + math.floor((T_F - 2e-4) / 2e-3) * 2e-3      # scenarios.beats: one every 2 ms from 0.2 ms
link = data["t"][(data["t"] > T_F) & ((data["status1"].astype(int) >> 4) & 1 == 1)]
t_link = float(link[0]) if len(link) else float("nan")
report(abs(t_link - last_beat - 200 * T_PWM) < 0.5e-3, f"the link counts as lost {(t_link - last_beat) * 1e3:.1f} ms after the last heartbeat (by hand 200 periods = 10.0 ms, within 0.5 ms: a frame takes 0.1 ms to arrive)")
on = data["en1"] > 0.5
off_at = float(data["t"][(data["t"] > t_link) & ~on][0]) if np.any((data["t"] > t_link) & ~on) else float("nan")
if off_at == off_at:
    braking = (data["t"] > t_link + 3e-3) & (data["t"] < off_at - 6e-3)
    iqb, w_off = float(np.mean(data["iq_true1"][braking])), mean(data, "omega1", off_at - 1e-3, off_at)
    w_then = at(data, "omega1", t_link)
    t_hand = J / B * math.log((KT * 10 + B * w_then) / (KT * 10 + B * w_off))
    report(abs(iqb / -10 - 1) < 0.10 and abs((off_at - t_link) / t_hand - 1) < 0.25 and state(data, 1, off_at + 2e-3)[0] == 0,
           f"it brakes at {iqb:.1f} A (10 A intended, within 10 %) with field weakening still at work, from {rpm(w_then):.0f} to {rpm(w_off):.0f} rpm in {(off_at - t_link) * 1e3:.0f} ms "
           f"(by hand J / B x ln(...) = {t_hand * 1e3:.0f} ms, within 25 %), then switches off: IT COMPLETES")
    t0, t1 = t_link + 3e-3, off_at - 6e-3
    p = power_back(data, (1,), t0, t1)
    vb_brake, vmax = mean(data, "vbus", t0, t1), window(run["heartbeat"], "VBUS_MAX", 1)
    after = (data["t"] > off_at + 0.5e-3) & (data["t"] < sc.T_BEATS_BACK)
    peak_after = float(np.max(np.abs(np.stack([data[f"i{q}1"][after] for q in "abc"]))))
    report(abs(vb_brake - (BATTERY + p / vb_brake * SUPPLY_R)) < 0.5 and vmax < V_OV and peak_after < 1.0,
           f"meanwhile the bus is {vb_brake:.2f} V. By hand: (torque x speed - heat) = {p:.0f} W into the battery is {p / vb_brake:.1f} A x {SUPPLY_R} ohm above {BATTERY} V = {BATTERY + p / vb_brake * SUPPLY_R:.2f} V (within 0.5 V). "
           f"Highest {vmax:.1f} V. After the bridge is off no current flows at all ({peak_after:.2f} A at most): the motor's voltage is by then under the bus")
else:
    report(False, "the bridge NEVER SWITCHED OFF in the time run")
# the battery lead opens while it brakes
for name, chans, title in (("heartbeat_open", (1,), "the battery's lead opens while the FPGA is braking at 10 A"),
                           ("brake_open1", (1,), f"the HOST brakes at {sc.BRAKE_I:.0f} A from top speed and the battery's lead opens (a battery that cuts itself off when charged hard)"),
                           ("brake_open2", (1, 2), "the same with BOTH channels braking"), ("brake_open2_fast", (1, 2), None)):
    (d2, su2, ev2), s2 = run[name]
    t_open = when(ev2, "supply_r", None, T_F)
    t_trip = when(ev2, "M1_TRIP", 1, t_open)
    vmax = window(run[name], "VBUS_MAX", 1)
    if t_trip is None:
        report(False, f"{title or name}: the over-voltage trip NEVER ACTED; the bus reached {vmax:.1f} V"); continue
    v0 = at(d2, "vbus", t_open - 1e-4)
    p = power_back(d2, chans, t_open - 0.5e-3 if name != "heartbeat_open" else t_open, t_open if name != "heartbeat_open" else t_trip)
    cf = sc.C_PROPOSED if name.endswith("fast") else 100e-9
    t_hand, v_hand = hand_ov(v0, p, cf)
    if title is None:
        before = window(run["brake_open2"], "VBUS_MAX", 1)
        report(abs((t_trip - t_open) / t_hand - 1) < 0.25 and v_hand - 2 < vmax < v_hand + 5 and vmax < before - 5,
               f"    PROPOSED, tried here: the bus reading's filter capacitor {sc.C_PROPOSED * 1e9:.0f} nF in place of 100 nF (0.03 ms in place of 0.32 ms). The trip acts {(t_trip - t_open) * 1e3:.2f} ms after the lead opens "
               f"(by hand {t_hand * 1e3:.2f} ms) and the bus stops at {vmax:.1f} V in place of {before:.1f} V (by hand {v_hand:.1f} V when the trip acts)")
        continue
    report(abs((t_trip - t_open) / t_hand - 1) < 0.25 and v_hand - 2 < vmax < v_hand + 5 and not over(vmax),
           f"{title}: {p:.0f} W now goes into {C_BUS * 1e3:.2f} mF. The over-voltage trip ({V_OV:.1f} V, behind a 0.32 ms filter) acts {(t_trip - t_open) * 1e3:.2f} ms later (by hand {t_hand * 1e3:.2f} ms, within 25 %) "
           f"and the bus stops at {vmax:.1f} V (by hand {v_hand:.1f} V when the trip acts; allowed -2 to +5 V: the windings' current takes time to stop). Under the {V_ABS:.0f} V parts by {V_ABS - vmax:.1f} V"
           + (f"; OVER the surge diode's earliest {TVS_FIRST} V" if vmax > TVS_FIRST else "") + (f"; {V_DRV_REC - vmax:.1f} V under the gate driver's {V_DRV_REC:.0f} V working limit" if vmax > TVS_FIRST else "")
           + (f". The surge diode (at its latest, {TVS_LAST} V) took {su2['tvs_joules_all']:.2f} J" if su2["tvs_joules_all"] > 0 else ""))
note("The bus then STAYS there: nothing on the board discharges it (no brake resistor), only the regulators' own draw, which the rig leaves out.")

# ================================================================================================ 5
print("5. The position sensor fails")
(data, summary, events), s = run["enc_top"]
w, vb, id0, iq0 = top(data)
e_ph, we = FLUX * PAIRS * w, PAIRS * w
i0 = math.hypot(id0, iq0)
for ch, t_f, what in ((1, T_F, "(a) cable out at top speed (A and B stay as they are)"), (2, T_F + 5e-3, "(b) wire A stuck low at top speed")):
    t_trip = when(events, f"M{ch}_TRIP", 1, t_f)
    lo, hi = math.sqrt(2 * L_MOTOR * (I_TRIP - i0) / (e_ph * we)), math.sqrt(2 * L_MOTOR * (I_TRIP + i0) / (e_ph * we)) + 1.5 * T_PWM + 2.5e-6
    peak = window(run["enc_top"], f"PEAK{ch}", ch - 1)
    keep = (data["t"] > t_f) & (data["t"] < t_f + 1e-3)
    report(t_trip is not None and lo < t_trip - t_f < hi and peak < I_TRIP + 3.5e6 * 2.5e-6 + 1,
           f"{what}: the FPGA's angle stops, the motor's voltage turns on without it, and the current runs away: the board's overcurrent trip acts {(t_trip - t_f) * 1e6:.0f} us later, peak {peak:.1f} A. "
           f"By hand the mismatch grows as E w t, so the current as E w t2 / 2L: {lo * 1e6:.0f} us at the soonest, {hi * 1e6:.0f} us with 1.5 periods before the FPGA's next output. "
           f"Torque meanwhile: down to {float(np.min(data[f'torque{ch}'][keep])):.1f} N m from {KT * iq0:+.2f}")
st = state(data, 1, T_F + 10e-3)
note(f"Detected only by the overcurrent trip (status: tripped {st[4]}, sensor fault {st[3]}). The FPGA has NO check on the position sensor: at speed the trip stands in for one, below it nothing does (next).")
(data, summary, events), s = run["enc_low"]
w2, w1 = at(data, "omega2", sc.T_LOW2), at(data, "omega1", sc.T_LOW1)
w_cap = math.sqrt(4 * KT * 30 / (PAIRS * J))
late2, late1 = (data["t"] > sc.T_LOW2 + 10e-3), (data["t"] > sc.T_LOW1 + 5e-3)
swings = int(np.sum(np.diff(np.sign(data["omega2"][late2])) != 0))
tq2, tq1 = float(np.max(np.abs(data["torque2"][late2]))), float(np.mean(data["torque1"][late1]))
trips = [k for t, k, v in events if k.endswith("_TRIP") and v == 1 and t > T_GO]
report(w2 < w_cap < w1 and swings >= 2 and float(np.min(data["omega1"][late1])) > 0 and abs(tq2 / (KT * 30) - 1) < 0.10 and abs(tq1) < 0.4 * KT * 30 and not trips,
       f"(a) cable out at low speed, 30 A asked, no field weakening: NO trip, NO fault. The FPGA holds 30 A at a fixed angle, like a stepper motor. Below sqrt(4 Kt I / (pairs x J)) = {rpm(w_cap):.0f} rpm (by hand: the rotor's "
       f"energy against the depth of one pole's torque well) the rotor is caught: at {rpm(w2):.0f} rpm it was, and swings to and fro ({swings} reversals) under +-{tq2:.2f} N m (by hand +-Kt I = {KT * 30:.2f}, within 10 %). "
       f"At {rpm(w1):.0f} rpm it was not: it turns on, its torque flipping at every pole, {tq1:+.2f} N m on average (by hand none from the 30 A, which pulls as much as it pushes over a pole; what is left is the braking of the current the motor's own voltage drives; allowed 40 % of Kt I), up to {window(run['enc_low'], 'PEAK1', 0):.0f} A in a winding")
st1, st2 = state(data, 1, data["t"][-1]), state(data, 2, data["t"][-1])
report(st1[0] != 1 or st2[0] != 1, f"    DETECTED? " + ("yes" if st1[0] != 1 or st2[0] != 1 else "NO. Both channels still report 'running', no fault, speed 0, and would for ever. The host asked for torque and has a locked or shaking shaft at full current"))
(data, summary, events), s = run["enc_burst"]
w, vb, id0, iq0 = top(data)
w2 = at(data, "omega2", T_F)
texts, good = [], True
for ch, wm, n, i_now, v_now in ((1, w, sc.BURST[0], math.hypot(id0, iq0), FLUX * PAIRS * w), (2, w2, sc.BURST[1], 30.0, FLUX * PAIRS * w2 + R * 30)):
    delta = n * PAIRS / 8192 * 2 * math.pi
    lo = L_MOTOR * (I_TRIP - i_now) / (2 * math.sin(delta / 2) * v_now)
    t_trip = when(events, f"M{ch}_TRIP", 1, T_F)
    good &= t_trip is not None and lo < t_trip - T_F < lo + 1.5 * T_PWM + 2.5e-6
    texts.append(f"{n} counts ({math.degrees(delta):.0f} electrical degrees) at {rpm(wm):.0f} rpm: trip {((t_trip or 9) - T_F) * 1e6:.0f} us later (by hand {lo * 1e6:.0f} to {(lo + 1.5 * T_PWM + 2.5e-6) * 1e6:.0f} us: "
                 f"the voltage is suddenly wrong by 2 sin(angle / 2) of itself), peak {window(run['enc_burst'], f'PEAK{ch}', 0):.0f} A")
report(good, "(c) counts the rotor never made, all within 45 us: " + "; ".join(texts) + ". A large sudden error is caught by the overcurrent trip")
(data, summary, events), s = run["enc_drift"]
trips = [k for t, k, v in events if k.endswith("_TRIP") and v == 1 and t > T_F]
d1, d2 = (n * PAIRS / 8192 * 2 * math.pi for n in sc.DRIFT)
t0, t1 = T_F + 5e-3, T_F + 15e-3
f_iq, f_id = mean(data, "iq_fpga1", t0, t1) * FS_I / 32768, mean(data, "id_fpga1", t0, t1) * FS_I / 32768
hand_q1, hand_d1 = f_iq * math.cos(d1) + f_id * math.sin(d1), f_id * math.cos(d1) - f_iq * math.sin(d1)
t2 = T_F + sc.DRIFT_FOR + 3e-3
hand_q2, hand_d2 = 30 * math.cos(d2), -30 * math.sin(d2)
q2, dd2 = mean(data, "iq_true2", t2, t2 + 10e-3), mean(data, "id_true2", t2, t2 + 10e-3)
slope = (at(data, "omega2", t2 + 10e-3) - at(data, "omega2", t2)) / 10e-3
hand_slope = (KT * hand_q2 - B * mean(data, "omega2", t2, t2 + 10e-3)) / J
report(not trips and abs(mean(data, "iq_true1", t0, t1) - hand_q1) < 3 and abs(mean(data, "id_true1", t0, t1) - hand_d1) < 3 and abs(q2 - hand_q2) < 2 and abs(dd2 - hand_d2) < 2 and abs(slope / hand_slope - 1) < 0.15,
       f"(c) a small or slow error trips nothing. {sc.DRIFT[0]} counts at once at top speed: peak {window(run['enc_drift'], 'PEAK1', 0):.0f} A, then the true currents are the FPGA's turned by {math.degrees(d1):.1f} degrees: "
       f"{mean(data, 'iq_true1', t0, t1):.1f} and {mean(data, 'id_true1', t0, t1):.1f} A (by hand {hand_q1:.1f} and {hand_d1:.1f}, within 3 A). {sc.DRIFT[1]} counts over {sc.DRIFT_FOR * 1e3:.0f} ms at 30 A: "
       f"the FPGA still reads 30 A of torque; the truth is {q2:.1f} A of torque and {dd2:.1f} A along the magnets (by hand 30 cos and -30 sin of {math.degrees(d2):.0f} degrees: {hand_q2:.1f} and {hand_d2:.1f}, within 2 A). "
       f"THE TORQUE IS REVERSED: the speed changes by {slope:.0f} rad/s2 (by hand {hand_slope:.0f}, within 15 %)")
st2 = state(data, 2, data["t"][-1])
report(st2[0] != 1, "    DETECTED? " + ("yes" if st2[0] != 1 else "NO. The channel reports 'running' and no fault while it pushes the wrong way with the current it was asked for"))

# ================================================================================================ 6
print("6. The converters and the current amplifiers, rotors clamped where winding A carries the whole current")
hand_fpga = (3 + 1) * T_PWM
for name, wire in (("conv_a", "converter 1's data wire (phases A and C)"), ("conv_b", "converter 2's (phase B and the bus voltage)")):
    (data, summary, events), s = run[name]
    for ch, level, t_f in ((1, 0, T_C), (2, 1, T_C + 5e-3)):
        t_fpga, t_trip = when(events, f"M{ch}_FPGA_EN", 0, t_f), when(events, f"M{ch}_TRIP", 1, t_f)
        peak = window(run[name], f"PEAK{ch}", ch - 1)
        st = state(data, ch, t_f + 1e-3)
        report(t_fpga is not None and t_fpga - t_f < hand_fpga and st[1] == 1 and peak < I_TRIP + 5,
               f"{wire} stuck at {level}, 60 A flowing: the FPGA reads the {'bottom' if level == 0 else 'top'} of its scale ({'-' if level == 0 else '+'}{FS_I:.0f} A), calls it an overcurrent and switches off {(t_fpga - t_f) * 1e3:.2f} ms later (by hand 3 periods in a row and one to act: "
               f"under {hand_fpga * 1e3:.2f} ms). Peak {peak:.1f} A" + (f"; the board's own trip acted first, after {(t_trip - t_f) * 1e6:.0f} us" if t_trip and t_trip < t_fpga else "; the board's trip was not needed")
               + ". Detected by the FPGA's overcurrent check, not by the three-currents sum (that needs 16 periods)")
(data, summary, events), s = run["conv_amp"]
seen = mean(data, "id_fpga1", T_C + 0.06e-3, T_C + 0.12e-3) * FS_I / 32768
for ch, t_f, which in ((1, T_C, "A, which carries the whole 60 A"), (2, T_C + 5e-3, "B, which carries half")):
    t_trip = when(events, f"M{ch}_TRIP", 1, t_f)
    peak = window(run["conv_amp"], f"PEAK{ch}", ch - 1)
    report(t_trip is not None and t_trip - t_f < 19 * T_PWM and peak < 2 * I_TRIP and peak < FET_PULSE_A,
           f"the amplifier of winding {which}, stuck at mid-scale (reads 0 A): the loop pushes harder into a winding it cannot see, and that winding's own comparators are blind too. The trip comes from the OTHER windings, "
           f"{(t_trip - t_f) * 1e3:.2f} ms later, with {peak:.0f} A in the blind one. By hand at most twice the trip level, {2 * I_TRIP:.0f} A (the others share its current); the three-currents check would have needed 19 periods, "
           f"{19 * T_PWM * 1e3:.2f} ms. MOSFET: {FET_PULSE_A:.0f} A pulsed, {FET_A_HOT:.0f} A steady when hot (p3)")
report(abs(seen - 60 / math.sqrt(3)) < 1.5, f"    what the FPGA sees then (channel 1): no torque current at all and {seen:.1f} A along the magnets; by hand 60 / sqrt 3 = {60 / math.sqrt(3):.1f} A (within 1.5 A). Its torque sum can only run up")
(data, summary, events), s = run["conv_amp_low"]
for ch, t_f in ((1, T_C), (2, T_C + 5e-3)):
    t_fpga, t_trip = when(events, f"M{ch}_FPGA_EN", 0, t_f), when(events, f"M{ch}_TRIP", 1, t_f)
    st = state(data, ch, t_f + 3e-3)
    peak = window(run["conv_amp_low"], f"PEAK{ch}", ch - 1)
    by_sum = t_fpga is not None and st[3] == 1 and (t_trip is None or t_trip > t_fpga)
    report((by_sum and abs((t_fpga - t_f) / (19 * T_PWM) - 1) < 0.25) or (t_trip is not None and t_trip - t_f < 19 * T_PWM and peak < 2 * I_TRIP),
           f"the same at {sc.I_LOW:.0f} A, channel {ch}: " + (f"the FPGA's three-currents check stops it {((t_fpga or 9) - t_f) * 1e3:.2f} ms later (by hand 16 + 3 periods = {19 * T_PWM * 1e3:.2f} ms, within 25 %), peak {peak:.0f} A, "
           f"sensor fault set" if by_sum else f"THE THREE-CURRENTS CHECK IS TOO SLOW even here: the blind winding runs away to {peak:.0f} A and the board's trip acts first, {((t_trip or 9) - t_f) * 1e3:.2f} ms after the fault "
           f"(by hand before the check's {19 * T_PWM * 1e3:.2f} ms, and under {2 * I_TRIP:.0f} A). Protected by the board, not by the check made for this fault"))

# ================================================================================================ 7
print("7. The supply: the battery's resistance goes from 0.05 to 0.8 ohm for 30 ms under load, then back")
(data, summary, events), s = run["brownout"]
t0, t1 = sc.T_SAG + sc.SAG_FOR - 8e-3, sc.T_SAG + sc.SAG_FOR - 1e-3
w = mean(data, "omega1", t0, t1)
e_ph, we = FLUX * PAIRS * w, PAIRS * w
lo, hi = 9.0, 50.0
for _ in range(60):                       # by hand: the bus at which what the battery can give equals what the motor takes at its voltage limit
    v = (lo + hi) / 2
    a, b = 0.0, 80.0
    for _ in range(50):                   # the current the voltage left can push
        i = (a + b) / 2
        if math.hypot(e_ph + R * i, we * L_MOTOR * i) < v / math.sqrt(3) * (1 - 2 * DEAD): a = i
        else: b = i
    i = min(a, 60.0)
    if v * (BATTERY - v) / sc.SAG_R > 1.5 * (e_ph * i + R * i * i): lo = v
    else: hi = v
v_sim, i_sim = mean(data, "vbus", t0, t1), mean(data, "iq_true1", t0, t1)
trips = [k for t, k, v2 in events if k.endswith("_TRIP") and v2 == 1 and sc.T_SAG < t < sc.T_SAG + sc.SAG_FOR]
report(abs(v_sim / lo - 1) < 0.05 and abs(i_sim / i - 1) < 0.05 and not trips and state(data, 1, t1)[0] == 1,
       f"at {rpm(w):.0f} rpm with 60 A asked the bus sags to {v_sim:.1f} V and the current to {i_sim:.1f} A, and stays there: no trip, no fault, the loop simply runs out of voltage. By hand, where the battery's "
       f"V (50.4 - V) / 0.8 equals the motor's power at its voltage limit: {lo:.1f} V and {i:.1f} A (within 5 %)")
note(f"UNDER-VOLTAGE PROTECTION ON THE BOARD (board/dual/circuit.py): the gate driver's own, below 8.0 to 8.8 V (SLVSDY6A p15), which the rig does not model; the 12 V regulator works down to 6 V (LM5164 p4) and its")
note(f"enable pin is tied to the bus, so it sets no level of its own. The FPGA reads the bus (register 28) and does nothing with it. Lowest bus here: {window(run['brownout'], 'VBUS_MIN', 0):.1f} V: nothing acts, rightly.")
t_back = sc.T_SAG + sc.SAG_FOR
t_trip = when(events, "M1_TRIP", 1, t_back)
tau = SUPPLY_R * C_BUS
v_ph = v_sim / math.sqrt(3) * (1 - 2 * DEAD)
gain = v_ph * (BATTERY / v_sim - 1) / L_MOTOR
t = 0.0
while i_sim + gain * (t - tau * (1 - math.exp(-t / tau))) < I_TRIP and t < 1e-3:
    t += 1e-7
report(t_trip is not None and abs((t_trip - t_back) / (t + 2.2e-6) - 1) < 0.3 and window(run["brownout"], "PEAK1", 1) < I_TRIP + 5,
       f"the supply comes back: the bus jumps from {v_sim:.0f} to {BATTERY} V in R C = {tau * 1e6:.0f} us, the FPGA's duty is still the one for {v_sim:.0f} V, and THE OVERCURRENT TRIP ACTS "
       f"{((t_trip or 9) - t_back) * 1e6:.0f} us later (by hand {(t + 2.2e-6) * 1e6:.0f} us, within 30 %), peak {window(run['brownout'], 'PEAK1', 1):.1f} A. Protected, but the motor is now coasting and needs a restart: "
       f"the loop does not scale its voltage by the bus it measures")
(data, summary, events), s = run["supply_lost"]
w, vb, id0, iq0 = top(data)
t0, t1 = T_F + 10e-3, T_F + 20e-3
w_l, v_l = mean(data, "omega1", t0, t1), mean(data, "vbus", t0, t1)
hand_v = math.sqrt(3) * (FLUX - L_MOTOR * sc.FW) * PAIRS * w_l / (1 - 2 * DEAD)
trips = [k for t, k, v2 in events if k.endswith("_TRIP") and v2 == 1 and t > T_F]
report(abs(v_l / hand_v - 1) < 0.05 and not trips and not over(window(run["supply_lost"], "VBUS_MAX", 0)),
       f"the battery's lead opens while DRIVING at top speed, and nothing else is done: no trip, and the FPGA still reports 'running'. The motor turns generator by itself and holds the bus at {v_l:.1f} V from the rotor's "
       f"energy ({mean(data, 'iq_true1', t0, t1):+.1f} A). By hand, the bus at which the motor's voltage with all {sc.FW} A of field weakening is all the bridge can make: {hand_v:.1f} V (within 5 %). Not detected; nothing exceeded")

# ================================================================================================ 8
print("8. Starting again: 'clear faults' then 'run'. It must not start by itself, and it must start when asked")
(data, summary, events), s = run["trip_batt"]
t_clear, t_run = s.times["clear"], s.times["run"]
again = when(events, "M1_GATES_OFF", 0, T_F)
report(again is None or again > t_run, "after the trip at top speed: the bridge stays off for the 15 ms until the host acts")
on_end = at(data, "en1", data["t"][-1] - 1e-3) > 0.5
rising = at(data, "omega1", data["t"][-1]) > at(data, "omega1", data["t"][-1] - 5e-3)
trip2 = when(events, "M1_TRIP", 1, t_run)
st = state(data, 1, t_clear - 1e-3)
report(again is not None and on_end and rising and trip2 is None,
       f"    'clear faults' {(t_clear - T_F) * 1e3:.0f} ms after it and 'run' 1 ms later, the motor still at {rpm(at(data, 'omega1', t_run)):.0f} rpm: " +
       (f"driven again {(again - t_run) * 1e3:.2f} ms after 'run' (by hand the driver's wake, 1.2 ms, and a frame), no trip, speed rising" if again is not None and on_end and rising and trip2 is None else
        f"NOT RECOVERED. " + (f"The FPGA's state was {('off', 'run', 'ramp')[st[0]]} when the clear came, and a clear is only taken when it is off" if again is None else
                              f"The bridge started {(again - t_run) * 1e3:.2f} ms after 'run' and the overcurrent trip stopped it {((trip2 or 9) - again) * 1e6:.0f} us later")))
(data, summary, events), s = run["heartbeat"]
t_clear, t_run = s.times["clear"], s.times["run"]
t_stop = when(events, "M1_GATES_OFF", 1, T_F)
again = when(events, "M1_GATES_OFF", 0, (t_stop or T_F) + 1e-4)
report(again is None or again > t_run, f"after the heartbeat was lost: the heartbeats come back {(t_clear - sc.T_BEATS_BACK) * 1e3:.0f} ms before the clear and the bridge stays off (the link fault is kept until cleared)")
trip2 = when(events, "M1_TRIP", 1, t_run)
target = 30.0
late = (data["t"] > t_run) & (np.abs(np.convolve(data["iq_true1"], np.ones(10) / 10, mode="same") - target) < 0.1 * target)
t_back = float(data["t"][late][0]) if late.any() else float("nan")
hand = 0.1e-3 + WAKE + target / I_SLEW + 0.5e-3
report(trip2 is None and t_back == t_back and abs((t_back - t_run) / hand - 1) < 0.35,
       f"    'clear faults' then 'run', the motor still at {rpm(at(data, 'omega1', t_run)):.0f} rpm: " + (f"back at 30 A {(t_back - t_run) * 1e3:.1f} ms after 'run' (by hand a frame, 1.2 ms for the driver to wake, "
       f"{target / I_SLEW * 1e3:.2f} ms for the target to rise and 0.5 ms for the loop: {hand * 1e3:.1f} ms, within 35 %)" if trip2 is None and t_back == t_back else
       f"NOT RECOVERED: the bridge started {((again or 9) - t_run) * 1e3:.2f} ms after 'run' and the overcurrent trip stopped it {((trip2 or 9) - (again or 0)) * 1e6:.0f} us later. Each start first drives the three legs alike "
       f"to find where zero current reads, which is a short across a turning motor: by hand {e_ll(at(data, 'omega1', t_run)):.0f} V across two windings' {2 * L_MOTOR * 1e6:.0f} uH is "
       f"{e_ll(at(data, 'omega1', t_run)) / (2 * L_MOTOR) * 1e-6:.1f} A/us, 80 A in {I_TRIP * 2 * L_MOTOR / e_ll(at(data, 'omega1', t_run)) * 1e6:.0f} us"))
(data, summary, events), s = run["enc_top"]
t_run = s.times["run"]
again, trip2 = when(events, "M1_GATES_OFF", 0, t_run), when(events, "M1_TRIP", 1, t_run)
report(again is not None and trip2 is not None and trip2 - again < 0.5e-3, f"sensor cable still out, 'clear faults' and 'run': the bridge starts and the overcurrent trip stops it {((trip2 or 9) - (again or 0)) * 1e6:.0f} us later, "
       f"peak {window(run['enc_top'], 'PEAK1', 2):.0f} A. The fault is still there and the board protects itself again")
(data, summary, events), s = run["conv_a"]
t_run1, t_run2 = s.times["run1"], s.times["run2"]
late = (data["t"] > t_run1) & (np.abs(data["iq_true1"] - 60) < 3)
t_back = float(data["t"][late][0]) if late.any() else float("nan")
hand = 0.1e-3 + WAKE + ZERO + 60 / I_SLEW + 0.5e-3
again2 = when(events, "M2_GATES_OFF", 0, t_run2)
report(t_back == t_back and abs((t_back - t_run1) / hand - 1) < 0.2 and again2 is None and state(data, 2, t_run2 + 2e-3)[1] == 1,
       f"converter fault, rotor still: with the fault gone, 'clear faults' and 'run' bring 60 A back {(t_back - t_run1) * 1e3:.1f} ms after 'run' (by hand a frame, 1.2 ms wake, 2.0 ms measuring zero, "
       f"{60 / I_SLEW * 1e3:.2f} ms rise, 0.5 ms loop: {hand * 1e3:.1f} ms, within 20 %). With the fault still there (channel 2) the FPGA refuses again within a period and the bridge never switches")
(data, summary, events), s = run["conv_amp"]
ramp = 60 / RAMP_A
t_trip = when(events, "M1_TRIP", 1, T_C)
off = data["t"][(data["t"] > t_trip) & ((data["status1"].astype(int) & 3) == 0)]
report(len(off) > 0 and abs((float(off[0]) - t_trip) / ramp - 1) < 0.1,
       f"A 'clear faults' is IGNORED while the FPGA is still ramping its targets down, which it does even when the board has already tripped: from 60 A that is {(float(off[0]) - t_trip) * 1e3:.1f} ms "
       f"(by hand 60 A at {RAMP_A * 1e-3:.1f} A/ms = {ramp * 1e3:.1f} ms, within 10 %). The host must wait for 'off' in the status register, then clear, then run")

# ================================================================================================ the picture
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
ax = axes[0][0]
for name, label, t0 in (("trip_batt", "trip, battery connected", T_F), ("trip_open", "trip, battery lead open (30 A field weakening)", T_F), ("trip_open_deep", "the same with 60 A of field weakening", T_F),
                        ("heartbeat_open", "braking at 10 A, lead opens", sc.T_OPEN_IN_BRAKE), ("brake_open2", "both braking at 60 A, lead opens", sc.T_BRAKE_OPEN),
                        ("brake_open2_fast", "the same, 10 nF filter (proposed)", sc.T_BRAKE_OPEN)):
    d = run[name][0][0]
    keep = (d["t"] > t0 - 2e-3) & (d["t"] < t0 + 8e-3)
    ax.plot((d["t"][keep] - t0) * 1e3, d["vbus"][keep], label=label)
for v, label, style in ((V_OV, "over-voltage trip 60.3 V", ":"), (TVS_FIRST, "surge diode, earliest 64.4 V", "--"), (V_DRV_REC, "gate driver, working limit 75 V", "-."), (V_ABS, "gate driver and bulk capacitors 80 V", "-")):
    ax.axhline(v, color="grey", linestyle=style, linewidth=0.8); ax.text(7.9, v + 0.3, label, fontsize=7, ha="right", color="grey")
ax.set_title("bus voltage when the bridge is cut, or the battery lost, at top speed"); ax.set_xlabel("ms after the event"); ax.set_ylabel("V"); ax.set_ylim(36, 84); ax.legend(fontsize=7, loc="lower right"); ax.grid(alpha=0.3)
ax = axes[0][1]
d = run["heartbeat"][0][0]
keep = d["t"] > T_F - 5e-3
ax.plot((d["t"][keep] - T_F) * 1e3, d["omega1"][keep] * 30 / math.pi / 1000, label="speed, 1000 rpm")
ax.plot((d["t"][keep] - T_F) * 1e3, np.convolve(d["iq_true1"], np.ones(20) / 20, mode="same")[keep], label="torque current, A")
ax.plot((d["t"][keep] - T_F) * 1e3, np.convolve(d["id_true1"], np.ones(20) / 20, mode="same")[keep], label="current along the magnets, A")
ax.plot((d["t"][keep] - T_F) * 1e3, d["vbus"][keep] - 50.4, label="bus - 50.4 V")
ax.set_title("heartbeat lost at top speed: brake, switch off, later clear and run"); ax.set_xlabel("ms after the last heartbeat"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[1][0]
d = run["enc_low"][0][0]
ax.plot(d["t"] * 1e3, d["omega1"] * 30 / math.pi, label="channel 1: cable out at 2000 rpm"); ax.plot(d["t"] * 1e3, d["omega2"] * 30 / math.pi, label="channel 2: cable out at 500 rpm")
d = run["enc_drift"][0][0]
ax.plot(d["t"] * 1e3, d["omega2"] * 30 / math.pi, label="400 counts of error over 20 ms (from 60 ms)")
ax.set_title("the position sensor fails below top speed: no trip, no fault"); ax.set_xlabel("ms"); ax.set_ylabel("rpm"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[1][1]
d = run["conv_amp"][0][0]
keep = (d["t"] > T_C + 5e-3 - 0.3e-3) & (d["t"] < T_C + 5e-3 + 1.2e-3)
for q in "abc":
    ax.plot((d["t"][keep] - T_C - 5e-3) * 1e3, d[f"i{q}2"][keep], label=f"winding {q.upper()}" + (" (its amplifier stuck)" if q == "b" else ""))
ax.axhline(80, color="grey", linestyle=":", linewidth=0.8); ax.axhline(-80, color="grey", linestyle=":", linewidth=0.8)
ax.set_title("a current amplifier stuck at mid-scale, 60 A, rotor clamped"); ax.set_xlabel("ms after the fault"); ax.set_ylabel("A"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(sc.HERE / "faults.png", dpi=110)

print(f"        ({time.time() - t_start:.0f} s)")
print("NOT covered: see README.md. In short: any motor but this one, a battery that is full, heat, noise, the gate driver's own protections")
print("(not set up by the FPGA and not in the rig), the sensor's index pulse, the supplies and the isolated stop line (the rig stands in for them).")
sys.exit(0 if ok else 1)
