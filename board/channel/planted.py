#!/usr/bin/env python3
"""Can the checks in check.py fail? Plant one fault per check and see.

A check that has never failed might be unable to fail. On 2026-11-25 a
check that only counted the heat vias passed for hours while none of the
vias touched its copper. So, for every PASS line check.py prints, this
script:

  1. copies this folder (scripts and KiCad files) into a temporary folder,
  2. damages the copy in ONE way that the line exists to catch,
  3. runs the copy's check.py, which is byte for byte the real one,
  4. and looks for that exact line, now saying FAIL.

One PASS line is printed here for each line of check.py that was shown
able to fail. Any line that no planted fault could turn to FAIL is listed
as "NOT SHOWN ABLE TO FAIL". That list is the point of this script.

Two controls run alongside. An untouched copy must pass every line (so a
FAIL in a damaged copy is the damage, not the copying). A copy whose
copper areas were only poured again must also pass (several faults need
the copper poured again, and that alone must not be what fails).

The board in kicad/ is never opened for writing: every change is made to
a copy, and the real file's checksum is compared before and after.

What this does NOT show:
  - that a check finds every fault of its kind. One planted fault shows
    the line can say FAIL, not that it always will.
  - that the limits themselves are right.
  - anything about layout.py's own PROBLEM lines.

Three things were added later the same day:
  - Faults for failsafe.py's lines and the footprint lines. Some of them are meant to turn several
    lines to FAIL at once (one wrong isolator chip changes every signal through it); the output says so.
  - The real fault of 2026-11-25 itself: every heat via still there, the island still there and on the
    right net, and a ring of bare board round each via (heat_via_moat). The faults before it (island
    deleted, island not poured) were easier to see than what actually happened.
  - "Probes" (section 2b): cases planted to find out what a check says, with no verdict required.
    They are how the limits of a check are found. They never make this script fail.

Added when check.py grew from 37 to 60 lines: faults for powerpaths.py, drivercaps.py, the warnings and names
lines and the hardened copper checks; faults planted by standing in front of kicad-cli (TOOL_FAULTS); and a
fault that must stop check.py outright (STOPS). To save runs, some copies carry two or three faults that
cannot hide one another; each says so in its "planted" sentence. Copies run three at a time, for memory.

Usage: python3 planted.py            every fault and probe (the time is printed; it was meant to stay under 90 s and no longer does: see the last lines)
       python3 planted.py NAME ...   only the named faults (and the controls)
It is not part of the quick loop (loop.sh); run it when check.py changes.
"""
import concurrent.futures
import hashlib
import math
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REAL_FILES = [HERE / "kicad" / "channel.kicad_pcb", HERE / "kicad" / "channel.kicad_sch", HERE / "kicad" / "channel.kicad_pro",
              HERE / "kicad" / "channel.kicad_dru"]
# Damaged copies checked side by side. Each check.py run took about 0.6 GB of memory until the USB block, and three ran
# at once. With 224 parts on the board, one of three was killed for want of memory under a 3.5 GB cap on 2026-11-28 (its
# check "printed nothing", and the line it was meant to break was listed as not shown able to fail). So two at a time.
WORKERS = 2
# The isolation gap, x in mm, as check.py and layout.py have it (check.py fails if those two differ). The gap faults are
# planted relative to it; until 2026-11-30 they were typed for the old gap at 143 to 146 mm, and missed the new one.
GAP = (159.0, 162.0)
if f"BARRIER = ({GAP[0]}, {GAP[1]})" not in (HERE / "check.py").read_text():
    sys.exit(f"planted.py: GAP {GAP} is not check.py's BARRIER; the gap faults would be planted in the wrong place")

# Every PASS line check.py prints, named by a piece of text that only that line carries.
# If check.py gains a line that is not listed here, it is reported as not shown able to fail.
LINES = [
    "ERC errors:",
    "nets, all as described",
    "parts, each with the footprint described",
    "rule check errors:",
    "rule check warnings:",
    "connections not yet routed:",
    "schematic against board:",
    "battery-voltage copper within 0.6 mm of a logic signal:",
    "part names printed on the board:",
    "copper areas:",
    "and the saved copper is up to date:",
    "JLCPCB (",
    "PCBWay (",
    "MacroFab (",
    "all parts are on one side",
    "MacroFab, two more rules:",
    "isolation gap,",
    "no net has copper on both sides of the gap:",
    "copper to copper across the gap, by layer:",
    "plane under signal tracks:",
    "of that, by hand:",
    "decoupling:",
    "gate driver capacitors:",
    "bus capacitors:",
    "vias under its drain pad:",
    "joined to the copper island on the back",
    "and to the MOSFET's own pad or copper area on the front",
    "and, for the 3 high-side MOSFETs, to the supply plane inside the board",
    "joins pads solidly, not by spokes:",
    "conduction at 30 A by hand:",
    "vias by hand:",
    "30 A, motor turning (each MOSFET takes half):",
    "30 A, motor held still, heat shared by the pair:",
    "30 A, motor held still, one MOSFET takes it all:",
    "60 A, motor turning (each MOSFET takes half):",
    "60 A, motor held still, heat shared by the pair:",
    "60 A, motor held still, one MOSFET takes it all:",
    "worst case by hand:",
    # gatedrive.py: the gate driver feeding the MOSFETs' gates
    "charge pump:",
    "by hand: 60 + 24.7",
    "driver junction at",
    # failsafe.py: what each control input rests at when something is missing, dead or stuck
    "DRV8353RS nSCS (active low",
    "U8 ADS7038 CS (active low",
    "U9 ADS7038 CS (active low",
    "ENABLE (active high",
    "INHA (active high",
    "INLA (active high",
    "INHB (active high",
    "INLB (active high",
    "INHC (active high",
    "INLC (active high",
    "control inputs found and checked",
    "by hand: 128 uA x 4.7 kohm",
    "FPGA hung, pins stuck:",
    "the watchdog's time:",
    "logic side dead: RUN rests",
    "logic side dead: LOGIC_LOST rests",
    "logic side dead: CAN_RX rests",
    "logic side dead: ENABLE ends",
    "the delay before that:",
    "battery side dead: CAN_TX_F rests",
    "stop line not driven",
    # footprints against TI's drawings
    "MOSFET footprints follow",
    "gate driver footprint follows",
    "current amplifier footprints follow",
    "ADS7038 footprints follow",
    "SN74LVC1G66 footprints follow",
    "ISO776 footprints follow",
    "100u 80V EEHZS1K101UP footprints follow",
    "MBRA1H100T3G footprints follow",
    "SRN8040TA footprints follow",
    "SN74LVC1G14 footprints follow",
    "TLV73312P footprints follow",
    "TPS22918 footprints follow",
    "SN74LVC1G123 footprints follow",
    "SN74LVC2G08 footprints follow",
    "TCAN1044AV footprints follow",
    "ICE40UP5K footprints follow",
    "ECS-2520MV footprints follow",
    "the flash's lands cover",
    "the oscillator's pad order:",
    # the USB block (2026-11-28)
    "TLV73333P footprints follow", "TPD4E1U06 footprints follow", "TPS2116 footprints follow", "the USB bridge's lands cover",
    "the USB-C socket follows GCT's drawing", "the USB bridge reaches the flash and the FPGA as iceprog expects",
    "USB cable plugged in, everything else saying run", "by hand: a weak cable's", "no USB cable (fpga hung)", "no USB cable (cable missing)",
    "resistors between the bridge and the flash's lines", "flash chip select, pulled low by the bridge", "FPGA reset, pulled low by the bridge",
    "bridge and FPGA driving one line opposite ways", "the slowest edge:", "the switch-over takes the cable's 3.3 V above",
    "current from the cable:", "the USB regulator's heat:", "the USB data pair:", "the cable's 3.3 V on its way to the supply switch-over:",
    "track geometry:",
    # section 4b: the bulk capacitor cans across the battery supply
    "bulk capacitors:",
    # powerpaths.py: the copper that carries the motor's current
    "via wall area pi x",
    "phase A: all the heat vias that carry the motor's current",
    "phase B: all the heat vias that carry the motor's current",
    "phase C: all the heat vias that carry the motor's current",
    "vias joined to copper at both ends,",
    "back island A by hand:",
    "narrowest copper in each phase island on the back",
    "every other copper link warms less than",
    "back islands at 30 A and 60 A:",
    "the board file did not change while it was being checked",
    # check.py 4d: the current sense connections at each shunt
    "phase A, R1: sense connections start",
    "phase B, R2: sense connections start",
    "phase C, R3: sense connections start",
]

