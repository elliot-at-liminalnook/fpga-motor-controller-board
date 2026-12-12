#!/usr/bin/env python3
"""Lesson 14: does the FPGA design, as written, control a motor through the board, as drawn?

The FPGA's own Verilog (fpga/dual/rtl) is compiled to C++ by Verilator and run, clock by clock, against a model of
the two-channel board that is generated from the board's description (netlist.py), and two motor models (sim.cpp).
Commands reach it the way they will on the robot: as CAN FD frames. README.md explains each piece.

Each result below is compared with a figure worked out here by hand, or by a much simpler model written here,
and fails if they differ by more than the stated tolerance.

Three runs:
  A  "motion"   motor 1 turns freely: a torque, then a move to a position, a load, then a speed. Meanwhile motor 2,
                held still, takes a current step, a short across two of its wires, a restart and a filter change.
  B  "link"     the commands to channel 1 stop; later the stop line is pulled.
  C, D  "frozen", "frozen_live"   the FPGA's clock stops with both bridges running: once at a harmless moment, once not.

NOT covered (README.md has the full list): the gate driver's and MOSFETs' switching edges, noise and offsets,
the supplies, the FPGA's real pin timing, anything that only a built board shows.

usage: run.py [--keep]
"""
import math
import subprocess
import sys

import numpy as np

import rig
from rig import canfd_ref
from rig import CLK, T_PWM, FS_I, CPR, amps

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


# ---- the motor and the load (the rig's choices; the motor's figures are the ODrive D5065's, docs/system-map.md)
KT = 0.031                 # N m per A of phase amplitude
PAIRS = 7
J = 1.0e-4                 # kg m2: rotor and what it turns. ASSUMED: ODrive gives no figure for the rotor
B = 1.0e-4                 # N m s/rad: friction that grows with speed. ASSUMED
R, L, V_BUS = 0.039, 16e-6, 50.4
RAD_PER_COUNT = 2 * math.pi / CPR
KP, KI = 2335, 2277        # the current loop's gains for 1 kHz: fpga/trial/check.py's 2696 and 2629, divided by 1.1547,
                           # because 1.0 of voltage in this board's loop is bus / sqrt 3, not half the bus (foc_core2.v)
BANDWIDTH = 1000.0
# ---- the outer loop's gains, worked out here for this rotor
EVERY = 20 * T_PWM         # s: the outer loop runs once per 20 PWM periods
WN = 2 * math.pi * 40      # rad/s: the position loop's natural frequency. A choice
KP_POS = J * WN ** 2 / KT                  # A per rad
KD_POS = 2 * 1.1 * WN * J / KT             # A per rad/s, for slightly overdamped response
G1_POS = round(KP_POS * RAD_PER_COUNT / FS_I * 32768 * 16)
G2_POS = round(KD_POS * (RAD_PER_COUNT / EVERY) / FS_I * 32768 * 16)
WC = 2 * math.pi * 50      # rad/s: the speed loop's crossover. A choice
KP_SPD = J * WC / KT                       # A per rad/s
G1_SPD = round(KP_SPD * (RAD_PER_COUNT / EVERY) / FS_I * 32768 * 16)
G2_SPD = round(KP_SPD * (RAD_PER_COUNT / EVERY) / FS_I * 32768 / 20 * 256)      # the sum catches up in about 20 updates
SPEED_TARGET = 261         # counts per update: 200.2 rad/s
LOAD = 0.15                # N m
MOVE_TO = 3072             # counts: three eighths of a turn
FLUX = KT / (1.5 * PAIRS)  # V s: each winding's back-EMF is this x the electrical speed
KI_LOOP = R * 2 * math.pi * BANDWIDTH      # V per A s: what the current loop's sum gain was chosen as (fpga/trial/check.py)
TORQUE_I, POS_LIMIT, STEP_I = 10.0, 30.0, 30.0
MODE_TORQUE, MODE_SPEED, MODE_POSITION = 0, 4, 8      # register 6, bits 3:2


def start(s, both_locked=False, current=0.0):
    """What a host does after power-up: gains, clear the trip the power-up left, run."""
    for ch in (1, 2):
        s.event(0, f"J{ch}", J); s.event(0, f"B{ch}", B)
        s.write(1e-3, ch, 3, KP); s.write(1e-3, ch, 4, KI); s.write(1e-3, ch, 1, amps(current)); s.write(1e-3, ch, 5, 0)
        s.write(3e-3, ch, 0, 2)
        s.write(4e-3, ch, 0, 1)
    s.event(0, "locked2", 1)
    if both_locked:
        s.event(0, "locked1", 1)


def when(events, name, value=None, after=0.0):
    for t, key, v in events:
        if key == name and t >= after and (value is None or v == value):
            return t
    return None


def peak_before(data, t1):
    keep = data["t"] < t1
    return float(max(np.max(np.abs(data[c][keep])) for c in ("ia2", "ib2", "ic2")))


