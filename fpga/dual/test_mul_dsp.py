"""mul_dsp.v, the multiplier that sits in one of the FPGA's own multiplier blocks: its self-check, and the refusal.

On the part the multiplying is done by Gowin's block; in every simulation it is done by one line of plain Verilog.
Nothing here can show that the block is set up rightly (no open model of it exists). What CAN be shown, and is:

  1. THE EIGHT CONSTANTS in mul_dsp.v are right: each "a x b = p" is worked out again here with whole numbers.
  2. THE WRAPPER ALONE: after its self-check it gives a x b two clocks after a and b, for the corner cases and 2,000
     random pairs (by hand: Python's a * b); with a right multiplier the self-check ends "checked, not bad"; with each
     of four wrong multipliers planted it ends "bad".
     The four: one bit of the answer wrong; the operands taken as unsigned; a register left in (answers a clock
     late); the last answer added to each new one. They are the ways the block's settings could be wrong.
  3. THE WHOLE DESIGN (dual_top.v), asked to run both channels. With right multipliers both bridges are enabled and
     switch. With a wrong multiplier planted in any one of the five blocks, the channel that uses it never enables its
     gate driver, never raises a gate command, and shows status bit 10; the other channel runs, except when the wrong
     one is identify.v's, which both use: then neither runs.

How the run is asked for: the test writes the registers of can_regs2.v directly (run, and a heartbeat every clock),
not over CAN. The converters are stood in for by a line that answers mid-scale (zero current). So NOT covered here:
reading the status word over CAN (lesson 14 reads registers that way), and anything about the real block.

Needs Verilator (as test_motion.py). About a minute.
"""
import os
import pathlib
import random
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
FPGA = HERE.parent
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
RTL = [HERE / "rtl" / f for f in ("dual_top.v", "channel_core.v", "drv8353_cfg.v", "ads7038_link.v", "motion.v", "can_regs2.v", "identify.v", "foc_core2.v", "mul_dsp.v")] \
    + [FPGA / "trial" / "rtl" / f for f in ("pwm3.v", "quad_enc.v", "safety.v")] + [FPGA / "can" / "can_fd.v"]
FAULTS = {1: "one bit of the answer wrong", 2: "operands taken as unsigned", 3: "answers one clock late", 4: "the last answer added in"}
PLACES = ["channel 1's own", "channel 1's current loop's", "channel 2's own", "channel 2's current loop's", "identify.v's (shared)"]
PERIODS = 40          # five periods for stop proof, 24 wake, 4 SPI, ADC restart and PWM

fails = 0


def report(ok, text):
    global fails
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {text}")


def signed(x, bits):
    return x - (1 << bits) if x >> (bits - 1) else x


# ------------------------------------------------------------------ 1. the constants
print("1. the eight products written in mul_dsp.v, worked out again")
text = (HERE / "rtl" / "mul_dsp.v").read_text()
vecs = [(int(a, 16), int(b, 16), int(p, 16)) for a, b, p in re.findall(r"vec = \{27'h(\w+), 18'h(\w+), 45'h(\w+)\};", text)]
wrong = [(a, b, p) for a, b, p in vecs if signed(a, 27) * signed(b, 18) != signed(p, 45)]
report(len(vecs) == 8 and not wrong, f"{len(vecs)} constants read, {len(wrong)} wrong (each a x b as signed 27-bit x signed 18-bit, against the 45-bit answer written)")
both = all(any((v[i] >> n) & 1 for v in vecs) and any(not (v[i] >> n) & 1 for v in vecs) for i, w in ((0, 27), (1, 18)) for n in range(w))
report(both, "every one of the 27 + 18 input bits is 0 in one of them and 1 in another")
report(all(vecs[i][2] != vecs[i + 1][2] for i in range(7)), "no two in a row have the same answer (so a late answer cannot pass)")

