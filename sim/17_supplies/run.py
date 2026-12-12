#!/usr/bin/env python3
"""Lesson 17: the three supply rails. Do they start, hold their voltage, and carry the load?

The board makes its rails in three steps, each a "buck" regulator (a switch and a coil that turn a higher voltage into
a lower one with little loss):   battery bus -> 12 V (LM5164) -> 5 V (TPS62933) -> 3.3 V (TLV62569P).
board/dual/circuit.py, block 3, draws them; until this lesson nothing of the block was simulated. Every part value below
is read from circuit.py when this script runs, so the lesson follows the circuit.

WHAT IS SIMULATED. TI publishes no open SPICE model of these three chips that ngspice can read, so each regulator is a
BEHAVIOURAL MODEL: a handful of ideal pieces (two switches, comparators, timers, a latch), each following one sentence
or one row of the datasheet. The pages are beside each figure below. The coils, capacitors and resistors around each
chip are the ones circuit.py draws. Three kinds of run:

  chain   the 12 V and the 5 V regulator together, switching, from a dead battery bus: start-up, then both encoder
          cables shorted at once (the worst step the 5 V rail sees), then steady running at that load. The 3.3 V
          regulator is in this run as an AVERAGED model (a current source that follows the same error amplifier,
          start level and soft start, without the 1.5 MHz switching): with all three switching the run took six
          minutes;
  sweep   the same chain already running, both encoder cables shorted, the 12 V chip given its LOWEST limits, and
          the module's current raised steadily until a rail gives up. The module's current is an ASSUMPTION in
          circuit.py (Sipeed gives none), so this run says how much room the assumption has;
  line    the 12 V regulator alone, switching, at five battery voltages, 36 V to 63.9 V;
  fig19   the 3.3 V regulator alone, switching, repeating TI's own load-step picture: this keeps its model honest;
  own33   the 3.3 V regulator alone, switching, with this board's capacitors and this board's load step.

Each figure is worked out by hand first, then measured from the simulation; the script fails (exit code 1) if the two
differ by more than the tolerance printed beside it, or if a datasheet rule is broken by the circuit as drawn.

Documents (pages are PDF pages; the files are in docs/datasheets, logged in board/datasheet-log.md):
  BK12 = TI LM5164, SNVSAU4D     BK5 = TI TPS62933, SLUSEA4D     BK3 = TI TLV62569, SLVSDG1C
  SRR, SRP70, SRP40 = Bourns SRR1208 (the 12 V coil since 2026-12-10; it was an SRN8040TA), SRP7028A, SRP4020TA

THE MODELS, sentence by sentence:
  12 V, LM5164: "constant on-time". The switch turns on when the feedback pin is below the reference (1.2 V, BK12 p5)
    and stays on for RON / (2.5 x VIN) microseconds (p12 eq. 11); it then stays off 50 ns at least (p13). The reference
    rises over 3 ms at the start (p12, 6.3.4). If the coil current passes the peak limit the switch turns off and stays
    off until the current has fallen below the valley limit (p12-13, 6.3.6). The lower switch opens when the coil
    current reaches zero (p11). Switch resistances 0.725 and 0.33 ohm (p5). The chip is taken to start when VIN passes
    6 V, its lowest working input (p4): its enable pin is joined to VIN and would allow 1.5 V (p5).
  5 V, TPS62933: fixed 500 kHz with RT open (BK5 p7), "peak current mode" (p16): each clock tick turns the switch on,
    and it turns off when the coil current reaches a level set by an error amplifier. The reference is the lower of
    0.8 V and the soft-start pin, which a 5.5 uA source charges (p7, p21 eq. 6). On above 3.6 V in, off below 3.3 V
    (p6). Peak limit 4.2 A least, 5 typical (p6); at light load the peak is never set below 0.75 A and ticks are
    skipped (p7, p18). Switches 76 and 32 milliohm (p6). THE ERROR AMPLIFIER'S INSIDE IS NOT PUBLISHED. It is modelled
    as a proportional-plus-integral stage set so that the loop's bandwidth is the 49.4 kHz TI measured on this same
    coil and 44 uF (p35 figure 10-7). That figure was taken at 24 V in and 3 A; ours is 12 V in.
  3.3 V, TLV62569: "adaptive off time with peak current control" (BK3 p6): on until the coil current reaches the
    error amplifier's level, then off for a time that makes the frequency about 1.5 MHz, taken as (1 - VOUT/VIN) / 1.5 MHz.
    It may stay on all the time when its input is too low ("100% duty cycle", p6). On above 2.4 V in (p4: 2.3 V
    falling, 0.1 V hysteresis); reference 0.6 V rising over 0.9 ms (p4). Peak limit 3 A least (p5). Switches 100 and
    60 milliohm (p5). At light load it skips pulses ("power save mode", p6); the peak of a pulse then is taken as
    0.6 A, READ BY EYE from the scope picture p12 figure 15. ITS ERROR AMPLIFIER IS NOT PUBLISHED EITHER: it is set so
    that the model repeats TI's own load-step picture (p12 figure 19: 0.8 A to 2 A gives a dip of about 0.1 V, by
    eye). Part 1 below runs that picture and fails if the model does not repeat it.

ALLOWANCES, with no datasheet behind them: the battery bus rises in 0.2 ms (the battery entry is not drawn yet); every
ceramic capacitor has 3 milliohm of series resistance and its PRINTED capacitance (a ceramic loses capacitance with
voltage across it; see --bias for the maker-curve runs); ambient 60 C for the heat sums; two encoders draw 50 mA
each in normal running (circuit.py's own guess).

NOT COVERED: switching losses (the model's switches change over in no time, so its efficiency is better than a real
chip's: the heat sums use TI's measured efficiency curves instead); part tolerances beyond the cases named; the
TPS62933's hiccup (after a 256 us overload it stops for 10.5 soft-start times, p25: the model simply stays in its
limit); the 100 ns delay of the LM5164's limit comparator (p13); the battery entry, and a bus that rises slowly or
bounces; radio noise; layout; temperature drift; whether the FPGA module minds the order or the speed at which its
rails rise (Sipeed's specification does not say); the capacitors' loss of capacitance with voltage.
"""
import concurrent.futures
import argparse
import math
import os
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
sys.path.insert(0, str(HERE / "../../board/dual"))
import circuit  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("--bias", choices=("printed", "typical", "low"), default="printed")
parser.add_argument("--out", type=pathlib.Path)
parser.add_argument("--refine", action="store_true", help="halve internal and output time steps")
parser.add_argument("--probe", choices=("base","slope20","slope40","extra12","extra5","both","both20"),
                    help="chain-only low-capacitance sensitivity, never a qualification run")
parser.add_argument("--steady", action="store_true",
                    help="isolate the loaded switching pattern with a warm start, requires --probe")
args = parser.parse_args()
if args.steady and not args.probe:
    parser.error("Warm start is only available for sensitivity probes")
if args.probe and args.bias != "low":
    parser.error("Use --bias low --out DIRECTORY for chain probes")
if args.refine and not args.out:
    parser.error("Use --out DIRECTORY for time step comparisons")
if args.bias!="printed" and not args.out:
    parser.error("Use --out DIRECTORY to keep the original decks")
if args.out:
    HERE = args.out.resolve()
    HERE.mkdir(parents=True, exist_ok=True)
print("Rail capacitance screen",args.bias)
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


def coil(n):
    """(henries, heating current, saturation current is not in the value: see SAT) from a value like 'SRR1208-680YL 68u 1.8A'."""
    m = re.search(r"\s([\d.]+)u\s+([\d.]+)A", NOTES[n])
    return float(m.group(1)) * 1e-6, float(m.group(2))


# Retained capacitance from page 2 maker plots at nominal DC voltage.
# The Murata 10 uF on the 12 V rail is an assumption (see README).
# A low case scales the curves by tolerance and temperature separately.
# These are sensitivity cases, not guarantees or start-up trajectories.
BIAS = {
    "+3V3": {"CC0603KRX7R9BB104": 1., "CC0603KRX7R8BB105": .97,
             "CC0805KKX7R7BB106": .77},
    "+5V": {"CC0603KRX7R9BB104": 1., "CC1210KKX7R8BB226": .90,
            "CC0805KKX7R6BB475": .62, "CC0805KKX7R7BB106": .55},
    "+12V": {"CC0603KRX7R9BB104": .95, "CC1210KKX7R0BB225": .94,
             "CC1210KKX7R8BB226": .46, "GRM21BZ71E106KE15L": .25,
             "CC0805KKX7R8BB105": .78},
}


def installed(net, value, footprint):
    import ceramics
    nominal = value_of(value)
    if args.bias=="printed":
        return nominal
    mpn = ceramics.select(value,footprint.split(":")[-1])
    fraction = BIAS[net][mpn]
    if args.bias=="low":
        fraction *= .9 * .85
        if mpn==ceramics.MURATA:
            fraction = 0.
    return nominal*fraction


def caps_on(net):
    return sum(installed(net,value,fp) for _, _, lib, value, fp, nets, _, _ in circuit.PARTS
               if lib == "Device:C" and set(nets.values()) == {net, "GND"})


# ---------------------------------------------------------------- the circuit's values, from circuit.py
RON = v("12 V regulator on-time")
A_TOP, A_BOT = v("12 V feedback, upper"), v("12 V feedback, lower")
RA, CA, CB = v("12 V ripple injection, resistor"), v("12 V ripple injection, capacitor"), v("12 V ripple injection, coupling")
B_TOP, B_BOT, CSS = v("5 V feedback, upper"), v("5 V feedback, lower"), v("5 V regulator soft start")
C_TOP, C_BOT, CFF = v("3.3 V feedback, upper"), v("3.3 V feedback, lower"), v("3.3 V feedback, feed-forward")
(L12, IRMS12), (L5, IRMS5), (L33, IRMS33) = coil("12 V regulator inductor"), coil("5 V regulator inductor"), coil("3.3 V regulator inductor")
C12, C5, C33 = caps_on("+12V"), caps_on("+5V"), caps_on("+3V3")
C33_REG = next(installed("+3V3",val,fp) for _,_,_,val,fp,_,_,note_ in circuit.PARTS
               if note_=="3.3 V regulator output")