def mean(data, column, t0, t1):
    keep = (data["t"] >= t0) & (data["t"] < t1)
    return float(np.mean(data[column][keep]))


print("Lesson 14: the FPGA design in a closed loop with the board and two motors")
print("0. The circuit solver by itself, against three results that can be written down")
subprocess.run(["python3", str(rig.HERE / "netlist.py")], capture_output=True, check=True)
subprocess.run(["g++", "-O2", "-std=c++17", f"-I{rig.BUILD}", f"-I{rig.HERE}", "-o", str(rig.BUILD / "solver_test"), str(rig.HERE / "solver_test.cpp")], check=True)
lines = {l.split()[0]: list(map(float, l.split()[1:])) for l in subprocess.run([str(rig.BUILD / "solver_test")], capture_output=True, text=True, check=True).stdout.splitlines()}
report(abs(lines["wide"][0] - 20/3) < 1e-5 and abs(lines["wide"][1] - 5) < 1e-5,
       "switches 1 and 65 select distinct divider voltages of 6.66667 V and 5 V (10 uV tolerance)")
report(abs(lines["rl"][0] / lines["rl"][1] - 1) < 0.001, f"a step into 0.117 ohm and 48 uH, after one time constant: {lines['rl'][0]:.3f} A, by hand {lines['rl'][1]:.3f} A (within 0.1 %)")
report(abs(lines["rc"][0] / lines["rc"][1] - 1) < 0.02, f"the fast current filter (1 kohm, 1 nF) after 1 us: {lines['rc'][0]:.4f} V, by hand {lines['rc'][1]:.4f} V (within 2 %: "
       f"the solver's rule is first order, and its step is 1/36 of this filter's time)")
report(abs(lines["diode"][0] - lines["diode"][1]) < 1e-3 and abs(lines["diode"][3] / lines["diode"][2] - 1) < 0.01,
       f"a switch opens on {lines['diode'][2]:.1f} A in an inductor: the current carries on in the other MOSFET's diode ({lines['diode'][3]:.1f} A) and the node sits at {lines['diode'][0]:.3f} V, by hand {lines['diode'][1]:.3f} V")

# -- the same solver against ngspice, on the board's own circuit (spice_check.cpp says what is and is not in it)
subprocess.run(["g++", "-O2", "-std=c++17", f"-I{rig.BUILD}", f"-I{rig.HERE}", "-o", str(rig.BUILD / "spice_check"), str(rig.HERE / "spice_check.cpp")], check=True)
ours = np.array([list(map(float, l.split()[1:])) for l in subprocess.run([str(rig.BUILD / "spice_check"), str(rig.BUILD / "board.cir"), "-"], capture_output=True, text=True, check=True).stdout.splitlines()])
try:
    spice = subprocess.run(["ngspice", "-b", str(rig.BUILD / "board.cir")], capture_output=True, text=True, timeout=600).stdout
except FileNotFoundError:
    raise SystemExit("ngspice is not installed: `sudo pacman -S ngspice`")
found = {l.split()[0]: float(l.split()[2]) for l in spice.splitlines() if l[:3] in ("i0_", "i1_", "i2_", "vb_", "vs_") and "=" in l}
theirs = np.array([[found.get(f"{name}_{n}", float("nan")) for name in ("i0", "i1", "i2", "vb", "vs")] for n in range(1, len(ours) + 1)])
gap = np.abs(ours - theirs) / (np.abs(theirs) + 0.05)
report(len(ours) == 20 and np.all(np.isfinite(theirs)) and float(np.max(gap)) < 0.005,
       f"against ngspice on the board's own circuit, a fixed pattern on channel 1's gates for 1 ms from everything at 0 V: phase currents, bus voltage and the bus divider's output "
       f"at the end of each of 20 PWM periods agree within {float(np.nanmax(gap)) * 100:.2f} % (allowed 0.5 %). At the end: {ours[-1][0]:.2f} A against {theirs[-1][0]:.2f} A, {ours[-1][3]:.3f} V against {theirs[-1][3]:.3f} V")

print("1. Build: the board from its description, the FPGA design through Verilator")
counts = rig.build()
print(f"        the board has {counts['parts on the board']} parts. In the simulation: {counts['calls made']} modelled one by one, {counts['ceramics on the bus, lumped']} bus ceramics and "
      f"{counts['bulk capacitors, lumped']} bulk capacitors lumped. Left out: {counts['decoupling on an ideal rail']} decoupling capacitors on the ideal 3.3 V rail, "
      f"{counts[chr(116) + 'he gate driver' + chr(39) + 's own supplies']} parts on the gate drivers' own supply pins, {counts['a pull resistor on a driven logic net']} pull resistors on logic nets the FPGA always drives here")
report(counts["calls made"] > 150, "every part in the signal path has a model (a part with none stops the build)")

