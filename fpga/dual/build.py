#!/usr/bin/env python3
"""Build the two-channel design for the Tang Primer 25K with the open tools: synthesise, place and route, check the
timing and the pins, pack the file to load, and read that file back.

    yosys (synth_gowin)  ->  nextpnr-himbaechel (Gowin)  ->  apicula's gowin_pack  ->  build/tang25k.fs

THIS IS THE REAL TEST OF "DOES IT FIT". fit.py only counts. What this checks, and fails on:
  1. yosys makes one flat netlist (the recipe is test_cst.py's), with the five multipliers in the part's own
     multiplier blocks and none built from logic cells.
  2. nextpnr places and routes it with tang25k.cst, with no error, and no warning but the three known ones (an input
     pin's dedicated wire to a flip-flop not used, for enc.a and the two adc.miso_a; README "Three warnings").
  3. Timing after routing, as nextpnr works it out: both clocks are known to it under their own names, each was held
     to the frequency it needs (so tang25k.sdc was applied to the right nets), and each can run at least MARGIN
     faster than needed. The slowest path is printed.
     THE MULTIPLIER BLOCKS are not in nextpnr's sums: it has no delay figures for them and leaves every path into and
     out of one untimed. mul_dsp.v puts a flip-flop directly before every input and after every output, so each such
     path is flip-flop, wire, block, wire, flip-flop. This script checks that this is so in the placed netlist, adds
     up the routed wire delays itself (pnr_facts.py says how), and adds the largest delay apicula's table has for
     any multiplier. Its wire sum is first tried on nextpnr's own critical paths: every piece must match to 1 ps.
  4. Every port of the placed design is on the ball board/dual/circuit.py gives it, and on the ball the .cst gives it;
     every pin buffer was held there by the .cst, not chosen by the placer; circuit.py's pins and the design's are
     the same set. The ball of a place is looked up in apicula's own pin table for the MG121N package
     (pnr_facts.py), not taken from nextpnr's log. pin_check.py does it and says how; tests/test_build_pins.py
     plants faults in it (a .cst with two balls swapped among them) and must see each fail.
     Until 2026-12-10 this part counted buffers and compared nothing (audit 2026-12-10, finding 30).
  5. gowin_pack writes the file.
  6. The file is read back with apicula's gowin_unpack: the PLL's four dividers in it are the ones in the Verilog;
     the loop-filter settings in it (ICP_SEL, the resistor A_LPF_RES_SEL, KVCO, FLDCOUNT) are the ones gowin_pack's
     own formula gives for 50 MHz and 900 MHz; the PLL's RESET is driven by a flip-flop in the placed netlist, not tied
     off (tang25k_top.v section 3a). LPF_CAP is NOT checked: gowin_unpack does not show it.
The figures are kept in build/report.txt. They are what this build gave; only the limits above are checked, not
the exact figures the README quotes.

NOT CHECKED, and it cannot be here:
  - The file has never been loaded into a module. Nothing here has run on the part.
  - Every delay is from apicula's tables, which its authors took from Gowin's tools' data; Gowin publishes no such
    table. The data sheet gives only three clock-to-output figures for the multiplier block (DS1103 table 3-30).
  - Which row of apicula's multiplier table belongs to the block as used here (27 x 18, through its adder) is not
    known; the largest in the table is used. The clock is taken to reach every flip-flop at the same moment.
  - That the multiplier block multiplies as set up: mul_dsp.v checks that on the part, each time it starts.
  - The PLL's loop-filter settings are apicula's own formula, not Gowin's software's answer. Whether the PLL locks
    with them is not known. The 50 MHz clock reaches the PLL over the ordinary clock network, not a pin-to-PLL wire.
  - Paths between the two clocks (the lock logic in tang25k_top.v crosses with two flip-flops and direct clears).

The tools: yosys and abc as fit.py finds them; nextpnr 0.11.1 built from source and apicula 0.36 (the owner's
permission, 2026-12-10), under ~/.local/opt/fpga-tools. EXITS 2, HAVING CHECKED NOTHING, if they are not there: that is
"not run", not a pass, and the Makefile says so.

usage: build.py [--seed N] [--cst FILE] [--stop-after-pins]
                                 about five minutes. Seed 1 is the build that counts and goes to build/;
                                 any other seed goes to build/seed_N/ and is for seeing how much the result moves.
                                 --cst builds with another pin file (into build/cst_NAME/): tests/test_build_pins.py
                                 uses it to plant a fault. --stop-after-pins ends after part 4.
"""
import collections
import json
import os
import pathlib
import mapping
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
FPGA = HERE.parent
home = pathlib.Path.home() / ".local" / "opt"
TOOLS = home / "fpga-tools"
FILES = [HERE / "rtl" / f for f in ("tang25k_top.v", "dual_top.v", "channel_core.v", "drv8353_cfg.v", "ads7038_link.v", "motion.v", "can_regs2.v", "identify.v", "foc_core2.v", "mul_dsp.v")] \
    + [FPGA / "trial" / "rtl" / f for f in ("pwm3.v", "quad_enc.v", "safety.v")] + [FPGA / "can" / "can_fd.v"]
