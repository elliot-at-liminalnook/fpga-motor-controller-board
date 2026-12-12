#!/usr/bin/env python3
"""Lesson 21: faults at speed. What the board and the FPGA do, together, when something breaks while the motor turns.

Twenty-four runs in the simulation of lesson 14 (sim/14_closed_loop): the real Verilog, the board as drawn, two motors
(ODrive D5065 figures, as lesson 15), a battery of 50.4 V with 0.05 ohm. scenarios.py says what is done in each.

  2. the board's trip at top speed, battery connected and battery lead open; a short across two motor wires
  3. the stop line and the watchdog at top speed
  4. the heartbeat lost at top speed; braking with the battery lead open
  5. the position sensor: cable out, one wire stuck, counts that were never made
  6. a converter's data wire stuck, a current amplifier stuck
  7. the battery sagging under load and coming back; the battery lost while driving
  8. starting again after each fault

This checks the regression and labels additional electrical release holds. A pass is
not release authorization. Run without FAULTS_REUSE for the manufacturing review.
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
C_BUS = 14 * 100e-6 + 27.2e-6  # printed values, board_gen.hpp
V_OV = 3.3 * 23.7 / 33.7 * (41.2 + 41.2 + 3.3) / 3.3      # V: the over-voltage trip, 60.3 V (lesson 15)
TAU_OV = (82.4e3 * 3.3e3 / 85.7e3) * 1e-9  # dedicated OV_SENSE, independent of ADC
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


def hand_ov(v0, power, c_filter=1e-9, c_bus=C_BUS):
    """By hand, stepped in time because it has no closed form: a steady power into the bus capacitors from v0, the bus
    reading's filter behind it, and the trip when the filtered reading passes 60.3 V. Returns (time, bus voltage then)."""
    tau, v, y, t, h = TAU_OV * c_filter / 1e-9, v0, v0, 0.0, 1e-7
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
print(f"1. Build, and run the {len(sc.RUNS)} cases ({rig.workers(16)} concurrent)")
t_start = time.time()
rig.build(trip_fixture=True)
if os.environ.get("FAULTS_REUSE"):
    rig.Scenario.run = lambda self, name: rig.load(name)
order = sorted(sc.RUNS, key=lambda n: n not in ("enc_low","heartbeat", "enc_drift", "trip_batt", "stop", "watchdog"))      # the longest first
with ThreadPoolExecutor(rig.workers(16)) as pool:
    jobs = {n: pool.submit(sc.RUNS[n]) for n in order}
    run = {n: j.result() for n, j in jobs.items()}
report(all(r[0][1]["acks"] == r[0][1]["frames"] for r in run.values()) and all(r[0][1]["shoot_through_clocks"] == 0 for r in run.values()),
       f"every CAN FD frame of the {len(run)} runs was acknowledged, and at no time in any run were both MOSFETs of a leg on")

# ================================================================================================ 2
print("2. Failed limiter fixture for trip_batt, trip_open and trip_open_deep. Trip at top speed, with field weakening at work (30 A of it): the bridge goes off at once")
(data, summary, events), s = run["trip_batt"]
w, vbus, id0, iq0 = top(data)
e = e_ll(w)
report(e > 1.1 * vbus, f"before the trip: {rpm(w):.0f} rpm, {iq0:.1f} A of torque and {-id0:.1f} A against the magnets, bus {vbus:.1f} V. The motor's own voltage between two wires is "
       f"sqrt 3 x flux x speed = {e:.1f} V at its peak: {100 * (e / vbus - 1):.0f} % ABOVE the bus (wanted: at least 10 %, or this is not the case the lesson is about)")
t_off = when(events, "M1_GATES_OFF", 1, T_F)
gate_delay = (t_off or math.inf) - T_F
report(29/CLK <= gate_delay <= 31/CLK,
       f"trip latch to gates off {gate_delay*1e9:.0f} ns in rig, 29 clocks discharge and up to 2 clocks sampling")
