#!/usr/bin/env python3
"""Does the two-channel design fit the FPGA? Synthesise it with yosys for Gowin's GW5A family and count.

The FPGA: GW5A-LV25 on Sipeed's Tang Primer 25K. Its datasheet (docs/datasheets/tang_primer_25k_spec_v1.0_en.pdf,
page 2, "Tang Primer 25K" table) gives 23,040 LUT4, 23,040 registers, 56 block RAMs and 28 DSP blocks.

What is counted: yosys's synth_gowin, then the cells it maps to. On Gowin parts an ALU cell (one bit of an adder or
comparator) takes the place of one LUT4, so LUT4 + ALU is the count of "places".

THIS IS A QUICK COUNT, NOT THE TEST. build.py is the test: it places, routes and times the design (about five
minutes). This script takes seconds and says early when the design has grown towards what will not place.

THE LIMIT IS NOT THE PART'S 23,040. Found by building, 2026-12-10, with nextpnr 0.11.1, seed 1:
    17,436 places by this count   placed and routed (the design as it is; nextpnr's own count of it is 18,028 LUT4,
                                  larger because it adds cells of its own to reach flip-flops and carry chains)
    18,759 places                 "Unable to find legal placement" (a trial: one of the five multipliers built from
                                  logic instead of a multiplier block)
    21,200 places                 the same error (all five built from logic, as before 2026-12-10)
(Those three are counts with the module's top, tang25k_top.v, which adds about 75 places to what this script counts.)
So the most nextpnr can place is somewhere between 17,436 and 18,759, about 76 to 81 % of the part. Where exactly is
not known, and it will depend on what the logic is, not only how much. The default limit here is 18,000: a line
between the two, no reference, a design decision. Under it, build.py still has to pass. THE ROOM LEFT IS SMALL:
at most some 1,300 places, perhaps far fewer.

The five multipliers are in the part's multiplier blocks (rtl/mul_dsp.v, built here with MUL_DSP_GOWIN defined).
yosys 0.66 does not put a multiplier there by itself for this family, so mul_dsp.v names the block outright.

Needs yosys and abc. It uses them from PATH, or from ~/.local/opt/arch-yosys and ~/.local/opt/arch-abc (Arch's
own packages, unpacked there because installing needs a password).

THE MODULES ARE KEPT APART (-noflatten) since 2026-12-10. Merged into one (yosys's default) the same design counts
about 2,400 places more: 23,587 against 21,162 on that day. Both are valid netlists; this is the smaller.

usage: fit.py [--limit N]     exits 1 if LUT4 + ALU is over N (default 18000), or the multiplier blocks are not 5
"""
import os
import pathlib
import mapping
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
FPGA = HERE.parent
FILES = [HERE / "rtl" / f for f in ("dual_top.v", "channel_core.v", "drv8353_cfg.v", "ads7038_link.v", "motion.v", "can_regs2.v", "identify.v", "foc_core2.v", "mul_dsp.v")] \
    + [FPGA / "trial" / "rtl" / f for f in ("pwm3.v", "quad_enc.v", "safety.v")] + [FPGA / "can" / "can_fd.v"]
LUTS, REGS = 23040, 23040
LIMIT = 18000                # see the docstring: between what was seen to place and what was seen not to
MULTIPLIERS = 5

limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else LIMIT
home = pathlib.Path.home() / ".local" / "opt"
env = dict(os.environ)
yosys = shutil.which("yosys") or str(home / "arch-yosys" / "usr" / "bin" / "yosys")
abc = shutil.which("yosys-abc") or shutil.which("abc") or str(home / "arch-abc" / "usr" / "bin" / "abc")
env["LD_LIBRARY_PATH"] = f"{home / 'arch-abc' / 'usr' / 'lib'}:{env.get('LD_LIBRARY_PATH', '')}"
if not pathlib.Path(yosys).exists():
    sys.exit("yosys is not installed: nothing checked")

with tempfile.TemporaryDirectory() as tmp:
    shutil.copy(FPGA / "trial" / "rtl" / "sin1024.hex", tmp)
    script = pathlib.Path(tmp) / "fit.ys"
    script.write_text(f"read_verilog -sv -DMUL_DSP_GOWIN {' '.join(map(str, FILES))}\n"
                      f"{mapping.comparators('dual_top')}"
                      "synth_gowin -top dual_top -family gw5a -noflatten -nolutram -run begin:map_luts\n"
                      f"{mapping.lut4(abc)}"
                      "synth_gowin -top dual_top -family gw5a -noflatten -nolutram -run map_cells:\nstat\n")
    done = subprocess.run([yosys, "-q", "-l", "fit.log", "fit.ys"], cwd=tmp, env=env, capture_output=True, text=True)
    log = (pathlib.Path(tmp) / "fit.log").read_text() if (pathlib.Path(tmp) / "fit.log").exists() else ""
if done.returncode != 0:
    sys.exit(f"yosys failed: {done.stderr[-1500:]}{log[-1500:]}")
body = log[log.rindex("=== design hierarchy ==="):]


def count(name):
    m = re.search(r"\s(\d+)\s+" + name + r"\b", body)
    return int(m.group(1)) if m else 0


luts = sum(count(f"LUT{i}") for i in range(1, 5))
alu = count("ALU")
regs = sum(count(k) for k in ("DFF", "DFFE", "DFFR", "DFFRE", "DFFS", "DFFSE", "DFFC", "DFFCE", "DFFP", "DFFPE"))
mults = sum(count(k) for k in ("MULT9X9", "MULT18X18", "MULT36X36", "MULTALU18X18", "MULT12X12", "MULTALU27X18", "MULTADDALU12X12"))
used = luts + alu
print("The two-channel FPGA design, synthesised by yosys for the GW5A family")
print(f"  LUT4 {luts}, ALU {alu}: {used} of {LUTS} ({100 * used / LUTS:.0f} %)")
print(f"  registers {regs} of {REGS} ({100 * regs / REGS:.0f} %)")
print(f"  DSP multipliers {mults} of 28")
ok = used <= limit
print(f"  {'PASS' if ok else 'FAIL'}  logic within {limit} places. nextpnr placed 17,436 and could not place 18,759: the true limit is between")
good = mults == MULTIPLIERS
print(f"  {'PASS' if good else 'FAIL'}  {mults} multiplier blocks; the design has {MULTIPLIERS} mul_dsp.v")
ok &= good
print("  NOT checked here: place and route, timing at 36 MHz. That is build.py, which is the real test of whether it fits")
sys.exit(0 if ok else 1)