# ------------------------------------------------------------------ faults planted by editing a script's text
# (file, text to find, text to put in its place, what that means)
TEXT_FAULTS = {
    "power_flag_missing": ("circuit.py", 'POWER_FLAGS = ["VBUS", ', 'POWER_FLAGS = [',
                           "circuit.py no longer tells KiCad that the battery net VBUS is driven"),
    "label_slip": ("schlib.py", "        dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[angle]\n",
                   "        if key[0] == 'R1' and key[2] == '1':\n            net = net + '_SLIP'\n"
                   "        dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[angle]\n",
                   "the drawing code writes the wrong net name on pin 1 of R1"),
    "footprint_slip": ("schlib.py", '("Footprint", footprint, True)', '("Footprint", "Resistor_SMD:R_0201_0603Metric" if ref == "R1" else footprint, True)',
                       "the drawing code gives R1 a footprint other than the one circuit.py describes"),
    "heat_resistance": ("thermal.py", "R_ON_25 = 2.7e-3 ", "R_ON_25 = 4.4e-3 ", "thermal.py's MOSFET resistance changed from 2.7 to 4.4 milliohm"),
    "heat_hot_frame": ("thermal.py", "T_FRAME = 50.0 ", "T_FRAME = 105.0 ", "thermal.py told the robot's frame is at 105 C, not 50 C"),
    # With the D2PAKs (2026-11-27) nothing short of a far worse heat path takes the 30 A lines, or 60 A turning, over
    # their limits: a pad ten times thicker at a tenth of the conductivity does (about 105 C/W in all).
    "heat_bad_pad": ("thermal.py", "PAD_THICK, PAD_K = 0.5e-3, 3.0 ", "PAD_THICK, PAD_K = 5e-3, 0.3 ",
                     "thermal.py's insulating pad made 5 mm thick at 0.3 W/m/K, not 0.5 mm at 3"),
    "heat_island": ("thermal.py", "ISLAND_HIGH, ISLAND_LOW = 12e-3 * 13.5e-3,", "ISLAND_HIGH, ISLAND_LOW = 6e-3 * 13.5e-3,",
                    "thermal.py's back copper under each high-side MOSFET halved, from 12 x 13.5 to 6 x 13.5 mm"),
    # ---- gatedrive.py: one number each
    "gate_pump_small": ("gatedrive.py", "I_PUMP = 25e-3 ", "I_PUMP = 5e-3 ", "gatedrive.py told the driver's charge pump gives 5 mA, not 25"),
    "gate_theta": ("gatedrive.py", "THETA_JA = 24.7 ", "THETA_JA = 26.6 ", "gatedrive.py's junction-to-ambient figure changed from 24.7 to 26.6 C/W (TI's example's)"),
    "gate_warn_low": ("gatedrive.py", "T_WARN_MIN = 130.0 ", "T_WARN_MIN = 110.0 ", "gatedrive.py told the driver's thermal warning starts at 110 C, not 130"),
    # ---- circuit.py, for failsafe.py's lines. Where two pieces of text must change together, both are given as a pair.
    "pulldown_weak": ("circuit.py", 'R("fpga", "4.7k", net, "GND", note=f"pull-down: {net} off while the FPGA is not driving")',
                      'R("fpga", "4.7k", net, "+3V3", note=f"pull-down: {net} off while the FPGA is not driving")',
                      "the seven pull-downs on the switch commands and the enable request made pull-ups to 3.3 V (until 2026-11-29 this fault made them 10 kohm; "
                      "the ECP5 pulls its pins down itself, so a weaker pull-down no longer shows)"),
    "cs_pulled_low": ("circuit.py", 'R("fpga", "2.2k", "+3V3", net, note=f"pull-up: {net} not selected while the FPGA is not driving")',
                      'R("fpga", "1k", "GND", net, note=f"pull-up: {net} not selected while the FPGA is not driving")',
                      "the two chip selects' pull-ups to 3.3 V made 1 kohm pull-downs to ground"),
    "watchdog_bypassed": ("circuit.py", '"2A": "FPGA_EN", "2B": "WDT_OK", "2Y": "FW_OK"', '"2A": "FPGA_EN", "2B": "+3V3", "2Y": "FW_OK"',
                          "the enable gate's watchdog input tied to 3.3 V, so the watchdog no longer has a say"),
    "firmware_gate_bypassed": ("circuit.py", '"1A": "RUN_OK", "1B": "FW_OK", "1Y": "EN_ALLOWED"', '"1A": "RUN_OK", "1B": "+3V3", "1Y": "EN_ALLOWED"',
                               "the last enable gate's input from the FPGA and its watchdog tied to 3.3 V, so a blank FPGA no longer holds the driver off"),
    "watchdog_slow": ("circuit.py", 'R("fpga", "10k", "+3V3", "WDT_RC", note="watchdog time, resistor")', 'R("fpga", "100k", "+3V3", "WDT_RC", note="watchdog time, resistor")',
                      "the watchdog's timing resistor changed from 10 to 100 kohm (ten times the time)"),
    "isolator_f": ("circuit.py", '"Isolator:ISO7763DW", "ISO7763DW"', '"Isolator:ISO7763FDW", "ISO7763FDW"',
                   "the isolator changed to the F part (ISO7763FDW), whose outputs rest LOW"),
    "delay_bypassed": ("circuit.py", '"1A": "RUN", "1B": "LOGIC_OK_D", "1Y": "RUN_OK"', '"1A": "RUN", "1B": "+3V3", "1Y": "RUN_OK"',
                       "the enable gate's logic-side-present input tied to 3.3 V, so losing the logic side never forces the driver off"),
    "delay_long": ("circuit.py", 'C("fpga", "2.2u", "LL_RC", "GND", note="logic-lost delay, capacitor")', 'C("fpga", "22u", "LL_RC", "GND", note="logic-lost delay, capacitor")',
                   "the logic-lost delay's capacitor changed from 2.2 to 22 uF (ten times the delay)"),
    "stop_pulled_high": ("circuit.py", 'R("logic", "10k", "RUN_F", "GND_F", note="pull-down: stop if the cable is missing")',
                         'R("logic", "10k", "RUN_F", "+5V_F", note="pull-down: stop if the cable is missing")',
                         "the stop line's pull-down to ground made a pull-up to 5 V, so a missing cable reads as 'run'"),
    "one_input_unknown": ("circuit.py", '"ADS7038", FP["adc"], datasheet=DS["ADS7038"], note="converter 2:', '"converter", FP["adc"], datasheet=DS["ADS7038"], note="converter 2:',
                          "converter 2's value written as 'converter', not 'ADS7038', so failsafe.py's list of control inputs no longer knows its chip select"),
    # ---- the USB block (2026-11-28): failsafe.py's lock-out lines, then usbpower.py's sums
    "usb_lockout_bypassed": ("circuit.py", '"2A": "EN_ALLOWED", "2B": "USB_ABSENT", "2Y": "EN_NO_USB"', '"2A": "EN_ALLOWED", "2B": "+3V3", "2Y": "EN_NO_USB"',
                             "the last enable gate's no-USB-cable input tied to 3.3 V, so a plugged-in cable no longer holds the driver off"),
    "usb_sense_weak": ("circuit.py", 'R("usb", "47k", "USB_SENSE", "GND", note="USB present, lower")', 'R("usb", "3.3k", "USB_SENSE", "GND", note="USB present, lower")',
                       "the lower resistor of the USB-present divider changed from 47 to 3.3 kohm, so a cable's 5 V arrives as about 1.1 V"),
    "usb_sense_pulled_up": ("circuit.py", 'R("usb", "47k", "USB_SENSE", "GND", note="USB present, lower")', 'R("usb", "47k", "USB_SENSE", "+3V3", note="USB present, lower")',
                            "the USB-present divider's lower resistor taken to 3.3 V instead of ground, so the board believes a cable is always plugged in"),
    "usb_resistor_gone": ("circuit.py", '("FT_TDO", "JTAG_TDO", "JTAG data from the FPGA"), ("FT_TMS", "JTAG_TMS", "JTAG mode")):',
                          '("FT_TDO", "JTAG_TDO", "JTAG data from the FPGA")):',
                          "the resistor between the bridge and the FPGA's TMS left out (three where four are expected)"),
    "usb_jtag_resistor_big": ("circuit.py", 'R("usb", "470", ft_net, net, note=f"bridge to FPGA: {why}")', 'R("usb", "4.7k", ft_net, net, note=f"bridge to FPGA: {why}")',
                              "the four resistors between the bridge and the FPGA's JTAG pins changed from 470 ohm to 4.7 kohm"),
    "usb_pullup_strong": ("circuit.py", '    R("fpga", "10k", "+3V3", net, note=f"pull-up: {why}")', '    R("fpga", "1k", "+3V3", net, note=f"pull-up: {why}")',
                          "the JTAG lines' three pull-ups changed from 10 to 1 kohm"),
    "mux5_threshold": ("circuit.py", 'R("supply", "300k", "+5V_USB", "MUX5_PR1"', 'R("supply", "100k", "+5V_USB", "MUX5_PR1"',
                       "the 5 V switch-over's upper threshold resistor changed from 300 to 100 kohm, so it takes the cable from 2 V"),
    "core_load": ("blocks.py", '("ECP5 core, working: allowance", 0.40, "allowance")', '("ECP5 core, working: allowance", 2.40, "allowance")',
                  "blocks.py told the FPGA's core draws 2.4 A more, not 0.4"),
    # ---- blocks.py's lines (2026-11-29): several faults to a copy, each on a line of its own, none able to hide another
    "blocks_entry": ("circuit.py", ('"0456050.DRSDE 50A 80VDC"', 'R("entry", "330k", "REV_GATE", "GND"', '"47n 100V", "SW_SLEW", "GND"',
                                    'R("entry", "31.6k", "SW_IWRN", "GND"', 'R("entry", "8.87k", "IMON", "GND"', 'R("entry", "47k", "ON_REQ", "GND"'),
                     ('"0456040.DRSDE 40A 80VDC"', 'R("entry", "1M", "REV_GATE", "GND"', '"4.7n 100V", "SW_SLEW", "GND"',
                      'R("entry", "63.4k", "SW_IWRN", "GND"', 'R("entry", "12k", "IMON", "GND"', 'R("entry", "10k", "ON_REQ", "GND"'),
                     "six faults in one copy, one for each battery-entry line: a 40 A fuse; the reverse MOSFET's lower gate resistor 1 Mohm (its gate to half the "
                     "battery); the gentle start's capacitor 4.7 nF; the timed trip's resistor 63.4 kohm (37 A); the current monitor's 12 kohm; the button "
                     "divider's lower resistor 10 kohm"),
    "blocks_supply": ("circuit.py", ('R("entry", "1M", "BATT_F", "REV_GATE"', 'R("entry", "330k", "REV_GATE", "GND"', 'R("supply", "120k", "BK11_FB", "GND"',
                                     'R("supply", "100k", "BK12_RON", "GND"', '"EN": "PG_3V3", "GND": "GND", "SW": "BK11_SW"', 'R("supply", "47.5k 1%", "SENS_ILIM"'),
                      ('R("entry", "100k", "BATT_F", "REV_GATE"', 'R("entry", "33k", "REV_GATE", "GND"', 'R("supply", "100k", "BK11_FB", "GND"',
                       'R("supply", "33k", "BK12_RON", "GND"', '"EN": "+5V", "GND": "GND", "SW": "BK11_SW"', 'R("supply", "100k 1%", "SENS_ILIM"'),
                      "five faults in one copy: the reverse MOSFET's divider ten times stronger (same ratio, ten times the drain); the 1.1 V divider's lower "
                      "resistor 100 kohm (1.2 V); the 12 V regulator's on-time resistor 33 kohm; the 1.1 V regulator switched on with 5 V, not after 3.3 V; "
                      "the sensor supply's limit resistor 100 kohm"),
    "blocks_trip": ("circuit.py", ('R("chopper", "10k", "OV_SENSE", "GND"', 'R("trip", "18.7k", "OC_HI_REF", "OC_LO_REF"', 'R("trip", "3.3k", "+3V3", "OC_N"',
                                   'R("sense", "1k", f"SO_{p}", f"CURR_{p}", note="current filter")'),
                    ('R("chopper", "8.2k", "OV_SENSE", "GND"', 'R("trip", "3.3k", "OC_HI_REF", "OC_LO_REF"', 'R("trip", "1k", "+3V3", "OC_N"',
                     'R("sense", "10k", f"SO_{p}", f"CURR_{p}", note="current filter")'),
                    "four faults in one copy: the chopper's divider's lower resistor 8.2 kohm (on near 70 V); the trip thresholds' middle resistor 3.3 kohm "
                    "(+-23 A); the trip line's pull-up 1 kohm; the current filters' resistors 10 kohm"),
    "chopper_fet": ("blocks.py", "r_on = 2.7e-3 ", "r_on = 2.7e-2 ", "blocks.py told the chopper MOSFET is 27 milliohm, not 2.7"),
    "switch_heat_resistance": ("switchheat.py", "r_on=2.0e-3,", "r_on=20e-3,", "switchheat.py told the battery switch is 20 milliohm, not 2.0"),
    "switch_swapped": ("circuit.py", 'part("entry", "Q", by_name={"D": "BATT_S", "G": "SW_GATE", "S": "VBUS"}, note="battery switch", **fet_sw)',
                       'part("entry", "Q", by_name={"D": "BATT_S", "G": "SW_GATE", "S": "VBUS"}, note="battery switch", **dict(fet_sw, value="IPB027N10N5"))',
                       "the battery switch named an IPB027N10N5, whose safe area at 50 V is too small for the gentle start and whose gate charge is not in the table (decisions.md, 34)"),
    "blocks_inputs": ("circuit.py", ('R("encoder", "120", f"ENC{port}_{sig}T", n_net', 'C("encoder", "1n", f"HALL_{h}", "GND"', 'C("sensors", "10n C0G", "BRIDGE_P", "BRIDGE_N"',
                                     '"A15": "nFAULT"'),
                      ('R("encoder", "100", f"ENC{port}_{sig}T", n_net', 'C("encoder", "10n", f"HALL_{h}", "GND"', 'C("sensors", "1u", "BRIDGE_P", "BRIDGE_N"',
                       '"B2": "nFAULT"'),
                      "four faults in one copy: the encoders' terminations 100 ohm; the Hall filters 10 nF; the force bridge's filter 1 uF; the gate driver's "
                      "fault line moved to ball B2, on bank 7"),
    "cs_pullup_weak": ("circuit.py", 'R("sensors", "2.2k", "+3V3", "CS_LOAD"', 'R("sensors", "22k", "+3V3", "CS_LOAD"',
                       "the force converter's chip-select pull-up changed from 2.2 to 22 kohm, which the FPGA's pull-down beats while it loads"),
    "trip_bypassed": ("circuit.py", '"A": "EN_NO_USB", "B": "TRIP_OK", "Y": "EN"', '"A": "EN_NO_USB", "B": "+3V3", "Y": "EN"',
                      "the sixth enable gate's trip input tied to 3.3 V, so a latched overcurrent no longer holds the driver off"),
    # ---- powerpaths.py: two numbers changed in one copy. The first is only used for the via's wall, the second only
    # for the hand figure of island A, so neither can hide the other.
    "powerpaths_numbers": ("powerpaths.py", ("PLATING, VIA_DRILL, BOARD_THICK = 25e-6, ", "(1.0, 8.2), (4.4, 9.2)]"),
                           ("PLATING, VIA_DRILL, BOARD_THICK = 15e-6, ", "(1.0, 8.2), (14.4, 9.2)]"),
                           "powerpaths.py's via plating changed from 25 to 15 um, and the last piece of island A in its hand calculation from 4.4 to 14.4 mm long"),
}

