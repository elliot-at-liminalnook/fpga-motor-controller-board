#!/usr/bin/env python3
"""Lesson 19: the encoder ports. How fast an encoder may be, what levels read as what, and a short on its supply.

An encoder tells the FPGA where the rotor is with two square waves a quarter step apart (A and B) and one pulse a
turn (Z). board/dual/circuit.py, block 8, gives each motor a port: a receiver chip (AM26LV32E) that compares the two
wires of each signal, 120 ohm across each pair through a solder jumper, three bias resistors for each pair, and a
current-limited 5 V supply (TPS2553). Until this lesson nothing of the block was simulated. Every resistor and
capacitor value below is read from circuit.py when this script runs.

THE CIRCUIT WAS CHANGED AFTER THIS LESSON'S FIRST RUN (2026-12-10), and the lesson now models the changed circuit:
a capacitor in series with each pair's 120 ohm, and 0.27 ohm between each supply switch and its connector. The
circuit as it was (a plain 120 ohm, no series resistor) is run through the same two cases: those lines pass only
when the old circuit still shows its fault, so the lesson is known to be able to fail.

Two kinds of encoder. A DIFFERENTIAL one drives both wires of a pair, one up while the other goes down; the jumper
stays made. A SINGLE-ENDED one drives only the + wire: "TTL" drives it both ways, "open-collector" only pulls it
down and leaves the board's pull-up to bring it back. For these the jumper is cut, and the - wire sits at half the
supply as the level to compare against.

THERE IS NO RC FILTER ON THESE INPUTS. circuit.py draws no capacitor from any encoder wire to ground (the one in
series with the 120 ohm is across the pair, behind the jumper, and is out of circuit when the jumper is cut). What limits the speed is
the receiver's own delay (differential), or the pull-up resistor against the cable's capacitance (open-collector).
The FPGA (fpga/trial/rtl/quad_enc.v) samples A and B on every 36 MHz clock with no filter of its own, so each quarter
step must last at least one clock.

WHAT IS SIMULATED (ngspice): the bias network as drawn; the receiver as its datasheet's thresholds (high above
+0.2 V between the wires, low below -0.2 V, undefined between); an open-collector encoder into a cable's capacitance;
a shift of the encoder's ground against the board's; the supply switch into a short.

Documents (PDF pages; files in docs/datasheets, logged in board/datasheet-log.md):
  RX = TI AM26LV32E, SLLS849E     LIM = TI TPS2553, SLVS841G     CRL = Bourns CRL Series (the 0.27 ohm), rev. 03/05/25

THE MODELS:
  Receiver: +0.2 / -0.2 V thresholds (RX p5); inputs may sit from -7 to +7 V (p4); each input at least 4 kohm and
    typically 17 kohm (p5), with NO maximum and nothing said about how well the two inputs of a pair match (p8 draws
    them differently: 200 kohm to VCC on A, to GND on B). Each input is taken as a resistor to ground, and the levels
    are run with the two inputs equal (4 kohm), and unequal (4 and 17 kohm both ways round, and 4 kohm with the other
    open). Delay 26 ns at most, skew between edges and channels 6 ns (p6). "Fail-safe" (the output is high with
    nothing connected) is promised for OPEN inputs only (p8, p9 table 8-1).
  Supply switch: limit from its resistor (LIM p16-17 eq. 1 to 3); 85 milliohm typical, 95 at most at 25 C, 135 at
    most from -40 to 125 C (p6, the DBV package). It answers a short in 2 us, typical (p7). THE DATASHEET GIVES NO FIGURE FOR THE CURRENT IN
    THOSE 2 us (its scope pictures, p8, are at 2 ms a division). The model lets the switch conduct as a plain
    85 milliohm for 2 us and then holds the limit: the pessimistic reading.

ALLOWANCES, with no datasheet behind them: the encoder is not chosen. Its cable is taken as 2 m at 100 pF a metre;
an open-collector output as 10 ohm when on; a TTL output as 0.4 V low and 2.4 V high; a differential driver as 2 V
between the wires behind 20 ohm each; a short "at the connector" as 20 nH and 10 milliohm, "at the encoder" as 1 uH
and 0.2 ohm of cable. The 5 V rail is its capacitors alone for the few microseconds of the short (its regulator
cannot answer that fast: lesson 17 covers what follows).

NOT COVERED: static discharge (by decision the six encoder wires rely on the receiver's own rating, RX p4; the
thermistor and 5 V pins have a diode pack since 2026-12-10; none of it is simulated); the 0.27 ohm resistor in a
2 us pulse of 14 A (its datasheet gives no pulse curve); two wires of a pair shorted together; radio noise; the
encoder's own rise times; the Z pulse's width; the thermistor wire in the same connector; the heat in the supply
switch during a long short (it cycles on its own thermal limit, LIM p15); a real cable's ringing.
"""
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE / "../.."
sys.path.insert(0, str(ROOT / "board/dual"))
import circuit  # noqa: E402

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"      {text}")


def close(sim, hand, tol):
    return abs(sim - hand) <= tol * abs(hand)


def value_of(text):
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


NOTES = {note_: value for _, _, _, value, _, _, _, note_ in circuit.PARTS}
v = lambda n: value_of(NOTES[n])

# ---------------------------------------------------------------- from circuit.py (the A pair; B and Z are checked to be the same)
R_T, R_P, R_NU, R_NL = v("encoder A termination"), v("encoder A bias, +"), v("encoder A bias, - upper"), v("encoder A bias, - lower")
for s in "BZ":
    assert (v(f"encoder {s} termination"), v(f"encoder {s} bias, +"), v(f"encoder {s} bias, - upper"), v(f"encoder {s} bias, - lower")) == (R_T, R_P, R_NU, R_NL)
