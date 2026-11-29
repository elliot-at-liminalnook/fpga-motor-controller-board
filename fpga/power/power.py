#!/usr/bin/env python3
"""Our own estimate of the FPGA's supply current, from simulation, fitted to published measurements.

Why this exists: the iCE40UP5K's datasheet does not give its running current, Lattice's calculator is closed source,
no open estimator was found (searched 2026-11-28), and the owner does not want a development board.

How it works, in three steps:
  1. COUNT. yosys builds a design into the FPGA's own cells; the built design is simulated, and every time the
     output of a cell changes ("toggles") it is counted, by kind of cell.
  2. FIT. The same is done for designs somebody has measured on the real chip, to turn counts into microamps.
     The measurements: tinyVision.ai, "ice40_power" (github.com/tinyvision-ai-inc/ice40_power, MIT licence), an
     iCE40UP5K-SG48 on Lattice's breakout board, each supply rail read with a Joulescope JS110. Read 2026-11-28;
     copied into MEASURED below. Their counter designs are rebuilt here from their description, not downloaded.
  3. ESTIMATE the trial design (../trial), with the same counting.

What the fit can and cannot tell apart. The measured counters give two numbers: what a clock costs per MHz whatever
the design, and what one more 28-bit counter costs. A counter's flip-flops and its toggles grow together, so that
second number cannot be split between "per flip-flop clocked" and "per toggle". Both splits are worked out, and the
estimate is given as the range between them, plus a ceiling.

Not covered, which is why the supply budget uses the CEILING and not the estimate:
  - glitches (a cell output that flickers before settling): the simulation has no delays, so it sees none;
  - longer wires: the trial is spread over half the chip, the measured counters were tiny;
  - the multiplier block and memory blocks: no measurement to fit them to, only a rough adder for the multiplier;
  - the pins' own current, which depends on what they drive; a PLL, if one is used;
  - chip-to-chip, voltage and temperature spread: one chip, one day, room temperature (assumed);
  - the measurements are someone else's and have not been repeated.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TRIAL = os.path.join(HERE, "..", "trial", "rtl")
CELLS = "/usr/share/yosys/ice40/cells_sim.v"            # yosys's own simulation models of the FPGA's cells
CAP = ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=2500M", "-p", "MemorySwapMax=0"]

# Core-rail current in microamps at 1.219 V (their table). "LCs" is their count of logic cells.
MEASURED = {
    "blank": 85.6,
    "ext12_counters": {1: 613.5, 2: 616.65, 4: 624.2, 8: 641.3},        # external 12 MHz + N counters of 28 bits
    "hfosc_counter24": {6: 388.4, 12: 645.0, 24: 1162.0, 48: 2184.0},   # internal oscillator at f MHz + one 24-bit counter
    "math_no_dsp": (996.0, 208), "math_dsp": (882.0, 72), "counter24_lcs": 28,   # at 12 MHz internal: uA, LCs
}
V_CORE = 1.219
F_TRIAL = 36.0              # MHz
OUTPUTS = {"SB_LUT4": ("lut", ["O"]), "SB_CARRY": ("carry", ["CO"]), "SB_MAC16": ("multiplier", ["O"]),
           "SB_RAM40_4K": ("memory", ["RDATA"])}

# --plant NAME breaks one thing on purpose, to show the matching check can fail (see README.md)
PLANT = sys.argv[sys.argv.index("--plant") + 1] if "--plant" in sys.argv else None
if PLANT == "fit":
    MEASURED["ext12_counters"][4] = 650.0          # one measured point moved off the line
if PLANT == "clock":
    MEASURED["hfosc_counter24"][48] = 3000.0       # the two sets of measurements made to disagree
ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def build(work, files, top, cwd, params=""):
    """Synthesise for the iCE40 with every wire split to one bit; return {kind: [net, ...]} and the netlist path."""
    out = os.path.join(work, f"{top}_syn.v")
    script = f"read_verilog {' '.join(files)}; {params} synth_ice40 -top {top} -dsp; splitnets; write_verilog -noattr {out}"
    subprocess.run(CAP + ["yosys", "-q", "-p", script], cwd=cwd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    text = open(out).read()
    nets = {}
    for kind, params_, name, ports in re.findall(r"^  (SB_\w+)\s+(#\(.*?\)\s+)?(\\\S+|\w+)\s+\((.*?)\n  \);", text, re.S | re.M):
        cls, outs = OUTPUTS.get(kind, ("flipflop", ["Q"]) if kind.startswith("SB_DFF") else (None, []))
        if cls is None:
            raise SystemExit(f"a cell kind this script does not know: {kind}")
        for port, expr in re.findall(r"\.(\w+)\((.*?)\)(?:,|\s*$)", ports, re.S):
            if port in outs:
                nets.setdefault(cls, []).extend(re.findall(r"\\\S+ |\b[A-Za-z_]\w*(?:\[\d+\])?", expr))
    return nets, out


def count(work, netlist, nets, bench, top="tb"):
    """Simulate with a probe on every cell output; return {kind: toggles} and the bench's own printed numbers."""
    lines = ["module probes;"]
    for cls in nets:
        lines.append(f"    integer n_{cls} = 0;")
        watched = nets[cls][::2] if PLANT == "count" else nets[cls]       # planted: every second probe left out
        lines += [f"    always @(tb.dut.{n.strip()} ) if (tb.counting) n_{cls} = n_{cls} + 1;" for n in watched]
    lines.append("    task show; begin")
    lines += [f'        $display("TOGGLES {cls} %0d", n_{cls});' for cls in nets]
    lines += ["    end endtask", "endmodule"]
    probes = os.path.join(work, "probes.v")
    open(probes, "w").write("\n".join(lines) + "\n")
    vvp = os.path.join(work, "sim.vvp")
    subprocess.run(["iverilog", "-g2012", "-DNO_ICE40_DEFAULT_ASSIGNMENTS", "-o", vvp, bench, probes, netlist, CELLS], check=True)
    out = subprocess.run(CAP + ["vvp", "-n", vvp], cwd=work, check=True, capture_output=True, text=True, timeout=1200).stdout
    got = {}
    for line in out.splitlines():
        w = line.split()
        if w and w[0] == "TOGGLES":
            got[w[1]] = int(w[2])
        elif len(w) == 2 and w[0].isupper():
            got[w[0]] = float(w[1])
    return got