LOAD33 = sum(n * each for _, n, each, _ in circuit.LOADS["+3V3"]) * 1e-3
MODULE_IO = next(n * each for what, n, each, _ in circuit.LOADS["+3V3"] if "module" in what) * 1e-3
ENC_LIMIT = next(each for what, _, each, _ in circuit.LOADS["+5V"] if what == "TPS2553") * 1e-3          # A, one port at its limit
ENC_PORTS = next(n for what, n, _, _ in circuit.LOADS["+5V"] if what == "TPS2553")
MODULE = next(n * each for what, n, each, _ in circuit.LOADS["+5V"] if "module" in what) * 1e-3          # A, ASSUMED in circuit.py
ENC_NORMAL = 0.05                                                                                          # A each: circuit.py's guess

# ---------------------------------------------------------------- datasheet figures (typical unless marked)
A_VREF, A_SS, A_TOFF = 1.2, 3e-3, 50e-9                # BK12 p5, p12, p13
A_PEAK, A_VALLEY = 1.5, 1.2                            # BK12 p6, typical
A_PEAK_MIN, A_PEAK_MAX, A_VALLEY_MIN = 1.25, 1.75, 0.95
A_RHS, A_RLS, A_VIN_MIN, A_TON_MIN = 0.725, 0.33, 6.0, 50e-9      # BK12 p5, p4
A_RATED = circuit.RATED["+12V"] * 1e-3
B_VREF, B_ISS, B_FSW = 0.8, 5.5e-6, 500e3              # BK5 p6, p7
B_ON, B_OFF = 3.6, 3.3                                 # BK5 p6
B_PEAK, B_PEAK_MIN, B_PEAK_MAX, B_PFM = 5.0, 4.2, 5.8, 0.75       # BK5 p6, p7
B_RHS, B_RLS, B_BW = 0.076, 0.032, 49.4e3              # BK5 p6; p35 figure 10-7
B_RATED = circuit.RATED["+5V"] * 1e-3
C_VREF, C_SS, C_FSW = 0.6, 0.9e-3, 1.5e6               # BK3 p4, p5
C_ON, C_OFF = 2.4, 2.3                                 # BK3 p4
C_PEAK_MIN, C_PSM = 3.0, 0.6                           # BK3 p5; p12 figure 15, by eye
C_RHS, C_RLS = 0.100, 0.060                            # BK3 p5
C_RATED = circuit.RATED["+3V3"] * 1e-3
DCR12, DCR5, DCR33 = 0.135, 0.054, 0.051               # ohm: SRR p1 (at most; the SRN8040TA drawn until 2026-12-10 was 0.205); SRP70 p1; SRP40 p1 (typical)
SAT12, SAT5, SAT33 = 2.60, 8.0, 6.0                    # A: SRR p1 (typical, inductance down 10 %; the SRN8040TA's was 1.75 A, down 30 %); SRP70 p1 and SRP40 p1 (down 20 %)
SAT12_OLD = 1.75                                       # A: the coil this lesson found at fault (SRN p1)
assert "SRR1208-680YL" in NOTES["12 V regulator inductor"], "the 12 V coil is no longer the one whose figures are typed here"
ESR = 0.003                                            # ohm: ALLOWANCE
ETA12, ETA5, ETA33 = 0.91, 0.95, 0.95                  # read BY EYE: BK12 p7 figure 5-2 (48 V, 0.75 A); BK5 p35 figure 10-2 (12 V, 1.5 A); BK3 p11 figure 9 (5 V, 0.15 A)
THETA12, THETA5, THETA33 = 43.4, 60.2, 106.2           # C/W junction to air: BK12 p5; BK5 p6 (on TI's own board); BK3 p4 (DDC)
TJ_MAX, T_AMBIENT = 150.0, 60.0                        # C: the three datasheets' limit (BK12 p4, BK5 p5, BK3 p4); ALLOWANCE
VBAT = (36.0, 44.4, 50.4, 60.3, 63.9)                  # V: 12 cells at 3.0 V (assumed "empty", as lesson 07), at 3.7 V, full, the
#                                                        over-voltage trip (circuit.py, lesson 13) and that trip at its latest
VFULL = 50.4

# the error amplifiers (see the docstring: neither is published)
B_KP = 2 * math.pi * B_BW * 44e-6 / (B_VREF / 5.0)     # A per V: the loop crosses 0 dB at B_BW with TI's 44 uF
B_KI = B_KP * 2 * math.pi * B_BW / 5
C_KP, C_KI = 45.0, 45.0 * 2 * math.pi * 30e3           # set against BK3 p12 figure 19: part 1 checks it


# ---------------------------------------------------------------- the netlist
def latch(name, set_, reset):
    return (f"B{name} {name}t 0 V = ({set_}) ? 1 : (({reset}) ? 0 : (v({name}) > 0.5 ? 1 : 0))\n"
            f"R{name} {name}t {name} 100\nC{name} {name} 0 10p ic=0\n")


def zero_current(p):
    # Keep the nominal legacy deck as a control. In DCM the self-sensing
    # behavioral voltage source could chatter until ngspice aborted, even
    # with a smoothed current threshold. For bias studies use a switch
    # with memory. It sets near -0.45 mA, retains its state at zero and
    # resets on the next high command. Filter the detector on a 1 ns RC.
    # This regularization is a model assumption, not a chip specification.
    if args.bias == "printed":
        return latch(f"{p}zc", f"v({p}q) < 0.5 && i(V{p}i) < 0", f"v({p}q) > 0.5")
    return (f"B{p}zc {p}zct 0 V = 0.5+0.5*tanh(-1000*i(V{p}i)-1)-2*v({p}q)\n"
            f"R{p}zc {p}zct {p}zs 100\nC{p}zc {p}zs 0 10p ic=0\n"
            f"V{p}one {p}one 0 1\nS{p}det {p}one {p}zc {p}zs 0 S{p}z OFF\n"
            f".model S{p}z SW(vt=0 vh=0.25 ron=1 roff=10meg)\nR{p}det {p}zc 0 1k\n")


def power_stage(p, vin, out, rhs, rls, henries, dcr, farads, vout0, i0):
    """Two switches, the lower one opening when the coil current reaches zero, the coil and the output capacitors.
    The upper switch follows its command about 5 ns late, and the lower one closes only once the upper is fully open,
    so the two are never closed together: without that gap the model lost a quarter of an amp to a short across its
    own input (found while building this lesson)."""
    return (f"B{p}qh {p}qht 0 V = v({p}q) > 0.5 ? 1 : 0\nR{p}qh {p}qht {p}qh 100\nC{p}qh {p}qh 0 60p ic=0\n"
            f"S{p}hs {vin} {p}sw {p}qh 0 S{p}H\n.model S{p}H SW(vt=0.5 vh=0.1 ron={rhs} roff=10meg)\n"
            f"S{p}ls {p}sw 0 {p}ql 0 S{p}L\n.model S{p}L SW(vt=0.5 vh=0.1 ron={rls} roff=10meg)\n"
            f"D{p} 0 {p}sw DBODY\nC{p}sw {p}sw 0 100p\n"
            + zero_current(p) +
            f"B{p}ql {p}qlt 0 V = (v({p}q) < 0.5 && v({p}qh) < 0.2 && v({p}zc) < 0.5) ? 1 : 0\nR{p}ql {p}qlt {p}ql 100\nC{p}ql {p}ql 0 30p ic=0\n"
            f"V{p}i {p}sw {p}sw2 0\nL{p} {p}sw2 {p}l {henries} ic={i0}\nR{p}dcr {p}l {out} {dcr}\nR{p}damp {p}sw {out} 100k\n"
            f"C{p}out {out} {p}c {farads} ic={vout0}\nR{p}esr {p}c 0 {ESR}\n")


def lm5164(vout0, i0, peak, valley, started):
    return ("* ---- 12 V: LM5164, constant on-time\n" + power_stage("a", "vbus", "v12", A_RHS, A_RLS, L12, DCR12, C12, vout0, i0) +
            f"Ra1 v12 afb {A_TOP}\nRa2 afb 0 {A_BOT}\nRra asw ara {RA}\nCra ara v12 {CA} ic={0 if not started else 0.01}\nCrb ara afb {CB}\n"
            f"Bass 0 ass I = v(vbus) > {A_VIN_MIN} ? {A_VREF * 1e-6 / A_SS} * min(1, max(0, ({A_VREF} - v(ass)) * 200)) : -v(ass) * 1m\n"
            f"Cass ass 0 1u ic={A_VREF if started else 0}\n"
            f"Baton 0 aton I = v(aq) > 0.5 ? v(vbus) * 2.5 / {RON / 1e3} * 1m : -v(aton) / 10\nCaton aton 0 1n ic=0\n"
            f"Batoff 0 atoff I = v(aq) < 0.5 ? {1e-9 / A_TOFF} * min(1, max(0, (2 - v(atoff)) * 10)) : -v(atoff) / 10\nCatoff atoff 0 1n ic=2\n"
            + latch("alim", f"v(aq) > 0.5 && i(Vai) > {peak}", f"i(Vai) < {valley}")
            + latch("aq", f"v(aq) < 0.5 && v(afb) < v(ass) && v(atoff) > 1 && v(alim) < 0.5 && v(vbus) > {A_VIN_MIN}", "v(aton) > 1 || v(alim) > 0.5"))