C_T = v("encoder A termination capacitor")
assert all(v(f"encoder {s_} termination capacitor") == C_T for s_ in "BZ")
TERM = {tuple(sorted(n[3:] for n in nets.values())) for *_, nets, _, note_ in circuit.PARTS if note_ in ("encoder A termination", "encoder A termination capacitor")}
assert TERM == {("ENC_AC", "ENC_AT"), ("ENC_AC", "ENC_AN")}, "the end resistor and its capacitor are not in a row as this lesson models them"
R_S = v("encoder supply series resistor")
R_S_WATTS = 0.50                                          # W: CRL p1, the 1206 size
R_ILIM = v("encoder supply current limit")
C_OUT = v("encoder supply output")
C5 = sum(value_of(value) for _, _, lib, value, _, nets, _, _ in circuit.PARTS if lib == "Device:C" and set(nets.values()) == {"+5V", "GND"})
ENC_CAPS = [value for _, _, lib, value, _, nets, _, _ in circuit.PARTS if lib == "Device:C" and any("ENC_" in n and n[-1] in "PN" for n in nets.values()) and "GND" in nets.values()]
VCC = 3.3

# ---------------------------------------------------------------- datasheet figures and allowances
VIT, RI_MIN, RI_TYP, VIC = 0.2, 4e3, 17e3, 7.0            # RX p5, p5 (least), p5 (typical; no maximum given), p4
T_RX, T_SKEW = 26e-9, 6e-9                                # RX p6
RDS, RDS_MAX, RDS_HOT, T_IOS = 0.085, 0.095, 0.135, 2e-6  # LIM p6 (DBV: typical, most at 25 C, most at -40 to 125 C), p7
R_S_TOL, R_S_TCR = 0.01, 200e-6                           # the 0.27 ohm: 1 % (its part number in circuit.py), +-200 ppm/C (CRL p1)
TQ = 1 / 36e6                                             # the FPGA's clock: fpga/dual/rtl/dual_top.v, "clk is taken as 36 MHz"
CPR = int(re.search(r"parameter CPR = (\d+)", (ROOT / "fpga/trial/rtl/quad_enc.v").read_text()).group(1))
C_CABLE, R_OC = 2 * 100e-12, 10.0                         # ALLOWANCES
TTL_LO, TTL_HI = 0.4, 2.4
DIFF_V, DIFF_R = 2.0, 20.0
MODULE_MIN = 3.6                                          # V: Sipeed's specification, 1.4 (Working Conditions)
VBUS = 50.4
KT_PER_KV = 8.27


def simulate(name, body, saved, tend, maxstep):
    cir = (f"* Lesson 19, {name}: written by run.py, do not edit\n.options method=gear reltol=1e-3\n" + body +
           f".control\ntran {maxstep} {tend} 0 {maxstep} uic\nset filetype=binary\nwrite {name}.raw {' '.join(saved)}\n.endc\n.end\n")
    (HERE / f"enc_{name}.cir").write_text(cir)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / f"enc_{name}.cir", tmp)
        subprocess.run(["ngspice", "-b", f"enc_{name}.cir"], cwd=tmp, check=True, capture_output=True, timeout=300)
        raw = (pathlib.Path(tmp) / f"{name}.raw").read_bytes()
    head, data = raw.split(b"Binary:\n", 1)
    nvar = int(re.search(rb"No. Variables:\s*(\d+)", head).group(1))
    npts = int(re.search(rb"No. Points:\s*(\d+)", head).group(1))
    d = np.frombuffer(data, dtype=np.float64, count=nvar * npts).reshape(npts, nvar)
    return {n: d[:, i] for i, n in enumerate(["t"] + [re.sub(r"[vi]\((.*)\)", r"\1", s).lower() for s in saved])}


def pair(x, jumper, ri=None, plain=False, charged=None, ri_n="same"):
    """One signal pair's network: bias, the 120 ohm and its capacitor if the jumper is made, and the receiver as its
    thresholds. ri, ri_n: the receiver's input resistance on the + and the - wire (None: open; ri_n "same": as ri).
    plain: the circuit as it was, 120 ohm alone. charged: volts on the capacitor at the start."""
    ri_n = ri if ri_n == "same" else ri_n
    term = "" if not jumper else f"R{x}t {x}p {x}n {R_T}\n" if plain else f"R{x}t {x}p {x}tc {R_T}\nC{x}t {x}tc {x}n {C_T} ic={charged or 0}\n"
    return (f"R{x}p v33 {x}p {R_P}\nR{x}u v33 {x}n {R_NU}\nR{x}l {x}n 0 {R_NL}\n" + term
            + (f"R{x}ip {x}p 0 {ri}\n" if ri else "") + (f"R{x}in {x}n 0 {ri_n}\n" if ri_n else "")
            + f"B{x}y {x}yt 0 V = (v({x}p) - v({x}n)) > {VIT} ? 1 : ((v({x}p) - v({x}n)) < -{VIT} ? 0 : (v({x}y) > 0.5 ? 1 : 0))\nR{x}y {x}yt {x}y 100\nC{x}y {x}y 0 5p ic=1\n")


print("Lesson 19: the encoder ports")
note(f"from circuit.py, each pair: {R_T:.0f} ohm in series with {C_T * 1e9:.1f} nF across it through the jumper; + pulled to 3.3 V by {R_P / 1e3:.1f}k; - held by {R_NU / 1e3:.1f}k up and {R_NL / 1e3:.1f}k down; "
     f"capacitors from an encoder wire to ground: {ENC_CAPS or 'none'}. Supply switch: {R_ILIM / 1e3:.1f}k limit resistor, {C_OUT * 1e6:.0f} uF on its output, then {R_S} ohm to the connector")

# ================================================================ 1. levels
print("1. What reads as high and as low (by hand, then the same network in ngspice)")
VN = VCC * R_NL / (R_NU + R_NL)
RN = R_NU * R_NL / (R_NU + R_NL)


