#!/usr/bin/env python3
"""Lesson 20: every signal that crosses the module's socket.

The FPGA is on a bought module (Sipeed Tang Primer 25K, a Gowin GW5A-25) that plugs into two 60-pin sockets.
board/dual/circuit.py, block 2, draws the sockets. This lesson asks four things of what crosses them:
  1. LEVELS: does each chip's "high" and "low" read as high and low at the chip it goes to?
  2. WHILE THE FPGA IS LOADING its design (hundreds of milliseconds after power-on, and again whenever it is
     re-programmed) its pins are not driven: each is pulled UP by a weak current source inside the FPGA. Do the
     pull-down resistors drawn keep both bridges off, the enable gates low and the watchdog unfed?
  3. THE CONVERTERS' SERIAL LINK at the clock fpga/dual/rtl/ads7038_link.v uses: is there time for each bit?
  4. THE MODULE'S SUPPLY through the socket's contacts.
Every resistor value is read from circuit.py when this script runs; DIV and GAP are read from ads7038_link.v.

WHAT IS SIMULATED (ngspice): part 2, as a power-on: the 3.3 V rail rising, every module pin a current source to the
rail, the pull-downs drawn, and the gates that read them taken at their WORST: an input counts as low only at or
under the datasheet's 0.8 V, and as high for anything above. And part 3's slowest wire, the converter's data output
into the pins and trace on it. Parts 1 and 4 are datasheet sums, by hand only.

Documents (PDF pages; files in docs/datasheets, logged in board/datasheet-log.md):
  GW = Gowin DS1103-1.1.1E (the GW5A data sheet)     UG987 = Gowin UG987-1.3.3E (schematic manual)
  UG985 = Gowin UG985 (pin list)     LVC = TI SN74LVC2G08 / 1G08 / 1G74 / 1G123     DRV = TI DRV8353, SLVSDY6A
  ADC = TI ADS7038, SBAS979C     ISO = TI ISO776x, SLLSER1H     RX = TI AM26LV32E, SLLS849E     DF40 = Hirose DF40

THE FPGA'S PULL-UP. "When [PUDC_B] is low, all GPIOs ... will be weakly pull-up" during loading, and "the weak
pull-up strength of the 25K/60K devices is Medium" (UG987 p15, section 3.3). On this package PUDC_B is grounded
inside (UG985, MG121N pin list). GW p63 table 3-16 gives the pull-up current as 150 uA at most for Medium, 400 uA for
Strong, for a pin between 0 V and 0.7 of its supply. circuit.py takes 400 uA; BOTH are run here.

ALLOWANCES, with no datasheet behind them: 10 pF of trace on the data wire; the converter's output taken as the
resistance its VOH figure implies (330 ohm); the rail rising in 1 ms.

NOT COVERED: the FPGA's own pin timing (clock-to-output and set-up at the pins: Gowin's data sheet gives none for
plain I/O; only the place-and-route report can); the gate driver's serial link (the FPGA never selects it today:
cs_drv_n is held high in dual_top.v); the programming pins (JTAG) and READY/DONE; the instant the FPGA changes from
pulled-up to driven (its outputs' first values come from the design); the module plugged in turned half a turn;
static discharge; the three encoder inputs on bank 5, whose supply is the module's own 3.3 V and not the board's.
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


def simulate(name, body, saved, tend, maxstep):
    cir = (f"* Lesson 20, {name}: written by run.py, do not edit\n.options method=gear reltol=1e-3\n" + body +
           f".control\ntran {maxstep} {tend} 0 {maxstep} uic\nset filetype=binary\nwrite {name}.raw {' '.join(saved)}\n.endc\n.end\n")
    (HERE / f"socket_{name}.cir").write_text(cir)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(HERE / f"socket_{name}.cir", tmp)
        subprocess.run(["ngspice", "-b", f"socket_{name}.cir"], cwd=tmp, check=True, capture_output=True, timeout=300)
        raw = (pathlib.Path(tmp) / f"{name}.raw").read_bytes()
    head, data = raw.split(b"Binary:\n", 1)
    nvar = int(re.search(rb"No. Variables:\s*(\d+)", head).group(1))
    npts = int(re.search(rb"No. Points:\s*(\d+)", head).group(1))
    d = np.frombuffer(data, dtype=np.float64, count=nvar * npts).reshape(npts, nvar)
    return {n: d[:, i] for i, n in enumerate(["t"] + [re.sub(r"v\((.*)\)", r"\1", s).lower() for s in saved])}


# ---------------------------------------------------------------- from circuit.py
SOCKET = {net for net in circuit.socket_nets().values() if net} - {"GND", "+3V3", "+5V", "MOD_3V3"}
RES = [(value_of(value), nets, note_) for _, _, lib, value, _, nets, _, note_ in circuit.PARTS if lib == "Device:R"]
PULL_DOWNS = {next(n for n in nets.values() if n != "GND"): r for r, nets, _ in RES if "GND" in nets.values() and SOCKET & set(nets.values()) and "JTAG" not in "".join(nets.values())}
PULL_UPS = {next(n for n in nets.values() if n != "+3V3"): r for r, nets, _ in RES if "+3V3" in nets.values() and SOCKET & set(nets.values())}
VALUES = {value for _, _, _, value, *_ in circuit.PARTS}
for chip in ("DRV8353RSRGZR", "ADS7038IRTER", "ISO7763DWR", "AM26LV32EIPWR", "SN74LVC2G08DCTR", "SN74LVC1G74DCTR", "SN74LVC1G123DCTR"):     # order codes since decisions.md 42 e
    assert chip in VALUES, f"{chip} is no longer in circuit.py: this lesson's tables need another look"
R_RX = next(r for r, _, n in RES if n == "into the module: CAN_RX")
NOTES = {note_: value for _, _, _, value, _, _, _, note_ in circuit.PARTS}
R_EN = value_of(NOTES["pull-down: off unless told otherwise"])

# ---------------------------------------------------------------- datasheet figures
VCC = 3.3
FPGA = {"voh": VCC - 0.4, "vol": 0.4, "vih": 2.0, "vil": 0.8}            # LVCMOS33: GW p71-72 (table 3-23, GW5A-25)
I_LEAK_FPGA, C_FPGA = 10e-6, 8e-12                                       # GW p63 (leakage), p64 (C1): table 3-16, GW5A-25
IPU = {"Medium (what Gowin's manual says this FPGA uses)": 150e-6, "Strong (the largest in the table; circuit.py's figure)": 400e-6}   # GW p63 table 3-16
LVC_VIH, LVC_VIL, LVC_II = 2.0, 0.8, 5e-6                                # LVC p5 (2G08, 1G08), p6 (1G74), p4 (1G123): 3 to 3.6 V
LVC_VOH, LVC_VOL = VCC - 0.1, 0.1                                        # at 100 uA: LVC p6
DRV_VIH, DRV_VIL, DRV_OD = 1.5, 0.8, 0.125                               # DRV p12
ADC_VIH, ADC_VIL, ADC_VOH, ADC_VOL = 0.7 * VCC, 0.3 * VCC, 0.8 * VCC, 0.4    # ADC p5
ISO_VIH, ISO_VIL, ISO_VOH, ISO_VOL = 0.7 * VCC, 0.3 * VCC, VCC - 0.3, 0.3    # ISO p7, p15
RX_VOH, RX_VOL = 2.4, 0.5                                                # at 5 mA: RX p5
ADC = {"fclk": 60e6, "su_csck": 3.5e-9, "su_ckdi": 1.5e-9, "ht_ckdi": 2e-9, "d_ckcs": 6e-9, "wh_csz": 200e-9, "conv": 600e-9, "d_ckdo": 16e-9}   # ADC p6, p7
CONTACT_A = 0.3                                                          # A a contact: DF40 p5
MODULE_MIN = 3.6                                                         # V: Sipeed's specification, 1.4 (Working Conditions)

print("Lesson 20: the module's socket")

# ================================================================ 1. levels
print("1. Levels, by hand: the sender's worst high and low against what the receiver needs (all on the one 3.3 V rail)")
r_od = max(PULL_UPS.get("M1_nFAULT", 0), PULL_UPS.get("M1_MISO", 0))
links = [
    ("FPGA -> the logic gates, latch and watchdog (switch commands, enable request, trip reset, watchdog kick)", FPGA["voh"], LVC_VIH, FPGA["vol"], LVC_VIL, "GW p71-72; LVC"),
    ("FPGA -> converters (clock, data in, chip select)", FPGA["voh"], ADC_VIH, FPGA["vol"], ADC_VIL, "GW p71-72; ADC p5"),
    ("FPGA -> gate driver (clock, data in, chip select)", FPGA["voh"], DRV_VIH, FPGA["vol"], DRV_VIL, "GW p71-72; DRV p12"),
    ("FPGA -> isolator (CAN_TX)", FPGA["voh"], ISO_VIH, FPGA["vol"], ISO_VIL, "GW p71-72; ISO p7"),
    ("logic gates -> gate driver (INHx, INLx, ENABLE)", LVC_VOH, DRV_VIH, LVC_VOL, DRV_VIL, "LVC p6; DRV p12"),
    ("converters' data out -> FPGA", ADC_VOH, FPGA["vih"], ADC_VOL, FPGA["vil"], "ADC p5; GW p71-72"),
    (f"gate driver's open-drain outputs with their pull-ups ({r_od / 1e3:.0f}k at most) -> FPGA", VCC - I_LEAK_FPGA * r_od, FPGA["vih"], DRV_OD, FPGA["vil"], "DRV p12; GW p63, p71-72"),
    ("trip latch -> FPGA", LVC_VOH, FPGA["vih"], LVC_VOL, FPGA["vil"], "LVC p7; GW p71-72"),
    ("encoder receivers -> FPGA", RX_VOH, FPGA["vih"], RX_VOL, FPGA["vil"], "RX p5, at 5 mA; GW p71-72"),
    (f"isolator -> FPGA (CAN_RX, through {R_RX / 1e3:.0f}k)", ISO_VOH - I_LEAK_FPGA * R_RX, FPGA["vih"], ISO_VOL + I_LEAK_FPGA * R_RX, FPGA["vil"], "ISO p15; GW p71-72"),
]
worst = None
for name, voh, vih, vol, vil, src in links:
    hi, lo = voh - vih, vil - vol
    report(hi > 0 and lo > 0, f"{name}: high {voh:.2f} V against {vih:.2f} V needed ({hi:+.2f} V to spare), low {vol:.2f} V against {vil:.2f} V ({lo:+.2f} V) [{src}]")
    if worst is None or min(hi, lo) < worst[0]:
        worst = (min(hi, lo), name)
note(f"the least to spare is {worst[0]:.2f} V: {worst[1]}. Its figure is the receiver chip's at 5 mA; an FPGA pin takes microamps, where the datasheet promises 3.2 V")

# ================================================================ 2. while the FPGA is loading
print("2. While the FPGA is loading: every pin pulled UP inside it, against the pull-downs drawn")
kinds = sorted(set(PULL_DOWNS.values()))
by_r = {r: sorted(n for n, x in PULL_DOWNS.items() if x == r) for r in kinds}
note("pull-downs on lines the module drives, from circuit.py: " + "; ".join(f"{r / 1e3:g}k on {len(ns)} lines ({', '.join(sorted({re.sub(r'^M[12]_', '', n) for n in ns}))})" for r, ns in by_r.items()))
GATED = {n: r for n, r in PULL_DOWNS.items() if re.search(r"INH_|INL_|FPGA_EN|TRIP_RESET|WDT_KICK", n)}
assert len(GATED) == 17 and "WDT_KICK" in GATED, "the lines read by gates are not the 17 this lesson expects"
R_GATED = max(GATED.values())


def loading(name, ipu, r_cmd, r_kick):
    """Power-on with the FPGA blank. One switch command, one enable request, the watchdog's kick; gates at their worst."""
    worst_gate = lambda out, expr: f"B{out} {out}t 0 V = ({expr}) ? v(v33) : 0\nR{out} {out}t {out} 100\nC{out} {out} 0 10p ic=0\n"
    hi = lambda n: f"v({n}) > {LVC_VIL}"
    body = "V33 v33 0 PWL(0 0 1m 3.3)\n"
    for n, r in (("inh", r_cmd), ("fpga_en", r_cmd), ("kick", r_kick)):
        body += f"B{n}pu 0 {n} I = min({ipu + LVC_II} * v(v33) / 3.3, (v(v33) - v({n})) / 100)\nR{n} {n} 0 {r}\nC{n} {n} 0 {C_FPGA + 10e-12} ic=0\n"
    body += (worst_gate("drv_inh", hi("inh"))                                         # trip gate: the trip latch taken as "not tripped"
             + worst_gate("wdt_ok", hi("kick"))                                       # the watchdog: ANY level that is not surely low taken as a kick
             + worst_gate("en_req", hi("fpga_en")) + worst_gate("sys_ok", hi("wdt_ok"))   # the stop line taken as "run"
             + worst_gate("en", f"{hi('en_req')} && {hi('sys_ok')}") + f"Rpden en 0 {R_EN}\n")
    return simulate(name, body, ["v(v33)", "v(inh)", "v(fpga_en)", "v(kick)", "v(drv_inh)", "v(en)", "v(wdt_ok)"], 4e-3, 2e-6)