DEVICE, FAMILY, PACKAGE, SPEED = "GW5A-LV25MG121NC1/I0", "GW5A-25A", "MBGA121N", "C1/I0"
NEED = {"clk36": 36.0, "clk50_IBUF_I_O": 50.0}          # MHz. The names are tang25k.sdc's (make_cst.py explains the second)
MARGIN = 1.10                                           # each clock must manage 10 % more than it needs. No reference: design decision
PLL = {"A_IDIV_SEL": 1, "A_FBDIV_SEL": 1, "A_MDIV_SEL": 18, "A_ODIV0_SEL": 25}      # tang25k_top.v; test_cst.py part 4 does the sums
FREF, FVCO = 50.0, 900.0
MULTIPLIERS = 5
sys.path.insert(0, str(HERE))
import make_cst  # noqa: E402  (board/dual/circuit.py's pin table)
import pin_check  # noqa: E402
seed = sys.argv[sys.argv.index("--seed") + 1] if "--seed" in sys.argv else "1"
CST = pathlib.Path(sys.argv[sys.argv.index("--cst") + 1]).resolve() if "--cst" in sys.argv else HERE / "tang25k.cst"
BUILD = HERE / "build" if seed == "1" else HERE / "build" / f"seed_{seed}"
if CST != HERE / "tang25k.cst":
    BUILD = HERE / "build" / f"cst_{CST.stem}"

env = dict(os.environ)
yosys = shutil.which("yosys") or str(home / "arch-yosys" / "usr" / "bin" / "yosys")
abc = shutil.which("yosys-abc") or shutil.which("abc") or str(home / "arch-abc" / "usr" / "bin" / "abc")
nextpnr = shutil.which("nextpnr-himbaechel") or str(TOOLS / "nextpnr-install" / "bin" / "nextpnr-himbaechel")
pack = shutil.which("gowin_pack") or str(TOOLS / "venv" / "bin" / "gowin_pack")
unpack = str(pathlib.Path(pack).with_name("gowin_unpack"))
env["LD_LIBRARY_PATH"] = f"{home / 'arch-abc' / 'usr' / 'lib'}:{home / 'arch-build' / 'usr' / 'lib'}:{env.get('LD_LIBRARY_PATH', '')}"
missing = [tool for tool in (yosys, nextpnr, pack, unpack) if not pathlib.Path(tool).exists()]
if missing:
    print(f"NOT RUN: fpga/dual/build.py needs {', '.join(missing)}. Nothing was built and nothing was checked. This is not a pass.")
    sys.exit(2)
# the Python that has apicula in it: the one gowin_pack itself starts with
first = open(pack).readline().strip()
apy = first[2:].split()[0] if first.startswith("#!") else sys.executable

ok = True
lines = []


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}", flush=True)
    lines.append(f"{'PASS' if passed else 'FAIL'}  {text}")


def stop():
    (BUILD / "report.txt").write_text("\n".join(lines) + "\n")
    sys.exit(1)


