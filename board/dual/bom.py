#!/usr/bin/env python3
"""The two-channel board's bill of materials, what it costs, and whether each resistor and capacitor is rated for its place.

Run:  python3 board/dual/bom.py            (writes out/bom.csv, prints the tables, exits 1 if a check fails)

A "bill of materials" (BOM) is the shopping list: every different part once, with how many and which positions.
Three things are done here, all from circuit.py as it stands:

  1. THE LIST. Identical parts are grouped (same value, same footprint, same symbol). out/bom.csv has one row a line.
  2. THE RATINGS. circuit.py names a maker's part for the chips, but most resistors and capacitors are only a value
     ("10k", "100n"). For each of those this script works out what the part must stand where it sits, and checks it:
       - a capacitor whose value states a voltage ("1u 16V") FAILS when that voltage is under 1.2 times the worst
         voltage across it (20 % margin);
       - a resistor FAILS when it dissipates more than half its package's rated power, or sees more than the
         package's rated voltage.
     Since 2026-12-10 every capacitor's value must name its voltage and its kind (X7R, C0G, ...), and a value that does
     not FAILS, with the rating it needs; the voltage must be MORE than 1.2 times the worst (it was "at least").
  2b. THE MAKER'S PART NUMBERS (since 2026-12-10): every chip, MOSFET, fuse and thermistor must be a code read from the
     maker's own ordering table (ORDER_SOURCE); a header that takes a shorting link must have the link as a line
     (circuit.LOOSE_PARTS).
  3. THE COST at 1, 10 and 100 boards, with the FPGA module as its own line.

WHERE THE PRICES COME FROM, and how far to trust them (three kinds, marked on every line):
  "lcsc"     docs/research/price-estimate/lcsc-prices.json: read from LCSC's own search pages on 2026-11-29, 11-30 and
             12-06 by tools/price (the method of docs/research/price-estimate.md). DATED: not read again for this list.
             The scripts need Selenium and geckodriver, which this machine (Arch since 2026-12-09) does not have.
  "stand-in" the same file, but for a neighbouring part: one typical resistor or capacitor priced for every value of
             its kind, as price-estimate.md did.
  "snippet"  a web search's summary of a seller's page, read 2026-12-10. The seller's page itself could NOT be read
             (LCSC's pages come back without prices to a plain fetch; DigiKey refuses). The summaries carry no date
             of their own. Weak evidence: a figure to be checked by eye before ordering.
  "guess"    no price found anywhere; a placeholder, said so.

HAND CALCULATIONS: the figures in BY_HAND were worked with a calculator from the datasheet numbers quoted beside
them; the script fails if what it computes differs by more than 1 %. The cost totals are in RECORDED and in BOM.md;
the script fails if either no longer matches (the circuit or a price changed: BOM.md must be written again).

NOT COVERED: the bare board, assembly, shipping, duty; spares; a seller's minimum order (printed, not in the totals);
prices after the dates above; capacitors' loss of capacitance under voltage ("DC bias"), ripple current and
temperature; resistors' pulse ratings; any surge (a load dump, a wrong plug) beyond the steady worst case named for
each net; whether a footprint fits the part priced. The chips' own ratings are circuit.py's and check.py's work.
"""
import collections
import csv
import json
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import circuit  # noqa: E402
import resistors  # noqa: E402
import ceramics  # noqa: E402

ROOT = HERE.parents[1]
LCSC = json.loads((ROOT / "docs" / "research" / "price-estimate" / "lcsc-prices.json").read_text())
BOARDS = (1, 10, 100)
MARGIN = 1.2            # a capacitor's rated voltage must be at least this times the worst voltage across it
HALF = 0.5              # a resistor may dissipate at most this share of its rated power

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


# ====================================================================================================================
# 1. Datasheet figures used below. Each was read from the PDF in docs/datasheets with pdftotext on 2026-12-10.
# ====================================================================================================================
BUS_V = circuit.ENTRY["bus_trip_V"]     # 60.3 V: the over-voltage trip (circuit.py, "over-voltage trip level"). The steady worst case.
F_PWM = 20e3                            # Hz, the switching frequency (the task's figure; fpga/dual)
I_PHASE = (70.0, 76.0)                  # A, the phase current the board is designed for; 76 A is the worst

R0603_W, R0603_V = 0.10, 75.0           # Vishay D/CRCW e3 (vishay_dcrcwe3.pdf) p2: D11/CRCW0603 e3, "Rated dissipation, P70" 0.10 W,
#                                         "Operating voltage, Umax" 75 V (the standard column; the "power" column is 0.125 W)
# Panasonic ERJP08F1200V, AOA0000C331 p2. Use the power-limited
# continuous RMS value for a 120 ohm part with 2% resistance allowance.
R1206_W = 0.66
R1206_V = (R1206_W * 117.6) ** 0.5
R1206_CRL_W = 0.50                      # Bourns CRL (bourns_crl.pdf) p1: "Power Rating @ 70 C (W)", CRL1206, 0.50
R1206_CRL_W_SELLERS = 0.25              # what RS and Farnell print for CRL1206-FW-R270ELF (search summaries, 2026-12-10): a disagreement, see BOM.md
SHUNT_W = 6.0                           # Bourns CSS2H-2512 (bourns_css2h-2512.pdf) p1: CSS2H-2512R-L500x, "0.5 mohm / 6 W", power rating at 70 C
SHUNT_OHM = 0.5e-3
# THE SHUNT'S RATING FALLS WITH ITS TERMINAL TEMPERATURE (pin review of 2026-12-10, P0; decisions.md 42 n): 100 % to 70 C,
# then a straight line to 0 at 170 C (bourns_css2h-2512.pdf p3, "Terminal Temperature Derating Curve", read on the
# rendered page; p1 footnote 1: the 6 W is at a 70 C TERMINAL). Until 2026-12-10 the 6 W was used at any temperature.
SHUNT_DERATE = (70.0, 170.0)
# ASSUMED, not measured or modelled: the frame at 50 C (sim/06_heat_path/DUAL.md) plus the phase copper's own rise
# beside the shunt, 32 C on phase B (LAYOUT.md, the phase-link table; a figure one layout run old). The low-side
# MOSFET's drain tab is on the same copper and its heat is NOT counted: the terminal may well be hotter.
SHUNT_T_TERMINAL = 50.0 + 32.0


def shunt_rating(t_terminal):
    """W the shunt is rated for at a terminal temperature (p3's line)."""
    lo, hi = SHUNT_DERATE
    return SHUNT_W * max(0.0, min(1.0, (hi - t_terminal) / (hi - lo)))
QG_MAX = 139e-9                         # C, Infineon IPB027N10N5 (ipb027n10n5.pdf) p4: "Gate charge total" Qg 112 typ, 139 max nC, VGS 0 to 10 V
VCP_MAX = 12.0                          # V above VDRAIN, TI DRV8353 (drv8353.pdf) p12: "VCP operating voltage with respect to VDRAIN", max, VM = 15 V row
VGLS_MAX = 16.0                         # V, same page: "VGLS operating voltage with respect to GND", max, VM = 15 V row (the highest VM tabulated)
DVDD_MAX = 5.25                         # V, same page: "DVDD regulator voltage", max
VCC_MAX = 7.4                           # V, drv8353.pdf p16: "VCC regulator voltage" 6.6 / 7 / 7.4
BST_LM5164 = 5.5                        # V, lm5164.pdf p4: absolute maximum "BST to SW" 5.5
BST_TPS62933 = 5.5                      # V, tps62933.pdf p5: recommended "BST-SW" 5.5 at most (absolute maximum 6)
CAN_VOD_MAX = 3.0                       # V, tcan1044a-q1.pdf p6: VOD(DOM), 50 to 65 ohm load, 1.5 min, 3 max
CAN_DOMINANT_SHARE = 5 / 6              # at most five equal bits in a row before CAN inserts an opposite one ("bit stuffing"): an
#                                         assumption for the worst steady traffic, not a datasheet figure
ENC_LIMIT_A = 0.610                     # A, the encoder supply's limit at its most: circuit.py, "499 / 551 / 610 mA", TPS2553 p16-17
ENC_VOD = 5.25                         # V differential RMS bound, subject to overshoot measurements
RAIL_TOL = 1.05                         # an ALLOWANCE of +5 % on each regulated rail (reference and 1 % resistors). Not a datasheet figure.
CABLE_5V = 5.5                          # V, the CAN cable's 5 V at most: circuit.py, "the cable's 5 V present (5.5 V at most)"
WRONG_PLUG_V = 24.0                     # V on the stop wire by mistake: the fault circuit.py says the board survives (block 7)

