#!/usr/bin/env python3
"""Checks the FPGA's top for the module (rtl/tang25k_top.v) and its constraint files (tang25k.cst, tang25k.sdc).

  1. THE FILES ON DISK are the ones make_cst.py gives from board/dual/circuit.py today. A port that circuit.py has and
     the RTL does not have yet is printed OPEN if make_cst.PENDING names it (and the check FAILS once the RTL has
     it and PENDING still names it); any other such port fails.
  2. THE .cst, READ BACK WITHOUT make_cst.py: every port bit of dual_top.v but its clock has exactly one ball, and the
     50 MHz clock has E2; no ball twice; every ball is the one circuit.py's table gives, on the bank it gives; no ball
     has a loading or programming job (circuit.SECOND_JOBS_KEPT_CLEAR, the rule of board/dual/check.py part 5, which
     cannot be imported without running it); every port is LVCMOS33; no output has a pull of the pin's own.
     The set of ports is circuit.py's table less the PENDING ones, not a typed count.
     The banks are also read again from Gowin's own pin list (UG985, with pdftotext). If the PDF (out of git:
     board/datasheet-log.md says where it came from) or pdftotext is not here, that is a FAIL, "not run", not a pass.
     Then four faults are planted in a copy of the text, and each must be caught.
  4. THE PLL's NUMBERS, taken from the netlist yosys made (not from the comment in the Verilog), against the hand
     sums: 50 / 1 = 50 MHz at the phase detector, 50 x 1 x 18 = 900 MHz in the VCO, 900 / 25 = 36 MHz out; each
     inside Gowin's limits; and a search over every divider that confirms 900 MHz is the only VCO frequency that gives
     exactly 36 MHz. Tolerance: none, the sums are exact.
  3. yosys SYNTHESISES IT for the GW5A family, to one flat netlist of the kind nextpnr takes: LUT4 + ALU against the
     23,040 the part has (as fit.py counts), exactly one PLLA, five multiplier blocks (mul_dsp.v, built with
     MUL_DSP_GOWIN defined), no cell that is not a Gowin primitive, and input and output buffers on the pins and
     nowhere else; the buffers that can leave a pin undriven (TBUF) are on exactly the five pins tang25k_top.v
     section 4b names (the chip selects and CAN_TX), read from the netlist, not counted.
     The same again with a copy of dual_top.v that has the two-line "hold" change tang25k_top.v asks for.
  5. THE LOCK LOGIC, SIMULATED (Verilator, built with DUAL_TOP_HOLD): with a stand-in PLL whose LOCK comes up, drops
     for half a clock, and later drops for longer, and a stand-in dual_top that drives every output high, the pins
     stay low or undriven until LOCK has been high without a break for at least 2 ms, and again the moment LOCK
     falls; and dual_top's "hold" input is high at every clock edge where "go" is low and low where it is high.
     (The simulator shows "undriven" as 0: that five pins are undriven and not low is part 3's TBUF check.)

NOT COVERED HERE: placing, routing, timing at 36 MHz, the bitstream, what the open tools write for the PLL's
loop-filter settings, whether nextpnr reads the .cst and .sdc as written. Those are build.py's (since 2026-12-10).
NOT COVERED ANYWHERE: the real PLL (does it lock, what it gives before lock). Nothing has been loaded into a module.

Needs yosys and abc (as fit.py: from PATH or ~/.local/opt/arch-yosys, arch-abc) and Verilator (as test_motion.py).
About 25 seconds.
"""
import collections
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
FPGA = HERE.parent
ROOT = FPGA.parent
sys.path.insert(0, str(HERE))
import make_cst  # noqa: E402
circuit = make_cst.circuit

TOP = HERE / "rtl" / "tang25k_top.v"
DUAL = HERE / "rtl" / "dual_top.v"
OTHERS = [HERE / "rtl" / f for f in ("channel_core.v", "drv8353_cfg.v", "ads7038_link.v", "motion.v", "can_regs2.v", "identify.v", "foc_core2.v", "mul_dsp.v")] \
    + [FPGA / "trial" / "rtl" / f for f in ("pwm3.v", "quad_enc.v", "safety.v")] + [FPGA / "can" / "can_fd.v"]