if gate_delay > .25e-6 + 2/CLK:
    note("HOLD: exceeds old 0.31 us gate target. Verify switching stress against actual Vgs and Vds.")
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
report(max(vbus_d, min(TVS_FIRST,hand_d))-1.5 < vmax_d < max(vbus_d, hand_d)+.3,
       f"deep field weakening request {sc.FW_DEEP} A in failed limiter fixture, {rpm(w_d):.0f} rpm, "
       f"peak {vmax_d:.2f} V vs rectified {hand_d:.2f} V, TVS {joules:.3f} J, {watts:.1f} W over 30 ms")
if watts > TVS_STEADY_W:
    note("HOLD: surge diode exceeds steady rating in failed limiter test. No braking credit.")
# a short across two motor wires at top speed
(data_s, summary_s, events_s), s_s = run["short_speed"]
t80, t_off = when(events_s, "M1_OVER_80A", 1, T_F), when(events_s, "M1_GATES_OFF", 1, T_F)
peak_s = window(run["short_speed"], "PEAK1", 0)
hand_peak = I_TRIP + (t_off - t80) * 50.4 / 2e-6 if t80 and t_off else float("nan")
report(t80 is not None and t_off is not None and t_off - t80 < 2.5e-6 + 29/CLK and peak_s < 1.1 * hand_peak and peak_s < FET_PULSE_A,
       f"two motor wires shorted at top speed (10 mohm, 2 uH of cable): 80 A is passed {(t80 - T_F) * 1e6:.1f} us later and every gate is off {(t_off - t80) * 1e6:.2f} us after that (filter and comparator budget 2.5 us plus 29 driver clocks). "
       f"Peak in the bridge {peak_s:.0f} A; by hand 80 A + {(t_off - t80) * 1e6:.2f} us x bus / 2 uH = {hand_peak:.0f} A (within +10 %). The MOSFET's pulse rating is {FET_PULSE_A:.0f} A")
if t_off and t80 and t_off-t80>2.5e-6:
    note("HOLD: exceeds the old combined 2.5 us target. Check turn-off peak voltage at this current.")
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
       f"datasheet allows ('at most 1 ms', SLVSDY6A p12: the ONLY figure given). So: somewhere between 0 and 1 ms. Independent ENABLE path checked here. FPGA also observes SYS_OK")
