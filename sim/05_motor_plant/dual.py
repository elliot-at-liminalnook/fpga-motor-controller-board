#!/usr/bin/env python3
"""Lesson 05 again, for the two-channel board (board/dual/circuit.py).

run.py closed a current loop around the motor of motor.py through the measurement chain of an EARLIER board: shunts
in the low side, the gate driver's own amplifier, a centre voltage that was "a working assumption", 30 A. Its claim:
a loop that sees the motor only through the board's chain holds the current it is asked for (within one step of the
converter), rises in the time the hand sum gives, and runs the motor up to the speed where the battery's voltage is
used up.

This script asks whether that still holds for the board as now drawn, at this board's figures: 76 A held, a hardware
trip at 80 A, 36 to 50.4 V of battery, and the trip for over-voltage at 60.3 V. Every part value is READ FROM
circuit.py WHEN THIS RUNS, and four constants of the FPGA's loop are read from fpga/dual/rtl/channel_core.v, so the
lesson follows the circuit and the code. Nothing here is the FPGA's own Verilog: lessons 14 and 15 run that. This is
the small model of lesson 05, which a reader can check line by line.

WHAT IS DIFFERENT ON THIS BOARD (each is a part of the script, below):
  - the shunt is IN THE MOTOR WIRE, so the reading is valid all the time (run.py's model assumed that; the earlier
    board did not have it);
  - the amplifier is an INA240A1 and its centre is half its supply by its datasheet, not an assumption;
  - the converter measures against its OWN supply, which is the 3.3 V rail less the drop in a 2.2 ohm filter resistor;
  - the same filtered signal goes to six comparators that stop the bridge at 80 A: so "how far does the current go
    past its target" is no longer just a figure, it decides whether the board stops;
  - the FPGA moves its target by at most 8 A a PWM period, reads in the middle of the period and applies at the next
    period's start (run.py waited a whole period).
  PART 5 ADDS WHAT run.py LEFT OUT and this board cannot leave out: the bridge really switching, with dead time. A
  16 uH motor's current swings by amps inside every period, and that swing is most of the gap between 76 A and 80 A.

Documents (pages are PDF pages; files in docs/datasheets, logged in board/datasheet-log.md):
  AMP = TI INA240, SBOS662C      ADC = TI ADS7038, SBAS979C      CMP = TI LM339LV, SNOSDA4D
  FET = Infineon IPB027N10N5, Rev. 2.4      SHUNT = Bourns CSS2H-2512, REV. 01/26

NOT COVERED is listed in DUAL.md.
"""
import math
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "board/dual"))
sys.path.append(str(ROOT / "board/channel"))
import circuit  # noqa: E402
from motor import D5065, Motor, abc_to_dq, dq_to_abc, flux_from_speed_constant, flux_from_torque_constant  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"      {text}")


def close(sim, hand, tol):
    return abs(sim - hand) <= tol * abs(hand)


def pct(sim, hand):
    return f"{(sim - hand) / hand:+.1%}"


