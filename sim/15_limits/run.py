#!/usr/bin/env python3
"""Lesson 15: how much the board can do. Torque, speed, power, and the battery it takes.

Three runs in the simulation of lesson 14 (sim/14_closed_loop): the real Verilog, the board as drawn, two motors.

  1. LADDER. Both rotors clamped. The current asked for goes up in steps until the board's own trip stops it.
     That finds the largest current, and so the largest torque, the board will hold.
  2. FULL BATTERY (50.4 V, 0.05 ohm with its lead). Rotors free. Channel 1 is asked for 30 A and channel 2 for 60 A
     until neither can go faster; then channel 2 is asked to brake at 60 A. That finds the speed at which the voltage
     runs out, the top speed, the power, the battery current, and what braking does to the battery.
  3. LOW BATTERY (36 V, 0.10 ohm). The same.
  (Parts 5 and 6 add the battery limits, field weakening, the winding limit and the braking stop; part 7 two faults
  found by the audit of 2026-12-10.)

THE MOTOR is the ODrive D5065 figures of the earlier lessons (docs/system-map.md), on both channels. Speeds and
torques below are this motor's. The currents, the voltages and the battery figures are the board's.

Each figure is checked against one worked out by hand here, within a stated tolerance.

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
from rig import FS_I, T_PWM, amps  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


# the motor
R_MOTOR, L_MOTOR, PAIRS, KT, J, B = 0.039, 16e-6, 7, 8.27 / 270, 1e-4, 1e-4
FLUX = KT / (1.5 * PAIRS)               # V s per electrical rad/s
# the board
R_BOARD = 0.0027 + 0.0005               # ohm in series with each winding: one MOSFET and the shunt
R = R_MOTOR + R_BOARD
I_TRIP = 80.0                           # A: the comparators' level (board/dual/circuit.py: 2.447 V and 0.853 V)
V_OV = 3.3 * 23.7 / 33.7 * (41.2 + 41.2 + 3.3) / 3.3      # V: the over-voltage comparator's level, from its two dividers
DEAD = rig.timing_fraction()  # linear modulation estimate, excludes clipping near the rails
# The current loop's gains for 1 kHz with this motor (as lesson 14), and the back-EMF constant as the loop's
# feed-forward wants it: Q15 of (bus / sqrt 3) x 256, per 65536th of an electrical turn per PWM period. Lesson 16
# has the board measure all three for itself; here they are written by the host.
KP, KI = 2335, 2277
KFF = round(FLUX * (2 * math.pi / 65536 / T_PWM) / (50.4 / math.sqrt(3)) * 32768 * 256)
LADDER = (20, 40, 60, 70, 76, 86)       # A
# Clamped where ONE winding carries the whole current: electrical angle 90 degrees. (At 0 degrees two windings carry
# 87 % each, and the trip, which watches each winding, lets 15 % more through. Nothing can count on stopping there.)
# The sensor's zero is set so that the FPGA's angle is 90 degrees where the rotor is clamped: 293 counts x 7 pairs.
OFFSET = 8192 - 293
THETA = 293 * 2 * math.pi / 8192
T_STEP = 8e-3
T_GO, T_BRAKE, T_END = 20e-3, 0.200, 0.260
T_LADDER = T_GO + T_STEP * len(LADDER) + 5e-3
BATT_MAX, REGEN_MAX, FW_MAX = 15.0, 8.0, 30     # A: lesson part 5
T_FEAT = T_END + 0.02


def start(s, theta=0.0, offset=0):
    for ch in (1, 2):
        s.motor(ch, R=R_MOTOR, L=L_MOTOR, flux=FLUX, pairs=PAIRS, J=J, B=B, theta=theta)
        s.write(1e-3, ch, 19, offset)
        s.write(1e-3, ch, 3, KP); s.write(1e-3, ch, 4, KI); s.write(1e-3, ch, 29, KFF)
        s.write(1e-3, ch, 1, 0); s.write(1e-3, ch, 5, 0); s.write(15e-3, ch, 0, 2); s.write(16e-3, ch, 0, 1)


def ladder():
    s = rig.Scenario(T_LADDER)
    s.setup.append("TRIP_FIXTURE")
    s.log_every = 257           # seven points a PWM period, and not in step with it: an average of them is a true average
    start(s, THETA, OFFSET)
    s.event(0, "locked1", 1); s.event(0, "locked2", 1)
    # Register 32 is the FPGA's own limit on winding current, 60 A unless told otherwise (2026-12-10). It is lifted
    # here, above the board's trip, so that the last step still reaches the trip: this run is about the hardware.
    for ch in (1, 2):
        s.write(2e-3, ch, 32, amps(120))
    for k, i in enumerate(LADDER):
        for ch in (1, 2):
            s.write(T_GO + T_STEP * k, ch, 1, amps(i))
    s.heartbeats(T_LADDER)
    return s.run("limits_ladder")


def speed(name, battery, supply_r):
    s = rig.Scenario(T_END)
    s.setup.extend(["PRECOOLED","ENVELOPE_FIXTURE"])
    s.rig(battery=battery, supply_r=supply_r)
    start(s)
    s.write(T_GO, 1, 1, amps(30)); s.write(T_GO, 2, 1, amps(60)); s.write(T_BRAKE, 2, 1, amps(-60))
    s.heartbeats(T_END)
    return s.run(name)


def features():
    """Channel 1: 60 A asked, battery draw limited to 15 A, and later braking with charge limited to 8 A.
    Channel 2: 30 A asked with up to 30 A of field weakening; runs on to its top speed."""
    s = rig.Scenario(T_FEAT)
    s.setup.extend(["PRECOOLED","ENVELOPE_FIXTURE"])
    s.setup.append("METER")
    start(s)
    s.event(T_END, "run", 0)       # then the stop line: both bridges off, channel 2 above the speed the battery holds by itself
    s.write(1e-3, 1, 30, amps(BATT_MAX)); s.write(1e-3, 1, 31, amps(REGEN_MAX))
    s.write(1e-3, 2, 6, FW_MAX << 8)
    s.write(T_GO, 1, 1, amps(60)); s.write(T_GO, 2, 1, amps(30)); s.write(T_BRAKE, 1, 1, amps(-60))
    s.heartbeats(T_FEAT)
    return s.run("limits_features")


I_MAX, I_BRAKE, FW_BIG = 60.0, 10.0, 60     # A: part 6. The first two are channel_core.v's (register 32 after reset; I_BRAKE)
T_STOP, T_FIN = T_END, T_END + 0.14


def stops():
    """Channel 1: 70 A asked and up to 60 A of field weakening: the two together must stay within 60 A.
    Channel 2: as in features(), 30 A and up to 30 A of field weakening, to its top speed; then the HOST asks for a stop."""
    s = rig.Scenario(T_FIN)
    s.setup.extend(["PRECOOLED","ENVELOPE_FIXTURE"])
    start(s)
    s.write(1e-3, 1, 6, FW_BIG << 8); s.write(1e-3, 2, 6, FW_MAX << 8)
    s.write(T_GO, 1, 1, amps(70)); s.write(T_GO, 2, 1, amps(30))
    s.write(T_STOP, 2, 0, 0)       # "run" taken away over CAN, with the motor above the speed the battery holds by itself
    s.heartbeats(T_FIN)
    return s.run("limits_stops")


# Part 7 (the audit of 2026-12-10). Channel 1 has NO MOTOR (1 kohm windings: no current can flow) and field weakening
# allowed: the voltage runs out at once, field weakening goes to its floor with the rotor still, and a stop must still
# switch the bridge off (finding 3). Channel 2's sensor counts BACKWARDS (sensor -1, register 20 = 1): the position and
# speed loops must still pull the right way (finding 5). Gains as lesson 14 works them out, for this rotor.
CPR, EVERY = 8192, 20 * T_PWM
RAD_PER_COUNT = 2 * math.pi / CPR
FW_NONE, I_NONE = 40, 15.0                  # A: channel 1's field weakening and torque current
G1_POS = round(J * (2 * math.pi * 40) ** 2 / KT * RAD_PER_COUNT / FS_I * 32768 * 16)
G2_POS = round(2 * 2 * math.pi * 40 * J / KT * (RAD_PER_COUNT / EVERY) / FS_I * 32768 * 16)
KP_SPD = J * 2 * math.pi * 50 / KT
G1_SPD = round(KP_SPD * (RAD_PER_COUNT / EVERY) / FS_I * 32768 * 16)
G2_SPD = round(KP_SPD * (RAD_PER_COUNT / EVERY) / FS_I * 32768 / 20 * 256)
MOVE_TO, SPEED_TARGET = 3072, 261           # counts; counts per update (200.2 rad/s)
T_AUD_STOP, T_AUD_SPEED, T_AUD = 0.060, 0.120, 0.260


def audit():
    s = rig.Scenario(T_AUD)
    s.setup.extend(["PRECOOLED","ENVELOPE_FIXTURE"])
    start(s)
    s.motor(1, R=1000.0, flux=0.)  # no magnets or torque from the numerical leakage path
    s.motor(2, sensor=-1)
    s.write(1e-3, 1, 6, FW_NONE << 8)
    s.write(1e-3, 2, 20, 1)
    s.write(T_GO, 1, 1, amps(I_NONE))
    for address, value in ((12, G1_POS), (13, G2_POS), (7, MOVE_TO), (6, 8), (1, amps(30))):
        s.write(T_GO, 2, address, value)
    s.write(T_AUD_STOP, 1, 0, 0)
    for address, value in ((12, G1_SPD), (13, G2_SPD), (7, SPEED_TARGET), (6, 4)):
        s.write(T_AUD_SPEED, 2, address, value)
    s.heartbeats(T_AUD)
    return s.run("limits_audit")


def mean(data, name, t0, t1):
    keep = (data["t"] >= t0) & (data["t"] < t1)
    return float(np.mean(data[name][keep]))


GAP = rig.timing_fraction(compensate=False)


def loaded_voltage_fraction():
    # Largest line demand at sector angle a is sqrt(3) Vphase cos(a).
    # Reserve a full physical gap on each rail for the two opposing
    # current signs, then cap by the controller's circular voltage limit.
    sector = (np.arange(3600) + .5) * math.pi / (6*3600)
    return np.minimum(1 - 2*DEAD, (1 - 2*GAP)/np.cos(sector)).mean()


def corner_by_hand(i, vbus, fraction=1-2*DEAD):
    """The speed (rad/s) at which holding i amps takes all the voltage there is: bus / sqrt 3, less the dead time."""
    v = vbus / math.sqrt(3) * fraction
    lo, hi = 0.0, 5000.0
    for _ in range(60):
        w = (lo + hi) / 2 * PAIRS
        if math.hypot(FLUX * w + R * i, w * L_MOTOR * i) < v: lo = (lo + hi) / 2
        else: hi = (lo + hi) / 2
    return lo


print("Lesson 15: how much the board can do")
print("1. Build and run the six component characterization cases")
print("ENVELOPE_FIXTURE removes speed intervention in the original ungoverned cases. Production ceiling tests follow separately.")
print("Burst cases assume the board has already cooled for 58 s. TRIP_FIXTURE cases inject a failed software clamp in a Verilator-only copy.")
rig.build(trip_fixture=True)
with ThreadPoolExecutor(rig.workers(6)) as pool:
    jobs = [pool.submit(ladder), pool.submit(speed, "limits_full", 50.4, 0.05), pool.submit(speed, "limits_low", 36.0, 0.10), pool.submit(features), pool.submit(stops),
            pool.submit(audit)]
    (lad, lad_sum, lad_ev), full, low, feat, stp, aud = [j.result() for j in jobs]
report(all(r[1]["acks"] == r[1]["frames"] for r in ((lad, lad_sum, lad_ev), full, low, feat)), "every CAN FD frame of the four runs was acknowledged")

print("2. Rotors clamped: the current, and so the torque, the board will hold")
held = 0
for k, i in enumerate(LADDER):
    t0 = T_GO + T_STEP * k
    trips = [(t, key) for t, key, v in lad_ev if key.endswith("_TRIP") and v == 1 and t0 <= t < t0 + T_STEP]
    if trips:
        report(i > I_TRIP, f"{i} A asked: the board's trip stopped both bridges, channel 1 {(min(t for t, key in trips if key.startswith('M1')) - t0) * 1e3:.2f} ms after the step"
               f" (its comparators are set for {I_TRIP:.0f} A). Peaks: {lad_sum['peak1']:.1f} and {lad_sum['peak2']:.1f} A")
        break
    iq = [mean(lad, f"iq_true{ch}", t0 + 4e-3, t0 + T_STEP) for ch in (1, 2)]
    power = mean(lad, "ibatt", t0 + 4e-3, t0 + T_STEP) * mean(lad, "vbus", t0 + 4e-3, t0 + T_STEP)
    ohmic = 2 * 1.5 * i * i * R
    # Two bridges, two diode intervals per period. Replace the FET
    # channel by the diode model for each phase during those intervals.
    currents = [i*math.sin(PAIRS*THETA + k*2*math.pi/3) for k in range(3)]
    diode = 2 * 2*GAP * sum(.7*abs(x) + (.0022-.0027)*x*x for x in currents)
    by_hand = ohmic + diode
    report(all(abs(x / i - 1) < 0.01 for x in iq) and abs(power / by_hand - 1) < 0.06,
           f"{i} A asked: {iq[0]:.2f} and {iq[1]:.2f} A (within 1 %), {KT * iq[0]:.2f} N m each. From the battery {power:.0f} W; "
           f"by hand {ohmic:.1f} W resistive + {diode:.1f} W diode correction = {by_hand:.1f} W (within 6 %)")
    held = i
report(held == 76, f"the largest current held was {held} A: {KT * held:.2f} N m from this motor. That is 95 % of the trip level; the PWM ripple and the loop's overshoot need the rest")
after = mean(lad, "iq_true1", lad["t"][-1] - 2e-3, lad["t"][-1])
report(abs(after) < 0.5 and lad_sum["shoot_through_clocks"] == 0, f"after the trip the current is {after:.2f} A, and at no time were both MOSFETs of a leg on")

for title, (data, summary, events), battery, supply_r in (("3. Full battery: 50.4 V, 0.05 ohm", full, 50.4, 0.05), ("4. Low battery: 36 V, 0.10 ohm", low, 36.0, 0.10)):
    print(title)
    trips = [key for t, key, v in events if key.endswith("_TRIP") and v == 1 and t > T_GO]
    stops = [key for t, key, v in events if key.endswith("GATES_OFF") and v == 1 and t > T_GO]
    report(not trips and not stops, "no trip and no fault in the whole run, braking included" if not trips and not stops else f"STOPPED: {trips + stops}")
    # where the voltage runs out
    for ch, i in ((1, 30), (2, 60)):
        iq = data[f"iq_true{ch}"]
        smooth = np.convolve(iq, np.ones(20) / 20, mode="same")
        late = np.nonzero((data["t"] > T_GO + 5e-3) & (data["t"] < T_BRAKE) & (smooth < 0.95 * i))[0]
        if not len(late):
            report(False, f"channel {ch}, {i} A: the current never fell away"); continue
        k = int(late[0]); t = float(data["t"][k])
        # With an even 20-point kernel, numpy "same" at k averages
        # samples k-10 through k+9. Compare the same motor state.
        window = slice(k-10, k+10)
        assert np.isclose(smooth[k], np.mean(iq[window]))
        w, vbus = (float(np.mean(data[key][window])) for key in (f"omega{ch}", "vbus"))
        linear = corner_by_hand(0.95 * i, vbus)
        hand = corner_by_hand(0.95 * i, vbus, loaded_voltage_fraction())
        report(abs(w / hand - 1) < 0.05,
               f"channel {ch}, {i} A ({KT * i:.2f} N m): held up to {w:.0f} rad/s ({w * 30 / math.pi:.0f} rpm), where the bus is {vbus:.1f} V. "
               f"Linear ceiling {linear:.0f} rad/s, loaded estimate at {loaded_voltage_fraction():.3f} bus / sqrt 3: {hand:.0f} rad/s (within 5 %). Power at the shaft there: {KT * 0.95 * i * w:.0f} W")
        if ch == 2:
            t0 = t - 3e-3
            got = mean(data, "ibatt", t0, t0 + 2e-3) * mean(data, "vbus", t0, t0 + 2e-3)
            hand_p = sum(KT * mean(data, f"iq_true{c}", t0, t0 + 2e-3) * mean(data, f"omega{c}", t0, t0 + 2e-3)
                         + 1.5 * mean(data, f"iq_true{c}", t0, t0 + 2e-3) ** 2 * R for c in (1, 2))
            report(abs(got / hand_p - 1) < 0.05,
                   f"just before that the board takes {mean(data, 'ibatt', t0, t0 + 2e-3):.1f} A at {mean(data, 'vbus', t0, t0 + 2e-3):.1f} V = {got:.0f} W. "
                   f"By hand, torque x speed + 1.5 x I2 x R for the two channels: {hand_p:.0f} W (within 5 %). The battery's own {battery} V has sagged by {battery - mean(data, 'vbus', t0, t0 + 2e-3):.1f} V")
    # top speed
    w = mean(data, "omega1", T_BRAKE - 4e-3, T_BRAKE)
    iq = mean(data, "iq_true1", T_BRAKE - 4e-3, T_BRAKE)
    vbus = mean(data, "vbus", T_BRAKE - 4e-3, T_BRAKE)
    hand = corner_by_hand(iq, vbus)
    report(abs(w / hand - 1) < 0.05, f"top speed, channel 1 just before the braking: {w:.0f} rad/s ({w * 30 / math.pi:.0f} rpm), still creeping up, with {iq:.1f} A flowing. By hand for that current: {hand:.0f} rad/s (within 5 %)")
    # braking
    t0 = T_BRAKE + 4e-3
    iq, ib, vb = mean(data, "iq_true2", t0, t0 + 6e-3), mean(data, "ibatt", t0, t0 + 6e-3), mean(data, "vbus", t0, t0 + 6e-3)
    vmax = float(np.max(data["vbus"][data["t"] > T_BRAKE]))
    report(abs(iq / -60 - 1) < 0.06 and ib < 0 and vmax < V_OV - 2,
           f"braking from there at 60 A: {iq:.1f} A (within 6 %), and {-ib:.1f} A flows back INTO the battery. The bus rises to {vmax:.1f} V at most; "
           f"the over-voltage trip is at {V_OV:.1f} V. Largest phase current in the run: {max(summary['peak1'], summary['peak2']):.1f} A")
    hand_v = battery - ib * supply_r
    report(abs(vb - hand_v) < 0.5, f"by hand the bus while braking is the battery's {battery} V plus {-ib:.1f} A x {supply_r} ohm = {hand_v:.1f} V; the simulation {vb:.1f} V (within 0.5 V)")

# the picture: torque against speed, as run and by hand
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
for ax, (data, summary, events), battery, name in ((axes[0], full, 50.4, "full battery: 50.4 V, 0.05 ohm"), (axes[1], low, 36.0, "low battery: 36 V, 0.10 ohm")):
    keep = (data["t"] > T_GO + 2e-3) & (data["t"] < T_BRAKE)
    for ch, i, colour in ((1, 30, "tab:blue"), (2, 60, "tab:red")):
        smooth = np.convolve(data[f"iq_true{ch}"], np.ones(20) / 20, mode="same")
        ax.plot(data[f"omega{ch}"][keep] * 30 / math.pi, KT * smooth[keep], color=colour, label=f"channel {ch}, {i} A asked (simulation)")
    speeds = np.linspace(0, 1500, 300)
    limit = []
    for w in speeds:            # by hand: the largest current the voltage left over can push, with the bus as the battery less what one channel draws
        lo, hi = 0.0, 76.0
        for _ in range(40):
            i = (lo + hi) / 2
            vbus = battery - (KT * i * w + 1.5 * i * i * R) / battery * (0.05 if battery > 40 else 0.10)
            if math.hypot(FLUX * w * PAIRS + R * i, w * PAIRS * L_MOTOR * i) < vbus / math.sqrt(3) * (1 - 2 * DEAD): lo = i
            else: hi = i
        limit.append(KT * lo)
    ax.plot(speeds * 30 / math.pi, limit, "k--", linewidth=1, label="by hand: one channel alone, up to the 76 A held")
    ax.set_title(name); ax.set_xlabel("speed, rpm"); ax.grid(alpha=0.3)
axes[0].set_ylabel("torque, N m (D5065, 0.0306 N m/A)"); axes[0].legend(fontsize=8)
fig.tight_layout(); fig.savefig(HERE / "limits.png", dpi=110)

print("5. The battery limits and field weakening (full battery)")
data, summary, events = feat
trips = [key for t, key, v in events if (key.endswith("_TRIP") and v == 1 or key.endswith("GATES_OFF") and v == 1) and T_GO < t < T_END]
report(not trips, "no trip and no fault" if not trips else f"STOPPED: {trips}")
# A pack meter alone cannot separate the channels. The previous estimate
# subtracted M2 torque and winding power but omitted its diode loss and
# link energy. Cross-check the two direct bridge meters by charge balance.
def bridge(t0):
    t=data["t"]
    samples=np.flatnonzero((t>=t0)&(t<t0+.004))
    start,end=samples[0]-1,samples[-1]
    elapsed=t[end]-t[start]
    assert start>=0 and np.allclose(np.diff(t[start:end+1]),elapsed/len(samples))
    delta=(data["link_charge"][end]-data["link_charge"][start])/elapsed
    ib,i1,i2=[np.mean(data[k][samples]) for k in ("ibatt","dc1","dc2")]
    error=ib-i1-i2-delta
    # Small bus voltage dividers draw a few mA. No dump or TVS current here.
    report(abs(error)<.01 and not np.any(data["itvs"][samples]),
           f"pack {ib:.4f} A = M1 {i1:.4f} + M2 {i2:.4f} + capacitor {delta:.4f} + residual {error:.4f} A (under 10 mA)")
    return i1


for t0 in (0.06, 0.12):            # (by 0.18 s channel 1 is at the speed where the voltage runs out, and draws less by itself)
    vb = mean(data, "vbus", t0, t0 + 4e-3)
    ch1 = bridge(t0)
    report(0.85 * BATT_MAX < ch1 < 1.10 * BATT_MAX,
           f"at {t0 * 1e3:.0f} ms channel 1 draws {ch1:.3f} A from the DC link (limit {BATT_MAX:.0f} A; within -15 % and +10 %: the FPGA's figure leaves out switching losses), "
           f"with {mean(data, 'iq_true1', t0, t0 + 4e-3):.1f} A in the motor at {mean(data, 'omega1', t0, t0 + 4e-3):.0f} rad/s. By hand, {BATT_MAX:.0f} A x {vb:.1f} V / speed / Kt = "
           f"{BATT_MAX * vb / max(mean(data, 'omega1', t0, t0 + 4e-3), 1) / KT:.1f} A, less what heats the windings")
t0 = T_BRAKE + 10e-3
vb = mean(data, "vbus", t0, t0 + 4e-3)
ch1 = bridge(t0)
report(-1.15 * REGEN_MAX < ch1 < -0.8 * REGEN_MAX, f"braking, channel 1 returns {-ch1:.3f} A to the DC link (limit {REGEN_MAX:.0f} A, within -20 % and +15 %), "
       f"braking with {mean(data, 'iq_true1', t0, t0 + 4e-3):.1f} A of the 60 asked")
w2 = mean(data, "omega2", T_END - 4e-3, T_END)
id2 = mean(data, "id_true2", T_END - 4e-3, T_END)
iq2 = mean(data, "iq_true2", T_END - 4e-3, T_END)
vbus = mean(data, "vbus", T_END - 4e-3, T_END)
keep = (data["t"] > T_END - 4e-3) & (data["t"] < T_END)
vd2, vq2 = np.abs(data["vd2"][keep]), np.abs(data["vq2"][keep])
big, small = np.maximum(vd2, vq2), np.minimum(vd2, vq2)
estimate = float(np.mean(big + small / 4 + small / 8))     # as channel_core.v works it out
size = float(np.mean(np.hypot(data["vd2"][keep], data["vq2"][keep])))
# Either it holds the voltage at its target, or it has used all the current it is allowed and the voltage stays above
# (changed 2026-12-09 evening: with the amps scale corrected the 30 A really is reached, and the first form of this
# check, "holds at target", assumed it never would be).
held = abs(estimate / 28672 - 1) < 0.03
at_limit = -1.05 * FW_MAX < id2 < -0.90 * FW_MAX and estimate > 28672
report((held or at_limit) and -1.05 * FW_MAX < id2 < 0,
       f"field weakening: the FPGA's estimate of the voltage is {estimate:.0f} against its target 28672 (87.5 %), "
       + ("held there (within 3 %)" if held else "above it because all the current allowed is in use" if at_limit else "NEITHER held nor at the limit")
       + f"; {-id2:.1f} A against the magnets (most allowed {FW_MAX}, within -10 % and +5 %). The true size of the voltage: {size:.0f}")
v = size / 32768 * vbus / math.sqrt(3) * (1 - 2 * DEAD)
lo, hi = 0.0, 5000.0
for _ in range(60):
    w = (lo + hi) / 2 * PAIRS
    if math.hypot(R * id2 - w * L_MOTOR * iq2, R * iq2 + w * (FLUX + L_MOTOR * id2)) < v: lo = (lo + hi) / 2
    else: hi = (lo + hi) / 2
no_fw = corner_by_hand(iq2, vbus)
report(abs(w2 / lo - 1) < 0.05,
       f"channel 2 with field weakening reaches {w2:.0f} rad/s ({w2 * 30 / math.pi:.0f} rpm), {100 * (w2 / no_fw - 1):.0f} % above the {no_fw:.0f} rad/s it could reach without. "
       f"By hand, with {iq2:.1f} A and {id2:.1f} A and the voltage the loop applied ({size / 32768 * 100:.0f} % of bus / sqrt 3): {lo:.0f} rad/s (within 5 %)")
# then both bridges are stopped with channel 2 turning above the speed its back-EMF matches the battery
after = data["t"] > T_END + 0.5e-3
peak = float(np.max(np.abs(np.stack([data[f"i{p}2"][after] for p in "abc"]))))
e_peak = FLUX * w2 * PAIRS
v1 = 2 / math.pi * vbus
z = math.hypot(R, w2 * PAIRS * L_MOTOR)
hand = max(0.0, (e_peak - v1) / z)
report(peak < max(3 * hand, 10), f"stopped there by the stop line: the motor's own voltage, {e_peak:.1f} V peak a winding, is above the {v1:.1f} V the bus can oppose through the MOSFETs' diodes "
       f"(2 / pi x bus), so current flows unasked: at most {peak:.1f} A. By hand, ({e_peak:.1f} - {v1:.1f}) V / {z * 1e3:.0f} mohm = {hand:.1f} A (allowed 3 times that, or 10 A: a rough figure). "
       f"Each further 1 % of speed adds about {0.01 * e_peak / z:.1f} A")

print("6. Torque and field weakening together, and a stop asked for above the speed the battery holds (2026-12-10)")
data, summary, events = stp
trips = [key for t, key, v in events if (key.endswith("_TRIP") and v == 1 or key.endswith("GATES_OFF") and v == 1) and T_GO < t < T_FIN
         and not (key == "M2_GATES_OFF" and t > T_STOP)]          # channel 2's bridge going off after the stop is what was asked
report(not trips, "no trip and no fault" if not trips else f"STOPPED: {trips}")
# channel 1: the winding's whole current, averaged over 1 ms so the PWM's ripple is out of it
box = np.ones(20) / 20
whole = np.hypot(np.convolve(data["id_true1"], box, mode="same"), np.convolve(data["iq_true1"], box, mode="same"))
run1 = (data["t"] > T_GO + 5e-3) & (data["t"] < T_FIN - 2e-3)
id1, iq1 = mean(data, "id_true1", T_FIN - 6e-3, T_FIN - 2e-3), mean(data, "iq_true1", T_FIN - 6e-3, T_FIN - 2e-3)
ref1 = mean(data, "iq_ref1", T_FIN - 6e-3, T_FIN - 2e-3) * FS_I / 32768
a = min(FW_BIG * 198, amps(I_MAX) - 1024) / (32768 / FS_I)      # what the FPGA asks for along the magnets: its amps scale is x 198, a true amp is 198.6
lim_hand = max(0.0, I_MAX - 0.4375 * a if I_MAX - 0.4375 * a >= a else (I_MAX - a) * 2.25)     # channel_core.v's rule, by hand
report(float(whole[run1].max()) < 1.05 * I_MAX and a > 0.5 * FW_BIG,
       f"channel 1, 70 A asked and up to {FW_BIG} A of field weakening: the winding's whole current was never above {float(whole[run1].max()):.1f} A "
       f"(limit {I_MAX:.0f} A, within +5 %). At the end {-id1:.1f} A against the magnets and {iq1:.1f} A of torque: {math.hypot(id1, iq1):.1f} A. "
       f"Unlimited, 70 A with {-id1:.1f} A would be {math.hypot(70, id1):.1f} A")
report(abs(ref1 / lim_hand - 1) < 0.03, f"the torque current the FPGA then allows is {ref1:.1f} A; by hand from its rule with the {a:.1f} A it asks for along the magnets, {lim_hand:.1f} A (within 3 %)")
# channel 2: the stop
w_top = mean(data, "omega2", T_STOP - 4e-3, T_STOP)
vbus = mean(data, "vbus", T_STOP - 4e-3, T_STOP)
on = data["en2"] > 0.5
off_at = float(data["t"][(data["t"] > T_STOP) & ~on][0]) if np.any((data["t"] > T_STOP) & ~on) else float("nan")
report(off_at == off_at, f"channel 2 at {w_top:.0f} rad/s ({w_top * 30 / math.pi:.0f} rpm) when the host takes 'run' away: the bridge "
       + (f"stays on for {(off_at - T_STOP) * 1e3:.1f} ms more" if off_at == off_at else "NEVER SWITCHED OFF in the time run"))
if off_at == off_at:
    braking = (data["t"] > T_STOP + 3e-3) & (data["t"] < off_at - 4e-3)
    iqb = float(np.mean(data["iq_true2"][braking])) if braking.any() else float("nan")
    w_off = mean(data, "omega2", off_at - 1e-3, off_at)
    corner = corner_by_hand(0.0, mean(data, "vbus", off_at - 2e-3, off_at))
    report(abs(iqb / -I_BRAKE - 1) < 0.10, f"meanwhile it brakes with {iqb:.1f} A ({-I_BRAKE:.0f} A intended, within 10 %), field weakening still at work")
    # by hand: J dw/dt = -Kt I - B w, from the top speed to the speed it let go at
    t_hand = J / B * math.log((KT * I_BRAKE + B * w_top) / (KT * I_BRAKE + B * w_off))
    report(abs((off_at - T_STOP) / t_hand - 1) < 0.25, f"it lets go at {w_off:.0f} rad/s. By hand the braking from {w_top:.0f} to {w_off:.0f} rad/s takes J / B x ln(...) = {t_hand * 1e3:.1f} ms "
           f"(within 25 %: the current's ramps at each end are not in the hand figure)")
    report(w_off < 1.03 * corner, f"that is {'below' if w_off < corner else 'at'} the {corner:.0f} rad/s at which this motor's own voltage is all the bridge can make with no current (within +3 %)")
    after = data["t"] > off_at + 0.5e-3
    peak = float(np.max(np.abs(np.stack([data[f"i{p}2"][after] for p in "abc"]))))
    e_peak, v1 = FLUX * w_off * PAIRS, 2 / math.pi * vbus
    report(peak < 1.0 and e_peak < v1, f"after the bridge is off: at most {peak:.2f} A in any winding (under 1 A). By hand none: the motor's {e_peak:.1f} V peak is below the "
           f"{v1:.1f} V the bus opposes through the diodes. (Part 5's stop by the stop line, at full speed: several amps unasked)")

print("7. Two faults found by the audit of 2026-12-10: a stop with no motor connected, and a sensor that counts backwards")
data, summary, events = aud
report(summary["acks"] == summary["frames"], "every CAN FD frame of the run was acknowledged")
# 7a. Channel 1, no motor: by hand the field-weakening sum sits at its floor, -40 A x 198 = -7,920, with the rotor
# still. The stop's ramp takes that to zero at 60 a period (safety.v's RAMP_STEP): 132 periods, plus about two for the
# frame to arrive and the state to be seen: 134 (the FPGA's own test, F3a, gives the same). Before the fix the
# bridge never switched off: "fast" (field weakening at work) held the brake-first stop for ever.
running = mean(data, "state1", T_AUD_STOP - 2e-3, T_AUD_STOP)
moved = float(np.max(np.abs(data["omega1"])))
off = (data["t"] > T_AUD_STOP) & (data["en1"] < 0.5)
n_off = (float(data["t"][off][0]) - T_AUD_STOP) / T_PWM if off.any() else float("nan")
hand = FW_NONE * 198 / 60 + 2
report(running == 1 and moved < 0.1 and abs(n_off - hand) <= 6,
       f"channel 1, no motor, {I_NONE:.0f} A and up to {FW_NONE} A of field weakening asked, in RUN until the stop (state {running:.0f}), rotor still (at most {moved:.3f} rad/s): "
       + (f"the bridge switched off {n_off:.0f} PWM periods after the host's stop" if n_off == n_off else "the bridge NEVER switched off")
       + f". By hand {FW_NONE} x 198 / 60 + 2 = {hand:.0f} (within 6 periods)")
# 7b. Channel 2, sensor backwards, register 20 = 1. Position mode to 3,072 counts: by hand the rotor ends 3,072 / 8,192
# of a turn FORWARDS (the way the windings turn it), 2.356 rad. Then speed mode at 261 counts an update: by hand
# 261 x 2 pi / 8,192 / 1 ms = 200.2 rad/s, forwards. Before the fix both loops pushed the wrong way and ran away.
want_th = MOVE_TO * RAD_PER_COUNT
th = mean(data, "theta2", T_AUD_SPEED - 10e-3, T_AUD_SPEED)
w_still = mean(data, "omega2", T_AUD_SPEED - 10e-3, T_AUD_SPEED)
report(abs(th / want_th - 1) < 0.01 and abs(w_still) < 1.0,
       f"channel 2, sensor counting backwards, position mode to {MOVE_TO} counts: the rotor is at {th:.4f} rad, moving {w_still:+.2f} rad/s. By hand {want_th:.4f} rad forwards (within 1 %), still (within 1 rad/s)")
want_w = SPEED_TARGET * RAD_PER_COUNT / EVERY
w = mean(data, "omega2", T_AUD - 30e-3, T_AUD)
report(abs(w / want_w - 1) < 0.02, f"then speed mode at {SPEED_TARGET} counts an update: {w:.1f} rad/s. By hand {SPEED_TARGET} x 2 pi / {CPR} / {EVERY * 1e3:.0f} ms = {want_w:.1f} rad/s forwards (within 2 %)")
trips = [key for t, key, v in events if (key.endswith("_TRIP") and v == 1 or key.endswith("GATES_OFF") and v == 1) and T_GO < t < T_AUD
         and not (key == "M1_GATES_OFF" and t > T_AUD_STOP)]
report(not trips, "no trip and no fault on either channel (channel 1's bridge going off after its stop is what was asked)" if not trips else f"STOPPED: {trips}")

print("8. Production ceilings with the cold-start 30 A cap and both axes turning")
import governor
governor.run(report)
print("Open: thermal and battery qualification, saliency, other motors and externally driven loads.")
sys.exit(0 if ok else 1)
