#!/usr/bin/env python3
"""Re-check the claims in README.md against the schematic PDF.

What this covers: that the file is the one that was reviewed, and that the
part numbers and values the README relies on appear on the stated sheet
the stated number of times.

What it does not cover: how those parts are wired together. Connections
were read by eye from the rendered pages and are not machine-checked.
"""
import hashlib
import pathlib
import subprocess
import sys
from collections import Counter

HERE = pathlib.Path(__file__).parent
PDF = HERE / "VESC_6_mk5.pdf"
SHA256 = "4e59bcbb610b8fcc1bbacc6380fab8409e1b0e43d14ac4b46cd13ab7444dc3bf"

# (sheet, label, expected count, what the README says about it)
CLAIMS = [
    (6, "IRF7749", 6, "six MOSFETs, two per phase"),
    (6, "4.7R", 6, "one gate resistor per MOSFET"),
    (6, "0.0005R", 3, "a 0.5 milliohm shunt on each phase"),
    (6, "AD8418", 3, "one current-sense amplifier per shunt"),
    (6, "1n", 3, "fixed current filter capacitor per phase"),
    (6, "15n", 3, "switchable current filter capacitor per phase"),
    (6, "MC74VHC1GT66", 3, "analog switch for each current filter"),
    (6, "680u_63V", 2, "two bulk bus capacitors"),
    (6, "4.7u_100V", 6, "two ceramic bus capacitors per leg"),
    (4, "DRV8301", 1, "a single three-phase gate driver chip"),
    (4, "220n", 3, "one bootstrap capacitor per phase"),
    (4, "39k", 4, "divider top resistors: three phases plus the bus"),
    (4, "2k2", 4, "divider bottom resistors: three phases plus the bus"),
    (4, "MC74VHC1GT66", 3, "analog switch for each phase-voltage filter"),
    (4, "TC2117", 1, "linear regulator for the logic rail"),
    (3, "STM32F40X_LQFP64", 1, "the microcontroller"),
    (2, "TJA1051TK3", 1, "CAN transceiver"),
    (5, "BMI160", 1, "motion sensor"),
    (1, "NRF51822-TY_EYSGJNZWY", 1, "Bluetooth radio module"),
]

ok = True

digest = hashlib.sha256(PDF.read_bytes()).hexdigest()
same = digest == SHA256
ok &= same
print(f"{'PASS' if same else 'FAIL'}  file is the reviewed copy (SHA-256 matches)")

pages = {}
for sheet, label, expected, meaning in CLAIMS:
    if sheet not in pages:
        text = subprocess.run(
            ["pdftotext", "-f", str(sheet), "-l", str(sheet), "-layout", str(PDF), "-"],
            check=True, capture_output=True, text=True,
        ).stdout
        pages[sheet] = Counter(text.split())
    found = pages[sheet][label]
    passed = found == expected
    ok &= passed
    print(f"{'PASS' if passed else 'FAIL'}  sheet {sheet}: {label:22s} x{found} (expected {expected})  {meaning}")

sys.exit(0 if ok else 1)