runs = {}
for i, (label, ipu) in enumerate(IPU.items()):
    r = runs[label] = loading(f"loading_{i}", ipu, R_GATED, GATED["WDT_KICK"])
    hand = (ipu + LVC_II) * R_GATED
    sim = float(r["inh"].max())
    off = max(float(r[n].max()) for n in ("drv_inh", "en", "wdt_ok"))
    report(close(sim, hand, 0.02) and sim <= LVC_VIL and off < 0.1,
           f"pull-up {label}, {ipu * 1e6:.0f} uA, with the gate's own {LVC_II * 1e6:.0f} uA of input current: by hand ({ipu * 1e6:.0f} + {LVC_II * 1e6:.0f}) uA x {R_GATED / 1e3:g}k = {hand:.2f} V; "
           f"simulated {sim:.2f} V (within 2 %). A gate reads low at {LVC_VIL} V or under: {LVC_VIL - sim:+.2f} V to spare. Through the power-on the gate driver's inputs, its ENABLE and the "
           f"watchdog's output never rise (highest {off * 1e3:.0f} mV): both bridges stay off")
i_fail = LVC_VIL / R_GATED - LVC_II
note(f"it would fail at a pull-up of {LVC_VIL} V / {R_GATED / 1e3:g}k - {LVC_II * 1e6:.0f} uA = {i_fail * 1e6:.0f} uA: {i_fail / 400e-6:.2f} times the largest figure in Gowin's table, {i_fail / 150e-6:.1f} times the Medium one")
old = loading("loading_old", 400e-6, 4.7e3, 10e3)
report(float(old["en"].max()) > 3.0 and float(old["drv_inh"].max()) > 3.0,
       f"THE CHECK CAN FAIL (a planted case): the values of before 2026-12-10, 4.7k on the commands and 10k on the kick, against 400 uA: the lines sit at {old['inh'].max():.2f} V and "
       f"{old['kick'].max():.2f} V, and with the gates at their worst ENABLE reaches {old['en'].max():.1f} V and a switch command {old['drv_inh'].max():.1f} V. This line passes when the model shows that")