def levels(jumper, ri, drive=None, plain=False, ri_n="same"):
    """Hand, for a steady level: each wire as a voltage behind a resistance. The 120 ohm joins them only in the
    circuit as it was (plain): with its capacitor in series it carries no steady current. drive: volts forced on the + wire.
    ri, ri_n: the receiver's input resistance on the + and - wire, as in pair()."""
    ri_n = ri if ri_n == "same" else ri_n
    jumper = jumper and plain
    gp = 1 / R_P + (1 / ri if ri else 0)
    vp, rp = (VCC / R_P) / gp, 1 / gp
    gn = 1 / R_NU + 1 / R_NL + (1 / ri_n if ri_n else 0)
    vn, rn = (VCC / R_NU) / gn, 1 / gn
    if drive is not None:
        vp, rp = drive, 0.0
    return (vp - vn) * (R_T / (rp + rn + R_T) if jumper else 1.0)


TAU_T = (R_P + RN + R_T) * C_T                              # s: how fast the capacitor follows the bias with nothing plugged in
cases = [("nothing plugged in, jumper MADE (as the board leaves the factory)", True, None, None),
         ("nothing plugged in, jumper made, both receiver inputs at 4 kohm", True, RI_MIN, None),
         ("nothing plugged in, jumper CUT", False, None, None),
         ("nothing plugged in, jumper cut, both receiver inputs at 4 kohm", False, RI_MIN, None),
         (f"jumper cut, TTL low {TTL_LO} V", False, RI_MIN, TTL_LO), (f"jumper cut, TTL high {TTL_HI} V", False, RI_MIN, TTL_HI),
         ("jumper cut, a 5 V output high", False, RI_MIN, 5.0)]
body = "V33 v33 0 3.3\n"
for i, (_, jumper, ri, drive) in enumerate(cases):
    body += pair(f"c{i}", jumper, ri) + (f"Vd{i} c{i}p 0 {drive}\n" if drive is not None else "") + f"Bd{i} d{i} 0 V = v(c{i}p) - v(c{i}n)\n"
body += pair("old", True, None, plain=True) + "Bdold dold 0 V = v(oldp) - v(oldn)\n"                # the planted case: the circuit as it was
# nothing plugged in, the two inputs of a pair NOT equal: RX p5 gives no maximum and no matching (finding 30 of the
# claims audit, 2026-12-10). Open is the limit of "no maximum".
UNEQUAL = [(j, rp_, rn_) for j in (True, False) for rp_, rn_ in ((RI_MIN, RI_TYP), (RI_TYP, RI_MIN), (RI_MIN, None))]
for i, (j, rp_, rn_) in enumerate(UNEQUAL):
    body += pair(f"u{i}", j, rp_, ri_n=rn_) + f"Bdu{i} du{i} 0 V = v(u{i}p) - v(u{i}n)\n"
dc = simulate("levels", body, [f"v(d{i})" for i in range(len(cases))] + ["v(dold)"] + [f"v(du{i})" for i in range(len(UNEQUAL))], 20 * TAU_T, TAU_T / 200)    # long enough for the capacitors to settle
vid = {}
for i, (name, jumper, ri, drive) in enumerate(cases):
    hand, sim = levels(jumper, ri, drive), float(dc[f"d{i}"][-1])
    vid[i] = sim
    reads = "HIGH" if sim > VIT else "LOW" if sim < -VIT else "UNDEFINED"
    agree = close(sim, hand, 0.01)
    want = "LOW" if drive == TTL_LO else "HIGH"
    if i == 0:
        report(agree and reads == want, f"{name}: by hand {hand * 1e3:+.0f} mV between the wires, simulated {sim * 1e3:+.0f} mV (within 1 %): {reads}. The receiver needs {VIT * 1e3:.0f} mV. "
               f"The {C_T * 1e9:.1f} nF in series with the {R_T:.0f} ohm carries no steady current, so the wires sit where the bias puts them, as if the jumper were cut")
    else:
        report(agree and reads == want, f"{name}: by hand {hand * 1e3:+.0f} mV, simulated {sim * 1e3:+.0f} mV (within 1 %): {reads}")
ri_txt = lambda r: "open" if r is None else f"{r / 1e3:.0f}k"
u_rows, u_ok = [], True
for i, (j, rp_, rn_) in enumerate(UNEQUAL):
    hand, sim = levels(j, rp_, ri_n=rn_), float(dc[f"du{i}"][-1])
    reads = "HIGH" if sim > VIT else "LOW" if sim < -VIT else "UNDEFINED"
    u_ok &= close(sim, hand, 0.01) and reads == "HIGH"
    u_rows.append(f"jumper {'made' if j else 'cut'}, + {ri_txt(rp_)} / - {ri_txt(rn_)}: by hand {hand * 1e3:+.0f} mV, simulated {sim * 1e3:+.0f} mV, {reads}")
vp_worst = VCC * RI_MIN / (R_P + RI_MIN)
report(u_ok, f"NOTHING PLUGGED IN, THE TWO INPUTS OF A PAIR UNEQUAL (RX p5 gives {RI_MIN / 1e3:.0f}k least and {RI_TYP / 1e3:.0f}k typical, no maximum and no matching): " + "; ".join(u_rows)
       + f" (each within 1 %; asked: HIGH). The worst is the + input at its least and the - input open: + at {VCC} x {RI_MIN / 1e3:.0f} / ({R_P / 1e3:.1f} + {RI_MIN / 1e3:.0f}) = {vp_worst:.2f} V against - at {VN:.2f} V. "
       f"Loading both wires equally, the case run until this line was added, pulls the - wire down too and hides this")