# ====================================================================================================================
# 2. The worst steady voltage on each net.  kind: "fixed" (a rail), "driven" (anything between lo and hi), or
#    "solved" (a point inside a chain of resistors: worked out from the rails by the solver below).
# ====================================================================================================================
V33, V5, V12 = 3.3 * RAIL_TOL, 5.0 * RAIL_TOL, 12.09 * RAIL_TOL
NET_RULES = [   # (pattern on the net's name with M1_/M2_ removed, kind, lo, hi, why)
    (r"MON(5|33|12)_(MID|UV|OV)", "solved", None, None, "inside supply window divider"),
    (r"STOP_OK|WDT_OK|RAIL_OK|PWM_OK|STOP_ISO|FAR_LOST", "driven", 0., V33, "3.3 V interlock"),
    (r"RAIL_RAW|PG33", "driven", 0., V5, "including 5 V to PG solder bridge"),
    (r"DUMP_REF", "fixed", 2.46, 2.54, "LM4040C25Q full temperature and current range in use"),
    (r"DUMP_(?:DRV_|G_)?[AB]", "driven", 0, V12, "comparator pull-up and gate supply"),
    (r"DUMP_(?:IN_|MID_)[AB]|DUMP_EN", "solved", None, None, "brake sensing and enable dividers"),
    (r"DUMP_SW_[AB]", "driven", 0, BUS_V+1., "drain clamped by recirculation path, overshoot open"),
    (r"GND|GND_F", "fixed", 0, 0, "ground"),
    (r"VBUS|BATT_P", "fixed", BUS_V, BUS_V, "the bus at its over-voltage trip, 60.3 V"),
    (r"\+3V3|\+3V3_ADC|MOD_3V3", "fixed", V33, V33, "3.3 V + 5 % (allowance)"),
    (r"\+5V", "fixed", V5, V5, "5 V + 5 % (allowance)"),
    (r"\+12V|BK12_RA", "fixed", V12, V12, "12.09 V + 5 % (allowance); BK12_RA averages to the output"),
    (r"\+5V_F", "fixed", CABLE_5V, CABLE_5V, "the CAN cable's 5 V, 5.5 V at most (circuit.py)"),
    (r"MOT_[ABC]|BIAS_MID", "driven", 0, BUS_V, "a motor wire: ground to the bus"),
    (r"BK12_SW", "driven", 0, BUS_V, "the 12 V regulator's switching point: ground to the bus"),
    (r"BK5_SW", "driven", 0, V12, "the 5 V regulator's switching point: ground to 12 V"),
    (r"SENS_MID_[ABC]|SENS_[ABC]|VBUS_SENSE_MID|VBUS_SENSE|OV_SENSE_MID|OV_SENSE_TAP|OV_SENSE|HI_TEST|OV_TEST|OC_HI_REF|OC_LO_REF|OV_TRIP_REF|BK12_FB|BK5_FB|BK33_FB|TEMP_FET",
     "solved", None, None, "inside a resistor chain"),
    (r"VGLS", "driven", 0, VGLS_MAX, "DRV8353 p12: 16 V at most"),
    (r"DVDD", "driven", 0, DVDD_MAX, "DRV8353 p12: 5.25 V at most"),
    (r"BUCK_VCC", "driven", 0, VCC_MAX, "DRV8353 p16: 7.4 V at most"),
    (r"ENC_SW|\+5V_ENC|ENC_[ABZ][PNTC]|ENC_ILIM", "driven", 0, V5, "the encoder's 5 V and its wires (a 5 V encoder)"),
    (r"RUN_F_IN|RUN_F", "driven", 0, CABLE_5V, "the stop wire, driven from the cable's 5 V"),
    (r"BK12_RON|BK5_SS", "driven", 0, 5.5, "a regulator's setting pin: 5.5 V taken as an allowance (pin level not read)"),
    # logic and small-signal nets on the 3.3 V side: anywhere between ground and 3.3 V
    (r"nFAULT|MISO|EN|IN[HL]_[ABC]|FPGA_EN|TRIP_RESET|WDT_KICK|WDT_C|WDT_RC|CS_ADC|CS_DRV|TRIP_OK|TRIP_OK_G|TRIP_MON|OC|OC_N_CLEAN|OC_N|CURR_FILTER|PHASE_FILTER|"
     r"SO_[ABC]|CURR_[ABC]|CF_[ABC]|PF_[ABC]|TRIP_[ABC]|TEMP_MOTOR_IN|TEMP_MOTOR|ADC[12]_DECAP|CAN_RX|CAN_RX_R|JTAG_TCK|JTAG_TMS|MOD_DONE|MOD_READY|"
     r"RUN|RUN_NOR|SYS_OK|SYS_OK_R",
     "driven", 0, V33, "a 3.3 V logic or measuring line"),
    # handled by a rule of their own in SPECIAL_R / SPECIAL_C, never by these ranges:
    (r"GH_[ABC]|GL_[ABC]|PH_[ABC]|VCP|CPH|CPL|BK12_BST|BK5_BST|CANH|CAN_TERM", "special", None, None, "see the part's own rule"),
]


def strip(net):
    return re.sub(r"^M[12]_", "", net)


def rule(net):
    for pattern, kind, lo, hi, why in NET_RULES:
        if re.fullmatch(pattern, strip(net)):
            return kind, lo, hi, why
    raise SystemExit(f"bom.py: no voltage is given for the net {net}: add it to NET_RULES")


def ohms(value):
    m = re.match(r"([\d.]+)\s*([kM]?)", value)
    return float(m.group(1)) * {"": 1.0, "k": 1e3, "M": 1e6}[m.group(2)]


def farads(value):
    m = re.match(r"([\d.]+)\s*([pnu])", value)
    return float(m.group(1)) * {"p": 1e-12, "n": 1e-9, "u": 1e-6}[m.group(2)]


def kind_of(lib):
    return lib.split(":")[1]


RESISTORS = [p for p in circuit.PARTS if kind_of(p[2]) in ("R", "Thermistor_NTC")]
CAPS = [p for p in circuit.PARTS if kind_of(p[2]) in ("C", "C_Polarized")]


def solve():
    """Voltages of the "solved" nets: every rail at its figure, every driven net at its HIGH end, no current into a chip."""
    nodes = sorted({n for p in RESISTORS for n in (p[5]["1"], p[5]["2"]) if rule(n)[0] == "solved"})
    index = {n: i for i, n in enumerate(nodes)}
    g, i_in = np.zeros((len(nodes), len(nodes))), np.zeros(len(nodes))
    for p in RESISTORS:
        a, b, s = p[5]["1"], p[5]["2"], 1 / ohms(p[3])
        for x, y in ((a, b), (b, a)):
            if x in index:
                g[index[x], index[x]] += s
                if y in index:
                    g[index[x], index[y]] -= s
                else:
                    kind, lo, hi, _ = rule(y)
                    if kind == "special":
                        raise SystemExit(f"bom.py: {p[1]} joins a solved net to {y}")
                    i_in[index[x]] += s * hi
    return dict(zip(nodes, np.linalg.solve(g, i_in)))


SOLVED = solve()