# ------------------------------------------------------------------ the two simulations
ALONE = r"""
#include "Vmul_dsp.h"
#include "Vmul_dsp___024root.h"
#include <cstdio>
#include <cstdlib>
// argv[1] = fault. Then lines "a b" on stdin; prints checked, bad, and for each pair the product two clocks later.
int main(int argc, char **argv) {
    Vmul_dsp t;
    auto step = [&]() { t.clk = 0; t.eval(); t.clk = 1; t.eval(); };
    t.rst = 1; t.a = 0; t.b = 0; t.clk = 0; t.eval();          // the model sets fault = 0 as it starts: plant after that
    t.rootp->mul_dsp__DOT__fault = atoi(argv[1]);
    for (int i = 0; i < 5; i++) step();
    t.rst = 0; for (int i = 0; i < 20; i++) step();
    printf("%d %d\n", (int)t.checked, (int)t.bad);
    long long a, b;
    while (scanf("%lld %lld", &a, &b) == 2) {
        t.a = a & 0x7ffffff; t.b = b & 0x3ffff; step();        // clock n: on the inputs
        t.a = 0; t.b = 0; step();                              // clock n+1: in the registers
        long long p = t.p; if (p & (1LL << 44)) p -= (1LL << 45);     // clock n+2: in p
        printf("%lld\n", p);
    }
}
"""
WHOLE = r"""
#include "driver_spi.hpp"
#include "Vdual_top.h"
#include "Vdual_top___024root.h"
#include <cstdio>
#include <cstdlib>
#define CH(n, x) t.rootp->dual_top__DOT__ch__BRA__##n##__KET____DOT__##x
// argv[1] = which block (0 to 4, -1 none), argv[2] = fault, argv[3] = PWM periods.
// Prints for each channel: was fpga_en ever high, was any gate command ever high, the status word at the end.
int main(int argc, char **argv) {
    Vdual_top t;
    int place = atoi(argv[1]), fault = atoi(argv[2]); long clocks = atol(argv[3]) * 1800;
    t.hold = 0; t.nfault = 3; t.trip = 0; t.can_rx = 1; t.enc_a = 0; t.enc_b = 0; t.enc_z = 0;
    t.clk = 0; t.eval();                // the model sets every fault = 0 as it starts: plant after that
    if (place == 0) CH(0, core__DOT__mul__DOT__fault) = fault;
    if (place == 1) CH(0, core__DOT__foc__DOT__mul__DOT__fault) = fault;
    if (place == 2) CH(1, core__DOT__mul__DOT__fault) = fault;
    if (place == 3) CH(1, core__DOT__foc__DOT__mul__DOT__fault) = fault;
    if (place == 4) t.rootp->dual_top__DOT__ident__DOT__mul__DOT__fault = fault;
    bool en[2] = {false, false}, gate[2] = {false, false}, first[2] = {false, false}, cs_was[2] = {true, true};
    for (long c = 0; c < clocks; c++) {
        // the converters: each 12-bit answer is 100000000000, mid-scale, which is zero current
        for (int n = 0; n < 2; n++) {
            bool cs = (t.adc_cs_n >> n) & 1, sclk = (t.adc_sclk >> n) & 1;
            if (cs_was[n] && !cs) first[n] = true;
            if (sclk) first[n] = false;
            cs_was[n] = cs;
        }
        t.adc_miso_a = (first[0] ? 1 : 0) | (first[1] ? 2 : 0); t.adc_miso_b = t.adc_miso_a;
        static DriverSpi drv[2];
        t.adc_miso_a=0;
        for (int n=0;n<2;n++) {
            int k=1<<n;
            t.adc_miso_a |= drv[n].tick(t.fpga_en & k, t.cs_drv_n & k, t.adc_sclk & k,
                                        t.adc_mosi & k, t.adc_cs_n & k, first[n]) << n;
        }
        t.sys_ok = (c < 3000 || c >= 6000);
        if (c == 9000) { CH(0, regs__DOT__clear_fault) = 1; CH(1, regs__DOT__clear_fault) = 1; }
        if (c > 9010) {                      // after the design's own reset (256 clocks): ask both channels to run
            CH(0, regs__DOT__run_req) = 1; CH(1, regs__DOT__run_req) = 1;
            CH(0, regs__DOT__heartbeat) = 1; CH(1, regs__DOT__heartbeat) = 1;
        }
        t.clk = 0; t.eval(); t.clk = 1; t.eval();
        for (int n = 0; n < 2; n++) {
            en[n] |= (t.fpga_en >> n) & 1;
            gate[n] |= ((t.inh >> (3 * n)) & 7) || ((t.inl >> (3 * n)) & 7);
        }
    }
    for (int n = 0; n < 2; n++) printf("%d %d %d\n", (int)en[n], (int)gate[n], n ? (int)CH(1, status) : (int)CH(0, status));
}
"""