work = tempfile.mkdtemp(prefix="fpga_power_")
import atexit, shutil  # noqa: E401,E402
atexit.register(shutil.rmtree, work, True)     # /tmp is held in memory on this machine: leave nothing behind
# ---------------------------------------------------------------------------------------------------------------
print("FPGA supply current, step 1: counting toggles in a design whose answer is known")
bench = os.path.join(work, "tb_counter.v")
open(bench, "w").write("""`timescale 1ns/1ps
module tb;
    reg clk = 0, counting = 0;
    wire out;
    integer clocks = 0;
    counter dut (.clk(clk), .out(out));
    probes p ();
    always #5 clk = ~clk;
    always @(posedge clk) if (counting) clocks = clocks + 1;
    initial begin
        #2 counting = 1;
        repeat (4096) @(posedge clk);
        #2 counting = 0;
        $display("CLOCKS %0d", clocks);
        p.show;
        $finish;
    end
endmodule
""")
per_counter = {}
for n in (1, 2):
    nets, netlist = build(work, ["counter.v"], "counter", HERE, f"chparam -set N {n} counter;")
    got = count(work, netlist, nets, bench)
    per_counter[n] = (len(nets["flipflop"]), got)
ffs, got = per_counter[1]
# A counter's lowest bit changes every clock, the next every second clock, and so on: in 4096 clocks from zero,
# 4096 + 2048 + ... + 1 = 8191 changes of its flip-flops.
report(ffs == 28 and got["flipflop"] == 8191, f"one 28-bit counter, 4096 clocks from zero: by hand 4096 + 2048 + ... + 1 = 8191 flip-flop changes; counted {got['flipflop']} on {ffs} flip-flops")
report(per_counter[2][0] == 56 and per_counter[2][1]["flipflop"] == 2 * 8191, f"two counters: twice that, {2 * 8191}; counted {per_counter[2][1]['flipflop']}")
toggles_per_clock = sum(v for k, v in got.items() if k != "CLOCKS") / got["CLOCKS"]
print(f"        all cell outputs of one counter (flip-flops, lookup tables, carry chain): {toggles_per_clock:.2f} changes per clock")

# ---------------------------------------------------------------------------------------------------------------
print("FPGA supply current, step 2: fitting to the published measurements")
rows = MEASURED["ext12_counters"]
xs, ys = list(rows), list(rows.values())
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
per_extra = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)      # uA per counter at 12 MHz
base12 = my - per_extra * mx                                                                       # uA with no counter at all
k_clock = (base12 - MEASURED["blank"]) / 12                                                        # uA per MHz, any design
worst = max(abs(base12 + per_extra * x - y) for x, y in zip(xs, ys))
by_hand = (641.3 - 613.5) / 7
report(abs(per_extra - by_hand) < 0.15 * by_hand and worst < 3.0, f"one more 28-bit counter at 12 MHz: by hand (641.3 - 613.5) / 7 = {by_hand:.2f} uA; fitted line {per_extra:.2f} uA; "
       f"the line misses no measured point by more than {worst:.1f} uA (allowed 3)")