LUTS = 23040
# Gowin DS1103-1.1.1E, table 3-37 (GW5A-25), p71 and p72 of 87, MHz. Lock time in ms.
FIN, PFD, VCO, FOUT, TLOCK_MS = (19, 800), (19, 87.5), (700, 1400), (5.469, 1400), 6
# Gowin UG306-1.0.9E, table 5-13, p74 of 124: the ranges of the dividers. Note 1 of table 5-12, p74: 2 ms.
RANGE = {"IDIV_SEL": (1, 64), "FBDIV_SEL": (1, 64), "MDIV_SEL": (2, 128), "ODIV0_SEL": (1, 128)}
LOCK_WATCH_MS = 2.0
# what a synthesised GW5A design may be made of here: yosys's own names for Gowin's primitives
ALLOWED = {"LUT1", "LUT2", "LUT3", "LUT4", "ALU", "DFF", "DFFE", "DFFR", "DFFRE", "DFFS", "DFFSE", "DFFC", "DFFCE", "DFFP", "DFFPE",
           "MUX2_LUT5", "MUX2_LUT6", "MUX2_LUT7", "MUX2_LUT8", "RAM16SDP4", "SPX9", "SDPX9B", "IBUF", "OBUF", "TBUF", "GND", "VCC", "PLLA",
           "MULTALU27X18", "DPX9B"}
# DPX9B (a block RAM with two ports that can each read and write) was added to the list on 2026-12-10: the CAN
# controller's two message memories map to it (yosys's gowin/brams_map_gw5a.v) now that the design is built with
# -nolutram, and nextpnr places it (build.py: 6 block RAMs of 56).
MULTIPLIERS = 5              # mul_dsp.v: one in each channel_core.v, one in each foc_core2.v, one in identify.v
HOLD_CHANGE = [("    input  wire clk,\n", "    input  wire clk, hold,\n"),
               ("    always @(posedge clk) if (rst) por <= por + 1'b1;\n",
                "    always @(posedge clk) if (hold) por <= 9'd0; else if (rst) por <= por + 1'b1;\n")]

fails = 0


def report(ok, text):
    global fails
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {text}")
    return ok


# ---------------------------------------------------------------- 1. the files on disk
print("1. the constraint files on disk against make_cst.py")
for name, want in (("tang25k.cst", make_cst.cst_text()), ("tang25k.sdc", make_cst.sdc_text())):
    path = HERE / name
    report(path.exists() and path.read_text() == want, f"{name} is what make_cst.py gives from circuit.py (run make_cst.py if not)")
for port in make_cst.missing():
    print(f"  OPEN  {port} is in circuit.py's table and not yet a port of tang25k_top.v, so it is not in tang25k.cst and not checked: "
          f"{make_cst.PENDING[port]}")
stale = [p for p in make_cst.PENDING if p in make_cst.directions()]
report(not stale, "make_cst.PENDING names no port that the RTL already has" + (f"  NOT SO: {stale}: take it out of PENDING" if stale else ""))


# ---------------------------------------------------------------- 2. the .cst read back
def dual_ports():
    """{port bit: 'input' or 'output'} of dual_top.v, read from its own port list; its clock left out."""
    text = DUAL.read_text()
    text = text[text.index("module dual_top"):]
    text = re.sub(r"//[^\n]*", "", text[text.index(") ("):text.index(");")])
    out = {}
    for way, width, names in re.findall(r"(input|output)\s+(?:wire|reg)\s*(\[\d+:0\])?\s*([\w\s,]+?)(?=\s*(?:,\s*(?:input|output)|$))", text):
        for name in filter(None, (n.strip() for n in names.split(","))):
            out.update({f"{name}[{i}]": way for i in range(int(width[1:width.index(':')]) + 1)} if width else {name: way})
    return {k: v for k, v in out.items() if k not in ("clk", "hold")}


def ug985_banks():
    """{ball: bank} from Gowin's pin list for the MG121N package, or None if the PDF or pdftotext is not here."""
    pdf = ROOT / "docs" / "datasheets" / "gowin_ug985e.pdf"
    if not pdf.exists() or not shutil.which("pdftotext"):
        return None
    lines = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout.split("\n")
    first = lines.index("Pin List MG121N")
    last = next(i for i, l in enumerate(lines) if i > first and l.startswith("Pin List") and "MG121N" not in l)
    found = {}
    for l in lines[first:last]:
        m = re.search(r"\bI/O\s+(\d+)\s.*\s([A-L]\d{1,2})(?:_\w+)?(?:\[\d\])?\s*$", l)
        if m:
            found[m[2]] = int(m[1])
    return found