def value_of(text):
    m = re.search(r"(?<![\w.])([\d.]+)\s*([pnumkM]?)(?![\w.])", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


# ================================================================ the board, read from circuit.py
RAIL = 3.3  # volts: the +3V3 net's name. Its own tolerance cancels in what is checked here: see part 0.
VOLTS = {"GND": 0.0, "+3V3": RAIL}


def board(n):
    """What one channel's current measurement is made of, as drawn."""
    parts = [p for p in circuit.PARTS if p[0] in (f"power{n}", f"sense{n}", f"trip{n}")]

    def one(text, lib=None):
        found = {value for _, _, lib_id, value, _, _, _, note_ in parts if text in note_ and (lib is None or lib == lib_id)}
        if len(found) != 1:
            raise SystemExit(f"circuit.py, motor {n}: expected one value for parts noted '{text}', found {sorted(found)}")
        return found.pop()

    amps_ = [p for p in parts if p[2] == "channel:INA240"]
    refs = {tuple(sorted(VOLTS[p[5][pin]] for pin in ("6", "7"))) for p in amps_}  # AMP p3: pin 6 is REF2, pin 7 is REF1
    supply = {VOLTS[p[5]["5"]] for p in amps_}  # AMP p3: pin 5 is VS
    shunt = one("shunt ", "channel:Shunt_Kelvin")
    conv = [p for p in parts if p[2] == "channel:ADS7038"]
    reads = {net.split("_")[-1]: p[7].split(",")[0] for p in conv for net in p[5].values() if net and "_CURR_" in net and "FILTER" not in net}
    return {
        "shunt_ohm": value_of(shunt.split(None, 1)[1]),
        "shunt_tol": float(re.search(r"([\d.]+)\s*%", shunt).group(1)) / 100,
        "amp": {p[3] for p in amps_}.pop() if len({p[3] for p in amps_}) == 1 else None,
        "amp_count": len(amps_),
        "amp_refs": refs.pop() if len(refs) == 1 else None,
        "amp_supply": supply.pop() if len(supply) == 1 else None,
        "r_filter": value_of(one("current filter", "Device:R")),
        "c_fast": value_of(one("always in: fast setting")),
        "c_slow": value_of(one("switched in: slow setting")),
        "r_keep": value_of({p[3] for p in parts if p[7] == "keeps the switched capacitor charged" and any("_CF_" in x for x in p[5].values())}.pop()),
        "r_avdd": value_of(one("converter reference filter")),
        "converters": len(conv),
        "reads": tuple(sorted(reads.items())),
        "trip_top": value_of(one("trip thresholds, top")),
        "trip_mid": value_of(one("trip thresholds, middle")),
        "trip_bot": value_of(one("trip thresholds, bottom")),
        "fet": one("high side A"),
        "fets": sum(1 for p in parts if p[2] == "Transistor_FET:Q_NMOS_GDS" and p[0].startswith("power")),
        "bulk": sum(1 for p in parts if "bulk capacitor" in p[7]),
        "bulk_each": value_of(one("bulk capacitor 1,")),
    }


B = {n: board(n) for n in circuit.CHANNELS}
SAME = all(B[n] == B[circuit.CHANNELS[0]] for n in circuit.CHANNELS)
b = B[circuit.CHANNELS[0]]

# ================================================================ the FPGA's loop, read from channel_core.v
CORE = (ROOT / "fpga/dual/rtl/channel_core.v").read_text()
SDC = (ROOT / "fpga/dual/tang25k.sdc").read_text()


def param(name):
    m = re.search(rf"parameter\s+(?:signed\s+)?(?:\[[^\]]*\]\s*)?{name}\s*=\s*(?:\d+'s?d)?(\d+)", CORE)
    if not m:
        raise SystemExit(f"channel_core.v: parameter {name} not found")
    return int(m.group(1))


CLOCK = 1e9 / float(re.search(r"-name clk36 -period ([\d.]+)", SDC).group(1))  # Hz: 36 MHz
HALF, DEAD, I_SLEW_Q15, SAMPLE_LAG = param("HALF"), param("DEAD"), param("I_SLEW"), param("SAMPLE_LAG")
TS = 2 * HALF / CLOCK  # one PWM period: the counter runs 0 -> HALF -> 0 (fpga/trial/rtl/pwm3.v)
F_SW = 1 / TS
T_DEAD = DEAD / CLOCK  # both switches of a pair off, between one going off and the other on
T_LAG = SAMPLE_LAG / CLOCK  # the reading is taken this long after the middle of the period

# ================================================================ the makers' figures, each with its page
AMP_GAIN = {"INA240A1": 20.0, "INA240A2": 50.0, "INA240A3": 100.0, "INA240A4": 200.0}  # V/V: AMP p1 and p5
AMP_BW = 400e3  # Hz, -3 dB, all gains: AMP p5
AMP_GAIN_ERR = 0.0020  # +-0.20 % at most: AMP p5
AMP_TOP = 0.2  # V below its supply the output surely reaches (0.05 V typical): AMP p5
AMP_BOTTOM = 0.010  # V above ground it surely reaches: AMP p5
# AMP p14, 8.4.3.2: one reference pin to VS and the other to GND sets the output at half the supply at zero current.
ADC_BITS = 12  # ADC p5
ADC_I = 550e-6  # A at most, analog supply current at full rate (455 uA typical): ADC p6. AVDD is also the reference: ADC p3, p14
ADC_GAIN_ERR = 0.00075  # +-0.075 % of full scale at most: ADC p5
ADC_INL = 1.3  # steps at most: ADC p5
CMP_OFFSET = 3e-3  # V at most over temperature (2 mV at 25 C): CMP p12, section 5.11
FET_RON = 2.7e-3  # ohm at most at 10 V on the gate, 25 C (2.4 typical): FET p4
R_TOL = 0.01  # the trip divider's resistors. ASSUMED 1 %: circuit.py gives values (10k, 18.7k) and no tolerance.

# ================================================================ the motor, as run.py (docs/system-map.md, in motor.py)
KV, KT, POLE_PAIRS = D5065["speed_constant_rpm_per_v"], D5065["torque_constant_nm_per_a"], D5065["pole_pairs"]
R_MOTOR, L = D5065["resistance_ohm"], D5065["inductance_h"]
FLUX = flux_from_torque_constant(KT, POLE_PAIRS)
FLUX_KV = flux_from_speed_constant(KV, POLE_PAIRS)
INERTIA = 1e-4  # kg m2. ASSUMED, as in run.py. No checked figure depends on it (part 3 runs it halved).

# ================================================================ this board's operating points
V_FULL, V_LOW = 50.4, 36.0  # battery, volts
I_HOLD = 76.0  # A: the largest current lesson 15 found the board to hold, rotor clamped
I_LIMIT = 70.0  # A: the FPGA's own limit after reset (register 32; sim/15_limits)
I_OLD = 30.0  # A: run.py's step, kept so the two can be compared

# ================================================================ the chain's figures, by hand
GAIN = AMP_GAIN[b["amp"][:8]]      # the order code (INA240A1PWR) names the gain
VOLT_PER_AMP = GAIN * b["shunt_ohm"]
V_CENTRE = sum(b["amp_refs"]) / 2  # AMP p14
V_AVDD = RAIL - b["r_avdd"] * b["converters"] * ADC_I  # what the converters measure against
CODES = 2**ADC_BITS
STEP = RAIL / CODES / VOLT_PER_AMP  # amps a step, AS THE FPGA TAKES IT (165 A at full scale: sim/14_closed_loop/rig.py)
FULL_SCALE = V_CENTRE / VOLT_PER_AMP
I_SLEW = I_SLEW_Q15 / 32768 * FULL_SCALE  # amps a period
TAU_AMP = 1 / (2 * math.pi * AMP_BW)
TAU_FAST = b["r_filter"] * b["c_fast"]
TAU_SLOW = b["r_filter"] * (b["c_fast"] + b["c_slow"])
R_SUM = b["trip_top"] + b["trip_mid"] + b["trip_bot"]
V_TRIP_HI = RAIL * (b["trip_mid"] + b["trip_bot"]) / R_SUM
V_TRIP_LO = RAIL * b["trip_bot"] / R_SUM
I_TRIP = (V_TRIP_HI - V_CENTRE) / VOLT_PER_AMP
R_LOOP = R_MOTOR + FET_RON + b["shunt_ohm"]  # what the bridge drives: winding, one MOSFET, one shunt (as sim/15_limits)

# ---- the loop's own figures: the choices of run.py and of sim/14_closed_loop (1 kHz, gains from the motor's R and L)
BANDWIDTH = 2 * math.pi * F_SW / 20
SHARE = 1 - math.exp(-1)
DT_AVG = 1e-6  # plant step with the smooth inverter, as run.py
DT_SW = 0.1e-6  # largest plant step with the switching inverter
RPM = 60 / (2 * math.pi)
LOCK = -math.pi / 2 / POLE_PAIRS  # the rotor angle at which winding A carries the whole current: the trip's worst case


class Chain:
    """Three winding currents in, two converter codes out, as this board gives them.

    shunt -> INA240 (gain, centre, 400 kHz) -> 1 kohm and 1 nF (or 16 nF) -> the comparators, and the converter.
    The 100 kohm that keeps the 15 nF charged is left out: it changes the fast setting by 1 % (circuit.py).
    """

    def __init__(self, tau, avdd=V_AVDD):
        self.tau, self.avdd = (TAU_AMP, tau), avdd
        self.x = [[V_CENTRE] * 3 for _ in range(3)]  # per phase: amplifier's input figure, its output, the filter's output
        self.cache = {}
        self.top = self.bottom = V_CENTRE  # the highest and lowest the comparators have seen

    def advance(self, currents, dt):
        """Exact for an input that moves in a straight line during the step (run.py's formula, twice over)."""
        k = self.cache.get(dt)
        if k is None:
            k = self.cache[dt] = [(math.exp(-dt / t), t / dt * (1 - math.exp(-dt / t))) for t in self.tau]
        for n, i in enumerate(currents):
            new = V_CENTRE + VOLT_PER_AMP * i
            for stage, (keep, ramp) in enumerate(k):
                old = self.x[stage][n]
                out = new + (self.x[stage + 1][n] - old) * keep - (new - old) * ramp
                self.x[stage][n] = new
                new = out
            self.x[2][n] = new
            self.top, self.bottom = max(self.top, new), min(self.bottom, new)

    def codes(self):
        """What the two converters report for windings A and B, read at the same moment (one chip each)."""
        return [min(max(round(v / self.avdd * CODES), 0), CODES - 1) for v in self.x[2][:2]]


class Controller:
    """run.py's two PI controllers, unchanged: d is served first, q gets what is left of the voltage."""

    def __init__(self, kp, ki, v_max):
        self.kp, self.ki_ts, self.v_max = kp, ki * TS, v_max
        self.sum_d = self.sum_q = 0.0

    def _axis(self, error, total, limit):
        total += self.ki_ts * error
        wanted = self.kp * error + total
        given = min(max(wanted, -limit), limit)
        return given, total + (given - wanted)

    def update(self, ref_d, ref_q, meas_d, meas_q):
        v_d, self.sum_d = self._axis(ref_d - meas_d, self.sum_d, self.v_max)
        v_q, self.sum_q = self._axis(ref_q - meas_q, self.sum_q, math.sqrt(self.v_max**2 - v_d**2))
        return v_d, v_q


def loop(i_ref, duration, vbus=V_FULL, tau=TAU_FAST, paced=True, switching=False, locked=True, inertia=INERTIA,
         zeroed=True, bandwidth=BANDWIDTH, keep=0.0):
    """The current loop around the motor, timed as the FPGA times it. Returns traces and figures.

    One PWM period runs from one "valley" of the counter to the next. Compare values are taken at the valley and held.
    The currents are read T_LAG after the middle of the period; the voltage worked out from them is applied from the
    next valley. Time 0 is the reading at which the loop first sees the new target.

    switching=False: run.py's ideal inverter, the asked-for voltage as a steady average.
    switching=True: each half-bridge is at the bus or at ground, with T_DEAD of both switches off at every change,
    when the winding's own current decides which way the output goes (through a MOSFET's diode).
    keep: record every plant step of the last `keep` seconds (for the plot and the swing).
    """
    motor = Motor(R_LOOP, L, FLUX, POLE_PAIRS, inertia, locked=locked)
    motor.angle = LOCK
    chain = Chain(tau)
    zero = chain.codes() if zeroed else [CODES // 2] * 2  # the FPGA reads its zeros each time the bridge starts (lesson 15, 6)
    v_max = vbus / math.sqrt(3)
    ctrl = Controller(L * bandwidth, R_MOTOR * bandwidth, v_max)
    t_read = TS / 2 + T_LAG
    v_now = (0.0, 0.0, 0.0)
    target = 0.0
    t, i_q, i_d, speed, ts, meas_q, meas_d, v_size = [], [], [], [], [], [], [], []
    fine_t, fine_a, fine_seen = [], [], []
    i_top = 0.0
    periods = round(duration / TS)
    for k in range(-1, periods):
        t0 = k * TS + TS - t_read  # this period's valley, on the clock that has the first reading at 0
        if switching:
            mid = (max(v_now) + min(v_now)) / 2  # centre the three, as the FPGA does (fpga/trial/rtl/foc_core.v)
            edges = {0.0, TS, t_read}
            on = []
            for v in v_now:
                tc = min(max(0.5 + (v - mid) / vbus, 0.0), 1.0) * TS / 2  # the high switch is asked on from -tc to +tc about a valley
                on.append(tc)
                edges.update(x for x in (tc, tc + T_DEAD, TS - tc, TS - tc + T_DEAD) if 0 < x < TS)
            edges = sorted(edges)
        else:
            edges = [0.0, t_read, TS]
        for a, z in zip(edges, edges[1:]):
            if z - a < 1e-12:
                continue
            if switching:
                m = (a + z) / 2
                amps_now = motor.phase_currents()
                pole = []
                for tc, i in zip(on, amps_now):
                    if m < tc or m > TS - tc + T_DEAD:
                        pole.append(vbus)  # high switch on
                    elif tc + T_DEAD < m < TS - tc:
                        pole.append(0.0)  # low switch on
                    else:
                        pole.append(0.0 if i > 0 else vbus)  # both off: current out of the bridge pulls its output to ground
                volts = pole
            else:
                volts = v_now
            n = max(1, math.ceil((z - a) / (DT_SW if switching else DT_AVG) - 1e-9))
            dt = (z - a) / n
            for j in range(n):
                now = t0 + a + j * dt
                if now >= -1e-12:
                    if not switching:
                        t.append(now), i_q.append(motor.i_q), i_d.append(motor.i_d), speed.append(motor.speed)
                    elif now >= (periods + 1) * TS - t_read - keep - 1e-12:
                        fine_t.append(now), fine_a.append(motor.phase_currents()[0]), fine_seen.append((chain.x[2][0] - V_CENTRE) / VOLT_PER_AMP)
                motor.step_abc(*volts, dt)
                amps_now = motor.phase_currents()
                chain.advance(amps_now, dt)
                i_top = max(i_top, *(abs(x) for x in amps_now))
            if abs(z - t_read) < 1e-12:
                # ---- the reading, and the sum that follows it
                angle = motor.electrical_angle
                a_, b_ = ((code - z0) * STEP for code, z0 in zip(chain.codes(), zero))
                m_d, m_q = abc_to_dq(a_, b_, -a_ - b_, angle)
                target = min(target + I_SLEW, i_ref) if paced else i_ref
                v_d, v_q = ctrl.update(0.0, target, m_d, m_q)
                # aimed one period ahead, where the middle of its period will be (lesson 15, finding 5)
                v_next = dq_to_abc(v_d, v_q, angle + motor.electrical_speed * TS)
                ts.append((k + 1) * TS), meas_q.append(m_q), meas_d.append(m_d), v_size.append(math.hypot(v_d, v_q))
        v_now = v_next
    if switching and keep:
        # The simulation ends at a valley after the last sample. Include
        # that endpoint so integration covers exactly the requested span.
        fine_t.append((periods + 1) * TS - t_read)
        fine_a.append(motor.phase_currents()[0])
        fine_seen.append((chain.x[2][0] - V_CENTRE) / VOLT_PER_AMP)
    out = {name: np.array(v) for name, v in zip(("t", "i_q", "i_d", "speed", "ts", "meas_q", "meas_d", "v_size", "fine_t", "fine_a", "fine_seen"),
                                                (t, i_q, i_d, speed, ts, meas_q, meas_d, v_size, fine_t, fine_a, fine_seen))}
    out["seen_top"] = max(chain.top - V_CENTRE, V_CENTRE - chain.bottom) / VOLT_PER_AMP  # the largest the comparators saw, in amps
    out["i_top"] = i_top
    return out


def time_to_reach(t, y, level):
    i = int(np.argmax(y >= level))
    return float(np.interp(level, y[i - 1: i + 1], t[i - 1: i + 1]))


# ================================================================ part 0
print(f"0. The board's measurement chain, from circuit.py ({len(circuit.PARTS)} parts), and the motor's figures")
report(SAME, f"both channels are drawn alike: {b['amp_count']} x {b['amp']} on {b['shunt_ohm'] * 1e3:g} milliohm shunts, {b['converters']} converters, "
             f"{b['fets']} x {b['fet']}; windings {dict(b['reads'])}")
report(b["amp_refs"] == (0.0, RAIL) and b["amp_supply"] == RAIL,
       f"the amplifier's two reference pins are on ground and on its {RAIL} V supply: its output rests at half the supply, {V_CENTRE:.3f} V "
       "(AMP p14). run.py had to assume this")
note(f"gain {GAIN:g} x {b['shunt_ohm'] * 1e3:g} milliohm = {VOLT_PER_AMP * 1e3:g} mV an amp. One converter step = {RAIL} V / {CODES} / that = {STEP * 1e3:.1f} mA. "
     f"Full scale +-{FULL_SCALE:.0f} A on paper")
note(f"filter {b['r_filter'] / 1e3:g} kohm x {b['c_fast'] * 1e9:g} nF = {TAU_FAST * 1e6:g} us (fast); with {b['c_slow'] * 1e9:g} nF more, {TAU_SLOW * 1e6:g} us (slow). "
     f"The amplifier's {AMP_BW / 1e3:g} kHz is {TAU_AMP * 1e6:.2f} us more (AMP p5)")
note(f"the FPGA's loop (channel_core.v): period {TS * 1e6:g} us ({F_SW / 1e3:g} kHz), dead time {T_DEAD * 1e9:.0f} ns, "
     f"reads {T_LAG * 1e6:.2f} us after mid-period, target moves {I_SLEW:.2f} A a period at most")
report(close(I_TRIP, 80.0, 0.01) and close(V_TRIP_HI - V_CENTRE, V_CENTRE - V_TRIP_LO, 1e-9),
       f"the trip's two levels, {V_TRIP_HI:.3f} V and {V_TRIP_LO:.3f} V from the {b['trip_top'] / 1e3:g}k / {b['trip_mid'] / 1e3:g}k / {b['trip_bot'] / 1e3:g}k divider, "
       f"are +-{I_TRIP:.2f} A: within 1 % of the 80 A the board is described with")
amp_most = (RAIL - AMP_TOP - V_CENTRE) / VOLT_PER_AMP
report(V_TRIP_HI < RAIL - AMP_TOP and V_TRIP_LO > AMP_BOTTOM,
       f"the amplifier can reach both trip levels: its output is sure to within {AMP_TOP} V of its supply and {AMP_BOTTOM * 1e3:g} mV of ground (AMP p5), "
       f"which is +{amp_most:.0f} A and -{(V_CENTRE - AMP_BOTTOM) / VOLT_PER_AMP:.0f} A")
note(f"so the +-{FULL_SCALE:.0f} A on paper is only sure to +{amp_most:.0f} A. Nothing here goes that high; a reading above it could not be trusted")
off_hand = (RAIL - V_AVDD) / 2 / VOLT_PER_AMP
note(f"the converters' reference is the rail less {b['r_avdd']:g} ohm x {b['converters']} x {ADC_I * 1e6:.0f} uA (ADC p6, the most) = {V_AVDD:.4f} V. "
     f"Their middle is {(RAIL - V_AVDD) / 2 * 1e3:.1f} mV under the amplifier's: zero current reads as {off_hand:+.2f} A by hand (part 2 measures it)")
worst = 0.0
for angle in np.linspace(0, 2 * math.pi, 13):
    waves = [-I_HOLD * math.sin(angle - shift) for shift in (0, 2 * math.pi / 3, -2 * math.pi / 3)]
    d, q = abc_to_dq(waves[0], waves[1], -waves[0] - waves[1], angle)  # C worked out from A and B, as the loop does
    worst = max(worst, abs(d), abs(q - I_HOLD))
report(worst < 1e-9 * I_HOLD, f"{I_HOLD:g} A sine waves, read on windings A and B only, come out as {I_HOLD + worst:.6f} A of q current and none of d (allowed 1e-7 %)")
report(close(FLUX, FLUX_KV, 0.03), f"the motor's flux linkage two ways: {FLUX * 1e3:.3f} mWb from the torque constant, {FLUX_KV * 1e3:.3f} mWb from the speed constant "
                                   f"({pct(FLUX, FLUX_KV)}; allowed 3 %). The model uses the first, lessons 14 and 15 too")

# ================================================================ part 1
print(f"1. Rotor locked, no controller: a voltage step that ends at {I_HOLD:g} A (the plant alone, with the board's own resistance in series)")
V_STEP, TAU_E = R_LOOP * I_HOLD, L / R_LOOP
m = Motor(R_LOOP, L, FLUX, POLE_PAIRS, INERTIA, locked=True)
ol_t, ol_i = [0.0], [0.0]
for n in range(round(12 * TAU_E / DT_AVG)):
    m.step_dq(0.0, V_STEP, DT_AVG)
    ol_t.append((n + 1) * DT_AVG), ol_i.append(m.i_q)
ol_t, ol_i = np.array(ol_t), np.array(ol_i)
t63 = time_to_reach(ol_t, ol_i, SHARE * I_HOLD)
note(f"resistance: winding {R_MOTOR * 1e3:g} + one MOSFET {FET_RON * 1e3:g} (FET p4, the most at 25 C) + shunt {b['shunt_ohm'] * 1e3:g} = {R_LOOP * 1e3:.1f} milliohm")
report(close(ol_i[-1], I_HOLD, 0.001), f"final current {ol_i[-1]:.3f} A. By hand V / R = {V_STEP:.3f} V / {R_LOOP * 1e3:.1f} milliohm = {I_HOLD:g} A ({pct(ol_i[-1], I_HOLD)}; allowed 0.1 %)")
report(close(t63, TAU_E, 0.001), f"time to reach 63 %: {t63 * 1e6:.2f} us. By hand L / R = {TAU_E * 1e6:.2f} us ({pct(t63, TAU_E)}; allowed 0.1 %)")

# ================================================================ part 2
print("2. Rotor locked, the loop closed through this board's chain (smooth inverter, as run.py)")
KP, KI = L * BANDWIDTH, R_MOTOR * BANDWIDTH
note(f"gains as lesson 14: 1/bandwidth = {1 / BANDWIDTH * 1e6:.1f} us, Kp = {KP:.4f} V/A, Ki = {KI:.1f} V/(A s), worked out for the winding's {R_MOTOR * 1e3:g} milliohm alone")
T_RUN = 5e-3
old = loop(I_OLD, T_RUN, paced=False)
t63_old = time_to_reach(old["t"], old["i_q"], SHARE * I_OLD)
T_WAIT = TS / 2 - T_LAG  # from the reading to the valley where its voltage starts


def step_by_hand():
    """Period by period, as a share of the target. The winding counts as its inductance alone and the controller as
    its proportional part alone (the gain rule makes the integral part cancel the resistance). The voltage worked out
    from reading n, taken at n periods, acts from T_WAIT later for one period; it makes the current climb at
    bandwidth x (1 - what that reading saw)."""
    t, level, saw, n = T_WAIT, 0.0, 0.0, 0
    steps = []
    while True:
        rate = (1 - saw) * BANDWIDTH
        steps.append(f"{rate / BANDWIDTH:.3f}")
        if level + rate * TS >= SHARE:
            return t + (SHARE - level) / rate, steps
        saw = level + rate * ((n + 1) * TS - t)  # the next reading falls inside this stretch
        level, t, n = level + rate * TS, t + TS, n + 1


t63_old_hand, rates = step_by_hand()
report(close(t63_old, t63_old_hand, 0.08),
       f"run.py's own step, {I_OLD:g} A at once: 63 % in {t63_old * 1e6:.1f} us. By hand, period by period (the wait {T_WAIT * 1e6:.1f} us, then climbing at "
       f"{', '.join(rates)} of the starting rate): {t63_old_hand * 1e6:.1f} us ({pct(t63_old, t63_old_hand)}; allowed 8 %)")
note(f"run.py's rule of thumb, the wait + 0.632 / bandwidth, gives {(T_WAIT + SHARE / BANDWIDTH) * 1e6:.1f} us: it takes the starting rate all the way, and this loop "
     "sees the current move after one period, not two")
note(f"it goes {old['i_q'].max() / I_OLD - 1:.1%} past its target. run.py's loop went 2.7 % past and took 145.3 us: it waited a whole period, this one {T_WAIT * 1e6:.1f} us")

hold = loop(I_HOLD, T_RUN)
late = hold["t"] >= T_RUN - 2e-3
i_steady = hold["i_q"][late].mean()
gain_shift = I_HOLD * (RAIL / V_AVDD - 1)  # the converter's steps are smaller than the FPGA takes them to be
report(abs(i_steady - (I_HOLD - gain_shift)) < STEP,
       f"{I_HOLD:g} A asked, the target paced at {I_SLEW:.0f} A a period: it settles at {i_steady:.3f} A. By hand {I_HOLD:g} A less {gain_shift * 1e3:.0f} mA "
       f"(the reference is {RAIL - V_AVDD:.4f} V under 3.3 V) = {I_HOLD - gain_shift:.3f} A (off by {abs(i_steady - I_HOLD + gain_shift) * 1e3:.0f} mA; allowed one step, {STEP * 1e3:.1f} mA)")
raw = loop(I_HOLD, T_RUN, zeroed=False)
i_raw = raw["i_q"][raw["t"] >= T_RUN - 2e-3].mean()
report(abs(i_raw - (I_HOLD - gain_shift - off_hand)) < STEP,
       f"without the FPGA's zero reading it settles at {i_raw:.3f} A. By hand a further {off_hand * 1e3:.0f} mA low = {I_HOLD - gain_shift - off_hand:.3f} A "
       f"(off by {abs(i_raw - (I_HOLD - gain_shift - off_hand)) * 1e3:.0f} mA; allowed one step)")
# By hand: the target is a ramp of I_SLEW a period, and it is one period ahead of time 0 (the first reading already
# has 8 A). A loop whose voltage grows with the sum of the error follows a steady ramp 1/bandwidth behind, whatever
# its delay: the error it needs is rate / bandwidth. Getting to that takes a moment (the bracket), and that moment
# cannot start before the first voltage acts, DELAY after the first reading on average.
RATE = I_SLEW / TS
DELAY = T_WAIT + TS / 2
x0 = SHARE * I_HOLD / RATE
x = x0
for _ in range(20):
    x = x0 + (1 - math.exp(-(x - DELAY) * BANDWIDTH)) / BANDWIDTH
t63_hand = x - TS
t63_hold = time_to_reach(hold["t"], hold["i_q"], SHARE * I_HOLD)
report(close(t63_hold, t63_hand, 0.05),
       f"63 % of {I_HOLD:g} A in {t63_hold * 1e6:.0f} us. By hand: the ramp takes {x0 * 1e6:.0f} us to get there less the {TS * 1e6:.0f} us it is ahead, and the loop trails "
       f"it by {(x - x0) * 1e6:.0f} us (1/bandwidth, less its start): {t63_hand * 1e6:.0f} us ({pct(t63_hold, t63_hand)}; allowed 5 %)")
probe = Motor(R_LOOP, L, FLUX, POLE_PAIRS, INERTIA, locked=True)
probe.i_q = i_steady
report(close(probe.torque, KT * I_HOLD, STEP / I_HOLD + gain_shift / I_HOLD),
       f"torque {probe.torque:.3f} N m. By hand {KT} x {I_HOLD:g} = {KT * I_HOLD:.3f} N m ({pct(probe.torque, KT * I_HOLD)}; allowed {STEP / I_HOLD + gain_shift / I_HOLD:.2%}). "
       f"Lesson 15 prints 2.33: that is the speed constant's flux, {1.5 * POLE_PAIRS * FLUX_KV * I_HOLD:.2f}")
report(hold["seen_top"] < I_TRIP,
       f"the comparators see {hold['seen_top']:.2f} A at most on the way: under the trip's {I_TRIP:.2f} A by {I_TRIP - hold['seen_top']:.2f} A "
       f"(it goes {hold['i_q'].max() / I_HOLD - 1:.1%} past the target). No ripple yet: part 5")
unpaced = loop(I_HOLD, T_RUN, paced=False)
twice, twice_paced = loop(I_HOLD, T_RUN, paced=False, bandwidth=2 * BANDWIDTH), loop(I_HOLD, T_RUN, bandwidth=2 * BANDWIDTH)


def verdict(run):
    return f"the comparators see {run['seen_top']:.2f} A: " + ("IT TRIPS" if run["seen_top"] >= I_TRIP else f"no trip, by {I_TRIP - run['seen_top']:.2f} A")


note(f"what the pacing is worth. At these gains, nothing here: asked for all at once, {I_HOLD:g} A goes {unpaced['i_q'].max() / I_HOLD - 1:.1%} past; {verdict(unpaced)}")
note(f"with the gains doubled (bandwidth {2 * BANDWIDTH:.0f} rad/s): all at once it goes {twice['i_q'].max() / I_HOLD - 1:.1%} past; {verdict(twice)}. "
     f"Paced, {twice_paced['i_q'].max() / I_HOLD - 1:.1%} past; {verdict(twice_paced)}. No hand figure for either")

# ================================================================ part 3
print("3. Rotor free: run up until the battery's voltage is used up, at both ends of the battery")


def top_by_hand(vbus):
    """Speed where the back-EMF uses all the voltage, with the two effects of holding the voltage still for a period
    while the rotor turns (README.md found both; here they are in the hand figure).
      1. Seen from the rotor the held voltage swings across its aim: its average is sin(x)/x of it, x half the angle
         turned in a period.
      2. The swing pushes the d current along a curve within each period: the voltage's d part is V x w x s at a
         time s from the middle, so the current is V w s^2 / (2 L) away from its middle value, and the average of
         that over the period is V w T^2 / (24 L). The loop reads in the middle and holds THAT at zero, so the
         average d current is this much above zero, and it adds L x i_d to the magnets' flux."""
    v = vbus / math.sqrt(3)
    w_e = v / FLUX
    for _ in range(5):
        x = w_e * TS / 2
        i_d = v * w_e * TS**2 / (24 * L)
        w_e = v * math.sin(x) / x / (FLUX + L * i_d)
    return w_e / POLE_PAIRS, i_d


def run_up(vbus, inertia, amps_=I_OLD):
    w_top = top_by_hand(vbus)[0]
    t_ramp = inertia * w_top / (KT * amps_)
    t_tail = inertia * R_LOOP / (1.5 * POLE_PAIRS**2 * FLUX**2)
    run = loop(amps_, t_ramp + 12 * t_tail, vbus=vbus, locked=False, inertia=inertia)
    return run, run["speed"][run["t"] >= run["t"][-1] - t_tail].mean(), w_top


free, w_full, w_full_hand = run_up(V_FULL, INERTIA)
free_low, w_low, w_low_hand = run_up(V_LOW, INERTIA)
_, w_half, _ = run_up(V_FULL, INERTIA / 2)
for name, w, hand, v in (("full battery", w_full, w_full_hand, V_FULL), ("low battery", w_low, w_low_hand, V_LOW), ("full battery, inertia halved", w_half, w_full_hand, V_FULL)):
    plain = v / math.sqrt(3) / (POLE_PAIRS * FLUX)
    report(close(w, hand, 0.005), f"{name}, {v:g} V: top speed {w * RPM:,.0f} rpm. By hand ({v:g} / sqrt 3) / ({POLE_PAIRS} x {FLUX * 1e3:.3f} mWb) = {plain * RPM:,.0f} rpm, "
                                  f"and {hand * RPM:,.0f} rpm with the held voltage counted ({pct(w, hand)}; allowed 0.5 %)")
for name, run, v in (("full", free, V_FULL), ("low", free_low, V_LOW)):
    end, end_s = run["t"] >= run["t"][-1] - 2e-3, run["ts"] >= run["ts"][-1] - 2e-3
    id_sim, id_hand = run["i_d"][end].mean(), top_by_hand(v)[1]
    report(close(id_sim, id_hand, 0.10), f"{name} battery, at top speed: the d current averages {id_sim:+.2f} A while the loop's own readings of it average {round(run['meas_d'][end_s].mean(), 2) + 0.0:.2f} A. "
                                         f"By hand V w T^2 / (24 L) = {id_hand:+.2f} A ({pct(id_sim, id_hand)}; allowed 10 %)")
turn = w_full * POLE_PAIRS * TS
note(f"at top speed on a full battery the rotor turns {math.degrees(turn):.1f} degrees a period: sin(x)/x = {math.sin(turn / 2) / (turn / 2):.3f}, and the d current adds "
     f"{L * top_by_hand(V_FULL)[1] / FLUX:.1%} to the field. Both cost speed. In run.py the d current had the other sign: its loop read at the END of the held voltage")
w15 = 15500 / RPM * POLE_PAIRS
note(f"lesson 15 reports that the FPGA's figure for the current along the magnets is 'about 2 A' from the true one at top speed, 'and why is not found'. "
     f"This sum at 15,500 rpm and {V_FULL / math.sqrt(3):.1f} V gives {V_FULL / math.sqrt(3) * w15 * TS**2 / (24 * L):.2f} A: a reading in the middle of the period against an average over it. NOT PROVEN to be the same thing")
note(f"lesson 15, the FPGA's own code with dead time, a battery of 0.05 and 0.10 ohm and a little load, found 12,900 and 9,250 rpm: "
     f"{12900 / (w_full_hand * RPM) - 1:+.1%} and {9250 / (w_low_hand * RPM) - 1:+.1%} from these hand figures")

# ================================================================ part 4
print(f"4. The slow filter setting ({TAU_SLOW * 1e6:g} us), which this board CAN use for current: the shunt is in the motor wire")
slow = loop(I_HOLD, T_RUN, tau=TAU_SLOW)
slow_now = loop(I_HOLD, T_RUN, tau=TAU_SLOW, paced=False)
i_slow = slow["i_q"][slow["t"] >= T_RUN - 2e-3].mean()
report(abs(i_slow - (I_HOLD - gain_shift)) < STEP, f"{I_HOLD:g} A on the slow setting settles at {i_slow:.3f} A (by hand {I_HOLD - gain_shift:.3f} A; allowed one step)")
report(slow["seen_top"] < I_TRIP, f"paced, the comparators see {slow['seen_top']:.2f} A at most (true current {slow['i_top']:.2f} A): "
                                  f"under the trip by {I_TRIP - slow['seen_top']:.2f} A")
slow_twice = loop(I_HOLD, T_RUN, tau=TAU_SLOW, paced=False, bandwidth=2 * BANDWIDTH)
note(f"asked for all at once it goes {slow_now['i_q'].max() / I_HOLD - 1:.1%} past (fast: {unpaced['i_q'].max() / I_HOLD - 1:.1%}); {verdict(slow_now)}. "
     "run.py found 10.4 % and 2.7 %: its loop acted one and a half periods after a reading, this one acts one period after")
note(f"with the gains doubled, all at once: {slow_twice['i_q'].max() / I_HOLD - 1:.1%} past on the slow setting, {twice['i_q'].max() / I_HOLD - 1:.1%} on the fast; {verdict(slow_twice)}")
note("none of these overshoots has a hand figure. The FPGA's reading moment (1.6 us late) is right for the fast setting only (channel_core.v)")

# ================================================================ part 5
print("5. The bridge really switching, with dead time: the current's swing inside each period, and the room under the trip")
note(f"rotor locked where winding A carries it all. The voltage on winding A is 2/3 of the bus for a short time twice a period and nothing between")


def swing_hand(vbus, amps_):
    """Peak to peak, by hand. The winding needs R x I on average. It gets 2/3 of the bus for a share 1.5 R I / bus of
    the time, in two equal pulses; during one pulse the current rises by (2/3 bus - R I) / L x that pulse's length."""
    share = 1.5 * R_LOOP * amps_ / vbus
    return (2 / 3 * vbus - R_LOOP * amps_) / L * share * TS / 2


def dead_hand(vbus):
    """The voltage dead time takes, by hand. Each half-bridge loses dead time / period of the bus, against its own
    current. Winding A's current is out, B's and C's are in: seen along A that is (2 + 1 + 1) / 3 of one loss."""
    return 4 / 3 * T_DEAD / TS * vbus


T_SW, KEEP = 3e-3, 4 * TS
sw = {}
for vbus, amps_ in ((V_FULL, I_HOLD), (V_LOW, I_HOLD), (V_FULL, I_LIMIT)):
    r = sw[(vbus, amps_)] = loop(amps_, T_SW, vbus=vbus, switching=True, keep=KEEP)
    swing = r["fine_a"].max() - r["fine_a"].min()
    hand = swing_hand(vbus, amps_)
    report(close(swing, hand, 0.05), f"{vbus:g} V, {amps_:g} A: winding A swings {swing:.2f} A peak to peak. By hand {hand:.2f} A ({pct(swing, hand)}; allowed 5 %)")
    v_asked = r["v_size"][-20:].mean()
    v_hand = R_LOOP * amps_ + dead_hand(vbus)
    report(close(v_asked, v_hand, 0.03), f"        the loop asks for {v_asked:.3f} V. By hand R x I + dead time's share = {R_LOOP * amps_:.3f} + {dead_hand(vbus):.3f} = {v_hand:.3f} V "
                                         f"({pct(v_asked, v_hand)}; allowed 3 %)")
    assert abs(r["fine_t"][-1] - r["fine_t"][0] - KEEP) < 1e-12
    mean = float(np.trapezoid(r["fine_a"], r["fine_t"]) / (r["fine_t"][-1] - r["fine_t"][0]))
    report(abs(mean - amps_ * V_AVDD / RAIL) < STEP,
           f"        its average over a period is {mean:.3f} A: the reading in the middle of the period is the average (by hand {amps_ * V_AVDD / RAIL:.3f} A; allowed one step)")
    r["swing"], r["mean"] = swing, mean

r = sw[(V_FULL, I_HOLD)]
peak_hand = I_HOLD + swing_hand(V_FULL, I_HOLD) / 2
report(close(r["i_top"], peak_hand, 0.01) and r["seen_top"] < I_TRIP,
       f"holding {I_HOLD:g} A at {V_FULL:g} V the winding peaks at {r['i_top']:.2f} A (by hand {I_HOLD:g} + half the swing = {peak_hand:.2f} A; allowed 1 %) and the comparators "
       f"see {r['seen_top']:.2f} A: under the trip's {I_TRIP:.2f} A by {I_TRIP - r['seen_top']:.2f} A. WITH EVERY PART AT ITS PRINTED VALUE, {I_HOLD:g} A HOLDS")

# ---- the same, with the parts at the edges of their tolerances
# What cancels: the shunt's 1 %, the amplifier's gain and the 3.3 V rail act on the loop's reading and on the trip
# alike, because both look at the same filtered voltage and the trip levels are fractions of the same rail. What
# does not cancel is whatever only one of the two sees.
frac = (b["trip_mid"] + b["trip_bot"]) / R_SUM
frac_low = (b["trip_mid"] + b["trip_bot"]) * (1 - R_TOL) / ((b["trip_mid"] + b["trip_bot"]) * (1 - R_TOL) + b["trip_top"] * (1 + R_TOL))
d_divider = (frac - frac_low) * RAIL / VOLT_PER_AMP
d_cmp = CMP_OFFSET / VOLT_PER_AMP
d_adc = ADC_GAIN_ERR * I_HOLD + (ADC_INL + 0.5) * STEP  # gain error on what lies above the zero reading, non-linearity, half a step of zero
trip_low = I_TRIP - d_divider - d_cmp
note(f"the trip can be low by {d_divider:.2f} A (three {R_TOL:.0%} resistors the wrong way: ASSUMED 1 %, circuit.py states none) and {d_cmp:.2f} A "
     f"(comparator offset {CMP_OFFSET * 1e3:g} mV, CMP p12): {trip_low:.2f} A")
note(f"the loop can hold high by {d_adc:.2f} A (converter gain {ADC_GAIN_ERR:.3%}, {ADC_INL} steps of non-linearity, half a step of zero: ADC p5)")
note(f"the shunt's {b['shunt_tol']:.0%} (SHUNT p1), the amplifier's {AMP_GAIN_ERR:.1%} (AMP p5) and the rail cancel: loop and trip read the same voltage")
for amps_ in (I_HOLD, I_LIMIT):
    seen = sw[(V_FULL, amps_)]["seen_top"] + d_adc
    report(seen < trip_low, f"{amps_:g} A held, rotor clamped, parts at their worst: the comparators see up to {seen:.2f} A against a trip as low as {trip_low:.2f} A: "
                            f"{'room ' + format(trip_low - seen, '.2f') + ' A' if seen < trip_low else 'SHORT BY ' + format(seen - trip_low, '.2f') + ' A. A board built from such parts stops itself at ' + format(amps_, 'g') + ' A'}")
R_TIGHT = 0.001
frac_tight = (b["trip_mid"] + b["trip_bot"]) * (1 - R_TIGHT) / ((b["trip_mid"] + b["trip_bot"]) * (1 - R_TIGHT) + b["trip_top"] * (1 + R_TIGHT))
trip_tight = I_TRIP - (frac - frac_tight) * RAIL / VOLT_PER_AMP - d_cmp
note(f"with 0.1 % resistors in the divider the trip is {trip_tight:.2f} A at the lowest: room {trip_tight - sw[(V_FULL, I_HOLD)]['seen_top'] - d_adc:.2f} A at {I_HOLD:g} A")
WARM = 80  # degrees above the 20 C the motor's 39 milliohm is taken at
COPPER = 0.0039  # a degree: copper's rise in resistance, a textbook figure, not from a datasheet
extra = (swing_hand(V_FULL, I_HOLD) * (R_LOOP + R_MOTOR * COPPER * WARM) / R_LOOP - swing_hand(V_FULL, I_HOLD)) / 2
note(f"NOT IN THE CHECK ABOVE: the swing grows with R x I, and at {I_HOLD:g} A the winding makes {1.5 * I_HOLD**2 * R_MOTOR:.0f} W of heat. {WARM} C warmer its resistance is "
     f"{COPPER * WARM:.0%} more and the peak about {extra:.2f} A higher (by hand, not simulated): that is "
     f"{'more than the room left with the parts at their worst' if extra > trip_low - sw[(V_FULL, I_HOLD)]['seen_top'] - d_adc else 'within the room left'}")
note(f"lesson 15 saw 76 A peaks with {I_LIMIT:g} A set and the motor turning fast (the swing is larger at speed; not simulated here): "
     f"against {trip_low:.2f} A that leaves {trip_low - 76:.1f} A")

# ================================================================ not checked
print("Not checked, for information")
for amps_ in (I_OLD, I_LIMIT, I_HOLD):
    note(f"heat in the motor's windings at {amps_:g} A: 1.5 x {amps_:g}^2 x {R_MOTOR * 1e3:g} milliohm = {1.5 * amps_**2 * R_MOTOR:.0f} W. One motor; the board has two")
note(f"the bus they share: {len(circuit.CHANNELS)} x {b['bulk']} x {b['bulk_each'] * 1e6:g} uF. Nothing in this lesson loads it: the bus is a fixed voltage here")

# ================================================================ plot
fig, axes = plt.subplots(2, 2, figsize=(12, 9))
(ax_step, ax_sw), (ax_speed, ax_filt) = axes
ax_step.plot(hold["t"] * 1e6, hold["i_q"], c="tab:blue", label=f"paced at {I_SLEW:.0f} A a period (what the FPGA does)")
ax_step.plot(unpaced["t"] * 1e6, unpaced["i_q"], c="tab:red", lw=0.9, label="asked for all at once")
ax_step.axhline(I_TRIP, ls="--", c="k", label=f"trip, {I_TRIP:.1f} A")
ax_step.axhline(SHARE * I_HOLD, ls=":", c="gray", label="63 %")
ax_step.axvline(t63_hand * 1e6, ls=":", c="tab:blue", label="63 % by hand, paced")
ax_step.set(xlim=(0, 1500), xlabel="time since the loop saw the command (us)", ylabel="q current (A)", title=f"2. Rotor locked, {I_HOLD:g} A asked, smooth inverter")
ax_step.legend(fontsize="small", loc="lower right")

us = (r["fine_t"] - r["fine_t"][0]) * 1e6
ax_sw.plot(us, r["fine_a"], c="tab:blue", label="winding A, true")
ax_sw.plot(us, r["fine_seen"], c="tab:orange", lw=0.9, label="what the comparators and the converter see")
ax_sw.axhline(I_TRIP, ls="--", c="k", label=f"trip as drawn, {I_TRIP:.2f} A")
ax_sw.axhline(trip_low, ls="--", c="tab:red", label=f"trip, parts at their worst, {trip_low:.2f} A")
ax_sw.axhline(r["mean"], ls=":", c="gray", label="average")
for n in range(math.ceil(r["fine_t"][0] / TS), math.floor(r["fine_t"][-1] / TS) + 1):  # the loop's clock has a reading at every whole period
    ax_sw.axvline((n * TS - r["fine_t"][0]) * 1e6, c="tab:green", lw=0.6, alpha=0.7)
ax_sw.set(xlabel="time (us), the last four periods. Green: the moments the converter reads", ylabel="current (A)", ylim=(I_HOLD - 5, I_TRIP + 1.5),
          title=f"5. Holding {I_HOLD:g} A at {V_FULL:g} V with the bridge switching")
ax_sw.legend(fontsize="small", loc="lower left")

ax_speed.plot(free["t"] * 1e3, free["speed"] * RPM, c="tab:blue", label=f"{V_FULL:g} V")
ax_speed.plot(free_low["t"] * 1e3, free_low["speed"] * RPM, c="tab:orange", label=f"{V_LOW:g} V")
ax_speed.axhline(w_full_hand * RPM, ls="--", c="tab:blue", lw=0.8, label="by hand")
ax_speed.axhline(w_low_hand * RPM, ls="--", c="tab:orange", lw=0.8)
ax_speed.set(xlabel="time (ms). The time scale depends on the assumed inertia.", ylabel="speed (rpm)", title=f"3. Rotor free, {I_OLD:g} A asked")
ax_speed.legend(loc="lower right")

for run, colour, name in ((unpaced, "tab:blue", "fast filter"), (slow_now, "tab:red", "slow filter")):
    ax_filt.plot(run["t"] * 1e6, run["i_q"], c=colour, label=f"true current, {name}, all at once")
ax_filt.plot(slow["t"] * 1e6, slow["i_q"], c="tab:green", label="true current, slow filter, paced")
ax_filt.axhline(I_TRIP, ls="--", c="k", label=f"trip, {I_TRIP:.1f} A")
ax_filt.set(xlim=(0, 1500), ylim=(0, 90), xlabel="time since the loop saw the command (us)", ylabel="q current (A)", title=f"4. {I_HOLD:g} A on the two filter settings")
ax_filt.legend(fontsize="small", loc="lower right")

fig.suptitle("Lesson 05 on the two-channel board: the motor model behind this board's measurement chain")
fig.tight_layout()
fig.savefig(HERE / "dual.png", dpi=110)

print("ALL PASS" if ok else "SOME CHECKS FAIL")
sys.exit(0 if ok else 1)