def ends(net, other):
    """The voltages a net may take, for the worst case across a part whose other end is `other`."""
    kind, lo, hi, _ = rule(net)
    if kind == "solved":
        return [SOLVED[net]]
    if kind == "driven" and rule(other)[0] == "solved":
        return [hi]             # the solved point was worked out with this net high
    if kind == "special":
        raise SystemExit(f"bom.py: {net} needs a rule of its own")
    return [lo, hi]


def across(a, b):
    return max(abs(x - y) for x in ends(a, b) for y in ends(b, a))


# ====================================================================================================================
# 3. Resistors
# ====================================================================================================================
def special_resistor(note, value):
    """(watts, volts, how) for the positions the general rule cannot do; None otherwise."""
    if note.startswith("NOR gate to RUN"):
        return (V33 / (ohms(value)+9900))**2 * ohms(value), V33, "100 ohm series, 10k receiver bias. Pulse loading on edges separate"
    if note.startswith("rest bias, "):
        v=BUS_V*1.01/2
        return v*v/(.99*ohms(value)),v,"two 47k in series at 1% opposite extremes, phase clamped low"
    if note.startswith("gate discharge "):
        return 12.5**2 / (.99*ohms(value)), 12.5, "across its own source, DRV8353 p13, worst VGS, resistor at -1%"
    if note.startswith("brake ") and note.endswith("gate series"):
        # All charging and discharging loss assigned to the series resistor.
        gate_w = 200e-9 * V12 * 25000
        return gate_w, (gate_w*ohms(value)*1.12)**.5, "RMS at 200 nC and 25 kHz. Peak voltage and repetitive pulse rating separate"
    if note.startswith("brake ") and note.endswith("hysteresis"):
        return V12**2 / ohms(value), V12, "worst voltage at the comparator output"
    if "encoder" in note and "termination" in note:
        # A passive series RC cannot deliver more resistor RMS voltage
        # than the source in steady state. This holds at every harmonic.
        return ENC_VOD**2/(ohms(value)*.98), ENC_VOD, "RMS no larger than source, 2% resistance budget"
    if "end-of-bus" in note:
        return CAN_VOD_MAX ** 2 / ohms(value) * CAN_DOMINANT_SHARE, CAN_VOD_MAX, f"{CAN_VOD_MAX:g} V (TCAN1044A p6, max) for 5/6 of the time, jumper fitted"
    if "encoder supply series" in note:
        return ENC_LIMIT_A ** 2 * ohms(value), ENC_LIMIT_A * ohms(value), f"{ENC_LIMIT_A * 1e3:.0f} mA, the supply switch's limit at its most"
    return None


def resistor_rows():
    rows = []
    for group, ref, lib, value, fp, nets, _, note in circuit.PARTS:
        k = kind_of(lib)
        if k == "Shunt_Kelvin":
            for amps in I_PHASE:
                rows.append(dict(ref=ref, value=value, note=note + f" at {amps:g} A", fp=fp, w=amps ** 2 * SHUNT_OHM, v=amps * SHUNT_OHM,
                                 rated_w=shunt_rating(SHUNT_T_TERMINAL), rated_v=None,
                                 how=f"I^2 R with {amps:g} A flowing all the time (a stalled motor); rated {shunt_rating(SHUNT_T_TERMINAL):.2f} W at an ASSUMED {SHUNT_T_TERMINAL:.0f} C terminal (CSS2H p3)"))
            continue
        if k not in ("R", "Thermistor_NTC"):
            continue
        a, b = nets["1"], nets["2"]
        sp = special_resistor(note, value)
        if sp:
            w, v, how = sp
        else:
            v = across(a, b)
            w, how = v * v / ohms(value), f"{strip(a)} to {strip(b)}"
        if "CRL1206" in value:
            rated_w, rated_v = R1206_CRL_W, (R1206_CRL_W * ohms(value)) ** 0.5      # CRL p1: "Maximum Working Voltage (PR)^1/2"
        elif "1206" in fp:
            assert value in ("120","39"), "choose a rating and exact part for this 1206"
            rated_w, rated_v = R1206_W, R1206_V if value=="120" else (R1206_W*39*.88)**.5
        else:
            rated_w, rated_v = R0603_W, R0603_V
        rows.append(dict(ref=ref, value=value, note=note, fp=fp, w=w, v=v, rated_w=rated_w, rated_v=rated_v, how=how))
    return rows


def tolerance_needed(note):
    if "stop " in note or note == "far side bleed resistor":
        return "1 %"
    loose = ("pull-up", "pull-down", "keeps the switched capacitor charged", "bleed", "series resistor", "input protection", "into the module")
    return "5 % will do (1 % costs the same)" if any(w in note for w in loose) else "1 %"


# ====================================================================================================================
# 4. Capacitors
# ====================================================================================================================
STANDARD_V = (6.3, 10, 16, 25, 50, 100)


def special_cap(note, a, b):
    if note == "CVCP":
        return VCP_MAX, "VCP above VDRAIN: 12 V at most (DRV8353 p12, VM = 15 V row)"
    if "charge pump" in note:
        return BUS_V, "TI asks for a 'VDRAIN-rated' part (DRV8353 p9): the bus, 60.3 V"
    if "12 V regulator boot" in note:
        return BST_LM5164, "BST to SW: 5.5 V at most (LM5164 p4)"
    if "5 V regulator boot" in note:
        return BST_TPS62933, "BST to SW: 5.5 V at most (TPS62933 p5)"
    return None


def stated_volts(value):
    m = re.search(r"([\d.]+)\s*V\b", value)
    return float(m.group(1)) if m else None


def dielectric_needed(value, note, volts):
    c = farads(value)
    if "C0G" in value or c <= 1e-9 or "feed-forward" in note:
        return "C0G (NP0), 5 %"
    if kind_of_value_bulk(value):
        return "aluminium-polymer hybrid, as named"
    if c >= 4.7e-6:
        return "X7R where circuit.py says so, else X5R or better, 10 or 20 %"
    return "X7R, 10 %"


def kind_of_value_bulk(value):
    return "B40910" in value


def cap_rows():
    rows = []
    for group, ref, lib, value, fp, nets, _, note in CAPS:
        a, b = nets["1"], nets["2"]
        sp = special_cap(note, a, b)
        v, how = sp if sp else (across(a, b), f"{strip(a)} to {strip(b)}")
        need = v * MARGIN
        rows.append(dict(ref=ref, value=value, note=note, fp=fp, v=v, need=need, stated=stated_volts(value), how=how, kind=stated_kind(value),
                         buy=next((s for s in STANDARD_V if s > need + 1e-9), None), dielectric=dielectric_needed(value, note, v)))
    return rows


def stated_kind(value):
    """The dielectric (or kind) the value names, or None."""
    if kind_of_value_bulk(value):
        return "aluminium-polymer hybrid"
    m = re.search(r"\b(X7R|X5R|X7S|X6S|C0G|NP0)\b", value)
    return m.group(1) if m else None


def kind_agrees(row):
    """A value that names a kind names the one the position needs: C0G (NP0) where dielectric_needed asks for it."""
    if row["kind"] is None:
        return False
    if row["dielectric"].startswith("C0G"):
        return row["kind"] in ("C0G", "NP0")
    if row["dielectric"].startswith("aluminium"):
        return row["kind"] == "aluminium-polymer hybrid"
    return row["kind"] in ("X7R", "X5R", "X7S", "X6S")


# ====================================================================================================================
# 5. Prices
# ====================================================================================================================
def ladder_lcsc(key):
    row = LCSC[key]
    steps = []
    for text in row["prices"]:
        q, p = re.match(r"([\d,]+)\+\s*\$([\d.]+)", text).groups()
        steps.append((int(q.replace(",", "")), float(p)))
    return dict(ladder=steps, source=f"LCSC {row['lcsc']} ({row['part']})", date=row["read"], stock=row["stock"], url=row["url"])