BUILD.mkdir(parents=True, exist_ok=True)
for old in ("tang25k_pnr.json", "routed.sdf", "tang25k.fs", "timing.json", "nextpnr.log", "unpacked.v", "balls.json"):
    (BUILD / old).unlink(missing_ok=True)               # so that nothing below can be read from an earlier build
shutil.copy(FPGA / "trial" / "rtl" / "sin1024.hex", BUILD)
print("The two-channel design, built for the Tang Primer 25K (GW5A-LV25MG121N)")
print("1. yosys")
opts = "-top tang25k_top -family gw5a -noflatten -noiopads -nolutram"
(BUILD / "top.ys").write_text(
    f"read_verilog -sv -DDUAL_TOP_HOLD -DMUL_DSP_GOWIN {' '.join(map(str, FILES))}\n"
    f"{mapping.comparators('tang25k_top')}"
    f"synth_gowin {opts} -run begin:map_ffs\n"
    "iopadmap -bits -inpad IBUF O:I -outpad OBUF I:O -toutpad TBUF ~OEN:I:O -tinoutpad IOBUF ~OEN:O:I:IO tang25k_top\n"
    f"synth_gowin {opts} -run map_ffs:map_luts\n"
    f"{mapping.lut4(abc)}"
    f"synth_gowin {opts} -run map_cells:vout\n"
    "flatten\nclean -purge\nwrite_json tang25k.json\n")
done = subprocess.run([yosys, "-q", "-l", "yosys.log", "top.ys"], cwd=BUILD, env=env, capture_output=True, text=True)
report(done.returncode == 0, "one flat netlist, build/tang25k.json" if done.returncode == 0 else f"yosys failed: {done.stderr[-800:]}")
if not ok:
    stop()
mapped = json.loads((BUILD / "tang25k.json").read_text())["modules"]["tang25k_top"]
report(mapping.startup_buffers(mapped), "ADC selects, driver selects and CAN TX are high impedance until ok36[1]")
if not ok:
    stop()
kinds = collections.Counter(c["type"] for c in mapped["cells"].values())
del mapped
report(kinds["MULTALU27X18"] == MULTIPLIERS, f"{kinds['MULTALU27X18']} multiplier blocks (MULTALU27X18) in it; the design has {MULTIPLIERS} mul_dsp.v")

print(f"2. nextpnr-himbaechel, device {DEVICE}, seed {seed}, pins from {CST.name} (a few minutes)")
done = subprocess.run([nextpnr, "--json", "tang25k.json", "--write", "tang25k_pnr.json", "--device", DEVICE, "--vopt", f"family={FAMILY}",
                       "--vopt", f"cst={CST}", "--sdc", str(HERE / "tang25k.sdc"), "--seed", seed,
                       "--placer-heap-beta", "0.76", "--sdf", "routed.sdf", "--report", "timing.json", "--log", "nextpnr.log", "-q"], cwd=BUILD, env=env, capture_output=True, text=True)
log = (BUILD / "nextpnr.log").read_text() if (BUILD / "nextpnr.log").exists() else ""
errors = [line for line in log.splitlines() if line.startswith("ERROR")]
routed = done.returncode == 0 and not errors and (BUILD / "tang25k_pnr.json").exists()
report(routed, "placed and routed, no error" if routed else f"nextpnr failed: {(errors or [done.stderr[-600:]])[:3]}")
used = {name: (int(n), int(of)) for name, n, of in re.findall(r"Info:\s+(\w+):\s+(\d+)/\s*(\d+)\s+\d+%", log)}
if used:
    print("        what it used: " + "; ".join(f"{name} {n} of {of} ({100 * n / of:.0f} %)" for name, (n, of) in used.items() if n and of > 1))
    lines.append("used: " + "; ".join(f"{name} {n} of {of}" for name, (n, of) in used.items() if n and of > 1))