def check_cst(text, ports, gowin):
    """Every way the .cst text is wrong, as a list of sentences. Empty is good."""
    bad = []
    loc, attr = collections.defaultdict(list), collections.defaultdict(list)
    for line in filter(None, (l.strip() for l in text.split("\n"))):
        m = re.fullmatch(r'IO_LOC "([^"]+)" (\w+);', line)
        a = re.fullmatch(r'IO_PORT "([^"]+)" ((?:\w+=\w+ ?)+);', line)
        if m:
            loc[m[1]].append(m[2])
        elif a:
            attr[a[1]].append(dict(kv.split("=") for kv in a[2].split()))
        else:
            bad.append(f"a line that is neither IO_LOC nor IO_PORT: {line}")
    want = dict(ports, **{make_cst.CLOCK_PORT: "input"})
    for port in want:
        if len(loc[port]) != 1:
            bad.append(f"{port} has {len(loc[port])} balls, not one")
        if len(attr[port]) != 1:
            bad.append(f"{port} has {len(attr[port])} IO_PORT lines, not one")
    bad += [f"{p} is in the file and is not a port" for p in set(loc) | set(attr) if p not in want]
    balls = [b for p in loc for b in loc[p]]
    bad += [f"ball {b} is used {n} times" for b, n in collections.Counter(balls).items() if n > 1]
    by_ball = {ball: (bank, job) for ball, bank, job in circuit.MODULE_IO.values()}
    table = {port: (net, ball, bank) for port, net, _, _, ball, bank in make_cst.table()}
    for port, way in ports.items():
        for ball in loc[port]:
            net, t_ball, t_bank = table.get(port, (None, None, None))
            if ball != t_ball:
                bad.append(f"{port} is on {ball}; circuit.py's table says {t_ball}")
            if ball not in by_ball:
                bad.append(f"{port}: ball {ball} is not a pin of the module's connectors")
                continue
            bank, job = by_ball[ball]
            if bank != t_bank:
                bad.append(f"{port}: ball {ball} is on bank {bank} in circuit.MODULE_IO, the table says {t_bank}")
            if gowin is not None and gowin.get(ball) != bank:
                bad.append(f"{port}: ball {ball} is on bank {gowin.get(ball)} in Gowin's pin list, circuit.py says {bank}")
            if any(w in job for w in circuit.SECOND_JOBS_KEPT_CLEAR):
                bad.append(f"{port}: ball {ball} has a loading or programming job ({job})")
        for a in attr[port]:
            if a.get("IO_TYPE") != "LVCMOS33":
                bad.append(f"{port} is not LVCMOS33")
            if port == "sys_ok" and a.get("PULL_MODE") != "DOWN":
                bad.append("sys_ok must pull down")
            if way == "output" and a.get("PULL_MODE") != "NONE":
                bad.append(f"{port} is an output with a pull of the pin's own ({a.get('PULL_MODE')})")
            if way == "output" and a.get("DRIVE") not in ("2", "4", "6", "8", "12", "16"):      # DS1103 table 2-5, p22
                bad.append(f"{port}: DRIVE={a.get('DRIVE')} is not a value the GW5A-25 has for LVCMOS33")
    if loc[make_cst.CLOCK_PORT] != [make_cst.CLOCK_BALL]:
        bad.append(f"the clock is on {loc[make_cst.CLOCK_PORT]}, not {make_cst.CLOCK_BALL}")
    if gowin is not None and gowin.get(make_cst.CLOCK_BALL) != make_cst.CLOCK_BANK:
        bad.append(f"Gowin's pin list has {make_cst.CLOCK_BALL} on bank {gowin.get(make_cst.CLOCK_BALL)}, not {make_cst.CLOCK_BANK}")
    return bad


print("2. tang25k.cst read back, against dual_top.v's ports and circuit.py")
ports = dual_ports()
gowin = ug985_banks()
on_disk = (HERE / "tang25k.cst").read_text() if (HERE / "tang25k.cst").exists() else ""
problems = check_cst(on_disk, ports, gowin)
for p in problems[:12]:
    print(f"        {p}")
n_out = sum(v == "output" for v in ports.values())
expected = {port for port, *_ in make_cst.table()} - set(make_cst.missing())
if set(ports) != expected:
    print(f"        dual_top.v's ports against circuit.py's table (less PENDING): only in dual_top.v {sorted(set(ports) - expected)}, "
          f"only in the table {sorted(expected - set(ports))}")
report(set(ports) == expected and not problems,
       f"{len(ports)} port bits of dual_top.v ({n_out} out, {len(ports) - n_out} in) and the clock: one ball each, none twice, "
       "each the table's ball on the table's bank, none with a loading job, all LVCMOS33, no output with its own pull")