# ------------------------------------------------------------------ faults planted by standing in front of kicad-cli
# A small shell script named kicad-cli is put first on PATH for that one run of check.py. It does what is written
# here when check.py asks for the board's rule check ("drc"), and otherwise hands on to the real kicad-cli.
# {pcb} is the COPY's board file.
TOOL_FAULTS = {
    "board_touched": ('touch "{pcb}"', "the board file's time stamp changed while check.py was running (as if layout.py had saved a new board half-way through)"),
    "drc_exit1": ("exit 1", "kicad-cli made to exit with code 1 when asked for the rule check, writing no report"),
}
# Faults that must STOP check.py with a FAIL line of their own, not turn one of its PASS lines. name -> (text the FAIL
# line must carry, a line that must NOT be printed after it)
STOPS = {"drc_exit1": ("kicad-cli pcb drc exited with code 1", "rule check errors:")}

# ------------------------------------------------------------------ which lines each fault is meant to turn to FAIL
EXPECT = {
    "power_flag_missing": ["ERC errors:"],
    "label_slip": ["nets, all as described"],
    "footprint_slip": ["parts, each with the footprint described"],
    "via_into_track": ["rule check errors:"],
    "cut_track": ["connections not yet routed:"],
    "pad_net": ["schematic against board:"],
    "footprint_changed": ["schematic against board:"],
    "small_drill": ["JLCPCB (", "PCBWay (", "MacroFab ("],
    "part_on_back": ["all parts are on one side"],
    "edge_track": ["MacroFab, two more rules:"],
    "fine_pitch": ["MacroFab, two more rules:"],
    "gap_track_across": ["isolation gap,", "no net has copper on both sides of the gap:"],
    "gap_track_end": ["isolation gap,"],
    "gap_fill": ["isolation gap,", "copper to copper across the gap, by layer:"],
    "plane_clearance": ["plane under signal tracks:"],
    "bare_track": ["of that, by hand:"],
    "cap_moved": ["decoupling:"],
    "cap_via_removed": ["decoupling:"],
    "no_heat_vias": ["vias under its drain pad:"],
    "switch_no_heat_vias": ["battery switch (IPB020N10N5LF), 30 A, all day:", "battery switch (IPB020N10N5LF), 60 A"],
    "switch_heat_resistance": ["battery switch (IPB020N10N5LF), 30 A, all day:", "battery switch (IPB020N10N5LF), 60 A", "battery switch at 60 A by hand"],
    "island_removed": ["joined to the copper island on the back"],
    "island_unfilled": ["joined to the copper island on the back"],
    "heat_via_moat": ["joined to the copper island on the back"] + [f"phase {p}: all the heat vias that carry the motor's current" for p in "ABC"],
    "via_two_sides": ["joined to the copper island on the back"],
    "heat_resistance": ["conduction at 30 A by hand:", "60 A, motor held still, one MOSFET takes it all:", "worst case by hand:"],
    "five_vias_moated": ["joined to the copper island on the back", "vias by hand:"],
    "heat_hot_frame": ["60 A, motor held still, heat shared by the pair:", "60 A, motor held still, one MOSFET takes it all:", "worst case by hand:"],
    "heat_island": ["worst case by hand:"],
    "heat_bad_pad": ["30 A, motor turning (each MOSFET takes half):", "30 A, motor held still, heat shared by the pair:",
                     "30 A, motor held still, one MOSFET takes it all:", "60 A, motor turning (each MOSFET takes half):",
                     "60 A, motor held still, heat shared by the pair:", "60 A, motor held still, one MOSFET takes it all:", "worst case by hand:"],
    "gate_pump_small": ["charge pump:"],
    "gate_theta": ["by hand: 60 + 24.7"],
    "gate_warn_low": ["driver junction at"],
    "pulldown_weak": ["INHA (active high", "INLA (active high", "INHB (active high", "INLB (active high", "INHC (active high", "INLC (active high"],
    "cs_pulled_low": ["DRV8353RS nSCS (active low", "U8 ADS7038 CS (active low", "U9 ADS7038 CS (active low"],
    "watchdog_bypassed": ["FPGA hung, pins stuck:"],
    "firmware_gate_bypassed": ["ENABLE (active high"],
    "usb_lockout_bypassed": ["USB cable plugged in, everything else saying run"],
    "usb_sense_weak": ["USB cable plugged in, everything else saying run", "by hand: a weak cable's"],
    "usb_sense_pulled_up": ["no USB cable (fpga hung)", "no USB cable (cable missing)"],
    "usb_resistor_gone": ["resistors between the bridge and the FPGA's JTAG pins", "the bridge pulling TMS or TDI low"],
    "usb_jtag_resistor_big": ["the bridge pulling TMS or TDI low", "the slowest edge:"],
    "usb_pullup_strong": ["the bridge pulling TMS or TDI low", "a bridge with no supply"],
    "mux5_threshold": ["5 V switch-over:"],
    "core_load": ["loads:", "on the USB cable alone"],
    "blocks_entry": ["fuse:", "reverse-battery MOSFET's gate:", "gentle start:", "battery switch trips:", "battery current monitor:", "power button: by hand"],
    "blocks_supply": ["drawn from a full battery", "regulator outputs:", "12 V regulator:", "order:", "sensor supply limit:"],
    "blocks_trip": ["chopper: by hand", "trip levels:", "the joined comparator outputs:", "what the trip sees:"],
    "chopper_fet": ["chopper MOSFET with a 4 ohm resistor"],
    "switch_swapped": ["gentle start:", "switch gate drive:"],
    "blocks_inputs": ["encoder input, jumper cut", "Hall and limit inputs:", "force bridge filter:", "every FPGA ball another chip drives"],
    "cs_pullup_weak": ["ADS1220 CS_N (active low", "by hand: 3.22 V - 150 uA"],
    "trip_bypassed": ["overcurrent trip latched"],
    "usb_socket_moved": ["the USB-C socket follows GCT's drawing"],
    "usb_lines_crossed": ["the USB bridge reaches the FPGA's JTAG balls as openFPGALoader expects"],
    "usb_pair_detour": ["the USB data pair:"],
    "usb_supply_thin": ["the cable's 5 V on its way to the 5 V switch-over:"],
    "watchdog_slow": ["the watchdog's time:"],
    "isolator_f": ["logic side dead: RUN rests", "logic side dead: LOGIC_LOST rests", "logic side dead: CAN_RX rests", "battery side dead: CAN_TX_F rests"],
    "delay_bypassed": ["logic side dead: ENABLE ends"],
    "delay_long": ["the delay before that:"],
    "stop_pulled_high": ["stop line not driven"],
    "one_input_unknown": ["control inputs found and checked"],
    "fet_pad_resized": ["MOSFET footprints follow"],
    "driver_pad_moved": ["gate driver footprint follows"],
    "amp_pad_moved": ["current amplifier footprints follow"],
    "maker_pads_moved": ["ADS7038 footprints follow", "SN74LVC1G66 footprints follow", "ISO776 footprints follow", "100u 80V EEHZS1K101UP footprints follow", "MBRA1H100T3G footprints follow", "SRN8040TA footprints follow", "SN74LVC1G14 footprints follow", "TLV733 footprints follow", "SN74LVC1G123 footprints follow", "SN74LVC2G08 footprints follow", "TCAN1044AV footprints follow", "LFE5U footprints follow", "ECS-2520MV footprints follow", "TPD4E1U06 footprints follow", "TPS2116 footprints follow", "SN74LVC1G08 footprints follow", "SN74LVC1G32 footprints follow", "SN74LVC1G74 footprints follow", "TPS2553 footprints follow", "TPS62933 footprints follow", "TLV62569 footprints follow", "AM26LV3 footprints follow", "ADS1220 footprints follow", "LM339LV footprints follow", "UCC27524 footprints follow", "24AA025E48 footprints follow", "TPS4811 footprints follow", "LM5164 footprints follow", "CSD19538Q3A footprints follow", "ESD2CAN24 footprints follow", "0456050 footprints follow", "SRP4020TA footprints follow",
                         "the USB bridge's lands cover", "the flash's lands cover"],
    "osc_mirrored": ["the oscillator's pad order:", "ECS-2520MV footprints follow"],
    "hv_track_close": ["battery-voltage copper within 0.6 mm of a logic signal:", "rule check errors:"],
    "hv_rule_gone": ["battery-voltage copper within 0.6 mm of a logic signal:"],
    "track_overlap": ["track geometry:"],
    # ---- added when check.py grew from 37 to 60 lines. Several of these plant more than one fault in ONE copy, to
    # save a run of check.py each; each says in its "planted" sentence what was combined, and they are only combined
    # where one cannot hide another (different parts of the board, or a setting beside a measurement).
    # Until 2026-11-27 U4's name, printed where it stands, also overlapped other ink and KiCad warned. On the board
    # since the D2PAKs it overlaps nothing KiCad checks, so only the names line speaks; "rule check warnings:" is
    # still shown able to fail by stub_left.
    "name_shown": ["part names printed on the board:"],
    "name_hidden": ["part names printed on the board:"],
    "stub_left": ["rule check warnings:"],
    "zone_unfilled": ["copper areas:"],
    "track_gone_no_pour": ["and the saved copper is up to date:"],
    "power_caps": ["gate driver capacitors:", "bus capacitors:"],
    "heat_front_inner_spokes": ["and to the MOSFET's own pad or copper area on the front", "and, for the 3 high-side MOSFETs, to the supply plane inside the board",
                                "joins pads solidly, not by spokes:"],
    "powerpaths_numbers": ["via wall area pi x", "back island A by hand:"],
    "power_copper": ["vias joined to copper at both ends,"] + ["narrowest copper in each phase island on the back", "back islands at 30 A and 60 A:",
                                                                               "every other copper link warms less than"],
    "sense_pairs": [f"phase {p}, R{i}: sense connections start" for i, p in enumerate("ABC", 1)],
    "board_touched": ["the board file did not change while it was being checked"],
    "drc_exit1": [],
    # ---- section 4b, the bulk capacitor cans. One line with several conditions, so MUST_SAY below holds each copy
    # to the words that show WHICH condition spoke. Three copies, not one: a moved can leaves its vias behind, so it
    # fails the via count as well, and the copies are kept apart so that each of the other two speaks alone.
    "bulk_via_tracks": ["bulk capacitors:"],
    "bulk_can_moved": ["bulk capacitors:"],
    "bulk_can_removed": ["bulk capacitors:"],
}
# A line with several conditions can say FAIL for a reason other than the one planted. For these faults the FAIL
# line must also carry every piece of text in the first list and none of those in the second.
MUST_SAY = {
    # still six cans, nothing moved; exactly one pad named, with 3 good vias
    "bulk_via_tracks": (["6 fitted, 0 fewer", "1 pads with fewer", " 3; farthest can 27.9 mm"], []),
    # still six cans; the farthest distance no longer the recorded one (the moved can's own pads are listed too: see above)
    "bulk_can_moved": (["6 fitted, 0 fewer", "(recorded: 27.9)"], ["farthest can 27.9 mm"]),
    # five cans, one short (the current each is still inside the limit with five: the count is what speaks); every
    # remaining pad still joined
    "bulk_can_removed": (["5 fitted, 1 fewer", "/ 5 = 2.76 A each", "0 pads with fewer"], []),
}
CONTROLS = ["control", "control_refill"]
# Probes: planted to see what a line says. No verdict is required, and they never make this script fail.
# name -> (the line watched, the question being asked)
PROBES = {
    "via_three_sides": ("joined to the copper island on the back", "is a via with copper on exactly three sides counted as joined? (the check allows it, for a via at the island's edge)"),
    "via_spokes": ("joined to the copper island on the back", "is a via held only by four narrow spokes counted as joined?"),
    "sense_track_moved": ("phase A, R1: sense connections start", "does the line notice a sense TRACK that starts 0.5 mm from the middle of the pad's inner edge? "
                          "(the check measures where the footprint's sense pad sits, not where the track starts)"),
}
# Lines printed beside the untouched board's version, to show that a fault moved the numbers even where the verdict stayed PASS.
SHOW = {"five_vias_moated": ["60 A, motor held still, one MOSFET takes it all:", "30 A, motor turning (each MOSFET takes half):"]}


