#!/usr/bin/env python3
"""Can every line of blocks.py fail? Plant a fault for each and see. Fast: about a minute.

planted.py does this for check.py as a whole, by damaging a copy of the board and running all of check.py on it. That
takes most of an hour since 2026-11-29, and it has no fault for the lines added that day (../STATUS.md). The audit of
2026-12-06 (../reviews/full-audit-2026-12-06.md, 3) found a real fault sitting under a PASS in blocks.py. So this
script does the same job for blocks.py alone, which needs no board: each fault is a change of a few characters in a
COPY of circuit.py (or, for a line that rests only on figures typed in blocks.py, in a copy of blocks.py), and
blocks.py is run on the copy. The project's own files are not touched.

For every PASS line blocks.py prints on the real circuit, at least one planted fault must turn that line to FAIL.
A line no fault could turn is listed as NOT SHOWN ABLE TO FAIL, and the script fails.

What this does NOT show: that a line catches every fault of its kind (one fault shows it can say FAIL, not that it
always will); that the limits are right; anything about the board. A fault usually turns several lines at once (one
wrong resistor moves every figure that uses it): only the named line is required.

Usage: python3 planted_sums.py
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent

# (the line's label: its text up to the first colon; which file is changed; old text; new text; what the fault is)
C, B = "circuit.py", "blocks.py"
FAULTS = [
    ("fuse", C, '"0456050.DRSDE 50A 80VDC"', '"0456040.DRSDE 40A 80VDC"', "a 40 A fuse"),
    ("reverse-battery MOSFET's gate", C, 'by_name={"A": "GND", "K": "REV_GATE", "NC": None}', 'by_name={"A": "GND", "K": "REV_X", "NC": None}', "the gate's Zener diode not on the gate"),
    ("the gate's Zener diode", C, 'R("entry", "1M", "BATT_F", "REV_GATE"', 'R("entry", "100k", "BATT_F", "REV_GATE"', "the gate divider's upper resistor 100 kohm"),
    ("drawn from a full battery with the board off", C, 'R("entry", "1M", "BATT_F", "REV_GATE"', 'R("entry", "100k", "BATT_F", "REV_GATE"', "the gate divider's upper resistor 100 kohm"),
    ("gentle start", C, 'C("entry", "47n 100V", "SW_SLEW", "GND"', 'C("entry", "4.7n 100V", "SW_SLEW", "GND"', "the gentle start's capacitor ten times smaller"),
    ("switch gate drive", C, 'C("entry", "1u 25V", "SW_BST", "VBUS"', 'C("entry", "100n 25V", "SW_BST", "VBUS"', "a 100 nF boost capacitor"),
    ("battery switch trips", C, 'R("entry", "31.6k", "SW_IWRN", "GND"', 'R("entry", "50k", "SW_IWRN", "GND"', "the timed trip at 48 A, under the 60 A peak"),
    ("battery current monitor", C, 'R("entry", "8.87k", "IMON", "GND"', 'R("entry", "12k", "IMON", "GND"', "the monitor's resistor 12 kohm"),
    ("power button, ON_REQ", C, 'R("entry", "300k", "BTN_LO", "ON_REQ"', 'R("entry", "620k", "BTN_LO", "ON_REQ"', "the button's divider back to 620 kohm"),
    ("power button, read by the FPGA", C, 'R("entry", "560k", "BTN_LO", "BTN_DIV"', 'R("entry", "1M", "BTN_LO", "BTN_DIV"', "the button's second divider 1 Mohm"),
    ("power hold", C, '"Y": "HOLD_OUT"', '"Y": "ON_REQ"', "the hold gate joined straight to ON_REQ"),
    ("regulator outputs", C, 'R("supply", "120k", "BK11_FB", "GND"', 'R("supply", "100k", "BK11_FB", "GND"', "the core rail set to 1.2 V"),
    ("12 V regulator", C, 'R("supply", "100k", "BK12_RON", "GND"', 'R("supply", "50k", "BK12_RON", "GND"', "the 12 V regulator at 600 kHz"),
    ("loads", B, '("ECP5 core, working: allowance", 0.40, "allowance")', '("ECP5 core, working: allowance", 2.40, "allowance")', "the FPGA's core taken to draw 2.4 A (a figure typed in blocks.py)"),
    ("on the USB cable alone, sensors off", B, 'EFF = 0.85 ', 'EFF = 0.50 ', "every regulator taken as 50 % efficient (a figure typed in blocks.py)"),
    ("order", C, 'by_name={"VIN": "+5V", "EN": "PG_3V3", "GND": "GND", "SW": "BK11_SW"', 'by_name={"VIN": "+5V", "EN": "+5V", "GND": "GND", "SW": "BK11_SW"', "the 1.1 V regulator started by the 5 V rail, not by the 3.3 V rail's power-good"),
    ("5 V switch-over", C, 'R("supply", "300k", "+5V_USB", "MUX5_PR1"', 'R("supply", "200k", "+5V_USB", "MUX5_PR1"', "the switch-over's threshold divider changed"),
    ("sensor supply limit", C, 'R("supply", "47.5k 1%", "SENS_ILIM", "GND"', 'R("supply", "100k 1%", "SENS_ILIM", "GND"', "the sensor supply limited to about 230 mA"),
    ("chopper", C, 'R("chopper", "10.5k", "OV_REF", "GND"', 'R("chopper", "12k", "OV_REF", "GND"', "the brake resistor's switch-on level raised"),
    ("chopper MOSFET with a 4 ohm resistor (an example; the resistor is not chosen)", B, 'r_on = 2.7e-3 ', 'r_on = 27e-3 ', "the MOSFET's resistance ten times higher (a figure typed in blocks.py)"),
    ("trip levels", C, 'R("trip", "18.7k", "OC_HI_REF", "OC_LO_REF"', 'R("trip", "10k", "OC_HI_REF", "OC_LO_REF"', "the trip at +-55 A"),
    ("the joined comparator outputs", C, 'R("trip", "3.3k", "+3V3", "OC_N"', 'R("trip", "1k", "+3V3", "OC_N"', "a 1 kohm pull-up on the overcurrent line"),
    ("from a fault to the gate driver's output", C, 'f"INH{p}": f"DRV_INH_{p}", f"INL{p}": f"DRV_INL_{p}"', 'f"INH{p}": f"INH_{p}", f"INL{p}": f"INL_{p}"', "the gate driver's commands straight from the FPGA"),
    ("encoder input, jumper cut (single-ended)", C, 'R("encoder", "120", f"ENC{port}_{sig}T", n_net', 'R("encoder", "100", f"ENC{port}_{sig}T", n_net', "100 ohm encoder terminations"),
    ("Hall and limit inputs", C, 'C("encoder", "1n", f"HALL_{h}_F", "GND"', 'C("encoder", "10n", f"HALL_{h}_F", "GND"', "10 nF on the Hall lines"),
    ("force bridge filter", C, 'C("sensors", "10n C0G", "BRIDGE_P", "BRIDGE_N"', 'C("sensors", "1u C0G", "BRIDGE_P", "BRIDGE_N"', "1 uF across the force bridge's signal pair"),
    ("every FPGA ball another chip drives is in bank 0, 1 or 8, which may be driven before the core is up (FPGA-DS-02012 p52 section 3.6)", C,
     '"A12": "TRIP", ', '"A12": "CAN_TX", ', "CAN_TX and TRIP swapped: the latch's output on a side-bank ball"),
    ("hardware over-voltage trip", C, 'R("trip", "12.1k", "OV_TRIP_REF", "GND"', 'R("trip", "13.7k", "OV_TRIP_REF", "GND"', "the over-voltage trip at 63.7 V"),
    ("what the trip leaves room for", C, 'BULK_CAPS = 6', 'BULK_CAPS = 2', "two bulk capacitors"),
    ("voltage readings", C, 'R("sense", "3.3k", "VBUS_SENSE", "GND"', 'R("sense", "5.1k", "VBUS_SENSE", "GND"', "the bus divider's full scale 55 V"),
    ("sensor lines and the FPGA", C, '"A": f"HALL_{h}_F", "Y": f"HALL_{h}_N"', '"A": f"HALL_{h}_X", "Y": f"HALL_{h}_Y"', "the Hall inverters taken out of the lines"),
    ("USB bridge's oscillator", C, '"Tri-state": "USB_POWERED"', '"Tri-state": "+3V3"', "the bridge oscillator always on"),
    ("converters' reference (their AVDD pins)", C, 'adc = {"AVDD": "+3V3_ADC"', 'adc = {"AVDD": "+3V3"', "the converters' reference on the 3.3 V rail"),
    ("current reading", C, 'R("trip", "10k", "+3V3", "OC_HI_REF"', 'R("trip", "1k", "+3V3", "OC_HI_REF"', "the upper trip level at 3.19 V, outside the amplifier's swing"),
    ("CAN connectors", C, 'FP["gh5"], note=f"CAN connector {i}"', 'FP["hdr5"], note=f"CAN connector {i}"', "plain pin headers for CAN"),
    ("fuse heat at 30 A", B, 'FUSE_COLD, FUSE_DROP = 1.05e-3, 0.115', 'FUSE_COLD, FUSE_DROP = 2.05e-3, 0.115', "the fuse's resistance typed wrongly (a figure typed in blocks.py)"),
]
# the second half of two faults that need two changes at once
ALSO = {"power hold": [(C, 'by_name={"A": "HOLD_OUT", "K": "ON_REQ", "NC": None}', 'by_name={"A": "HOLD_X", "K": "HOLD_Y", "NC": None}')],
        "sensor lines and the FPGA": [(C, 'f"HALL_{h}_IN", f"HALL_{h}_F", note=f"Hall {h} series"', 'f"HALL_{h}_IN", f"HALL_{h}_N", note=f"Hall {h} series"')],
        "every FPGA ball another chip drives is in bank 0, 1 or 8, which may be driven before the core is up (FPGA-DS-02012 p52 section 3.6)":
            [(C, '"R1": "CAN_TX", ', '"R1": "TRIP", ')]}


def labels(text, word):
    return {line.split(word, 1)[1].strip().split(":", 1)[0] for line in text.splitlines() if line.strip().startswith(word)}


def run(edits):
    """Run blocks.py on a copy with these (file, old, new) changes. Returns (labels that FAIL, stderr tail, missing texts)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for name in ("circuit.py", "blocks.py", "schlib.py"):
            shutil.copy(HERE / name, tmp / name)
        shutil.copytree(HERE / "pins", tmp / "pins")
        missing = []
        for name, old, new in edits:
            text = (tmp / name).read_text()
            if old not in text:
                missing.append(old[:60])
            (tmp / name).write_text(text.replace(old, new))
        done = subprocess.run([sys.executable, str(tmp / "blocks.py")], capture_output=True, text=True, timeout=300)
    return labels(done.stdout, "FAIL"), labels(done.stdout, "PASS"), done.stderr[-300:], missing