if gowin is None:
    report(False, "the banks against Gowin's own pin list: NOT RUN, docs/datasheets/gowin_ug985e.pdf or pdftotext is not here "
                  "(the PDF is out of git: board/datasheet-log.md says where it came from). Not run is not a pass")
else:
    report(len(gowin) == 82, f"the banks agree with Gowin's pin list too (UG985, MG121N: {len(gowin)} I/O balls read, 82 expected: DS1103 table 1-2)")
print("        the clock's ball, E2, is not held to the loading-job rule: Sipeed wired it on the module (UG985 gives it D07/SSPI_WPN)")
first_out = next(p for p, w in ports.items() if w == "output")
PLANTED = [("two ports on one ball", lambda t: t.replace('IO_LOC "can_rx" H7;', 'IO_LOC "can_rx" H8;'), "H8 is used 2 times"),
           ("a port moved to a ball with a loading job", lambda t: t.replace('IO_LOC "enc_a[0]" F2;', 'IO_LOC "enc_a[0]" B2;'), "loading or programming job"),
           ("a port left out", lambda t: "\n".join(l for l in t.split("\n") if '"wdt_kick"' not in l), "wdt_kick has 0 balls"),
           ("a pull-up on an output the board pulls down", lambda t: t.replace(f'IO_PORT "{first_out}" IO_TYPE=LVCMOS33 DRIVE=8 PULL_MODE=NONE;',
                                                                           f'IO_PORT "{first_out}" IO_TYPE=LVCMOS33 DRIVE=8 PULL_MODE=UP;'), "pull of the pin's own")]
PLANTED.append(("a floating stop input biased to run", lambda t: t.replace(
    'IO_PORT "sys_ok" IO_TYPE=LVCMOS33 PULL_MODE=DOWN;', 'IO_PORT "sys_ok" IO_TYPE=LVCMOS33 PULL_MODE=UP;'), "sys_ok must pull down"))
for what, change, expect in PLANTED:
    changed = change(on_disk)
    caught = check_cst(changed, ports, gowin)
    report(changed != on_disk and any(expect in c for c in caught), f"planted: {what}: caught")


# ---------------------------------------------------------------- 3. synthesis
home = pathlib.Path.home() / ".local" / "opt"
env = dict(os.environ)
yosys = shutil.which("yosys") or str(home / "arch-yosys" / "usr" / "bin" / "yosys")
abc = shutil.which("yosys-abc") or shutil.which("abc") or str(home / "arch-abc" / "usr" / "bin" / "abc")
env["LD_LIBRARY_PATH"] = f"{home / 'arch-abc' / 'usr' / 'lib'}:{env.get('LD_LIBRARY_PATH', '')}"
if not pathlib.Path(yosys).exists():
    print("  FAIL  yosys is not installed: parts 3, 4 and 5 not run")
    sys.exit(1)


def script(files, define):
    """The yosys script. The modules are kept apart while the logic is made (-noflatten: fit.py explains why), and with
    -noflatten yosys would put a pin buffer on every module's ports, so the buffers are asked for by hand, for the top
    only (the iopadmap line is synth_gowin's own, from "yosys -h synth_gowin"). The netlist is made flat at the end."""
    opts = "-top tang25k_top -family gw5a -noflatten -noiopads -nolutram"
    return (f"read_verilog -sv -DMUL_DSP_GOWIN {define} {' '.join(map(str, files))}\n"
            f"synth_gowin {opts} -run begin:map_ffs\n"
            "iopadmap -bits -inpad IBUF O:I -outpad OBUF I:O -toutpad TBUF ~OEN:I:O -tinoutpad IOBUF ~OEN:O:I:IO tang25k_top\n"
            f"synth_gowin {opts} -run map_ffs:map_luts\n"
            f"abc -exe {abc} -lut 4 -dress\n"
            f"synth_gowin {opts} -run map_cells:vout\n"
            "flatten\nclean -purge\nwrite_json top.json\n")