def tps62933(vout0, i0, peak, started):
    slope={"slope20":.2,"slope40":.4,"both20":.2}.get(args.probe,0.)
    ramp=""
    threshold="v(bctl)"
    if slope:
        # Amperes per microsecond. Synchronize with the oscillator and
        # reset just before the following clock. The raw peak limit stays.
        period=1/B_FSW
        ramp=f"Vbramp bramp 0 pulse(0 {slope*(period-2e-9)*1e6} 0 {period-2e-9} 1n 0.1n {period})\n"
        threshold="(v(bctl)-v(bramp))"
    return (ramp+"* ---- 5 V: TPS62933, 500 kHz, peak current mode\n" + power_stage("b", "v12", "v5", B_RHS, B_RLS, L5, DCR5, C5, vout0, i0) +
            f"Rb1 v5 bfb {B_TOP}\nRb2 bfb 0 {B_BOT}\n"
            + latch("ben", f"v(v12) > {B_ON}", f"v(v12) < {B_OFF}").replace("ic=0", f"ic={1 if started else 0}") +
            f"Bbss 0 bss I = v(ben) > 0.5 ? {B_ISS} * min(1, max(0, (1.0 - v(bss)) * 50)) : -v(bss) * 1m\nCbss bss 0 {CSS} ic={1.0 if started else 0}\n"
            f"Bbref bref 0 V = min(v(bss), {B_VREF})\n"
            f"Bbraw braw 0 V = {B_KP} * (v(bref) - v(bfb)) + v(bint)\n"
            f"Bbint 0 bint I = v(ben) < 0.5 ? -v(bint) * 1k : (((v(braw) > {peak} && v(bref) > v(bfb)) || (v(braw) < -0.2 && v(bref) < v(bfb))) ? 0 : {B_KI} * (v(bref) - v(bfb)))\n"
            f"Cbint bint 0 1 ic={i0}\n"
            f"Bbctl bctl 0 V = min(max(v(braw), {B_PFM}), {peak})\n"
            f"Vbclk bclk 0 pulse(0 1 0 2n 2n 30n {1 / B_FSW})\n"
            + latch("bq", f"v(bclk) > 0.5 && v(ben) > 0.5 && v(braw) > 0 && v(bq) < 0.5 && i(Vbi) < {threshold}", f"i(Vbi) > {threshold} || v(ben) < 0.5"))


def tlv62569(vin, out, vout0, i0, started):
    return ("* ---- 3.3 V: TLV62569, peak current with an adaptive off-time\n" + power_stage("c", vin, out, C_RHS, C_RLS, L33, DCR33, C33, vout0, i0) +
            f"Rc1 {out} cfb {C_TOP}\nRc2 cfb 0 {C_BOT}\nCcff {out} cfb {CFF}\n"
            + latch("cen", f"v({vin}) > {C_ON}", f"v({vin}) < {C_OFF}").replace("ic=0", f"ic={1 if started else 0}") +
            f"Bcss 0 css I = v(cen) > 0.5 ? {C_VREF * 1e-6 / C_SS} * min(1, max(0, ({C_VREF} - v(css)) * 200)) : -v(css) * 10m\nCcss css 0 1u ic={C_VREF if started else 0}\n"
            f"Bcraw craw 0 V = {C_KP} * (v(css) - v(cfb)) + v(cint)\n"
            f"Bcint 0 cint I = v(cen) < 0.5 ? -v(cint) * 1k : (((v(craw) > {C_PEAK_MIN} && v(css) > v(cfb)) || (v(craw) < -0.2 && v(css) < v(cfb))) ? 0 : {C_KI} * (v(css) - v(cfb)))\n"
            f"Ccint cint 0 1 ic={i0}\n"
            f"Bcctl cctl 0 V = min(max(v(craw), {C_PSM}), {C_PEAK_MIN})\n"
            f"Bctoff 0 ctoff I = v(cq) < 0.5 ? 1n * {C_FSW} / max(0.02, 1 - v({out}) / max(v({vin}), 0.1)) * min(1, max(0, (2 - v(ctoff)) * 10)) : -v(ctoff) / 10\nCctoff ctoff 0 1n ic=2\n"
            + latch("cq", "v(cen) > 0.5 && v(ctoff) > 1 && v(craw) > 0 && v(cq) < 0.5 && i(Vci) < v(cctl)", "i(Vci) > v(cctl) || v(cen) < 0.5"))


def tlv62569_averaged(started):
    """The 3.3 V regulator with its switching averaged out, for the long runs (see the first lines of this file)."""
    r = C_RHS + DCR33
    return ("* ---- 3.3 V: TLV62569, AVERAGED (no switching): a current source that the error amplifier sets\n"
            f"Rc1 v33 cfb {C_TOP}\nRc2 cfb 0 {C_BOT}\nCcff v33 cfb {CFF}\nCcout v33 cc {C33} ic={VOUT33 if started else 0}\nRcesr cc 0 {ESR}\n"
            + latch("cen", f"v(v5) > {C_ON}", f"v(v5) < {C_OFF}").replace("ic=0", f"ic={1 if started else 0}") +
            f"Bcss 0 css I = v(cen) > 0.5 ? {C_VREF * 1e-6 / C_SS} * min(1, max(0, ({C_VREF} - v(css)) * 200)) : -v(css) * 10m\nCcss css 0 1u ic={C_VREF if started else 0}\n"
            f"Bcraw craw 0 V = {C_KP} * (v(css) - v(cfb)) + v(cint)\n"
            f"Bcint 0 cint I = v(cen) < 0.5 ? -v(cint) * 1k : (((v(craw) > {C_PEAK_MIN} && v(css) > v(cfb)) || (v(craw) < -0.2 && v(css) < v(cfb))) ? 0 : {C_KI} * (v(css) - v(cfb)))\n"
            f"Ccint cint 0 1 ic={LOAD33 if started else 0}\n"
            f"Bci ci 0 V = v(cen) > 0.5 ? min(min(max(v(craw), 0), {C_PEAK_MIN}), max(0, (v(v5) - v(v33)) / {r})) : 0\n"
            f"Bcil 0 v33 I = v(ci)\nBcin v5 0 I = v(ci) * min(1, (v(v33) + v(ci) * {r}) / max(v(v5), 0.5))\n")


HEAD = "* lesson 17, run {name}: written by run.py. Behavioural models: see run.py's first lines.\n.model DBODY D(is=1n n=1.5 rs=0.05)\n"
TAIL = """.options reltol=2e-3 abstol=1u vntol=10u method=gear interp
.control
set filetype=binary
tran {step} {tend} 0 {maxstep} uic
write {name}.raw {saved}
.endc
.end
"""


def pwl(points):
    return "PWL(" + " ".join(f"{t} {y}" for t, y in points) + ")"


