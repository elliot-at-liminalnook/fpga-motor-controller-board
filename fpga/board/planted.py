#!/usr/bin/env python3
"""Can check.py fail? One fault is planted in a COPY of this folder's files for each of its lines (the build's lines
apart), and check.py must say FAIL on the line meant to catch it. The real files are not touched.

Not covered: the build's lines (logic cells, clock speed, placement). A fault for those means a second full build
each, about two minutes; they are the same code as ../trial/check.py's, which has its own planted faults.

usage: planted.py
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ["channel_top.v", "can_regs.v", "channel.lpf"]
# name: (file, text, replacement, what it is, the start of the line that must say FAIL)
FAULTS = {
    "pins_swapped": ("channel.lpf", 'LOCATE COMP "INH_A" SITE "R16";', 'LOCATE COMP "INH_A" SITE "T15";', "phase A's high-side command moved from ball R16 to T15 in the pin file", "channel.lpf is what pins.py writes"),
    "port_renamed": ("channel_top.v", "X4, X5, X6, X7,", "X4, X5, X6, X16,", "expansion pin X7 called X16 in the design", "every net the board puts on an FPGA ball"),
    "pin_twice": ("channel.lpf", 'LOCATE COMP "X7" SITE "M2";', 'LOCATE COMP "X7" SITE "H2";', "X7 put on ball H2, where X3 already is", "each on a ball of its own"),   # an iCE40 pin until 2026-11-29
    "clock_wrong": ("channel_top.v", ".CLKFB_DIV(3)", ".CLKFB_DIV(4)", "the PLL set for 48 MHz, not 36", "by hand: 12 MHz x"),
    "clock_range": ("channel_top.v", ".CLKOP_DIV(17)", ".CLKOP_DIV(18)", "the PLL's output divider changed from 17 to 18 (the oscillator inside it at 648 MHz, still in range)", "ecppll's settings"),
    "write_wrong_register": ("can_regs.v", "4'd3: kp <= value;", "4'd3: ki <= value;", "a write to kp lands in ki", "writes:"),
    "any_identifier": ("can_regs.v", "rx_valid && rx_id == ID && rx_dlc == 4'd3", "rx_valid && rx_dlc == 4'd3", "frames with any identifier are obeyed", "frames that must be ignored"),
    "any_length": ("can_regs.v", "rx_valid && rx_id == ID && rx_dlc == 4'd3", "rx_valid && rx_id == ID", "frames of any length are obeyed", "frames that must be ignored"),
    "bytes_swapped": ("can_regs.v", "tx_waddr <= 6'd1; tx_wdata <= held[15:8]", "tx_waddr <= 6'd1; tx_wdata <= held[7:0]", "a reply's high byte replaced by its low byte", "reads:"),
    "reply_to_write": ("can_regs.v", "                    step <= 4'd0;\n                    case (addr[3:0])", "                    held <= 16'd0; tx_we <= 1'b1; tx_waddr <= 6'd0; tx_wdata <= addr; step <= 4'd7;\n                    case (addr[3:0])",
                       "every write is answered with a frame as well", "no reply to a write"),
}

ok = True
shown = set()
for name, (file, old, new, what, line) in FAULTS.items():
    folder = tempfile.mkdtemp(prefix="fpga_board_planted_")
    try:
        for f in FILES:
            shutil.copy(os.path.join(HERE, f), folder)
        text = open(os.path.join(folder, file)).read()
        if old not in text:
            print(f"  FAIL  {name}: the text to change is no longer in {file}")
            ok = False
            continue
        open(os.path.join(folder, file), "w").write(text.replace(old, new, 1))
        out = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), "--dir", folder, "--skip-build"], capture_output=True, text=True).stdout
        said = next((x.strip() for x in out.split("\n") if x.strip()[6:].startswith(line)), "")
        caught = said.startswith("FAIL")
        ok &= caught
        shown |= {line} if caught else set()
        print(f"  {'PASS' if caught else 'FAIL'}  {name}: planted: {what}\n          check.py {'said' if caught else 'STILL said'}: {said[:200] or 'nothing: the line is missing'}")
    finally:
        shutil.rmtree(folder, ignore_errors=True)
clean = subprocess.run([sys.executable, os.path.join(HERE, "check.py"), "--skip-build"], capture_output=True, text=True).stdout
lines = [x.strip()[6:] for x in clean.split("\n") if x.strip().startswith(("PASS", "FAIL"))]
never = [x for x in lines if not any(x.startswith(s) for s in shown)]
ok &= not never and "FAIL" not in clean
print(f"  {'PASS' if not never else 'FAIL'}  {len(lines) - len(never)} of {len(lines)} lines (the build's apart) shown able to fail" + ("; not shown: " + "; ".join(n[:50] for n in never) if never else ""))
print("Every planted fault was caught." if ok else "PLANTED FAULTS: something was not caught.")
sys.exit(0 if ok else 1)
