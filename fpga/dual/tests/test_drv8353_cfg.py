"""drv8353_cfg.v against a DRV8353RS serial port written from the datasheet (drv8353_cfg_harness.cpp).

What is checked:
  1. the words. They are built HERE from the datasheet's field tables (TI SLVSDY6A p59 to p63), not copied from the
     module, and the registers the model ends with must equal them. The module's own parameters must agree too.
  2. every figure of the datasheet's timing table (p18) and the frame's form (p54, p55): the model counts each breach.
  3. the hand-shake: ok only after every read-back, fail and never ok on a wrong read-back, on a data wire stuck high
     or low, on the driver's FAULT bit, and on a start before the driver is ready.
  4. enable lost in mid-sequence (the model's registers go back to reset), then raised again: the whole lot is redone.
  5. planted faults, each in a changed COPY of the module, each of which must be caught: the wrong clock edge, one bit
     of one word, chip select high for too short a time, the answer read before the pull-up has raised the wire.
  6. a hand calculation of how long the sequence takes, against the simulation (within 2 clocks).

Not covered: the real part (nothing here is measured); the FPGA's own pin delays; the 50 pF the model takes for the
shared data wire (an allowance, no reference); the driver losing its registers while "go" stays high, which is for
whoever drives "go" (../DRV8353.md); the join with channel_core.v, which does not exist yet.

Build directory: DRV8353_CFG_BUILD if set, else a temporary one.
"""
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
RTL = HERE.parent / "rtl" / "drv8353_cfg.v"
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"

# ---- the words, from the datasheet's tables
IDRIVEP = [50, 50, 100, 150, 300, 350, 400, 450, 550, 600, 650, 700, 850, 900, 950, 1000]             # mA, p60 table 15
IDRIVEN = [100, 100, 200, 300, 600, 700, 800, 900, 1100, 1200, 1300, 1400, 1700, 1800, 1900, 2000]    # mA, p60 table 15
TDRIVE = [500, 1000, 2000, 4000]                                                                       # ns, p61 table 16
DEAD = [50, 100, 200, 400]                                                                             # ns, p62 table 17
DEG = [1, 2, 4, 8]                                                                                     # us, p62 table 17
VDS = [0.06, 0.07, 0.08, 0.09, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.5, 2.0]             # V, p62 table 17
WANT = {
    2: 1 << 10,                                                                   # OCP_ACT; six commands (PWM_MODE 00b)
    3: 0b011 << 8 | IDRIVEP.index(300) << 4 | IDRIVEN.index(300),                 # unlocked; 300 mA, 300 mA
    4: 0 << 10 | TDRIVE.index(2000) << 8 | IDRIVEP.index(300) << 4 | IDRIVEN.index(300),   # CBC 0
    5: 0 << 10 | DEAD.index(400) << 8 | 0b00 << 6 | DEG.index(4) << 4 | VDS.index(0.6),    # TRETRY 0; latched
    6: 0 << 10 | 1 << 9 | 0 << 8 | 0b10 << 6 | 1 << 5 | 0b11,                     # VREF_DIV, CSA_GAIN as reset; DIS_SEN; SEN_LVL 1 V
}
RESET = "000 3ff 7ff 169 283"
WANT_REGS = " ".join(f"{WANT[a]:03x}" for a in range(2, 7))
WANT_FRAMES = " ".join(f"W{a}:{WANT[a]:03x}/16 R{a}:000/16" for a in range(2, 7)) + " R0:000/16"
WANT_READS = " ".join(f"{a}:{WANT[a]:03x}" for a in range(2, 7)) + " 0:000"
# by hand: the word counter starts at 16; 11 words of 512 clocks; the last ends when the counter is back at 15
CLOCKS = (512 - 16) + 10 * 512 + 16

MUTANTS = [
    ("the wrong clock edge (SDI changes on the edge that takes it)", "sclk <= bits && !c[3];", "sclk <= bits && c[3];"),
    ("one bit of one word (0x329 written as 0x328)", "W5 = 11'h329", "W5 = 11'h328"),
    ("chip select high for 278 ns between words", "if (c[8:4] == 5'd14) cs_n <= 1'b0;", "", "mosi <= bits && tx;", "mosi <= bits && tx; if (c == 9'h019) cs_n <= 1'b0;"),
    ("the answer read 167 ns after the clock edge, before the pull-up has raised the wire", "(c[3:0] == 4'd15)", "(c[3:0] == 4'd7)"),
]

