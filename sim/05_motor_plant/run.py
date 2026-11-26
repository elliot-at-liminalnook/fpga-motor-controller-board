#!/usr/bin/env python3
"""Run lesson 05 and compare the simulation against hand calculations.

motor.py is the motor (the "plant"). This script puts our prototype
board's measurement chain and a current controller around it and checks
the result four ways:

  1. Rotor locked, no controller: a voltage step. Tests the plant alone.
  2. Rotor locked, controller on: a 30 A step. Tests the loop.
  3. Rotor free, controller on: the motor runs up to its top speed.
  4. Check 2 again with the slow setting of the current filter.

Before those, check 0 tests the conversions and the two ways of getting
the motor's flux linkage. See README.md for the reasoning behind each
hand value.
"""
import math
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from motor import D5065, Motor, abc_to_dq, dq_to_abc, flux_from_speed_constant, flux_from_torque_constant

HERE = pathlib.Path(__file__).parent

# ---- The motor. Figures from docs/system-map.md, held in motor.py.
KV = D5065["speed_constant_rpm_per_v"]
KT = D5065["torque_constant_nm_per_a"]
POLE_PAIRS = D5065["pole_pairs"]
R = D5065["resistance_ohm"]
L = D5065["inductance_h"]
FLUX = flux_from_torque_constant(KT, POLE_PAIRS)  # the model uses this one
FLUX_FROM_KV = flux_from_speed_constant(KV, POLE_PAIRS)  # used only to cross-check
INERTIA = 1e-4  # kg m^2. AN ASSUMPTION: not in our records. No checked result depends on it.

# ---- The board. From board/channel/circuit.py and board/datasheet-log.md.
VBUS = 50.4  # full battery, volts
R_SHUNT = 0.5e-3  # ohms
GAIN = 20.0  # amplifier gain, one of the driver's settings
VREF = 3.3  # converter full scale, volts
V_CENTRE = VREF / 2  # amplifier output at zero current. Working assumption.
ADC_CODES = 4096  # 12 bits
R_FILTER = 1e3
TAU_FAST = R_FILTER * 1e-9  # 1 us
TAU_SLOW = R_FILTER * (1e-9 + 15e-9)  # 16 us
I_CONTINUOUS, I_PEAK = 30.0, 60.0  # amps, phase amplitude

# ---- The controller. Choices made here, not properties of anything.
F_SW = 20e3  # switching frequency, Hz. A PLACEHOLDER.
TS = 1 / F_SW  # the controller runs once per switching period
BANDWIDTH = 2 * math.pi * F_SW / 20  # rad/s. See README.md, "The bandwidth".
KP = L * BANDWIDTH  # volts per amp. The pole-cancelling rule.
KI = R * BANDWIDTH  # volts per amp per second
V_MAX = VBUS / math.sqrt(3)  # largest phase voltage amplitude. See README.md, "The voltage limit".
DELAY_PERIODS = 1  # a voltage worked out from one sample is applied one period later

# ---- The simulation.
DT = 1e-6  # plant step, seconds
LOCK_ANGLE = 0.1  # mechanical radians. Not a special angle, so all three phases carry current.
SHARE = 1 - math.exp(-1)  # 0.632: how far an exponential gets in one time constant

# ---- Tolerances.
TOL_PLANT = 0.001  # 0.1 %: the plant alone against its own equations
TOL_FLUX = 0.03  # 3 %: two published figures, each called approximate by ODrive
TOL_RISE = 0.05  # 5 %: against the hand figure with the loop's delay counted. See README.md.
TOL_SPEED = 0.02  # 2 %: the voltage is held still while the rotor turns. See README.md.
ADC_STEP_AMPS = VREF / ADC_CODES / (GAIN * R_SHUNT)  # one converter step, in amps