h = MEASURED["hfosc_counter24"]
k_hfosc = (h[48] - h[6]) / 42
report(abs(k_clock - k_hfosc) < 0.1 * k_clock, f"what a running clock costs: {k_clock:.1f} uA per MHz from the external-clock rows, {k_hfosc:.1f} from the internal-oscillator rows (two separate sets of measurements, within 10 %)")
k_ff = per_extra / (28 * 12)                                        # uA per flip-flop per MHz, if it is all the clock's load
q_toggle = per_extra * 1e-6 / (toggles_per_clock * 12e6)            # coulombs per toggle, if it is all the toggling
print(f"        the cost of a counter, split one way: {k_ff * 1e3:.1f} nA per flip-flop per MHz; the other way: {q_toggle * 1e15:.0f} fC per toggle "
      f"(as a capacitance at {V_CORE} V: {q_toggle / V_CORE * 1e15:.0f} fF)")
lut_uA, lut_lcs = MEASURED["math_no_dsp"]
k_busy = (lut_uA - h[12]) / (lut_lcs - MEASURED["counter24_lcs"]) / 12      # uA per logic cell per MHz in their multiplier made of lookup tables
dsp_uA, dsp_lcs = MEASURED["math_dsp"]
k_dsp = (dsp_uA - h[12]) / 12                                               # uA per MHz for their design with the multiplier block, all of it
print(f"        their busiest logic (a multiplier built from lookup tables): {k_busy * 1e3:.0f} nA per logic cell per MHz; their multiplier-block design: {k_dsp:.1f} uA per MHz")

# ---------------------------------------------------------------------------------------------------------------
print("FPGA supply current, step 3: the trial design")
if PLANT in ("count", "fit", "clock"):
    sys.exit(0 if ok else 1)
files = ["trial_top.v", "pwm3.v", "adc_spi.v", "quad_enc.v", "uart.v", "foc_core.v", "safety.v", "regs.v"]
nets, netlist = build(work, files, "trial_top", TRIAL)
open(os.path.join(work, "sin1024.hex"), "w").write(open(os.path.join(TRIAL, "sin1024.hex")).read())
got = count(work, netlist, nets, os.path.join(HERE, "tb_gate.v"))
if PLANT == "bench":
    got["PWM_EDGES"] += 6
clocks = got.pop("CLOCKS"); edges = got.pop("PWM_EDGES"); amps = got.pop("CURRENT")
periods = clocks / 1800
report(abs(edges - 2 * periods) <= 1 and abs(amps - 30) < 1.5, f"the built design runs the motor model as the source design does: {edges:.0f} PWM edges on one pin in {periods:.0f} periods (2 each), {amps:.1f} A in the motor")
n_ff = len(nets["flipflop"]); n_cells = sum(len(v) for v in nets.values())
total = sum(got.values())
print(f"        {n_ff} flip-flops, {len(nets['lut'])} lookup tables, {len(nets['carry'])} carry cells; changes per clock: " + ", ".join(f"{k} {v / clocks:.1f}" for k, v in got.items())
      + f" = {total / clocks:.1f} ({100 * total / clocks / n_cells:.1f} % of cell outputs change in an average clock)")
clock_part = MEASURED["blank"] + k_clock * F_TRIAL
est_ff = clock_part + k_ff * n_ff * F_TRIAL
est_toggle = clock_part + q_toggle * (total / clocks) * F_TRIAL * 1e6 * 1e6
ceiling = clock_part + k_busy * n_cells * F_TRIAL + k_dsp * F_TRIAL
if PLANT == "ceiling":
    ceiling = clock_part
lo, hi = sorted((est_ff, est_toggle))
print(f"        at {F_TRIAL:.0f} MHz: resting {MEASURED['blank']:.0f} uA + clock {k_clock * F_TRIAL:.0f} uA = {clock_part / 1e3:.2f} mA, whatever the design")
print(f"        plus the design itself: {(est_ff - clock_part) / 1e3:.2f} mA if the cost is per flip-flop, {(est_toggle - clock_part) / 1e3:.2f} mA if it is per toggle")
print(f"        ESTIMATE: {lo / 1e3:.1f} to {hi / 1e3:.1f} mA from the 1.2 V core supply")
print(f"        CEILING: {ceiling / 1e3:.1f} mA, if every cell were as busy as the busiest logic they measured, with the multiplier block running all the time")
hand = MEASURED["blank"] + k_clock * 36 + k_ff * n_ff * (30 if PLANT == "hand" else 36)
report(abs(hand - est_ff) < 1, f"by hand, per flip-flop: {MEASURED['blank']:.1f} + {k_clock:.1f} x 36 + {k_ff * 1e3:.2f} nA x {n_ff} x 36 = {hand / 1e3:.2f} mA")
report(hi < ceiling, f"the estimate ({hi / 1e3:.1f} mA) is under the ceiling ({ceiling / 1e3:.1f} mA)")
print(f"        TO USE in the supply budget: the ceiling, {ceiling / 1e3:.0f} mA. It is about {ceiling / hi:.0f} times the estimate, which covers what is listed under 'Not covered'.")
print(f"RESULT core_mA_low {lo / 1e3:.2f} high {hi / 1e3:.2f} ceiling {ceiling / 1e3:.2f}")
sys.exit(0 if ok else 1)