SNIPPET = "web search summary, 2026-12-10; the seller's page was not read"
MANUAL = {      # parts lcsc-prices.json does not have. kind "snippet" or "guess" (see the top of this file).
    **{k:dict(kind="distributor", ladder=list(zip((1,10,25,100,250,500),steps)),
        date="2026-12-12", stock=f"{qty} indexed at LCSC {code}, confirm availability and lot",
        source=f"https://www.digikey.com/en/products/detail/texas-instruments/{k}/{listing} (index, quantity pricing only)")
       for k,qty,code,listing,steps in [
         ("TPS3700DDCR",462,"C33002",3137548,[2.52,1.869,1.7076,1.5298,1.44496,1.4076]),
         ("SN74LVC1G17DBVR",14870,"C7836",389050,[.15,.101,.0884,.0749,.0684,.0645])]},
    **{k:dict(kind="distributor", ladder=list(zip((1,10,25,100,250,500,1000),steps)),
        date="2026-12-11", stock=f"{qty} listed 2026-12-11, DigiKey US index, reconfirm",source=f"https://www.digikey.com/en/products/detail/texas-instruments/{k}/{listing}")
       for k,qty,listing,steps in [
         ("LM2903BIDR",46760,11502336,[.27,.187,.166,.142,.13064,.12378,.11814]),
         ("LM4040C25QDBZR",6895,765349,[1.28,.931,.8428,.7456,.69932,.67138,.65943]),
         ("UCC27524DR",4040,2804711,[1.58,1.156,1.0496,.9325,.87656,.84286,.83538])]},
    "74650195": dict(kind="distributor", ladder=[(1,4.65),(10,3.88),(50,3.42),(100,3.10),(250,2.79),(600,2.78),(3000,2.77)],
                     date="2026-12-11", stock="409 listed 2026-12-11, Mouser US", source="https://www.mouser.com/en/ProductDetail/Wurth-Elektronik/74650195?qs=HXFqYaX1Q2xUBo7eMXPQqQ%3D%3D"),
    "DF40C-60DS-0.4V(51)": dict(kind="snippet", ladder=[(1, 0.61)], stock="7,200 to 8,000 in one summary, 484 and 'not recommended for new designs' in another",
                                source=f"LCSC C597938, {SNIPPET} (lcsc.com/product-detail/C597938.html)"),
    "SRR1208-680YL": dict(kind="snippet", ladder=[(1, 1.35), (400, 0.52)], stock="0 at LCSC; 774 at element14, 800 at Master Electronics (400 at least)",
                          source=f"LCSC, {SNIPPET} (octopart.com/part/bourns/SRR1208-680YL)"),
    "CRL1206-FW-R270ELF": dict(kind="snippet", ladder=[(1, 0.11)], stock="2,760 at element14; 15,000 at OnlineComponents (5,000 at least); not at LCSC",
                               source=f"element14 Australia's 500+ price taken as dollars, {SNIPPET} (au.element14.com, order code 2008303)"),
    "10u 100V 1210": dict(kind="snippet", ladder=[(1, 1.12), (100, 0.5146), (1000, 0.39565)], stock="not read",
                          source=f"Murata GRM32EC72A106KE05L (an X7S part) at DigiKey, {SNIPPET}; TDK C3225X7R2A106K250AC is the X7R one, 1.16 pounds for one"),
    "C1210J155K1RACAUTO": dict(kind="snippet", ladder=[(1,1.17),(10,.743),(50,.5746),(100,.5228),(500,.43512),(1000,.40802),(3000,.37454)],
                         date="2026-12-12", stock="1,574 cached", source="DigiKey US 26735354, accessed 2026-12-12"),
    "C0805J104K1RACAUTO": dict(kind="snippet", ladder=[(1,.41),(10,.243),(50,.1776),(100,.1574),(500,.12346),(2500,.10194)],
                         date="2026-12-12", stock="10,331 cached", source="DigiKey US 26735351, accessed 2026-12-12"),
    "B40910A0107M100": dict(kind="snippet", ladder=[(1,3.16),(10,2.105),(50,1.667),(100,1.5288),(400,1.24378),(800,1.16893),(1200,1.13117)],
                         date="2026-12-12", stock="16, cached US listing, verify before sourcing", source="DigiKey US 26860487, accessed 2026-12-12. Use vibration version only."),
    "M20-9990245": dict(kind="distributor", ladder=[(1, 0.12), (10, 0.104), (100, 0.088)], date="2026-12-12",
        stock="64,815 indexed", source="https://www.digikey.com/en/products/detail/harwin-inc/M20-9990245/3728225"),
    "M20-9990645": dict(kind="distributor", ladder=[(1, 0.31), (10, 0.26), (100, 0.221)], date="2026-12-12",
        stock="9,182 indexed", source="https://www.digikey.com/en/products/detail/harwin-inc/M20-9990645/3728233"),
    "SPC02SYAN": dict(kind="distributor", ladder=[(1, 0.1), (10, 0.029), (100, 0.0247)], date="2026-12-12",
        stock="1,089,822 indexed", source="https://www.digikey.com/en/products/detail/sullins-connector-solutions/SPC02SYAN/76375"),
    "SN74LVC1G02DBVR": dict(kind="distributor", ladder=[(1, 0.11), (10, 0.072), (100, 0.0528)], date="2026-12-12",
        stock="0 indexed", source="https://www.digikey.com/en/products/detail/texas-instruments/SN74LVC1G02DBVR/385714"),
    "BAS16LT1G": dict(kind="distributor", ladder=[(1, 0.11), (10, 0.067), (100, 0.0412)], date="2026-12-12",
        stock="947,161 indexed", source="https://www.digikey.com/en/products/detail/onsemi/BAS16LT1G/918302"),
    "B57330V2103F260": dict(kind="distributor", ladder=[(1, 0.23), (10, 0.183), (100, 0.1519)], date="2026-12-12",
        stock="30,076 indexed", source="https://www.digikey.com/en/products/detail/tdk/B57330V2103F260/4360615"),
    "Tang Primer 25K": dict(kind="snippet", ladder=[(1, 25.53)], stock="Akizuki 129610 kit: 28 shown online at JPY 6,280 each (2026-12-11). SparkFun retired. Core-only price below unconfirmed.",
                            source=f"a marketplace listing for the core board alone, {SNIPPET}; $19 at its launch in 2024 (cnx-software.com, hackster.io)"),
}
# circuit.py's value -> (what to order, where its price is). "family" means circuit.py gives the chip without its
# package letters; the package letters here are the ones ../channel priced and the footprint agrees with.
ORDER = {
    "IPB027N10N5": ("IPB027N10N5ATMA1", "lcsc", "IPB027N10N5ATMA1"), "DRV8353RSRGZR": ("DRV8353RSRGZR", "lcsc", "DRV8353RSRGZR"),
    "ADS7038IRTER": ("ADS7038IRTER", "lcsc", "ADS7038IRTER"), "INA240A1PWR": ("INA240A1PWR", "lcsc", "INA240A1PWR"),
    "SN74LVC1G66DBVR": ("SN74LVC1G66DBVR", "lcsc", "SN74LVC1G66DBVR"), "ISO7763DWR": ("ISO7763DWR", "lcsc", "ISO7763DWR"),
    "CSS2H-2512R-L500F 0.5m 1%": ("CSS2H-2512R-L500F", "lcsc", "CSS2H-2512R-L500F"),
    "AM26LV32EIPWR": ("AM26LV32EIPWR", "lcsc", "AM26LV32EIPWR"), "LM339LVPWR": ("LM339LVPWR", "lcsc", "LM339LVPWR"),
    "LM5164DDAR": ("LM5164DDAR", "lcsc", "LM5164DDAR"), "TPS62933DRLR": ("TPS62933DRLR", "lcsc", "TPS62933DRLR"),
    "TLV62569PDDCR": ("TLV62569PDDCR", "lcsc", "TLV62569PDDCR"), "TPS2553DBVR": ("TPS2553DBVR", "lcsc", "TPS2553DBVR"),
    "TPD4E1U06DBVR": ("TPD4E1U06DBVR", "lcsc", "TPD4E1U06DBVR"), "TCAN1044AVDRQ1": ("TCAN1044AVDRQ1", "lcsc", "TCAN1044AVDRQ1"),
    "ESD2CAN24DBZRQ1": ("ESD2CAN24DBZRQ1", "lcsc", "ESD2CAN24DBZRQ1"), "SN74LVC1G08DBVR": ("SN74LVC1G08DBVR", "lcsc", "SN74LVC1G08DBVR"),
    "SN74LVC1G14DBVR": ("SN74LVC1G14DBVR", "lcsc", "SN74LVC1G14DBVR"), "SN74LVC1G74DCTR": ("SN74LVC1G74DCTR", "lcsc", "SN74LVC1G74DCTR"),
    "SN74LVC1G123DCTR": ("SN74LVC1G123DCTR", "lcsc", "SN74LVC1G123DCTR"), "SN74LVC2G08DCTR": ("SN74LVC2G08DCTR", "lcsc", "SN74LVC2G08DCTR"),
    "SN74LVC1G02DBVR": ("SN74LVC1G02DBVR", "manual", "SN74LVC1G02DBVR"), "BAS16LT1G": ("BAS16LT1G", "manual", "BAS16LT1G"),
    "SMBJ58A": ("SMBJ58A", "lcsc", "SMBJ58A"), "SMBJ5.0A": ("SMBJ5.0A", "lcsc", "SMBJ5.0A"),
    "SRP4020TA-2R2M 2.2u 4A": ("SRP4020TA-2R2M", "lcsc", "SRP4020TA-2R2M"), "SRP7028A-6R8M 6.8u 4.5A": ("SRP7028A-6R8M", "lcsc", "SRP7028A-6R8M"),
    "SRR1208-680YL 68u 1.8A": ("SRR1208-680YL", "manual", "SRR1208-680YL"),
    "0.27 1% CRL1206-FW-R270ELF": ("CRL1206-FW-R270ELF", "manual", "CRL1206-FW-R270ELF"),
    **{f"BRAKE {b} {p}": ("74650195", "manual", "74650195") for b in "AB" for p in "+-"},
    **{k:(k,"manual",k) for k in ("UCC27524DR","LM2903BIDR","LM4040C25QDBZR","TPS3700DDCR","SN74LVC1G17DBVR")},
    "BATTERY +": ("74650195", "manual", "74650195"), "BATTERY -": ("74650195", "manual", "74650195"),
    "1.5u 100V X7R C1210J155K1RACAUTO": ("C1210J155K1RACAUTO","manual","C1210J155K1RACAUTO"),
    "100n 100V X7R C0805J104K1RACAUTO": ("C0805J104K1RACAUTO","manual","C0805J104K1RACAUTO"),
    "100u 80V B40910A0107M100": ("B40910A0107M100", "manual", "B40910A0107M100"),
    "10k NTC B57330V2103F260": ("B57330V2103F260", "manual", "B57330V2103F260"),
}
ELSEWHERE = {   # stock seen at another seller, where a search summary gave one (2026-12-10; the page itself not read)
    "ADS7038IRTER": "DigiKey's UK page summarised as about 5,230 in stock, 5.31 pounds for one, 3.12 at 1,000 (digikey.co.uk, item 11502454)",
}
FAMILY = set()      # EMPTY since 2026-12-10 (decisions.md 42 e). It held the seven values that named a family only.
# THE SEVEN LINES THAT NAMED ONLY A FAMILY, AND THE THERMISTOR WITH NO MAKER (the bill-of-materials review of 2026-12-10).
# Each value of these kinds of part must be a code the maker's own ordering table gives, package and reel code agreeing with
# the footprint. {value in circuit.py: where it was read}. Section 3b fails for a value that is not here.
CODE_NEEDED = {"Q_NMOS_GDS", "DRV8353RS", "ADS7038", "INA240", "74LVC1G66", "ISO7763DW", "Fuse", "Thermistor_NTC"}
ORDER_SOURCE = {
    "IPB027N10N5": "Infineon ipb027n10n5.pdf (Rev. 2.4) p1, 'Type/Ordering Code' IPB027N10N5, PG-TO 263-3. The datasheet gives no reel suffix; "
                   "sellers list IPB027N10N5ATMA1, which is what is priced (a seller's code, NOT read in a maker's table)",
    "DRV8353RSRGZR": "TI drv8353.pdf, Packaging Information (PDF p83): VQFN (RGZ) 48, 2500, large tape and reel",
    "INA240A1PWR": "TI ina240.pdf, Packaging Information (p27): TSSOP (PW) 8, 2000, large tape and reel",
    "SN74LVC1G66DBVR": "TI sn74lvc1g66.pdf (SCES323R), Packaging Information (p21): SOT-23 (DBV) 5, 3000, large tape and reel",
    "ADS7038IRTER": "TI ads7038.pdf, Packaging Information (p78): WQFN (RTE) 16, 3000, large tape and reel",
    "ISO7763DWR": "TI iso7763.pdf, Packaging Information (p39): SOIC (DW) 16, 2000, large tape and reel",

    "10k NTC B57330V2103F260": "TDK tdk_ntc_smd_0603_standard.pdf p3, ordering codes: B57330V2103F260, 10 kohm +-1 %, B25/50 3380 K; "
                               "p2: B25/85 3435 K, +-1 %; '260' is the standard 180 mm reel",
}
NOTHING_TO_BUY = ("TestPoint_", "SolderWire", "SolderJumper")