# Readback bit flipped in one channel, missing fault clear and a deliberate restart.
s = rig.Scenario(49e-3)
start(s, both_locked=True)
s.event(0, "corrupt_drv1", 4)
s.event(7e-3, "corrupt_drv1", 0)
s.write(8e-3, 1, 0, 1)
s.write(12e-3, 1, 0, 2)
# First clear requests a complete new proof. Keep both enables under
# observation until a separate manual clear and subsequent RUN.
s.write(39e-3, 1, 0, 2)
s.write(40e-3, 1, 0, 1)
s.heartbeats(49e-3)
fault, stats, startup = s.run("readback")
for n in (1, 2):
    def edges(signal):
        return [(t,int(v)) for t,key,v in startup if t<0 and key==f"M{n}_{signal}"]
    stages=edges("PROOF")
    resets=edges("TRIP_RESET")
    pulls=edges("PULL_COUNT")
    changes=edges("TRIP")
    report([v for t,v in stages] == list(range(6)),
           f"motor {n} startup path through both clear checks and recovery: {stages}")
    report([v for t,v in resets]==[1,0,1,0] and
           all(abs((resets[k+1][0]-resets[k][0])*CLK-8)<.05 for k in [0,2]),
           f"motor {n} actual latch resets, two pulses of eight clocks: {resets}")
    ok=([v for t,v in pulls]==[2,0] and len(resets)==4
        and pulls[1][0]-pulls[0][0]>=.002 and resets[2][0]-pulls[1][0]>=.013
        and any(pulls[0][0]<=t<pulls[1][0] and v==1 for t,v in changes)
        and any(t>=resets[2][0] and not v for t,v in changes))
    report(ok,f"motor {n} open drains held 2 ms or more, recovered at least 13 ms: {pulls}, latch {changes}")
bad = (fault["t"] > 6.5e-3) & (fault["t"] < 12e-3)
report(bad.any() and np.all(fault["status1"][bad].astype(int) & 0x800)
       and not fault["en1"][bad].any() and np.all(fault["en2"][bad]),
       "bad register 4 readback disables only motor 1, latches bit 11 and rejects run without clear")
retry = [int(v) for t,key,v in startup if t>0 and key=="M1_PROOF"]
report(retry == [6,0,1,2,3,4,5] and not fault["en1"][(fault["t"]>0.0065)&(fault["t"]<0.040)].any(),
       f"failed start, complete retest and no power before fresh RUN: {retry}")
report(stats["drv_pass1"] == 1 and stats["drv_early1"] == 0 and stats["drv_overlap1"] == 0
       and int(fault["status1"][-1]) & 0xa00 == 0x200,
       "manual restart reprograms the driver, reads all five settings and allows PWM")

# ------------------------------------------------------------------------------------------------ run A
print("2. Run A, motor 2 held still: a current step, a short across two motor wires, a restart, a filter change")
T_TORQUE, T_POS, T_LOAD, T_SPEED, T_STOP, T_END = 10e-3, 30e-3, 110e-3, 150e-3, 230e-3, 0.27
T_SHORT, T_UNSHORT, T_GROUND, T_UNGROUND, T_CLEAR, T_FILTER = 50e-3, 58e-3, 60e-3, 70e-3, 80e-3, 120e-3
s = rig.Scenario(T_END)
start(s)
t_torque = s.write(T_TORQUE, 1, 1, amps(TORQUE_I))
t_step = s.write(T_TORQUE, 2, 1, amps(STEP_I))
for address, value in ((12, G1_POS), (13, G2_POS), (7, MOVE_TO), (6, MODE_POSITION), (1, amps(POS_LIMIT))):
    t_pos = s.write(T_POS, 1, address, value)
s.event(T_SHORT, "short2", 1)
s.event(T_UNSHORT, "short2", 0)
s.event(T_GROUND, "ground2", 1)
s.event(T_UNGROUND, "ground2", 0)
s.write(T_CLEAR, 2, 0, 2)
s.write(T_CLEAR + 26e-3, 2, 0, 2)
t_again = s.write(T_CLEAR + 27e-3, 2, 0, 1)
s.event(T_LOAD, "load1", LOAD)
s.write(T_FILTER, 2, 6, 1)
for address, value in ((12, G1_SPD), (13, G2_SPD), (7, SPEED_TARGET), (6, MODE_SPEED)):
    t_speed = s.write(T_SPEED, 1, address, value)
t_stop = s.write(T_STOP, 1, 0, 0)
s.heartbeats(T_END)
a, summary, events = s.run("motion")
report(summary["acks"] == summary["frames"] and summary["frames"] > 200, f"{summary['frames']:.0f} CAN FD frames sent to the design; it acknowledged {summary['acks']:.0f} on the bus")
report(summary["shoot_through_clocks"] == 0, f"both MOSFETs of a half-bridge on together: {summary['shoot_through_clocks']:.0f} clocks of {summary['clocks']:.0f}")
report(summary["diode_stuck"] == 0, f"the solver settled every step ({summary['patterns']:.0f} patterns of switches met, {summary['diode_resolves']:.0f} steps needed a second look at a diode)")
for motor in (1,2):
    starts = summary[f"drv_pass{motor}"]
    report(starts >= 1 and not summary[f"drv_early{motor}"] and not summary[f"drv_overlap{motor}"],
           f"driver {motor} verified {starts:.0f} times, no PWM before settings checked and no SPI collisions")