def main():
    ok = True
    failing, passing, err, _ = run([])
    if failing or err.strip():
        print(f"  FAIL  control: blocks.py on an untouched copy must pass every line; it fails {sorted(failing)} {err}")
        return 1
    print(f"  PASS  control: blocks.py on an untouched copy passes all {len(passing)} lines")
    shown = set()
    for label, name, old, new, what in FAULTS:
        failed, _, err, missing = run([(name, old, new)] + ALSO.get(label, []))
        if missing:
            ok = False
            print(f"  FAIL  {label}: the text to change is not in {name} any more ({missing}); this fault is out of date")
        elif label in failed:
            shown.add(label)
            print(f"  PASS  {label}: fails with {what}" + (f" (and {len(failed) - 1} other line(s))" if len(failed) > 1 else ""))
        else:
            ok = False
            print(f"  FAIL  {label}: did NOT fail with {what}; lines that did: {sorted(failed) or 'none'} {err}")
    never = sorted(passing - shown)
    for label in never:
        ok = False
        print(f"  FAIL  NOT SHOWN ABLE TO FAIL: {label}")
    print(f"        {len(shown)} of blocks.py's {len(passing)} lines shown able to fail, by {len(FAULTS)} planted faults")
    print("        Not covered: check.py's other lines (planted.py, which is out of date: ../STATUS.md); failsafe.py and usbpower.py.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