hand_old, sim_old = levels(True, None, None, plain=True), float(dc["dold"][-1])
report(close(sim_old, hand_old, 0.01) and abs(sim_old) < VIT,
       f"THE CHECK CAN FAIL (planted): the pair as it was until 2026-12-10, a plain {R_T:.0f} ohm across it: by hand {hand_old * 1e3:+.0f} mV, simulated {sim_old * 1e3:+.0f} mV (within 1 %): UNDEFINED, "
       f"under the receiver's {VIT * 1e3:.0f} mV. Its fail-safe is promised for open inputs only (RX p8). This line passes when the model shows that fault")
# an encoder that was holding the pair LOW is unplugged: how long until the pair reads high, and does it get there in one step
v0 = -DIFF_V
unplug = simulate("unplug", "V33 v33 0 3.3\n" + pair("a", True, None, charged=v0).replace("ic=1", "ic=0") + "Bd d 0 V = v(ap) - v(an)\n", ["v(d)", "v(ay)"], 6 * TAU_T, TAU_T / 2000)
v_end = VCC - VN
t_high_hand = TAU_T * math.log((v_end - v0) * (R_P + RN) / (R_P + RN + R_T) / (v_end - VIT))
k_hi = np.flatnonzero(unplug["ay"] > 0.5)
t_high = float(unplug["t"][k_hi[0]]) if len(k_hi) else float("nan")
edges = int(np.sum(np.abs(np.diff((unplug["ay"] > 0.5).astype(int)))))
report(close(t_high, t_high_hand, 0.1) and edges == 1,
       f"an encoder holding a pair LOW ({v0:+.0f} V between the wires: ALLOWANCE) is unplugged, jumper made: the capacitor lets go through the bias, ({R_P / 1e3:.1f}k + {RN / 1e3:.2f}k + {R_T:.0f}) x "
       f"{C_T * 1e9:.1f} nF = {TAU_T * 1e6:.0f} us. By hand the pair reads high {t_high_hand * 1e6:.0f} us later; simulated {t_high * 1e6:.0f} us (within 10 %), in one step ({edges} edge at the receiver's output)")
note(f"an open-collector encoder is the \"nothing plugged in, jumper cut\" case when it lets go, and pulls the + wire to ground when on: {(0 - VN) * 1e3:+.0f} mV, LOW")
note(f"so an absent encoder reads HIGH on A, B and Z, jumper made or cut: steady, but the FPGA cannot tell it from an encoder standing still")
prop = (330.0, 680.0, 680.0)
gp_, gn_ = 1 / prop[0], 1 / prop[1] + 1 / prop[2]
vid_prop = (VCC - VCC / prop[1] / gn_) * R_T / (prop[0] + 1 / gn_ + R_T)
note(f"THE CHANGE NOT TAKEN (by hand): a stiffer bias on a plain {R_T:.0f} ohm, + pulled up by {prop[0]:.0f} ohm, - held by {prop[1]:.0f} over {prop[2]:.0f} ohm, gives {vid_prop * 1e3:.0f} mV: over 200 mV, "
     f"but only just, for {VCC / (prop[1] + prop[2]) * 1e3 + (VCC - VN) / (prop[0] + R_T + 340) * 1e3:.1f} mA a pair all the time, and an open-collector encoder would have to sink {VCC / prop[0] * 1e3:.0f} mA. "
     f"The capacitor costs no current and leaves the bias as it was")

# ---- the audit of 2026-12-10, finding 1: a SINGLE-ENDED encoder (0 to 5 V on the + wire) with the jumper MADE
# The 4.7 nF carries each edge onto the - wire, which only 2.35 kohm holds, so the difference keeps its OLD sign until the
# capacitor has recharged through (120 + 2350) ohm. By hand: the - wire jumps 5 V x 2350 / 2470; the difference crosses
# +0.2 V after tau x ln(jump / (5 - 1.65 - 0.2)) on a rising edge and -0.2 V after tau x ln(jump / (1.65 - 0.2)) on a falling one.
r_hold = 1 / (1 / R_NU + 1 / R_NL)
tau_se, jump = (R_T + r_hold) * C_T, 5.0 * r_hold / (R_T + r_hold)
late_hand = (tau_se * math.log(jump / (5.0 - VN - VIT)), tau_se * math.log(jump / (VN - VIT)))
se = simulate("single_jumper_made", f"Vsup v33 0 {VCC}\n" + pair("s", True, charged=-VN) + "Vs sp 0 PULSE(0 5 100u 10n 10n 500u 1m)\n", ["v(sp)", "v(sn)", "v(sy)"], 1.2e-3, 5e-8)
late_sim = (float(se["t"][(se["t"] > 100e-6) & (se["sy"] > 0.5)][0]) - 100e-6, float(se["t"][(se["t"] > 600e-6) & (se["sy"] < 0.5)][0]) - 600e-6)
quarter = 1 / (4 * 2048 * 800 / 60)
report(close(late_sim[0], late_hand[0], 0.1) and close(late_sim[1], late_hand[1], 0.1),
       f"single-ended 0 to 5 V, jumper MADE (the audit's finding 1): the receiver sees a rising edge {late_sim[0] * 1e6:.1f} us late and a falling edge {late_sim[1] * 1e6:.1f} us late "
       f"(by hand {late_hand[0] * 1e6:.1f} and {late_hand[1] * 1e6:.1f} us, within 10 %; tau = {tau_se * 1e6:.1f} us); the - wire swings to {float(se['sn'].max()):.1f} and {float(se['sn'].min()):.1f} V, inside the receiver's +-7 V. "
       f"The two differ by {(late_sim[1] - late_sim[0]) * 1e6:.0f} us: a quarter period of a 2048-line encoder is {quarter * 1e6:.0f} us at 800 rpm, so it reads by hand and LOSES COUNTS AT SPEED")