vmax = max(window(run["stop"], "VBUS_MAX", 0), window(run["stop"], "VBUS_MAX", 1))
back = -mean(data, "ibatt", T_F + 1.5e-3, T_F + 3.5e-3)
peaks = [window(run["stop"], f"PEAK{c}", 1) for c in (1, 2)]
w, vb, _, _ = top(data)
hand_i = (e_ll(w) - BATTERY - 2 * V_DIODE) / (2 * z(w))
report(abs(BATTERY + back * SUPPLY_R - mean(data, "vbus", T_F + 1.5e-3, T_F + 3.5e-3)) < 0.5 and vmax < V_OV and all(0 <= p < 1.1 * max(0,hand_i)+1 for p in peaks),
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
    # Return disabled on heartbeat loss. Compare the actual electromagnetic
    # impulse and drag to speed change, including the ramp at either end.
    coasting = (data["t"]>=t_link) & (data["t"]<off_at)
    impulse = np.mean(KT*data["iq_true1"][coasting]-B*data["omega1"][coasting])*(off_at-t_link)
    delta = J*(at(data,"omega1",off_at)-w_then)
    report(iqb < -1 and delta<0 and abs(impulse/delta-1)<.05 and state(data,1,off_at+.002)[0]==0,
           f"brake {iqb:.2f} A, {rpm(w_then):.0f} to {rpm(w_off):.0f} rpm in {(off_at-t_link)*1000:.1f} ms, "
           f"torque integral {impulse:.5f} vs momentum change {delta:.5f} N m s, then off")
    if abs(iqb / -10 - 1) >= .10:
        note("HOLD: 10 A brake target missed with zero return permission. Verify stopping distance.")
    t0, t1 = t_link + 3e-3, off_at - 6e-3
    p = power_back(data, (1,), t0, t1)
    vb_brake, vmax = mean(data, "vbus", t0, t1), window(run["heartbeat"], "VBUS_MAX", 1)
    after = (data["t"] > off_at + 0.5e-3) & (data["t"] < sc.T_BEATS_BACK)
    peak_after = (float(np.max(np.abs(np.stack([data[f"i{q}1"][after] for q in "abc"]))))
                  if after.sum() >= 20 else math.inf)
    report(after.sum() >= 20, f"{after.sum()} post-brake samples before late reconnect, at least 20 required")
    report(abs(vb_brake - (BATTERY + p / vb_brake * SUPPLY_R)) < 0.5 and vmax < V_OV and peak_after < 1.0,
           f"meanwhile the bus is {vb_brake:.2f} V. By hand: (torque x speed - heat) = {p:.0f} W into the battery is {p / vb_brake:.1f} A x {SUPPLY_R} ohm above {BATTERY} V = {BATTERY + p / vb_brake * SUPPLY_R:.2f} V (within 0.5 V). "
           f"Highest {vmax:.1f} V. After the bridge is off no current flows at all ({peak_after:.2f} A at most): the motor's voltage is by then under the bus")
else:
    report(False, "the bridge NEVER SWITCHED OFF in the time run")
# Preserve the original 165 ms reconnect and 176 ms premature run.
# Require the autonomous brake and link latch to survive both writes.
(early, _, ev), early_s = run["heartbeat_early"]
attempt = early_s.times["run"]
off = when(ev, "M1_GATES_OFF", 1, T_F)
mask = early["t"] >= T_F + .105
post = early["t"] > (off or math.inf) + .0005
post_peak = (max(np.abs(early["i"+phase+"1"][post]).max() for phase in "abc")
             if post.sum() >= 20 else math.inf)
report(off is not None and attempt < off and state(early, 1, attempt)[0] == 2
       and np.all((early["status1"][mask].astype(int) & 16) != 0)
       and not np.any(early["state1"][mask] == 1) and not early["en1"][-1]
       and when(ev, "M1_GATES_OFF", 0, off) is None and post_peak < 1.0,
       f"early reconnect, RUN request {attempt} during brake, off {off}, "
       f"link stays latched and peak after shutdown {post_peak:.3f} A")
name = "brake_open_steps12"
(d2, su2, ev2), _ = run[name]
opened = when(ev2,"supply_r",None,T_F)
braking = mean(d2,"iq_true1",opened-.0005,opened)
regen = mean(d2,"ibatt",opened-.0005,opened)
before, after = (window(run[name],"PEAK1",i) for i in (0,1))
vmax = window(run[name],"VBUS_MAX",1)
report(when(ev2,"M1_TRIP",1,T_F) is None and when(ev2,"M1_GATES_OFF",1,T_F) is None
       and max(before,after)<I_TRIP and abs(braking+60)<6 and regen<-30
       and BATTERY<vmax<V_OV and su2["dump_j"]>10 and su2["dump_bursts"]>1,
       f"12 steps to -60 A, mean {braking:.1f} A with {regen:.1f} A at pack before lead opens, "
       f"peak phase {before:.2f}/{after:.2f} A across opening window, bus {vmax:.2f} V, "
       f"dump {su2['dump_j']:.2f} J over run, ideal bank model")
# ADC divider and OV comparator have separate RC networks.
for name, chans in (("heartbeat_open",(1,)),("brake_open1",(1,)),("brake_open1_40",(1,)),("brake_open2",(1,2)),
                    ("brake_open2_fast",(1,2)),("brake_open2_dump",(1,2))):
    (d2, su2, ev2), s2 = run[name]
    opened = when(ev2,"supply_r",None,T_F)
    trip = when(ev2,"M1_TRIP",1,opened)
    vmax = window(run[name],"VBUS_MAX",1)
    if name=="brake_open1":
        # The pre-admission design tripped before opening (README). Require
        # real regeneration into the disconnect and both latches afterwards.
        braking=mean(d2,"iq_true1",opened-.0005,opened)
        regen=mean(d2,"ibatt",opened-.0005,opened)
        latch=when(ev2,"M1_TRIP",1,T_F)
        other=when(ev2,"M2_TRIP",1,T_F)
        off=when(ev2,"M1_GATES_OFF",1,T_F)
        peak=window(run[name],"PEAK1",0)
        report(braking<-45 and regen<-30 and latch==trip and trip is not None
               and other is not None and opened<other and abs(other-trip)<2e-6
               and off is not None and 0<=off-trip<2e-6 and peak<I_TRIP
               and window(run[name],"VBUS_MAX",0)<V_OV and V_OV<vmax<TVS_FIRST
               and when(ev2,"M1_GATES_OFF",0,off) is None,
               f"60 A single-axis braking, {braking:.2f} A torque, {regen:.2f} A pack, "
               f"peak {peak:.2f} A before opening at {opened} s. Latches {latch}/{other} s, off {off} s")
    if name.endswith("_dump"):
        for c in chans:
            braking=mean(d2,f"iq_true{c}",opened-.0005,opened)
            peak=max(window(run[name],f"PEAK{c}",i) for i in (0,1))
            latch=when(ev2,f"M{c}_TRIP",1,T_F)
            off=when(ev2,f"M{c}_GATES_OFF",1,T_F)
            report(latch is None and off is None and braking<-45 and peak<I_TRIP
                   and BATTERY<vmax<V_OV and su2["dump_j"]>10 and su2["dump_bursts"]>1,
                   f"both brakes fitted M{c}, torque {braking:.2f} A, peak {peak:.2f} A, "
                   f"bus {vmax:.2f} V, dump {su2['dump_j']:.2f} J, trip {latch}, off {off}")
    elif name=="heartbeat_open":
        off = when(ev2,"M1_GATES_OFF",1,opened)
        report(off is not None and off<d2["t"][-1] and vmax<TVS_FIRST and (trip is not None or vmax<V_OV),
               f"stale link, then cable opens. Trip {trip}, gates off {off}, peak {vmax:.2f} V")
    else:
        # Keep the original frozen pre-opening torque calculation visible.
        # Use the commanded braking torque for a second estimate independent
        # of overshoot before the lead opens. Average V over ten PWM periods.
        before=power_back(d2,chans,opened-.0005,opened)
        frozen,_=hand_ov(at(d2,"vbus",opened-.0001),before)
        delay=(trip or math.inf)-opened
        note(f"{name} frozen pre-opening power {before:.0f} W predicts {frozen*1e6:.1f} us, "
             f"error {100*(delay/frozen-1):+.1f}% vs former ±25% screen")
        v0=mean(d2,"vbus",opened-.0005,opened)
        request=40. if name=="brake_open1_40" else sc.BRAKE_I
        power=sum(KT*mean(d2,f"omega{ch}",opened-.0005,opened)*request
                  -1.5*R*request**2 for ch in chans)
        expected,ceiling=hand_ov(v0,power)
        # Check braking on each active motor, and use a tighter independent
        # timing window on the command-based constant-power approximation.
        active=all(mean(d2,f"iq_true{ch}",opened-.0005,opened)<-.75*request for ch in chans)
        report(active and power>0 and abs(delay/expected-1)<.20 and ceiling-2<vmax<ceiling+5 and vmax<TVS_FIRST,
               f"{name} no dump, {power:.0f} W at request, trip {delay*1e6:.1f} vs {expected*1e6:.1f} us "
               f"at constant power, peak {vmax:.2f} vs {ceiling:.2f} V. OV RC {TAU_OV*1e6:.2f} us")
        if name.endswith("fast"):
            report(abs(vmax-window(run["brake_open2"],"VBUS_MAX",1))<1,
                   "10 nF ADC experiment leaves independent 1 nF trip protection intact")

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
note("Frozen levels need not generate an illegal edge. At high speed check overcurrent independently.")
(data, summary, events), s = run["enc_low"]
w2, w1 = at(data, "omega2", sc.T_LOW2), at(data, "omega1", sc.T_LOW1)
w_cap = math.sqrt(4 * KT * 30 / (PAIRS * J))
early = data["t"]<.080
late2, late1 = early & (data["t"] > sc.T_LOW2 + 10e-3), early & (data["t"] > sc.T_LOW1 + 5e-3)
swings = int(np.sum(np.diff(np.sign(data["omega2"][late2])) != 0))
tq2, tq1 = float(np.max(np.abs(data["torque2"][late2]))), float(np.mean(data["torque1"][late1]))
trips = [k for t, k, v in events if k.endswith("_TRIP") and v == 1 and T_GO < t < .080]
report(w2 < w_cap < w1 and swings >= 2 and float(np.min(data["omega1"][late1])) > 0 and abs(tq2 / (KT * 30) - 1) < 0.10 and abs(tq1) < 0.4 * KT * 30 and not trips,
       f"(a) cable out at low speed, 30 A asked, no field weakening: NO trip, NO fault. The FPGA holds 30 A at a fixed angle, like a stepper motor. Below sqrt(4 Kt I / (pairs x J)) = {rpm(w_cap):.0f} rpm (by hand: the rotor's "
       f"energy against the depth of one pole's torque well) the rotor is caught: at {rpm(w2):.0f} rpm it was, and swings to and fro ({swings} reversals) under +-{tq2:.2f} N m (by hand +-Kt I = {KT * 30:.2f}, within 10 %). "
       f"At {rpm(w1):.0f} rpm it was not: it turns on, its torque flipping at every pole, {tq1:+.2f} N m on average (by hand none from the 30 A, which pulls as much as it pushes over a pole; what is left is the braking of the current the motor's own voltage drives; allowed 40 % of Kt I), up to {window(run['enc_low'], 'PEAK1', 0):.0f} A in a winding")
for ch, lost in ((1,sc.T_LOW1),(2,sc.T_LOW2)):
    off = when(events,f"M{ch}_FPGA_EN",0,lost)
    delay = (off or math.inf)-lost
    status = int(data[f"status{ch}"][-1])
    report(2-.001<delay<2+.005 and status&0x2000!=0 and not status&7,
           f"M{ch} frozen at low speed, stall timeout {delay:.5f} s, final status {status:04x}")
note("HOLD: a two-second stall timeout is not loss-of-wire detection. Low torque and qualified joint holds are excluded.")
for name, counts in (("enc_burst",sc.BURST), ("enc_drift",sc.DRIFT)):
    (data, summary, events), s = run[name]
    for ch,n in enumerate(counts,1):
        status = int(data[f"status{ch}"][-1])
        off = when(events,f"M{ch}_GATES_OFF",1,T_F)
        delay = (off or math.inf)-T_F
        peak = window(run[name],f"PEAK{ch}",0)
        budget = sc.DRIFT_FOR if name=="enc_drift" and ch==2 else 45e-6
        report(0<=delay<budget+T_PWM and status&0x2000!=0 and not status&7 and peak<I_TRIP,
               f"{name} M{ch}, {n} spurious counts ({n*360*PAIRS/8192:.1f} electrical degrees), "
               f"off after {delay*1e6:.1f} us, peak {peak:.1f} A, encoder fault status {status:04x}")
note("These pulse trains exercise rate/index checks. Small plausible offsets can escape detection.")
# ================================================================================================ 6
print("6. The converters and the current amplifiers, rotors clamped where winding A carries the whole current")
for name in ("conv_a","conv_b","conv_amp","conv_amp_low"):
    (data,summary,events),s = run[name]
    current = sc.I_LOW if name.endswith("low") else 60
    for ch,t_f in ((1,T_C),(2,T_C+.005)):
        before = mean(data,f"iq_true{ch}",t_f-.001,t_f)
        disable = when(events,f"M{ch}_FPGA_EN",0,t_f)
        off = when(events,f"M{ch}_GATES_OFF",1,t_f)
        trip = when(events,f"M{ch}_TRIP",1,t_f)
        peak = window(run[name],f"PEAK{ch}",ch-1)
        status = int(at(data,f"status{ch}",t_f+.002))
        analog = name.startswith("conv_amp")
        deadline = (19 if analog else 4)*T_PWM
        cause = (status&0xc0)!=0 if analog else (status&0x80c8)!=0
        report(abs(before-current)<1.5 and disable is not None and (off or math.inf)-t_f < deadline
               and cause and not status&7 and peak < (2*I_TRIP if analog else I_TRIP+3.5e6*3.4e-6),
               f"{name} M{ch} {before:.1f} A, gates off {((off or math.inf)-t_f)*1e6:.1f} us "
               f"(budget {deadline*1e6:.0f}), peak {peak:.2f} A, status {status:04x}, "
               f"analog trip at {trip} s")
        if peak>=85:
            note("HOLD: peak exceeds former 85 A converter fault target. Evaluate switching stress and blind phase.")
    if name=="conv_amp":
        seen = mean(data,"id_fpga1",T_C+.06e-3,T_C+.12e-3)*FS_I/32768
        report(abs(seen-current/math.sqrt(3))<1.5,
               f"missing phase A, apparent d current {seen:.2f} A vs {current/math.sqrt(3):.2f} A")
# ================================================================================================ 7
print("7. The supply: the battery's resistance goes from 0.05 to 0.8 ohm for 30 ms under load, then back")
(data, summary, events), s = run["brownout"]
t0, t1 = sc.T_SAG + sc.SAG_FOR - 8e-3, sc.T_SAG + sc.SAG_FOR - 1e-3
w = mean(data, "omega1", t0, t1)
e_ph, we = FLUX * PAIRS * w, PAIRS * w
# PRECOOLED advances winding credit only. With one active channel the
# pack starts at 5957 Q15 counts, not its 58-second boost allowance.
# The control loop reserves floor(allocation / 8) for estimator error.
draw = (5957 - 5957 // 8) * FS_I / 32768
v = BATTERY - sc.SAG_R * draw
# 1.5 (e i + R i²) = V I. Neglect field current and ripple. Check the
# assumed operating regime independently against torque and voltage limits.
i = (math.sqrt(e_ph**2+4*R*v*draw/1.5)-e_ph)/(2*R)
needed = math.hypot(e_ph+R*i,we*L_MOTOR*i)
v_sim, i_sim = mean(data, "vbus", t0, t1), mean(data, "iq_true1", t0, t1)
batt_sim = mean(data,"ibatt",t0,t1)
trips = [k for t, k, v2 in events if k.endswith("_TRIP") and v2 == 1 and sc.T_SAG < t < sc.T_SAG + sc.SAG_FOR]
report(i<60 and needed<v/math.sqrt(3)*(1-2*DEAD) and abs(batt_sim/draw-1)<.05
       and abs(v_sim/v-1)<.05 and abs(i_sim/i-1)<.05 and not trips and state(data,1,t1)[0]==1,
       f"at {rpm(w):.0f} rpm with 60 A asked, {v_sim:.1f} V, {batt_sim:.1f} A from pack, "
       f"{i_sim:.1f} A torque vs pack-limited {v:.1f} V, {draw:.1f} A, {i:.1f} A (within 5 %)")
note(f"UNDER-VOLTAGE PROTECTION ON THE BOARD (board/dual/circuit.py): the gate driver's own, below 8.0 to 8.8 V (SLVSDY6A p15), which the rig does not model; the 12 V regulator works down to 6 V (LM5164 p4) and its")
note(f"lowest simulated bus {window(run['brownout'], 'VBUS_MIN', 0):.1f} V. Verify real rail collapse and recovery separately.")
t_back = sc.T_SAG + sc.SAG_FOR
t_trip = when(events, "M1_TRIP", 1, t_back)
# Fixed average modulation over the first few PWM periods. Integrate
# harness current, bus charge and torque current. The mechanical speed
# stays fixed. Excludes the d-axis transient, PWM phase and loop response.
from netlist import RIG
def recovery(dt):
    q, bus, iq = draw, v, i
    duty = (e_ph+R*i)/v
    for step in range(round(.001/dt)):
        if iq>=I_TRIP:
            return step*dt+2.2e-6
        dq = (BATTERY-bus-SUPPLY_R*q)/RIG["lead_l"]
        dv = (q-1.5*duty*iq)/C_BUS
        di = (duty*bus-e_ph-R*iq)/L_MOTOR
        q,bus,iq = q+dt*dq,bus+dt*dv,iq+dt*di
    raise ArithmeticError("average bridge model never reached the phase threshold")
t=recovery(.05e-6)
off=when(events,"M1_GATES_OFF",1,t_back)
report(abs(t-recovery(.1e-6))<.25e-6 and t_trip is not None and abs((t_trip-t_back)/t-1)<.3
       and off is not None and 0<=off-t_trip<2e-6 and window(run["brownout"],"PEAK1",1)<I_TRIP+5,
       f"supply recovery trip {((t_trip or 9)-t_back)*1e6:.1f} us vs average bridge {t*1e6:.1f} us "
       f"(within 30 %), peak {window(run['brownout'],'PEAK1',1):.1f} A. Gates off {off} s, restart required")
# Independent capacitor recharge calculation. With fixed draw, subtract
# the final equilibrium. The lead current increment is zero initially.
# Homogeneous response has poles p and q with initial slope deltaV/L.
lead=RIG["lead_l"]
series=SUPPLY_R+RIG["esr_bulk"]/14
a=series/(2*lead)
b=math.sqrt(a*a-1/(C_BUS*lead))
p,q=-a+b,-a-b
delta=(sc.SAG_R-SUPPLY_R)*draw
tp=math.log(q/p)/(p-q)
peak=draw+delta*(math.exp(p*tp)-math.exp(q*tp))/(lead*(p-q))
# For the complete decay, integrate the transient squared by dividing
# stored energy by resistance. Add cross term and 1 ms fixed load.
impulse=C_BUS*delta
i2t=impulse*delta/(2*series)+2*draw*impulse+draw**2*.001
actual=summary["restored_peak_A"]
delay=summary["restored_delay_s"]
during=(data["t"]>=t_back)&(data["t"]<t_back+.001)
sampled=data["ibatt"][during].max()
report(summary["restored_remaining"]==0 and actual>=sampled-.001 and abs(actual/peak-1)<.15
       and abs(delay/tp-1)<.5 and t_trip is not None and 0<delay<t_trip-t_back and 0<summary["restored_i2t"]<1.25*i2t,
       f"recharge {actual:.1f} A at {delay*1e6:.1f} us vs fixed-load {peak:.1f} A at {tp*1e6:.1f} us, "
       f"CSV peak {sampled:.1f} A, first millisecond {summary['restored_i2t']:.2f} A²s "
       f"vs {i2t:.2f} A²s fixed draw, net {summary['restored_charge_C']*1e3:.2f} mC. "
       "HOLD on pack, connector, fuse, and recovery stress")
(data, summary, events), s = run["supply_lost"]
w, vb, id0, iq0 = top(data)
t0, t1 = T_F + 10e-3, T_F + 20e-3
w_l, v_l = mean(data, "omega1", t0, t1), mean(data, "vbus", t0, t1)
id_l = mean(data,"id_true1",t0,t1)
hand_v = math.sqrt(3) * (FLUX + L_MOTOR * id_l) * PAIRS * w_l / (1 - 2 * DEAD)
trips = [k for t, k, v2 in events if k.endswith("_TRIP") and v2 == 1 and t > T_F]
report(abs(v_l / hand_v - 1) < 0.05 and not trips and not over(window(run["supply_lost"], "VBUS_MAX", 0)),
       f"the battery's lead opens while DRIVING at top speed, and nothing else is done: no trip, and the FPGA still reports 'running'. The motor turns generator by itself and holds the bus at {v_l:.1f} V from the rotor's "
       f"energy ({mean(data, 'iq_true1', t0, t1):+.1f} A). By hand, the bus at which the motor's voltage with measured {-id_l:.2f} A of field weakening is all the bridge can make: {hand_v:.1f} V (within 5 %). Not detected; nothing exceeded")

# ================================================================================================ 8
print("8. Restart attempts without a completed new proof and fresh setpoint")
for name in ("trip_batt","heartbeat","enc_top","conv_a","conv_b","conv_amp","conv_amp_low"):
    (data,summary,events),s = run[name]
    for ch in ((1,2) if name.startswith("conv") else (1,)):
        fault = T_C+(ch-1)*.005 if name.startswith("conv") else T_F
        off = when(events,f"M{ch}_GATES_OFF",1,fault)
        again = when(events,f"M{ch}_GATES_OFF",0,off or fault)
        request = s.times["run"+str(ch) if name.startswith("conv") else "run"]
        report(off is not None and off<request<data["t"][-1] and again is None and not data[f"en{ch}"][-1],
               f"{name} M{ch} off at {off}, premature restart at {request}, next gate enable {again}")
note("Successful new proof and start checked separately in lesson 14.")
# ================================================================================================ the picture
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
ax = axes[0][0]
for name, label, t0 in (("trip_batt", "trip, battery connected", T_F), ("trip_open", "trip, battery lead open (30 A field weakening)", T_F), ("trip_open_deep", "the same with 60 A of field weakening", T_F),
                        ("heartbeat_open", "link loss brake, lead opens", sc.T_OPEN_IN_BRAKE), ("brake_open2", "both braking at 60 A, lead opens", sc.T_BRAKE_OPEN),
                        ("brake_open2_fast", "10 nF ADC filter only", sc.T_BRAKE_OPEN)):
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
ax.plot(d["t"][d["t"]<.105] * 1e3, d["omega1"][d["t"]<.105] * 30 / math.pi, label="channel 1: cable out at 2000 rpm"); ax.plot(d["t"] * 1e3, d["omega2"] * 30 / math.pi, label="channel 2: cable out at 500 rpm")
d = run["enc_drift"][0][0]
ax.plot(d["t"] * 1e3, d["omega2"] * 30 / math.pi, label="400 counts of error over 20 ms (from 60 ms)")
ax.set_title("position loss and injected counts"); ax.set_xlabel("ms"); ax.set_ylabel("rpm"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[1][1]
d = run["conv_amp"][0][0]
keep = (d["t"] > T_C + 5e-3 - 0.3e-3) & (d["t"] < T_C + 5e-3 + 1.2e-3)
for q in "abc":
    ax.plot((d["t"][keep] - T_C - 5e-3) * 1e3, d[f"i{q}2"][keep], label=f"winding {q.upper()}" + (" (its amplifier stuck)" if q == "b" else ""))
ax.axhline(80, color="grey", linestyle=":", linewidth=0.8); ax.axhline(-80, color="grey", linestyle=":", linewidth=0.8)
ax.set_title("a current amplifier stuck at mid-scale, 60 A, rotor clamped"); ax.set_xlabel("ms after the fault"); ax.set_ylabel("A"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(sc.HERE / "faults.png", dpi=110)

print(f"        ({time.time() - t_start:.0f} s)")
print("Component and sensor faults are models. Verify real stopping distance, transient stress and restart on the bench.")
sys.exit(0 if ok else 1)