def start(tmp, name, files, define=""):
    d = pathlib.Path(tmp) / name
    d.mkdir()
    shutil.copy(FPGA / "trial" / "rtl" / "sin1024.hex", d)
    (d / "top.ys").write_text(script(files, define))
    return d, subprocess.Popen([yosys, "-q", "-l", "top.log", "top.ys"], cwd=d, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def finish(d, proc):
    """(cells of the flat top by type, the PLLA's parameters, the top's ports) or a string saying what went wrong."""
    _, err = proc.communicate()
    if proc.returncode != 0:
        return f"yosys failed: {err[-1200:]}"
    mods = {n: m for n, m in json.load(open(d / "top.json"))["modules"].items() if not m.get("attributes", {}).get("blackbox")}
    if list(mods) != ["tang25k_top"]:
        return f"the netlist is not one flat module: {list(mods)}"
    top = mods["tang25k_top"]
    cells = collections.Counter(c["type"] for c in top["cells"].values())
    plls = [c["parameters"] for c in top["cells"].values() if c["type"] == "PLLA"]
    bit_port = {b: f"{k}[{i}]" if len(v["bits"]) > 1 else k for k, v in top["ports"].items() for i, b in enumerate(v["bits"])}
    tbuf = sorted(bit_port.get(b, "?") for c in top["cells"].values() if c["type"] == "TBUF" for b in c["connections"].get("O", []))
    return cells, plls, {f"{k}[{i}]" if len(v["bits"]) > 1 else k: v["direction"] for k, v in top["ports"].items() for i in range(len(v["bits"]))}, tbuf


def judge(result, label):
    if isinstance(result, str):
        report(False, f"{label}: {result}")
        return None
    cells, plls, top_ports, tbuf = result
    used = sum(cells[f"LUT{i}"] for i in range(1, 5)) + cells["ALU"]
    regs = sum(n for k, n in cells.items() if k.startswith("DFF"))
    print(f"        {label}: LUT4 {used - cells['ALU']}, ALU {cells['ALU']}: {used} of {LUTS} ({100 * used / LUTS:.0f} %); registers {regs}")
    report(used <= LUTS, f"{label}: the logic is within {LUTS} LUT4 places")
    report(cells["PLLA"] == 1, f"{label}: exactly one PLLA ({cells['PLLA']})")
    report(cells["MULTALU27X18"] == MULTIPLIERS, f"{label}: {cells['MULTALU27X18']} multiplier blocks (MULTALU27X18), one for each of the {MULTIPLIERS} mul_dsp.v")
    odd = sorted(set(cells) - ALLOWED)
    report(not odd, f"{label}: every cell is a Gowin primitive, no black box left over" + (f" (not so: {odd})" if odd else ""))
    want = dict(ports, **{make_cst.CLOCK_PORT: "input"})
    n_in, n_o = sum(v == "input" for v in want.values()), sum(v == "output" for v in want.values())
    report(top_ports == want, f"{label}: its pins are dual_top.v's ports and the 50 MHz clock, each the same way round ({len(top_ports)})")
    report(cells["IBUF"] == n_in and cells["OBUF"] + cells["TBUF"] == n_o and cells["TBUF"] == 5,
           f"{label}: pin buffers on the pins and nowhere else: {cells['IBUF']} in, {cells['OBUF']} out, {cells['TBUF']} that can be undriven "
           f"(want {n_in}, {n_o - 5}, 5)")
    report(tbuf == sorted(UNDRIVEN) == sorted(undriven_in_rtl()),
           f"{label}: the buffers that can leave a pin undriven are on {tbuf}; tang25k_top.v section 4b names {sorted(UNDRIVEN)}; "
           f"its 'go ? ... : 1'bz' lines are on {sorted(undriven_in_rtl())}")
    return plls[0] if len(plls) == 1 else None


# tang25k_top.v section 4b: left undriven until "go", so the board's pull-ups and the isolator set them
UNDRIVEN = {"adc_cs_n[0]", "adc_cs_n[1]", "cs_drv_n[0]", "cs_drv_n[1]", "can_tx"}


def undriven_in_rtl():
    return set(re.findall(r"assign\s+(\w+(?:\[\d\])?)\s*=\s*go\s*\?\s*d_\w+(?:\[\d\])?\s*:\s*1'bz\s*;", TOP.read_text()))


print("3. yosys, synth_gowin -family gw5a -noflatten, to one flat JSON netlist (about 10 s)")
has_hold = bool(re.search(r"input\s+wire\s+clk\s*,\s*hold\b", DUAL.read_text()))
with tempfile.TemporaryDirectory() as tmp:
    main = start(tmp, "as_is", [TOP, DUAL] + OTHERS, "-DDUAL_TOP_HOLD" if has_hold else "")
    other = None
    patched_ok = True
    if not has_hold:
        text = DUAL.read_text()
        patched_ok = all(text.count(old) == 1 for old, _ in HOLD_CHANGE)
        if patched_ok:
            for old, new in HOLD_CHANGE:
                text = text.replace(old, new)
            copy = pathlib.Path(tmp) / "dual_top.v"
            copy.write_text(text)
            other = start(tmp, "with_hold", [TOP, copy] + OTHERS, "-DDUAL_TOP_HOLD")
    pll = judge(finish(*main), "tang25k_top with dual_top.v as it is" + (" (it has the hold input: built with DUAL_TOP_HOLD)" if has_hold else ""))
    if has_hold:
        print("        dual_top.v already has the hold input: BUILD WITH -DDUAL_TOP_HOLD, as this did")
    elif not patched_ok:
        report(False, "the two lines of dual_top.v that tang25k_top.v asks to change are no longer there as written: bring its section 5 up to date")
    else:
        judge(finish(*other), "with the two-line hold change, in a copy of dual_top.v")

# ---------------------------------------------------------------- 4. the PLL's numbers
print("4. the PLL's numbers, read from the netlist, against the hand sums and Gowin's limits")
if pll is None:
    report(False, "no single PLLA in the netlist to read")
else:
    def num(key, default):
        v = pll.get(key, default)
        return int(v, 2) if isinstance(v, str) and set(v) <= set("01") and len(v) > 8 else int(v)
    # defaults: yosys's cells_xtra_gw5a.v, the same as UG306 table 5-13
    idiv, fbdiv, mdiv, odiv = num("IDIV_SEL", 1), num("FBDIV_SEL", 1), num("MDIV_SEL", 8), num("ODIV0_SEL", 8)
    fin = float(pll.get("FCLKIN", "100.0"))
    fpfd = fin / idiv                       # UG306 p71: Fpfd = Fclkin / IDIV
    fvco = fpfd * fbdiv * mdiv              # UG306 p71: Fclkfb = Fpfd * FBDIV, Fvco = Fclkfb * MDIV (internal feedback)
    fout = fvco / odiv                      # UG306 p71: Fclkoutx = Fvco / ODIVx
    print(f"        FCLKIN {fin:g}, IDIV {idiv}, FBDIV {fbdiv}, MDIV {mdiv}, ODIV0 {odiv}: "
          f"{fin:g} / {idiv} = {fpfd:g} MHz; x {fbdiv} x {mdiv} = {fvco:g} MHz; / {odiv} = {fout:g} MHz")
    report((fin, fpfd, fvco, fout) == (50.0, 50.0, 900.0, 36.0), "the same as by hand: 50 MHz in, 50 MHz at the phase detector, 900 MHz VCO, 36 MHz out (exact)")
    report(FIN[0] <= fin <= FIN[1] and PFD[0] <= fpfd <= PFD[1] and VCO[0] <= fvco <= VCO[1] and FOUT[0] <= fout <= FOUT[1],
           f"inside DS1103 table 3-37: in {FIN[0]} to {FIN[1]}, phase detector {PFD[0]} to {PFD[1]}, VCO {VCO[0]} to {VCO[1]}, out {FOUT[0]} to {FOUT[1]} MHz")
    report(all(lo <= v <= hi for v, (lo, hi) in zip((idiv, fbdiv, mdiv, odiv), RANGE.values())),
           "each divider inside UG306 table 5-13: IDIV and FBDIV 1 to 64, MDIV 2 to 128, ODIV0 1 to 128")
    frac = num("MDIV_FRAC_SEL", 0), num("ODIV0_FRAC_SEL", 0)
    rest = {k: v for k, v in pll.items() if k not in ("FCLKIN", "IDIV_SEL", "FBDIV_SEL", "MDIV_SEL", "ODIV0_SEL", "MDIV_FRAC_SEL", "ODIV0_FRAC_SEL")}
    report(frac == (0, 0) and rest == {"CLKOUT0_EN": "TRUE", "CLKFB_SEL": "INTERNAL"},
           "no fraction in use, feedback inside, output 0 on, and nothing else moved from its default (ICP_SEL, LPF_RES, LPF_CAP are left alone: "
           "gowin_pack works out its own, build.py part 6)")
    vcos = {50.0 / i * k for i in range(1, 65) if PFD[0] <= 50.0 / i <= PFD[1] for k in range(2, 64 * 128 + 1)
            if VCO[0] <= 50.0 / i * k <= VCO[1] for o in range(1, 129) if 50.0 / i * k == 36.0 * o}
    report(vcos == {900.0}, f"searched every whole divider: the only VCO frequency that gives exactly 36 MHz is {sorted(vcos)} MHz")
    width = re.search(r"reg \[(\d+):0\] seen", TOP.read_text())
    watch = 2 ** (int(width[1]) + 1) / 50e6 * 1e3 if width else 0
    report(watch >= LOCK_WATCH_MS, f"LOCK is watched for 2^{int(width[1]) + 1 if width else '?'} clocks of 50 MHz = {watch:.2f} ms; UG306 asks for at least {LOCK_WATCH_MS:g} ms. "
                                   f"With the lock time, {TLOCK_MS} ms at most: {TLOCK_MS + watch:.1f} ms to \"go\"")

# ---------------------------------------------------------------- 5. the lock logic, simulated
print("5. the lock logic, simulated with a stand-in PLL and a stand-in dual_top that drives every output high (DUAL_TOP_HOLD)")
UP, GLITCH, DROP, BACK, END = 1000, 60000, 750000, 750010, 1350000      # in clocks of 50 MHz: what the stand-in LOCK does
STUBS = f"""
module PLLA #(parameter FCLKIN = "", IDIV_SEL = 1, FBDIV_SEL = 1, MDIV_SEL = 8, MDIV_FRAC_SEL = 0, ODIV0_SEL = 8, ODIV0_FRAC_SEL = 0,
              CLKOUT0_EN = "", CLKFB_SEL = "") (
    input CLKIN, CLKFB, RESET, PLLPWD, RESET_I, RESET_O, input [2:0] PSSEL, input PSDIR, PSPULSE, SSCPOL, SSCON,
    input [6:0] SSCMDSEL, input [2:0] SSCMDSEL_FRAC, input MDCLK, input [1:0] MDOPC, input MDAINC, input [7:0] MDWDI,
    output LOCK, CLKOUT0);
    // LOCK: up at clock {UP}; low for the half clock after the falling edge of clock {GLITCH}; low from {DROP} to {BACK}
    reg [31:0] n = 0; reg dip = 0;
    always @(posedge CLKIN) begin n <= n + 1; dip <= 0; end
    always @(negedge CLKIN) dip <= (n == {GLITCH});
    assign LOCK = n >= {UP} && !dip && !(n >= {DROP} && n < {BACK});
    assign CLKOUT0 = CLKIN;      // the frequency does not matter to this logic
endmodule
module dual_top (input clk, hold, output [5:0] inh, inl, output [1:0] fpga_en, cs_drv_n, input [1:0] nfault,
    output [1:0] adc_sclk, adc_cs_n, adc_mosi, input [1:0] adc_miso_a, adc_miso_b, enc_a, enc_b, enc_z, trip,
    output [1:0] trip_reset, input can_rx, sys_ok, output can_tx, output wdt_kick);
    assign {{inh, inl, fpga_en, cs_drv_n, adc_sclk, adc_cs_n, adc_mosi, trip_reset, can_tx, wdt_kick}} = {{26{{1'b1}}}};
endmodule
// the shell: the same pins, and the two internal lines part 5 compares, "go" and dual_top's "hold"
module tb (input clk50, output [5:0] inh, inl, output [1:0] fpga_en, cs_drv_n, adc_sclk, adc_cs_n, adc_mosi, trip_reset,
           output can_tx, wdt_kick, go, hold);
    tang25k_top dut (.clk50(clk50), .inh(inh), .inl(inl), .fpga_en(fpga_en), .cs_drv_n(cs_drv_n), .nfault(2'b11),
        .adc_sclk(adc_sclk), .adc_cs_n(adc_cs_n), .adc_mosi(adc_mosi), .adc_miso_a(2'b0), .adc_miso_b(2'b0),
        .enc_a(2'b0), .enc_b(2'b0), .enc_z(2'b0), .trip(2'b0), .trip_reset(trip_reset), .can_rx(1'b1), .sys_ok(1'b1), .can_tx(can_tx), .wdt_kick(wdt_kick));
    assign go = dut.go;
    assign hold = dut.dual.hold;
endmodule
"""
MAIN = f"""
#include "Vtb.h"
#include <cstdio>
int main() {{
    Vtb t;
    long first = -1, second = -1, fell = -1, early = 0, hold_wrong = 0; bool was = false;
    for (long c = 0; c < {END}; c++) {{
        t.clk50 = 1; t.eval();
        if (t.hold != !t.go) hold_wrong++;
        // Verilator shows an undriven output as 0, so for the five pins that can be undriven "0" here means "low or
        // undriven". That they are undriven and not low is part 3's count of five TBUF cells, not this simulation.
        bool on = t.inh || t.inl || t.fpga_en || t.trip_reset || t.wdt_kick || t.adc_sclk || t.adc_mosi
                  || t.adc_cs_n || t.cs_drv_n || t.can_tx;
        bool all = t.inh == 63 && t.inl == 63 && t.fpga_en == 3 && t.trip_reset == 3 && t.wdt_kick && t.adc_sclk == 3 && t.adc_mosi == 3
                  && t.adc_cs_n == 3 && t.cs_drv_n == 3 && t.can_tx;
        if (on && !all) early++;                        // some pins on and not others: never wanted
        if (on && !was) {{ if (first < 0) first = c; else if (second < 0) second = c; }}
        if (!on && was && fell < 0) fell = c;
        was = on;
        t.clk50 = 0; t.eval();
    }}
    printf("%ld %ld %ld %ld %ld\\n", first, fell, second, early, hold_wrong);
}}
"""
V = home / "arch-verilator" / "usr"
exe = V / "bin" / "verilator" if (V / "bin" / "verilator").exists() else shutil.which("verilator")
if not exe:
    report(False, "Verilator is not installed: not simulated")
else:
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "stubs.v").write_text(STUBS)
        (d / "main.cpp").write_text(MAIN)
        venv = dict(os.environ, VERILATOR_ROOT=str(V / "share" / "verilator")) if (V / "bin" / "verilator").exists() else dict(os.environ)
        b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-Wno-fatal", "-DDUAL_TOP_HOLD", "--top-module", "tb", "-Mdir", str(d / "obj"),
                            str(TOP), str(d / "stubs.v"), str(d / "main.cpp"), "-o", "t"], env=venv, capture_output=True, text=True)
        if b.returncode:
            report(False, "Verilator could not build the simulation: " + (b.stdout + b.stderr)[-1500:])
        else:
            first, fell, second, early, hold_wrong = map(int, subprocess.run([str(d / "obj" / "t")], capture_output=True, text=True).stdout.split())
            # by hand: the count starts again on the clock after the dip (GLITCH + 1), runs 2^19 clocks, and two more
            # 36 MHz clocks (here the same clock) carry "ok" to "go": within a few clocks of GLITCH + 2^19
            by_hand = GLITCH + 2 ** 19
            report(0 <= first - by_hand <= 4, f"the pins come on at clock {first}; by hand {by_hand} (the dip at {GLITCH}, then 2^19 = 524288) and up to 4 more. "
                                              f"Without the half-clock dip it would have been {UP + 2 ** 19}: the dip was seen")
            report((first - GLITCH) / 50e6 * 1e3 >= LOCK_WATCH_MS, f"that is {(first - GLITCH) / 50e3:.2f} ms of unbroken LOCK, at least {LOCK_WATCH_MS:g} ms")
            report(fell == DROP, f"they go off at clock {fell}, the clock LOCK falls ({DROP}), not later")
            report(0 <= second - (BACK + 2 ** 19) <= 4, f"and come back at clock {second}; by hand {BACK + 2 ** 19} and up to 4 more")
            report(early == 0, "at no clock are some pins on and others off: all 26 output bits switch together")
            report(hold_wrong == 0, f"dual_top's hold is the opposite of go at every one of {END:,} clock edges (it is wrong at {hold_wrong})")
        # planted: hold tied low (dual_top never held). The hold check must see it
        text = TOP.read_text()
        if text.count(".hold(!go),") != 1:
            report(False, "planted: the line '.hold(!go),' is not in tang25k_top.v exactly once")
        else:
            (d / "planted.v").write_text(text.replace(".hold(!go),", ".hold(1'b0),"))
            b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-Wno-fatal", "-DDUAL_TOP_HOLD", "--top-module", "tb", "-Mdir", str(d / "obj2"),
                                str(d / "planted.v"), str(d / "stubs.v"), str(d / "main.cpp"), "-o", "t"], env=venv, capture_output=True, text=True)
            wrong = int(subprocess.run([str(d / "obj2" / "t")], capture_output=True, text=True).stdout.split()[4]) if not b.returncode else 0
            report(wrong > 0, f"planted: hold tied low: caught at {wrong} clock edges")

print("NOT checked here: place and route, timing at 36 MHz, the bitstream, whether nextpnr reads tang25k.cst and tang25k.sdc as written:")
print("             those are build.py's. NOT checked anywhere: the PLL itself on the part. Nothing has been loaded into a module.")
print("PASS" if not fails else f"FAIL: {fails}")
sys.exit(1 if fails else 0)