JUMPERS = {lib for _, _, lib, _, _, _, _, n_ in circuit.PARTS if "termination jumper" in n_}
report(JUMPERS == {"Jumper:SolderJumper_2_Open"}, f"so the jumpers are OPEN as the board is delivered ({sorted(JUMPERS)}): a single-ended encoder then works with nothing done, and a differential one whose "
       "builder forgets to bridge them has no end resistor, which still reads on a short cable. This line FAILED on the board as drawn until the audit (jumpers made)")

# ================================================================ 2. speed
print("2. How fast an encoder may be")
src16 = (ROOT / "sim/16_identify/run.py").read_text()
motors = []
for name, rest in re.findall(r'^\s*\("([^"]+)",([^\n]+)\),\s*$', src16[src16.index("MOTORS = ["):src16.index("]\n", src16.index("MOTORS = ["))], re.M):
    f = [x.strip() for x in rest.split(",")]
    kt = eval(f[3], {"KT_PER_KV": KT_PER_KV})
    motors.append((name, KT_PER_KV / kt * VBUS))
assert len(motors) == 5, "sim/16_identify/run.py no longer has the five motors this lesson reads"
LINES = CPR // 4
state_diff = TQ + 2 * T_SKEW
f_diff = 1 / (4 * state_diff)
tau = R_P * C_CABLE
v_low = VCC * R_OC / (R_OC + R_P)
t_up_hand = tau * math.log((VCC - v_low) / (VCC - (VN + VIT)))
t_dn_hand = R_OC * C_CABLE * math.log(VCC / (VN - VIT))
f_oc = 1 / (4 * (TQ + t_up_hand - t_dn_hand))


def quadrature(name, freq):
    period = 1 / freq
    body = "V33 v33 0 3.3\n"
    for x, delay in (("a", 0.0), ("b", period / 4)):
        body += (pair(x, False) + f"C{x} {x}p 0 {C_CABLE}\nV{x}d {x}d 0 PULSE(1 0 {delay + period / 2} 1n 1n {period / 2} {period})\nS{x} {x}p 0 {x}d 0 OC\n")
    body += f".model OC SW(vt=0.5 vh=0.1 ron={R_OC} roff=1g)\n.ic v(ap)=0 v(bp)=0\n"
    return simulate(name, body, ["v(ap)", "v(ay)", "v(by)"], 4 * period, min(period / 2000, 2e-9))


def shortest_state(run, after):
    """The shortest quarter step the receiver hands on, and whether every step goes the same way round."""
    a, b, t = run["ay"] > 0.5, run["by"] > 0.5, run["t"]
    code = np.array([0, 1, 3, 2])[a.astype(int) * 2 + b.astype(int)]          # position in the cycle 00, 01, 11, 10
    k = np.flatnonzero((np.diff(code) != 0) & (t[1:] > after))
    ways = set(((code[k + 1] - code[k]) % 4).tolist())
    return float(np.min(np.diff(t[k]))), len(ways) == 1


slow_run, fast_run = quadrature("oc_slow", 0.8 * f_oc), quadrature("oc_fast", 1.25 * f_oc)
edge = quadrature("oc_edge", f_oc / 4)
k_up = np.flatnonzero((edge["t"] > 2 / f_oc) & (edge["ay"] > 0.5))[0]
t_up = float(edge["t"][k_up]) - 2 / f_oc
report(close(t_up, t_up_hand, 0.05), f"open-collector, jumper cut, {C_CABLE * 1e12:.0f} pF of cable (ALLOWANCE): the pull-up brings the wire back with {R_P / 1e3:.1f}k x {C_CABLE * 1e12:.0f} pF = {tau * 1e6:.2f} us, "
       f"and the receiver reads high once it is {VIT} V over the - wire's {VN:.2f} V: by hand {tau * 1e6:.2f} us x ln(3.3 / {VCC - VN - VIT:.2f}) = {t_up_hand * 1e6:.2f} us late; simulated {t_up * 1e6:.2f} us "
       f"(within 5 %). The edge down is {t_dn_hand * 1e9:.0f} ns. So every high is {(t_up_hand - t_dn_hand) * 1e6:.2f} us short")
want_s, want_f = 1 / (4 * 0.8 * f_oc) - (t_up_hand - t_dn_hand), 1 / (4 * 1.25 * f_oc) - (t_up_hand - t_dn_hand)
(got_s, way_s), (got_f, way_f) = shortest_state(slow_run, 1 / (0.8 * f_oc)), shortest_state(fast_run, 1 / (1.25 * f_oc))
report(close(got_s, want_s, 0.1) and got_s > TQ and way_s and not way_f,
       f"the FPGA needs each quarter step to last one {TQ * 1e9:.1f} ns clock. By hand that is reached at 1 / (4 x ({TQ * 1e9:.0f} ns + {(t_up_hand - t_dn_hand) * 1e6:.2f} us)) = {f_oc / 1e3:.0f} kHz. "
       f"Simulated at 0.8 of that: the shortest quarter step is {got_s * 1e9:.0f} ns (by hand {want_s * 1e9:.0f}, within 10 %), and every step goes the same way round. At 1.25 of it A's late edge comes after B's: "
       f"the steps {'still go one way (NOT as the hand sum says)' if way_f else 'no longer go one way round, so the FPGA counts backwards for part of each turn'} "
       f"(by hand the quarter step would be {want_f * 1e9:.0f} ns: less than nothing)")
note(f"differential, jumper made: no RC at all. The receiver's edges may differ by {T_SKEW * 1e9:.0f} ns, and so may two channels (RX p6): a quarter step of {TQ * 1e9:.0f} + 2 x {T_SKEW * 1e9:.0f} ns "
     f"= {state_diff * 1e9:.0f} ns, {f_diff / 1e6:.1f} MHz (BY HAND ONLY, not a check: it follows from two constants). The FPGA's clock and the receiver's skew together set this limit. "
     f"The chip's maximum operating frequency is 32 MHz TYPICAL, with no minimum given (RX p6 table 6.6; p1 \"switching rates up to 32 MHz\"). The line below compares it with the motors")