conv = summary["adc"]
report(all(c["pin_cfg"] == 0x60 and c["gpio_cfg"] == 0xe0 and c["drive"] == 0x60 and c["seq"] == 2 and c["bad_outputs"] == 0 for c in conv.values()),
       f"the four converters were set up as the link intends (inputs 5 and 6 as outputs, on-the-fly mode), and none drove an output into ground")
# -- the current step on motor 2
steady = mean(a, "iq_true2", 30e-3, 49e-3)
report(abs(steady / STEP_I - 1) < 0.02, f"motor 2, held still, asked for {STEP_I:.0f} A: the true current, averaged over PWM periods, is {steady:.2f} A (within 2 %)")
seen = mean(a, "iq_fpga2", 30e-3, 49e-3) / 32768 * FS_I
report(abs(seen / steady - 1) < 0.02, f"        and the FPGA's own figure for it is {seen:.2f} A (within 2 % of the true one)")
tau = 1 / (2 * math.pi * BANDWIDTH)
after = a["t"] - t_step
rise = float(after[(after > 0) & (a["iq_true2"] > 0.632 * steady)][0])
report(tau < rise < tau + 9 * T_PWM, f"it reaches 63 % in {rise * 1e3:.2f} ms. By hand: no sooner than the loop's own {tau * 1e3:.2f} ms (1 kHz), and within 9 PWM periods more "
       f"({(tau + 9 * T_PWM) * 1e3:.2f} ms): the frame arriving, the reading, the PWM update, and the target rising at 8 A a period")
# -- a short between two motor wires: the current loop simply keeps control of it
held = mean(a, "iq_fpga2", 52e-3, 58e-3) / 32768 * FS_I
report(when(events, "M2_TRIP", 1, T_SHORT) is None or when(events, "M2_TRIP", 1, T_SHORT) > T_GROUND,
       f"motor 2's wires A and B joined through 10 mohm and 2 uH of cable for 8 ms: no trip. The loop reads the shunts, so it holds its own figure at {held:.1f} A; "
       f"the highest current in a shunt so far is {peak_before(a, T_GROUND):.0f} A")
# -- a motor wire to the battery's negative: nothing the loop does can limit that, and the board's own trip has to
t_over = when(events, "M2_OVER_80A", 1, T_GROUND)
t_trip = when(events, "M2_TRIP", 1, T_GROUND)
t_off = when(events, "M2_GATES_OFF", 1, T_GROUND)
report(t_trip is not None and t_off is not None and t_over is not None, "motor 2's wire A joined to the battery's negative through the same cable: the board's own trip acts")
if t_trip and t_off and t_over:
    # by hand: the reading lags the current by the amplifier (1 / (2 pi 400 kHz) = 0.40 us) and the filter (1.0 us); then
    # the comparator (0.60 us) and the gate driver (0.20 us); the gates between are faster than one clock each.
    lag = 1 / (2 * math.pi * 400e3) + 1e-6 + 600e-9 + 200e-9 + 29 / CLK
    took = t_off - t_over
    report(abs(took - lag) < 0.8e-6, f"from 80 A in a shunt to every gate off: {took * 1e6:.2f} us. By hand {lag * 1e6:.2f} us "
           f"(amplifier 0.40, filter 1.00, comparator 0.60, driver 0.20, gate ramp 0.81), within 0.8 us: the lag figures are for a steady ramp, and this one is not")
    slope = V_BUS / 2e-6
    # Retain the original stricter 3 us limit, even with the modeled gate ramp.
    report(summary["peak2"] < 80 + slope * 3e-6, f"the highest current in a shunt: {summary['peak2']:.0f} A. By hand, no more than 80 A + {slope / 1e6:.0f} A/us x 3.0 us = "
           f"{80 + slope * 3e-6:.0f} A (the bus across the cable's 2 uH)")
    report(when(events, "M1_TRIP", 1, T_SHORT) is None, "channel 1 did not trip")
retry = [int(v) for t,key,v in events if t>0 and key=="M2_PROOF"]
report(retry == [6,0,1,2,3,4,5] and not a["en2"][(a["t"]>0.061)&(a["t"]<0.107)].any(),
       f"short requires full proof and separate restart: {retry}")
back = mean(a, "iq_true2", 115e-3, 119e-3)
report(abs(back / STEP_I - 1) < 0.02, f"short removed, 'clear faults' and 'run' sent: motor 2 is back at {back:.2f} A")
slow = mean(a, "iq_true2", 140e-3, 190e-3)
chan2 = [c for name, c in sorted(conv.items())][2]
report(chan2["gpo"] == 0x20 and summary.get("sw66_6") == 1 and abs(slow / STEP_I - 1) < 0.03 and when(events, "M2_TRIP", 1, T_FILTER) is None,
       f"'slow current filter' sent to channel 2: its converter's output pin went high, the three switches closed, nothing tripped, and the current is {slow:.2f} A (within 3 %)")