def order_for(lib, value, fp):
    """(what to order, kind, price entry, is a maker's part named in circuit.py)."""
    name = fp.split(":")[1]
    if value=="39" and "1206" in name:
        return "ERJ-P08F39R0V","manual",dict(kind="distributor",ladder=list(zip((1,10,25,50,100,250,500,1000),
            (.24,.124,.09880,.08440,.073,.06156,.05498,.04975))),date="2026-12-12",
            stock="2790 indexed, verify before release",
            source="https://www.digikey.com/en/products/detail/panasonic-industry/ERJ-P08F39R0V/9812947"),"BOM spec"
    if value=="120" and "1206" in name:
        return "ERJ-P08F1200V","manual",dict(kind="distributor",ladder=list(zip((1,10,25,50,100,250,500,1000),
            (.23,.117,.0932,.0796,.0689,.05808,.05186,.04694))),date="2026-12-12",
            stock="10834 indexed, verify before release",
            source="https://www.digikey.com/en/products/detail/panasonic-industry/ERJ-P08F1200V/9812652"),"BOM spec"
    if value in ORDER:
        what, kind, key = ORDER[value]
        named = "no" if "no maker" in what else ("family only" if value in FAMILY else "yes")
        return what, kind, (MANUAL[key] if kind == "manual" else ladder_lcsc(key)), named
    if "DF40" in value:
        return "DF40C-60DS-0.4V(51)", "manual", MANUAL["DF40C-60DS-0.4V(51)"], "yes"
    if "GH_BM" in name:
        mp = re.search(r"BM\d+B-GHS-TBT", name).group(0)
        return mp, "lcsc", ladder_lcsc(mp), "by its footprint"
    if "PinHeader" in name:
        mp = {"CAN END": "M20-9990245", "JTAG": "M20-9990645"}[value]
        return mp, "manual", MANUAL[mp], "BOM spec"
    k = kind_of(lib)
    if k == "R":
        assert "0603" in name, name
        key = (round(ohms(value), 5), .1 if "0.1%" in value else 1.)
        mpn, entry = resistors.PARTS[key]
        return mpn, "manual", entry, "BOM candidate"
    if k == "C":
        mpn = ceramics.select(value, name)
        return mpn, "manual", ceramics.PARTS[mpn], "BOM candidate"
    raise SystemExit(f"bom.py: no way to price {value} ({fp})")