warnings = [line for line in log.splitlines() if line.startswith("Warning")]
# Dedicated-route warnings: an input pin's buffer could not use its short
# dedicated wire to a flip-flop, so ordinary wires were used. Routed and timed like any other net. Any other warning
# fails, so a new one is read before it is accepted (the 2026-12-10 claims review, finding 44)
KNOWN_WARNING = re.compile(r"Warning: Failed to route net 'dual\.ch\[\d\]\.core\.(enc\.a|adc\.miso_a)' from \S+ to \S+ using dedicated routing\.")
known = [w for w in warnings if KNOWN_WARNING.fullmatch(w.strip())]
unknown = [w for w in warnings if w not in known]
if done.returncode == 0:
    report(not unknown, f"nextpnr's warnings: {len(known)} of the known kind (a pin's dedicated wire to a flip-flop not used)"
           + (f"; NOT KNOWN ({len(unknown)}): {[w[:160] for w in unknown[:3]]}" if unknown else ", no other"))
if not ok:
    lines.extend(errors)
    stop()

print("3. timing after routing")
timing = json.load(open(BUILD / "timing.json"))
fmax = {clock: (d["achieved"], d["constraint"]) for clock, d in timing.get("fmax", {}).items()}
report(set(fmax) == set(NEED), f"the clocks nextpnr timed are {sorted(fmax)}; tang25k.sdc names {sorted(NEED)}")
for clock, (got, asked) in sorted(fmax.items()):
    need = NEED.get(clock)
    if need is None:
        continue
    report(abs(asked - need) < 0.01 * need, f"clock {clock}: nextpnr held it to {asked:.2f} MHz; it needs {need:g} MHz (so the .sdc reached this net)")
    report(got >= need * MARGIN, f"clock {clock}: {got:.1f} MHz possible, {need:g} MHz needed: {100 * (got / need - 1):+.0f} % (at least {100 * (MARGIN - 1):+.0f} % asked)")
    lines.append(f"clock {clock}: {got:.2f} MHz possible, {need:g} needed, held to {asked:.2f}")
for path in timing.get("critical_paths", []):
    if path["from"] == path["to"] and path["from"].endswith("clk36"):
        segs = path["path"]
        total = sum(s["delay"] for s in segs)
        wires = sum(s["delay"] for s in segs if s["type"] == "routing")
        cells_in = sum(1 for s in segs if s["type"] == "logic")
        text = (f"the slowest path on clk36: {total:.1f} ns of the {1000 / NEED['clk36']:.1f} ns there are, from {segs[0]['from']['cell']} to {segs[-1]['to']['cell']}: "
                f"{cells_in} logic cells one after another ({total - wires:.1f} ns) and the wires between ({wires:.1f} ns)")
        print("        " + text)
        lines.append(text)

facts_run = subprocess.run([apy, str(HERE / "pnr_facts.py"), str(BUILD), FAMILY, PACKAGE, SPEED, str(FREF), str(FVCO)], capture_output=True, text=True)
if facts_run.returncode != 0:
    report(False, f"pnr_facts.py failed, so the multiplier paths, the pins and the PLL were not checked: {facts_run.stderr[-600:]}")
    stop()
facts = json.loads(facts_run.stdout)
cal, tab = facts["calib"], facts["table"]
report(cal["pieces"] >= 10 and cal["differ"] == 0 and cal["unfollowed"] == 0,
       f"this script's wire-delay sum against nextpnr's own, on the {cal['pieces']} routed pieces of its critical paths: {cal['differ']} differ by more than 1 ps, "
       f"{cal['unfollowed']} could not be followed" + (f"; e.g. {cal['examples'][:1]}" if cal["examples"] else ""))
