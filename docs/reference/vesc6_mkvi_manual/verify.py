#!/usr/bin/env python3
"""Re-check the claims in README.md against Trampa's VESC 6 MkVI manual.

The PDF stores its text as drawn shapes, not as characters, so the text
cannot simply be extracted. This script renders each page to an image and
reads it back with Tesseract, a text-recognition (OCR) program.

What this covers: that the file is the one that was reviewed, that it has
the stated number of pages, and that the phrases the README relies on can
be read on the stated page. It also redoes the README's arithmetic.

What it does not cover: the drawings. The wiring diagrams and connector
pin order were read by eye. And the manual is the seller's description of
the product, so a phrase being present says nothing about whether the
product behaves that way.
"""
import concurrent.futures
import hashlib
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).parent
PDF = HERE / "../vesc6_open_hardware/Published Schematics/V6mk6.pdf"
SHA256 = "bbcd7e11936bbdb71c16271e240fe70eb94470bc613252149ff5fdc1f50c2441"
PAGES = 7

# (page, phrase to find, what the README says about it)
CLAIMS = [
    (1, "vesc 6 mk vi", "the document is about the VESC 6 MkVI"),
    (1, "11.1-44.4v", "battery range drawn on the wiring sketch"),
    (1, "3-12s li-ion", "that range is 3 to 12 cells in series"),
    (1, "fuse", "a fuse is required, outside the board"),
    (1, "safety cutoff", "a cut-off switch is required, outside the board"),
    (1, "anti spark connector", "an anti-spark connector on the battery lead"),
    (2, "default 80", "temperature at which power is reduced"),
    (2, "default 100", "temperature at which the motor is stopped"),
    (3, "abi, hall or as5047p", "three kinds of position sensor on one port"),
    (3, "spin to start", "the board can be woken by turning the motor"),
    (4, "normally closed", "the power switch input expects a normally closed switch"),
    (5, "ground loops will damage your devices", "the ground loop warning"),
    (5, "optocouplers", "isolating signal lines between devices"),
    (5, "usb isolator required", "isolating USB when a mains supply is used"),
    (6, "voltage spikes may not exceed 60v", "absolute voltage limit"),
    (6, "52v input voltage max", "highest supply voltage"),
    (6, "continuous 80-100a, burst 120a", "current rating"),
    (6, "5v 1a output", "5 V output for external electronics"),
    (6, "3.3v 0,5a output", "3.3 V output for external electronics"),
    (6, "current and voltage measurement on all phases", "sensing on all three phases"),
    (6, "built in power switch", "on/off circuit on the board"),
    (7, "vesc 6.91", "product number in the declaration of conformity"),
    (7, "04.07.2022", "date of the declaration of conformity"),
]

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {text}")


def read_page(page, folder, dpi=200):
    """Render one page and return the text Tesseract reads from it, lower case."""
    stem = pathlib.Path(folder) / f"page{page}"
    subprocess.run(
        ["pdftoppm", "-r", str(dpi), "-gray", "-f", str(page), "-l", str(page), "-singlefile", "-png", str(PDF), str(stem)],
        check=True, capture_output=True, timeout=120,
    )
    text = subprocess.run(
        ["tesseract", f"{stem}.png", "stdout", "--psm", "11"],
        check=True, capture_output=True, text=True, timeout=120,
        env={**os.environ, "OMP_THREAD_LIMIT": "1"},  # one core per page; the pages already run side by side
    ).stdout
    return re.sub(r"\s+", " ", text.lower())


if not PDF.exists():
    # Trampa's manual carries no open licence, so it is kept out of git.
    print(f"FAIL  {PDF.name} is not here. It is Trampa's document and is not stored in this repository.")
    print("      Get it from https://github.com/craigg96/vesc6_open_hardware at commit 1a11171,")
    print(f"      folder 'Published Schematics', and save it as {PDF.resolve()}")
    sys.exit(1)

report(hashlib.sha256(PDF.read_bytes()).hexdigest() == SHA256, "file is the reviewed copy (SHA-256 matches)")

info = subprocess.run(["pdfinfo", str(PDF)], check=True, capture_output=True, text=True).stdout
report(int(re.search(r"Pages:\s+(\d+)", info)[1]) == PAGES, f"file has {PAGES} pages")

plain = subprocess.run(["pdftotext", str(PDF), "-"], check=True, capture_output=True, text=True).stdout
report(not plain.split(), "file holds no extractable text, which is why text recognition is used")

with tempfile.TemporaryDirectory() as folder, concurrent.futures.ThreadPoolExecutor() as pool:
    pages = dict(zip(range(1, PAGES + 1), pool.map(lambda p: read_page(p, folder), range(1, PAGES + 1))))

    # Small labels in the wiring diagram can vanish at 200 dpi. Keep
    # the identical phrase and page checks on each independent rendering.
    diagram = [pages[1]]
    for dpi in (300, 400):
        if all(any(phrase in result for result in diagram) for page, phrase, _ in CLAIMS if page == 1):
            break
        print(f"Rechecking wiring diagram at {dpi} dpi")
        diagram.append(read_page(1, folder, dpi))

for page, phrase, meaning in CLAIMS:
    readings = diagram if page == 1 else [pages[page]]
    report(any(phrase in result for result in readings), f"page {page}: {phrase!r:50s} {meaning}")

# The README's arithmetic
report(abs(11.1 / 3 - 3.7) < 1e-9 and abs(44.4 / 12 - 3.7) < 1e-9, "11.1 V over 3 cells and 44.4 V over 12 cells are both 3.7 V per cell")
report(abs(12 * 4.2 - 50.4) < 1e-9 and 12 * 4.2 < 52, "12 cells at 4.2 V is 50.4 V, under the 52 V limit")
report(abs(3.3 * (39 + 2.2) / 2.2 - 61.8) < 1e-9, "the MK5 divider reaches 3.3 V at 61.8 V")

sys.exit(0 if ok else 1)