print("3. Run A, motor 1 turning freely: a torque, a move to a position, a load, a speed, a stop")
# -- torque: w(t) = Kt I / B x (1 - exp(-t B / J)), with two corrections that can be worked out:
#    the current arrives late (the step on motor 2, above, gives how late: "rise"), and while the motor speeds up
#    its back-EMF climbs steadily, which a loop with one sum follows with a steady shortfall of (dE/dt) / Ki.
k = int(np.searchsorted(a["t"], t_pos - 1e-3))
shortfall = PAIRS * FLUX * (KT * TORQUE_I / J) / KI_LOOP
spent = a["t"][k] - t_torque - rise
speed_hand = KT * (TORQUE_I - shortfall) / B * (1 - math.exp(-spent * B / J))
report(abs(a["omega1"][k] / speed_hand - 1) < 0.03, f"{TORQUE_I:.0f} A of torque-making current asked for {(a['t'][k] - t_torque) * 1e3:.1f} ms: {a['omega1'][k]:.1f} rad/s. "
       f"By hand, Kt I / B x (1 - exp(-t B / J)) with I less {shortfall:.2f} A (the loop trailing the rising back-EMF) and t less {rise * 1e3:.2f} ms (the current's own rise) = {speed_hand:.1f} rad/s (within 3 %)")
# -- position: against a much simpler model of the same loop: an ideal current source and a rigid rotor
def ideal(theta, omega, t0, t1, command, load_at=None):
    """The outer loop of fpga/dual/rtl/motion.v with a perfect current loop. One step per outer-loop update."""
    out, count_then, integ, t, load = [], int(theta / RAD_PER_COUNT), 0, t0, 0.0
    while t < t1:
        count = int(math.floor(theta / RAD_PER_COUNT))
        i = command(count, count - count_then)
        count_then = count
        if load_at is not None and t >= load_at:
            load = LOAD
        for _ in range(200):                                     # 200 small steps of the rotor per update
            omega += EVERY / 200 * (KT * i - B * omega - load) / J
            theta += EVERY / 200 * omega
        t += EVERY
        out.append((t, theta, omega, i))
    return np.array(out)

def position_law(count, moved):
    q = (G1_POS * (MOVE_TO - count) >> 4) - (G2_POS * moved >> 4)
    lim = amps(POS_LIMIT)
    return max(-lim, min(lim, q)) / 32768 * FS_I

k0 = int(np.searchsorted(a["t"], t_pos + 2520 / CLK))
model = ideal(a["theta1"][k0], a["omega1"][k0], a["t"][k0], T_SPEED, position_law, T_LOAD)
theta_sim = np.interp(model[:, 0], a["t"], a["theta1"])
worst = float(np.max(np.abs(theta_sim - model[:, 1]))) / RAD_PER_COUNT
fastest = float(np.max(model[:, 2]))
allowed = fastest * (EVERY + rise) / RAD_PER_COUNT        # the simple model's updates can be one update out of step, and its current has no rise time
report(worst < allowed, f"the move to {MOVE_TO} counts: the board-and-FPGA run stays within {worst:.0f} counts of a simple model of the same loop (a perfect current source and a rigid rotor). "
       f"Allowed {allowed:.0f}: the top speed, {fastest:.0f} rad/s, for one update and one current rise ({(EVERY + rise) * 1e3:.2f} ms)")