period = 1000.0 / NEED["clk36"]
report(len(facts["dsp"]) == MULTIPLIERS, f"{len(facts['dsp'])} multiplier blocks placed")
worst_sum = 0.0
for name, d in sorted(facts["dsp"].items()):
    pure = not d["odd"] and d["inputs"] == 45 and d["outputs"] == 45
    report(pure, f"{name} at {d['bel']}: {d['inputs']} inputs each straight from a flip-flop, {d['outputs']} outputs each to one flip-flop"
                 + (f"  NOT SO: {d['odd'][:2]}" if d["odd"] else ""))
    wrong = {k: v for k, v in d["params"].items() if k.endswith("_CLK") and v != "BYPASS"}
    report(not wrong, f"{name}: every register inside the block is switched off (BYPASS)" + (f"  NOT SO: {wrong}" if wrong else ""))
    total = (tab["clk_q_ps"] + d["in_ps"] + tab["mult_ps"] + d["out_ps"] + tab["setup_ps"]) / 1000
    worst_sum = max(worst_sum, total)
    spare = period - (total - tab["mult_ps"] / 1000)
    report(total * MARGIN <= period,
           f"{name}: flip-flop {tab['clk_q_ps'] / 1000:.2f} + wires in {d['in_ps'] / 1000:.2f} + block {tab['mult_ps'] / 1000:.2f} + out to flip-flop {d['out_ps'] / 1000:.2f} "
           f"+ set-up {tab['setup_ps'] / 1000:.2f} = {total:.2f} ns of {period:.2f} ns. The block could take up to {spare:.1f} ns")
lines.append(f"multiplier paths: worst {worst_sum:.2f} ns of {period:.2f} ns, with {tab['mult_ps'] / 1000:.2f} ns for the block (apicula's {tab['mult_arc']}, the largest it has; speed grade {tab['speed']})")
print(f"        the block's {tab['mult_ps'] / 1000:.2f} ns is apicula's largest figure for any multiplier ({tab['mult_arc']}); Gowin publishes none")

print(f"4. the pins, as placed, against board/dual/circuit.py and {CST.name}, through apicula's pin table for the package")
cst_text = CST.read_text()
want = pin_check.cst_balls(cst_text)
modules = json.load(open(BUILD / "tang25k_pnr.json"))["modules"]
ball_at = {v["bel"]: ball for ball, v in facts["balls"].items()}
(BUILD / "balls.json").write_text(json.dumps(ball_at))           # for tests/test_build_pins.py
report(len(ball_at) == 82, f"apicula's table for the {PACKAGE} package has {len(ball_at)} balls with a pin buffer; Gowin's data sheet says 82 (DS1103 table 1-2)")
for key, passed, text in pin_check.check(modules, cst_text, make_cst.table(), (make_cst.CLOCK_PORT, make_cst.CLOCK_BALL), ball_at, make_cst.PENDING):
    report(passed, text)
if len(modules) != 1:
    stop()
top = next(iter(modules.values()))
settings = collections.Counter()
for name, cell in top["cells"].items():
    if cell["type"] in ("IBUF", "OBUF", "TBUF", "IOBUF"):
        settings[" ".join(sorted(k[1:] for k in cell["attributes"] if k.startswith("&")))] += 1
print("        the pin settings nextpnr carried over: " + "; ".join(f"{n} x {s}" for s, n in sorted(settings.items())))
ins = sum(1 for line in cst_text.split("\n") if "PULL_MODE=UP" in line)
report(settings.get("IO_TYPE=LVCMOS33 PULL_MODE=UP", 0) == ins and sum(settings.values()) == len(want) and all("IO_TYPE=LVCMOS33" in s for s in settings),
       f"every pin is LVCMOS33, and {ins} have the pin's own pull-up, as in {CST.name}")
if "--stop-after-pins" in sys.argv:
    (BUILD / "report.txt").write_text("\n".join(lines) + "\n")
    print("stopped after part 4, as asked")
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

print("5. gowin_pack")
done = subprocess.run([pack, "-d", FAMILY, "-o", "tang25k.fs", "tang25k_pnr.json"], cwd=BUILD, env=env, capture_output=True, text=True)
fs = BUILD / "tang25k.fs"
report(done.returncode == 0 and fs.exists() and fs.stat().st_size > 100000, f"build/tang25k.fs written, {fs.stat().st_size if fs.exists() else 0} bytes"
       if done.returncode == 0 else f"gowin_pack failed: {(done.stderr or done.stdout)[-800:]}")
if not ok:
    stop()