# ------------------------------------------------------------------ faults planted in a copy of the board
# These run in a separate process each (see plant_board), because KiCad's Python module is large and
# is happiest opening one board per run.

def board_fault(name, pcb_path):
    """Open the COPY at pcb_path, damage it, save it back. Returns one sentence saying what was done."""
    import pcbnew
    b = pcbnew.LoadBoard(str(pcb_path))
    MM, mm = pcbnew.FromMM, pcbnew.ToMM
    tracks = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    planes = {"GND", "GND_F", "VBUS", "+3V3", "+5V_F"}
    signals = sorted(n for n in {t.GetNetname() for t in tracks if t.GetNetname()} - planes if not n.startswith(("PH_", "MOT_")))
    # the bridge's six (IPB027N10N5 since 2026-11-30), as check.py picks them: the battery-entry and brake D2PAKs below
    # y = 65 mm carry no heat vias
    fets = [f for f in b.GetFootprints() if f.GetValue() == "IPB027N10N5" and mm(f.GetPosition().y) < 65.0]

    def point(x, y):
        return pcbnew.VECTOR2I(MM(x), MM(y))

    def add_track(net, x1, y1, x2, y2, layer=pcbnew.F_Cu, width=0.2):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(point(x1, y1)), t.SetEnd(point(x2, y2)), t.SetWidth(MM(width)), t.SetLayer(layer), t.SetNet(b.FindNet(net))
        b.Add(t)

    def refill():
        """Pour every copper area again, the way layout.py does before it saves."""
        b.BuildConnectivity()
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())

    def gap(a, c):
        return math.hypot(mm(a.x - c.x), mm(a.y - c.y))

    def under(fet):
        """The vias under a MOSFET's largest pad (its drain), found the way check.py finds them."""
        box = max(fet.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight()).GetBoundingBox()
        return [v for v in vias if box.Contains(v.GetPosition())]

    def island(fet):
        """The copper area on the back that the heat vias under this MOSFET end in."""
        via = under(fet)[0]
        return next(z for z in b.Zones() if z.IsOnLayer(pcbnew.B_Cu) and z.GetNetname() == via.GetNetname()
                    and z.Outline().Contains(via.GetPosition()))

    def no_copper(shapes, layer=pcbnew.B_Cu):
        """Forbid poured copper on one layer (the back, unless another is named) inside each shape (a list of corner points). KiCad calls this a rule area.
        Vias and tracks are untouched: only the poured copper of the areas is cut back, when they are next poured."""
        z = pcbnew.ZONE(b)
        z.SetIsRuleArea(True), z.SetLayer(layer), z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowTracks(False), z.SetDoNotAllowVias(False), z.SetDoNotAllowPads(False), z.SetDoNotAllowFootprints(False)
        for shape in shapes:
            z.Outline().NewOutline()
            for x, y in shape:
                z.Outline().Append(int(x), int(y))
        b.Add(z)

    def ring(via, radius):
        """A 24-sided circle of this radius (mm) round a via."""
        c = via.GetPosition()
        return [(c.x + MM(radius) * math.cos(i * math.pi / 12), c.y + MM(radius) * math.sin(i * math.pi / 12)) for i in range(24)]

    def box(via, x0, y0, x1, y1):
        """A rectangle given in mm from a via's centre."""
        c = via.GetPosition()
        return [(c.x + MM(x0), c.y + MM(y0)), (c.x + MM(x1), c.y + MM(y0)), (c.x + MM(x1), c.y + MM(y1)), (c.x + MM(x0), c.y + MM(y1))]

    def grid(fet):
        """The vias under a MOSFET in a fixed order: column by column. With 90 in a 9 by 10 grid, number 45 is the middle one (len // 2)."""
        return sorted(under(fet), key=lambda v: (v.GetPosition().x, v.GetPosition().y))

    def poured(fet):
        """mm2 of copper actually poured in the island under this MOSFET."""
        return island(fet).GetFilledPolysList(pcbnew.B_Cu).Area() / 1e12

    def supply_pins():
        """(distance to nearest capacitor, distance to second nearest, chip.pin, nearest capacitor) for every chip supply pin."""
        caps = [f for f in b.GetFootprints() if f.GetReference().startswith("C")]
        rows = []
        for chip in b.GetFootprints():
            for pin in chip.Pads():
                if chip.GetReference().startswith("U") and pin.GetNumber() and pin.GetNetname() in ("+3V3", "+5V_F"):
                    near = sorted((gap(pin.GetPosition(), c.GetPosition()), cap.GetReference()) for cap in caps for c in cap.Pads() if c.GetNetname() == pin.GetNetname())
                    rows.append((near[0][0], near[1][0] if len(near) > 1 else 99.0, f"{chip.GetReference()}.{pin.GetNumber()}", b.FindFootprintByReference(near[0][1])))
        return rows

    if name == "control":
        return "nothing"                                        # not even saved again
    elif name == "control_refill":
        refill()
        said = "nothing: copper areas poured again and the board saved"
    elif name == "cut_track":
        t = max((t for t in tracks if t.GetNetname() in signals), key=lambda t: t.GetLength())
        b.Remove(t)
        said = f"one routed track of {t.GetNetname()} deleted ({mm(t.GetLength()):.1f} mm long)"
    elif name == "via_into_track":
        t = max((t for t in tracks if t.GetNetname() in signals and t.GetLayer() == pcbnew.F_Cu), key=lambda t: t.GetLength())
        middle = pcbnew.VECTOR2I((t.GetStart().x + t.GetEnd().x) // 2, (t.GetStart().y + t.GetEnd().y) // 2)
        v = min((v for v in vias if v.GetNetname() in signals and v.GetNetname() != t.GetNetname()), key=lambda v: gap(v.GetPosition(), middle))
        far = gap(v.GetPosition(), middle)
        v.SetPosition(middle)
        said = f"a via of {v.GetNetname()} moved {far:.1f} mm, onto the middle of a track of {t.GetNetname()}"
    elif name == "pad_net":
        part = next(f for f in b.GetFootprints() if f.GetReference() == "R1")
        first, second = [p for p in part.Pads() if p.GetNumber()][:2]
        was = first.GetNetname()
        first.SetNet(second.GetNet())
        said = f"pad {first.GetNumber()} of R1 changed from net {was} to {second.GetNetname()}"
    elif name == "footprint_changed":
        part = next(f for f in b.GetFootprints() if f.GetReference() == "R1")
        was = part.GetFPIDAsString()
        part.SetFPID(pcbnew.LIB_ID("Resistor_SMD", "R_0805_2012Metric"))
        said = f"R1's footprint name changed from {was} to Resistor_SMD:R_0805_2012Metric"
    elif name == "small_drill":
        v = next(v for v in vias if v.GetNetname() in signals)
        v.SetDrill(MM(0.1))
        said = f"one via's hole shrunk from 0.3 to 0.1 mm (net {v.GetNetname()})"
    elif name == "part_on_back":
        part = next(f for f in b.GetFootprints() if f.GetReference() == "R1")
        part.SetLayerAndFlip(pcbnew.B_Cu)
        said = "R1 moved to the back of the board"
    elif name == "edge_track":
        # check.py measures from the box round the board's outline, so the fault is measured from the same place:
        # centre line 0.13 mm in, less half the 0.2 mm width, leaves the copper 0.03 mm from the edge
        y = mm(b.GetBoardEdgesBoundingBox().GetTop()) + 0.13
        add_track(signals[0], 60, y, 70, y)
        said = "a 10 mm track added with its copper 0.03 mm from the top edge of the board"
    elif name == "fine_pitch":
        part = next(f for f in b.GetFootprints() if f.GetReference() == "R1")
        first, second = [p for p in part.Pads() if p.GetNumber()][:2]
        second.SetPosition(first.GetPosition() + pcbnew.VECTOR2I(MM(0.25), 0))
        said = "the two pads of R1 moved to 0.25 mm apart, centre to centre"
    elif name == "gap_track_across":
        add_track(signals[0], GAP[0] - 1.0, 31.2, GAP[1] + 1.0, 31.2)
        said = f"a track laid right across the isolation gap, from x = {GAP[0] - 1:.0f} to {GAP[1] + 1:.0f} mm (both ends outside it)"
    elif name == "gap_track_end":
        add_track(signals[0], GAP[0] - 2.0, 31.2, sum(GAP) / 2, 31.2)
        said = f"a track laid from x = {GAP[0] - 2:.0f} mm to the middle of the isolation gap"
    elif name == "gap_fill":
        # the ground area on In1 that reaches nearest the gap from the battery side
        zone = max((z for z in b.Zones() if z.GetNetname() == "GND" and z.IsOnLayer(pcbnew.In1_Cu)),
                   key=lambda z: max(z.Outline().CVertex(i).x for i in range(z.Outline().TotalVertices())))
        outline = zone.Outline()
        right = max(outline.CVertex(i).x for i in range(outline.TotalVertices()))
        for i in range(outline.TotalVertices()):
            if outline.CVertex(i).x == right:
                outline.SetVertex(i, pcbnew.VECTOR2I(MM(sum(GAP) / 2), outline.CVertex(i).y))
        zone.UnFill()
        refill()
        said = f"the ground plane's right edge moved from x = {mm(right):.1f} to {sum(GAP) / 2:.1f} mm, into the gap, and the copper poured again"
    elif name == "plane_clearance":
        for z in b.Zones():
            if z.IsOnLayer(pcbnew.In1_Cu) or z.IsOnLayer(pcbnew.In2_Cu):
                z.SetLocalClearance(MM(0.5))
        refill()
        said = "the inner planes' clearance raised from 0.2 to 0.5 mm and the copper poured again"
    elif name == "bare_track":
        # Two tracks the length of the gap. One 30 mm track was enough until the FPGA block; with 1,447 track ends the
        # line's 25 % allowance is now about 190 mm of bare track, so a fault must be larger than that to show it can fail.
        add_track(signals[0], GAP[0] + 0.8, 2, GAP[0] + 0.8, 148)
        add_track(signals[0], GAP[1] - 0.8, 2, GAP[1] - 0.8, 148)
        said = "two 146 mm signal tracks added where there is no plane at all (down the isolation gap)"
    elif name == "cap_moved":
        near, second, pin, cap = max((r for r in supply_pins() if r[0] <= 4.0), key=lambda r: r[1])
        cap.SetPosition(cap.GetPosition() + pcbnew.VECTOR2I(0, MM(8)))
        said = f"{cap.GetReference()}, the capacitor {near:.1f} mm from supply pin {pin}, moved 8 mm away without re-routing"
    elif name == "cap_via_removed":
        near, second, pin, cap = min(supply_pins(), key=lambda r: r[0])
        ground = next(p for p in cap.Pads() if p.GetNetname().startswith("GND"))
        gone = [v for v in vias if v.GetNetname() in ("GND", "GND_F") and gap(v.GetPosition(), ground.GetPosition()) <= 3.3]
        for v in gone:
            b.Remove(v)
        said = f"all {len(gone)} ground vias within 3.3 mm of {cap.GetReference()}'s ground pad deleted ({cap.GetReference()} serves supply pin {pin})"
    elif name == "switch_no_heat_vias":
        switch = next(f for f in b.GetFootprints() if f.GetValue() == "IPB020N10N5LF")
        gone = under(switch)
        for v in gone:
            b.Remove(v)
        said = f"the {len(gone)} vias under the battery switch {switch.GetReference()} deleted"
    elif name == "no_heat_vias":
        gone = under(fets[0])
        for v in gone:
            b.Remove(v)
        said = f"the {len(gone)} vias under {fets[0].GetReference()} deleted"
    elif name == "island_removed":
        z = island(fets[0])
        b.Remove(z)
        said = f"the back copper island under {fets[0].GetReference()} (net {z.GetNetname()}) deleted; its vias are all still there"
    elif name == "island_unfilled":
        z = island(fets[0])
        z.UnFill()
        said = f"the back copper island under {fets[0].GetReference()} left as an outline with no copper poured in it; its vias are all still there"
    elif name == "heat_via_moat":
        # What happened on 2026-11-25. Then, KiCad's filler made the moat itself, because layout.py poured the copper
        # before rebuilding the board's connection data. That could not be made to happen again on a board loaded from
        # a file (three ways were tried: fresh vias, fresh islands, cleared ratsnest; the filler joined them every time),
        # so the same copper is made another way: bare board is forced out to 0.5 mm from each via's centre.
        every = [v for f in fets for v in under(f)]
        no_copper([ring(v, 0.5) for v in every])
        refill()
        said = (f"bare board forced out to 0.5 mm from the centre of each of the {len(every)} heat vias (0.2 mm beyond its copper ring) and the copper "
                f"poured again; every via is still there and every island is still on its net ({", ".join(sorted({island(f).GetNetname() for f in fets}))}); {poured(fets[0]):.1f} mm2 of copper is still poured under {fets[0].GetReference()}")
    elif name == "five_vias_moated":
        no_copper([ring(v, 0.5) for v in grid(fets[0])[:5]])
        refill()
        said = f"the same moat round only the first 5 vias of a column under {fets[0].GetReference()}, leaving {len(under(fets[0])) - 5} joined; all {len(under(fets[0]))} vias are still there"
    elif name in ("via_two_sides", "via_three_sides"):
        v = grid(fets[0])[len(grid(fets[0])) // 2]
        cuts = [box(v, 0.3, -0.25, 0.5, 0.25)] + ([box(v, -0.25, 0.3, 0.25, 0.5)] if name == "via_two_sides" else [])
        no_copper(cuts)
        refill()
        said = (f"the copper cut away on {len(cuts)} of the 4 sides of the middle via under {fets[0].GetReference()}, so it has copper on exactly {4 - len(cuts)} sides "
                f"(each cut also takes one side from the neighbouring via, which keeps three)")
    elif name == "via_spokes":
        before = poured(fets[0])
        no_copper([box(v, sx * 0.125, sy * 0.125, sx * 0.5, sy * 0.5) for v in under(fets[0]) for sx in (-1, 1) for sy in (-1, 1)])
        refill()
        said = (f"the copper between the {len(under(fets[0]))} vias under {fets[0].GetReference()} cut down to a lattice of 0.25 mm strips, one strip leaving each via on each "
                f"of its four sides; copper poured in that island went from {before:.1f} to {poured(fets[0]):.1f} mm2")
    elif name == "fet_pad_resized":
        pad = next(p for p in fets[0].Pads() if p.GetNumber() == "1")
        was = pad.GetSize()
        pad.SetSize(pcbnew.VECTOR2I(was.x + MM(0.1), was.y))
        said = f"pad 1 of {fets[0].GetReference()} made 0.1 mm longer ({mm(was.x):.3f} to {mm(pad.GetSize().x):.3f} mm); the other five MOSFETs untouched"
    elif name == "driver_pad_moved":
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("DRV8353"))
        pad = next(p for p in part.Pads() if p.GetNumber() == "49" and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu))
        pad.SetPosition(pad.GetPosition() + pcbnew.VECTOR2I(MM(0.1), 0))
        said = f"the centre pad of {part.GetReference()} moved 0.1 mm sideways; its 48 pins, heat vias and paste openings untouched"
    elif name == "maker_pads_moved":
        moved = []
        for prefix, number in (("ADS7038", "5"), ("SN74LVC1G66", "2"), ("ISO776", "9"), ("100u 80V EEHZS1K101UP", "1"), ("MBRA1H100T3G", "2"), ("SRN8040TA", "1"), ("SN74LVC1G14", "2"), ("TLV733", "2"), ("SN74LVC1G123", "2"), ("SN74LVC2G08", "2"), ("TCAN1044AV", "2"), ("LFE5U", "A2"), ("ECS-2520MV", "2"), ("TPD4E1U06", "2"), ("TPS2116", "2"), ("SN74LVC1G08", "2"), ("SN74LVC1G32", "2"), ("SN74LVC1G74", "2"), ("TPS2553", "2"), ("TPS62933", "2"), ("TLV62569", "2"), ("AM26LV3", "2"), ("ADS1220", "2"), ("LM339LV", "2"), ("UCC27524", "2"), ("24AA025E48", "2"), ("TPS4811", "2"), ("LM5164", "2"), ("CSD19538Q3A", "2"), ("ESD2CAN24", "2"), ("0456050", "2"), ("SRP4020TA", "2")):
            part = next(f for f in b.GetFootprints() if f.GetValue().startswith(prefix))
            pad = next(p for p in part.Pads() if p.GetNumber() == number)
            pad.SetPosition(pad.GetPosition() + pcbnew.VECTOR2I(0, MM(0.03)))
            moved.append(f"pad {number} of {part.GetReference()}")
        # the flash's check is of a different kind (its land must cover the lead's foot with 0.2 mm to spare), so its pad
        # is made 0.4 mm shorter at both ends where the others are moved 0.03 mm
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("W25Q32JV"))
        pad = next(p for p in part.Pads() if p.GetNumber() == "2")
        size = pad.GetSize()
        pad.SetSize(pcbnew.VECTOR2I(max(size.x, size.y) - MM(0.8), min(size.x, size.y)) if size.x > size.y else pcbnew.VECTOR2I(size.x, size.y - MM(0.8)))
        moved.append(f"pad 2 of {part.GetReference()} (the flash) made 0.8 mm shorter")
        # the USB bridge's check is of that kind too (FTDI gives no land pattern): one land made 0.3 mm shorter
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("FT232HQ"))
        pad = next(p for p in part.Pads() if p.GetNumber() == "5")
        size = pad.GetSize()
        pad.SetSize(pcbnew.VECTOR2I(size.x - MM(0.3), size.y) if size.x > size.y else pcbnew.VECTOR2I(size.x, size.y - MM(0.3)))
        moved.append(f"pad 5 of {part.GetReference()} (the USB bridge) made 0.3 mm shorter")
        said = f"{len(moved)} faults in one copy, one for each part's line: " + ", ".join(moved) + "; the others each moved 0.03 mm; every other pad untouched"
    elif name == "usb_socket_moved":
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("USB4105"))
        part.SetPosition(part.GetPosition() + pcbnew.VECTOR2I(0, MM(-0.5)))
        said = f"{part.GetReference()} (the USB-C socket) moved 0.5 mm in from the board's edge, tracks left where they were"
    elif name == "usb_pair_detour":
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("FT232HQ"))
        pad = next(p for p in part.Pads() if p.GetNumber() == "7")
        x, y = mm(pad.GetPosition().x), mm(pad.GetPosition().y)
        net = pad.GetNetname()
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(point(x, y)), t.SetEnd(point(x, y + 6.0)), t.SetWidth(MM(0.2)), t.SetLayer(pcbnew.B_Cu), t.SetNet(b.FindNet(net))
        b.Add(t)
        said = f"6 mm of track added to {net} (D+) on the back, starting under {part.GetReference()} pin 7, so D+ is 6 mm longer than D-"
    elif name == "usb_supply_thin":
        thinned = 0
        for t in tracks:
            if t.GetNetname().split("/")[-1] == "+5V_USB":
                t.SetWidth(MM(0.08))
                thinned += 1
        said = f"all {thinned} pieces of the cable's 5 V track (+5V_USB) made 0.08 mm wide"
    elif name == "usb_lines_crossed":
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("FT232HQ"))
        pads = {p.GetNumber(): p for p in part.Pads()}
        one, other = pads["14"].GetNet(), pads["15"].GetNet()
        pads["14"].SetNet(other), pads["15"].SetNet(one)
        said = f"{part.GetReference()}'s pins 14 and 15 (data out and data in) given each other's nets, as if the two data lines had been crossed"
    elif name == "osc_mirrored":
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("ECS-2520MV"))
        pads = {p.GetNumber(): p for p in part.Pads()}
        for one, other in (("1", "2"), ("4", "3")):
            pads[one].SetNumber(other), pads[other].SetNumber(one)
        said = f"{part.GetReference()}'s pad numbers mirrored left to right (1 with 2, 4 with 3), as if the view from below had been read as the view from above"
    elif name == "hv_track_close":
        # a short track of a logic net laid 0.4 mm (copper to copper) beside a high-side gate track: legal by the
        # board's ordinary 0.2 mm, too close by the 0.6 mm rule. A gate track, not a battery pad: a track laid beside
        # a pad inside the battery's copper area came back from KiCad on the battery's own net (seen 2026-11-28).
        def free(x1, y1, x2, y2):
            box = pcbnew.BOX2I(pcbnew.VECTOR2I(MM(min(x1, x2) - 0.35), MM(min(y1, y2) - 0.35)), pcbnew.VECTOR2I(MM(abs(x2 - x1) + 0.7), MM(abs(y2 - y1) + 0.7)))
            others = [t for t in b.GetTracks() if t is not hot and t.IsOnLayer(hot.GetLayer()) or t.GetClass() == "PCB_VIA"]
            return (not any(t.GetBoundingBox().Intersects(box) for t in others if t.GetStart() != hot.GetStart() or t.GetEnd() != hot.GetEnd())
                    and not any(p.GetBoundingBox().Intersects(box) for f in b.GetFootprints() for p in f.Pads()))
        done = None
        for hot in sorted((t for t in tracks if t.GetNetname().startswith("GH_")), key=lambda t: -t.GetLength()):
            x1, y1, x2, y2 = mm(hot.GetStart().x), mm(hot.GetStart().y), mm(hot.GetEnd().x), mm(hot.GetEnd().y)
            if mm(hot.GetLength()) < 1.5 or (abs(x1 - x2) > 0.001 and abs(y1 - y2) > 0.001):
                continue
            off = mm(hot.GetWidth()) / 2 + 0.4 + 0.1
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            for sign in (1, -1):
                line = (mx - 0.5, my + sign * off, mx + 0.5, my + sign * off) if abs(y1 - y2) < 0.001 else (mx + sign * off, my - 0.5, mx + sign * off, my + 0.5)
                if free(*line):
                    done = (hot, line)
                    break
            if done:
                break
        hot, line = done
        add_track(signals[0], *line, layer=hot.GetLayer())
        said = (f"a 1 mm track of {signals[0]}, 0.2 mm wide, laid beside a track of {hot.GetNetname()} at ({line[0]:.1f}, {line[1]:.1f}), 0.4 mm from it, copper to copper "
                f"(joined to nothing: the unrouted count is another line's business)")
    elif name == "hv_rule_gone":
        pathlib.Path(pcb_path).with_suffix(".kicad_dru").write_text("(version 1)\n")
        said = "the board's custom rule file emptied, so KiCad no longer knows the 0.6 mm rule (the board itself untouched)"
    elif name == "track_overlap":
        t = max((t for t in tracks if t.GetNetname() in signals and t.GetLayer() == pcbnew.F_Cu), key=lambda t: t.GetLength())
        twin = pcbnew.PCB_TRACK(b)
        twin.SetStart(t.GetStart()); twin.SetEnd(t.GetStart() + (t.GetEnd() - t.GetStart()) / 2)
        twin.SetWidth(t.GetWidth()); twin.SetLayer(t.GetLayer()); twin.SetNet(t.GetNet())
        b.Add(twin)
        said = f"a second piece of track laid over the first half of the longest front track ({t.GetNetname()}), same net and width"
    elif name == "amp_pad_moved":
        part = next(f for f in b.GetFootprints() if f.GetValue().startswith("INA240"))
        pad = next(p for p in part.Pads() if p.GetNumber() == "8")
        pad.SetPosition(pad.GetPosition() + pcbnew.VECTOR2I(MM(0.04), 0))
        said = f"pad 8 of {part.GetReference()} moved 0.04 mm sideways, to where KiCad's own TSSOP-8 puts it; its other seven pads untouched"
    elif name == "name_shown":
        part = b.FindFootprintByReference("U4")
        part.Reference().SetVisible(True)
        said = "the name of U4, hidden for want of a free place, printed again where it stands"
    elif name == "name_hidden":
        part = next(f for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()) if f.Reference().IsVisible())
        part.Reference().SetVisible(False)
        said = f"the printed name of {part.GetReference()} hidden"
    elif name == "stub_left":
        # A lead left behind by the fan-out: a short track that starts on a pad of its own net and ends in mid-air.
        # It must touch nothing else, or KiCad reports an error (a short) and not the warning this is after.
        t = max((t for t in tracks if t.GetNetname() in signals and t.GetLayer() == pcbnew.B_Cu), key=lambda t: t.GetLength())
        s, e = t.GetStart(), t.GetEnd()
        along = mm(t.GetLength())
        ux, uy = mm(e.x - s.x) / along, mm(e.y - s.y) / along
        cut_at = pcbnew.VECTOR2I(int(s.x + MM(ux * (along - 1.0))), int(s.y + MM(uy * (along - 1.0))))
        t.SetEnd(cut_at)
        said = (f"the last 1.0 mm of a {along:.1f} mm track of {t.GetNetname()} on the back removed, so the rest ends in mid-air "
                f"(this also leaves the net unconnected, which is another line's business)")
    elif name == "zone_unfilled":
        z = next(z for z in b.Zones() if z.GetNetname() == "+5V_F")
        z.UnFill()
        said = "the +5V_F supply plane left as an outline with no copper poured in it"
    elif name == "track_gone_no_pour":
        # The longest front signal track whose removal really changes the poured copper, found by trying each, longest
        # first, on a fresh copy in memory. Since the D2PAK board (2026-11-27) the longest of all runs in a strip that
        # new copper could not join to anything, so pouring again changed nothing there and the fault planted nothing.
        def front_ground(zones):
            return sum(z.GetFilledPolysList(pcbnew.F_Cu).Area() for z in zones) / 1e12
        chosen = None
        for cand in sorted((t for t in tracks if t.GetLayer() == pcbnew.F_Cu and t.GetNetname() in signals), key=lambda t: -t.GetLength())[:8]:
            trial = pcbnew.LoadBoard(str(pcb_path))
            every = list(trial.Zones())
            ground = [z for z in every if z.GetNetname() == "GND" and z.IsOnLayer(pcbnew.F_Cu)]
            before = front_ground(ground)
            # moved to a drawing layer rather than removed: the copper is gone just the same, and KiCad 9's Python
            # module hands back untyped objects once an item has been removed from a board
            next(u for u in trial.GetTracks() if u.m_Uuid.AsString() == cand.m_Uuid.AsString()).SetLayer(pcbnew.Dwgs_User)
            trial.BuildConnectivity()
            pcbnew.ZONE_FILLER(trial).Fill(every)
            if front_ground(ground) - before > 0.5:
                chosen = cand
                break
        t = chosen
        b.Remove(t)
        said = (f"a {mm(t.GetLength()):.1f} mm front track of {t.GetNetname()} deleted (the longest whose removal changes the poured ground) and the copper "
                f"areas NOT poured again, so the saved copper still has the track's channel in it")
    elif name == "power_caps":
        cap = b.FindFootprintByReference("C15")
        cap.SetPosition(cap.GetPosition() + pcbnew.VECTOR2I(0, MM(8)))
        bus = b.FindFootprintByReference("C1")
        ground = next(p for p in bus.Pads() if p.GetNetname() == "GND")
        gone = [v for v in vias if v.GetNetname() == "GND" and gap(v.GetPosition(), ground.GetPosition()) <= 3.3]
        for v in gone:
            b.Remove(v)
        said = (f"TWO faults in one copy, at opposite ends of the board: C15 (a gate driver capacitor) moved 8 mm from its pin without re-routing; "
                f"and all {len(gone)} ground vias within 3.3 mm of bus capacitor C1's ground pad deleted")
    elif name == "heat_front_inner_spokes":
        high = next(f for f in fets if any(p.GetNetname() == "VBUS" and p.GetNumber() == "2" for p in f.Pads()))
        low = next(f for f in fets if f is not high and not any(p.GetNetname() == "VBUS" and p.GetNumber() == "2" for p in f.Pads()))
        v = grid(high)[len(grid(high)) // 2]
        no_copper([ring(v, 0.5)], pcbnew.In2_Cu)
        # the front: the pad itself is the copper, so the via is moved to the pad's corner, where most of its ring hangs over the edge
        box_ = max(low.Pads(), key=lambda p: p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight()).GetBoundingBox()
        w = grid(low)[0]
        w.SetPosition(pcbnew.VECTOR2I(box_.GetLeft() + MM(0.01), box_.GetTop() + MM(0.01)))
        no_copper([ring(w, 0.6)], pcbnew.F_Cu)
        refill()
        zones = [z for z in b.Zones() if z.GetNetname() == "VBUS"]
        for z in zones:
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        said = (f"THREE faults in one copy: bare board forced round the middle via under {high.GetReference()} on the supply plane (In2.Cu) only; one via under "
                f"{low.GetReference()} moved to the very corner of its drain pad, with no front copper beyond the pad; copper poured again; and then the "
                f"{len(zones)} VBUS copper areas SET to join pads by spokes (thermal relief), without pouring again")
    elif name == "power_copper":
        # the low-side MOSFETs (source pads on ground since 2026-11-27): their ground vias
        lows = [f for f in fets if any(p.GetNetname() == "GND" for p in f.Pads())]
        gone = 0
        for f in lows:
            pad = next(p for p in f.Pads() if p.GetNetname() == "GND")
            for v in sorted((v for v in vias if v.GetNetname() == "GND"), key=lambda v: gap(v.GetPosition(), pad.GetPosition()))[:4]:
                b.Remove(v)
                gone += 1
        shunts = lows
        # island A on the back: a strip 7.2 mm wide round x = 27. Bare board across all but its last 0.6 mm, for 2 mm of its length.
        fet = next(f for f in fets if any(p.GetNetname() == "PH_A" and p.GetNumber() == "2" for p in f.Pads()))
        x = mm(fet.GetPosition().x)
        y = mm(fet.GetPosition().y) - 6.3                # the low-side MOSFET is below the shunt since 2026-11-27: up the island, past the ground vias' bulge
        slot = [(MM(x - 7.0), MM(y)), (MM(x + 3.0), MM(y)), (MM(x + 3.0), MM(y + 2.0)), (MM(x - 7.0), MM(y + 2.0))]
        no_copper([slot])
        # the ground layer: a slit from the top edge to 0.5 mm short of the bottom of the plane, between the battery pads and the half-bridges
        bottom = mm(b.GetBoardEdgesBoundingBox().GetBottom()) - 1.0
        slit = [(MM(20.0), MM(0.0)), (MM(20.4), MM(0.0)), (MM(20.4), MM(bottom)), (MM(20.0), MM(bottom))]
        no_copper([slit], pcbnew.In1_Cu)
        refill()
        said = (f"THREE faults in one copy, on different layers: the 4 ground vias nearest each of the {len(shunts)} low-side MOSFETs' source pads deleted ({gone} vias); "
                f"island A on the back cut across at y = {y:.1f} to {y + 2:.1f} mm, leaving at most 0.6 mm of its 7.2 mm; and the ground layer slit from the top "
                f"edge down to y = {bottom:.1f} mm at x = 20 mm, between the battery pads and the half-bridges; copper poured again")
    elif name in ("sense_pairs", "sense_track_moved"):
        shunts = sorted((f for f in b.GetFootprints() if "0.5m" in f.GetValue() and any(p.GetNetname().startswith("MOT_") for p in f.Pads())), key=lambda f: f.GetPosition().x)

        def fingers(f):
            """The shunt's two small sense pads (everything but its two solder pads), positive side first."""
            return sorted(sorted(f.Pads(), key=lambda p: -p.GetBoundingBox().GetWidth() * p.GetBoundingBox().GetHeight())[2:], key=lambda p: p.GetPosition().y)

        if name == "sense_track_moved":
            pad = fingers(shunts[0])[0]
            first = next(t for t in tracks if t.GetNetname() == pad.GetNetname() and (pad.HitTest(t.GetStart()) or pad.HitTest(t.GetEnd())))
            if pad.HitTest(first.GetStart()):
                first.SetStart(first.GetStart() + pcbnew.VECTOR2I(MM(0.5), 0))
            else:
                first.SetEnd(first.GetEnd() + pcbnew.VECTOR2I(MM(0.5), 0))
            said = (f"the end of the {pad.GetNetname()} track that sat on {shunts[0].GetReference()}'s sense pad moved 0.5 mm sideways, off the pad and away from the middle "
                    f"of the solder pad's inner edge; the pad itself not touched")
        else:
            a, b_, c = shunts
            pa, pc = fingers(a)[0], fingers(c)[1]
            for pad in (pa, pc):
                pad.SetPosition(pad.GetPosition() + pcbnew.VECTOR2I(MM(0.5), 0))
            # the spur goes on the longer track of the pair, so that it adds to the difference there already is
            net = max((p.GetNetname() for p in fingers(b_)), key=lambda n: sum(mm(t.GetLength()) for t in tracks if t.GetNetname() == n))
            x, y = mm(b_.GetPosition().x), mm(b_.GetPosition().y)
            add_track(net, x, y + 0.65, x + 6.0, y + 0.65)
            said = (f"THREE faults in one copy, one for each phase's line: {a.GetReference()}'s sense pad on {pa.GetNetname()} moved 0.5 mm sideways (take-off distance); "
                    f"a 6 mm spur added to {net} at {b_.GetReference()}, the longer track of its pair, which is now 6 mm longer still (pair mismatch); "
                    f"{c.GetReference()}'s sense pad on {pc.GetNetname()} moved 0.5 mm sideways (take-off distance, the other pad of the pair)")
    elif name in ("bulk_via_tracks", "bulk_can_moved", "bulk_can_removed"):
        # the cans and the high-side MOSFETs, found the way check.py section 4b finds them
        cans = [f for f in b.GetFootprints() if "EEHZS1K101U" in f.GetValue()]
        high = [f for f in fets if any(p.GetNetname() == "VBUS" for p in f.Pads())]
        away = lambda f: min(gap(f.GetPosition(), q.GetPosition()) for q in high)
        cans.sort(key=away)
        near, far = cans[0], cans[-1]
        if name == "bulk_can_removed":
            # conditions 'count as recorded', 'shortfall as recorded' and 'ripple per can within the limit'
            b.Remove(near)
            said = (f"bulk capacitor {near.GetReference()} (the can nearest a high-side MOSFET, {away(near):.1f} mm) taken off the board, its vias and tracks left; "
                    f"{len(cans) - 1} cans remain and the farthest, {far.GetReference()}, is untouched")
        elif name == "bulk_via_tracks":
            # condition 'four vias per pad joined to the pad'. The pad may have more than four, so one track is not
            # always enough: the via-to-pad tracks are deleted one via at a time until three joined vias are left.
            pad = next(p for p in near.Pads() if p.GetNetname() in ("VBUS", "GND"))
            shape = pad.GetEffectivePolygon(pcbnew.F_Cu, pcbnew.ERROR_INSIDE)
            links = {}                                       # via position -> the front tracks joining that via to the pad
            for v in vias:
                if v.GetNetname() == pad.GetNetname() and gap(v.GetPosition(), pad.GetPosition()) <= 3.0:
                    s = v.GetPosition()
                    found = [t for t in tracks if t.GetLayer() == pcbnew.F_Cu and t.GetNetname() == pad.GetNetname() and (
                        (gap(t.GetStart(), s) < 0.01 and shape.Contains(t.GetEnd())) or (gap(t.GetEnd(), s) < 0.01 and shape.Contains(t.GetStart())))]
                    if found:
                        links[(s.x, s.y)] = found
            cut = list(links.values())[:len(links) - 3]
            for found in cut:
                for t in found:
                    b.Remove(t)
            said = (f"pad {pad.GetNumber()} ({pad.GetNetname()}) of bulk capacitor {near.GetReference()} had {len(links)} vias joined to it by a front track; the "
                    f"{sum(len(f) for f in cut)} track(s) of {len(cut)} of them deleted, leaving 3 (every via stays, and no can is moved)")
        else:
            # condition 'farthest can as recorded': the farthest can moved 3 mm straight away from its nearest high-side MOSFET
            q = min(high, key=lambda q: gap(far.GetPosition(), q.GetPosition()))
            was = away(far)
            dx, dy = far.GetPosition().x - q.GetPosition().x, far.GetPosition().y - q.GetPosition().y
            scale = MM(3.0) / math.hypot(dx, dy)
            far.SetPosition(pcbnew.VECTOR2I(int(far.GetPosition().x + dx * scale), int(far.GetPosition().y + dy * scale)))
            said = (f"the farthest bulk capacitor, {far.GetReference()}, moved 3 mm straight away from {q.GetReference()}, from {was:.1f} to {away(far):.1f} mm "
                    f"(its vias and tracks are left behind, so its own pads are expected in the list as well)")
    else:
        raise SystemExit(f"no such fault: {name}")
    pcbnew.SaveBoard(str(pcb_path), b)
    return said


# ------------------------------------------------------------------ the driver

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_case(name, folder):
    """Make one damaged copy and run its check.py. Returns (name, what was planted, check.py's lines, error text)."""
    copy = folder / name / "board" / "channel"
    shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("out", "__pycache__", "*.pyc"))
    for shared in ("sim", "docs", "tools"):                  # check.py reads these by relative path; they are not changed
        os.symlink(ROOT / shared, folder / name / shared)
    if (copy / "check.py").read_bytes() != (HERE / "check.py").read_bytes():
        return name, "", [], "the copy of check.py differs from the real one"
    env = dict(os.environ)
    if name in TOOL_FAULTS:
        body, planted = TOOL_FAULTS[name]
        real = shutil.which("kicad-cli")
        stand_in = folder / name / "bin" / "kicad-cli"
        stand_in.parent.mkdir()
        stand_in.write_text('#!/bin/sh\ncase " $* " in *" drc "*) ' + body.format(pcb=copy / "kicad" / "channel.kicad_pcb") + f';; esac\nexec "{real}" "$@"\n')
        stand_in.chmod(0o755)
        env["PATH"] = f"{stand_in.parent}{os.pathsep}{env['PATH']}"
    elif name in TEXT_FAULTS:
        file, old, new, planted = TEXT_FAULTS[name]
        text = (copy / file).read_text()
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        marks = [f"\0{i}\0" for i in range(len(pairs))]          # two steps, so that a pair of edits can swap two pieces of text
        for (old, new), mark in zip(pairs, marks):
            if text.count(old) != 1:
                return name, planted, [], f"could not plant: expected to find {old!r} exactly once in {file}, found it {text.count(old)} times"
            text = text.replace(old, mark)
        for (old, new), mark in zip(pairs, marks):
            text = text.replace(mark, new)
        (copy / file).write_text(text)
    else:
        run = subprocess.run([sys.executable, str(HERE / "planted.py"), "--plant", name, str(copy / "kicad" / "channel.kicad_pcb")],
                             capture_output=True, text=True, timeout=300)
        if run.returncode:
            return name, "", [], "could not plant: " + run.stderr.strip()[-400:]
        # KiCad's Python layer may print its own warnings onto the same line first ("swig/python detected a memory
        # leak", once per via deleted: 90 of them under a D2PAK), so the sentence is looked for anywhere in a line.
        planted = next((line.split("PLANTED: ", 1)[1] for line in run.stdout.splitlines() if "PLANTED: " in line), None)
        if planted is None:
            return name, "", [], "could not plant: no PLANTED line in " + run.stdout.strip()[-300:]
    run = subprocess.run([sys.executable, str(copy / "check.py")], capture_output=True, text=True, timeout=600, env=env)
    lines = [line.strip() for line in run.stdout.splitlines() if line.strip().startswith(("PASS", "FAIL"))]
    return name, planted, lines, "" if lines else "check.py printed nothing: " + run.stderr.strip()[-400:]