def simulate(name, body, saved, tend, step=20e-9, maxstep=20e-9):
    # Preserve nominal baseline. The bias cases hit discontinuities in
    # the zero-current latch at 20 ns and the low case also at 10 ns.
    if args.bias != "printed":
        maxstep = min(maxstep, 7.5e-9 if args.bias=="low" else 10e-9)
    if args.refine:
        step *= .5
        maxstep *= .5
    cir = HEAD.format(name=name) + body + TAIL.format(step=step, tend=tend, maxstep=maxstep, name=name, saved=" ".join(saved))
    (HERE / f"supplies_{name}.cir").write_text(cir)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / f"supplies_{name}.cir", tmp)
        result = subprocess.run(["ngspice", "-b", f"supplies_{name}.cir"], cwd=tmp,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
        if result.returncode or b"aborted" in result.stdout.lower():
            raise RuntimeError(f"ngspice {name} failed: {result.stdout[-600:]!r}")
        raw = (pathlib.Path(tmp) / f"{name}.raw").read_bytes()
    head, data = raw.split(b"Binary:\n", 1)
    nvar = int(re.search(rb"No. Variables:\s*(\d+)", head).group(1))
    npts = int(re.search(rb"No. Points:\s*(\d+)", head).group(1))
    d = np.frombuffer(data, dtype=np.float64, count=nvar * npts).reshape(npts, nvar)
    if (npts < 2 or nvar != len(saved)+1 or not np.isfinite(d).all()
            or not np.all(np.diff(d[:, 0]) > 0) or abs(d[-1, 0]-tend) > 1.01*step):
        raise ValueError(f"{name} invalid or incomplete transient ({npts} points, target {tend} s)")
    names = ["t"] + [re.sub(r"[vi]\((.*)\)", r"\1", s).lower() for s in saved]
    return {n: d[:, i] for i, n in enumerate(names)}


def window(run, t0, t1):
    k = (run["t"] >= t0) & (run["t"] <= t1)
    return {n: x[k] for n, x in run.items()}


def edges(w, name):
    q = w[name] > 0.5
    return int(np.count_nonzero(~q[:-1] & q[1:]))


def first(run, name, level, after=0.0, falling=False):
    x, t = run[name], run["t"]
    k = np.flatnonzero((t > after) & ((x < level) if falling else (x >= level)))
    return float(t[k[0]]) if len(k) else float("nan")


# ---------------------------------------------------------------- hand calculations
VOUT12 = A_VREF * (A_TOP + A_BOT) / A_BOT
VOUT5 = B_VREF * (B_TOP + B_BOT) / B_BOT
VOUT33 = C_VREF * (C_TOP + C_BOT) / C_BOT
FSW12 = VOUT12 * 2500 / (RON / 1e3) * 1e3            # Hz: BK12 p12 eq. 12, turned round


def ripple(vout, vin, f, henries):
    return vout * (1 - vout / vin) / (f * henries)


# the loads, the way circuit.py adds them up, but with the efficiencies read from TI's curves
I33_WORST = LOAD33
I5_OF_33 = lambda i33: i33 * VOUT33 / ETA33 / VOUT5
I5_NORMAL = ENC_PORTS * ENC_NORMAL + MODULE + I5_OF_33(LOAD33)
I5_WORST = ENC_PORTS * ENC_LIMIT + MODULE + I5_OF_33(LOAD33)
I12_OF_5 = lambda i5: i5 * VOUT5 / ETA5 / VOUT12
I12_NORMAL, I12_WORST = I12_OF_5(I5_NORMAL), I12_OF_5(I5_WORST)

T_BUS = 0.2e-3                                         # s: the bus's rise, ALLOWANCE
T_STEP5, T_END = 7e-3, 8.5e-3
WIN = (8.0e-3, 8.5e-3)                                 # steady running at the worst load


def loads(i33, enc, mod):
    """Current sinks on the 3.3 V and 5 V rails, each given as PWL points; they fade out below 3.0 V and 4.5 V like resistors."""
    return (f"Vi33 ki33 0 {pwl(i33)}\nBl33 v33 0 I = v(ki33) * min(1, max(0, v(v33)) / 3.0)\n"
            f"Vienc kienc 0 {pwl(enc)}\nVimod kimod 0 {pwl(mod)}\nBl5 v5 0 I = (v(kienc) + v(kimod)) * min(1, max(0, v(v5)) / 4.5)\n")


SAVED = ["v(vbus)", "v(v12)", "v(v5)", "v(v33)", "i(Vai)", "i(Vbi)", "v(ci)", "v(aq)", "v(bq)", "v(afb)", "v(ben)", "v(cen)", "v(kimod)", "v(alim)"]


def run_chain():
    body = (f"Vbus vbus 0 {pwl([(0, 0), (T_BUS, VFULL)])}\n" + lm5164(0, 0, A_PEAK, A_VALLEY, False) + tps62933(0, 0, B_PEAK, False)
            + tlv62569_averaged(False)
            + loads([(0, LOAD33)], [(0, ENC_PORTS * ENC_NORMAL), (T_STEP5, ENC_PORTS * ENC_NORMAL), (T_STEP5 + 1e-6, ENC_PORTS * ENC_LIMIT)], [(0, MODULE)]))
    return simulate("chain", body, SAVED, T_END)


SWEEP_T0, SWEEP_T1, SWEEP_TOP = 0.5e-3, 5.5e-3, 1.4    # the module's current rises from circuit.py's figure to SWEEP_TOP amps


def run_sweep():
    body = (f"Vbus vbus 0 {VFULL}\n" + lm5164(VOUT12, I12_WORST, A_PEAK_MIN, A_VALLEY_MIN, True) + tps62933(VOUT5, I5_WORST, B_PEAK_MIN, True)
            + tlv62569_averaged(True)
            + loads([(0, LOAD33)], [(0, ENC_PORTS * ENC_LIMIT)], [(0, MODULE), (SWEEP_T0, MODULE), (SWEEP_T1, SWEEP_TOP)]))
    return simulate("sweep", body, SAVED, SWEEP_T1)


def run_line(vin):
    body = f"Vbus vbus 0 {vin}\n" + lm5164(VOUT12, I12_WORST, A_PEAK, A_VALLEY, True) + f"Il v12 0 {I12_WORST}\n"
    return simulate(f"line_{vin:g}".replace(".", "v"), body, ["v(vbus)", "v(v12)", "i(Vai)", "v(aq)", "v(afb)"], 1.5e-3, maxstep=10e-9)


FIG19 = (0.8, 2.0)                                     # A: BK3 p12 figure 19's load step, at 5 V in, with TI's 10 uF
T33 = (0.4e-3, 0.8e-3)                                 # s: the step, and the end, of the 3.3 V regulator's own runs


def run_33(name, farads, before, after):
    """The 3.3 V regulator alone, switching, from a steady 5 V: a load step from `before` to `after` amps."""
    global C33
    keep, C33 = C33, farads
    body = ("Vin v5 0 5\n" + tlv62569("v5", "v33", VOUT33, before, True)
            + f"Vk k 0 {pwl([(0, before), (T33[0], before), (T33[0] + 1.2e-6, after)])}\nBl v33 0 I = v(k)\n")
    C33 = keep
    return simulate(name, body, ["v(v33)", "i(Vci)", "v(cq)"], T33[1], step=5e-9, maxstep=5e-9)


def cycle_log(w):
    # Identify alternating cycles or slow modulation. The median swing
    # alone cannot distinguish either from a frequency error.
    import csv
    with (HERE/"cycles.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["rail","start_s","period_us","high_us","min_A","max_A","ripple_A",
                         "start_A","end_A","rise_A","mean_V","swing_mV"])
        for rail,q,cur in (("v12","aq","vai"),("v5","bq","vbi")):
            state=w[q]>.5
            starts=np.flatnonzero(~state[:-1]&state[1:])+1
            for a,b in zip(starts,starts[1:]):
                high=np.flatnonzero(~state[a:b])[0]
                i=w[cur][a:b]
                v=w[rail][a:b]
                writer.writerow([rail,w["t"][a],1e6*(w["t"][b]-w["t"][a]),
                    1e6*(w["t"][a+high]-w["t"][a]),min(i),max(i),np.ptp(i),
                    i[0],w[cur][b],i[high]-i[0],np.mean(v),np.ptp(v)*1e3])


def probe():
    # The TPS62933 block diagram includes slope compensation (SLUSEA4D,
    # p17). Its value here is hypothetical. The additional capacitors
    # model one more of the existing 22 uF parts per selected rail.
    global C12,C5
    if args.probe in ("extra12","both","both20"):
        C12+=22e-6*BIAS["+12V"]["CC1210KKX7R8BB226"]*.9*.85
    if args.probe in ("extra5","both","both20"):
        C5+=22e-6*BIAS["+5V"]["CC1210KKX7R8BB226"]*.9*.85
    if args.steady:
        body=(f"Vbus vbus 0 {VFULL}\n"+lm5164(VOUT12,I12_WORST,A_PEAK,A_VALLEY,True)
              +tps62933(VOUT5,I5_WORST,B_PEAK,True)+tlv62569_averaged(True)
              +loads([(0,LOAD33)],[(0,ENC_PORTS*ENC_LIMIT)],[(0,MODULE)]))
        w=window(simulate("steady",body,SAVED,1.5e-3),1e-3,1.5e-3)
    else:
        w=window(run_chain(),*WIN)
    cycle_log(w)
    state=w["bq"]>.5
    starts=np.flatnonzero(~state[:-1]&state[1:])+1
    intervals=list(zip(starts[:-1],starts[1:]))
    assert len(intervals)>200
    high=np.array([w["t"][a+np.flatnonzero(~state[a:b])[0]]-w["t"][a] for a,b in intervals])
    swing=np.array([np.ptp(w["vbi"][a:b]) for a,b in intervals])
    print("Sensitivity only","steady" if args.steady else "chain",args.probe,"step",("fine" if args.refine else "base"),
          f"C12 {1e6*C12:.2f} uF C5 {1e6*C5:.2f} uF mean {w['v12'].mean():.4f} / {w['v5'].mean():.4f} V",
          f"V5 range {1e3*np.ptp(w['v5']):.2f} mV median coil swing {1e3*np.median(swing):.1f} mA",
          f"median absolute high time change {1e9*np.median(abs(np.diff(high))):.1f} ns")


if args.probe:
    probe()
    sys.exit(0)


print("Lesson 17: the 12 V, 5 V and 3.3 V rails")
note(f"from circuit.py: 12 V: {L12 * 1e6:.0f} uH, {C12 * 1e6:.1f} uF, feedback {A_TOP / 1e3:.0f}k over {A_BOT / 1e3:.1f}k, on-time resistor {RON / 1e3:.0f}k;  "
     f"5 V: {L5 * 1e6:.1f} uH, {C5 * 1e6:.1f} uF, {B_TOP / 1e3:.1f}k over {B_BOT / 1e3:.1f}k, soft start {CSS * 1e9:.0f} nF;  "
     f"3.3 V: {L33 * 1e6:.1f} uH, {C33 * 1e6:.1f} uF (the regulator's own {C33_REG * 1e6:.0f} uF and every decoupling capacitor on the rail), {C_TOP / 1e3:.0f}k over {C_BOT / 1e3:.0f}k")
note(f"loads from circuit.py: 3.3 V {LOAD33 * 1e3:.0f} mA; 5 V {I5_NORMAL * 1e3:.0f} mA in normal running (two encoders at a guessed {ENC_NORMAL * 1e3:.0f} mA, the module "
     f"ASSUMED at {MODULE * 1e3:.0f} mA) and {I5_WORST * 1e3:.0f} mA with both encoder cables shorted; 12 V {I12_NORMAL * 1e3:.0f} and {I12_WORST * 1e3:.0f} mA. "
     f"These use the efficiencies read from TI's curves ({ETA12:.0%}, {ETA5:.0%}, {ETA33:.0%}), not circuit.py's {circuit.EFFICIENCY:.0%} allowance")

cpus = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(10,cpus,int(os.getenv("PYTHON_CPU_COUNT","10"))))) as pool:
    jobs = {"chain": pool.submit(run_chain), "sweep": pool.submit(run_sweep), "fig19": pool.submit(run_33, "fig19", 10e-6, *FIG19),
            "own33": pool.submit(run_33, "own33", C33, LOAD33 - MODULE_IO, LOAD33), **{vin: pool.submit(run_line, vin) for vin in VBAT}}
    runs = {k: j.result() for k, j in jobs.items()}
chain, sweep, fig19, own33 = runs["chain"], runs["sweep"], runs["fig19"], runs["own33"]


def steady(run, t0, t1, cur, q):
    """Mean coil current, its ripple (the middle one of the cycles' peak-to-peak figures), its highest peak, and the
    switching frequency, over a window."""
    w = window(run, t0, t1)
    on = w[q] > 0.5
    starts = np.flatnonzero(~on[:-1] & on[1:])
    cycles = [float(np.ptp(w[cur][a:b])) for a, b in zip(starts[:-1], starts[1:])]
    return float(w[cur].mean()), float(np.median(cycles)), float(w[cur].max()), edges(w, q) / (t1 - t0)


