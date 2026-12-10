#!/usr/bin/env python3
"""Does the two-channel design fit the FPGA? Synthesise it with yosys for Gowin's GW5A family and count.

The FPGA: GW5A-LV25 on Sipeed's Tang Primer 25K. Its datasheet (docs/datasheets/tang_primer_25k_spec_v1.0_en.pdf,
page 2, "Tang Primer 25K" table) gives 23,040 LUT4, 23,040 registers, 56 block RAMs and 28 DSP blocks.

What is counted: yosys's synth_gowin, then the cells it maps to. On Gowin parts an ALU cell (one bit of an adder or
comparator) takes the place of one LUT4, so LUT4 + ALU is set against the 23,040. That is a close estimate, not a
result: place and route (nextpnr) is not on this machine, so whether it routes and meets 36 MHz is not known.

What it found on 2026-12-09: yosys 0.66 does not put multipliers into the GW5A's DSP blocks (its synth_gowin does
that only for the GW1N and GW2A families), so every multiplier is built from LUTs. See README.md.

Needs yosys and abc. It uses them from PATH, or from ~/.local/opt/arch-yosys and ~/.local/opt/arch-abc (Arch's
own packages, unpacked there because installing needs a password).

THE MODULES ARE KEPT APART (-noflatten) since 2026-12-10. Merged into one (yosys's default) the same design counts
about 2,400 places more: 23,587 against 21,162 on that day. Both are valid netlists; this is the smaller.

usage: fit.py [--limit N]     exits 1 if LUT4 + ALU is over N (default 23040)
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
FPGA = HERE.parent
FILES = [HERE / "rtl" / f for f in ("dual_top.v", "channel_core.v", "ads7038_link.v", "motion.v", "can_regs2.v", "identify.v", "foc_core2.v")] \
    + [FPGA / "trial" / "rtl" / f for f in ("pwm3.v", "quad_enc.v", "safety.v")] + [FPGA / "can" / "can_fd.v"]
LUTS, REGS = 23040, 23040

limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else LUTS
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
    script.write_text(f"read_verilog -sv {' '.join(map(str, FILES))}\n"
                      "synth_gowin -top dual_top -family gw5a -noflatten -run begin:map_luts\n"
                      f"abc -exe {abc} -lut 4 -dress\n"
                      "synth_gowin -top dual_top -family gw5a -noflatten -run map_cells:\nstat\n")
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
print(f"  {'PASS' if ok else 'FAIL'}  logic within {limit} LUT4 places")
print("  NOT checked: place and route, timing at 36 MHz (nextpnr is not on this machine)")
sys.exit(0 if ok else 1)
