#!/usr/bin/env python3
"""The USB block's sums: are the levels and currents between the USB bridge and the FPGA right?

The board has a USB-C socket on the battery side (../decisions.md, 32). One cable powers the logic and writes the
FPGA's flash through an FTDI FT232HQ "bridge" chip. Since 2026-11-29 the FPGA is an ECP5 and the bridge reaches it
through its JTAG port, driven by the open-source tool openFPGALoader (decisions.md, 33). This script works three things
out from the parts in circuit.py alone, beside a hand calculation typed here, and fails if the two differ or a limit
is passed:

  1. A LINE THE BRIDGE PULLS LOW. Each JTAG line has a 10 kohm pull-up (TCK a pull-down) and the bridge drives it
     through 470 ohm, so the line does not reach 0 V. Is it low enough for the FPGA?
  2. A BRIDGE WITH NO SUPPLY (the board on its battery, no cable): how much can flow from the pull-ups into its pins?
  3. SPEED: the resistor and the capacitance of pins and track slow each edge. Is that short beside the tool's clock?

How much the cable has to supply is in blocks.py (section 2), with every other load.

Run with no argument it checks circuit.py beside it. Given the path of another circuit.py it checks that one.

Not covered: anything about a real cable or computer; what the bridge's pins really do with no supply (FTDI does not
say; line 2 assumes the worst, a diode to its dead rail); the capacitance in line 3, which is assumed, not measured;
USB signal quality.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve().parent if len(sys.argv) > 1 else pathlib.Path(__file__).parent))
import circuit  # noqa: E402

RAIL = 3.3
FPGA_LOW_BELOW = 0.8          # V: ECP5 LVCMOS33 input low, most (Lattice FPGA-DS-02012 v3.4, page 57)
DIODE = 0.6                   # V: the assumed drop of a clamp diode inside an unpowered bridge pin (no reference: an assumption)
CLOCK = 6e6                   # Hz: openFPGALoader's default JTAG clock for an FT232H. ASSUMED, not read from its source;
                              # its --freq option sets it (in its help text), and a slower clock only widens the margin
STRAY = 20e-12                # F, ASSUMED: two chip pins and a few centimetres of track on each line

PARTS = [dict(ref=ref, lib=lib_id, value=value, nets=nets, note=note) for _, ref, lib_id, value, _, nets, _, note in circuit.PARTS]
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def ohms(value):
    m = re.match(r"([\d.]+)([kM]?)", value)
    return float(m.group(1)) * {"": 1, "k": 1e3, "M": 1e6}[m.group(2)]


def resistors_on(net):
    """{other net: ohms} for every resistor with one end on `net`."""
    return {next(n for n in p["nets"].values() if n != net): ohms(p["value"]) for p in PARTS if p["lib"] == "Device:R" and net in p["nets"].values()}


series = {p["note"].split(": ")[1]: p for p in PARTS if p["note"].startswith("bridge to FPGA: ")}
wanted = {"JTAG clock": "JTAG_TCK", "JTAG data to the FPGA": "JTAG_TDI", "JTAG data from the FPGA": "JTAG_TDO", "JTAG mode": "JTAG_TMS"}
found = {what: next((n for n in p["nets"].values() if n.startswith("JTAG_")), None) for what, p in series.items()}
report(found == wanted, f"{len(series)} resistors between the bridge and the FPGA's JTAG pins, one on each of TCK, TDI, TDO and TMS")

# ---- 1. a line the bridge pulls low (TMS, TDI; TCK has a pull-down and is pulled high the same way)
worst = 0.0
for what in ("JTAG mode", "JTAG data to the FPGA"):
    p = series.get(what)
    if p is None:
        report(False, f"no resistor between the bridge and {wanted[what]}")
        continue
    line = wanted[what]
    ups = [r for other, r in resistors_on(line).items() if other == "+3V3"]
    if len(ups) != 1:
        report(False, f"{line}: {len(ups)} pull-ups, 1 expected")
        continue
    volts = RAIL * ohms(p["value"]) / (ohms(p["value"]) + ups[0])
    worst = max(worst, volts)
hand = 3.3 * 0.47 / 10.47
report(abs(worst - hand) < 0.005 and worst < FPGA_LOW_BELOW,
       f"the bridge pulling TMS or TDI low through 470 ohm against 10 kohm: by hand 3.3 V x 0.47 / 10.47 = {hand:.2f} V; from the parts {worst:.2f} V; "
       f"the FPGA reads low below {FPGA_LOW_BELOW} V")

# ---- 2. a bridge with no supply
current = max(((RAIL - DIODE) / (ohms(series[w]["value"]) + r) for w in ("JTAG mode", "JTAG data to the FPGA", "JTAG data from the FPGA") if w in series
               for other, r in resistors_on(wanted[w]).items() if other == "+3V3"), default=1.0)
hand = (3.3 - 0.6) / 10.47e3
report(abs(current - hand) < 1e-6 and current < 1e-3,
       f"a bridge with no supply, its pins clamping to its dead rail: by hand (3.3 - 0.6) V / 10.47 kohm = {hand * 1e3:.2f} mA a line; from the parts "
       f"{current * 1e3:.2f} mA; TMS and TCK then both sit low, so the FPGA's JTAG port does not move (NOT VERIFIED: FTDI does not say what its pins do)")

# ---- 3. speed
slowest = max(ohms(p["value"]) for p in series.values()) * STRAY
hand = 470 * 20e-12
half = 0.5 / CLOCK
report(abs(slowest - hand) < 1e-11 and slowest < half / 5,
       f"the slowest edge: by hand 470 ohm x 20 pF = {hand * 1e9:.1f} ns; from the parts {slowest * 1e9:.1f} ns; half a period of a {CLOCK / 1e6:.0f} MHz JTAG clock "
       f"is {half * 1e9:.0f} ns (the 20 pF and the 6 MHz are assumed)")
print("        Not covered: the bridge's pins with no supply (not stated by FTDI); a real cable; the JTAG clock openFPGALoader really uses.")
sys.exit(0 if ok else 1)