# ================================================================ 1. the 3.3 V model against TI's own picture
print("1. The 3.3 V regulator's model against TI's own load-step picture (BK3 p12 figure 19)")
before = window(fig19, T33[0] - 50e-6, T33[0])
after = window(fig19, T33[0], T33[0] + 30e-6)
dip19 = float(before["v33"].mean() - after["v33"].min())
report(0.05 <= dip19 <= 0.15, f"TI's picture: a step from {FIG19[0]} to {FIG19[1]} A at 5 V in, 10 uF, dips about 0.1 V (read by eye: half a division of 0.2 V). "
       f"The model, same step, same 10 uF: {dip19 * 1e3:.0f} mV (accepted: 50 to 150 mV). The model's error amplifier is a guess that this picture keeps honest")

# ================================================================ 2. output voltages
print("2. The three voltages, from the feedback dividers as drawn")
i12, rip12, pk12, f12 = steady(chain, *WIN, "vai", "aq")
i5, rip5, pk5, f5 = steady(chain, *WIN, "vbi", "bq")
w = window(chain, *WIN)
v12, v5 = float(w["v12"].mean()), float(w["v5"].mean())
if args.out:
    cycle_log(w)

line = runs[VFULL]
lw = window(line, 1.0e-3, 1.5e-3)
ton_full = RON / 1e3 / (VFULL * 2.5) * 1e-6
fb_ripple = (VFULL - VOUT12) * ton_full / (RA * CA)                      # V, on the feedback pin: BK12 p11, the "type 3" network
v12_hand = (A_VREF + fb_ripple / 2) * (A_TOP + A_BOT) / A_BOT
report(close(float(lw["v12"].mean()), v12_hand, 0.005) and close(v12, v12_hand, 0.01),
       f"12 V: by hand {A_VREF} V x ({A_TOP / 1e3:.0f}k + {A_BOT / 1e3:.1f}k) / {A_BOT / 1e3:.1f}k = {VOUT12:.2f} V, plus half the {fb_ripple * 1e3:.0f} mV of ripple the 453k and 3.3 nF "
       f"put on the feedback pin (the chip switches on at the LOWEST point of that ripple, so the average sits above it): {v12_hand:.2f} V. "
       f"Simulated, the regulator alone: {lw['v12'].mean():.2f} V (within 0.5 %); with the 5 V regulator drawing its pulses from it: {v12:.2f} V (within 1 %)")
report(close(v5, VOUT5, 0.005), f"5 V: by hand {B_VREF} V x ({B_TOP / 1e3:.1f}k + {B_BOT / 1e3:.1f}k) / {B_BOT / 1e3:.1f}k = {VOUT5:.3f} V; simulated {v5:.3f} V (within 0.5 %)")
ow = window(own33, T33[0] - 100e-6, T33[0])
v33 = float(ow["v33"].mean())
report(close(v33, VOUT33, 0.01), f"3.3 V: by hand {C_VREF} V x ({C_TOP / 1e3:.0f}k + {C_BOT / 1e3:.0f}k) / {C_BOT / 1e3:.0f}k = {VOUT33:.3f} V; simulated {v33:.3f} V (within 1 %). It sits a little "
       f"high because at this light load the chip sends single pulses and waits (BK3 p6: \"the output voltage rises slightly\")")
worst = {"12 V": (VOUT12 * (A_VREF - 0.019) / A_VREF * 0.98, v12_hand * (A_VREF + 0.018) / A_VREF * 1.02), "5 V": (VOUT5 * 0.784 / 0.8 * 0.98, VOUT5 * 0.816 / 0.8 * 1.02),
         "3.3 V": (VOUT33 * 0.588 / 0.6 * 0.98, VOUT33 * 0.612 / 0.6 * 1.02)}
note("with each chip's reference at its limits (BK12 p5, BK5 p6, BK3 p4) and two 1 % resistors: " + "; ".join(f"{k} {lo:.2f} to {hi:.2f} V" for k, (lo, hi) in worst.items()))
report(worst["5 V"][0] >= 4.5 and worst["5 V"][1] <= 5.5 and worst["3.3 V"][0] >= 3.0 and worst["3.3 V"][1] <= 3.6 and worst["12 V"][1] < 30,
       "those ranges are inside what each rail's loads accept: 4.5 to 5.5 V on the 5 V rail (the module wants 3.6 to 5.5 V, Sipeed's specification 1.4, Working Conditions; the encoder switch 2.5 to 6.5 V, "
       "TPS2553 p5; the 3.3 V regulator 2.5 to 5.5 V, BK3 p4), 3.0 to 3.6 V on the 3.3 V rail (the logic gates and the receivers), under 30 V into the 5 V regulator (BK5 p6)")

# ================================================================ 3. coil currents
print("3. Coil currents at the worst load (both encoder cables shorted), against each coil and each chip")
d12 = (v12_hand + I12_WORST * (DCR12 + A_RLS)) / (VFULL - I12_WORST * (A_RHS - A_RLS))             # the share of time the switch is on, losses counted
f12_hand = d12 / ton_full
rip12_hand = (VFULL - v12_hand - I12_WORST * (A_RHS + DCR12)) * ton_full / L12
li, lrip, lpk, lf = steady(line, 1.0e-3, 1.5e-3, "vai", "aq")
report(close(lrip, rip12_hand, 0.05) and close(lf, f12_hand, 0.03),
       f"12 V coil, the regulator alone at {I12_WORST * 1e3:.0f} mA: on-time {RON / 1e3:.0f} / (2.5 x {VFULL}) = {ton_full * 1e9:.0f} ns, so the current rises ({VFULL} - {v12_hand:.1f}) V x {ton_full * 1e9:.0f} ns / "
       f"{L12 * 1e6:.0f} uH = {rip12_hand * 1e3:.0f} mA each cycle, {f12_hand / 1e3:.0f} kHz; simulated {lrip * 1e3:.0f} mA (within 5 %) and {lf / 1e3:.0f} kHz (within 3 %). "
       f"(The plain formula gives {FSW12 / 1e3:.0f} kHz; the switches' and the coil's resistance make the chip switch a little more often.)")
report(close(i12, I12_WORST, 0.06), f"12 V load with the 5 V regulator on it: by hand {I5_WORST:.2f} A x {VOUT5:.2f} V / {ETA5:.0%} / {VOUT12:.2f} V = {I12_WORST * 1e3:.0f} mA; simulated {i12 * 1e3:.0f} mA "
       f"(within 6 %: the model has no switching loss, so it draws a little less)")
pk12_hand = I12_WORST + rip12_hand / 2
note(f"12 V coil peak: by hand {I12_WORST * 1e3:.0f} + {rip12_hand * 1e3:.0f} / 2 = {pk12_hand * 1e3:.0f} mA; simulated in the chain {pk12 * 1e3:.0f} mA. The chain's peak is higher because the 5 V "
     f"regulator takes its current in pulses at 500 kHz, which reach the 12 V regulator's feedback pin through the 3.3 nF and bunch its own pulses")
report(pk12 < A_PEAK_MIN and max(pk12, pk12_hand) < SAT12 and I12_WORST < IRMS12,
       f"12 V: peak {max(pk12, pk12_hand) * 1e3:.0f} mA is under the chip's lowest limit {A_PEAK_MIN} A (BK12 p6) and the coil's {SAT12} A saturation; the average is under the coil's {IRMS12} A heating rating (SRR p1)")
report(SAT12 > A_PEAK_MAX and not SAT12_OLD > A_PEAK_MAX,
       f"12 V, THE COIL AGAINST THE CHIP'S OWN LIMIT: TI asks that \"the saturation current of the inductor is well above the current limit setting\" (BK12 p18). The limit is "
       f"{A_PEAK_MIN} to {A_PEAK_MAX} A (p6); the coil saturates (has lost 10 % of its inductance, typical) at {SAT12} A (SRR p1): {SAT12 / A_PEAK_MAX:.2f} times the highest limit. "
       f"The coil drawn until 2026-12-10 saturated at {SAT12_OLD} A (30 % lost; SRN p1), which is not above {A_PEAK_MAX} A: the same comparison refuses it. "
       f"NOT COVERED: {SAT12} A is a typical figure; the datasheet gives no least")
rip5_hand = VOUT5 * (1 - VOUT5 / v12) / (B_FSW * L5)
report(close(rip5, rip5_hand, 0.05) and close(f5, B_FSW, 0.02) and close(pk5, I5_WORST + rip5_hand / 2, 0.05),
       f"5 V coil: by hand {VOUT5:.2f} x (1 - {VOUT5:.2f} / {v12:.2f}) / (500 kHz x {L5 * 1e6:.1f} uH) = {rip5_hand * 1e3:.0f} mA of ripple, peak {I5_WORST:.2f} + {rip5_hand / 2:.2f} = "
       f"{I5_WORST + rip5_hand / 2:.2f} A; simulated {rip5 * 1e3:.0f} mA and {pk5:.2f} A at {f5 / 1e3:.0f} kHz (each within 5 %)")
report(pk5 < B_PEAK_MIN and pk5 < SAT5 and I5_WORST < IRMS5 and SAT5 > B_PEAK_MAX,
       f"5 V: peak {pk5:.2f} A is under the chip's lowest limit {B_PEAK_MIN} A (BK5 p6) and the coil's {SAT5:.0f} A saturation; average under its {IRMS5} A rating; and the coil saturates above the chip's "
       f"highest limit, {B_PEAK_MAX} A (SRP70 p1)")
fw = window(fig19, T33[0] - 50e-6, T33[0])
toff33 = (1 - VOUT33 / 5.0) / C_FSW                                      # the model's off-time: see the first lines of this file
rip33_hand = (VOUT33 + FIG19[0] * (C_RLS + DCR33)) * toff33 / L33
f33_hand = 1 / (toff33 + L33 * rip33_hand / (5.0 - VOUT33 - FIG19[0] * (C_RHS + DCR33)))
_, rip33, _, f33 = steady(fig19, T33[0] - 50e-6, T33[0], "vci", "cq")
report(close(rip33, rip33_hand, 0.05) and close(f33, f33_hand, 0.05) and abs(f33 - C_FSW) < 0.15 * C_FSW,
       f"3.3 V coil, switching steadily (at {FIG19[0]} A from 5 V, the run of part 1): off for (1 - {VOUT33:.2f} / 5) / 1.5 MHz = {toff33 * 1e9:.0f} ns, in which the current falls "
       f"{rip33_hand * 1e3:.0f} mA; the way back up is slower than the plain sum says because of the switch's and the coil's resistance, so by hand {f33_hand / 1e6:.2f} MHz; simulated "
       f"{rip33 * 1e3:.0f} mA at {f33 / 1e6:.2f} MHz (each within 5 %; TI's own curve for 3.3 V out, BK3 p11 figure 13, runs a little under 1.5 MHz too)")