others = {n: r for n, r in PULL_DOWNS.items() if n not in GATED}
if others:
    note("pull-downs on module lines that no gate reads: " + ", ".join(f"{re.sub(r'^M[12]_', '', n)} {r / 1e3:g}k" for n, r in sorted(others.items())[:4])
         + ": the converters' filter-setting pins, driven by the converter and not by the FPGA; not part of this sum")
ups = sorted({re.sub(r"^M[12]_", "", n) for n in PULL_UPS})
note(f"lines with a pull-up to 3.3 V on the board ({', '.join(ups)}): the FPGA's pull-up helps them. The chip selects stay high (nothing selected), CAN_TX stays high through the FPGA's "
     f"pull-up alone (\"recessive\": the bus is left alone; the isolator's input takes 10 uA at most, ISO p13)")
note("the watchdog (SN74LVC1G123) fires on a RISING edge of the kick line past its threshold (LVC1G123 p1, p12). A line resting at 0.6 V gives none, so its output stays low and "
     "SYS_OK with it. That, and the 1.5k on the enable requests, are two separate reasons ENABLE stays low")

# ================================================================ 3. the converters' serial link
print("3. The converters' serial link at the FPGA's clock rate (fpga/dual/rtl/ads7038_link.v)")
link = (ROOT / "fpga/dual/rtl/ads7038_link.v").read_text()
DIV, GAP = (int(x) for x in re.search(r"parameter DIV = (\d+), parameter GAP = (\d+)", link).groups())
TQ = 1 / 36e6
assert "div == DIV / 2 - 1) begin sclk <= 1'b1; sha <= {sha[10:0], miso_a}" in link and "if (div == DIV - 1)" in link, "ads7038_link.v's clocking has changed: read it again"
half = DIV / 2 * TQ
R_ADC = (VCC - ADC_VOH) / 2e-3                                           # ohm: the VOH row is at 2 mA (ADC p5)
C_WIRE = C_FPGA + 10e-12 + 5e-12                                         # FPGA pin, trace (ALLOWANCE), the gate driver's pin on the same wire (ALLOWANCE)
R_MISO = PULL_UPS["M1_MISO"]
T0 = 20e-9
edge = simulate("miso", f"Vrise a 0 PWL(0 0 {T0} 0 {T0 + 1e-10} 3.3)\nRa a up {R_ADC}\nRpu v33 up {R_MISO}\nV33 v33 0 3.3\nCup up 0 {C_WIRE} ic={VCC * R_ADC / (R_ADC + R_MISO)}\n"
                f"Vfall b 0 PWL(0 3.3 {T0} 3.3 {T0 + 1e-10} 0)\nRb b dn {R_ADC}\nRpd v33 dn {R_MISO}\nCdn dn 0 {C_WIRE} ic=3.3\n", ["v(up)", "v(dn)"], 120e-9, 1e-10)