print("6. the file read back with gowin_unpack: the PLL")
pll_cell = [c for c in top["cells"].values() if c["type"] == "PLLA"]
done = subprocess.run([unpack, "-d", FAMILY, "-o", "unpacked.v", "tang25k.fs"], cwd=BUILD, env=env, capture_output=True, text=True)
slots = re.findall(r"Slot: \d+ (\{.*\})", done.stdout)
(BUILD / "unpacked.v").unlink(missing_ok=True)          # 27 MB, and only the PLL line it prints is used
if done.returncode != 0 or len(slots) != 1 or len(pll_cell) != 1:
    report(False, f"gowin_unpack did not give exactly one PLL ({len(slots)}), or failed: {(done.stderr or '')[-400:]}")
else:
    back = json.loads(slots[0].replace("'", '"'))
    report(all(back.get(k) == v for k, v in PLL.items()),
           "the dividers in the file: " + ", ".join(f"{k[2:-4]} {back.get(k)}" for k in PLL) + f"; the Verilog asks for {', '.join(str(v) for v in PLL.values())}: 50 / 1 x 1 x 18 / 25 = 36 MHz")
    report(all(back.get(f"A_ODIV{i}_FRAC_SEL", 0) == 0 for i in range(1)) and back.get("A_MDIV_FRAC_SEL") == 0, "no fraction in either divider")
    p = facts["pll"]
    report(back.get("A_ICP_SEL") == p["icp"] and back.get("KVCO") == p["kvco"] and back.get("FLDCOUNT") == p["fldcount"]
           and back.get("A_LPF_RES_SEL") == p["res_code"],
           f"the loop filter in the file is what gowin_pack's formula gives for {FREF:g} MHz at the phase detector and {FVCO:g} MHz in the oscillator: "
           f"ICP_SEL {back.get('A_ICP_SEL')}, resistor number {p['r_idx']} (stored as {back.get('A_LPF_RES_SEL')}, wanted {p['res_code']}), KVCO {back.get('KVCO')}, "
           f"FLDCOUNT {back.get('FLDCOUNT')}. apicula's formula, NOT Gowin's software's answer")
    if "A_LPF_CAP_SEL" in back:
        report(back["A_LPF_CAP_SEL"] == p["cap_code"], f"the loop filter's capacitor in the file: {back['A_LPF_CAP_SEL']}, gowin_pack writes {p['cap_code']} (\"0\")")
    else:
        print(f"        NOT CHECKED: the loop filter's capacitor. gowin_pack writes A_LPF_CAP_SEL \"0\" (code {p['cap_code']}), and gowin_unpack does not show it")
    # the PLL's RESET (tang25k_top.v section 3a) must reach the PLL from a register, not be tied to a constant
    rst_bits = [b for b in pll_cell[0]["connections"].get("RESET", []) if isinstance(b, int)]
    drivers = [c["type"] for c in top["cells"].values() for port, bits in c["connections"].items()
               if c.get("port_directions", {}).get(port) == "output" and set(bits) & set(rst_bits)]
    report(len(rst_bits) == 1 and len(drivers) == 1 and drivers[0].startswith("DFF") and back.get("A_RESET_EN") == 50,
           f"the PLL's RESET is driven by {drivers or pll_cell[0]['connections'].get('RESET')} (a flip-flop wanted: tang25k_top.v section 3a), "
           f"and A_RESET_EN in the file is {back.get('A_RESET_EN')} (50 = TRUE, apicula's attrids; gowin_pack writes TRUE whatever the design, so that half only "
           "confirms the file was read)")
    print(f"        the PLL is at {pll_cell[0]['attributes'].get('NEXTPNR_BEL')}; the Verilog leaves ICP_SEL and LPF_RES at \"X\" and gowin_pack does not read them")
    lines.append(f"PLL in the file: {back}")

(BUILD / "report.txt").write_text("\n".join(lines) + "\n")
print("NOT checked: nothing has been loaded into a module; every delay is from apicula's tables, not Gowin's; that the multiplier blocks")
print("             multiply (mul_dsp.v checks itself on the part); that the PLL locks with apicula's loop-filter settings.")
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