pk33 = float(ow["vci"].max())
f33_own = edges(ow, "cq") / 100e-6
q_pulse = 0.5 * C_PSM * (L33 * C_PSM / (5.0 - VOUT33) + L33 * C_PSM / VOUT33)          # coulombs one pulse carries
f33_psm = (LOAD33 - MODULE_IO) / q_pulse
report(close(f33_own, f33_psm, 0.15) and pk33 < C_PEAK_MIN and pk33 < SAT33 and LOAD33 < IRMS33,
       f"3.3 V coil at the board's own {(LOAD33 - MODULE_IO) * 1e3:.0f} mA: single pulses to {C_PSM} A (by eye from BK3 p12 figure 15), each carrying {q_pulse * 1e6:.2f} uC, so by hand "
       f"{f33_psm / 1e3:.0f} thousand pulses a second; simulated {f33_own / 1e3:.0f} thousand (within 15 %), peak {pk33:.2f} A. Far under the chip's {C_PEAK_MIN:.0f} A limit (BK3 p5) and the coil's {IRMS33:.0f} A and "
       f"{SAT33:.0f} A (SRP40 p1; the datasheet gives no HIGHEST limit for the chip to set the coil against)")

# ================================================================ 4. output ripple
print(f"4. Ripple on each rail ({args.bias} capacitance)")
vr12_hand = rip12_hand / (8 * f12_hand * C12) + rip12_hand * ESR
vr12 = float(np.ptp(lw["v12"]))
report(close(vr12, vr12_hand, 0.25), f"12 V, the regulator alone: by hand {rip12_hand * 1e3:.0f} mA / (8 x {f12_hand / 1e3:.0f} kHz x {C12 * 1e6:.0f} uF) + {rip12_hand * 1e3:.0f} mA x {ESR * 1e3:.0f} milliohm = "
       f"{vr12_hand * 1e3:.1f} mV peak to peak; simulated {vr12 * 1e3:.1f} mV (within 25 %: the two parts do not peak at the same instant, so their plain sum is a little high)")
d5 = VOUT5 / v12
vr12_chain_hand = I5_WORST * d5 * (1 - d5) / (B_FSW * C12) + (I5_WORST + rip5_hand / 2) * ESR
vr12_chain = float(np.ptp(w["v12"]))
report(vr12_chain < 0.01 * VOUT12 and vr12_chain_hand + vr12_hand <= vr12_chain <= 2.5 * (vr12_chain_hand + vr12_hand),
       f"12 V with the 5 V regulator on it: its input pulses alone give {I5_WORST:.2f} A x {d5:.2f} x {1 - d5:.2f} / (500 kHz x {C12 * 1e6:.0f} uF) + its peak x {ESR * 1e3:.0f} milliohm = "
       f"{vr12_chain_hand * 1e3:.0f} mV, on top of the {vr12_hand * 1e3:.1f} mV above; simulated {vr12_chain * 1e3:.0f} mV in all. THE HAND SUM IS ONLY A FLOOR HERE (accepted: between it and 2.5 times it, and under 1 % of the rail): the two regulators "
       f"switch at different frequencies, the 12 V one answers each pulse of the 5 V one by moving its own, and the result is a slow wobble that no short sum gives. "
       f"{vr12_chain / VOUT12:.2%} of 12 V; nothing but the 5 V regulator uses this rail")
vr5_hand = rip5_hand / (8 * B_FSW * C5) + rip5_hand * ESR
vr5 = float(np.ptp(w["v5"]))
report(close(vr5, vr5_hand, 0.3) and vr5 < 0.03, f"5 V: by hand {rip5_hand * 1e3:.0f} mA / (8 x 500 kHz x {C5 * 1e6:.0f} uF) + {rip5_hand * 1e3:.0f} mA x {ESR * 1e3:.0f} milliohm = {vr5_hand * 1e3:.1f} mV; "
       f"simulated {vr5 * 1e3:.1f} mV (within 30 %, as for the 12 V). TI's own design target is 30 mV (BK5 p28)")
vr33_hand = (q_pulse - (LOAD33 - MODULE_IO) * (L33 * C_PSM / (5.0 - VOUT33) + L33 * C_PSM / VOUT33)) / C33
vr33 = float(np.ptp(ow["v33"]))
report(close(vr33, vr33_hand, 0.25), f"3.3 V at {(LOAD33 - MODULE_IO) * 1e3:.0f} mA: each pulse leaves {vr33_hand * C33 * 1e6:.2f} uC over what the load took meanwhile, on {C33 * 1e6:.1f} uF: by hand "
       f"{vr33_hand * 1e3:.0f} mV; simulated {vr33 * 1e3:.0f} mV (within 25 %)")
note(f"BUT TI's own scope picture of this mode (BK3 p12 figure 15: 0.1 A, 10 uF) shows about 50 mV, by eye, with two pulses to a burst: twice what one {C_PSM} A pulse gives on 10 uF. "
     f"Scaled to this board's {C33 * 1e6:.1f} uF that is about {0.05 * 10e-6 / C33 * 1e3:.0f} mV, {0.05 * 10e-6 / C33 / VOUT33:.1%} of the rail. The model is the optimist here; take the picture's figure. "
     f"The converters' reference is this rail through 2.2 ohm and 2 uF (circuit.py), which passes little above 36 kHz, but this ripple has not been followed into a current reading")

# ================================================================ 5. start-up
print(f"5. Start-up from a dead bus (the bus is taken to rise to {VFULL} V in {T_BUS * 1e3:.1f} ms: an allowance), at the normal load")
t_a0 = T_BUS * A_VIN_MIN / VFULL                                         # the bus passes 6 V
t12_hand = t_a0 + 0.95 * A_SS                                            # 95 % of the reference's 3 ms
tb_en_hand = t_a0 + A_SS * B_ON / v12_hand
tss5 = CSS * B_VREF / B_ISS
t5_hand = tb_en_hand + 0.95 * tss5
tc_en_hand = tb_en_hand + tss5 * C_ON / VOUT5
drop33 = LOAD33 * (C_RHS + DCR33)
t33_hand = max(tc_en_hand + 0.95 * C_SS, tb_en_hand + tss5 * (0.95 * VOUT33 + drop33) / VOUT5)
t12 = first(chain, "v12", 0.95 * v12_hand)
tb_en, tc_en = first(chain, "ben", 0.5), first(chain, "cen", 0.5)
t5, t33 = first(chain, "v5", 0.95 * VOUT5), first(chain, "v33", 0.95 * VOUT33)
report(close(t12, t12_hand, 0.05) and close(tb_en, tb_en_hand, 0.08) and close(t5, t5_hand, 0.05) and close(tc_en, tc_en_hand, 0.05) and close(t33, t33_hand, 0.05),
       f"times after the bus starts to rise, by hand / simulated: 12 V at 95 % {t12_hand * 1e3:.2f} / {t12 * 1e3:.2f} ms (the chip's 3 ms ramp, BK12 p12); the 5 V regulator starts when the 12 V rail "
       f"passes {B_ON} V, {tb_en_hand * 1e3:.2f} / {tb_en * 1e3:.2f} ms; 5 V at 95 % {t5_hand * 1e3:.2f} / {t5 * 1e3:.2f} ms ({CSS * 1e9:.0f} nF x 0.8 V / 5.5 uA = {tss5 * 1e3:.1f} ms, BK5 p22 eq. 6); the "
       f"3.3 V regulator starts when the 5 V rail passes {C_ON} V, {tc_en_hand * 1e3:.2f} / {tc_en * 1e3:.2f} ms; 3.3 V at 95 % {t33_hand * 1e3:.2f} / {t33 * 1e3:.2f} ms (each within 5 %; 8 % for the second)")
ups = {n: int(np.count_nonzero((chain[n][:-1] < 0.5) & (chain[n][1:] >= 0.5))) for n in ("ben", "cen")}
k_after = chain["t"] > tb_en
margin5 = float(np.min((chain["v12"] - chain["v5"])[k_after]))
report(ups == {"ben": 1, "cen": 1} and margin5 > 2.0,
       f"NOTHING STARTS TWICE: the 5 V and the 3.3 V regulator each switch on once ({ups['ben']}, {ups['cen']}) and never off again, so neither pulls its own input back under its switch-off level "
       f"({B_OFF} V, {C_OFF} V). From the moment the 5 V regulator starts, the 12 V rail stays at least {margin5:.1f} V above the 5 V rail: it rises four times as fast")
k33 = (chain["t"] > tc_en) & (chain["t"] < t5)
head33 = float(np.min((chain["v5"] - chain["v33"])[k33]))
report(head33 > 0, f"THE 3.3 V REGULATOR STARTS ON A HALF-RISEN INPUT. It starts at {C_ON} V and wants to reach 3.3 V in 0.9 ms, while its input rises only {VOUT5 / tss5 / 1e3:.2f} V a millisecond. "
       f"So it catches its input up: the closest the two come is {head33 * 1e3:.0f} mV. The chip is allowed this (it may stay on all the time, BK3 p6), the rail rises without a step back, "
       f"but the 3.3 V rail is at its level {t5 * 1e3 - t33 * 1e3:.1f} ms BEFORE the 5 V rail is")
dips = {}
for n, final in (("v12", v12_hand), ("v5", VOUT5), ("v33", VOUT33)):
    k = chain["t"] < T_STEP5
    x = chain[n][k]
    dips[n] = float(np.max(np.maximum.accumulate(x) - x)) / final
