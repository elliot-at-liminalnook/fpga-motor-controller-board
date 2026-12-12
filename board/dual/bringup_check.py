#!/usr/bin/env python3
"""The numbers of BRINGUP.md, worked out again from the design, and a check that the document still says them.

    python3 board/dual/bringup_check.py            check BRINGUP.md (exit 1 if anything differs or a sum disagrees)
    python3 board/dual/bringup_check.py --write    write the tables again into BRINGUP.md (the prose is left alone)

WHAT IT DOES
  1. Reads the board from circuit.py (the parts list, LOADS, ENTRY, REQUIRED_OFF_BOARD, FPGA_MUST, OPEN), the FPGA's
     figures from fpga/dual/rtl and fpga/dual/README.md, the host tool's from host/motorctl/registers.py, and the
     lessons' results from their READMEs (one sentence each, found by a pattern; a sentence that is gone is a FAIL,
     not a silent default).
  2. Works every expected bench reading out from those, twice where it can: once with a small circuit solver over
     the resistors drawn (the "simulation" here) and once by a hand formula. It fails if the two disagree by more
     than the tolerance printed in the line.
  3. Makes the tables of BRINGUP.md (the text between "<!-- BEGIN name -->" and "<!-- END name -->") and fails if
     the file's tables differ by one character.
  4. Reads the prose of BRINGUP.md outside the tables and fails if it holds a number with a unit (24 V, 51 s, ...)
     that is in none of the tables. So a figure in a sentence cannot drift from the design either.
  5. Plants three faults in a copy of the document (a changed table figure, a figure in the prose that no table has,
     a missing table) and fails unless each is caught.

WHAT IT DOES NOT COVER
  - No board exists. Every "expect" is what the design says, not what a board did.
  - The solver knows resistors only. A chip is an open circuit to it. A real meter reading across a rail is lower.
  - Datasheet figures typed below were read from the PDFs in docs/datasheets on 2026-12-10 with pdftotext; each has
    its page. They are typed, not parsed: a new datasheet revision is not noticed.
  - The lessons' sentences are trusted as written. If a lesson's README is stale against circuit.py, the figure taken
    from it is stale too. Where circuit.py can give the figure, circuit.py is used instead.
  - Whether the prose's INSTRUCTIONS are right. Only its numbers are checked.
"""
import math
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import circuit  # noqa: E402
import schlib  # noqa: E402   (circuit.py has put ../channel on the path)

DOC = HERE / "BRINGUP.md"
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def note(text):
    print(f"      {text}")


# ================================================================== datasheet figures (typed; page = PDF page)
# docs/datasheets/<file>.pdf, read with pdftotext on 2026-12-10. least / typical / most where the table has them.
BK12_REF = (1.181, 1.2, 1.218)       # V, LM5164 SNVSAU4D p5, "FB regulation voltage"
BK12_VIN_LEAST = 6.0                 # V, LM5164 p1, "Wide input voltage range of 6V to 100V"
BK12_DESIGN_VIN_LEAST = 15.0         # V, LM5164 p16: TI's 12 V design, "required input voltage range is 15V to 100V"
BK12_ACTIVE_MA = 0.88                # mA, LM5164 p5, "VIN active current", most
BK5_REF = (0.788, 0.800, 0.812)      # V, TPS62933 SLUSEA4D p6, "FB voltage", 0 to 85 C
BK5_UVLO_RISE = (3.4, 3.6, 3.8)      # V, TPS62933 p6, input lock-out, rising
BK3_REF = (0.588, 0.600, 0.612)      # V, TLV62569 SLVSDG1C p4, "Feedback regulation voltage"
DRV_SLEEP_UA = (20.0, 40.0)          # uA typical, most: DRV8353 SLVSDY6A p12, ENABLE = 0 V, 48 V, 25 C
DRV_AWAKE_MA = (8.5 + 1.9, 13.0 + 4.0)   # mA typical, most: p12, IVM + IVDRAIN, ENABLE high, 48 V
DRV_DVDD = (4.75, 5.0, 5.25)         # V, p12, DVDD regulator
DRV_VGLS = (13.0, 14.5, 16.0)        # V, p12, VGLS with VM = 15 V
DRV_VGSH = (9.0, 10.5, 12.0)         # V, p13, high-side gate to its source, VM = 15 V
DRV_VGSL = (9.5, 11.0, 12.5)         # V, p13, low-side gate, VM = 15 V
DRV_VM_UVLO_RISE = 8.8               # V, p15, DRV835xR, VM rising, most
DRV_VM_MOST = 80.0                   # V, p10, absolute maximum on VM (lesson 13 reads the same)
DRV_WAKE_MS = 1.0                    # ms, p12, tWAKE, most
DRV_EN_PULLDOWN = 100e3              # ohm, p12, logic inputs' pull-down to ground
DRV_GATE_HOLD = 150e3                # ohm, p36, the figure's resistor from each gate to its source while asleep (p53 says "an internal resistor")
INA_GAIN, INA_GAIN_ERR = 20.0, 0.002     # INA240A1 p5: 20 V/V, +-0.20 % at most
INA_OFFSET_V = 25e-6                 # V at the input, most (p5)
INA_MID_ERR = 0.001                  # p5, "Reference divider accuracy", most: the output at no current is half the supply
INA_CM = (-4.0, 80.0)                # V, p4, common-mode input voltage
CMP_OFFSET_V = 3e-3                  # V, LM339LV p8, input offset over temperature
WDT_MS = (1.0, 1.1)                  # ms, SN74LVC1G123 p7: Rext = 10 kohm, Cext = 0.1 uF
ISO_FAR_MA = (5.7, 8.6)              # mA typical, most: ISO7763 SLLSER1H p14, 5 V, inputs low (the larger of the two DC rows)
CAN_REC_MA = (4.5, 7.5)              # mA typical, most: TCAN1044A SLLSFJ3D p5, normal mode, recessive
FET_VDS, FET_VGS = 100.0, 20.0       # V, IPB027N10N5 Rev. 2.4 p4 (breakdown, least), p3 (gate to source, +-)
FET_VTH = (2.2, 3.0, 3.8)            # V, p4
FET_DIODE_V = (0.92, 1.2)            # V typical, most, at 100 A and 25 C (p5)
ADC_PIN_LEAST = -0.3                 # V, ADS7038 SBAS979C p4, an input against ground, absolute least
R_TOL_ASSUMED = 0.01                 # ASSUMED where circuit.py's value states none (lessons 08 and 13 assume the same)

# ================================================================== this procedure's own choices (no datasheet)
V_BENCH = 24.0          # V, the bench supply for stages 2 to 7. A choice; the script checks it is over TI's 15 V and under the flat battery
V_FLAT = 36.0           # V, "battery empty" as lessons 15 and 17 take it
V_SAFE = 1.0            # V, "discharged" for the waiting times. A choice: at 1 V the bus holds under a millijoule
I_TRIP_TEST_LEAST = 10.0    # A, the scaled trip is to be at or just over this. A choice
E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]

# ================================================================== the parts
PARTS = [dict(group=g, ref=r, lib=lib, value=v, nets=n, note=nt) for g, r, lib, v, _, n, _, nt in circuit.PARTS]


