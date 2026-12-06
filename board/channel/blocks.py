#!/usr/bin/env python3
"""The full-feature blocks' sums (2026-11-29): are the levels, thresholds, currents and times right?

Each line works a figure out from the parts in circuit.py alone, beside a hand calculation typed here, and fails if
the two differ or a limit from a datasheet is passed. Five blocks (../decisions.md, 33):

  1. THE BATTERY ENTRY: the fuse, the reverse-battery MOSFET's gate, what the board draws when "off", the gentle start,
     the switch controller's two trips and its current monitor, the power button's levels.
  2. THE SUPPLIES: each regulator's output from its divider, the 12 V regulator's timing and inductor current, the
     order of the FPGA's rails, the sensor supply's current limit, and the loads against each regulator.
  3. THE BRAKE RESISTOR'S SWITCH: the bus voltages at which the comparator turns it on and off.
  4. THE HARDWARE OVERCURRENT TRIP: its thresholds in amps, and the pull-up on the joined comparator outputs.
  5. THE SENSOR INPUTS: an encoder receiver's bias, the Hall, limit and force inputs' filters.
  6. THE FPGA'S BANKS: every ball another chip drives is on a bank that may be driven while the core is not yet up.

These are sums from datasheet figures, not simulations. Where each figure was read is beside it (PDF pages; the
documents are in ../datasheet-log.md, "The full-feature blocks"). Run with no argument it checks circuit.py beside it.

Not covered: anything switching (the regulators' loops, the comparator's speed against a real fault, the gentle start
as the MOSFET heats); the supply currents marked "allowance", which are this project's guesses with no datasheet behind
them (the FPGA's working current needs Lattice's closed power calculator); a real battery's short-circuit current.
"""
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve().parent if len(sys.argv) > 1 else pathlib.Path(__file__).parent))
import circuit  # noqa: E402

PARTS = [dict(ref=ref, lib=lib_id, value=value, nets=nets, note=note) for _, ref, lib_id, value, _, nets, _, note in circuit.PARTS]
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def value_of(text):
    """'4.7k' -> 4700, '100n' -> 1e-7, '2.2u 100V' -> 2.2e-6, '0.5m' -> 5e-4."""
    m = re.match(r"([\d.]+)\s*([pnumkM]?)", text)
    return float(m.group(1)) * {"": 1, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "M": 1e6}[m.group(2)]


def part(note):
    found = [p for p in PARTS if p["note"] == note]
    if len(found) != 1:
        raise SystemExit(f"  FAIL  {len(found)} parts with the note {note!r} in circuit.py (1 expected)")
    return found[0]


def v(note):
    return value_of(part(note)["value"])


def between(note, a, b):
    """True if the part with this note joins nets a and b (either way round)."""
    return set(part(note)["nets"].values()) == {a, b}


def parallel(*rs):
    return 1 / sum(1 / r for r in rs)


# ================================================================ 1. the battery entry
print("1. The battery entry")
FUSE_DERATE = 0.75          # Littelfuse 456SDE p2 note 1: "the standard derating of 25% for continuous operation"
FUSE_HOT = -0.045           # p2 re-rating curve at 60 C, read by eye
FUSE_CURVE_STARTS = 67.0    # A: where the 50 A part's opening curve begins at the top of the chart (p2, read by eye)
fuse = part("battery fuse")
rating = float(re.search(r"(\d+)A", fuse["value"]).group(1))
allowed = rating * FUSE_DERATE * (1 + FUSE_HOT)
hand = 50 * 0.75 * 0.955
report(abs(allowed - hand) < 0.01 and allowed >= 30 and FUSE_CURVE_STARTS > 60 and rating == 50,
       f"fuse: by hand 50 A x 0.75 x 0.955 = {hand:.1f} A all day at 60 C; from the part ({fuse['value']}) {allowed:.1f} A, against the 30 A asked for; "
       f"60 A is under the {FUSE_CURVE_STARTS:.0f} A where its opening curve starts, so a few seconds of it do not open it")