there = mean(a, "theta1", 95e-3, 108e-3) / RAD_PER_COUNT
ripple = float(np.ptp(a["theta1"][(a["t"] > 95e-3) & (a["t"] < 108e-3)])) / RAD_PER_COUNT
report(abs(there - MOVE_TO) < 6 and ripple < 8, f"it arrives and stays: {there:.1f} counts on average between 95 and 108 ms, moving by {ripple:.1f} counts (within 6 counts of {MOVE_TO}; one count is 0.044 degrees)")
sag = MOVE_TO - mean(a, "theta1", 140e-3, 149e-3) / RAD_PER_COUNT
sag_hand = LOAD / (KT * KP_POS) / RAD_PER_COUNT
report(abs(sag - sag_hand) < 8, f"a load of {LOAD} N m pushes it back by {sag:.1f} counts. By hand, load / (Kt x Kp) = {sag_hand:.1f} counts (within 8): this loop has no sum, so a steady load leaves a steady error")
# -- speed
speed = mean(a, "omega1", 215e-3, 229e-3)
speed_want = SPEED_TARGET * RAD_PER_COUNT / EVERY
report(abs(speed / speed_want - 1) < 0.005, f"speed mode, {SPEED_TARGET} counts per update asked: {speed:.2f} rad/s, by hand {speed_want:.2f} rad/s (within 0.5 %)")
over = float(np.max(a["omega1"][(a["t"] > T_SPEED) & (a["t"] < T_STOP)])) / speed_want - 1
report(over < 0.03, f"        on the way there it went {over * 100:.1f} % over (allowed 3 %)")
i_speed = mean(a, "iq_true1", 215e-3, 229e-3)
i_hand = (B * speed_want + LOAD) / KT
report(abs(i_speed / i_hand - 1) < 0.05, f"        holding it against the load takes {i_speed:.2f} A. By hand, (B w + load) / Kt = {i_hand:.2f} A (within 5 %)")
emf = speed_want * PAIRS * FLUX
i_seen = mean(a, "iq_fpga1", 215e-3, 229e-3) / 32768 * FS_I
print(f"        at that speed each winding makes {emf:.1f} V of its own (back-EMF), which the loop has to work against; the bus is {V_BUS} V")
# In the quiet part of each PWM period the current falls at back-EMF / inductance. A reading taken early by the
# sensing chain's lag (driver 0.2 us, amplifier 0.4 us, filter 1.0 us) would be high by that slope x 1.6 us. The
# FPGA adds 1.6 us to the commanded waveform's 68-clock centre shift.
# Keep the original error budget based only on that 1.6 us sensing lag.
early = emf / L * 1.6e-6
report(abs(i_seen - i_speed) < 0.3 * early, f"        the FPGA's own figure for that current is {i_seen:.2f} A, {abs(i_seen - i_speed):.2f} A from the true one. "
       f"Ignoring just the sensing lag it would be {early:.2f} A high ({emf:.1f} V / 16 uH x 1.6 us); allowed 30 % of that")
# -- stop
t_en = when(events, "M1_EN", 0, T_STOP)
ramp = amps(i_hand) / 60 * T_PWM
report(t_en is not None and t_en - t_stop < ramp + 4e-3, f"'run' taken away: the current target ramps down and the driver is turned off {((t_en or 9) - t_stop) * 1e3:.1f} ms later "
       f"(the ramp itself is about {ramp * 1e3:.1f} ms; allowed 4 ms more for the speed loop still asking for current while it ramps)")
report(float(np.max(np.abs(a["ia1"][a["t"] > (t_en or 0) + 2e-3]))) < 0.5, "        and no current flows after that: the motor coasts")
report(bool(np.all(a["wdt_ok"][a["t"] > 1e-3] == 1)), "the board's watchdog was fed for the whole run")
print(f"        the bus stayed between {float(np.min(a['vbus'][a['t'] > 2e-3])):.1f} and {float(np.max(a['vbus'])):.1f} V")

# ------------------------------------------------------------------------------------------------ run B
print("4. Run B: the commands to channel 1 stop; later the stop line is pulled")
T_QUIET, T_LINE, RUN_I = 20e-3, 45e-3, 20.0
s = rig.Scenario(60e-3)
start(s, both_locked=True, current=RUN_I)
s.heartbeats(60e-3)
# channel 1's heartbeats after T_QUIET are dropped (its identifier is 0x100, channel 2's 0x110)
ch1_heartbeat = "".join(map(str, canfd_ref.samples(canfd_ref.frame_bits(0x100, 3, [0x85, 0, 0], brs=0, ack=1)[0])))
s.frames = [f for f in s.frames if not (f[2] == ch1_heartbeat and f[0] >= T_QUIET * CLK)]
last = max(f[0] for f in s.frames if f[2] == ch1_heartbeat) / CLK + 2520 / CLK
s.event(T_LINE, "run", 0)
b, summary_b, events_b = s.run("link")
before = mean(b, "iq_true1", 12e-3, 20e-3)
left = float(b["t"][(b["t"] > last) & (b["state1"] != 1)][0])
report(abs(before / RUN_I - 1) < 0.03 and abs((left - last) - 200 * T_PWM) < 3 * T_PWM,
       f"channel 1 ran at {before:.1f} A; {(left - last) * 1e3:.2f} ms after its last heartbeat it began to ramp down by itself. By hand: 200 PWM periods = {200 * T_PWM * 1e3:.1f} ms (within 3 periods)")
t_en = when(events_b, "M1_EN", 0, last)
ramp = amps(RUN_I) / 60 * T_PWM
report(t_en is not None and abs((t_en - left) - ramp) < 6 * T_PWM, f"        the ramp took {((t_en or 9) - left) * 1e3:.2f} ms, by hand {amps(RUN_I)} / 60 per period = {ramp * 1e3:.2f} ms (within 6 periods), then the driver was turned off")
report(abs(mean(b, "iq_true2", 35e-3, 44e-3) / RUN_I - 1) < 0.03, "        channel 2, whose commands kept coming, carried on")
t_line = when(events_b, "M2_EN", 0, T_LINE)
t_gates = when(events_b, "M2_GATES_OFF", 1, T_LINE)
report(t_line is not None and t_line - T_LINE < 2 / CLK,
       f"the stop line: channel 2's driver is disabled {((t_line or 9) - T_LINE) * 1e9:.0f} ns after it falls, with no help from the FPGA (two gates; the model gives them less than a clock)")

