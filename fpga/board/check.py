#!/usr/bin/env python3
"""The channel board's FPGA design (channel_top.v): do its pins match the board, do commands over CAN work, does it fit?
Since 2026-11-29 the FPGA is a Lattice ECP5, LFE5U-45F in its 256-ball package (board/decisions.md, 33).

Each check is printed as PASS or FAIL:
  1. PINS: the ports of channel_top.v, the pin file channel.lpf, and the board's circuit (board/channel/circuit.py,
     FPGA_BALLS) must name the same nets on the same balls.
  2. CLOCK: the PLL's numbers, against ecppll (prjtrellis) and against the sum done by hand.
  3. COMMANDS OVER CAN (simulation, iverilog): a second CAN FD controller writes and reads the registers of can_regs.v
     and sends frames that must be ignored. The expected values below were worked out by hand from the bytes sent.
  4. BUILD (yosys, nextpnr-ecp5): placed and routed for the LFE5U-45F's 256-ball package ON THE BOARD'S BALLS.

NOT covered: the whole design running a motor over CAN (the motor simulation in ../trial still uses the serial port;
only the command block is different); anything on real hardware; the gate driver's settings, which are not written.
Not part of `make check` (the owner's decision, 2026-11-28: the FPGA checks take too long). Run it by hand.

usage: check.py [--dir FOLDER] [--skip-build]      (--dir: check the copies of this folder's files in FOLDER)
"""
import atexit
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.abspath(sys.argv[sys.argv.index("--dir") + 1]) if "--dir" in sys.argv else HERE
SKIP_BUILD = "--skip-build" in sys.argv
RTL = os.path.join(HERE, "../trial/rtl")
CAN = os.path.join(HERE, "../can/can_fd.v")
TRIAL_FILES = ["trial_top.v", "pwm3.v", "adc_spi.v", "quad_enc.v", "uart.v", "foc_core.v", "safety.v", "regs.v"]
CAP = ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=2500M", "-p", "MemorySwapMax=0"]
CLK_IN, CLK = 12.0, 36.0            # MHz: the board's oscillator, and what the trial was written for
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}", flush=True)


work = tempfile.mkdtemp(prefix="fpga_board_")
atexit.register(shutil.rmtree, work, ignore_errors=True)
top = open(os.path.join(DIR, "channel_top.v")).read()

# ---------------------------------------------------------------------------------------------------------------
print("Board design, part 1: do the pins match the board?")
sys.path.insert(0, HERE)
import pins                                                       # noqa: E402  (reads board/channel/circuit.py)
wanted = pins.lines()
have = open(os.path.join(DIR, "channel.lpf")).read()
report(have == wanted, "channel.lpf is what pins.py writes from the board's circuit today"
       + ("" if have == wanted else ": it differs (run pins.py, or the board's ball map has changed)"))
lpf = dict(re.findall(r'^LOCATE COMP "(\S+)" SITE "(\S+)";', have, re.M))
board = dict(re.findall(r'^LOCATE COMP "(\S+)" SITE "(\S+)";', wanted, re.M))
header = re.search(r"module channel_top \((.*?)\);", top, re.S).group(1)
ports = set()
for decl in re.split(r",\s*(?=input|output|inout)", re.sub(r"//[^\n]*", "", header)):
    ports |= {n.strip() for n in re.sub(r"^\s*(input|output|inout)\s+wire\s+", "", decl.strip()).split(",") if n.strip()}
only_board, only_top = sorted(set(board) - ports), sorted(ports - set(board))
report(not only_board and not only_top, f"every net the board puts on an FPGA ball is a port of channel_top.v, and the other way round: {len(board)} nets, {len(ports)} ports"
       + (f"; on the board only: {' '.join(only_board)}" if only_board else "") + (f"; in the design only: {' '.join(only_top)}" if only_top else ""))
types = re.findall(r'^IOBUF PORT "(\S+)" IO_TYPE=(\S+);', have, re.M)
report(len(set(lpf.values())) == len(lpf) and len(types) == len(lpf) and all(t == "LVCMOS33" for _, t in types),
       f"each on a ball of its own in channel.lpf, all 3.3 V CMOS: {len(lpf)} nets on {len(set(lpf.values()))} balls")