VGS_MAX, VGS_SPEC = 20.0, 6.0   # IPB027N10N5 (the reverse MOSFET since 2026-11-30): +-20 V (Rev. 2.4 p3); RDS(on) is specified at 6 V and 10 V (p4)
up, down = v("reverse MOSFET gate, upper"), v("reverse MOSFET gate, lower")
ratio = down / (up + down)
hand = (36 * 330 / 1330, 75 * 330 / 1330)
report(abs(36 * ratio - hand[0]) < 0.01 and abs(75 * ratio - hand[1]) < 0.01 and 36 * ratio >= VGS_SPEC and 75 * ratio < VGS_MAX,
       f"reverse-battery MOSFET's gate: by hand 36 V x 330 / 1330 = {hand[0]:.1f} V to 75 V x 330 / 1330 = {hand[1]:.1f} V; from the parts {36 * ratio:.1f} to "
       f"{75 * ratio:.1f} V: at least the {VGS_SPEC:.0f} V its on-resistance is given at, under its {VGS_MAX:.0f} V limit")

SHDN_MAX = 5.36e-6           # TPS4811 shutdown current at EN = 0 V, most, -40 to 125 C (SLUSEE5E p8)
drain = 50.4 / (up + down) + SHDN_MAX
hand = 50.4 / 1.33e6 + 5.36e-6
report(abs(drain - hand) < 1e-9 and drain < 100e-6,
       f"drawn from a full battery with the board off: by hand 50.4 V / 1.33 Mohm + 5.36 uA = {hand * 1e6:.1f} uA; from the parts {drain * 1e6:.1f} uA, "
       f"under 100 uA (a 10 Ah battery would take over 10 years to empty: design limit, no reference)")

bus_c = sum(value_of(p["value"]) for p in PARTS if p["lib"] in ("Device:C", "Device:C_Polarized") and set(p["nets"].values()) == {"VBUS", "GND"})
r1, c1 = v("gentle start, gate resistor"), v("gentle start, gate capacitor")
inrush = 0.63 * 12 * bus_c / (r1 * c1)                     # SLUSEE5E p20 eq. 3, V(BST-SRC) = 12 V
# What each MOSFET may carry held (DC) at 50 V, by its safe-area graph, read by eye. The battery switch is looked up by
# its value in circuit.py, so a swap of that part is judged against the new part's graph.
SOA_DC_AT_50V = {"CSD19536KTT": 2.6,    # A (SLPS540C p6 figure 4-10): the switch until 2026-11-30
                 "IPB027N10N5": 0.3,    # A (Infineon Rev. 2.4 p6 diagram 3): the bridge's part, too weak here (decisions.md, 34)
                 "IPB020N10N5LF": 5.1}  # A (Infineon Rev. 2.1 p6 diagram 3, read off the page at 300 dpi): the switch since 2026-11-30
switch = part("battery switch")["value"]
SOA_DC = SOA_DC_AT_50V.get(switch, 0.0)    # a part not in the table has not been read: fail
hand = 0.63 * 12 * 629.9e-6 / (100e3 * 47e-9)      # 6 x 100 uF + 6 x 2.2 + 10 + 0.1 + 2.2 + 2 x 2.2 uF
report(abs(inrush - hand) / hand < 0.02 and inrush < SOA_DC,
       f"gentle start: by hand 0.63 x 12 V x 630 uF / (100 kohm x 47 nF) = {hand:.2f} A into the bus capacitors; from the parts ({bus_c * 1e6:.0f} uF on VBUS) "
       f"{inrush:.2f} A for about {bus_c * 50.4 / inrush * 1e3:.0f} ms, under the {SOA_DC} A the battery switch ({switch}) may carry held at 50 V (ceramics counted at their full value)")
# The bootstrap capacitor that drives the switch's gate: at least the gate charge over 1 V (SLUSEE5E p31 eq. 20).
QG_SWITCH = {"CSD19536KTT": 153e-9,     # C, most (SLPS540C p3)
             "IPB020N10N5LF": 195e-9}   # C, typical: Infineon gives no maximum (Rev. 2.1 p4, at 50 V and 180 A)
cbst = v("CBST, gate drive")
need = QG_SWITCH.get(switch, float("inf")) / 1.0
report(cbst >= need and abs(195e-9 / 1.0 - 195e-9) < 1e-12,
       f"switch gate drive: by hand 195 nC / 1 V = 195 nF at least (TI's eq. 20); fitted {cbst * 1e9:.0f} nF for the {switch}'s "
       f"{QG_SWITCH.get(switch, float('nan')) * 1e9:.0f} nC (its value at the capacitor's DC bias not counted)")