report(max(dips.values()) < 0.02, "each rail rises without falling back: the largest step back is " + ", ".join(f"{d:.2%} of the {n[1:]} rail" for n, d in dips.items())
       + " (their own ripple). NOT COVERED: whether the module minds bank supplies that are up before its own 5 V; Gowin's GPIO guide says the FPGA has "
       "\"no power-on and power-off sequence requirements for core voltage and pin voltage\" (UG304 section 3.3), but the module's own regulators are Sipeed's")

# ================================================================ 6. load steps
print("6. The worst load step each rail sees")
pre = window(chain, T_STEP5 - 0.3e-3, T_STEP5)
post = window(chain, T_STEP5, T_STEP5 + 0.5e-3)
step5 = ENC_PORTS * (ENC_LIMIT - ENC_NORMAL)
dip5 = float(pre["v5"].mean() - post["v5"].min())
dip5_hand = step5 / (2 * math.pi * B_BW * C5)
report(close(dip5, dip5_hand, 0.4) and dip5 < 0.05 * VOUT5,
       f"5 V: both encoder cables shorted at once, {step5:.2f} A more in a microsecond. By hand, a loop of {B_BW / 1e3:.1f} kHz bandwidth on {C5 * 1e6:.0f} uF lets the rail fall about "
       f"{step5:.2f} A / (2 pi x {B_BW / 1e3:.1f} kHz x {C5 * 1e6:.0f} uF) = {dip5_hand * 1e3:.0f} mV; simulated {dip5 * 1e3:.0f} mV (within 40 %: the hand figure is a rule of thumb for a loop "
       f"whose inside TI does not publish). {dip5 / VOUT5:.1%} of the rail; the module's supply stays above its 3.6 V")
dip12 = float(pre["v12"].mean() - post["v12"].min())
rise12 = float(post["v12"].max() - pre["v12"].mean())
report(dip12 < 0.03 * VOUT12 and rise12 < 0.03 * VOUT12, f"12 V during that step: falls {dip12 * 1e3:.0f} mV and rises {rise12 * 1e3:.0f} mV at most (under 3 %). This kind of regulator answers within one of its "
       f"{1e6 / f12_hand:.1f} us cycles; by hand {step5 * VOUT5 / VOUT12:.2f} A for one cycle on {C12 * 1e6:.0f} uF is {step5 * VOUT5 / VOUT12 / f12_hand / C12 * 1e3:.0f} mV")
aw = window(own33, T33[0], T33[0] + 50e-6)
dip33 = float(ow["v33"].min() - aw["v33"].min())
gap = q_pulse / (LOAD33 - MODULE_IO)
dip33_hand = MODULE_IO * gap / C33
report(-0.1 * vr33 <= dip33 <= 1.2 * dip33_hand and dip33 + vr33 < 0.02 * VOUT33,
       f"3.3 V: the module's I/O banks taken as switching on at once, {(LOAD33 - MODULE_IO) * 1e3:.0f} to {LOAD33 * 1e3:.0f} mA (ASSUMED in circuit.py). By hand: the chip is waiting between pulses, "
       f"{gap * 1e6:.1f} us apart, so AT MOST the extra {MODULE_IO * 1e3:.0f} mA runs for one whole gap on {C33 * 1e6:.1f} uF: the lowest point of the ripple moves down {dip33_hand * 1e3:.1f} mV; simulated it moves "
       f"{dip33 * 1e3:.1f} mV (the hand figure is a ceiling: where in the gap the step lands decides how much of it shows; accepted from a tenth of the ripple the other way up to 1.2 times the ceiling). With the ripple that is {(dip33 + vr33) / VOUT33:.1%} of the rail")

# ================================================================ 7. how much may the module draw?
print("7. THE MODULE'S CURRENT IS AN ASSUMPTION: how much room is there?")
rip_full = ripple(v12_hand, VFULL, f12_hand, L12)
ceiling12 = (A_PEAK_MIN + A_VALLEY_MIN) / 2                              # A: the chip in its limit swings between the two (BK12 p12-13)
touch12 = A_PEAK_MIN - rip_full / 2                                      # A: the plain sum for the first touch


def module_at(i12_most, enc):
    return i12_most * VOUT12 * ETA5 / VOUT5 - ENC_PORTS * enc - I5_OF_33(LOAD33)


sw = sweep
mod_of = lambda t: MODULE + (SWEEP_TOP - MODULE) * (t - SWEEP_T0) / (SWEEP_T1 - SWEEP_T0)
t_touch = first(sw, "alim", 0.5, after=SWEEP_T0)
v12_start = float(window(sw, 0.3e-3, SWEEP_T0)["v12"].mean())
t_out = first(sw, "v12", 0.98 * v12_start, after=SWEEP_T0, falling=True)
mod_touch, mod_out = mod_of(t_touch), mod_of(t_out)
out_hand = module_at(ceiling12, ENC_LIMIT)
report(close(mod_out, out_hand, 0.08),
       f"12 V rail, both encoder cables shorted, a chip with the LOWEST limits (peak {A_PEAK_MIN} A, valley {A_VALLEY_MIN} A, BK12 p6). In its limit the coil current swings between the two, "
       f"{ceiling12:.2f} A on average, and that is all the 12 V rail can give: by hand the module may draw {ceiling12:.2f} x {VOUT12:.2f} x {ETA5:.0%} / {VOUT5:.2f} - {ENC_PORTS * ENC_LIMIT:.2f} - "
       f"{I5_OF_33(LOAD33):.2f} = {out_hand:.2f} A at 5 V before the 12 V rail falls; simulated, the rail is 2 % down at {mod_out:.2f} A (within 8 %; the model wastes less than a real chip)")
note(f"the 12 V chip's limit is first TOUCHED much sooner: simulated at a module current of {mod_touch:.2f} A. The plain sum (limit less half the ripple, {touch12:.2f} A on the 12 V rail) says "
     f"{module_at(touch12, ENC_LIMIT):.2f} A; the 5 V regulator's pulses bunch the 12 V regulator's own, and its peaks run about 0.1 A above the plain sum. Past this point the rail still holds, "
     f"but by the chip's protection, not by design")
table = [("both encoder cables shorted", ENC_LIMIT), (f"two encoders at {ENC_NORMAL * 1e3:.0f} mA", ENC_NORMAL)]
for what, enc in table:
    own5 = B_RATED - ENC_PORTS * enc - I5_OF_33(LOAD33)
    note(f"{what}: the 12 V rail's limit is first touched near {mod_touch + ENC_PORTS * (ENC_LIMIT - enc):.2f} A of module current and the rail falls at {module_at(ceiling12, enc):.2f} A (by hand); "
         f"the 5 V regulator's own {B_RATED:.0f} A rating would allow {own5:.2f} A, so THE 12 V RAIL RUNS OUT FIRST")
own33_room = C_RATED - (LOAD33 - MODULE_IO)
i5_at_33 = lambda io: ENC_PORTS * ENC_LIMIT + MODULE + I5_OF_33(LOAD33 - MODULE_IO + io)
io_most = (ceiling12 * VOUT12 * ETA5 / VOUT5 - ENC_PORTS * ENC_LIMIT - MODULE) * VOUT5 * ETA33 / VOUT33 - (LOAD33 - MODULE_IO)
note(f"3.3 V rail: its regulator's {C_RATED:.0f} A rating leaves {own33_room:.2f} A for the module's I/O banks (circuit.py assumes {MODULE_IO * 1e3:.0f} mA); with both encoder cables shorted and the "
     f"module at {MODULE * 1e3:.0f} mA on 5 V, the 12 V rail gives out first, at {io_most:.2f} A of I/O current")
report(mod_touch > MODULE * 2, f"circuit.py's assumption, {MODULE * 1e3:.0f} mA, has room: the module may draw {mod_touch / MODULE:.1f} times that before the 12 V chip's limit is touched even with both "
       f"encoder cables shorted. IF THE MODULE IS MEASURED ABOVE ABOUT {mod_touch:.1f} A, this lesson's answer changes")

# ================================================================ 8. the battery's range
print("8. The 12 V regulator over the battery's range (the regulator alone, at the worst load)")
bad = []
for vin in VBAT:
    r = runs[vin]
    rw = window(r, 1.0e-3, 1.5e-3)
    _, rr, rp, rf = steady(r, 1.0e-3, 1.5e-3, "vai", "aq")
    ton = RON / 1e3 / (vin * 2.5) * 1e-6
    fbr = (vin - VOUT12) * ton / (RA * CA)
    vh = (A_VREF + fbr / 2) * (A_TOP + A_BOT) / A_BOT
    d = (vh + I12_WORST * (DCR12 + A_RLS)) / (vin - I12_WORST * (A_RHS - A_RLS))
    fh, rh = d / ton, (vin - vh - I12_WORST * (A_RHS + DCR12)) * ton / L12
    good = close(float(rw["v12"].mean()), vh, 0.005) and close(rf, fh, 0.03) and close(rr, rh, 0.05) and rp < A_PEAK_MIN
    if not good:
        bad.append(vin)
    note(f"{vin:5.1f} V: on-time {ton * 1e9:4.0f} ns; by hand / simulated: {vh:.2f} / {rw['v12'].mean():.2f} V, {fh / 1e3:.0f} / {rf / 1e3:.0f} kHz, ripple {rh * 1e3:.0f} / {rr * 1e3:.0f} mA, "
         f"peak {I12_WORST * 1e3 + rh * 500:.0f} / {rp * 1e3:.0f} mA")
report(not bad, f"at each of {', '.join(f'{x:g}' for x in VBAT)} V the simulated voltage, frequency and ripple are within 0.5 %, 3 % and 5 % of the hand figures and the peak is under {A_PEAK_MIN} A"
       + (f" (NOT at {bad})" if bad else ""))