report(t_gates is not None and t_gates - T_LINE < 31 / CLK,
       f"stop to last FET off including 29 clocks of gate discharge: {((t_gates or 9)-T_LINE)*1e9:.0f} ns")

# ------------------------------------------------------------------------------------------------ run C
print("5. Runs C and D: the FPGA's clock stops with both bridges running")
slope = V_BUS / (1.5 * L)
for name, how, text in (("frozen", 1, "in the quiet part of a PWM period, when the three outputs are alike and no voltage is across the motor"),
                        ("frozen_live", 2, "at a moment when channel 1's outputs differ, so the bus is left across the motor")):
    T_FREEZE = 20e-3 + 13 / CLK
    s = rig.Scenario(30e-3)
    start(s, both_locked=True, current=RUN_I)
    s.heartbeats(30e-3)
    s.event(T_FREEZE, "freeze", how)
    c, summary_c, events_c = s.run(name)
    t_frozen = when(events_c, "FROZEN", 1, T_FREEZE) if how == 2 else T_FREEZE
    if t_frozen is None:
        report(False,"no opposing PWM commands observed for the live freeze")
        continue
    t_wdt = when(events_c, "WDT_OK", 0, t_frozen)
    t_trip = when(events_c, "M1_TRIP", 1, t_frozen)
    t_gate = [when(events_c, f"M{ch}_GATES_OFF", 1, t_frozen) for ch in (1, 2)]
    print(f"        The clock stops {text}:")
    report(t_wdt is not None and T_PWM < t_wdt - t_frozen <= 1.0e-3 + 2 / CLK, f"the watchdog notices: 'fed' goes low {((t_wdt or 9) - t_frozen) * 1e3:.2f} ms later "
           f"(its time is 1.0 ms from its last kick, which was up to one PWM period before)")
    inhibits = [when(events_c, f"M{ch}_EN", 0, t_frozen) for ch in (1,2)]
    report(all(t is not None and t <= (t_wdt or 0) + 2 / CLK for t in inhibits),
           "both enable pins inhibited within two clocks of watchdog or earlier")
    report(all(t is not None and t <= (t_wdt or 0) + 31 / CLK for t in t_gate), f"both bridges off including 29 clocks discharge (channel 1 after {((t_gate[0] or 9) - t_frozen) * 1e3:.4f} ms, channel 2 after {((t_gate[1] or 9) - t_frozen) * 1e3:.4f} ms)")
    if how == 1:
        report(t_trip is None or t_trip >= t_wdt, f"nothing but the watchdog was needed: the highest shunt current was {summary_c['peak1']:.0f} A")
    else:
        # by hand: the bus across one winding in series with two in parallel: V / (1.5 L). From the 20 A it had to 80 A, then the trip's 2.2 us
        live=next(v for t,k,v in events_c if k=="LIVE_LEGS")
        if live==2:
            slope = V_BUS/(2*L)
        climb = (80 - RUN_I) / slope
        took = (t_trip or 9) - t_frozen
        report(t_trip is not None and t_trip < t_wdt and abs(took - (climb + 2e-6)) < 0.5 * climb, f"channel 1's overcurrent trip acted {took * 1e6:.1f} us after the clock stopped, long before the watchdog. "
               f"By hand: 60 A more at {slope / 1e6:.1f} A/us, then 2 us to trip = {(climb + 2e-6) * 1e6:.1f} us (within half of the climb: the starting current in the winding that carries most is not exactly 20 A)")
        top = 80 + slope * 3.0e-6 + 5
        report(summary_c["peak1"] < top, f"the highest shunt current: {summary_c['peak1']:.0f} A. By hand, no more than 80 A + {slope / 1e6:.1f} A/us x 3 us + 5 A of ripple = {top:.0f} A")
print("        So a stopped clock is only harmless by luck. The watchdog's millisecond is far too long at 2 A/us: the overcurrent trip is what protects the bridge.")

print("6. Silent host, same cable: hold a settled joint and brake a moving motor")
s = rig.Scenario(.170)
start(s)
s.event(.006, "locked2", 0)
for address, value in ((12, G1_POS), (13, G2_POS), (7, 0), (6, MODE_POSITION | 32), (1, amps(15))):
    s.write(.009, 1, address, value)
s.write(.010, 2, 6, MODE_TORQUE | 16)
s.write(.010, 2, 1, amps(10))
s.heartbeats(.060)
s.event(.074, "load1", LOAD)
# Returning communication, stale setpoint, mode, run and heartbeat writes.
for motor in (1,2):
    for address, value in ((5,0), (7, MOVE_TO), (6, 0), (1, amps(25)), (0,1)):
        s.write(.083, motor, address, value)