RSNS = value_of(part("battery current shunt")["value"].split()[1])
rset, riwrn, riscp = v("RSET, shunt to CS+"), v("RIWRN: timed trip at 75 A"), v("RISCP: instant trip at 120 A")
i_oc = 11.9 * rset / (riwrn * RSNS)                        # SLUSEE5E p30 eq. 16, offset left out
i_sc = [i * (riscp + 464) / RSNS for i in (13.7e-6, 15.6e-6, 17.6e-6)]   # eq. 17; I(ISCP) 13.7 / 15.6 / 17.6 uA (p9)
t_oc = v("CTMR: 1 ms before a timed trip") * 1.2 / 82e-6    # eq. 7
report(abs(i_oc - 11.9 * 100 / (31.6e3 * 0.5e-3)) < 0.01 and 60 < i_oc < min(i_sc) and abs(t_oc - 68e-9 * 1.2 / 82e-6) < 1e-6,
       f"battery switch trips: by hand 11.9 x 100 / (31.6 kohm x 0.5 milliohm) = {11.9 * 100 / 15.8:.1f} A after 68 nF x 1.2 V / 82 uA = {68e-9 * 1.2 / 82e-6 * 1e3:.2f} ms, "
       f"and at once at 15.6 uA x 3864 / 0.5 milliohm = 120.6 A; from the parts {i_oc:.1f} A after {t_oc * 1e3:.2f} ms, and at once at {i_sc[0]:.0f} to {i_sc[2]:.0f} A: "
       f"above the 60 A peak, the timed trip below the instant one")
imon = 0.9 * 60 * RSNS * v("RIMON: 2.4 V at 60 A") / rset      # eq. 12
report(abs(imon - 0.9 * 0.03 * 8870 / 100) < 1e-3 and 0.9 * 75 * RSNS * v("RIMON: 2.4 V at 60 A") / rset < 3.2,
       f"battery current monitor: by hand 0.9 x 30 mV x 8.87 kohm / 100 ohm = {0.9 * 0.03 * 8870 / 100:.2f} V at 60 A; from the parts {imon:.2f} V; "
       f"{imon * 75 / 60:.2f} V at the 75 A trip, inside the converter's 0 to 3.2 V (its supply, ADS7038)")

b_up, b_mid, b_low = v("button supply, current limit"), v("button divider, upper"), v("button divider, lower")
share = b_low / (b_up + b_mid + b_low)
hand = 47 / 714
INP_HIGH, OUT_MAX = 2.0, 5.5   # TPS4811 INP high, most (SLUSEE5E p9); the AND gate's output pin, most with no supply (SN74LVC1G08 p4, VO)
report(abs(share - hand) < 1e-6 and 36 * share > INP_HIGH and 75 * share < OUT_MAX,
       f"power button: by hand 47 / (47 + 620 + 47) = {hand:.4f} of the battery on ON_REQ: {36 * hand:.2f} V at 36 V to {75 * hand:.2f} V at 75 V; from the parts the same "
       f"({36 * share:.2f} to {75 * share:.2f} V): above INP's {INP_HIGH} V high level, under the {OUT_MAX} V the hold gate's output may see")
sense = v("button sense divider, lower") / (b_up + v("button sense divider, upper") + v("button sense divider, lower"))
SCHMITT_HIGH = 2.14            # SN74LVC1G14's rising threshold at the 3.46 V the rail may reach, most (as failsafe.py works it out)
report(36 * sense > SCHMITT_HIGH and 75 * sense < 5.5,
       f"power button, read by the FPGA: {36 * sense:.2f} V at 36 V, above the inverter's {SCHMITT_HIGH} V; {75 * sense:.2f} V at 75 V, under its 5.5 V input limit (SCES218AA p6)")

# ================================================================ 2. the supplies
print("2. The supplies")
def divider_out(vref, upper, lower):
    return vref * (1 + v(upper) / v(lower))