def verilate(d, name, top, files, main):
    (d / f"{name}.cpp").write_text(main)
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator")) if (V / "bin/verilator").exists() else dict(os.environ)
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else "verilator"
    b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-j", "8", "--public-flat-rw", "--flatten", "-Wno-fatal", "--top-module", top, "-Mdir", str(d / name),
                        *map(str, files), str(d / f"{name}.cpp"), "-o", "t"], env=env, capture_output=True, text=True, cwd=d)
    if b.returncode:
        print((b.stdout + b.stderr)[-3000:])
        sys.exit(1)
    return d / name / "t"


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    (d / "driver_spi.hpp").write_bytes((HERE / "tests/driver_spi.hpp").read_bytes())
    (d / "sin1024.hex").write_bytes((FPGA / "trial" / "rtl" / "sin1024.hex").read_bytes())

    # -------------------------------------------------------------- 2. the wrapper alone
    print("2. mul_dsp.v alone (Verilator)")
    alone = verilate(d, "alone", "mul_dsp", [HERE / "rtl" / "mul_dsp.v"], ALONE)
    rnd = random.Random(20261210)
    lo_a, hi_a, lo_b, hi_b = -2 ** 26, 2 ** 26 - 1, -2 ** 17, 2 ** 17 - 1
    pairs = [(a, b) for a in (lo_a, -1, 0, 1, hi_a) for b in (lo_b, -1, 0, 1, hi_b)]
    pairs += [(signed(a, 27), signed(b, 18)) for a, b, _ in vecs]
    pairs += [(rnd.randint(lo_a, hi_a), rnd.randint(lo_b, hi_b)) for _ in range(2000)]
    feed = "".join(f"{a} {b}\n" for a, b in pairs)
    out = subprocess.run([str(alone), "0"], input=feed, capture_output=True, text=True).stdout.split("\n")
    report(out[0] == "1 0", f"a right multiplier: the self-check ends checked = 1, bad = 0 (got \"{out[0]}\")")
    got = [int(x) for x in out[1:] if x]
    off = [(a, b, g) for (a, b), g in zip(pairs, got) if g != a * b]
    report(len(got) == len(pairs) and not off, f"{len(pairs)} products (25 corners, the 8 constants, 2,000 random), each two clocks after its operands: "
                                               f"{len(off)} differ from a x b" + (f"; first {off[0]}" if off else ""))
    for k, what in FAULTS.items():
        flags = subprocess.run([str(alone), str(k)], input="", capture_output=True, text=True).stdout.split("\n")[0]
        report(flags == "1 1", f"planted, {what}: the self-check ends bad (checked, bad = \"{flags}\")")

    # -------------------------------------------------------------- 3. the whole design
    print(f"3. dual_top.v, both channels asked to run, {PERIODS} PWM periods each time (Verilator)")
    whole = verilate(d, "whole", "dual_top", RTL, WHOLE)

    def run(place, fault):
        lines = subprocess.run([str(whole), str(place), str(fault), str(PERIODS)], capture_output=True, text=True, cwd=d).stdout.split("\n")
        return [tuple(map(int, line.split())) for line in lines[:2]]

    clean = run(-1, 0)
    report(all(en and gate and not (st >> 10) & 1 and (st & 3) == 1 for en, gate, st in clean),
           f"right multipliers: both channels enable their gate driver, switch, are in state 1 (running), status bit 10 clear "
           f"(status {clean[0][2]:#06x}, {clean[1][2]:#06x})")
    for place, where in enumerate(PLACES):
        hit = (0,) if place < 2 else (1,) if place < 4 else (0, 1)
        bad_runs = []
        for k in FAULTS:
            res = run(place, k)
            for n in (0, 1):
                en, gate, st = res[n]
                want = (0, 0, 1) if n in hit else (1, 1, 0)
                if (en, gate, (st >> 10) & 1) != want:
                    bad_runs.append(f"fault {k}, channel {n + 1}: enable {en}, gate {gate}, status {st:#06x}")
        others = "the other runs" if len(hit) == 1 else "neither channel runs"
        report(not bad_runs, f"planted in {where} multiplier, each of the {len(FAULTS)} faults: "
                             f"channel {' and '.join(str(n + 1) for n in hit)} never enabled, no gate command, status bit 10 set; {others}"
                             + (f"  NOT SO: {bad_runs[:3]}" if bad_runs else ""))

print("NOT checked: Gowin's multiplier block itself. On the part only the self-check in mul_dsp.v stands between a wrong setting and the motor.")
print("PASS" if not fails else f"FAIL: {fails}")
sys.exit(1 if fails else 0)