note(f"what that means for the five motors of lesson 16, at their no-load speed on {VBUS} V, with the {LINES}-line encoder quad_enc.v is set for ({CPR} counts a turn; A PLACEHOLDER, none is chosen):")
all_diff = True
for name, rpm in motors:
    f = LINES * rpm / 60
    all_diff &= f < f_diff
    note(f"  {name[:44]:44s} {rpm:6.0f} rpm: {f / 1e3:5.0f} kHz. Differential: {'yes' if f < f_diff else 'NO'}. Open-collector on 2 m: {'yes' if f < f_oc else 'NO'} "
         f"(at most {int(f_oc * 60 / rpm)} lines; or {int(f_oc * 60 / LINES):d} rpm with {LINES})")
report(all_diff, f"a differential {LINES}-line encoder is within the limit on all five motors. An open-collector one is not, on the fast ones: this is a limit to know when the encoder is chosen, not a fault")

# ================================================================ 3. the encoder's ground moving against the board's
print("3. The encoder's ground shifting against the board's (a \"common-mode\" step)")


def shift(name, steps, differential):
    pts = "0 0 " + " ".join(f"{(i + 1) * 20e-6} {a} {(i + 1) * 20e-6 + 1e-6} {b}" for i, (a, b) in enumerate(steps))
    if differential:
        body = ("V33 v33 0 3.3\n" + pair("a", True, 17e3) + f"Vcm cm 0 PWL({pts})\nVhi hi cm {2.5 + DIFF_V / 2}\nVlo lo cm {2.5 - DIFF_V / 2}\nRdp hi ap {DIFF_R}\nRdn lo an {DIFF_R}\n")
    else:
        body = "V33 v33 0 3.3\n" + pair("a", False, RI_MIN).replace("ic=1", "ic=0") + f"Vcm cm 0 PWL({pts})\nVlo lo cm {TTL_LO}\nRdp lo ap 1\n"
    return simulate(name, body + "Bd d 0 V = v(ap) - v(an)\n", ["v(cm)", "v(ap)", "v(an)", "v(d)", "v(ay)"], (len(steps) + 1) * 20e-6, 2e-8)


up_most, down_most = VIC - (2.5 + DIFF_V / 2), -VIC - (2.5 - DIFF_V / 2)
cm = shift("shift_diff", [(0, up_most), (up_most, down_most)], True)
vid_edge = DIFF_V * R_T / (R_T + 2 * DIFF_R)                 # just after an edge: the 120 ohm is across the pair


def steady(shift_v, ri=17e3):
    """Hand: the steady voltage between the wires with the driver on, its ground shifted. No current in the 120 ohm."""
    hi, lo = shift_v + 2.5 + DIFF_V / 2, shift_v + 2.5 - DIFF_V / 2
    vp = (hi / DIFF_R + VCC / R_P) / (1 / DIFF_R + 1 / R_P + 1 / ri)
    vn = (lo / DIFF_R + VCC / R_NU) / (1 / DIFF_R + 1 / R_NU + 1 / R_NL + 1 / ri)
    return vp - vn


vid_hand = min(steady(0), steady(up_most), steady(down_most))
settled = cm["t"] > 10e-6                                    # the capacitor starts empty in this run and charges in 4 x (120 + 40) ohm x 4.7 nF = 3 us
pins = (float(min(cm["ap"].min(), cm["an"].min())), float(max(cm["ap"].max(), cm["an"].max())))
report(close(float(cm["d"][settled].min()), vid_hand, 0.08) and cm["d"].min() > 0.95 * vid_edge and cm["ay"].min() > 0.5 and pins[0] >= -VIC - 0.01 and pins[1] <= VIC + 0.01,
       f"differential (2 V behind 20 ohm a wire, around 2.5 V: ALLOWANCE): just after an edge the {R_T:.0f} ohm is across the pair, {DIFF_V} x {R_T:.0f} / ({R_T:.0f} + 2 x {DIFF_R:.0f}) = {vid_edge:.2f} V; "
       f"once the capacitor has charged it carries nothing and by hand {vid_hand:.2f} V is left at the worst of the three ground levels (the bias pulls a little on each wire). Simulated, "
       f"stepping the encoder's ground to {up_most:+.1f} V and to {down_most:+.1f} V in a microsecond: never under {cm['d'][settled].min():.2f} V once charged (within 8 %), never under "
       f"{cm['d'].min():.2f} V at all, the output never moves, the pins stay within {pins[0]:+.1f} to {pins[1]:+.1f} V. The receiver allows -7 to +7 V (RX p4): so the ground may shift "
       f"{down_most:+.1f} to {up_most:+.1f} V with this driver")
VN_LOADED = (VCC / R_NU) / (1 / R_NU + 1 / R_NL + 1 / RI_MIN)                # the - wire with the receiver's input at its lowest resistance
margin = VN_LOADED - VIT - TTL_LO
se = shift("shift_single", [(0, 0.85 * margin), (0.85 * margin, 1.15 * margin)], False)
k1, k2 = np.searchsorted(se["t"], 39e-6), np.searchsorted(se["t"], 59e-6)
report(se["d"][k1] < -VIT and se["d"][k2] > -VIT, f"single-ended, jumper cut: no such protection. The - wire sits at {VN:.2f} V, or {VN_LOADED:.2f} V if the receiver's input is at its lowest 4 kohm. A TTL low of {TTL_LO} V reads low until the "
       f"encoder's ground is {VN_LOADED:.2f} - {VIT} - {TTL_LO} = {margin:.2f} V above the board's (by hand). Simulated: surely low at {0.85 * margin:.2f} V ({se['d'][k1] * 1e3:.0f} mV between the wires), NO LONGER SURELY LOW at {1.15 * margin:.2f} V ({se['d'][k2] * 1e3:.0f} mV). A single-ended encoder needs a short cable and a good ground")