v12 = divider_out(1.2, "12 V feedback, upper", "12 V feedback, lower")           # LM5164 VREF 1.181 / 1.2 / 1.218 V (p5)
v5 = divider_out(0.8, "5 V feedback, upper", "5 V feedback, lower")              # TPS62933 VFB 0.8 V (p6)
v33 = divider_out(0.6, "3.3 V feedback, upper", "3.3 V feedback, lower")         # TLV62569 VFB 0.588 / 0.6 / 0.612 V (p4)
v11 = divider_out(0.6, "1.1 V feedback, upper", "1.1 V feedback, lower")
v11_range = (v11 * 0.588 / 0.6, v11 * 0.612 / 0.6)
hand = (1.2 * (1 + 453 / 49.9), 0.8 * (1 + 53.6 / 10.2), 0.6 * (1 + 4.53), 0.6 * (1 + 100 / 120))
report(all(abs(a - b) < 1e-3 for a, b in zip((v12, v5, v33, v11), hand)) and 1.045 <= v11_range[0] and v11_range[1] <= 1.155,
       f"regulator outputs: by hand 1.2 x (1 + 453/49.9) = {hand[0]:.2f} V, 0.8 x (1 + 53.6/10.2) = {hand[1]:.3f} V, 0.6 x 5.53 = {hand[2]:.3f} V, "
       f"0.6 x (1 + 100/120) = {hand[3]:.3f} V; from the parts the same; the core rail with its reference's spread is {v11_range[0]:.3f} to {v11_range[1]:.3f} V, "
       f"inside the ECP5's 1.045 to 1.155 V (FPGA-DS-02012 p51)")

ron = v("12 V regulator on-time")
f_sw = 12 * 2500 / (ron / 1e3) * 1e3                       # LM5164 p12 eq. 12 (kOhm, kHz)
t_on = (ron / 1e3) / (75 * 2.5) * 1e-6                    # p12 eq. 11 (us), at 75 V
L12 = value_of(part("12 V regulator inductor")["value"].split()[1])
ripple = 12 / (f_sw * L12) * (1 - 12 / 75)                # p18 eq. 18
LOAD12 = 0.60                                             # A, the most the 12 V rail is planned for: see the load sum below
peak = LOAD12 + ripple / 2
report(abs(f_sw - 300e3) < 1 and t_on > 50e-9 and peak < 1.25 and peak < 1.75,
       f"12 V regulator: by hand 12 x 2500 / 100 kohm = 300 kHz, on-time at 75 V 100 / (75 x 2.5) = {100 / 187.5 * 1e3:.0f} ns (50 ns least, LM5164 p4); ripple "
       f"12 / (300 kHz x 68 uH) x (1 - 12/75) = {12 / (300e3 * 68e-6) * (1 - 12 / 75):.2f} A, so {LOAD12} A of load peaks at {peak:.2f} A: under its 1.25 A lowest "
       f"current limit (p6) and the inductor's 1.75 A saturation (Bourns SRN8040TA p1); from the parts {f_sw / 1e3:.0f} kHz, {t_on * 1e9:.0f} ns, {ripple:.2f} A")

# The loads (A). "allowance": this project's guess, no datasheet figure. The FPGA's working current comes only from
# Lattice's power calculator, which is not open source (FPGA-DS-02012 p54): 0.4 A is allowed on the core for it.
CORE = [("ECP5-45F core, static, typical", 0.116, "FPGA-DS-02012 p54 table 3.8"), ("ECP5 core, working: allowance", 0.40, "allowance")]
AUX = [("ECP5-45F VCCAUX, typical", 0.017, "p54"), ("allowance", 0.033, "allowance")]
RAIL33 = [("everything on 3.3 V before 2026-11-29", 0.091, "fpga/README.md step 3, this project's estimate"),
          ("ECP5 I/O banks: allowance", 0.050, "allowance"), ("2 x AM26LV32E receivers, most", 0.034, "AM26LV32E p5"),
          ("AM26LV31E, two drivers into 100 ohm: allowance", 0.040, "allowance"), ("ADS1220 and its bridge (350 ohm: allowance)", 0.011, "ADS1220 p8, allowance"),
          ("2 x LM339LV, ICM-42688-P, logic, pull-ups: allowance", 0.010, "allowance"), ("2.5 V regulator's input", 0.050, "= the VCCAUX row above")]