tau = R_ADC * C_WIRE
v_low = VCC * R_ADC / (R_ADC + R_MISO)                                   # the pull-up holds the low level a little up
t_fall_hand = tau * R_MISO / (R_ADC + R_MISO) * math.log((VCC - v_low) / (FPGA["vil"] - v_low))
t_rise_hand = tau * R_MISO / (R_ADC + R_MISO) * math.log((VCC - v_low) / (VCC - FPGA["vih"]))
t_rise = float(edge["t"][np.argmax(edge["up"] >= FPGA["vih"])]) - T0
t_fall = float(edge["t"][np.argmax(edge["dn"] <= FPGA["vil"])]) - T0
report(close(t_fall, t_fall_hand, 0.05) and close(t_rise, t_rise_hand, 0.05),
       f"the data wire's edge: the converter's output ({R_ADC:.0f} ohm at worst, from its VOH row) into {C_WIRE * 1e12:.0f} pF of pins and trace, with the {R_MISO / 1e3:.1f}k pull-up drawn: "
       f"by hand {t_rise_hand * 1e9:.1f} ns to rise past the FPGA's {FPGA['vih']} V and {t_fall_hand * 1e9:.1f} ns to fall past {FPGA['vil']} V; simulated {t_rise * 1e9:.1f} and {t_fall * 1e9:.1f} ns (within 5 %)")