# ================================================================ 4. the supply
print("4. The encoder's 5 V: its limit, and a short on it")
lim = (25230 / (R_ILIM / 1e3) ** 1.016, 23950 / (R_ILIM / 1e3) ** 0.977, 22980 / (R_ILIM / 1e3) ** 0.94)
book = next(each for what, _, each, _ in circuit.LOADS["+5V"] if what == "TPS2553")
report(close(lim[2], book, 0.01), f"the limit from {R_ILIM / 1e3:.1f}k (LIM p16-17, eq. 1 to 3): {lim[0]:.0f} mA at least, {lim[1]:.0f} typical, {lim[2]:.0f} at most; circuit.py's load sum counts {book:.0f} mA a port "
       f"(within 1 %). At {lim[0]:.0f} mA the switch drops {lim[0] * RDS_MAX:.0f} mV")


C5_THEN = 59e-6        # F on the 5 V rail until the audit of 2026-12-10 added two 22 uF at the module: the planted case keeps the circuit AS IT WAS


def short(name, henries, ohms, series=R_S, C5=C5):
    """A short at the connector's 5 V pin. series: the resistor between the switch's output (with its capacitor) and that pin."""
    body = (f"C5 v5 c5 {C5} ic=5\nR5 c5 0 3m\nCo out co {C_OUT} ic=5\nRo co 0 3m\nRs out pin {series + 1e-6}\n"
            f"Vlim lim 0 PWL(0 0 {1e-6 + T_IOS} 0 {1e-6 + T_IOS + 1e-8} 1)\n"
            f"Bsw v5 out I = v(lim) > 0.5 ? min({lim[2] / 1e3}, (v(v5) - v(out)) / {RDS}) : (v(v5) - v(out)) / {RDS}\n"
            f"Vsh sh 0 PWL(0 0 1e-6 0 {1e-6 + 1e-8} 1)\nSsh pin x sh 0 SH\n.model SH SW(vt=0.5 vh=0.1 ron={ohms} roff=1g)\nLsh x 0 {henries} ic=0\n")
    return simulate(name, body, ["v(v5)", "v(out)", "i(Lsh)"], 8e-6, 2e-9)


near, far = short("short_near", 20e-9, 0.01), short("short_far", 1e-6, 0.2)
old_near = short("short_near_old", 20e-9, 0.01, series=0.0, C5=C5_THEN)                     # the planted case: the circuit as it was
dip_near, dip_far, dip_old = 5 - float(near["v5"].min()), 5 - float(far["v5"].min()), 5 - float(old_near["v5"].min())
hand_ceiling = 5 * (1 - math.exp(-T_IOS / ((RDS + R_S) * C5)))             # the plain sum: the rail's capacitors through both resistances, the port's own capacitor left out


def two_caps(t):
    """Hand: the rail's capacitors, the switch's resistance, the port's own capacitor, then the series resistor into
    a short. Two capacitors and two resistors: the rail's voltage is the sum of two decays. Returns the volts lost."""
    a, b, g = 1 / (RDS * C5), 1 / (RDS * C_OUT), 1 / (R_S * C_OUT)
    root = math.sqrt((a + b + g) ** 2 - 4 * a * g)
    l1, l2 = (-(a + b + g) + root) / 2, (-(a + b + g) - root) / 2
    return 5 - 5 * (l2 * math.exp(l1 * t) - l1 * math.exp(l2 * t)) / (l2 - l1)


hand_near = two_caps(T_IOS)
hand_old = 5 * (1 - math.exp(-T_IOS / (RDS * C5_THEN)))
i_far = 5 / (RDS + R_S + 0.2)
tau_far = 1e-6 / (RDS + R_S + 0.2)
q_far = i_far * (T_IOS - tau_far * (1 - math.exp(-T_IOS / tau_far)))
hand_far = q_far / C5
report(close(dip_far, hand_far, 0.3) and 5 - dip_far > 4.5,
       f"a short at the encoder, 2 m of cable away (1 uH, 0.2 ohm: ALLOWANCE): the cable's inductance and the {R_S} ohm hold the current back for the 2 us the switch needs. By hand "
       f"{q_far * 1e6:.1f} uC leave the 5 V rail's {C5 * 1e6:.0f} uF: {hand_far * 1e3:.0f} mV; simulated {dip_far * 1e3:.0f} mV (within 30 %: the port's own {C_OUT * 1e6:.0f} uF feeds the short first, "
       f"which the hand sum leaves out). The rail holds")
report(close(dip_near, hand_near, 0.25) and dip_near < hand_ceiling and 5 - dip_near > MODULE_MIN,
       f"A DEAD SHORT AT THE CONNECTOR'S PINS (20 nH, 10 milliohm: ALLOWANCE): for 2 us the switch's {RDS * 1e3:.0f} milliohm and the {R_S} ohm resistor stand between the 5 V rail and the short: "
       f"{5 / (RDS + R_S):.0f} A at most. By hand, the rail's {C5 * 1e6:.0f} uF and the port's own {C_OUT * 1e6:.0f} uF (which now sits between the two resistances and gives its charge first) "
       f"as two decays: down {hand_near:.2f} V; simulated {dip_near:.2f} V, to {5 - dip_near:.2f} V (within 25 %, the tolerance this line had before the change). The plain sum without the port's "
       f"capacitor, 5 V x exp(-2 us / ({(RDS + R_S) * 1e3:.0f} milliohm x {C5 * 1e6:.0f} uF)), is a ceiling: {hand_ceiling:.2f} V. The module wants {MODULE_MIN} V at least: "
       f"{5 - dip_near - MODULE_MIN:.2f} V to spare. THIS IS THE PESSIMISTIC READING: the datasheet gives no figure for the current in those 2 us, and 2 us is typical, not a limit; if the switch "
       f"took 5 us, by hand the rail would fall to {5 - two_caps(5e-6):.2f} V")