def value_of(text):
    """'41.2k 0.1%' -> 41200.0; 'CSS2H-2512R-L500F 0.5m 1%' -> 0.0005 (the last number with a unit letter or none)."""
    m = re.match(r"([\d.]+)\s*([pnumkM]?)(?![\w.])", text) or re.search(r"(?<![\w.])([\d.]+)([pnumkM])(?![\w.])", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


def tol_of(text):
    m = re.search(r"([\d.]+)\s*%", text)
    return float(m.group(1)) / 100 if m else R_TOL_ASSUMED


def pins_by_name(p):
    name = p["lib"].split(":")[1]
    return {nm: p["nets"].get(num) for _, num, nm, *_ in schlib.symbol_pins(circuit.symbol(p["lib"]), name)}


def find(note=None, group=None, value=None, lib=None, one=True):
    hit = [p for p in PARTS if (note is None or note in p["note"]) and (group is None or p["group"] == group)
           and (value is None or p["value"].startswith(value)) and (lib is None or p["lib"] == lib)]
    if one:
        if len(hit) != 1:
            raise SystemExit(f"FAIL  circuit.py: expected one part for note={note!r} group={group!r} value={value!r}, found {len(hit)}")
        return hit[0]
    return hit


def r_on(a, b):
    """The one resistor drawn between two nets."""
    hit = [p for p in PARTS if p["lib"] == "Device:R" and set(p["nets"].values()) == {a, b}]
    if len(hit) != 1:
        raise SystemExit(f"FAIL  circuit.py: expected one resistor between {a} and {b}, found {len(hit)}")
    return hit[0]


def caps_on(a, b, lib=("Device:C", "Device:C_Polarized")):
    return [p for p in PARTS if p["lib"] in lib and set(p["nets"].values()) == {a, b}]


# ================================================================== the solver: resistors only
SHORT = 1e-3        # ohm: a coil, a fuse, a made solder jumper, a shunt's sense tap, as a resistor
GMIN = 1e-11        # siemens from every net to nowhere, so that a net with no resistor path still has an answer
OPEN = 2e7          # ohm: at or above this the answer is "no path" (20 Mohm; GMIN alone gives far more)


def _base_edges():
    out = []
    for p in PARTS:
        n = p["nets"]
        if p["lib"] in ("Device:R", "Device:Thermistor_NTC"):       # the thermistor at its 25 C value
            out.append((p["ref"], n["1"], n["2"], value_of(p["value"])))
        elif p["lib"] in ("Device:L", "Device:Fuse") or p["lib"].startswith("Jumper:SolderJumper_2_Bridged"):
            out.append((p["ref"], n["1"], n["2"], SHORT))
        elif p["lib"] == "channel:Shunt_Kelvin":
            by = pins_by_name(p)
            out += [(p["ref"], by["I+"], by["I-"], value_of(p["value"])), ("", by["I+"], by["S+"], SHORT), ("", by["I-"], by["S-"], SHORT)]
    return [e for e in out if e[1] and e[2]]


BASE = _base_edges()


def edges(extra=(), scale=None):
    return [(a, b, r * (scale or {}).get(ref_, 1.0)) for ref_, a, b, r in BASE] + list(extra)


def solve(fixed, extra=(), scale=None):
    """Net voltages with the nets in `fixed` held and every other net left to the resistors. Also the current out of each fixed net."""
    es = edges(extra, scale)
    nets = sorted({n for a, b, _ in es for n in (a, b)} | set(fixed))
    ix = {n: i for i, n in enumerate(nets)}
    g = np.zeros((len(nets), len(nets)))
    for a, b, r in es:
        i, j = ix[a], ix[b]
        g[i, i] += 1 / r; g[j, j] += 1 / r; g[i, j] -= 1 / r; g[j, i] -= 1 / r      # noqa: E702
    g[np.diag_indices(len(nets))] += GMIN
    a_ = g.copy()
    rhs = np.zeros(len(nets))
    for n, v in fixed.items():
        a_[ix[n], :] = 0; a_[ix[n], ix[n]] = 1; rhs[ix[n]] = v                         # noqa: E702
    v = np.linalg.solve(a_, rhs)
    out = g @ v
    return {n: v[ix[n]] for n in nets}, {n: out[ix[n]] for n in fixed}


def r_between(a, b, extra=()):
    _, i = solve({a: 1.0, b: 0.0}, extra)
    return 1.0 / i[a]


def band(fn, refs):
    """fn(scale) -> a number. Returns (least, nominal, most) with each named resistor moved by its stated tolerance
    in the direction that hurts (first order: one resistor at a time, then added up)."""
    nom = fn({})
    spread = 0.0
    for p in refs:
        t = tol_of(p["value"])
        spread += abs(fn({p["ref"]: 1 + t}) - nom)
    return nom - spread, nom, nom + spread


RESISTORS = [p for p in PARTS if p["lib"] == "Device:R"]

# ================================================================== reading the lessons and the FPGA's files
_texts = {}


def text_of(rel):
    if rel not in _texts:
        f = ROOT / rel
        _texts[rel] = re.sub(r"\s+", " ", f.read_text()) if f.exists() else None
    return _texts[rel]


def lesson(rel, pattern, n=1):
    """One or more numbers from a sentence of a lesson's README. A sentence that is gone is a FAIL."""
    t = text_of(rel)
    m = re.search(pattern, t) if t else None
    if not m:
        report(False, f"{rel}: the sentence this script reads is gone (pattern {pattern!r}). The figure is taken as NaN.")
        return float("nan") if n == 1 else (float("nan"),) * n
    got = tuple(float(x.replace(",", "")) for x in m.groups()[:n])
    return got[0] if n == 1 else got


L17, L12, L18, L20 = "sim/17_supplies/README.md", "sim/12_power_on/DUAL.md", "sim/18_can/README.md", "sim/20_module_socket/README.md"
L14, L15, L16 = "sim/14_closed_loop/README.md", "sim/15_limits/README.md", "sim/16_identify/README.md"
L02, L08, L13, L04 = "sim/02_gate_drive/DUAL.md", "sim/08_dead_time_and_overcurrent/DUAL.md", "sim/13_overvoltage_ladder/DUAL.md", "sim/04_brake_resistor/DUAL.md"
FREADME, AUDIT = "fpga/dual/README.md", "board/reviews/audit-2026-12-10.md"

# ---- the FPGA's own figures
top = (ROOT / "fpga/dual/rtl/dual_top.v").read_text()
HALF, DEAD = (int(re.search(rf"parameter {k} = (\d+)", top).group(1)) for k in ("HALF", "DEAD"))
sys.path.insert(0, str(ROOT / "host"))
from motorctl import registers as REG  # noqa: E402
CLK = REG.CLK_HZ
F_PWM, T_DEAD = CLK / (2 * HALF), DEAD / CLK
DRV_WRITTEN = not re.search(r"assign\s+cs_drv_n\s*=\s*2'b11", top)
SYS_OK_IN_FPGA = bool(re.search(r"\bsys_ok\b", top))
core = (ROOT / "fpga/dual/rtl/channel_core.v").read_text()
WAKE = int(re.search(r"parameter WAKE = (\d+)", core).group(1))
safety = (ROOT / "fpga/trial/rtl/safety.v").read_text()
SOFT_TRIP_A = int(re.search(r"I_TRIP = 16'sd(\d+)", safety).group(1)) * REG.FS_I / 32768
SOFT_TRIP_N = int(re.search(r"parameter TRIP_N\s*=\s*(\d+)", safety).group(1))
CAN_ID = int(re.search(r"CAN_ID = 11'h([0-9a-fA-F]+)", top).group(1), 16)
fpga_readme = text_of(FREADME)
LOADER_CHOSEN = "no tool has been chosen" not in fpga_readme
FS_BYTES = lesson(FREADME, r"tang25k\.fs` \(([\d,]+) bytes")
LOCK_MS = lesson(FREADME, r"high without a break for ([\d.]+) ms")

# ================================================================== the sums
E = circuit.ENTRY
CH = circuit.CHANNELS
print("== the sums: solver against hand formula, and the lessons' own figures")

# ---- the three rails, from their feedback dividers
def rail(up_note, low_note, ref):
    up, low = find(up_note, "supply"), find(low_note, "supply")
    ru, rl, tu, tl = value_of(up["value"]), value_of(low["value"]), tol_of(up["value"]), tol_of(low["value"])
    return (ref[0] * (1 + ru * (1 - tu) / (rl * (1 + tl))), ref[1] * (1 + ru / rl), ref[2] * (1 + ru * (1 + tu) / (rl * (1 - tl)))), up, low


(V12_LO, V12_DIV, V12_HI_DIV), r12u, r12l = rail("12 V feedback, upper", "12 V feedback, lower", BK12_REF)
(V5_LO, V5, V5_HI), r5u, r5l = rail("5 V feedback, upper", "5 V feedback, lower", BK5_REF)
(V33_LO, V33, V33_HI), r33u, r33l = rail("3.3 V feedback, upper", "3.3 V feedback, lower", BK3_REF)
s12, s5, s33 = lesson(L17, r"\*\*Voltages\.\*\* ([\d.]+) V, ([\d.]+) V and ([\d.]+) V", 3)
V12 = s12                       # the lesson's simulated figure: this kind of chip regulates the ripple's lowest point, so the average is above the divider's sum
V12_HI = V12_HI_DIV + (s12 - V12_DIV)
report(abs(V5 - s5) <= 0.001 * s5 and abs(V33 - s33) <= 0.001 * s33 and 0 <= s12 - V12_DIV <= 0.015 * V12_DIV,
       f"rails by hand from the feedback dividers: {V12_DIV:.2f} V, {V5:.3f} V, {V33:.3f} V; lesson 17 simulated {s12} V, {s5} V, {s33} V "
       f"(tolerance 0.1 % on the 5 V and 3.3 V; the 12 V may sit up to 1.5 % above the divider's sum, lesson 17 says why)")
for name, fixed_v, net, hand in (("5 V feedback pin", V5, "BK5_FB", BK5_REF[1]), ("3.3 V feedback pin", V33, "BK33_FB", BK3_REF[1])):
    v, _ = solve({{"BK5_FB": "+5V", "BK33_FB": "+3V3"}[net]: fixed_v, "GND": 0.0})
    report(abs(v[net] - hand) <= 0.001 * hand, f"solver: the {name} sits at {v[net]:.4f} V with its rail at {fixed_v:.3f} V; by hand {hand} V (0.1 %)")
RIPPLE12 = lesson(L17, r"under (\d+) mV on the 12 V")
RIPPLE33 = lesson(L17, r"scales to about (\d+) mV")
RIPPLE33_MODEL = lesson(L17, r"about (\d+) mV on the 3\.3 V rail in the model")
T12_UP = lesson(L17, r"12 V rail is up in ([\d.]+) ms")
V5_START, T5_UP = lesson(L17, r"12 V rail passes ([\d.]+) V and takes ([\d.]+) ms", 2)
V33_START = lesson(L17, r"5 V rail passes ([\d.]+) V")
MODULE_A_LIMIT = lesson(L17, r"measured above about ([\d.]+) A")
report(abs(V5_START - BK5_UVLO_RISE[1]) < 0.05, f"lesson 17 starts the 5 V regulator at {V5_START} V of input; TPS62933 p6 gives {BK5_UVLO_RISE[1]} V typical ({BK5_UVLO_RISE[0]} to {BK5_UVLO_RISE[2]} V)")

# ---- the loads (circuit.py's own table), with and without the module
def is_module(what):
    return "module" in what or "FPGA" in what


I33_ALL = sum(n * ma for _, n, ma, _ in circuit.LOADS["+3V3"])
I33_BARE = sum(n * ma for what, n, ma, _ in circuit.LOADS["+3V3"] if not is_module(what))
I5_MODULE = sum(n * ma for what, n, ma, _ in circuit.LOADS["+5V"] if is_module(what))
EFF = circuit.EFFICIENCY
report(abs(I33_ALL - circuit.BY_HAND["+3V3"]) <= 1.0, f"circuit.py's 3.3 V rows add up to {I33_ALL:.0f} mA; its hand sum says {circuit.BY_HAND['+3V3']} mA (1 mA)")
def chain(kind, group):
    """The resistors of one divider from the bus, by their notes."""
    return find(kind, group, lib="Device:R", one=False)


BUS_CHAINS = [c for n in CH for c in (chain("bus voltage divider", f"sense{n}"), chain("over-voltage divider", f"trip{n}")) if c]
BUS_CHAINS += [chain(f"brake {b} divider", "brake") for b in "AB"]
def chain_ohms(c):
    if c[0]["group"].startswith("trip"):
        assert len(c)==7
        return 24300+28700+29400+1/(2/11000+2/16500)
    return sum(value_of(p["value"]) for p in c)
R_BLEED_HAND = 1 / (sum(1 / chain_ohms(c) for c in BUS_CHAINS)+2/(94000+85700))
R_BLEED = r_between("VBUS", "GND")
report(abs(R_BLEED - R_BLEED_HAND) <= 0.001 * R_BLEED_HAND,
       f"six direct dividers and two phase-A bias paths, neglecting weak brake feedback: {R_BLEED / 1e3:.2f} kohm by the solver, {R_BLEED_HAND / 1e3:.2f} kohm by hand (0.1 %)")


def bus_ma(volts, i33, i5_extra, drivers_awake=False):
    """Bus current, mA, at most: the rails' loads through three regulators at circuit.py's efficiency, and what hangs on the bus itself."""
    i5 = i5_extra + i33 * V33 / EFF / V5
    i12 = i5 * V5 / EFF / V12 + sum(n*ma for _,n,ma,_ in circuit.LOADS["+12V"])
    own = volts / R_BLEED * 1e3 + BK12_ACTIVE_MA + len(CH) * (DRV_AWAKE_MA[1] if drivers_awake else DRV_SLEEP_UA[1] / 1e3)
    return i12 * V12 / EFF / volts + own


def round_up(x, step):
    return math.ceil(x / step - 1e-9) * step


I_BARE = bus_ma(V_BENCH, I33_BARE, 0.0)
I_MOD = bus_ma(V_BENCH, I33_ALL, I5_MODULE)
P_BARE = I_BARE * V_BENCH / 1e3
I_LIMIT_2 = round_up(3 * P_BARE / BK12_VIN_LEAST * 1e3, 50.0)       # mA: three times what the same power takes at the 12 V regulator's least input
I_LIMIT_4 = round_up(3 * I_MOD * V_BENCH / BK12_VIN_LEAST, 50.0)
report(BK12_DESIGN_VIN_LEAST < V_BENCH < V_FLAT and V_BENCH > DRV_VM_UVLO_RISE and V_BENCH >= 15.0,
       f"the bench voltage, {V_BENCH:.0f} V, is over the {BK12_DESIGN_VIN_LEAST:.0f} V TI's 12 V design asks (LM5164 p16), over the driver's {DRV_VM_UVLO_RISE} V lock-out "
       f"and the 15 V its full gate voltage is given at (DRV8353 p12, p13), and under the flat battery's {V_FLAT:.0f} V")

# ---- the bus capacitors and how they empty
C_BULK = sum(value_of(p["value"]) for p in caps_on("VBUS", "GND", ("Device:C_Polarized",)))
C_CER = sum(value_of(p["value"]) for p in caps_on("VBUS", "GND", ("Device:C",)))
report(abs(C_BULK - E["bus_F"]) < 1e-9, f"bulk capacitors on the bus: {C_BULK * 1e3:.2f} mF from the parts; circuit.py's ENTRY says {E['bus_F'] * 1e3:.2f} mF")
C_BUS = C_BULK + C_CER              # the ceramics at their printed value: they hold less with voltage on them, so this is the slow side
TAU = R_BLEED * C_BUS
V_TRIP = circuit.trip_level(1, 3.3) if hasattr(circuit, "trip_level") else E["bus_trip_V"]


def joules(v):
    return 0.5 * C_BUS * v * v


def wait_s(v):
    return TAU * math.log(v / V_SAFE)


L12_TAU = lesson(L12, r"with (\d+) s for each fall to 37 %")
L12_NOTE = "" if abs(L12_TAU - TAU) <= 0.05 * TAU else f" Lesson 12 on this board still says {L12_TAU:.0f} s: it counts two dividers and the bulk capacitors only, and `circuit.py` now draws {len(BUS_CHAINS)} dividers"
if L12_NOTE:
    note(f"sim/12_power_on/DUAL.md says {L12_TAU:.0f} s for the bus's fall to 37 %; from circuit.py as it is now it is {TAU:.0f} s. The lesson's sentence is stale; this script uses circuit.py.")
T_TO_6 = 0.5 * C_BUS * (V_BENCH ** 2 - BK12_VIN_LEAST ** 2) / P_BARE
v, _ = solve({"VBUS": 1.0, "GND": 0.0})
report(all(abs(v[f"M{n}_VBUS_SENSE"] - value_of(r_on(f"M{n}_VBUS_SENSE", "GND")["value"]) / sum(value_of(p["value"]) for p in chain("bus voltage divider", f"sense{n}"))) < 1e-6 for n in CH),
    f"solver: the bus reading is {v['M1_VBUS_SENSE']:.5f} of the bus; by hand, lower over the sum of the three, the same (1 part in a million)")
K_BUS = v["M1_VBUS_SENSE"]

# ---- the hardware trip: thresholds, and the same with a test resistor fitted
SHUNT = find(lib="channel:Shunt_Kelvin", group="power1", one=False)[0]
R_SHUNT, T_SHUNT = value_of(SHUNT["value"]), tol_of(SHUNT["value"])
A_PER_V = 1 / (INA_GAIN * R_SHUNT)
report(abs(REG.FS_I - 1.65 * A_PER_V) < 0.01, f"full scale: half of 3.3 V over gain {INA_GAIN:.0f} and {R_SHUNT * 1e3} mohm is {1.65 * A_PER_V:.0f} A; the host tool's FS_I is {REG.FS_I:.0f} A")


def oc_ratios(n, extra=(), scale=None):
    v, _ = solve({"+3V3": 1.0, "GND": 0.0}, extra, scale)
    return v[f"M{n}_OC_HI_REF"], v[f"M{n}_OC_LO_REF"]


def trip_amps(n, rail_v, extra=(), scale=None):
    hi, lo = oc_ratios(n, extra, scale)
    return (hi - 0.5) * rail_v * A_PER_V, (lo - 0.5) * rail_v * A_PER_V


OC_PARTS = {n: [find(f"trip thresholds, {w}", f"trip{n}") for w in ("top", "middle", "bottom")] for n in CH}
rt, rm, rb = (value_of(p["value"]) for p in OC_PARTS[1])
hi_hand, lo_hand = (rm + rb) / (rt + rm + rb), rb / (rt + rm + rb)
hi_s, lo_s = oc_ratios(1)
report(abs(hi_s - hi_hand) < 1e-6 and abs(lo_s - lo_hand) < 1e-6 and oc_ratios(2) == oc_ratios(1),
       f"trip thresholds: {hi_s:.4f} and {lo_s:.4f} of the 3.3 V rail by the solver, {hi_hand:.4f} and {lo_hand:.4f} by hand (1 part in a million); both channels alike")
TRIP_NOM = trip_amps(1, V33)[0]
TRIP_33 = trip_amps(1, 3.3)[0]
l08_trip = lesson(L08, r"Board's own overcurrent trip \| ([\d.]+) A")
report(abs(TRIP_33 - l08_trip) <= 0.005 * l08_trip, f"the trip at a rail of exactly 3.3 V: {TRIP_33:.1f} A; lesson 08 on this board says {l08_trip} A (0.5 %). At the rail's own {V33:.3f} V: {TRIP_NOM:.1f} A")


def trip_band(n, extra=()):
    lo_r, nom_r, hi_r = band(lambda s: oc_ratios(n, extra, s)[0] - 0.5, OC_PARTS[n])
    other = T_SHUNT + INA_GAIN_ERR
    fixed = (CMP_OFFSET_V + INA_OFFSET_V * INA_GAIN) * A_PER_V
    return (lo_r * V33_LO * A_PER_V * (1 - other) - fixed - INA_MID_ERR * V33 / 2 * A_PER_V, nom_r * V33 * A_PER_V,
            hi_r * V33_HI * A_PER_V * (1 + other) + fixed + INA_MID_ERR * V33 / 2 * A_PER_V)


TRIP_LO, _, TRIP_HI = trip_band(1)
MID = OC_PARTS[1][1]


def test_extra(n, ohms):
    p = OC_PARTS[n][1]
    return [(p["nets"]["1"], p["nets"]["2"], ohms)]


R_TEST = min((d * e for d in (100.0, 1e3, 1e4) for e in E24 if trip_amps(1, V33, test_extra(1, d * e))[0] >= I_TRIP_TEST_LEAST),
             key=lambda r: trip_amps(1, V33, test_extra(1, r))[0])
TEST_LO, TEST_NOM, TEST_HI = trip_band(1, test_extra(1, R_TEST))
rm_t = 1 / (1 / rm + 1 / R_TEST)
test_hand = ((rm_t + rb) / (rt + rm_t + rb) - 0.5) * V33 * A_PER_V
report(abs(TEST_NOM - test_hand) <= 0.001 * test_hand, f"with {R_TEST / 1e3:g} kohm across {MID['ref']} ({MID['value']}) the trip is at {TEST_NOM:.2f} A by the solver, {test_hand:.2f} A by hand (0.1 %)")
TRIP_FILTER_US = {n: value_of(r_on(f"M{n}_SO_A", net)["value"]) * sum(value_of(c["value"]) for c in caps_on(net, "GND")) * 1e6
                  for n in CH for net in [pins_by_name(find("trip comparators 1", f"trip{n}", lib="channel:LM339LV"))["IN1-"]]}
TRIP_NET = pins_by_name(find("trip comparators 1", "trip1", lib="channel:LM339LV"))["IN1-"].replace("M1_", "")
T_TRIP_US, PEAK14 = lesson(L14, r"every gate off ([\d.]+) µs after 80 A; peak (\d+) A", 2)
RISE14 = lesson(L14, r"climbs at (\d+) A/µs")
MOTOR_R, MOTOR_L, MOTOR_ITEST = lesson(L16, r"5065 outrunner, 270 rpm/V \| (\d+) mΩ \| (\d+) µH \| \d+ \| [\d.]+ \| (\d+) A", 3)
R_STALL = lesson(L15, r"I² x ([\d.]+) mΩ")
OVERSHOOT = V_BENCH / (2 * MOTOR_L * 1e-6) * T_TRIP_US * 1e-6
I_TEST_ASK = round_up(1.5 * TEST_NOM, 1.0)
I_CAL = math.floor(TEST_LO / 2)
P_STALL = 1.5 * TEST_HI ** 2 * R_STALL / 1e3
I_LIMIT_6 = round_up(2 * (P_STALL / V_BENCH * 1e3 + bus_ma(V_BENCH, I33_ALL, I5_MODULE, True)), 500.0)
DIODE_W = FET_DIODE_V[1] * TEST_HI
MOT_BELOW = FET_DIODE_V[1]
report(-MOT_BELOW > INA_CM[0] and -MOT_BELOW * K_BUS > ADC_PIN_LEAST,
       f"static trip test: the motor pad sits up to {MOT_BELOW} V below ground (the MOSFET's diode, FET p5). The amplifier allows {INA_CM[0]:.0f} V (INA240 p4); the "
       f"phase divider passes {-MOT_BELOW * K_BUS * 1e3:.0f} mV to the converter, which allows {ADC_PIN_LEAST} V (ADS7038 p4)")

# ---- the over-voltage trip
OVC = {n: find("over-voltage", f"trip{n}", lib="channel:LM339LV") for n in CH}
OV_NET = pins_by_name(OVC[1])["IN3-"]
OV_REFNET = pins_by_name(OVC[1])["IN3+"]


def ov_level(rail_v, scale=None, n=1):
    vr, _ = solve({"+3V3": 1.0, "GND": 0.0}, scale=scale)
    vb, _ = solve({"VBUS": 1.0, "GND": 0.0, "+3V3": 0.0}, scale=scale)
    return rail_v * vr[OV_REFNET.replace("M1_", f"M{n}_")] / vb[OV_NET.replace("M1_", f"M{n}_")]


OV_AT_33 = ov_level(3.3)
if hasattr(circuit, "trip_level"):
    report(abs(OV_AT_33 - circuit.trip_level(1, 3.3)) <= 0.002 * OV_AT_33,
           f"over-voltage trip at a rail of exactly 3.3 V: {OV_AT_33:.2f} V by the solver, {circuit.trip_level(1, 3.3):.2f} V by circuit.py's own formula (0.2 %: the reference's divider is loaded by nothing, the bus divider by the rail's resistors not at all)")
OV_PARTS = chain("over-voltage", "trip1") if chain("over-voltage divider", "trip1") else chain("over-voltage", "trip1") + chain("bus voltage divider", "sense1")
ov_lo_k, OV_NOM_K, ov_hi_k = band(lambda s: ov_level(1.0, s), OV_PARTS)
OV_REF_K = solve({"+3V3": 1.0, "GND": 0.0})[0][OV_REFNET]
OV_NOM = OV_NOM_K * V33
OV_LO = ov_lo_k * V33_LO * (1 - CMP_OFFSET_V / (V33 * OV_REF_K))
OV_HI = ov_hi_k * V33_HI * (1 + CMP_OFFSET_V / (V33 * OV_REF_K))
_, i_th = solve({OV_NET: 1.0, "VBUS": 0.0, "GND": 0.0, "+3V3": 0.0})
OV_TAU_US = 1 / i_th[OV_NET] * sum(value_of(c["value"]) for c in caps_on(OV_NET, "GND")) * 1e6
report(E["battery_V"] < OV_LO and OV_HI < DRV_VM_MOST, f"over-voltage trip: {OV_NOM:.1f} V at the rail's own {V33:.3f} V, {OV_LO:.1f} to {OV_HI:.1f} V over the stated tolerances; "
       f"above the full battery's {E['battery_V']} V and under the driver's {DRV_VM_MOST:.0f} V. Its filter: {OV_TAU_US:.1f} us")

# ---- the pull-downs against the FPGA's pull-up, and the lines' resting levels
PD = value_of(circuit.PULL_DOWN)
PULLED = [f"M{n}_{s}" for n in CH for s in circuit.PULLED_DOWN] + ["WDT_KICK"]
report(all(abs(r_between(net, "GND") - PD) < 1.0 for net in PULLED), f"solver: each of the {len(PULLED)} lines the module drives reads {PD / 1e3:g} kohm to ground, as drawn")
LOAD_V_MED, LOAD_V_STRONG = 150e-6 * PD, circuit.MODULE_PULL_UP_UA * 1e-6 * PD
s_med, s_strong = lesson(L20, r"150 µA, Medium \| ([\d.]+) V"), lesson(L20, r"400 µA, Strong \| ([\d.]+) V")
report(abs(LOAD_V_MED - s_med) <= 0.02 and abs(LOAD_V_STRONG - s_strong) <= 0.02,
       f"a pulled-down line while the FPGA loads: {LOAD_V_MED:.2f} V and {LOAD_V_STRONG:.2f} V by hand (150 and {circuit.MODULE_PULL_UP_UA:.0f} uA x {PD / 1e3:g} kohm); lesson 20 simulated {s_med} and {s_strong} V (0.02 V)")

# ---- the watchdog, the PWM
wdt_r, wdt_c = value_of(find("watchdog time, resistor")["value"]), value_of(find("watchdog time, capacitor")["value"])
report(abs(wdt_r - 10e3) < 1 and abs(wdt_c - 100e-9) < 1e-12, f"the watchdog's parts are {wdt_r / 1e3:g} kohm and {wdt_c * 1e9:g} nF, the pair its datasheet gives {WDT_MS[0]} to {WDT_MS[1]} ms for (SN74LVC1G123 p7)")
l14_wdt = lesson(L14, r"watchdog turns both bridges off in ([\d.]+) ms")
l02_khz, l02_dead = lesson(L02, r"2 x 900\) = (\d+) kHz, dead time 15 clocks = (\d+) ns", 2)
report(abs(F_PWM / 1e3 - l02_khz) < 0.01 and abs(T_DEAD * 1e9 - l02_dead) < 0.5,
       f"PWM from dual_top.v: {CLK / 1e6:.0f} MHz / (2 x {HALF}) = {F_PWM / 1e3:.0f} kHz, dead time {DEAD} clocks = {T_DEAD * 1e9:.0f} ns; lesson 02 on this board says {l02_khz:.0f} kHz and {l02_dead:.0f} ns")
GAP_SIM, GAP_HAND = lesson(L08, r"As built, 50\.4 V \| [\d.]+ / [\d.]+ ns \| [\d.]+ / [\d.]+ V \| (\d+) / (\d+) ns", 2)
DRV_DEAD_RESET = lesson(L08, r"Driver's own dead time \| \*{0,2}(\d+) ns")
QG_MA = lesson(L02, r"3 x 165 nC x 20 kHz \(DRV p68 eq\. 12\) \| ([\d.]+) mA")
C_NODE_NF = lesson(L02, r"phase node's own ([\d.]+) nF")
BUMP_V = lesson(L02, r"1 A x 1\.8 Ω \(FET's most\) = ([\d.]+) V")
BUMP_HOT_C = lesson(L08, r"lowest threshold from about (\d+) °C")
FALL_NS = lesson(L08, r"Current falls in \| (\d+) ns")
STRAY_NH = lesson(L08, r"rest on an \*\*assumed\*\* (\d+) nH")
SPIKE_SIM, SPIKE_HAND, SPIKE_PEAK = lesson(L02, r"2000 mA, as the board is \| (\d+) V \| (\d+) V \| \*\*(\d+) V\*\*", 3)
EDGE_NS = lesson(L02, r"Voltage rises in \(turn-off\) \| ([\d.]+) ns")
V_PER_A = STRAY_NH * 1e-9 / (FALL_NS * 1e-9)        # volts of spike for each ampere switched off, by hand: L x I / t
report(abs(V_PER_A * 80 - lesson(L08, r"\| Spike \| (\d+) V")) <= 0.05 * V_PER_A * 80,
       f"turn-off spike at the driver's reset setting, by hand: {STRAY_NH:.0f} nH x I / {FALL_NS:.0f} ns = {V_PER_A:.2f} V for each ampere, {V_PER_A * 80:.0f} V at 80 A; lesson 08 on this board says the same (5 %)")
P_COSS = 3 * len(CH) * C_NODE_NF * 1e-9 * V_BENCH ** 2 * F_PWM
I_PWM_RISE = len(CH) * (DRV_AWAKE_MA[1] + QG_MA) + P_COSS / V_BENCH * 1e3


def ceiling_a(volts):
    return (FET_VDS - volts) / V_PER_A


# ---- braking with nothing to take it; the stop line; the far side
J_ROTOR = 1e-4 if "1e-4 kg m²" in (text_of(L04) or "") else float("nan")
report(J_ROTOR == J_ROTOR, "lesson 04 on this board still names the rotor's inertia, 1e-4 kg m² (lesson 14's assumption)")
E_TO_TRIP = 0.5 * C_BUS * (OV_LO ** 2 - V_BENCH ** 2)
RPM_SAFE = math.floor(math.sqrt(2 * E_TO_TRIP / J_ROTOR) * 60 / (2 * math.pi) / 100) * 100
TOP_RPM = lesson(L15, r"Top speed, almost no load \| ([\d,]+) rpm")
RPM_BENCH_TOP = TOP_RPM * V_BENCH / E["battery_V"]
HELD_A = lesson(L15, r"each channel holds \*\*(\d+) A")
STANDSTILL_A = lesson(L15, r"60 A in the motor takes under (\d+) A from the battery")
REGEN_A = lesson(L15, r"returns up to (\d+) A")
FRAME_C = lesson(L15, r"60 A for as long as wanted with the frame at (\d+) °C")
IMAX_RESET = REG.q15_to_amps(REG.I_MAX_RESET_RAW)
IDENT_S = lesson(L16, r"It takes about ([\d.]+) s")
TOL16 = lesson(L16, r"Tolerances: R (\d+) %, L (\d+) %, pole pairs exact, direction exact, angle (\d+) electrical degrees, back-EMF constant (\d+) %", 4)
TOL16_I = lesson(L16, r"current afterwards (\d+) %")
STIFF_V = lesson(L12, r"(\d+) V on the bus with half a metre of lead")
INRUSH_A = lesson(L12, r"about (\d+) A flows for a tenth")
STOP_US = lesson(L18, r"wire driven low:\*\* RUN is under 0\.8 V ([\d.]+) µs later")
BLEED_F = r_on("+5V_F", "GND_F")
STOP_PD, STOP_SER = r_on("RUN_F_IN", "GND_F"), r_on("RUN_F_IN", "RUN_F")
STOP_LOCAL = r_on("RUN_F", "GND_F")
local_stop = value_of(STOP_LOCAL["value"])
report(local_stop == 24e3 and all(p[5]["1"]=="RUN_F_IN" and p[5]["5"]=="+5V_F" for p in circuit.PARTS if p[7].startswith("CAN connector")), "stop local return and both connector pinouts")
I_FAR_TYP = ISO_FAR_MA[0] + CAN_REC_MA[0] + 5.0 / value_of(BLEED_F["value"]) * 1e3
I_FAR_MOST = ISO_FAR_MA[1] + CAN_REC_MA[1] + .8 + .005 + 5500/.99*(
    1/value_of(BLEED_F["value"]) + 1/value_of(STOP_PD["value"]) + 1/(value_of(STOP_SER["value"])+local_stop))
I_LIMIT_FAR = round_up(2 * I_FAR_MOST, 10.0)
G14_HIGH, G14_LOW = 3.33, 1.41        # V, circuit.py's block 7: SN74LVC1G14 p7, switches high at most at 3.33 V on 5.5 V, low at least at 1.41 V on 4.5 V
report("3.33 V at most on 5.5 V" in (pathlib.Path(circuit.__file__).read_text()) and "1.41 V at least" in pathlib.Path(circuit.__file__).read_text(),
       f"circuit.py still gives the inverter's two levels, {G14_HIGH} V and {G14_LOW} V (SN74LVC1G14 p7)")
PRECHARGE = circuit.REQUIRED_OFF_BOARD["pre-charge"][0] if hasattr(circuit, "REQUIRED_OFF_BOARD") else float("nan")
BATT_FUSE = circuit.REQUIRED_OFF_BOARD["battery fuse"][0] if hasattr(circuit, "REQUIRED_OFF_BOARD") else float("nan")
HELD_CAPS = circuit.FPGA_MUST["held_current_bulk_caps_A"][0] if hasattr(circuit, "FPGA_MUST") else float("nan")
BEMF_MOST = circuit.FPGA_MUST["back_emf_line_peak_V"][0] if hasattr(circuit, "FPGA_MUST") else float("nan")
report(all(x == x for x in (PRECHARGE, BATT_FUSE, HELD_CAPS, BEMF_MOST)), "circuit.py states what must be added off the board and what the FPGA must keep (REQUIRED_OFF_BOARD, FPGA_MUST)")

# ================================================================== the tables
def ref(p):
    return p["ref"]


def refs(ps):
    return ", ".join(p["ref"] for p in ps)


def kohm(x):
    return f"{x / 1e3:.2f} kΩ" if x < 1e5 else f"{x / 1e3:.1f} kΩ"


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


JTAG, WDT = find("programming header"), find("watchdog", lib="channel:SN74LVC1G123")
LATCH = {n: find("trip latch, motor", f"trip{n}") for n in CH}
B = {}

# ---- settings
B["settings"] = table(["Setting", "Value", "Where it comes from"], [
    ["Bench voltage, stages 2 to 7", f"{V_BENCH:.0f} V", f"this procedure's choice: over the {BK12_DESIGN_VIN_LEAST:.0f} V that TI's 12 V design asks (LM5164 p16) and the 15 V the gate driver's full gate voltage is given at (DRV8353 p12), under the flat battery's {V_FLAT:.0f} V"],
    ["Energy in the bus capacitors at that voltage", f"{joules(V_BENCH):.2f} J", f"½ C V², C = {C_BUS * 1e3:.2f} mF ({C_BULK * 1e3:.1f} mF of bulk capacitors and {C_CER * 1e6:.0f} µF of ceramic ones at their printed value, counted from `circuit.py`)"],
    ["Current limit, stage 2 (no module)", f"{I_LIMIT_2:.0f} mA", f"three times what the board's {P_BARE:.1f} W at most takes at {BK12_VIN_LEAST:.0f} V, the 12 V regulator's least input (LM5164 p1), rounded up to 50 mA. Lower and the supply may stick in its limit while the rails start"],
    ["Current limit, stages 4 and 5 (module fitted)", f"{I_LIMIT_4:.0f} mA", "the same rule with the module's allowances added (`circuit.py`, LOADS)"],
    ["Current limit, stages 6 and 7 (current in a motor)", f"{I_LIMIT_6 / 1e3:.1f} A", f"twice (the board with both drivers awake, and 1.5 × I² × {R_STALL:g} mΩ at the scaled trip's highest {TEST_HI:.1f} A), rounded up to 0.5 A. {R_STALL:g} mΩ is lesson 15's motor and board; another motor changes it"],
    ["Cable-side supply", f"5 V, limit {I_LIMIT_FAR:.0f} mA", f"twice the most the cable side draws, {I_FAR_MOST:.1f} mA (see stage 3)"],
    ["\"Discharged\"", f"under {V_SAFE:.0f} V", f"this procedure's choice: {joules(V_SAFE) * 1e3:.1f} mJ left"],
])

# ---- hazards
drv_line = ("The FPGA writes the gate drivers' settings (`dual_top.v` no longer holds `cs_drv_n` high). THIS TABLE ROW WAS WRITTEN FOR THE OTHER CASE: read lesson 08 again before trusting it."
            if DRV_WRITTEN else
            f"**The FPGA does not write the gate drivers' settings** (`dual_top.v`: `assign cs_drv_n = 2'b11;`). Each driver runs at its reset values. Two consequences: "
            f"(a) the gate that should stay off is lifted by up to {BUMP_V:.2f} V at each edge, which is over a worst-case MOSFET's lowest threshold from about {BUMP_HOT_C:.0f} °C; "
            f"(b) by hand, switching off makes {V_PER_A:.2f} V of spike for each ampere on the assumed {STRAY_NH:.0f} nH, on a {FET_VDS:.0f} V MOSFET. "
            f"That puts the ceiling at {ceiling_a(V_BENCH):.0f} A on {V_BENCH:.0f} V, {ceiling_a(E['battery_V']):.0f} A on {E['battery_V']} V and {ceiling_a(OV_HI):.0f} A at the over-voltage trip's highest, {OV_HI:.1f} V. "
            f"Keep the board cool and under these until the FPGA writes the registers")
B["hazards"] = table(["Hazard", "The number", "Source"], [
    ["The bus capacitors hold charge after the supply is off. Nothing on the board is drawn to discharge them: the only sure path is the voltage dividers",
     f"{joules(V_BENCH):.2f} J at {V_BENCH:.0f} V, {joules(E['battery_V']):.2f} J at {E['battery_V']} V, {joules(OV_HI):.2f} J at {OV_HI:.1f} V. Dividers: {kohm(R_BLEED)}; with {C_BUS * 1e3:.2f} mF the voltage falls to 37 % every {TAU:.0f} s. "
     f"To under {V_SAFE:.0f} V by the dividers alone: {wait_s(V_BENCH):.0f} s from {V_BENCH:.0f} V, {wait_s(E['battery_V']):.0f} s from {E['battery_V']} V, {wait_s(OV_HI):.0f} s from {OV_HI:.1f} V. "
     f"The supplies help only down to about {BK12_VIN_LEAST:.0f} V (about {T_TO_6:.1f} s from {V_BENCH:.0f} V at the bare board's heaviest load, longer in practice); from there it is {wait_s(BK12_VIN_LEAST):.0f} s more",
     f"`circuit.py`: {refs([p for c in BUS_CHAINS for p in c])}; the bulk and ceramic capacitors on VBUS. LM5164 p1 for the {BK12_VIN_LEAST:.0f} V." + L12_NOTE],
    ["A supply the wrong way round destroys the board. Nothing on it stops that",
     "no number: there is no part. The current runs through the twelve MOSFETs' own diodes and the surge diode, and the bulk capacitors see reverse voltage",
     "`circuit.py`, block 4, \"A BATTERY THE WRONG WAY ROUND DESTROYS THE BOARD\""],
    ["Connecting a live, stiff supply rings the bus above its parts' rating. A bench supply with a large output capacitor is such a source",
     f"{STIFF_V:.0f} V on the bus with half a metre of lead and a 2 mΩ source, against the {DRV_VM_MOST:.0f} V of the gate drivers and bulk capacitors; about {INRUSH_A:.0f} A even with the assumed battery. "
     f"Charge through {E['precharge_ohm']} Ω ±5% with verified voltage match and timeout per BATTERY.md",
     "lesson 12 on this board (`sim/12_power_on/DUAL.md`); `circuit.py` REQUIRED_OFF_BOARD"],
    ["Treat the supply as unable to receive charge. Calculate the worst case with both brake loads open. Require qualified external loads and cutoffs before rotation.",
     f"from {V_BENCH:.0f} V the capacitors take {E_TO_TRIP:.2f} J before the over-voltage trip's lowest level, {OV_LO:.1f} V. A rotor of 1e-4 kg m² (lesson 14's assumption) holds that much at {RPM_SAFE:,} rpm; "
     f"the same motor can reach about {round(RPM_BENCH_TOP, -2):,.0f} rpm on {V_BENCH:.0f} V. The trip then switches the bridge off at {OV_LO:.1f} to {OV_HI:.1f} V and the bus STAYS there (see the first row). "
     f"With a bridge off, a motor turned fast enough charges the bus by itself: the FPGA must keep the motor's own voltage, wire to wire, under {BEMF_MOST:.0f} V",
     "lessons 04 and 13 on this board; lesson 15 (top speed, scaled by the voltage); `circuit.py` FPGA_MUST and its over-voltage divider"],
    ["No board fuse. A battery requires the qualified harness",
     f"Use current limiting on the bench. The candidate external {E['fuse_part']} is rated {E['fuse_A']:.0f} A. Require verified clearing for prospective faults up to {BATT_FUSE:.0f} A.",
     "BATTERY.md, Mersen battery fuse data p2, lesson 24"],
    ["Gate drivers at their reset settings", drv_line, "lessons 02 and 08 on this board (`DUAL.md` in each); IPB027N10N5 p4"],
    ["The bulk capacitors' ripple rating", f"checked for about {HELD_CAPS:.0f} A held in both motors at once, not the {IMAX_RESET:.0f} A the FPGA allows after reset", "`circuit.py` FPGA_MUST (lesson 09 on this board)"],
    ["The module can be plugged in turned half a turn", "5 V lands on other pins. Nothing electrical stops it", "`circuit.py`, block 2, NOT COVERED (a); OPEN"],
    ["The power-up state of the two trip latches is not defined", "TRIP may read high or low until the FPGA has clocked TRIP_RESET once", f"`circuit.py`: {ref(LATCH[1])}, {ref(LATCH[2])} have no power-on reset drawn. No reference: read from the circuit, not from a lesson"],
    ["The oscilloscope's ground clip is earth", f"clip it to the board's ground only. On a phase node it shorts up to {OV_HI:.1f} V through the scope; on the cable side it joins the two sides the isolator keeps apart", "`circuit.py`, block 7 (the isolator)"],
])

# ---- equipment
B["equipment"] = table(["What", "It must do", "Why (the design's figure)"], [
    ["Bench supply 1, floating, with an adjustable current limit and an output switch", f"{V_BENCH:.0f} V at {I_LIMIT_6 / 1e3:.1f} A for stages 2 to 7; a limit that can be set to {I_LIMIT_2:.0f} mA", "the settings table"],
    ["Bench supply 2, floating", f"5 V at {I_LIMIT_FAR:.0f} mA for the cable side; in stage 6, {round_up(TEST_HI, 1):.0f} A at a volt or two for the static trip test", f"the cable side is powered from the cable (`circuit.py`, block 7); the scaled trip is at {TEST_LO:.1f} to {TEST_HI:.1f} A"],
    ["Multimeter", f"volts to 3 digits after the point on the 3.3 V rail; ohms up to {kohm(DRV_GATE_HOLD)}", f"the 3.3 V rail's band is {V33_LO:.3f} to {V33_HI:.3f} V"],
    ["Oscilloscope, two channels, two ×10 probes", f"edges of {EDGE_NS:.1f} ns and a gap of {T_DEAD * 1e9:.0f} ns; probes rated over {FET_VDS:.0f} V", "lesson 02 on this board (the edge as the board is); `dual_top.v` (the dead time)"],
    ["Current probe or clamp, DC", f"{round_up(TEST_HI, 1):.0f} A for stage 6; {E['fuse_A']:.0f} A for stage 8", "the trip levels"],
    ["CAN FD adapter that Linux shows as a network device, with the cable's 5 V and stop wire brought out", f"identifier 0x{CAN_ID:03X} (motor 1) and 0x{CAN_ID + 16:03X} (motor 2)", "`dual_top.v` (CAN_ID, a placeholder); `host/motorctl` (python-can, untested on hardware)"],
    ["A programmer for the module's four programming pins", "NOT CHOSEN" if not LOADER_CHOSEN else "see fpga/dual/README.md", "`fpga/dual/README.md`, \"Loading\""],
    [f"Two resistors of {R_TEST / 1e3:g} kΩ, 1 %", f"soldered across {ref(OC_PARTS[1][1])} and {ref(OC_PARTS[2][1])} for stage 6", f"brings the hardware trip from {TRIP_NOM:.1f} A to {TEST_NOM:.1f} A"],
    ["A discharge resistor on insulated leads", f"about 100 Ω: the bus then falls to 37 % every {100 * C_BUS:.2f} s", f"takes {joules(OV_HI):.2f} J at the very most. Its power rating: no reference, a bench tool"],
    ["The motor, free to turn, and a way to clamp its rotor", "for stages 6 to 8", "lessons 15 and 16"],
    ["For stage 8 only, qualified pack harness and two brake assemblies", f"External {E['fuse_A']} A battery fuse, {E['precharge_ohm']} Ω ±5% monitored precharge, independent pack isolation and welded switch detection", "BATTERY.md and BRAKING.md. No pack test before qualification"],
])

# ---- stage 1: resistances with no power
def rr(a, b):
    r = r_between(a, b)
    return "no path (over the meter's range)" if r >= OPEN else kohm(r) if r >= 1000 else f"{r:.0f} Ω"


def floor_ohm(v, ma):
    return f"{v / ma * 1e3:.1f} Ω"


ph = [f"M{n}_MOT_{p}" for n in CH for p in circuit.PHASES]
r_ph_gnd, r_ph_bus = {round(r_between(x, "GND")) for x in ph}, {round(r_between(x, "VBUS")) for x in ph}
report(len(r_ph_gnd)==len(r_ph_bus)==2 and all(
    abs(r_between("M1_MOT_"+q,d)-r_between("M2_MOT_"+q,d))<1
    for q in "ABC" for d in ("GND","VBUS")), "two matching sets of A bias and B/C phase dividers")
def rest_levels(dest):
    return f"A {rr('M1_MOT_A',dest)}, B and C {rr('M1_MOT_B',dest)}"
term = find("end-of-bus resistor")
r_stop_diode = 1 / (1 / value_of(STOP_PD["value"]) + 1 / (value_of(STOP_SER["value"]) + 1/(1/local_stop+1/value_of(BLEED_F["value"]))))
en_r = value_of(r_on("M1_EN", "GND")["value"])
B["stage1"] = table(["#", "Between", "Expect (resistors only)", "A fault looks like", "What it proves"], [
    ["1.1", "battery + and − terminals, harness removed", f"climbs for some seconds, then {rr('VBUS', 'GND')} or less", "stays near 0 Ω", "no short on the bus. Inspect the external fuse separately"],
    ["1.2", "12 V rail and ground", f"{rr('+12V', 'GND')} or less", f"under {floor_ohm(V12, circuit.BY_HAND['+12V'])}, which is the rail's heaviest load seen as a resistor", "no short on the 12 V rail"],
    ["1.3", "5 V rail and ground", f"{rr('+5V', 'GND')} or less", f"under {floor_ohm(V5, circuit.BY_HAND['+5V'])}", "no short on the 5 V rail"],
    ["1.4", "3.3 V rail and ground", f"{rr('+3V3', 'GND')} or less", f"under {floor_ohm(V33, circuit.BY_HAND['+3V3'])}", "no short on the 3.3 V rail"],
    ["1.5", "3.3 V rail and 5 V rail; 5 V and 12 V; 12 V and the bus", "each well over the two rails' own readings added", "near 0 Ω", "no rail bridged to its neighbour"],
    ["1.6", "each of the six motor pads and ground", rest_levels("GND"), "near 0 Ω: a low-side MOSFET shorted", "the phase dividers; no shorted low-side MOSFET"],
    ["1.7", "each of the six motor pads and the bus", f"{rest_levels('VBUS')}, red lead on the bus. The other way round the MOSFET's own diode conducts", "near 0 Ω both ways: a high-side MOSFET shorted", "no shorted high-side MOSFET"],
    ["1.8", "each of the twelve bridge gates to its own source", f"about {kohm(1/(1/DRV_GATE_HOLD + 1/100e3))} if the driver presents its sleep resistance. A 100 kΩ local resistor parallels the driver's nominal {kohm(DRV_GATE_HOLD)} (DRV8353 pp14, 36). Unpowered silicon can differ", "near zero or open. At 100 kΩ check the driver path. At 150 kΩ check the resistor", "compare all six legs and inspect local connections, sim/26"],
    ["1.9", f"each of the {len(PULLED)} lines the module drives, and ground", f"{kohm(PD)}", "open, or near 0 Ω", "the pull-downs that keep the bridges off while the FPGA loads"],
    ["1.10", f"ENABLE of each driver ({ref(r_on('M1_EN', 'GND'))}, {ref(r_on('M2_EN', 'GND'))}) and ground", f"{kohm(1 / (1 / en_r + 1 / DRV_EN_PULLDOWN))}: the {kohm(en_r)} drawn beside the driver's own {DRV_EN_PULLDOWN / 1e3:.0f} kΩ (DRV8353 p12)", "open", "the drivers stay asleep by default"],
    ["1.11", "the board's ground and the cable side's ground (CAN connector pin 2)", rr("GND", "GND_F"), "any reading", "the isolation gap is not bridged"],
    ["1.12", "CAN connector pins 5 and 2 (cable's 5 V and ground)", f"{rr('+5V_F', 'GND_F')}, the bleed resistor {ref(BLEED_F)}", "near 0 Ω", "no short on the cable side"],
    ["1.13", "CAN connector pins 3 and 4 (CANH, CANL)", f"no path with the jumper off; {value_of(term['value']):.0f} Ω with it on", "", f"the end-of-bus resistor {ref(term)}"],
    ["1.14", "CAN connector pins 1 and 2 (stop wire and cable ground)", f"{rr('RUN_F_IN', 'GND_F')}; down to {kohm(r_stop_diode)} if the meter turns the clamp diode on", "open: a board that would run with the stop wire broken", f"{ref(STOP_PD)}, which stops the board when the stop wire is open"],
    ["1.15", "both drivers, CIN positive to +12 V and to CVCC positive", "continuity to +12 V. No short to CVCC or VBUS", "bridge between 43 and 44, or open VIN", "buck disabled, VIN separated from VCC and battery"],
    ["1.16", "both switched brake returns to GND with resistors removed", "no hard short, compare both polarities on both branches", "short in both directions", "a welded switch could leave nearly 3 kW in one resistor. Inspect gate pull-down and diode polarity separately"],
    ["1.17", "each disconnected external brake assembly, four-wire meter including its leads", "0.855 to 0.945 Ω over the entire operating temperature range", "out of range or case insulation fault", "resistance only. Confirm inductance, temperature cutout, pulse energy and pack disconnect separately per BRAKING.md"],
])

# ---- stage 2: first power, no module
ru, rl = value_of(r_on("+3V3", "M1_TEMP_FET")["value"]), value_of(find(lib="Device:Thermistor_NTC", group="sense1")["value"])
B["stage2"] = table(["#", "Measure", "Expect", "Band", "Source"], [
    ["2.1", "supply current once the rails are up", f"about {I_BARE:.0f} mA or less", f"over {2 * I_BARE:.0f} mA: switch off. That is twice the sum: the sum takes {EFF * 100:.0f} % for each regulator, which is an allowance, and a lightly loaded regulator does worse. Near 0 mA: no rail is running", f"`circuit.py` LOADS without the module's rows, each a datasheet's most, through three regulators; the dividers; the 12 V regulator's own {BK12_ACTIVE_MA} mA (LM5164 p5); the drivers asleep ({DRV_SLEEP_UA[1]:.0f} µA each, DRV8353 p12)"],
    ["2.2", "12 V rail", f"{V12:.2f} V", f"{V12_LO:.2f} to {V12_HI:.2f} V", f"{ref(r12u)} over {ref(r12l)} on {BK12_REF[0]} to {BK12_REF[2]} V (LM5164 p5); lesson 17's {V12:.2f} V"],
    ["2.3", "5 V rail", f"{V5:.3f} V", f"{V5_LO:.2f} to {V5_HI:.2f} V", f"{ref(r5u)} over {ref(r5l)} on {BK5_REF[0]} to {BK5_REF[2]} V (TPS62933 p6)"],
    ["2.4", "3.3 V rail", f"{V33:.3f} V", f"{V33_LO:.3f} to {V33_HI:.3f} V", f"{ref(r33u)} over {ref(r33l)} on {BK3_REF[0]} to {BK3_REF[2]} V (TLV62569 p4)"],
    ["2.5", "ripple on the 12 V rail (scope, AC coupling)", f"under {RIPPLE12:.0f} mV", "", "lesson 17"],
    ["2.6", "ripple on the 3.3 V rail", f"about {RIPPLE33:.0f} mV, in bursts", f"the lesson's model gives {RIPPLE33_MODEL:.0f} mV; TI's own picture, scaled, {RIPPLE33:.0f} mV", "lesson 17, \"Things to know\""],
    ["2.7", "start order (scope: bus, 12 V, 5 V, 3.3 V)", f"12 V first; the 5 V regulator starts when the 12 V rail passes {V5_START} V; the 3.3 V when the 5 V rail passes {V33_START} V, and it is up before the 5 V rail. Nothing starts twice", f"with a bus that rises in a fraction of a millisecond: 12 V up in {T12_UP} ms, 5 V in {T5_UP} ms. Behind a current limit the bus rises far slower and the times stretch; the order must not change", "lesson 17, which does not cover a slowly rising bus"],
    ["2.8", f"bus reading at the converters ({ref(r_on('M1_VBUS_SENSE', 'GND'))}, {ref(r_on('M2_VBUS_SENSE', 'GND'))})", f"{V_BENCH * K_BUS:.3f} V", f"the bus × {K_BUS:.5f}, within {2 * (1 - K_BUS) * R_TOL_ASSUMED * 100:.1f} %", "the bus divider; 1 % resistors assumed"],
    ["2.9", f"trip thresholds ({ref(OC_PARTS[1][0])}/{ref(OC_PARTS[1][1])}/{ref(OC_PARTS[1][2])} and {ref(OC_PARTS[2][0])}/{ref(OC_PARTS[2][1])}/{ref(OC_PARTS[2][2])})", f"{hi_s * V33:.3f} V and {lo_s * V33:.3f} V", f"{hi_s:.4f} and {lo_s:.4f} of the measured 3.3 V rail, within {(band(lambda s: oc_ratios(1, (), s)[0], OC_PARTS[1])[2] / hi_s - 1) * 100:.1f} % and {(band(lambda s: oc_ratios(1, (), s)[1], OC_PARTS[1])[2] / lo_s - 1) * 100:.1f} %", f"which is ±{TRIP_NOM:.1f} A ({TRIP_LO:.1f} to {TRIP_HI:.1f} A over every tolerance: the rail, the resistors, the shunt, the amplifier, the comparator). From your own readings: (upper − lower) / 2 × {A_PER_V:.0f} A for each volt"],
    ["2.10", "the six current amplifiers' outputs, no current", f"{V33 / 2:.3f} V", f"half the measured rail, within {(INA_MID_ERR * V33 / 2 + INA_OFFSET_V * INA_GAIN) * 1e3:.1f} mV", "INA240 p5: reference divider accuracy and offset"],
    ["2.11", f"over-voltage reference ({OV_REFNET.replace('M1_', '')}) on each channel", f"{solve({'+3V3': V33, 'GND': 0.0})[0][OV_REFNET]:.3f} V", f"which trips at {OV_NOM:.1f} V on the bus ({OV_LO:.1f} to {OV_HI:.1f} V)", "the over-voltage divider and reference in `circuit.py`"],
    ["2.12", "MOSFET temperature reading (TEMP_FET)", f"{V33 * rl / (ru + rl):.2f} V at 25 °C", "lower when warm. No band: `circuit.py` names no thermistor part, so its curve is not known", f"{ref(r_on('+3V3', 'M1_TEMP_FET'))} with the thermistor"],
    ["2.13", "each driver's DVDD and VGLS pins", "about 0 V", "the driver is asleep: both supplies are off", "DRV8353 p53, sleep mode"],
    ["2.14", "six motor pads, motors disconnected", "A biased above ground on both bridges, B and C near ground", "A near ground or any pad near the bus. Investigate before enable.", "Measure each unpowered bridge first. Verify all three readings again with each stationary motor attached and gate drives disabled. See simulation 30."],
    ["2.15", "driver VIN at both CIN capacitors", f"{V12:.2f} V", f"{V12_LO:.2f} to {V12_HI:.2f} V, stop if unloaded +12 V droops or overheats", "DRV8353 pp8–11 and 21, pin 43, RT/SD grounded"],
    ["2.16", "both brake gate to source voltages, current limited bench input", "near 0 V at the low bench voltage", "stop on either high gate or unexpected heating", "test clamp switching separately with isolated low-energy injection before fitting loads"],
])

# ---- stage 3: logic states with a meter, no module
B["stage3"] = table(["#", "Cable side", "Stop wire (pin 1)", "STOP_ISO", "FAR_LOST", "RUN", "SYS_OK"], [
    ["3.1", "no power", "any", "high", "high", "low", "low"],
    ["3.2", "5 V", "open", "high", "low", "low", "low"],
    ["3.3", "5 V", "to cable ground", "high", "low", "low", "low"],
    ["3.4", "5 V", "to the cable's 5 V", "low", "low", "**high**", "low (the watchdog is not fed without the module)"],
])
B["stage3b"] = table(["#", "Measure (no module, cable side unpowered unless said)", "Expect", "Source"], [
    ["3.5", f"current from the 5 V cable-side supply", f"about {I_FAR_TYP:.0f} mA; at most {I_FAR_MOST:.1f} mA", f"ISO7763 p14 ({ISO_FAR_MA[0]} typical, {ISO_FAR_MA[1]} mA at most), TCAN1044A p5 ({CAN_REC_MA[0]}, {CAN_REC_MA[1]} mA), the bleed resistor {ref(BLEED_F)}, the surge diode's leakage and the stop wire's pull-down"],
    ["3.6", "the stop wire's level that reads \"run\"", f"at least 98% of local cable supply at pin 1. Inverter threshold up to {G14_HIGH} V", "`circuit.py`, block 7 (SN74LVC1G14 p7)"],
    ["3.7", "the stop wire's level that reads \"stop\"", f"open or ground pin 1. Check below {G14_LOW} V at inverter. Model RUN low {STOP_US} µs after the wire is driven low", "the same; lesson 18"],
    ["3.8", "the watchdog's output WDT_OK, and SYS_OK", "low, always, without the module", f"{ref(WDT)}: no kick arrives (WDT_KICK is pulled down); its outputs reset at power-up (SN74LVC1G123 p1)"],
    ["3.9", "ENABLE of each gate driver", "low in every row above", "ENABLE needs the FPGA's request as well"],
    ["3.10", f"the {len(PULLED)} pulled-down lines; the four chip selects", "0 V; the 3.3 V rail", "the pull resistors"],
    ["3.10a","With power switching disabled, check both trip channels at the measured board supply", "Allow initial trip during the voltage ramp. Follow TRIP.md for the disarmed test and both readbacks.", "Any missing response, failed reset or diagnostic outside its band blocks motor tests", "simulation 29 and TRIP.md. Measure actual thresholds before qualifying the assembly"],
    ["3.11", "TRIP and TRIP_OK of each channel", "one high and one low; which is not defined", f"{ref(LATCH[1])}, {ref(LATCH[2])}: see the hazards table"],
    ["3.12", "encoder outputs to the module (A, B, Z of each port), nothing plugged in", "high", "lesson 19: an absent encoder reads high, high, high"],
    ["3.13", "encoder connector, nothing plugged in: pin 1 and pin 10", "pin 1: the 5 V rail. Pin 9 ground. Pin 10: the 3.3 V rail", f"pin 1 through the supply switch and {ref(r_on('M1_ENC_SW', 'M1_+5V_ENC'))}; pin 9 is the motor thermistor's pull-up {ref(r_on('+3V3', 'M1_TEMP_MOTOR_IN'))} with no thermistor"],
])

# ---- stage 4: the module, loading
jt = JTAG["nets"]
B["stage4pins"] = table(["Pins", "While the FPGA loads (and with the module blank)", f"After loading, until the clock generator has locked ({LOCK_MS} ms and its lock time)", "Running"], [
    [f"the {len(PULLED)} lines the board pulls down: six INH, six INL, two FPGA_EN, two TRIP_RESET, WDT_KICK", f"inputs with a weak pull-up. Each line sits at {LOAD_V_MED:.2f} V (the pull-up the manual says applies) and no higher than {LOAD_V_STRONG:.2f} V (the strongest in the data sheet); a gate reads low up to {circuit.LOGIC_LOW_AT_MOST} V", "driven low", f"PWM on INH/INL only after a run command; WDT_KICK a {F_PWM / 1e3:.0f} kHz square wave"],
    ["SCLK, MOSI of each channel", "pulled up weakly; nothing listens (chip selects high)", "driven low", "the converters' link"],
    ["CS_ADC, CS_DRV of each channel", "high: the board's pull-ups and the FPGA's agree", "not driven: the pull-ups hold them high", "CS_ADC pulses; CS_DRV " + ("pulses after each enable" if DRV_WRITTEN else "stays high (nothing is written to the drivers)")],
    ["CAN_TX", "open: the isolator reads it as high, \"bus left alone\"", "not driven: the same", "CAN frames"],
    [f"DONE (at its pull-up, {ref(r_on('MOD_3V3', 'MOD_DONE'))})", "low", "high (Gowin UG987, pin table: high once the FPGA is configured)", "high"],
    ["RUN, SYS_OK, ENABLE", "SYS_OK low: no kicks, so the watchdog's output is low", "low", f"With RAIL_OK high and kicks present, SYS_OK follows RUN. ENABLE requires a run command"],
])
B["stage4"] = table(["#", "Measure", "Expect", "Source"], [
    ["4.0", "the file to load", f"Run `python3 fpga/dual/build.py`, check the resulting file and hash. The earlier build in the README was {FS_BYTES:,.0f} bytes. Size changes with RTL and routing.", "`fpga/dual/README.md`"],
    ["4.0b", f"the programming header {ref(JTAG)}", ", ".join(f"pin {k}: {jt[k].replace('JTAG_', '')}" for k in sorted(jt)), "`circuit.py`: the order is the board's own choice. MOD_3V3 is the module's own 3.3 V output, for the programmer to sense: never join it to the board's 3.3 V rail"],
    ["4.1", "supply current, module fitted and loaded, nothing running", f"about {I_MOD:.0f} mA or less", "`circuit.py` LOADS with the module's ALLOWANCES. This is the figure the design is least sure of: write down what you read"],
    ["4.2", "the rise in supply current from stage 2", f"about {I_MOD - I_BARE:.0f} mA or less. Roughly, the module's own current at 5 V is the rise × {V_BENCH:.0f} V × {EFF ** 2:.2f} / {V5:.0f} V", f"allowance {I5_MODULE:.0f} mA at 5 V; lesson 17's answer changes above about {MODULE_A_LIMIT} A"],
    ["4.3", "a pulled-down line during loading (scope on an INL line, trigger on the 5 V rail)", f"never above {circuit.LOGIC_LOW_AT_MOST} V; about {LOAD_V_MED:.2f} V", "lesson 20; `board/dual/check.py`, part 10"],
    ["4.4", "WDT_KICK once the design runs", f"{F_PWM / 1e3:.0f} kHz square wave, 0 to 3.3 V: a meter reads about {V33 / 2:.2f} V", "`dual_top.v`: one edge for each channel's finished current sum"],
    ["4.5", "WDT_OK", f"high while the kicks arrive; low {WDT_MS[0]} to {WDT_MS[1]} ms after they stop (lesson 14 simulated {l14_wdt} ms)", f"{ref(WDT)}, SN74LVC1G123 p7"],
    ["4.6", "SYS_OK with the stop wire high, then low", "high, then low", "stage 3's table, now with the watchdog fed"],
    ["4.7", "`python3 -m motorctl --channel 1 status` (from `host/`), and channel 2", "converters ready: yes; multiplier bad: no; gate driver ok: yes; tripped: no after a `clear`; state OFF", "`host/motorctl/registers.py`, the status word (bits 8, 10, 5, 7)"],
    ["4.8", "bus voltage as the FPGA reads it (register 28)", f"code {REG.volts_to_vbus_code(V_BENCH)} at {V_BENCH:.0f} V; one code is {REG.VBUS_PER_CODE * 1e3:.1f} mV", "`registers.py`, VBUS_PER_CODE"],
])

# ---- stage 5: gate drive, no motor
B["stage5"] = table(["#", "Probe", "Expect", "Band", "Source"], [
    ["5.1", f"ENABLE of the driver, after `run`", "high", f"PWM starts {WAKE / F_PWM * 1e3:.1f} ms later ({WAKE} PWM periods; the driver needs {DRV_WAKE_MS:.0f} ms)", "`channel_core.v` WAKE; DRV8353 p12"],
    ["5.2", "DVDD", f"{DRV_DVDD[1]:.0f} V", f"{DRV_DVDD[0]} to {DRV_DVDD[2]} V", "DRV8353 p12"],
    ["5.3", "VGLS", f"{DRV_VGLS[1]} V", f"{DRV_VGLS[0]:.0f} to {DRV_VGLS[2]:.0f} V", "DRV8353 p12, VM at 15 V or more"],
    ["5.4", "INH and INL of one phase at their pull-down resistors (two probes)", f"{F_PWM / 1e3:.0f} kHz, each high about half the time, never both high", f"period {1 / F_PWM * 1e6:.0f} µs", "`dual_top.v`: HALF"],
    ["5.5", "the gap between INL falling and INH rising, and the other way", f"{T_DEAD * 1e9:.0f} ns", f"{DEAD} clocks of {1 / CLK * 1e9:.1f} ns; allow one clock either way for the two pins' own delays (an allowance)", "`dual_top.v`: DEAD"],
    ["5.6", "low-side gate (the MOSFET's gate lead) against ground", f"0 V and {DRV_VGSL[1]:.0f} V", f"{DRV_VGSL[0]} to {DRV_VGSL[2]} V; never over {FET_VGS:.0f} V", "DRV8353 p13; IPB027N10N5 p3"],
    ["5.7", "high-side gate minus the motor pad (two probes, both clips on ground, the scope subtracting)", f"0 V and {DRV_VGSH[1]} V", f"{DRV_VGSH[0]:.0f} to {DRV_VGSH[2]:.0f} V", "DRV8353 p13"],
    ["5.8", "the two gates of one pair: time with both under the threshold", f"about {GAP_SIM:.0f} ns", f"from {GAP_SIM:.0f} ns (lesson 08's simulation, {GAP_HAND:.0f} ns by hand) to {T_DEAD * 1e9 + DRV_DEAD_RESET:.0f} ns if the driver's own {DRV_DEAD_RESET:.0f} ns adds, which its datasheet does not settle. Never both above {FET_VTH[0]} V", "lesson 08 on this board, finding 5; IPB027N10N5 p4"],
    ["5.9", "the motor pad", f"a square wave, 0 V to the bus, {F_PWM / 1e3:.0f} kHz", "", ""],
    ["5.10", "the rise in supply current when both channels run with no motor", f"about {I_PWM_RISE:.0f} mA or less", "several times that, or the supply in its limit: both MOSFETs of a pair are on together. Stop", f"two drivers awake ({DRV_AWAKE_MA[1]:.0f} mA each at most, DRV8353 p12), their gate charge ({QG_MA} mA each, lesson 02) and six phase nodes of {C_NODE_NF} nF charged {F_PWM / 1e3:.0f},000 times a second ({P_COSS:.2f} W)"],
    ["5.11", "nFAULT of each driver", "high", "", "a low means the driver reports a fault: read status"],
])

# ---- stage 6: the hardware trip, scaled
B["stage6"] = table(["#", "Step", "Expect", "Band", "Source"], [
    ["6.1", f"fit {R_TEST / 1e3:g} kΩ across {ref(OC_PARTS[1][1])} (motor 1) and {ref(OC_PARTS[2][1])} (motor 2); power up; measure the two thresholds", f"{oc_ratios(1, test_extra(1, R_TEST))[0] * V33:.3f} V and {oc_ratios(1, test_extra(1, R_TEST))[1] * V33:.3f} V", f"the trip is now at ±{TEST_NOM:.1f} A ({TEST_LO:.1f} to {TEST_HI:.1f} A: the band is wide because the two thresholds are now close together). From your own readings: (upper − lower) / 2 × {A_PER_V:.0f} A for each volt", "the solver and the hand sum in this script"],
    ["6.2", f"static test, negative side: supply 2 with + on a motor pad and − on the bus, current raised slowly from 0", f"TRIP goes high between {TEST_LO:.1f} and {TEST_HI:.1f} A and STAYS high when the current is taken away", f"up to {DIODE_W:.0f} W in the MOSFET's diode while it flows: seconds, not minutes", f"current runs motor pad → shunt → high-side diode → bus; {FET_DIODE_V[1]} V at most (IPB027N10N5 p5)"],
    ["6.3", "static test, positive side: supply 2 with + on the board's ground and − on a motor pad", "the same, through the upper threshold", f"the motor pad sits up to {MOT_BELOW} V below ground, inside what the amplifier ({INA_CM[0]:.0f} V) allows", "INA240 p4; ADS7038 p4"],
    ["6.4", "`clear` from the host", "TRIP low again", "", "the latch is clocked by TRIP_RESET"],
    ["6.5", f"motor connected, rotor free: `torque {I_CAL} --seconds 1`", f"{I_CAL} A in the clamp and in register 10; the rotor swings to one place and holds", f"under half the scaled trip's lowest; reading within {(T_SHUNT + INA_GAIN_ERR + (V33 / 3.3 - 1)) * 100:.1f} % and one converter step", "shunt 1 %, INA240 p5, and the rail being 3.318 V where the FPGA's scale takes 3.3 V"],
    ["6.6", f"`torque {I_TEST_ASK:.0f} --seconds 1`: more than the scaled trip's highest", f"status: tripped. Every gate off about {T_TRIP_US} µs after the level is passed; the current peaks about {OVERSHOOT:.1f} A above it", f"{V_BENCH:.0f} V over two windings of {MOTOR_L:.0f} µH for {T_TRIP_US} µs; another motor: bus / (2 L) × {T_TRIP_US} µs", f"lesson 14 ({T_TRIP_US} µs); the trip's own filter is {TRIP_FILTER_US[1]:.1f} µs ({TRIP_NET}), fixed"],
    ["6.7", "the FPGA's own limits during 6.6", f"did NOT act: its over-current fault is at {SOFT_TRIP_A:.0f} A for {SOFT_TRIP_N} periods and register 32 at {IMAX_RESET:.0f} A", "so what stopped the bridge was the board", "`safety.v` I_TRIP, TRIP_N; `registers.py`"],
    ["6.8", "scope on a low-side MOSFET's drain (the motor pad) at the moment of 6.6, and at the edges in 6.5", f"overshoot above the bus: by hand {V_PER_A:.2f} V for each ampere, so about {V_PER_A * I_CAL:.0f} V at {I_CAL} A", f"WRITE IT DOWN. Volts per ampere × {TRIP_HI:.0f} A + {OV_HI:.1f} V must stay under {FET_VDS:.0f} V before stage 8", f"lessons 02 and 08: the {STRAY_NH:.0f} nH is assumed, this measures it"],
])

# ---- stage 7 and 8
B["stage7"] = table(["Figure", "Tolerance against the motor's data sheet", "Source"], [
    ["resistance (with the board's own)", f"{TOL16[0]:.0f} %", "lesson 16"], ["inductance", f"{TOL16[1]:.0f} %", "lesson 16: the weakest figure"],
    ["pole pairs, sensor direction", "exact", "lesson 16"], ["sensor offset", f"{TOL16[2]:.0f} electrical degrees", "lesson 16"],
    ["back-EMF constant", f"{TOL16[3]:.0f} %", "lesson 16"], ["current afterwards", f"{TOL16_I:.0f} %", "lesson 16"],
    ["time taken", f"about {IDENT_S} s", "lesson 16"],
    ["test current", f"{I_CAL} A while the test resistors are fitted (lesson 16 used {MOTOR_ITEST:.0f} A for its first motor)", "under half the scaled trip's lowest"],
]) + f"\n\n    cd host\n    python3 -m motorctl --interface socketcan --bus can0 --channel 1 identify --current {I_CAL} --save motor1.json"
B["stage8"] = table(["#", "Limit", "Figure", "Source"], [
    ["8.1", "hardware trip, test resistors removed, thresholds measured again", f"±{TRIP_NOM:.1f} A ({TRIP_LO:.1f} to {TRIP_HI:.1f} A)", "row 2.9"],
    ["8.2", "winding current (register 32)", f"{IMAX_RESET:.0f} A after reset; the most that held in simulation was {HELD_A:.0f} A with the rotor clamped", "lesson 15; `registers.py`"],
    ["8.3", "current until the gate drivers' registers are written", "no limit from this row" if DRV_WRITTEN else f"{ceiling_a(E['battery_V']):.0f} A on {E['battery_V']} V, by hand on an assumed {STRAY_NH:.0f} nH. Replace it with stage 6.8's measurement", "the hazards table"],
    ["8.4", "current held in both motors at once", f"about {HELD_CAPS:.0f} A", "`circuit.py` FPGA_MUST: the bulk capacitors' ripple rating"],
    ["8.5", "battery current, drawing (register 30)", f"combined under {E['bus_cont_A']:.0f} A sustained and {E['bus_peak_A']:.0f} A transient; one channel at 60 A at its corner takes {E['corner_one_A']:.0f} A, two take {E['corner_both_A']:.0f} A", "`circuit.py` ENTRY (lesson 15)"],
    ["8.6", "battery current, charging (register 31)", f"0 after reset, which is NO limit. Braking at 60 A from top speed returns up to {REGEN_A:.0f} A", "lesson 15; `registers.py`"],
    ["8.7", "over-voltage trip", f"{OV_NOM:.1f} V ({OV_LO:.1f} to {OV_HI:.1f} V). To test it the supply must reach {OV_HI:.1f} V; the bus is then left charged", "row 2.11"],
    ["8.8", "at a standstill", f"60 A in the motor takes under {STANDSTILL_A:.0f} A from the battery", "lesson 15"],
    ["8.9", "heat", f"60 A for as long as wanted only with the frame at {FRAME_C:.0f} °C; {HELD_A:.0f} A is a short-term figure with no time worked out", "lesson 15, quoting lesson 06"],
])

# ---- what blocks a stage today
blocked = []
if not LOADER_CHOSEN:
    blocked.append(["Stage 4", "no open-source tool has been chosen to load the FPGA, and no programmer", "`fpga/dual/README.md`, \"Loading. NOT DONE\". Ask the owner before installing one"])
if not DRV_WRITTEN:
    blocked.append(["Stage 8", f"the FPGA does not write the gate drivers' registers: no more than {ceiling_a(E['battery_V']):.0f} A on the battery, and a cool board", "lessons 02 and 08 on this board"])
if not SYS_OK_IN_FPGA:
    blocked.append(["Stages 5 to 8", "the FPGA does not look at SYS_OK: releasing the stop wire with a run command still standing restarts the bridge at full effort. Always `clear` before releasing a stop", f"`{AUDIT}`, finding 0; `circuit.py` FPGA_MUST"])
if not (ROOT / "host/README.md").exists():
    blocked.append(["Stages 4 to 8", "the host tool has never talked to a real adapter, and the README its help text points to is not written", "`host/motorctl/transport.py`: \"UNTESTED\""])
fixture = [p for p in PARTS if p["lib"]=="Connector:TestPoint"]
report(len(fixture)==38 and all(p["nets"]["1"] not in {"VBUS","GND_F"} for p in fixture),
       "38 fixture contacts, no direct bus or isolated return")
blocked.append(["All", "Verify fixture clearance and measurement loading before use", "See TEST-POINTS.md"])
B["blocked"] = table(["Stage", "What stands in the way today", "Source"], blocked)

# ================================================================== the document
UNIT = r"(?:mV|V|mA|µA|A|kΩ|mΩ|MΩ|Ω|ms|µs|ns|s|mJ|J|mW|W|kHz|MHz|Hz|%|°C|mF|µF|nF|pF|µH|nH|rpm|bytes)"
TOKEN = re.compile(rf"(?<![\w.,/])(\d[\d,]*(?:\.\d+)?)\s?({UNIT})(?![\w/])")
BLOCK = re.compile(r"<!-- BEGIN (\w+) -->\n(.*?)\n?<!-- END \1 -->", re.S)


def tokens(text):
    return {(m.group(1).replace(",", ""), m.group(2)) for m in TOKEN.finditer(text)}


def judge(doc, blocks):
    """-> list of complaints about a document's text, given the tables it should hold."""
    bad = []
    found = dict(BLOCK.findall(doc))
    for name, want in blocks.items():
        if name not in found:
            bad.append(f"the table '{name}' is missing")
        elif found[name] != want:
            a, b = found[name].splitlines(), want.splitlines()
            line = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            bad.append(f"the table '{name}' differs from the design at its line {line + 1}:\n        file:   {(a[line] if line < len(a) else '(nothing)')[:160]}\n        design: {(b[line] if line < len(b) else '(nothing)')[:160]}")
    for name in found:
        if name not in blocks:
            bad.append(f"the file has a table '{name}' this script does not make")
    allowed = set().union(*(tokens(t) for t in blocks.values()))
    prose = BLOCK.sub("", doc)
    for tok in sorted(tokens(prose) - allowed):
        bad.append(f"the prose says '{tok[0]} {tok[1]}', which is in none of the tables")
    return bad


def rewrite(doc, blocks):
    return BLOCK.sub(lambda m: f"<!-- BEGIN {m.group(1)} -->\n{blocks.get(m.group(1), m.group(2))}\n<!-- END {m.group(1)} -->", doc)


print("== BRINGUP.md against these figures")
if not DOC.exists():
    report(False, f"{DOC} does not exist")
    sys.exit(1)
doc = DOC.read_text()
if "--write" in sys.argv:
    new = rewrite(doc, B)
    DOC.write_text(new)
    print(f"      wrote {sum(1 for n in B if n in dict(BLOCK.findall(doc)))} of {len(B)} tables into {DOC.name}" + ("" if new != doc else " (nothing changed)"))
    doc = new
problems = judge(doc, B)
report(not problems, f"BRINGUP.md holds the {len(B)} tables as the design gives them, and its prose has no figure of its own"
       + ("" if not problems else ":\n      " + "\n      ".join(problems) + "\n      (python3 board/dual/bringup_check.py --write puts the tables right; a figure in the prose is yours to correct)"))

# ---- planted faults: the check must be able to fail
good = rewrite(doc, B)
some = f"{V33:.3f} V"
planted = [("a table figure changed by hand", good.replace(some, "3.300 V", 1)),
           ("a figure in the prose that no table has", good + "\nWait 17 s and touch nothing.\n"),
           ("a table deleted", BLOCK.sub("", good, count=1))]
base = len(judge(good, B))
caught = [len(judge(text, B)) > base for _, text in planted]
report(some in good and all(caught),
       "planted faults are caught: " + "; ".join(f"{what}: {'caught' if c else 'MISSED'}" for (what, _), c in zip(planted, caught)))

print("== true statements that are NOT passes")
for row in blocked:
    print(f"OPEN  {row[0]}: {row[1]}")
for line in circuit.OPEN:
    print(f"OPEN  circuit.py: {line}")
print("ALL PASS" if ok else "SOMETHING FAILED")
sys.exit(0 if ok else 1)