left = half - ADC["d_ckdo"] - max(t_fall, t_rise)
report(1 / (DIV * TQ) <= ADC["fclk"] and left > 20e-9,
       f"READING: a bit is {DIV} clocks, {1 / (DIV * TQ) / 1e6:.0f} MHz (the part allows {ADC['fclk'] / 1e6:.0f}, ADC p6). The converter changes its data on the clock's falling edge and the FPGA samples "
       f"{DIV // 2} clocks later, {half * 1e9:.1f} ns. Less the converter's {ADC['d_ckdo'] * 1e9:.0f} ns (p7) and the wire's {max(t_fall, t_rise) * 1e9:.1f} ns: {left * 1e9:.1f} ns are left for the FPGA's own "
       f"delays, out through the clock pin and in through the data pin. THOSE ARE NOT IN GOWIN'S DATA SHEET; asked for here: 20 ns left, which is most of a clock")
checks = [("data to the converter is steady before its rising clock edge", half, ADC["su_ckdi"]), ("and after it", half, ADC["ht_ckdi"]),
          ("chip select low before the first rising edge (2 clocks, read from the state machine)", 2 * TQ, ADC["su_csck"]),
          ("last falling edge to chip select high (1 clock)", TQ, ADC["d_ckcs"]), (f"chip select high (GAP = {GAP} clocks)", GAP * TQ, ADC["wh_csz"])]