# ---------------------------------------------------------------------------------------------------------------
print("Board design, part 2: the clock")
clki, clkfb, clkop = (int(re.search(rf"\.{k}\((\d+)\)", top).group(1)) for k in ("CLKI_DIV", "CLKFB_DIV", "CLKOP_DIV"))
made, vco = CLK_IN * clkfb / clki, CLK_IN * clkfb / clki * clkop
report(abs(made - CLK) < 1e-9 and 400 <= vco <= 800,
       f"by hand: {CLK_IN:.0f} MHz x {clkfb} / {clki} = {made:.3f} MHz, the {CLK:.0f} MHz the trial was written for; the PLL's oscillator at {made:.0f} x {clkop} = "
       f"{vco:.0f} MHz, inside 400 to 800 MHz (FPGA-DS-02012 p72)")
text = subprocess.run(["ecppll", "-i", str(CLK_IN), "-o", str(CLK), "-f", os.path.join(work, "pll.v")], capture_output=True, text=True).stdout
theirs = tuple(int(re.search(rf"{k}:\s+(\d+)", text).group(1)) for k in ("Refclk divisor", "Feedback divisor", "clkout0 divisor"))
report(theirs == (clki, clkfb, clkop), f"ecppll's settings for {CLK_IN:.0f} to {CLK:.0f} MHz are the ones in channel_top.v: CLKI_DIV, CLKFB_DIV, CLKOP_DIV = {theirs}"
       + ("" if theirs == (clki, clkfb, clkop) else f"; the file has {(clki, clkfb, clkop)}"))
print("        Not covered: whether the PLL locks on the real part, and how much its output wanders (jitter).")

# ---------------------------------------------------------------------------------------------------------------
print("Board design, part 3: commands over CAN (simulation)")
vvp = os.path.join(work, "tb.vvp")
subprocess.run(["iverilog", "-g2005", "-o", vvp, os.path.join(HERE, "tb_canregs.v"), os.path.join(DIR, "can_regs.v"), CAN], check=True)
subprocess.run(CAP + ["vvp", "-n", vvp], cwd=work, check=True, stdout=subprocess.DEVNULL, timeout=600)
log = open(os.path.join(work, "regs.log")).read().split("\n")
state = {m.group(1): m.group(2) for m in (re.match(r"STATE (\S+) (.*)", x) for x in log) if m}
replies = [x[6:] for x in log if x.startswith("REPLY ")]
# By hand, from the bytes the bench sends: 0x1234 = 4660; 0xFF38 = 65336 - 65536 = -200; 0x0064 = 100.
WRITES = {"kp": "run=0 iq=0 id=0 kp=4660 ki=0 beats=0 clears=0", "ki": "run=0 iq=0 id=0 kp=4660 ki=7 beats=0 clears=0",
          "iq": "run=0 iq=-200 id=0 kp=4660 ki=7 beats=0 clears=0", "id": "run=0 iq=-200 id=100 kp=4660 ki=7 beats=0 clears=0",
          "run": "run=1 iq=-200 id=100 kp=4660 ki=7 beats=0 clears=1", "beat": "run=1 iq=-200 id=100 kp=4660 ki=7 beats=1 clears=1",
          "beat2": "run=1 iq=-200 id=100 kp=4660 ki=7 beats=2 clears=1", "stop": "run=0 iq=-200 id=100 kp=4660 ki=7 beats=2 clears=1"}
bad = [k for k, v in WRITES.items() if state.get(k) != v]
report(not bad, f"writes: each of {len(WRITES)} frames changes its own register and no other (run, both targets, both gains, heartbeat counted once each, clear-faults once)"
       + (f"; wrong after: {' '.join(bad)} ({state.get(bad[0])})" if bad else ""))