ton_top = RON / 1e3 / (VBAT[-1] * 2.5) * 1e-6
vin_50ns = RON / 1e3 / (A_TON_MIN * 1e6 * 2.5)
report(ton_top > 5 * A_TON_MIN and FSW12 < 1e6 and VBAT[-1] < 100,
       f"shortest on-time: at {VBAT[-1]} V (the over-voltage trip at its latest) it is {RON / 1e3:.0f} / (2.5 x {VBAT[-1]}) = {ton_top * 1e9:.0f} ns, {ton_top / A_TON_MIN:.0f} times the chip's {A_TON_MIN * 1e9:.0f} ns "
       f"least (BK12 p4, p12 eq. 11); it would reach 50 ns only at {vin_50ns:.0f} V, far over the chip's own 100 V. {FSW12 / 1e3:.0f} kHz is under its 1 MHz (p12)")
# BK12 p13: the minimum off-time is 50 ns TYPICAL, forced to 250 ns only while the on-time is under 300 ns. Near
# dropout the on-time is microseconds, so 50 ns applies; no maximum is given (pp. 4 to 6 have no off-time row), so the
# check takes five times it, 250 ns, as an ALLOWANCE.
TOFF_ALLOW = 250e-9
low_typ = v12_hand / (1 - A_TOFF * FSW12) + I12_WORST * (A_RHS + DCR12)
low = v12_hand / (1 - TOFF_ALLOW * FSW12) + I12_WORST * (A_RHS + DCR12)
ton_low = RON / 1e3 / (low * 2.5) * 1e-6
report(low < VBAT[0] / 2 and ton_low > 300e-9, f"low end, by hand only: each cycle the chip must be off at least {A_TOFF * 1e9:.0f} ns, typical (BK12 p13; 250 ns only while the on-time is "
       f"under 300 ns, and here it is {ton_low * 1e6:.1f} us). That holds {v12_hand:.1f} V down to {v12_hand:.1f} / (1 - {A_TOFF * 1e9:.0f} ns x {FSW12 / 1e3:.0f} kHz) + {I12_WORST:.2f} A x "
       f"{A_RHS + DCR12:.2f} ohm = {low_typ:.1f} V on the bus. No maximum off-time is given, so the check takes {TOFF_ALLOW * 1e9:.0f} ns (ALLOWANCE): {low:.1f} V. The 5 V rail then holds further, "
       f"to a 12 V rail of about 5.5 V. {VBAT[0]:.0f} V, the battery taken as empty, is far above both. (36 V is this project's assumption for \"empty\": features.md gives no lowest voltage.)")

# ================================================================ 9. heat, by hand
print(f"9. Heat in each regulator at the worst load, by hand (ambient taken as {T_AMBIENT:.0f} C: an allowance)")
def trace_conduction(trace, cur, gate, rhs, rls, dcr, residual):
    # The command precedes physical turn-on. Charging current pulses
    # can be shorter than one saved sample. Subtracting two large powers
    # from command-gated samples aliases these edges. Instead integrate
    # the squared inductor current with the two path resistances, using
    # switch command for path selection only. Exclude commutation loss.
    x = trace[cur]
    high = trace[gate] > .5
    loss = np.mean(x**2*(dcr+np.where(high,rhs,rls)))
    note(f"{cur} sampled input minus output {residual*1000:.1f} mW, "
         f"coil waveform I²R {loss*1000:.1f} mW, RMS {np.mean(x*x)**.5:.4f} A")
    return loss


hot = []
for name, pout, eta, i_coil, dcr, theta, src, duty, rhs, rls, sim_loss in (
        ("12 V, LM5164", VOUT12 * I12_WORST, ETA12, I12_WORST, DCR12, THETA12, "BK12 p7 figure 5-2, the 48 V curve; p5", d12, A_RHS, A_RLS,
         trace_conduction(lw,"vai","aq",A_RHS,A_RLS,DCR12,
                          float(VFULL * np.mean(lw["vai"] * (lw["aq"] > 0.5)) - np.mean(lw["v12"]) * I12_WORST))),
        ("5 V, TPS62933", VOUT5 * I5_WORST, ETA5, I5_WORST, DCR5, THETA5, "BK5 p35 figure 10-2, the 12 V curve; p6, TI's own board", d5, B_RHS, B_RLS,
         trace_conduction(w,"vbi","bq",B_RHS,B_RLS,DCR5,
                          float(np.mean(w["v12"] * w["vbi"] * (w["bq"] > 0.5)) - np.mean(w["v5"]) * I5_WORST))),
        ("3.3 V, TLV62569", VOUT33 * LOAD33, ETA33, LOAD33, DCR33, THETA33, "BK3 p11 figure 9; p4", VOUT33 / VOUT5, C_RHS, C_RLS, None)):
    loss = pout * (1 / eta - 1)
    in_coil = i_coil ** 2 * dcr
    in_chip = loss - in_coil
    tj = T_AMBIENT + in_chip * theta
    hot.append(tj)
    conduction = i_coil ** 2 * (duty * rhs + (1 - duty) * rls + dcr)
    line_ = (f"{name}: {pout:.2f} W out at {eta:.0%} (read by eye, {src}) is {loss * 1e3:.0f} mW lost, {in_coil * 1e3:.0f} mW of it in the coil's {dcr * 1e3:.0f} milliohm, "
             f"{in_chip * 1e3:.0f} mW in the chip; x {theta} C/W = {in_chip * theta:.0f} C of rise, junction {tj:.0f} C")
    if sim_loss is None:
        note(line_)
    else:
        report(close(sim_loss, conduction, 0.25), line_ + f". Of that, resistance alone is, by hand, {conduction * 1e3:.0f} mW (current squared x the switches' and coil's resistance); "
               f"waveform estimate {sim_loss * 1e3:.0f} mW (25 % tolerance). Validate total dissipation separately")
p_top = VOUT12 * I12_WORST * (1 / 0.89 - 1) - I12_WORST ** 2 * DCR12
note(f"at the top of the battery's range the 12 V chip loses more: TI's 72 V curve reads 89 % at this load (by eye), {p_top * 1e3:.0f} mW in the chip, {p_top * THETA12:.0f} C of rise. "
     f"The bus stops at {VBAT[-1]} V, between the two curves")
report(max(hot) < TJ_MAX - 25 and T_AMBIENT + p_top * THETA12 < TJ_MAX - 25, f"every junction is at least 25 C under the {TJ_MAX:.0f} C limit: the hottest is {max(hot):.0f} C. NOT COVERED: the thermal "
       f"resistances are for TI's test boards, not ours; the 12 V chip sits beside six MOSFETs that heat the same copper")

# ================================================================ the plot
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
ax = axes[0][0]
ax.plot(chain["t"] * 1e3, chain["vbus"] / 10, color="grey", label="bus / 10")
for n, lab in (("v12", "12 V rail"), ("v5", "5 V rail"), ("v33", "3.3 V rail")):
    ax.plot(chain["t"][::20] * 1e3, chain[n][::20], label=lab)
ax.axvline(T_STEP5 * 1e3, color="grey", linestyle=":", linewidth=0.8)
ax.text(T_STEP5 * 1e3 + 0.05, 8, "both encoder\ncables shorted", fontsize=7)
ax.set_title("Start-up from a dead bus, then the worst load step", fontsize=9); ax.set_xlabel("time, ms"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[0][1]
k = (chain["t"] > T_STEP5 - 0.1e-3) & (chain["t"] < T_STEP5 + 0.4e-3)
ax.plot((chain["t"][k] - T_STEP5) * 1e6, (chain["v5"][k] - VOUT5) * 1e3, label="5 V rail, mV from its level")
ax.plot((chain["t"][k] - T_STEP5) * 1e6, (chain["v12"][k] - v12) * 1e3, label="12 V rail, mV from its level", alpha=0.7)
ax2 = ax.twinx(); ax2.plot((chain["t"][k] - T_STEP5) * 1e6, chain["vbi"][k], color="tab:green", linewidth=0.5, alpha=0.6); ax2.set_ylabel("5 V coil current, A (green)")
ax.set_title(f"The step, close up: {step5:.2f} A more on the 5 V rail", fontsize=9); ax.set_xlabel("time after the step, us"); ax.set_ylabel("mV"); ax.legend(fontsize=7, loc="lower right"); ax.grid(alpha=0.3)
ax = axes[1][0]
m = MODULE + (SWEEP_TOP - MODULE) * np.clip((sw["t"] - SWEEP_T0) / (SWEEP_T1 - SWEEP_T0), 0, 1)
ax.plot(m[::20], sw["v12"][::20], label="12 V rail, V")
ax.plot(m[::20], sw["v5"][::20], label="5 V rail, V")
ax.plot(m[::20], sw["vai"][::20] * 10, linewidth=0.4, alpha=0.6, label="12 V coil current x 10, A")
ax.axvline(mod_touch, color="grey", linestyle=":"); ax.text(mod_touch + 0.01, 3, "limit first\ntouched", fontsize=7)
ax.axvline(MODULE, color="grey", linestyle="--"); ax.text(MODULE + 0.01, 1, "circuit.py's\nassumption", fontsize=7)
ax.set_title("Raising the module's current, both encoder cables shorted, weakest 12 V chip", fontsize=9); ax.set_xlabel("module current at 5 V, A"); ax.legend(fontsize=7, loc="center left"); ax.grid(alpha=0.3)
ax = axes[1][1]
for vin in (VBAT[0], VFULL, VBAT[-1]):
    r = window(runs[vin], 1.48e-3, 1.5e-3)
    ax.plot((r["t"] - r["t"][0]) * 1e6, r["vai"], label=f"bus {vin:g} V")
ax.axhline(A_PEAK_MIN, color="red", linestyle=":"); ax.text(0.2, A_PEAK_MIN + 0.01, "the chip's lowest limit", fontsize=7)
ax.set_title("12 V coil current at the worst load, three battery voltages", fontsize=9); ax.set_xlabel("time, us"); ax.set_ylabel("A"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(HERE / "supplies.png", dpi=110)
print("      plot: supplies.png")
sys.exit(0 if ok else 1)