fails = 0


def line(ok, text):
    global fails
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {text}")


def build(d, name, source):
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator"))
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else "verilator"
    b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-Wno-fatal", "--top-module", "drv8353_cfg", "-Mdir", str(d / name),
                        str(source), str(HERE / "drv8353_cfg_harness.cpp"), "-o", "t"], env=env, capture_output=True, text=True)
    if b.returncode:
        print(b.stdout[-3000:], b.stderr[-3000:])
        sys.exit(1)
    return d / name / "t"


def run(exe, *args):
    out = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True)
    if out.returncode:
        print(out.stdout[-2000:], out.stderr[-2000:])
        sys.exit(1)
    return {k: v.strip() for k, v in (row.split("=", 1) for row in out.stdout.splitlines() if "=" in row)}


# A word cut short by go falling is the one thing allowed to break the frame's form: the driver ignores a word that
# has not 16 clocks (p55). If the cut comes while the clock is high, or under 50 ns after it fell, the model counts
# that too. A cut during the HIGH half of the 16th clock leaves a word of 16 rising edges: the model ignores it, but
# a real part might take it, with its last bit uncertain. That could only be a write to one of registers 2 to 6
# (the address went out long before), and the sequence that follows writes and reads back all five, so it cannot
# survive into "ok". Nothing else may be broken, and none more than once. In the design go falls only when the
# FPGA takes ENABLE low, which resets the registers anyway (../DRV8353.md, section 6).
def cut_only(broken):
    names = re.findall(r"\[(.+?) x(\d+)\]", broken)
    return all(n in ("not 16 clocks", "clock high when chip select rises", "tH_nSCS") and k == "1" for n, k in names)


def good(r, cut=False):
    """Everything a finished, correct configuration must show."""
    return (r["ok"] == "1" and r["fail"] == "0" and r["busy"] == "0" and r["fail_ever"] == "0" and r["ok_and_busy"] == "0"
            and r["regs"] == WANT_REGS and (cut_only(r["broken"]) if cut else r["broken"] == "") and r["cs_n"] == "1" and r["sclk"] == "0")


def refused(r):
    return r["ok"] == "0" and r["ok_ever"] == "0" and r["fail"] == "1" and r["busy"] == "0" and r["cs_n"] == "1" and r["sclk"] == "0"