IGNORED = {"other_id": "another identifier", "reply_id": "the reply's own identifier", "short": "two data bytes", "long": "four data bytes"}
bad = [k for k in IGNORED if state.get(k) != WRITES["beat2"]]
report(not bad, f"frames that must be ignored change nothing: {', '.join(IGNORED.values())}" + (f"; NOT ignored: {', '.join(IGNORED[k] for k in bad)}" if bad else ""))
# By hand: the bench holds status at 0xBEEF, id at 0x1111, iq at -2 = 0xFFFE, angle at 0xA5A5; kp and the iq target were written above.
REPLIES = ["101 3 03 12 34", "101 3 01 ff 38", "101 3 08 be ef", "101 3 09 11 11", "101 3 0a ff fe", "101 3 0b a5 a5"]
report(replies == REPLIES, f"reads: {len(REPLIES)} registers each answered by one frame, identifier 0x101, three bytes (address, high, low), with the value by hand"
       + ("" if replies == REPLIES else f"; got {replies}"))
report("END replies=6 errors=0" in log, "no reply to a write or to an ignored frame, and no CAN error seen by the host: " + (log[-2] if len(log) > 1 else "no last line"))
print("        Not covered: two channels with the same identifier; a lost or repeated frame; the fast data rate (the frames are sent at 1 Mbit/s throughout).")

# ---------------------------------------------------------------------------------------------------------------
if not SKIP_BUILD:
    print("Board design, part 4: does it fit the LFE5U-45F on the board's balls, and how fast can it run?")
    files = [os.path.join(RTL, f) for f in TRIAL_FILES] + [CAN, os.path.join(DIR, "can_regs.v"), os.path.join(DIR, "channel_top.v")]
    script = f"read_verilog {' '.join(files)}; synth_ecp5 -top channel_top -json {work}/ch.json"
    subprocess.run(CAP + ["yosys", "-q", "-l", f"{work}/yosys.log", "-p", script], cwd=RTL, check=True)
    bad = [x for x in open(f"{work}/yosys.log") if re.search("implicitly declared|out of bounds|is assigned in a block", x)]
    report(not bad, f"yosys: no warning of the kinds that mean a mistake (an undeclared name, a bit that does not exist): {len(bad)}")
    speeds, used, placed = [], {}, True
    for seed in (1, 2, 3, 4):
        log = f"{work}/seed{seed}.log"
        done = subprocess.run(CAP + ["nextpnr-ecp5", "--45k", "--package", "CABGA256", "--json", f"{work}/ch.json", "--lpf", os.path.join(DIR, "channel.lpf"),
                                     "--freq", str(CLK), "--seed", str(seed), "--timing-allow-fail", "-l", log, "-q"], stderr=subprocess.DEVNULL)
        placed &= done.returncode == 0
        text = open(log).read()
        found = re.findall(r"Max frequency for clock[^:]*: ([0-9.]+) MHz", text)
        speeds.append(float(found[-1]) if found else 0.0)
        for kind, a, b in re.findall(r"(TRELLIS_COMB|TRELLIS_IO|MULT18X18D|DP16KD|EHXPLLL):\s+(\d+)/\s*(\d+)", text):
            used[kind] = (int(a), int(b))
    report(placed and used.get("TRELLIS_IO", (0,))[0] == len(board) and used.get("EHXPLLL", (0,))[0] == 1,
           f"placed and routed on the board's balls, four times: {used.get('TRELLIS_IO', (0,))[0]} balls used of the {len(board)} in channel.lpf, and one PLL")
    lc, of = used.get("TRELLIS_COMB", (0, 1))
    report(0 < lc <= 0.8 * of, f"logic cells (LUTs): {lc} of {of} ({100 * lc / of:.0f} %), at most 80 % allowed (a design decision, to leave room)")
    report(min(speeds) >= CLK, f"fastest clock on four placements: {', '.join(f'{s:.1f}' for s in speeds)} MHz; all at least the {CLK:.0f} MHz it runs at")
    margin = min(speeds) >= 1.1 * CLK
    print(f"        {'Also' if margin else 'NOT'} met: the 10 % in hand ({1.1 * CLK:.1f} MHz) that ../trial asks of the motor logic alone.")

print("All board-design checks passed." if ok else "BOARD-DESIGN CHECKS FAILED.")
sys.exit(0 if ok else 1)