def find(lines, key):
    """The check line carrying this piece of text, or None."""
    return next((line for line in lines if key in line), None)


def main(wanted):
    began = time.time()
    before = [sha(f) for f in REAL_FILES]
    faults = [n for n in EXPECT if not wanted or n in wanted]
    probes = [n for n in PROBES if not wanted or n in wanted]
    names = CONTROLS + faults + probes
    unknown = set(wanted) - set(EXPECT) - set(PROBES)
    if unknown:
        raise SystemExit(f"no such fault: {', '.join(sorted(unknown))}. Known: {', '.join(list(EXPECT) + list(PROBES))}")
    with tempfile.TemporaryDirectory(prefix="planted-") as folder:
        with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
            results = {r[0]: r for r in pool.map(lambda n: run_case(n, pathlib.Path(folder)), names)}
    ok = True

    print("1. Controls: copies with no fault must pass every line")
    for name in CONTROLS:
        _, planted, lines, error = results[name]
        failed = [line for line in lines if line.startswith("FAIL")]
        good = not error and not failed and len(lines) > 0
        ok &= good
        print(f"  {'PASS' if good else 'FAIL'}  {name}: planted {planted or '?'}; check.py printed {len(lines) - len(failed)} PASS and {len(failed)} FAIL" + (f"; {error}" if error else ""))
        for line in failed:
            print("          " + line[:200])
    control = results["control"][2]
    unlisted = [line for line in control if not any(key in line for key in LINES)]
    missing = [key for key in LINES if not find(control, key)]

    print("2. Each fault, and whether the line meant to catch it said FAIL")
    shown = {}                 # line key -> (fault, planted, the FAIL line)
    stops_shown = 0
    weak = []
    for name in faults:
        _, planted, lines, error = results[name]
        if error:
            ok = False
            print(f"  FAIL  {name}: {error}")
            continue
        if name in STOPS:
            text, never = STOPS[name]
            line = find(lines, text)
            good = bool(line) and line.startswith("FAIL") and not find(lines, never) and not any(l.startswith("PASS") for l in lines[lines.index(line):])
            ok &= good
            stops_shown += good
            print(f"  {'PASS' if good else 'FAIL'}  {name}: planted: {planted}\n          check.py {'stopped, saying' if good else 'did NOT stop as it should; it said'}: "
                  f"{(line or 'nothing of the kind')[:200]}" + (f" (and printed none of the {len(control) - len(lines) + 1} lines that would have followed)" if good else ""))
            continue
        if len(EXPECT[name]) > 1:
            print(f"        {name}: this ONE fault is meant to turn {len(EXPECT[name])} lines to FAIL; each is listed")
        for key in EXPECT[name]:
            line = find(lines, key)
            must, must_not = MUST_SAY.get(name, ([], []))
            if line and line.startswith("FAIL") and (find(control, key) or "").startswith("PASS") and all(m in line for m in must) and not any(m in line for m in must_not):
                shown.setdefault(key, (name, planted, line))
                print(f"  PASS  {name}: planted: {planted}\n          check.py said: {line[:230 if name not in MUST_SAY else 600]}")
            else:
                ok = False
                weak.append((name, key, planted, line))
                print(f"  FAIL  {name}: planted: {planted}\n          check.py STILL said: {(line or 'nothing: the line is missing')[:230 if name not in MUST_SAY else 600]}"
                      + (f"\n          (it had to carry all of {must} and none of {must_not})" if name in MUST_SAY else ""))
        others = [line for line in lines if line.startswith("FAIL") and not any(key in line for key in EXPECT[name])]
        if others:
            print("          also turned to FAIL: " + "; ".join(line[6:].split(":")[0][:50] for line in others))
        for key in SHOW.get(name, []):
            print(f"          and moved: {(find(lines, key) or 'line missing')[:150]}\n"
                  f"             it was: {(find(control, key) or 'line missing')[:150]}")

    print("2b. Probes: what does the line say? No verdict is required; read the answers")
    for name in probes:
        _, planted, lines, error = results[name]
        key, question = PROBES[name]
        print(f"        {name}: {question}\n          planted: {planted or error}\n          check.py said: {(find(lines, key) or 'nothing: the line is missing')[:230]}")

    print("3. Every PASS line of check.py: shown able to fail?")
    for key in LINES:
        if key in shown:
            print(f"  PASS  can fail: \"{key}\" (fault: {shown[key][0]})")
    not_shown = [key for key in LINES if key not in shown and (not wanted or key in missing)]
    if wanted:
        print(f"        (only {', '.join(wanted)} planted this time, so the other lines were not tried)")
    for key in not_shown:
        ok = False
        print(f"  FAIL  NOT SHOWN ABLE TO FAIL: \"{key}\"" + (" (check.py no longer prints this line: update LINES in planted.py)" if key in missing else ""))
    for line in unlisted:
        ok = False
        print(f"  FAIL  NOT SHOWN ABLE TO FAIL: check.py prints a line planted.py has no fault for: {line[:120]}")
    for name, key, planted, line in weak:
        print(f"  FAIL  WEAK CHECK: \"{key}\" did not object to: {planted} (fault: {name})")

    print("4. The real board")
    after = [sha(f) for f in REAL_FILES]
    same = before == after
    ok &= same
    print(f"  {'PASS' if same else 'FAIL'}  the files in kicad/ have the same checksums as before (board file sha256 {after[0][:16]}...)")
    print(f"        {len(shown)} of {len(LINES)} lines shown able to fail, {stops_shown} of {len([n for n in faults if n in STOPS])} stops shown to stop, {len(faults)} faults and {len(probes)} probes planted, {time.time() - began:.0f} s"
          + ("" if time.time() - began < 90 else "  (OVER the 90 s this is meant to stay under: not a failure, but say so)"))
    print("        Not covered: whether each check catches EVERY fault of its kind. One fault per condition is planted, no more.")
    return ok


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--plant":
        os.dup2(os.open(os.devnull, os.O_WRONLY), 2)          # silence KiCad's start-up chatter
        print("PLANTED: " + board_fault(sys.argv[2], pathlib.Path(sys.argv[3])), flush=True)
        # Leave at once, without Python's usual tidy-up. KiCad's module sometimes crashes while it is being torn
        # down after items were removed from a board (seen 2026-11-25: deleting 25 vias, board already saved, then
        # "Segmentation fault" on the way out). The board is saved and reported by now, so nothing is lost.
        sys.stderr.flush()
        os._exit(0)
        sys.exit(0)
    sys.exit(0 if main(sys.argv[1:]) else 1)