def main(d):
    text = RTL.read_text()
    print("drv8353_cfg.v against a DRV8353RS serial port written from the datasheet (SLVSDY6A)")
    params = {int(a): int(v, 16) for a, v in re.findall(r"parameter \[10:0\] W(\d) = 11'h([0-9A-Fa-f]+)", text)}
    line(params == WANT, "the module's five words are the ones built here from the datasheet's field tables: "
         + ", ".join(f"0x{a:02x} = 0x{WANT[a]:03X}" for a in range(2, 7)))
    exe = build(d, "obj", RTL)

    r = run(exe, "normal")
    line(r["ok"] == "1" and r["fail"] == "0" and r["busy"] == "0", f"normal: it ends with ok, not fail, not busy (ok {r['ok']}, fail {r['fail']}, busy {r['busy']})")
    line(r["regs"] == WANT_REGS, f"normal: the driver's registers 2 to 6 end as {r['regs']}; intended {WANT_REGS} (reset: {RESET})")
    line(r["frames"] == WANT_FRAMES, "normal: eleven words of 16 clocks, in order: write then read each of 2 to 6, then read 0"
         + ("" if r["frames"] == WANT_FRAMES else f" (got {r['frames']})"))
    line(r["broken"] == "", "normal: no timing figure of p18 broken, clock low at both chip-select edges" + (f" (broken: {r['broken']})" if r["broken"] else ""))
    line(r["reads"] == WANT_READS, f"normal: the values handed out with rd_valid are {r['reads']}")
    line(r["ok_and_busy"] == "0" and r["ok_and_fail"] == "0", "normal: ok is never high with busy or with fail")
    line(abs(int(r["clocks_to_ok"]) - CLOCKS) <= 2, f"normal: {r['clocks_to_ok']} clocks from go to ok; by hand {CLOCKS} ({CLOCKS / 36:.0f} us), within 2")
    line(r["words_after_end"] == "0" and r["cs_n"] == "1" and r["sclk"] == "0", "normal: afterwards chip select stays high and the clock low (20,000 clocks watched)")

    bad = []
    for frame in (1, 3, 5, 7, 9):
        for bit in range(11):
            c = run(exe, "corrupt", frame, bit)
            if not refused(c):
                bad.append((frame, bit))
    line(not bad, "a read-back with one bit changed (each of the 11 bits of each of the 5 read-backs, 55 runs): fail, and never ok"
         + (f" (not refused: {bad})" if bad else ""))
    c = run(exe, "corrupt", 4, 3)
    line(good(c), "one bit changed in what comes back during a WRITE (the register's old value, which is not used): still ok")
    for name, what in (("stuck1", "the data wire stuck HIGH (no driver answering)"), ("stuck0", "the data wire stuck LOW")):
        c = run(exe, name)
        line(refused(c), f"{what}: fail, and never ok")
    c = run(exe, "fault")
    line(refused(c) and c["regs"] == WANT_REGS, "the driver's FAULT bit set in register 0: fail, and never ok (the registers were written all the same)")
    c = run(exe, "early")
    line(refused(c) and "word before tREADY" in c["broken"] and c["regs"] == RESET,
         "go only 0.5 ms after enable (the driver is not ready, p18): fail, never ok, registers still at reset")

    for at in (700, 2500, 5000):
        c = run(exe, "drop", at)
        line(c["busy_at_drop"] == "1" and c["after_drop_regs"] == RESET and c["after_drop_ok"] == "0" and c["after_drop_busy"] == "0"
             and c["after_drop_cs_n"] == "1" and c["ok_before_second"] == "0" and good(c, cut=True),
             f"enable and go dropped {at} clocks into the sequence (registers back at reset, no ok), then raised: ok, registers {c['regs']}; broken: {c['broken'] or 'nothing'}")
    c = run(exe, "again")
    line(c["first_ok"] == "1" and c["first_regs"] == WANT_REGS and c["after_drop_ok"] == "0" and c["after_drop_regs"] == RESET and good(c)
         and len(c["frames"].split()) == 22,
         "enable and go dropped after a good configuration: ok falls within 2 clocks; raised again: all eleven words again, ok")
    worst = []
    for at in range(600, 1200, 7):
        for low in (1, 2, 9):
            c = run(exe, "blip", at, low)
            if not good(c, cut=True):
                worst.append((at, low, c["broken"]))
    line(not worst, "go low for 1, 2 or 9 clocks at 86 different moments of a word (258 runs): nothing broken but the one word cut short, and ok at the end"
         + (f" (first: {worst[0]})" if worst else ""))

    print("planted faults, each in a changed copy of the module: the normal case must NOT pass")
    for k, (what, *changes) in enumerate(MUTANTS):
        changed = text
        for old, new in zip(changes[0::2], changes[1::2]):
            if changed.count(old) != 1:
                line(False, f"{what}: the text to change was found {changed.count(old)} times, not once")
            changed = changed.replace(old, new)
        src = d / f"mutant{k}.v"
        src.write_text(changed)
        m = run(build(d, f"obj{k}", src), "normal")
        caught = not (good(m) and m["frames"] == WANT_FRAMES)
        why = (f"broken: {m['broken']}" if m["broken"] else f"registers {m['regs']}" if m["regs"] != WANT_REGS else f"ok {m['ok']}, fail {m['fail']}")
        line(caught, f"{what}: caught ({why})")


if os.environ.get("DRV8353_CFG_BUILD"):
    where = pathlib.Path(os.environ["DRV8353_CFG_BUILD"])
    where.mkdir(parents=True, exist_ok=True)
    main(where)
else:
    with tempfile.TemporaryDirectory() as tmp:
        main(pathlib.Path(tmp))
sys.exit(1 if fails else 0)