SENSORS = 0.61                                            # A, the sensor switch's current limit, most (TPS2553 p16 eq. 1, 47.5 kohm)
i11, i25, i33 = (sum(x[1] for x in rows) for rows in (CORE, AUX, RAIL33))
EFF = 0.85                                                # every switching regulator: allowance (no curve read at these loads)
p5 = (1.1 * i11 + 3.3 * i33) / EFF + 5.0 * SENSORS       # what the 5 V rail delivers, sensors at their limit on 5 V
i12 = p5 / EFF / 12 + 0.02                                # plus the gate drivers: allowance
report(i11 < 2.0 and i33 < 2.0 and i25 < 0.3 and p5 / 5 < 2.5 and i12 < LOAD12,
       f"loads: 1.1 V {i11 * 1e3:.0f} mA (regulator 2 A, TLV62569 p4), 3.3 V {i33 * 1e3:.0f} mA (2 A), 2.5 V {i25 * 1e3:.0f} mA (300 mA, TLV733P p5), 5 V {p5 / 5 * 1e3:.0f} mA "
       f"with the sensors at their 610 mA limit (the 5 V switch-over passes 2.5 A at most, TPS2116 p4), 12 V {i12 * 1e3:.0f} mA (planned {LOAD12 * 1e3:.0f} mA); "
       f"{EFF:.0%} efficiency and several loads are allowances")
usb_draw = ((1.1 * i11 + 3.3 * i33) / EFF) / 5
report(usb_draw < 0.5,
       f"on the USB cable alone, sensors off: {usb_draw * 1e3:.0f} mA from the computer's 5 V, under the 500 mA the bridge asks for (FT232H p47)")

PG_RISE = 0.95                                            # TLV62569 PG goes high above 95 % of the set voltage (p4)
FLASH_VIH = 0.7 * 3.6                                     # W25Q32JV input high, 0.7 x VCC (rev. I p61), at its highest VCC
report(between("pull-up: 3.3 V power good", "+3V3", "PG_3V3") and part("1.1 V regulator")["nets"] and "PG_3V3" in part("1.1 V regulator")["nets"].values()
       and "PG_3V3" in part("2.5 V regulator")["nets"].values() and PG_RISE * 3.22 > FLASH_VIH,
       f"order: the 1.1 V and 2.5 V regulators start on PG_3V3, which rises once 3.3 V passes 95 %: at least 0.95 x 3.22 = {0.95 * 3.22:.2f} V, above the "
       f"flash's {FLASH_VIH:.2f} V input-high level, as the ECP5 asks (FPGA-DS-02012 p52 section 3.5)")
mux = v("5 V switch-over threshold, upper") / v("5 V switch-over threshold, lower") + 1
report(abs(mux * 0.92 - 3.68) < 0.01 and abs(mux * 1.08 - 4.32) < 0.01,
       f"5 V switch-over: the cable is chosen above 4 x 0.92 to 1.08 V = 3.68 to 4.32 V (TPS2116 p6); from the parts {mux * 0.92:.2f} to {mux * 1.08:.2f} V")
r_ilim = v("sensor supply current limit") / 1e3
ilim = (25230 / r_ilim ** 1.016, 23950 / r_ilim ** 0.977, 22980 / r_ilim ** 0.94)      # TPS2553 p16, eq. 1 to 3 (mA, kohm)
report(abs(ilim[0] - 499) < 2 and ilim[0] > 2 * 200,
       f"sensor supply limit: by hand 25230 / 47.5^1.016 = 499 mA at least; from the part {ilim[0]:.0f} / {ilim[1]:.0f} / {ilim[2]:.0f} mA; two encoders of 200 mA "
       f"each fit (200 mA: allowance)")

# ================================================================ 3. the brake resistor's switch
print("3. The brake resistor's switch")
k = v("bus over-voltage divider, lower") / (v("bus over-voltage divider, upper 1") + v("bus over-voltage divider, upper 2") + v("bus over-voltage divider, lower"))
g1, g2 = 1 / v("over-voltage reference, upper"), 1 / v("over-voltage reference, lower")
gf = 1 / (v("over-voltage hysteresis") + v("pull-up: over-voltage comparator"))      # output high: the feedback goes to 3.3 V through the pull-up
gf_low = 1 / v("over-voltage hysteresis")                                              # output low: to ground
levels = []
for rail in (3.22, 3.3, 3.39):
    on = rail * (g1 + gf) / (g1 + g2 + gf) / k
    off = rail * g1 / (g1 + g2 + gf_low) / k
    levels.append((on, off))