report(close(dip_old, hand_old, 0.25) and 5 - dip_old < MODULE_MIN,
       f"THE CHECK CAN FAIL (planted): the port as it was until 2026-12-10, with no resistor after the switch: by hand down {hand_old:.2f} V, simulated {dip_old:.2f} V, to {5 - dip_old:.2f} V "
       f"(within 25 %): UNDER the module's {MODULE_MIN} V. This line passes when the model shows that fault")
T_HOT = 125.0                                             # C: the top of LIM p6's range for the 135 milliohm
R_S_HOT = R_S * (1 + R_S_TOL) * (1 + R_S_TCR * (T_HOT - 25))  # the 0.27 ohm at its most, at the same 125 C (CRL p1)
drops = {ma: ma * 1e-3 * (RDS_HOT + R_S_HOT) for ma in (50, 200, lim[0], lim[2])}
drop_25 = lim[2] * 1e-3 * (RDS_MAX + R_S)
watts = (lim[2] * 1e-3) ** 2 * R_S
# THE 4.75 V PART (2026-12-10, ../../board/decisions.md 42 s): the owner decides it. It prints OPEN, not PASS, only while
# circuit.OPEN carries it with these numbers; the resistor's watts must still pass. Without that entry the line fails as before.
volts_open = any("encoder" in o and "4.75 V" in o for o in circuit.OPEN)
volts_ok = 5 - drops[lim[2]] > 4.75
if not volts_ok and volts_open and watts < R_S_WATTS / 2:
    print("OPEN  the next line's 4.75 V is short: circuit.OPEN has it for the owner (options there). It is printed as it was:")
report(watts < R_S_WATTS / 2 and (volts_ok or volts_open),
       f"WHAT THE {R_S} ohm COSTS (by hand), at the most each part may have from -40 to {T_HOT:.0f} C: the switch {RDS_HOT * 1e3:.0f} milliohm (LIM p6, DBV; {RDS_MAX * 1e3:.0f} at 25 C) and the "
       f"resistor {R_S_HOT:.4f} ohm ({R_S} + {R_S_TOL:.0%} + {R_S_TCR * 1e6:.0f} ppm/C x {T_HOT - 25:.0f} C, CRL p1). The encoder's supply is lower by "
       + ", ".join(f"{d * 1e3:.0f} mV at {ma:.0f} mA" for ma, d in drops.items())
       + f" (the last two are the limit, least and most). From an exact 5 V that leaves {5 - drops[lim[2]]:.3f} V at the most the limit lets through ({5 - drop_25:.3f} V with the 25 C figures and "
       f"the resistor exact); asked: 4.75 V, a 5 V part's usual least (ALLOWANCE: no encoder is chosen, and the 5 V regulator's own tolerance is not in this sum). "
       f"In the limit the resistor takes {watts * 1e3:.0f} mW of its {R_S_WATTS} W (CRL p1; asked: under half)")
note(f"the other port's encoder sees the same dip through its own switch; nothing tells the FPGA (the switch's FAULT pin is left open, circuit.py)")

# ================================================================ the plot
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
ax = axes[0][0]
k = edge["t"] > 1.9 / f_oc
ax.plot((edge["t"][k] - 2 / f_oc) * 1e6, edge["ap"][k], label="+ wire")
ax.plot((edge["t"][k] - 2 / f_oc) * 1e6, edge["ay"][k] * 3.3, label="receiver output")
ax.axhline(VN + VIT, color="grey", linestyle=":"); ax.set_xlim(-0.5, 4 * t_up_hand * 1e6)
ax.set_title("Open-collector encoder letting go: the pull-up against the cable", fontsize=9); ax.set_xlabel("time, us"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[0][1]
for r, lab in ((slow_run, "0.8 x the limit"), (fast_run, "1.25 x the limit")):
    ax.plot(r["t"] * 1e6, r["ay"] + (0 if r is slow_run else 2.5), label=f"A, {lab}"); ax.plot(r["t"] * 1e6, r["by"] + (1.2 if r is slow_run else 3.7), label=f"B, {lab}")
ax.set_title("Receiver outputs either side of the open-collector limit", fontsize=9); ax.set_xlabel("time, us"); ax.set_yticks([]); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[1][0]
ax.plot(cm["t"] * 1e6, cm["cm"], label="encoder's ground"); ax.plot(cm["t"] * 1e6, cm["ap"], label="+ pin"); ax.plot(cm["t"] * 1e6, cm["an"], label="- pin"); ax.plot(cm["t"] * 1e6, cm["ay"], label="output")
ax.axhline(VIC, color="red", linestyle=":"); ax.axhline(-VIC, color="red", linestyle=":")
ax.set_title("Differential encoder, its ground stepped", fontsize=9); ax.set_xlabel("time, us"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[1][1]
ax.plot(near["t"] * 1e6, near["v5"], label="5 V rail, short at the connector"); ax.plot(far["t"] * 1e6, far["v5"], label="5 V rail, short at the encoder")
ax.axhline(MODULE_MIN, color="red", linestyle=":"); ax.text(0.1, MODULE_MIN + 0.03, "the module's least", fontsize=7)
ax2 = ax.twinx(); ax2.plot(near["t"] * 1e6, near["lsh"], color="tab:green", linewidth=0.6); ax2.set_ylabel("short current at the connector, A (green)")
ax.set_title("A short on one encoder's 5 V", fontsize=9); ax.set_xlabel("time, us"); ax.set_ylabel("V"); ax.legend(fontsize=7, loc="lower right"); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(HERE / "encoder_ports.png", dpi=110)
print("      plot: encoder_ports.png")
sys.exit(0 if ok else 1)