def unit_price(entry, quantity):
    """The price at the largest price break not over `quantity`; the first break's price when under it."""
    best = entry["ladder"][0][1]
    for q, p in entry["ladder"]:
        if q <= quantity:
            best = p
    return best


# ====================================================================================================================
# 6. Run
# ====================================================================================================================
def numeric(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref)
    return m.group(1), int(m.group(2))


def main():
    print("Bill of materials for the two-channel board (board/dual/BOM.md)")

    # ------------------------------------------------------------------ the list
    print("\n1. The list")
    groups = collections.OrderedDict()
    for group, ref, lib, value, fp, nets, ds, note in circuit.PARTS:
        groups.setdefault((lib, value, fp), dict(refs=[], ds=ds, notes=set()))["refs"].append(ref)
    report(sum(len(g["refs"]) for g in groups.values()) == len(circuit.PARTS) == BY_HAND["parts"],
           f"{len(circuit.PARTS)} parts in circuit.py, every one on a line ({BY_HAND['parts']} counted in KiCad's netlist)")

    caps, res = cap_rows(), resistor_rows()
    need_by_line = collections.defaultdict(list)
    for r in caps:
        need_by_line[(r["value"], r["fp"])].append(r)
    res_by_line = collections.defaultdict(list)
    for r in res:
        res_by_line[(r["value"], r["fp"])].append(r)

    lines = []
    for (lib, value, fp), g in groups.items():
        name = fp.split(":")[1]
        refs = sorted(g["refs"], key=numeric)
        if any(k in name for k in NOTHING_TO_BUY):
            lines.append(dict(value=value, fp=name, qty=len(refs), refs=refs, order="nothing to buy: copper on the board", named="", kind="none",
                              entry=None, ds=g["ds"], rating=""))
            continue
        what, kind, entry, named = order_for(lib, value, fp)
        rating = ""
        if what == "ERJ-P08F39R0V":
            rating="39 ohm 1%, 0.66 W 1206. HOLD Verify gate pulse stress (Panasonic AOA0000C331)"
        elif what == "ERJ-P08F1200V":
            rating="120 ohm 1%, 0.66 W 1206, verify thermal derating and pulses (Panasonic AOA0000C331)"
        elif named == "BOM candidate" and kind_of(lib) == "C":
            g["ds"] = ceramics.MURATA_TABLE if what==ceramics.MURATA else ceramics.YAGEO + what
            rs = need_by_line[(value, fp)]
            worst = max(rs, key=lambda r: r["v"])
            rating = f"at least {max(worst['stated'], worst['buy']):g} V {worst['kind']} (worst {worst['v']:.1f} V across, x 1.2 = {worst['need']:.1f} V). {worst['dielectric']}. Check effective capacitance under bias"
        elif named == "BOM candidate" and kind_of(lib) == "R":
            rs = res_by_line[(value, fp)]
            worst = max(rs, key=lambda r: r["w"])
            nominal,tol = resistors.decode(what)
            assert abs(nominal-ohms(value))<1e-6
            film = 'thin' if tol==.1 else 'thick'
            g["ds"] = resistors.SOURCE + what
            rating = f"{tol:g}% tolerance, 0.10 W at 70 C, 75 V, 0603 {film} film (worst {worst['w'] * 1e3:.2g} mW, {max(r['v'] for r in rs):.1f} V). Check hot drift and derating"
        elif named == "no" and kind_of(lib) == "Thermistor_NTC":
            rating = "10 kohm at 25 C NTC, 0603; the curve (its 'B' value) the FPGA's table assumes is not stated in circuit.py"
        lines.append(dict(value=value, fp=name, qty=len(refs), refs=refs, order=what, named=named, kind=kind, entry=entry, ds=g["ds"], rating=rating))
    lines.append(dict(value="Sipeed Tang Primer 25K (the FPGA module; plugs into the two DF40 sockets)", fp="module", qty=1, refs=["(module)"],
                      order="Sipeed Tang Primer 25K core board", named="yes (circuit.py's header)", kind="manual", entry=MANUAL["Tang Primer 25K"],
                      ds="docs/datasheets/tang_primer_25k_spec_v1.0_en.pdf", rating=""))
    MODULE = lines[-1]
    for lp in getattr(circuit, "LOOSE_PARTS", []):      # bought, not drawn: a shorting link (decisions.md 42 h)
        lines.append(dict(value=f"{lp['maker']} {lp['part']}: {lp['what']} (not drawn: for '{lp['fits']}')", fp="loose", qty=lp["n"], refs=["(loose)"],
                          order=lp["part"], named="yes (circuit.LOOSE_PARTS)", kind="manual", entry=MANUAL[lp["part"]], ds=lp["source"], rating=""))

    for ln in lines:
        e = ln["entry"]
        ln["unit"] = {n: (unit_price(e, ln["qty"] * n) if e else 0.0) for n in BOARDS}
        ln["ext"] = {n: ln["unit"][n] * ln["qty"] for n in BOARDS}
        ln["moq"] = e["ladder"][0][0] if e else 0
        ln["trust"] = "none" if not e else e.get("kind", ln["kind"]) if ln["kind"] == "manual" else ln["kind"]

    out = HERE / "out" / "bom.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "quantity", "references", "value in circuit.py", "footprint", "maker's part named in circuit.py", "part priced / to order",
                    "rating required (parts with no maker's number)", "datasheet", "unit $ at 1 board", "unit $ at 10 boards", "unit $ at 100 boards",
                    "line $ for 1 board", "smallest order at the first price", "price kind", "price source", "price read", "stock as read"])
        for i, ln in enumerate(lines, 1):
            e = ln["entry"] or {}
            w.writerow([i, ln["qty"], " ".join(ln["refs"]), ln["value"], ln["fp"], ln["named"], ln["order"], ln["rating"], ln["ds"],
                        *(f"{ln['unit'][n]:.4f}" for n in BOARDS), f"{ln['ext'][1]:.2f}", ln["moq"] or "", ln["trust"],
                        e.get("source", ""), e.get("date", "2026-12-10" if e else ""), e.get("stock", "")])
    n_loose = len(getattr(circuit, "LOOSE_PARTS", []))
    print(f"  wrote {out.relative_to(ROOT)}: {len(lines)} lines ({len(lines) - 1 - n_loose} from circuit.py, then the module and {n_loose} loose part(s))")
    report(len(lines) - 1 - n_loose == BY_HAND["lines"], f"{len(lines) - 1 - n_loose} different parts in circuit.py ({BY_HAND['lines']} counted in KiCad's netlist)")

    # ------------------------------------------------------------------ capacitors
    print("\n2. Capacitors: rated voltage against the worst voltage across each, with 20 % margin")
    seen, cap_fail, unstated = set(), [], collections.OrderedDict()
    for r in sorted(caps, key=lambda r: (-r["v"], r["value"])):
        key = (r["value"], re.sub(r"M[12]_|motor [12]|[12]$", "", r["how"]), round(r["v"], 2))
        if r["stated"] is None:
            unstated.setdefault((r["value"], r["fp"].split(":")[1]), []).append(r)
            continue
        # MORE than 1.2 times since 2026-12-10 (decisions.md 42 d; it was "at least"): a part exactly on the bound, as the
        # DVDD capacitor's 6.3 V on the driver's 5.25 V x 1.2 = 6.30 V, has no margin left. A tightening, not a loosening.
        passed = r["stated"] > r["need"] + 1e-9
        if not passed:
            cap_fail.append(r)
        if key in seen:
            continue
        seen.add(key)
        n = sum(1 for x in caps if x["value"] == r["value"] and abs(x["v"] - r["v"]) < 1e-6 and x["stated"] is not None)
        report(passed, f"{r['value']:22s} x{n:<3d} {r['v']:5.1f} V across ({r['how']}); x 1.2 = {r['need']:5.1f} V; rated {r['stated']:g} V"
                       + ("" if passed else f"   <-- e.g. {r['ref']}: needs {r['buy']:g} V"))
    # EVERY capacitor's value names its voltage, so that the check above can fail for it (since 2026-12-10, decisions.md 42 c:
    # until then a value with no voltage was only listed). Each line below is one value and footprint; every position on it fails.
    for (value, fp), rs in unstated.items():
        worst = max(rs, key=lambda r: r["v"])
        cap_fail.extend(rs)
        report(False, f"{value:10s} {fp[2:6]} x{len(rs):<3d} STATES NO VOLTAGE: worst {worst['v']:5.2f} V ({worst['how']}, {worst['ref']}); needs more than {worst['need']:5.2f} V: "
                      f"name {worst['buy']:g} V or more, {worst['dielectric']}")
    n_unstated = sum(len(v) for v in unstated.values())
    report(not n_unstated, f"{len(caps) - n_unstated} of {len(caps)} capacitors state their voltage in circuit.py")
    # and its kind (dielectric), the one the position needs. CVM2's is not settled (circuit.KIND_NOT_SETTLED): printed as OPEN.
    not_settled = getattr(circuit, "KIND_NOT_SETTLED", {})
    wrong_kind = [r for r in caps if not kind_agrees(r) and r["note"] not in not_settled]
    for value, fp in sorted({(r["value"], r["fp"].split(":")[1]) for r in wrong_kind}):
        rs = [r for r in wrong_kind if (r["value"], r["fp"].split(":")[1]) == (value, fp)]
        report(False, f"{value:22s} x{len(rs):<3d} names {'NO kind' if rs[0]['kind'] is None else 'the kind ' + rs[0]['kind']}: the position needs {rs[0]['dielectric']} (e.g. {rs[0]['ref']})")
    report(not wrong_kind, f"every capacitor names its kind of dielectric, and the one its position needs (C0G at 1 nF and under, and for the feed-forward)"
           + (f"; OPEN, not settled: {sorted(not_settled)}" if not_settled else ""))

    # ------------------------------------------------------------------ resistors
    print("\n3. Resistors: dissipation against half the package's rating, and voltage against its limit")
    res_fail, seen = [], set()
    for r in sorted(res, key=lambda r: -r["w"] / r["rated_w"]):
        passed = r["w"] <= HALF * r["rated_w"] + 1e-12 and (r["rated_v"] is None or r["v"] <= r["rated_v"] + 1e-9)
        # THE SHUNT AT 76 A (42 n): over the half rule at the ASSUMED terminal temperature, inside the derated rating. It is
        # printed OPEN, neither a pass nor a fail, only while circuit.OPEN carries it for the owner with these figures.
        shunt_open = ("shunt" in r["note"] and not passed and r["w"] <= r["rated_w"]
                      and any("shunt" in o and "terminal" in o for o in circuit.OPEN))
        if not passed and not shunt_open:
            res_fail.append(r)
        key = (r["value"], re.sub(r"M[12]_|motor [12]|[12]$", "", r["note"]), round(r["w"], 6))
        if key in seen:
            continue
        seen.add(key)
        if shunt_open:
            print(f"  OPEN  {r['value'][:26]:26s} {r['note'][:44]:44s} {r['w'] * 1e3:8.2f} mW of {r['rated_w'] * 1e3:.0f} ({100 * r['w'] / r['rated_w']:4.1f} %): OVER HALF at the "
                  f"assumed {SHUNT_T_TERMINAL:.0f} C terminal, inside the rating. NOT A PASS: circuit.OPEN has it for the owner")
        elif r["w"] / r["rated_w"] >= 0.05 or not passed:
            report(passed, f"{r['value'][:26]:26s} {r['note'][:44]:44s} {r['w'] * 1e3:8.2f} mW of {r['rated_w'] * 1e3:.0f} ({100 * r['w'] / r['rated_w']:4.1f} %), "
                           f"{r['v']:.2f} V   [{r['how']}]")
    for amps in I_PHASE:       # the terminal temperatures up to which each rule holds (p3's line), worked back from the dissipation
        w = amps ** 2 * SHUNT_OHM
        t_half, t_all = (SHUNT_DERATE[1] - (SHUNT_DERATE[1] - SHUNT_DERATE[0]) * w / (k * SHUNT_W) for k in (HALF, 1.0))
        print(f"        shunt at {amps:g} A, {w:.3f} W: the half rule holds up to a {t_half:.1f} C terminal, the rating itself up to {t_all:.1f} C (CSS2H p3). "
              f"The terminal's real temperature is not worked out (assumed {SHUNT_T_TERMINAL:.0f} C; the drain tab's heat not counted)")
    small = [r for r in res if r["w"] / r["rated_w"] < 0.05]
    report(all(r not in res_fail for r in small), f"the other {len(small)} resistor positions are each under 5 % of their rating "
           f"(the largest {max(r['w'] for r in small) * 1e3:.2f} mW)")
    report(max(r["v"] for r in res if r["rated_v"] == R0603_V) <= R0603_V,
           f"no 0603 resistor sees more than {max(r['v'] for r in res if r['rated_v'] == R0603_V):.1f} V of its {R0603_V:g} V (Vishay p2)")
    # the fault circuit.py says is survived: 24 V on the stop wire
    pull = WRONG_PLUG_V ** 2 / 10e3
    report(pull <= R0603_W, f"FAULT, not the half rule: 24 V on the stop wire puts {pull * 1e3:.1f} mW in its 10 kohm pull-down, "
           f"{100 * pull / R0603_W:.0f} % of the 0603's {R0603_W * 1e3:.0f} mW: inside the rating, over half of it")
    enc_half_v = (HALF * R1206_W * 117.6) ** .5
    print(f"        Termination half-power screen up to {enc_half_v:.2f} V RMS. Verify pulse rating, actual RMS and derating.")
    sellers = ENC_LIMIT_A ** 2 * 0.27 / R1206_CRL_W_SELLERS
    print(f"        CAN end resistor, NOT COVERED: a bus with this board's 120 ohm as its ONLY end resistor. The transceiver may then give more than "
          f"{CAN_VOD_MAX:g} V\n          (TCAN1044A p6: 3.3 V at most into 45 to 70 ohm, 5 V into 2240 ohm; no row for 120 ohm). At 5 V it would be "
          f"{25 / 120 * CAN_DOMINANT_SHARE * 1e3:.0f} mW: under the 1206's whole {R1206_W * 1e3:.0f} mW (Panasonic p2), below half of it.")
    print(f"        0.27 ohm: if the sellers' 0.25 W is right and Bourns's 0.50 W is not, it is at {100 * sellers:.0f} % of its rating, still under half")
    print("  The twelve bridge gates have 100 kohm to source, no series part. Dynamic charge estimate follows. DC cost and driver heating in sim/26 and sim/23.")
    i_gate = QG_MAX * F_PWM
    p_drv = 3 * QG_MAX * F_PWM * VCP_MAX + 3 * QG_MAX * F_PWM * VGLS_MAX
    print(f"        {QG_MAX * 1e9:.0f} nC (IPB027N10N5 p4, max) x 20 kHz = {i_gate * 1e3:.2f} mA a MOSFET; three high at {VCP_MAX:g} V and three low at "
          f"{VGLS_MAX:g} V: {p_drv * 1e3:.0f} mW in each driver")
    print("        (a floor: the charge is given for 0 to 10 V and the gates are driven further; sim/02_gate_drive is the full sum)")

    # ------------------------------------------------------------------ maker's part numbers, and what is bought but not drawn
    print("\n3b. Maker's part numbers (decisions.md 42 e) and loose parts (42 h)")
    by_value = collections.OrderedDict()
    for group, ref, lib, value, fp, nets, ds, note in circuit.PARTS:
        if kind_of(lib) in CODE_NEEDED:
            by_value.setdefault(value, []).append(ref)
    for value, refs in by_value.items():
        src = ORDER_SOURCE.get(value)
        report(src is not None, f"{value:34s} x{len(refs):<3d} " + (f"is the maker's orderable code: {src}" if src else
               "IS NOT A CODE READ FROM THE MAKER'S ORDERING TABLE (a family name, or no maker's part at all)"))
    headers = [(ref, note) for _, ref, lib, value, fp, nets, _, note in circuit.PARTS if "PinHeader_1x02" in fp and "jumper" in note]
    loose = getattr(circuit, "LOOSE_PARTS", [])
    for ref, note in headers:
        fits = [lp for lp in loose if lp["fits"] == note]
        report(bool(fits), f"{ref} ({note}): the shorting link it needs is a BOM line" + (f": {fits[0]['part']}, {fits[0]['source']}" if fits else ": NOTHING SHORTS IT, so its 120 ohm can never be joined"))

    # ------------------------------------------------------------------ hand calculations
    print("\n4. Hand calculations (each within 1 %)")
    divider = next(r for r in res if "bus voltage divider, upper" in r["note"])
    shunt = max((r for r in res if "shunt" in r["note"]), key=lambda r: r["w"])
    can = next(r for r in res if "end-of-bus" in r["note"])
    enc = next(r for r in res if "encoder A termination" in r["note"])
    vgls = next(r for r in caps if r["note"] == "CVGLS")
    got = {"divider_mW": divider["w"] * 1e3, "shunt_W": shunt["w"], "can_mW": can["w"] * 1e3, "enc_mW": enc["w"] * 1e3,
           "vgls_need_V": vgls["need"], "bus_need_V": BUS_V * MARGIN, "gate_mW": p_drv * 1e3, "series_mW": ENC_LIMIT_A ** 2 * 0.27 * 1e3}
    for k, text in (("divider_mW", "one 41.2 kohm of the bus divider: (60.3 / 85.7k)^2 x 41.2k"), ("shunt_W", "a shunt at 76 A: 76^2 x 0.0005"),
                    ("can_mW", "CAN end resistor: 3^2 / 120 x 5/6"), ("enc_mW", "encoder end resistor: 5.25^2 / 117.6 ohm"),
                    ("vgls_need_V", "CVGLS needs 16 x 1.2"), ("bus_need_V", "a bus capacitor needs 60.3 x 1.2"),
                    ("gate_mW", "gate drive: 3 x 139 nC x 20 kHz x (12 + 16)"), ("series_mW", "0.27 ohm at 610 mA")):
        report(abs(got[k] - BY_HAND[k]) <= 0.01 * BY_HAND[k], f"{text}: {got[k]:.4g} computed, {BY_HAND[k]:g} by hand")

    # ------------------------------------------------------------------ cost
    print("\n5. Cost of the parts for one board")
    total = {n: sum(ln["ext"][n] for ln in lines) for n in BOARDS}
    module = {n: MODULE["ext"][n] for n in BOARDS}
    by_trust = collections.defaultdict(float)
    for ln in lines:
        by_trust[ln["trust"]] += ln["ext"][1]
    print(f"        {'boards':>8s} {'parts without the module':>26s} {'the module':>12s} {'all parts, one board':>22s} {'the whole run':>15s}")
    for n in BOARDS:
        print(f"        {n:8d} {total[n] - module[n]:26.2f} {module[n]:12.2f} {total[n]:22.2f} {total[n] * n:15.2f}")
    print("        how much of one board's cost rests on each kind of price: " + ", ".join(f"{k} ${v:.2f}" for k, v in sorted(by_trust.items()) if v))
    top = sorted(lines, key=lambda ln: -ln["ext"][1])[:10]
    print("        The ten dearest lines, one board:")
    for ln in top:
        e = ln["entry"]
        print(f"          {ln['ext'][1]:7.2f}  {ln['qty']:3d} x {ln['unit'][1]:8.4f}  {ln['order'][:44]:44s} [{ln['trust']}; stock {e.get('stock', '?')[:60]}]")
    short = [(ln, max(0, ln["moq"] - ln["qty"]) * ln["unit"][1]) for ln in lines if ln["moq"] > ln["qty"]]
    print(f"        For ONE board the sellers' smallest orders add ${sum(x for _, x in short):.2f} of parts left over ({len(short)} lines); not in the totals.")
    zero = [ln for ln in lines if ln["entry"] and ln["trust"] != "stand-in" and str(ln["entry"].get("stock", "")).startswith(("0", "NO"))]
    print("        Lines with a maker's part whose seller showed NONE in stock when read (LCSC alone, unless it says otherwise):")
    for ln in zero:
        print(f"          {ln['qty']:3d} x {ln['order'][:20]:20s} {ln['entry']['stock'][:110]}"
              + (f"   [elsewhere: {ELSEWHERE[ln['order']]}]" if ln["order"] in ELSEWHERE else ""))
    report(all("0.1% tolerance" in ln["rating"] and ln["order"].startswith("RT0603B") for ln in lines if "0.1%" in ln["value"] and ln["fp"].startswith("R_0603")), "preserve the precision divider specifications in the purchasing fields")
    for n in BOARDS:
        report(abs(total[n] - RECORDED[n]) < 0.005, f"parts for one board at {n} board(s): ${total[n]:.2f} (BOM.md says ${RECORDED[n]:.2f})")
    md = (HERE / "BOM.md")
    text = md.read_text() if md.exists() else ""
    report(all(f"{RECORDED[n]:.2f}" in text for n in BOARDS) and f"{module[1]:.2f}" in text, "BOM.md carries the three totals and the module's price")

    print(f"\n{len(cap_fail)} capacitor(s) and {len(res_fail)} resistor position(s) fail their rating check:")
    for r in cap_fail[:12]:
        print(f"    {r['ref']:5s} {r['value']:12s} {r['note']}: rated {'NOTHING STATED' if r['stated'] is None else format(r['stated'], 'g') + ' V'}, needs more than {r['need']:.1f} V")
    if len(cap_fail) > 12:
        print(f"    ... and {len(cap_fail) - 12} more capacitor positions (the FAIL lines of part 2 list them by value)")
    for r in res_fail:
        print(f"    {r['ref']:5s} {r['value']:12s} {r['note']}: {r['w'] * 1e3:.1f} mW, half the rating is {HALF * r['rated_w'] * 1e3:.0f} mW")
    print("\n" + ("bom.py: every check passed" if ok else "bom.py: FAILED (see the FAIL lines above; BOM.md lists each with the change proposed)"))
    return 0 if ok else 1


BY_HAND = {
    "parts": 587,           # counted in KiCad's own netlist (kicad-cli sch export netlist of dual.kicad_sch), 2026-12-11, external pack protection
    "lines": 127,            # the same netlist's different (symbol, value, footprint); 407 and 92 until entries 41 and 42 added and split lines
    "divider_mW": 20.40,    # 60.3 / 85 700 = 0.7036 mA; squared x 41 200 = 20.40 mW
    "shunt_W": 2.888,       # 76 x 76 = 5776; x 0.0005 = 2.888 W
    "can_mW": 62.5,         # 9 / 120 = 75 mW; x 5/6 = 62.5 mW
    "enc_mW": 234.375,     # 5.25^2 / 117.6
    "vgls_need_V": 19.2,    # 16 x 1.2
    "bus_need_V": 72.36,    # 60.3 x 1.2
    "gate_mW": 233.5,       # 139e-9 x 20e3 = 2.78 mA; x 3 x 28 V = 233.5 mW
    "series_mW": 100.5,     # 0.61 x 0.61 x 0.27 = 100.5 mW
}
RECORDED = {1: 305.91, 10: 258.50, 100: 216.97}       # $ of parts for one board, as written in BOM.md

if __name__ == "__main__":
    sys.exit(main())