class MeasurementChain:
    """Three phase currents in, three readings in amps out, as the board would give them.

    shunt -> amplifier -> offset -> RC filter -> 12-bit converter -> amps
    """

    def __init__(self, tau, dt):
        self.keep = math.exp(-dt / tau)
        self.ramp = tau / dt * (1 - self.keep)
        self.v_in = [V_CENTRE] * 3  # amplifier outputs at the last step
        self.v_out = [V_CENTRE] * 3  # filter outputs

    def advance(self, currents):
        """Move the three filters on by one plant step.

        Exact if the input moves in a straight line during the step,
        which over 1 us it very nearly does.
        """
        for n, i in enumerate(currents):
            new = V_CENTRE + GAIN * R_SHUNT * i
            old = self.v_in[n]
            self.v_out[n] = new + (self.v_out[n] - old) * self.keep - (new - old) * self.ramp
            self.v_in[n] = new

    def read(self):
        """What the converter reports now, turned back into amps."""
        amps = []
        for v in self.v_out:
            code = min(max(round(v / VREF * ADC_CODES), 0), ADC_CODES - 1)
            amps.append((code - ADC_CODES // 2) * ADC_STEP_AMPS)
        return amps


class CurrentController:
    """Proportional-integral (PI) control of the d and q currents.

    Proportional: voltage in proportion to the error (wanted current
    minus measured current). Integral: voltage that keeps growing while
    any error remains, which is what removes the last of it.
    """

    def __init__(self, kp, ki, ts, v_max):
        self.kp, self.ki_ts, self.v_max = kp, ki * ts, v_max
        self.sum_d = self.sum_q = 0.0

    def _axis(self, error, total, limit):
        total += self.ki_ts * error
        wanted = self.kp * error + total
        given = min(max(wanted, -limit), limit)
        # Anti-windup: if the voltage hit the limit, take the excess back
        # out of the running total so it does not keep growing.
        return given, total + (given - wanted)

    def update(self, ref_d, ref_q, meas_d, meas_q):
        # d is served first, q gets what is left of the limit.
        v_d, self.sum_d = self._axis(ref_d - meas_d, self.sum_d, self.v_max)
        v_q, self.sum_q = self._axis(ref_q - meas_q, self.sum_q, math.sqrt(self.v_max**2 - v_d**2))
        return v_d, v_q


def new_motor(locked, inertia=INERTIA):
    m = Motor(R, L, FLUX, POLE_PAIRS, inertia, locked=locked)
    m.angle = LOCK_ANGLE
    return m


def closed_loop(motor, tau_filter, i_q_ref, duration, bandwidth=BANDWIDTH):
    """Run the current loop around the motor. Returns traces as arrays.

    Each switching period: read the converter and the rotor angle, work
    out a voltage, and hand it to the inverter, which applies it during
    the following period. The inverter is ideal: it puts exactly the
    asked-for average voltage on each phase and holds it for the period.
    """
    chain = MeasurementChain(tau_filter, DT)
    ctrl = CurrentController(L * bandwidth, R * bandwidth, TS, V_MAX)
    n_sub = round(TS / DT)
    pending = [(0.0, 0.0, 0.0)] * DELAY_PERIODS  # voltages waiting to be applied
    t, i_d, i_q, speed = [], [], [], []
    ts, meas_d, meas_q, v_size = [], [], [], []
    for k in range(round(duration / TS)):
        # Sample. The rotor angle is read without error.
        angle = motor.electrical_angle
        m_d, m_q = abc_to_dq(*chain.read(), angle)
        v_d, v_q = ctrl.update(0.0, i_q_ref, m_d, m_q)
        # The voltage is aimed with the angle just read. By the time it
        # is applied the rotor has turned further: see README.md.
        pending.append(dq_to_abc(v_d, v_q, angle))
        v_abc = pending.pop(0)
        ts.append(k * TS)
        meas_d.append(m_d)
        meas_q.append(m_q)
        v_size.append(math.hypot(v_d, v_q))
        # Apply, and let the motor and the filters move.
        for n in range(n_sub):
            t.append(k * TS + n * DT)
            i_d.append(motor.i_d)
            i_q.append(motor.i_q)
            speed.append(motor.speed)
            motor.step_abc(*v_abc, DT)
            chain.advance(motor.phase_currents())
    names = ("t", "i_d", "i_q", "speed", "ts", "meas_d", "meas_q", "v_size")
    return {k: np.array(v) for k, v in zip(names, (t, i_d, i_q, speed, ts, meas_d, meas_q, v_size))}


def time_to_reach(t, y, level):
    """First time y crosses level, on a straight line between the two samples either side."""
    i = int(np.argmax(y >= level))
    return float(np.interp(level, y[i - 1 : i + 1], t[i - 1 : i + 1]))


ok = True


def check(name, sim, hand, tolerance, labels=("sim", "hand")):
    """Print one PASS/FAIL line. tolerance is a fraction of the hand value."""
    global ok
    err = abs(sim - hand) / abs(hand)
    passed = err < tolerance
    ok &= passed
    allowed = f"{tolerance:.1%}" if tolerance >= 0.001 else f"{tolerance * 100:.0e} %"
    print(f"  {'PASS' if passed else 'FAIL'}  {name:34s} {labels[0]} {sim:9.4f}  {labels[1]} {hand:9.4f}  diff {err:6.2%}  (allowed {allowed})")


def check_amps(name, sim, hand, allowed):
    """Print one PASS/FAIL line. allowed is in amps."""
    global ok
    err = abs(sim - hand)
    passed = err < allowed
    ok &= passed
    print(f"  {'PASS' if passed else 'FAIL'}  {name:34s} sim {sim:9.4f}  hand {hand:9.4f}  diff {err:6.4f} A  (allowed {allowed:.4f} A)")


# ------------------------------------------------------------------ check 0
print("0. The conversions, and the flux linkage two ways")
worst = 0.0
for angle in np.linspace(0, 2 * math.pi, 13):
    # Three sine waves of 30 A amplitude, 120 degrees apart, lined up with q.
    waves = [-I_CONTINUOUS * math.sin(angle - shift) for shift in (0, 2 * math.pi / 3, -2 * math.pi / 3)]
    d, q = abc_to_dq(*waves, angle)
    back = dq_to_abc(d, q, angle)
    worst = max(worst, abs(d), abs(q - I_CONTINUOUS), *(abs(a - b) for a, b in zip(waves, back)))
# worst is the largest error found at any angle, in d, in q, or on the way
# back to three phases. It is added to 30 A so it prints as a current.
check("30 A sine waves -> i_q (A)", I_CONTINUOUS + worst, I_CONTINUOUS, 1e-9)
check("flux linkage (mWb)", FLUX * 1e3, FLUX_FROM_KV * 1e3, TOL_FLUX, labels=("from Kt", "from KV"))

# ------------------------------------------------------------------ check 1
print("1. Rotor locked, no controller: a step of q-axis voltage")
V_STEP = R * I_CONTINUOUS  # 1.17 V, chosen so the current ends at 30 A
TAU_E = L / R
motor = new_motor(locked=True)
ol_t, ol_i = [0.0], [0.0]
for n in range(round(12 * TAU_E / DT)):
    motor.step_dq(0.0, V_STEP, DT)
    ol_t.append((n + 1) * DT)
    ol_i.append(motor.i_q)
ol_t, ol_i = np.array(ol_t), np.array(ol_i)
check("final current (A)", ol_i[-1], V_STEP / R, TOL_PLANT)
check("time to reach 63 % (us)", time_to_reach(ol_t, ol_i, SHARE * V_STEP / R) * 1e6, TAU_E * 1e6, TOL_PLANT)

# ------------------------------------------------------------------ check 2
print(f"2. Rotor locked, current loop closed through the measurement chain: a step to {I_CONTINUOUS:.0f} A")
T_LOCKED = 5e-3
fast = closed_loop(new_motor(locked=True), TAU_FAST, I_CONTINUOUS, T_LOCKED)
settled = fast["t"] >= T_LOCKED - 2e-3
i_steady = fast["i_q"][settled].mean()
t63_fast = time_to_reach(fast["t"], fast["i_q"], SHARE * I_CONTINUOUS)
over_fast = fast["i_q"].max() / I_CONTINUOUS - 1
check_amps("steady current (A)", i_steady, I_CONTINUOUS, ADC_STEP_AMPS)
# Hand: one period of delay, then 63.2 % of the way at the starting rate.
# (Was checked against 1/bandwidth, 159.2 us, with 10 % allowed and an 8.7 % gap.)
T63_HAND = DELAY_PERIODS * TS + SHARE / BANDWIDTH
check("time to reach 63 % (us)", t63_fast * 1e6, T63_HAND * 1e6, TOL_RISE)
print(f"        with no delay it would be 1/bandwidth = {1 / BANDWIDTH * 1e6:.1f} us (for information)")
probe = new_motor(locked=True)
probe.i_q = i_steady  # ask the model for its torque at the steady current
check("torque (N m)", probe.torque, KT * I_CONTINUOUS, ADC_STEP_AMPS / I_CONTINUOUS)
print(f"        gains: Kp = {KP:.4f} V/A, Ki = {KI:.1f} V/(A s).  1/bandwidth = {1 / BANDWIDTH * 1e6:.1f} us")
print(f"        one converter step: {ADC_STEP_AMPS * 1e3:.1f} mA.  Full scale: +/-{V_CENTRE / (GAIN * R_SHUNT):.0f} A")
print(f"        with the delay counted by hand: {(DELAY_PERIODS * TS + SHARE / BANDWIDTH) * 1e6:.1f} us")
print(f"        overshoot: {over_fast:.1%}.  Largest voltage asked for: {fast['v_size'].max():.2f} V of {V_MAX:.2f} V")

# ------------------------------------------------------------------ check 3
print(f"3. Rotor free, same {I_CONTINUOUS:.0f} A: run up until the battery runs out of voltage")
W_TOP = V_MAX / (POLE_PAIRS * FLUX)  # mechanical rad/s where back-EMF = V_MAX
RPM = 60 / (2 * math.pi)


def run_up(inertia):
    # Both times scale with the inertia, so the run always ends at the same point on the curve.
    t_ramp = inertia * W_TOP / (KT * I_CONTINUOUS)  # time to top speed at full torque
    t_tail = inertia * R / (1.5 * POLE_PAIRS**2 * FLUX**2)  # time constant of the final approach
    run = closed_loop(new_motor(locked=False, inertia=inertia), TAU_FAST, I_CONTINUOUS, t_ramp + 12 * t_tail)
    return run, run["speed"][run["t"] >= run["t"][-1] - t_tail].mean()


free, w_sim = run_up(INERTIA)
_, w_sim_half = run_up(INERTIA / 2)
check("top speed (rpm)", w_sim * RPM, W_TOP * RPM, TOL_SPEED)
check("top speed, inertia halved (rpm)", w_sim_half * RPM, W_TOP * RPM, TOL_SPEED)
print(f"        270 RPM/V x {VBUS} V = {KV * VBUS:.0f} rpm, {KV * VBUS / (W_TOP * RPM) - 1:+.1%} from the hand value")
print(f"        at top speed: {W_TOP * POLE_PAIRS / (2 * math.pi):.0f} electrical cycles per second, {F_SW / (W_TOP * POLE_PAIRS / (2 * math.pi)):.1f} switching periods per cycle")
end, end_s = free["t"] >= free["t"][-1] - 2e-3, free["ts"] >= free["ts"][-1] - 2e-3  # the last 2 ms
turn = w_sim * POLE_PAIRS * TS  # electrical angle the rotor turns through in one period, radians
print(f"        the rotor turns {math.degrees(turn):.1f} degrees per period while the voltage is held: it sees sin(x)/x = {math.sin(turn / 2) / (turn / 2):.3f} of it")
print(f"        d current at top speed: average {free['i_d'][end].mean():+.2f} A, swinging {free['i_d'][end].min():+.2f} to {free['i_d'][end].max():+.2f} A; the controller's samples average {round(free['meas_d'][end_s].mean(), 2) + 0.0:.2f} A")
print(f"        that d current changes the field the windings see by L x i_d / flux = {L * free['i_d'][end].mean() / FLUX:+.1%}")
print("        these two DO depend on the assumed inertia:")
t_95 = time_to_reach(free["t"], free["speed"], 0.95 * w_sim)
print(f"          time to 95 % of top speed: {t_95 * 1e3:.0f} ms")
t_40, t_60 = (time_to_reach(free["t"], free["speed"], share * w_sim) for share in (0.4, 0.6))
half_way = (free["ts"] > t_40) & (free["ts"] < t_60)
emf_rate = POLE_PAIRS * FLUX * KT * I_CONTINUOUS / INERTIA  # volts per second
print(f"          half-way up, the controller reads {I_CONTINUOUS - free['meas_q'][half_way].mean():.2f} A less than it asked for,"
      f" while the back-EMF rises at about {emf_rate:.0f} V/s")

# ------------------------------------------------------------------ check 4
print("4. Check 2 again with the slow filter setting (16 us)")
slow = closed_loop(new_motor(locked=True), TAU_SLOW, I_CONTINUOUS, T_LOCKED)
t63_slow = time_to_reach(slow["t"], slow["i_q"], SHARE * I_CONTINUOUS)
over_slow = slow["i_q"].max() / I_CONTINUOUS - 1
print(f"  INFO  time to reach 63 % (us): sim {t63_slow * 1e6:.4f}, check 2 gave {t63_fast * 1e6:.4f}. Not a check: the same number,")
print("        so it cannot tell the slow filter from the fast one. Only the overshoot below differs,")
print("        and that has no hand figure. Lesson 10 finds this board cannot use the slow setting for current.")
print(f"        slow minus fast: {(t63_slow - t63_fast) * 1e6:+.2f} us")
print(f"        overshoot: {over_slow:.1%} slow, {over_fast:.1%} fast")

# ------------------------------------------------------------------ not checked
print("Not checked, for information")
double = closed_loop(new_motor(locked=True), TAU_FAST, I_CONTINUOUS, T_LOCKED, bandwidth=2 * BANDWIDTH)
print(f"        bandwidth doubled to {2 * BANDWIDTH:.0f} rad/s: 63 % in {time_to_reach(double['t'], double['i_q'], SHARE * I_CONTINUOUS) * 1e6:.1f} us"
      f" (1/bandwidth = {0.5 / BANDWIDTH * 1e6:.1f} us), overshoot {double['i_q'].max() / I_CONTINUOUS - 1:.1%}")
for amps in (I_CONTINUOUS, I_PEAK):
    print(f"        heat in the motor at {amps:.0f} A: 1.5 x {amps:.0f}^2 x {R * 1e3:.0f} mOhm = {1.5 * amps**2 * R:.0f} W")

# ------------------------------------------------------------------ plot
fig, axes = plt.subplots(3, 2, figsize=(11, 11.5))
(ax_open, ax_step), (ax_speed, ax_volt), (ax_amps, ax_zoom) = axes

ax_open.plot(ol_t * 1e6, ol_i, label="simulation")
ax_open.axhline(V_STEP / R, ls="--", c="gray", label="V / R by hand")
ax_open.axvline(TAU_E * 1e6, ls=":", c="gray", label="L / R by hand")
ax_open.set(xlabel="time (us)", ylabel="q current (A)", xlim=(0, 6 * TAU_E * 1e6), title=f"1. Rotor locked, {V_STEP:.2f} V step, no controller")
ax_open.legend()

shown, few = fast["t"] < 800e-6, fast["ts"] < 800e-6
ax_step.plot(fast["t"][shown] * 1e6, I_CONTINUOUS * (1 - np.exp(-fast["t"][shown] * BANDWIDTH)), ls="--", c="gray", label="by hand: a loop with no delay")
for run, colour, name in ((fast, "tab:blue", "fast"), (slow, "tab:red", "slow")):
    ax_step.plot(run["t"][shown] * 1e6, run["i_q"][shown], c=colour, label=f"true current, {name} filter")
    ax_step.step(run["ts"][few] * 1e6, run["meas_q"][few], where="post", c=colour, lw=0.8, alpha=0.6, label=f"what the controller read, {name}")
ax_step.axhline(SHARE * I_CONTINUOUS, ls=":", c="gray", label="63 % of 30 A")
ax_step.set(xlabel="time since the 30 A command (us)", ylabel="q current (A)", title="2 and 4. Rotor locked, current loop closed")
ax_step.legend(fontsize="small", loc="lower right")

ax_speed.plot(free["t"] * 1e3, free["speed"] * RPM, label="simulation")
ax_speed.axhline(W_TOP * RPM, ls="--", c="gray", label="top speed by hand")
ax_speed.axhline(KV * VBUS, ls=":", c="gray", label=f"270 RPM/V x {VBUS} V")
ax_speed.set(xlabel="time (ms). The time scale depends on the assumed inertia.", ylabel="speed (rpm)", title="3. Rotor free, 30 A asked for")
ax_speed.legend(loc="lower right")

ax_volt.plot(free["ts"] * 1e3, free["v_size"], c="tab:green", label="voltage the controller asks for")
ax_volt.axhline(V_MAX, ls="--", c="gray", label=f"limit, {V_MAX:.1f} V")
ax_volt.set(xlabel="time (ms)", ylabel="phase voltage amplitude (V)", title="3. Back-EMF uses up the voltage")
ax_volt.legend(loc="lower right")

ax_amps.plot(free["t"] * 1e3, free["i_q"], c="tab:blue", label="q current: makes torque")
ax_amps.plot(free["t"] * 1e3, free["i_d"], c="tab:orange", label="d current: wanted at zero")
ax_amps.set(xlabel="time (ms)", ylabel="current (A)", title="3. Current holds until the voltage runs out")
ax_amps.legend(loc="center left")

zoom, zoom_s = free["t"] >= free["t"][-1] - 4 * TS + DT / 2, free["ts"] >= free["ts"][-1] - 3.5 * TS
us = (free["t"][zoom] - free["t"][zoom][0]) * 1e6
ax_zoom.plot(us, free["i_d"][zoom], c="tab:orange", label="d current")
ax_zoom.plot(us, free["i_q"][zoom], c="tab:blue", label="q current")
ax_zoom.plot((free["ts"][zoom_s] - free["t"][zoom][0]) * 1e6, free["meas_d"][zoom_s], "o", c="tab:orange", label="d as the controller read it")
ax_zoom.axhline(free["i_d"][end].mean(), ls="--", c="tab:orange", lw=0.8, label="average d current")
ax_zoom.set(xlabel="time (us), the last four switching periods", ylabel="current (A)", title="3. At top speed the current swings inside each period")
ax_zoom.legend(fontsize="small", loc="center right")

fig.suptitle("A motor model, and a current loop closed around it through the board's measurement chain")
fig.tight_layout()
fig.savefig(HERE / "motor_plant.png", dpi=110)

sys.exit(0 if ok else 1)