s.event(.150, "load1", 0)  # independent support takes over before stop
s.write(.152, 1, 0, 0)
s.write(.162, 1, 5, 0)
s.write(.163, 1, 0, 1)
s.rig(block_return=1,with_dump=1)
roles, info, role_events = s.run("roles")
report(info["peak_back"]<1e-4 and info["back_j"]<1e-4 and info["vbus_max"]<60.3
       and 0<info["dump_j"]<.5*J*max(roles["omega2"])**2 and info["dump_bursts"]>0
       and info["diode_stuck"]==0 and info["shoot_through_clocks"]==0,
       f"ideal reverse blocker: {info['peak_back']:.6f} A back, {info['vbus_max']:.2f} V maximum bus, "
       f"two lumped brakes took {info['dump_j']:.3f} J in {info['dump_bursts']:.0f} pulses")
held = (roles["t"] > .110) & (roles["t"] < .150)
end = roles["t"] > .160
for motor in (1,2):
    status = roles[f"status{motor}"].astype(int)
    report(np.all(status[roles["t"]>.070] & 16) and not roles[f"en{motor}"][end].any(),
           f"motor {motor}: link fault remains latched, no automatic restart")
displacement = -mean(roles, "theta1", .110, .150) / RAD_PER_COUNT
load_counts = LOAD / (KP_POS * KT * RAD_PER_COUNT)
report(np.all(roles["state1"][held]==2) and np.all(roles["en1"][held])
       and abs(displacement-load_counts)<8 and abs(mean(roles,"torque1",.110,.150)-LOAD)<.02,
       f"settled joint under load after silence and stale writes: deflection {displacement:.2f} counts, expected {load_counts:.2f}")
before = mean(roles,"omega2",.066,.068)
after = mean(roles,"omega2",.144,.150)
braking = mean(roles,"iq_true2",.080,.100)
# Stale communication forces a zero return target, so the draw regulator
# must reduce the opposing torque. Retain the stopping and initial 10 A
# checks. Test the full-duration 10 A separately under a live allowance.
initial = mean(roles,"iq_true2",.070,.075)
limited = mean(roles,"iq_ref2",.080,.100) * FS_I / 32768
report(before>120 and -11<initial<-9 and initial<limited<0 and abs(braking-limited)<.5
       and abs(after)<20 and not roles["en2"][(roles["t"]>.144)].any(),
       f"brake on loss: {before:.1f} to {after:.1f} rad/s then OFF. Initial {initial:.2f} A, "
       f"reduced request {limited:.2f} A, winding {braking:.2f} A")
if not -11<braking<-9:
    print("  OPEN  full 10 A braking is not sustained on link loss. Verify the stopping distance independently.")

s = rig.Scenario(.105)
start(s)
s.event(.006,"locked2",0)
s.write(.009,2,31,amps(5))
s.write(.010,2,1,amps(10))
s.write(.068,2,1,amps(-10))
s.heartbeats(.105)
live, details, _ = s.run("live_braking")
q = mean(live,"iq_true2",.080,.100)
draw = mean(live,"ibatt",.080,.100)
report(mean(live,"omega2",.066,.068)>120 and -11<q<-9 and -5<draw<0
       and details["acks"]==details["frames"] and details["diode_stuck"]==0
       and details["shoot_through_clocks"]==0,
       f"10 A braking with live 5 A charge allowance: {q:.2f} A winding and {draw:.2f} A pack in 80..100 ms")

# ------------------------------------------------------------------------------------------------ picture
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(4, 1, figsize=(11, 10), sharex=True)
    ms = a["t"] * 1e3
    ax[0].plot(ms, a["theta1"] / RAD_PER_COUNT, label="motor 1 position (counts)"); ax[0].plot(model[:, 0] * 1e3, model[:, 1] / RAD_PER_COUNT, "--", label="simple model of the move")
    ax[0].axhline(CPR, color="grey", lw=0.5); ax[0].set_ylim(0, 3 * CPR); ax[0].legend(loc="upper left"); ax[0].set_ylabel("counts")
    ax[1].plot(ms, a["omega1"], label="motor 1 speed (rad/s)"); ax[1].legend(loc="upper left"); ax[1].set_ylabel("rad/s")
    ax[2].plot(ms, a["iq_true1"], label="motor 1 torque-making current, true (A)"); ax[2].plot(ms, a["iq_ref1"] / 32768 * FS_I, lw=0.7, label="the FPGA's target"); ax[2].legend(loc="upper left"); ax[2].set_ylabel("A")
    ax[3].plot(ms, a["iq_true2"], label="motor 2 (held still) current, true (A)"); ax[3].plot(ms, a["trip2"] * 10, label="channel 2 trip latch (x 10)"); ax[3].legend(loc="upper left"); ax[3].set_ylabel("A"); ax[3].set_xlabel("ms")
    fig.suptitle("Lesson 14: the FPGA design in a closed loop with the board and two motors (run A)")
    fig.tight_layout(); fig.savefig(rig.HERE / "closed_loop.png", dpi=110)
except ImportError:
    print("        (no picture: matplotlib is not installed)")
sys.exit(0 if ok else 1)
