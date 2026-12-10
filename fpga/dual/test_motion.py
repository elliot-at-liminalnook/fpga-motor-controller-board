"""motion.v's speed mode, with answers worked by hand: it must be able to ask for NEGATIVE current.

Found 2026-12-09 by a helper agent cutting logic: in speed mode the sum was built from a {...} concatenation, which
Verilog treats as unsigned, so the whole sum was unsigned and any negative answer became a large positive one,
clamped to +limit. The controller could not brake or drive backwards in speed mode. Lesson 14 never asked for it.

Each case holds the motor still (count fixed), sets speed mode with g1 = 16 and g2 = 0 (no integral), and waits
40 updates. By hand: iq_out = clamp(g1 x (target - 0) / 16, limit) = clamp(target, limit).
A limit of -32768 (0x8000 from the host) once wrapped to -32768 and held iq_out at full reverse current
whatever was asked (review, 2026-12-09); its size is now taken as 32767.
THE INTEGRAL TERM KEEPS ITS FRACTION (audit of 2026-12-10, finding 26). Motor still, g1 = 0, g2 = 32, the error
held at +1 (and -1) for 1000 updates: by hand the sum, and so iq_out, is 32 x 1000 / 256 = +125 (and -125). Before
the fix each update's 32 / 256 was rounded down: 0 and -1000.
Not covered: modes 0 and 2, a moving motor, dir (fpga/dual/tests/test_motion.py has those); lessons 14 and 15 run
them through the board.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
CASES = [(-100, 1000, -100), (100, 1000, 100), (-5000, 1000, -1000), (5000, 1000, 1000), (-1, 1000, -1),
         (100, -32768, 100), (-100, -32768, -100)]   # a limit of 0x8000 is taken as 32767 (review, 2026-12-09)
SUM_CASES = [(1, 125), (-1, -125)]                # target (the error, with the motor still), by hand: g1 0, g2 32, 1000 updates

MAIN = r"""
#include "Vmotion.h"
#include <cstdio>
#include <cstdlib>
int main(int argc, char **argv) {
    Vmotion t;
    auto step = [&]() { t.clk = 0; t.eval(); t.clk = 1; t.eval(); };
    t.rst = 1; step(); step(); t.rst = 0;
    t.mode = 1; t.target = atoi(argv[1]); t.limit = atoi(argv[2]); t.g1 = atoi(argv[3]); t.g2 = atoi(argv[4]); t.hold = 0; t.count = 0;
    int periods = 20 * atoi(argv[5]) + 1;
    for (int p = 0; p < periods; p++) for (int c = 0; c < 100; c++) { t.tick = (c == 0); step(); }
    printf("%d\n", (int)(short)t.iq_out);
}
"""

with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    (d / "main.cpp").write_text(MAIN)
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator"))
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else "verilator"
    b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-Wno-fatal", "--top-module", "motion", "-Mdir", str(d / "obj"),
                        str(HERE / "rtl/motion.v"), str(d / "main.cpp"), "-o", "t"], env=env, capture_output=True, text=True)
    if b.returncode:
        print(b.stdout[-2000:], b.stderr[-2000:]); sys.exit(1)
    fails = 0
    print("motion.v, speed mode, motor still, g1 = 16, g2 = 0: iq_out against clamp(target, limit) worked by hand")
    for target, limit, want in CASES:
        got = int(subprocess.run([str(d / "obj/t"), str(target), str(limit), "16", "0", "2"], capture_output=True, text=True).stdout)
        ok = got == want
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  target {target:6d}, limit {limit}: {got:6d}, by hand {want}")
    print("the integral term alone, motor still, g1 = 0, g2 = 32, the error held for 1000 updates: iq_out against 32 x error x 1000 / 256")
    for target, want in SUM_CASES:
        got = int(subprocess.run([str(d / "obj/t"), str(target), "30000", "0", "32", "1000"], capture_output=True, text=True).stdout)
        ok = got == want
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  error {target:2d}: {got:6d}, by hand {want}")
sys.exit(1 if fails else 0)