report(all(have > need for _, have, need in checks), "WRITING, and the chip select: " + "; ".join(f"{what}: {have * 1e9:.1f} ns against {need * 1e9:.1f} ns needed" for what, have, need in checks) + " (ADC p6)")
spare = GAP * TQ - ADC["conv"]
report(spare > 0, f"THE CONVERSION: the converter needs up to {ADC['conv'] * 1e9:.0f} ns after chip select rises (ADC p7); the FPGA waits GAP = {GAP} clocks, {GAP * TQ * 1e9:.0f} ns: {spare * 1e9:.0f} ns to spare, "
       f"{spare / TQ:.1f} of a clock. It is enough on paper and THIN: the two chip-select edges need only differ by {spare * 1e9:.0f} ns at the converter for it to be gone. "
       f"GAP = {GAP + 1} would give {(GAP + 1) * TQ * 1e9 - ADC['conv'] * 1e9:.0f} ns (a change in ads7038_link.v, not in the circuit)")

# ================================================================ 4. the module's supply
print("4. The module's supply through the socket, by hand")
nets = circuit.socket_nets()
pins5 = sum(1 for n in nets.values() if n == "+5V")
pins33 = sum(1 for n in nets.values() if n == "+3V3")
pinsg = sum(1 for n in nets.values() if n == "GND")
mod5 = next(n * each for what, n, each, _ in circuit.LOADS["+5V"] if "module" in what) * 1e-3
mod33 = sum(n * each for what, n, each, _ in circuit.LOADS["+3V3"] if "module" in what or "FPGA" in what) * 1e-3
report(mod5 < pins5 * CONTACT_A and mod33 < pins33 * CONTACT_A / 3 and mod5 + mod33 < pinsg * CONTACT_A,
       f"contacts at {CONTACT_A} A each (DF40 p5): {pins5} carry the 5 V, good for {pins5 * CONTACT_A:.1f} A against the {mod5 * 1e3:.0f} mA circuit.py assumes (lesson 17: the 12 V rail gives out near "
       f"0.7 to 1.2 A, before the contacts do); {pins33} carry the banks' 3.3 V, two a bank, {2 * CONTACT_A:.1f} A a bank against {mod33 * 1e3:.0f} mA for all three; {pinsg} ground contacts")
note(f"the 5 V at the module, against the module's {MODULE_MIN} V: not worked here. sim/17_supplies checks the rail's tolerance and its steps, and sim/19_encoder_ports "
     f"a dead short at an encoder connector; each of those checks fails before the module could see under {MODULE_MIN} V")

# ================================================================ the plot
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
ax = axes[0]
for (label, _), r in zip(IPU.items(), runs.values()):
    ax.plot(r["t"] * 1e3, r["inh"], label=f"a command line, pull-up {label.split(' ')[0]}")
ax.plot(old["t"] * 1e3, old["inh"], linestyle="--", label="the old 4.7k, pull-up Strong")
ax.plot(old["t"] * 1e3, old["v33"], color="grey", linewidth=0.6, label="3.3 V rail")
ax.axhline(LVC_VIL, color="red", linestyle=":"); ax.text(0.05, LVC_VIL + 0.05, "a gate reads low at or under this", fontsize=7)
ax.set_title("Power-on with the FPGA blank: a pulled-down line", fontsize=9); ax.set_xlabel("time, ms"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[1]
r = list(runs.values())[-1]
ax.plot(r["t"] * 1e3, r["en"], label="ENABLE, as drawn"); ax.plot(old["t"] * 1e3, old["en"], linestyle="--", label="ENABLE, the old values")
ax.set_title("The gate driver's ENABLE, gates taken at their worst", fontsize=9); ax.set_xlabel("time, ms"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[2]
ax.plot((edge["t"] - T0) * 1e9, edge["up"], label="rising"); ax.plot((edge["t"] - T0) * 1e9, edge["dn"], label="falling")
ax.axhline(FPGA["vih"], color="grey", linestyle=":"); ax.axhline(FPGA["vil"], color="grey", linestyle=":"); ax.axvline(half * 1e9 - ADC["d_ckdo"] * 1e9, color="red", linestyle=":")
ax.text(half * 1e9 - ADC["d_ckdo"] * 1e9 - 1, 1.4, "the FPGA samples here\n(less its own delays)", fontsize=7, ha="right")
ax.set_xlim(-2, 60); ax.set_title("The converter's data wire, from the moment its output changes", fontsize=9); ax.set_xlabel("time, ns"); ax.set_ylabel("V"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(HERE / "module_socket.png", dpi=110)
print("      plot: module_socket.png")
sys.exit(0 if ok else 1)