hand_on = 3.3 * (1 / 10 + 1 / 290) / (1 / 10 + 1 / 10.5 + 1 / 290) * 334 / 10
hand_off = 3.3 * (1 / 10) / (1 / 10 + 1 / 10.5 + 1 / 280) * 334 / 10
TVS_LEAST, DRV_VM, FULL = 64.4, 75.0, 50.4                # SMBJ58A breakdown, least (Littelfuse SMBJ p3); DRV8353 VM (SLVSDY6A p11); 12 x 4.2 V
report(abs(levels[1][0] - hand_on) < 0.01 and abs(levels[1][1] - hand_off) < 0.01 and levels[2][0] < TVS_LEAST and min(l[1] for l in levels) > FULL + 2,
       f"chopper: by hand on above 3.3 V x (1/10 + 1/290) / (1/10 + 1/10.5 + 1/290) x 334/10 = {hand_on:.1f} V, off below {hand_off:.1f} V; from the parts "
       f"{levels[1][0]:.1f} / {levels[1][1]:.1f} V, and {levels[0][0]:.1f} to {levels[2][0]:.1f} V on as the 3.3 V rail ranges 3.22 to 3.39 V: under the surge diode's "
       f"{TVS_LEAST} V and the gate driver's {DRV_VM:.0f} V, off at least 2 V above a full battery's {FULL} V (resistor tolerances not included)")
r_on = 2.7e-3                                              # IPB027N10N5 RDS(on), most, 10 V (Rev. 2.4 p4); the chopper MOSFET since 2026-11-30
amps = levels[2][0] / 4.0
report(amps ** 2 * r_on < 1.0,
       f"chopper MOSFET with a 4 ohm resistor (an example; the resistor is not chosen): {levels[2][0]:.1f} V / 4 ohm = {amps:.1f} A, "
       f"{amps ** 2 * r_on:.2f} W in the MOSFET while on (2.7 milliohm, IPB027N10N5 p4), under 1 W")

# ================================================================ 4. the hardware overcurrent trip
print("4. The hardware overcurrent trip")
top, mid, bot = v("trip thresholds, top"), v("trip thresholds, middle"), v("trip thresholds, bottom")
hi, lo = 3.3 * (mid + bot) / (top + mid + bot), 3.3 * bot / (top + mid + bot)
GAIN = 20 * 0.5e-3                                        # V/A: INA240A1 gain 20 (SBOS662C p3) on 0.5 milliohm
amps_hi, amps_lo = (hi - 1.65) / GAIN, (lo - 1.65) / GAIN
report(abs(hi - 3.3 * 28.7 / 38.7) < 1e-3 and abs(lo - 3.3 * 10 / 38.7) < 1e-3 and 60 < amps_hi < 120 and -120 < amps_lo < -60,
       f"trip levels: by hand 3.3 x 28.7 / 38.7 = {3.3 * 28.7 / 38.7:.3f} V and 3.3 x 10 / 38.7 = {3.3 * 10 / 38.7:.3f} V; from the parts {hi:.3f} / {lo:.3f} V, which is "
       f"{amps_hi:+.0f} / {amps_lo:+.0f} A about the amplifiers' 1.65 V middle at 10 mV/A: beyond the 60 A peak, inside the battery switch's 120 A instant trip")
pull = v("pull-up: overcurrent line")
report(3.3 / pull <= 1e-3 + 1e-9,
       f"the joined comparator outputs: 3.3 V / {pull / 1e3:g} kohm = {3.3 / pull * 1e3:.2f} mA through the one that pulls low, within the 0.1 to 1 mA TI recommends (LM339LV p19)")
tau = value_of(next(p["value"] for p in PARTS if p["note"] == "current filter")) * value_of(next(p["value"] for p in PARTS if p["note"] == "always in: fast setting"))
report(tau <= 2e-6,
       f"what the trip sees: each phase's reading after 1 kohm and 1 nF = {tau * 1e6:.1f} us (the fast filter setting; with the slow one, 16 us), then the comparator, "
       f"about 0.45 us at 5 mV overdrive (LM339LV p16, read by eye)")

