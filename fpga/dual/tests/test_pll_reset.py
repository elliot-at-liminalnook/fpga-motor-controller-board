#!/usr/bin/env python3
"""tang25k_top.v's PLL reset: if the PLL does not lock, is it reset, and does the board then come up? (Audit
2026-12-10, finding 25.)

WHY. Gowin's clock guide, under the PLLA port table: "If the PLL is already operating while the input clock is still
unstable, it must be reset after the input clock has stabilized" (UG306-1.0.9E, p74 of 124). The PLL starts as soon
as the FPGA has loaded its design. The 50 MHz comes from the module's oscillator through a 10 nF capacitor, and no
document read here says it is settled by then. A PLL that started on a bad clock and never locks leaves the board
dead (every gate command held low, CAN silent) until the power is cycled. Until 2026-12-10 the PLL's RESET input was
tied low, so nothing could recover it.

THE FIGURES (DS1103-1.1.1E, table 3-37 for the GW5A-25, p72 of 87): the PLL locks within TLOCKMAX = 6 ms;
RSTMINPULSE, the shortest reset pulse it takes, is 10 ns. tang25k_top.v section 3 waits for LOCK to be high
without a break for 2^19 clocks of 50 MHz (10.49 ms) before it believes it.

WHAT IS BUILT. rtl/tang25k_top.v as it is, with -DDUAL_TOP_HOLD, under Verilator, with two stand-ins written below:
  dual_top   drives every output HIGH all the time (the worst it could do), so any output seen high before "go" is
             a gating fault in tang25k_top.v.
  PLLA       a behaviour of LOCK, chosen per run, and the clock out is just the clock in (its frequency does not
             matter to this logic). It counts as reset by any RESET pulse at least one 50 MHz clock wide; after one it
             takes RELOCK = 6 ms (TLOCKMAX, the worst case) to lock again.
THE FOUR RUNS (n = clocks of 50 MHz from the end of loading; 50,000 clocks = 1 ms):
  normal  LOCK flickers twice (high for 1,000 clocks at 100,000 and 200,000), then rises for good at 300,000 = 6 ms,
          the latest the data sheet allows. Nothing must reset it.
  stuck   LOCK never rises until RESET has been pulsed; then 6 ms later.
  lost    locks as "normal"; at 1,000,000 (20 ms) LOCK falls and never comes back until RESET is pulsed.
  dead    LOCK never rises at all, reset or not.

THE CHECKS, and the hand sums. The fix: a counter on the 50 MHz counts while "ok" is low; when it reaches
2^20 = 1,048,576 clocks (20.97 ms) RESET is held high for 16 clocks (320 ns) and the count starts again.
  K1  no output is high, and none of the three undriven-until-go pins is driven, while "go" is low (in every run).
  K2  "normal": RESET is never pulsed. BY HAND: go at 300,000 + 2^19 + up to 4 clocks (two clk36 registers, here the
      same clock, and the count's first edge) = 824,288 to 824,292; 21 ms is well after that.
  K3  "stuck": go rises. BY HAND: the counter starts at clock 0 and reaches 2^20 at clock 1,048,576; RESET high from
      there for 16 clocks; the stand-in relocks 300,000 clocks after RESET falls; then 2^19 clocks to "ok" and up to 4
      more: go at 1,048,576 + 16 + 300,000 + 524,288 = 1,872,880, allowing 8 clocks either way for where exactly
      each count starts and stops.
  K4  "lost": go rises, falls at 1,000,000, and rises again. BY HAND: "ok" falls at 1,000,000; the counter reaches 2^20
      at 2,048,576; go again at 2,048,576 + 16 + 300,000 + 524,288 = 2,872,880 (8 clocks either way).
  K5  every RESET pulse is 16 clocks of 50 MHz (320 ns), at least RSTMINPULSE (10 ns); RESET changes only on a
      rising edge of the 50 MHz (it comes from a register, so it has no glitch).
  K6  "dead": RESET is pulsed again and again, 2^20 + 16 = 1,048,592 clocks from the start of one to the start of
      the next, and nothing comes on.

NOT COVERED: the real PLL. Whether a reset helps a real PLLA that did not lock, how long it takes to lock after one,
and whether the open tools (yosys, nextpnr, apicula) route a RESET driven by logic to the PLL on this part are not
known here; build.py and the packed file read back are the evidence for the last one. Metastability in the
crossings is not simulated.

use: python3 test_pll_reset.py         exit 0 pass, 1 fail, 2 not run (no Verilator)
Builds in a temporary directory (set TMPDIR to choose where).
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOP = HERE.parent / "rtl" / "tang25k_top.v"
RELOCK, LOCK_AT, LOSE_AT = 300000, 300000, 1000000
WAIT, PULSE, QUAL = 2 ** 20, 16, 2 ** 19
RUNS = {"normal": (0, 1_500_000), "stuck": (1, 2_000_000), "lost": (2, 3_100_000), "dead": (3, 3_300_000)}

STUBS = f"""
`default_nettype none
module PLLA #(parameter FCLKIN = "", IDIV_SEL = 1, FBDIV_SEL = 1, MDIV_SEL = 8, MDIV_FRAC_SEL = 0, ODIV0_SEL = 8, ODIV0_FRAC_SEL = 0,
              CLKOUT0_EN = "", CLKFB_SEL = "") (
    input wire CLKIN, CLKFB, RESET, PLLPWD, RESET_I, RESET_O, input wire [2:0] PSSEL, input wire PSDIR, PSPULSE, SSCPOL, SSCON,
    input wire [6:0] SSCMDSEL, input wire [2:0] SSCMDSEL_FRAC, input wire MDCLK, input wire [1:0] MDOPC, input wire MDAINC,
    input wire [7:0] MDWDI, output wire LOCK, CLKOUT0);
    integer mode;
    initial if (!$value$plusargs("mode=%d", mode)) mode = 0;
    reg [31:0] n = 0, relock = 32'hFFFFFFFF;
    reg was_reset = 1'b0, lock_r = 1'b0;
    always @(posedge CLKIN) begin
        n <= n + 1;
        if (RESET) begin was_reset <= 1'b1; relock <= n + 1 + {RELOCK}; lock_r <= 1'b0; end
        else case (mode)
            0: lock_r <= (n >= 100000 && n < 101000) || (n >= 200000 && n < 201000) || (n >= {LOCK_AT} && (!was_reset || n >= relock));
            1: lock_r <= was_reset && n >= relock;
            2: lock_r <= (n >= {LOCK_AT} && n < {LOSE_AT}) || (was_reset && n >= relock);
            default: lock_r <= 1'b0;
        endcase
    end
    assign LOCK = lock_r;
    assign CLKOUT0 = CLKIN;
endmodule
module dual_top (input wire clk, hold, output wire [5:0] inh, inl, output wire [1:0] fpga_en, cs_drv_n, input wire [1:0] nfault,
    output wire [1:0] adc_sclk, adc_cs_n, adc_mosi, input wire [1:0] adc_miso_a, adc_miso_b, enc_a, enc_b, enc_z, trip,
    output wire [1:0] trip_reset, input wire can_rx, sys_ok, output wire can_tx, output wire wdt_kick);
    assign {{inh, inl, fpga_en, cs_drv_n, adc_sclk, adc_cs_n, adc_mosi, trip_reset, can_tx, wdt_kick}} = {{26{{1'b1}}}};
endmodule
module tb (input wire clk50, output wire on, output wire driven, output wire go, output wire pll_reset);
    wire [5:0] inh, inl; wire [1:0] fpga_en, cs_drv_n, adc_sclk, adc_cs_n, adc_mosi, trip_reset; wire can_tx, wdt_kick;
    tang25k_top dut (.clk50(clk50), .inh(inh), .inl(inl), .fpga_en(fpga_en), .cs_drv_n(cs_drv_n), .nfault(2'b11),
        .adc_sclk(adc_sclk), .adc_cs_n(adc_cs_n), .adc_mosi(adc_mosi), .adc_miso_a(2'b0), .adc_miso_b(2'b0),
        .enc_a(2'b0), .enc_b(2'b0), .enc_z(2'b0), .trip(2'b0), .trip_reset(trip_reset), .can_rx(1'b1), .sys_ok(1'b1), .can_tx(can_tx), .wdt_kick(wdt_kick));
    // an undriven pin reads as 0 in this simulator; "!== 1'bz" asks whether it is driven
    assign on = |{{inh, inl, fpga_en, trip_reset, wdt_kick, adc_sclk, adc_mosi}} || (cs_drv_n[0] === 1'b1) || (adc_cs_n[0] === 1'b1) || (can_tx === 1'b1);
    assign driven = (cs_drv_n[0] !== 1'bz) || (cs_drv_n[1] !== 1'bz) || (adc_cs_n[0] !== 1'bz) || (adc_cs_n[1] !== 1'bz) || (can_tx !== 1'bz);
    assign go = dut.go;
    assign pll_reset = dut.pll.RESET;
endmodule
"""

MAIN = r"""
#include "Vtb.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
int main(int argc, char **argv) {
    Verilated::commandArgs(argc, argv);
    long end = atol(argv[1]);
    Vtb t;
    t.clk50 = 0; t.eval();
    int go = 0, rst = 0;
    long rst_start = -1;
    for (long n = 0; n < end; n++) {
        t.clk50 = 1; t.eval();
        if (t.go != go) { printf("G %ld %d\n", n, t.go); go = t.go; }
        if (t.pll_reset != rst) {
            if (t.pll_reset) rst_start = n; else printf("P %ld %ld\n", rst_start, n - rst_start);
            rst = t.pll_reset;
        }
        if (!t.go && (t.on || t.driven)) printf("O %ld %d %d\n", n, t.on, t.driven);
        t.clk50 = 0; t.eval();
        if (t.pll_reset != rst) printf("F %ld\n", n);              // RESET moved on a falling edge
        if (!t.go && (t.on || t.driven)) printf("O %ld %d %d\n", n, t.on, t.driven);
    }
    if (rst) printf("P %ld %ld\n", rst_start, end - rst_start);
    return 0;
}
"""


def verilator():
    home = pathlib.Path.home() / ".local" / "opt" / "arch-verilator" / "usr"
    if (home / "bin" / "verilator").exists():
        return str(home / "bin" / "verilator"), {"VERILATOR_ROOT": str(home / "share" / "verilator")}
    found = shutil.which("verilator")
    return (found, {}) if found else (None, {})


def main():
    exe, env = verilator()
    if not exe:
        print("not run: Verilator is not installed")
        return 2
    fails = 0

    def report(ok, text):
        nonlocal fails
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {text}")

    results = {}
    with tempfile.TemporaryDirectory(prefix="pll_reset_") as d:
        d = pathlib.Path(d)
        (d / "stubs.v").write_text(STUBS)
        (d / "main.cpp").write_text(MAIN)
        b = subprocess.run([exe, "--cc", "--exe", "--build", "-Wno-fatal", "-Wno-lint", "-Wno-style", "-DDUAL_TOP_HOLD", "--top-module", "tb",
                            "-Mdir", str(d / "obj"), str(TOP), str(d / "stubs.v"), str(d / "main.cpp"), "-o", "t"],
                           env=dict(os.environ, **env), capture_output=True, text=True)
        if b.returncode:
            print("FAIL  Verilator could not build it:\n" + (b.stdout + b.stderr)[-3000:])
            return 1
        for name, (mode, end) in RUNS.items():
            out = subprocess.run([str(d / "obj" / "t"), str(end), f"+mode={mode}"], capture_output=True, text=True, timeout=600).stdout
            g = [(int(w[1]), int(w[2])) for w in (l.split() for l in out.splitlines()) if w[0] == "G"]
            p = [(int(w[1]), int(w[2])) for w in (l.split() for l in out.splitlines()) if w[0] == "P"]
            o = [l for l in out.splitlines() if l.startswith("O")]
            f = [l for l in out.splitlines() if l.startswith("F")]
            results[name] = (g, p, o, f, end)
            print(f"  run {name}: {end:,} clocks; go changed at {g[:4]}; RESET pulses (start, clocks) {p[:4]}")

    print("the checks")
    report(all(not r[2] for r in results.values()),
           "K1  while go is low no output is high and the three tri-state pins are not driven, in all four runs"
           + "".join(f"; {n}: {r[2][0]}" for n, r in results.items() if r[2]))
    g, p, *_ = results["normal"]
    lo, hi = LOCK_AT + QUAL, LOCK_AT + QUAL + 4
    report(not p and g[:1] and lo <= g[0][0] <= hi and g[0][1] == 1 and len(g) == 1,
           f"K2  normal start (LOCK at 6 ms after two flickers): RESET never pulsed ({len(p)} pulses), go once at {g[0][0] if g else 'never'} (by hand {lo:,} to {hi:,})")
    g, p, *_ = results["stuck"]
    want = WAIT + PULSE + RELOCK + QUAL
    rose = [n for n, v in g if v == 1]
    report(bool(rose) and abs(rose[0] - want) <= 8, f"K3  stuck until reset: go at {rose[0] if rose else 'NEVER'} (by hand {want:,}, 8 either way); RESET pulses {p}")
    g, p, *_ = results["lost"]
    want = LOSE_AT + WAIT + PULSE + RELOCK + QUAL
    rose = [n for n, v in g if v == 1]
    fell = [n for n, v in g if v == 0]
    report(len(rose) == 2 and fell[:1] == [LOSE_AT] and abs(rose[1] - want) <= 8,
           f"K4  lock lost for good at {LOSE_AT:,}: go fell at {fell[:1]}, came back at {rose[1] if len(rose) > 1 else 'NEVER'} (by hand {want:,}, 8 either way)")
    allp = [x for r in results.values() for x in r[1]]
    falling = [x for r in results.values() for x in r[3]]
    report(bool(allp) and all(w == PULSE for _, w in allp) and not falling,
           f"K5  every RESET pulse {PULSE} clocks of 50 MHz = {PULSE * 20} ns (at least 10 ns, DS1103 table 3-37): widths {sorted({w for _, w in allp})}; "
           f"changes on a falling edge: {len(falling)}")
    g, p, *_ = results["dead"]
    gaps = [b[0] - a[0] for a, b in zip(p, p[1:])]
    report(len(p) >= 3 and all(x == WAIT + PULSE for x in gaps) and not g,
           f"K6  never locks: RESET pulsed {len(p)} times, {sorted(set(gaps))} clocks apart (by hand {WAIT + PULSE:,}); go never rose: {not g}")
    print("NOT covered: the real PLL, and whether the open tools route RESET to it (build.py).")
    print("PASS" if not fails else f"FAIL: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