# ================================================================ 5. the sensor inputs
print("5. The sensor inputs")
up, n_up, n_down = v("encoder 1 A bias, +"), v("encoder 1 A bias, - upper"), v("encoder 1 A bias, - lower")
minus = 3.3 * n_down / (n_up + n_down)
report(abs(minus - 1.65) < 1e-3 and 3.3 - minus > 0.2 and 0 - minus < -0.2 and v("encoder 1 A termination") == 120,
       f"encoder input, jumper cut (single-ended): - held at 3.3 x 4.7 / 9.4 = {minus:.2f} V, so + at 3.3 V or 0 V is {3.3 - minus:+.2f} or {-minus:+.2f} V across the "
       f"receiver, beyond its +-0.2 V thresholds (AM26LV32E p5); jumper made: 120 ohm across, for a differential encoder")
hall = v("Hall A series") * v("Hall A filter")
lim = v("limit 1 series") * v("limit 1 filter")
report(abs(hall - 1e-6) < 1e-9 and abs(lim - 10e-6) < 1e-9 and 3.3 / v("Hall A pull-up") < 1e-3,
       f"Hall and limit inputs: 1 kohm x 1 nF = {hall * 1e6:.0f} us and 1 kohm x 10 nF = {lim * 1e6:.0f} us of filtering; a Hall sensor's output sinks "
       f"3.3 V / 4.7 kohm = {3.3 / v('Hall A pull-up') * 1e3:.2f} mA")
rs, cd, cc = v("bridge signal +, series"), v("bridge signal filter, across"), v("bridge signal filter, +")
f_diff = 1 / (2 * math.pi * 2 * rs * (cd + cc / 2))
report(abs(f_diff - 1 / (2 * math.pi * 2e3 * 10.5e-9)) < 1 and f_diff > 1e3,
       f"force bridge filter: by hand 1 / (2 pi x 2 kohm x 10.5 nF) = {1 / (2 * math.pi * 2e3 * 10.5e-9) / 1e3:.1f} kHz across the pair; from the parts "
       f"{f_diff / 1e3:.1f} kHz, well above the converter's slow rates")
# ================================================================ 6. the FPGA's banks
print("6. The FPGA's banks")
import csv                                                  # noqa: E402
import schlib                                               # noqa: E402
BANK = {row[0]: row[2] for row in csv.reader(open(pathlib.Path(circuit.__file__).parent / "pins/LFE5U-25F-BG256-banks.csv"))
        if row and not row[0].startswith("#") and row[0] != "ball"}
DRIVES = {"output", "open_collector", "tri_state", "bidirectional"}
fpga = next(p for p in PARTS if p["value"].startswith("LFE5U"))
drivers = {}
for q in PARTS:
    if q is fpga:
        continue
    pins = schlib.symbol_pins(circuit.symbol(q["lib"]), q["lib"].split(":")[1])
    for _, number, name, *rest in pins:
        net = q["nets"].get(number)
        if net and (rest[-1] in DRIVES or q["lib"].startswith("Connector")):
            drivers.setdefault(net, []).append(f"{q['ref']}.{name}")
wrong, checked = [], 0
for ball, net in fpga["nets"].items():
    if net in drivers and net not in ("GND", "+3V3", "+1V1", "+2V5_AUX"):
        checked += 1
        if BANK.get(ball) not in ("0", "1", "8", "40"):
            wrong.append(f"{net} on {ball} (bank {BANK.get(ball)}, driven by {drivers[net][0]})")
# By hand, from FPGA_BALLS: 30 inputs in rows A, B and C, less the eight that arrive through a series resistor (three Halls,
# two limit switches, the isolator's three), whose FPGA-side nets carry no driver; plus the flash's data out (bank 8) and
# S_MOSI (the motion sensor's pin on it may drive): 30 - 8 + 2 = 24.
hand = 24
report(not wrong and checked == hand,
       f"every FPGA ball another chip drives is in bank 0, 1 or 8, which may be driven before the core is up (FPGA-DS-02012 p52 section 3.6): "
       f"{checked} such balls (by hand from FPGA_BALLS: 30 - 8 + 2 = {hand}; those behind a series resistor, JTAG's three among them, carry no "
       f"driver on the FPGA's side)" + (f"; NOT: {'; '.join(wrong)}" if wrong else ""))

print("        Not covered: switching behaviour of any regulator; the FPGA's real current (only allowed for); resistor tolerances in the")
print("        chopper's levels; a battery's short-circuit current against the fuse's 600 A breaking rating.")
sys.exit(0 if ok else 1)
