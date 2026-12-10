#!/usr/bin/env python3
"""identify.v (the motor identification sequencer) against the findings of board/reviews/audit-2026-12-10.md.

Run:  python3 fpga/dual/tests/test_identify_audit.py                       exit 0 = all pass, 1 = a FAIL
      python3 fpga/dual/tests/test_identify_audit.py --rtl /path/to/rtl     another copy (identify.v and mul_dsp.v)
Build directory: IDENTIFY_AUDIT_BUILD if set, else a temporary one. Takes about half a minute.

identify.v runs alone, against a stand-in for the motor and the current loop written in identify_audit_harness.cpp
(its first lines say what it is). Every run is fixed: no random numbers. "Tick" is one PWM period.

What is checked, finding by finding:
  11  a phase comes loose in RAMP2 (the current reads 0): the run must give up with flag 1 ("no current"), and the
      voltage must stay between 0 and the smaller of V_MAX and twice RAMP1's voltage (plus one SLEW step).
      Before the fix it climbed to full scale and wrapped to full negative.
  13  the current never settles (it swings +-40 counts against a tolerance of 9), starting in RAMP2, SET2, each of
      STEP's two waits, or ROT1: the run must end within TIMEOUT ticks with the new flag 8 ("did not settle") and
      the outputs at zero. And the sensor: flickering between two counts must not stop the run (it is allowed one
      count), a rotor creeping a count every block must (it ends with flag 8).
  21  a run abandoned in STEP, then started again: 'waiting' must be 0 afterwards, and the second run must wait in
      RAMP2 for the rotor to settle as long as a run from reset does (at least 80 % of it).
  22  i_test above i_max (register 32): neither current reference may exceed i_max, nor the stand-in's current
      i_max plus 15 % (the open-loop ramp overshoots by its lag: SLEW 4 x 20 ticks x 2 = 160 counts, 8 % of 2000).
      A start with i_test (as limited) below 64, above 16383, zero or negative, or i_max zero or negative, must be
      refused: flags 0x10, never active.
  29  after a whole run, a start while the bridge is not running: flags 0x10 and every result figure 0.
Plus a clean run from reset, which must end done, with no error flag and 7 pole pairs.

NOT covered: a real motor (the stand-in has no inertia while steered, and no noise but the planted swing); the
two-channel wiring in dual_top.v (i_max reaches identify there; sim/16_identify runs that); the measured figures'
accuracy (sim/16_identify).
"""
import os
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
V = pathlib.Path.home() / ".local/opt/arch-verilator/usr"
RTL = pathlib.Path(sys.argv[sys.argv.index("--rtl") + 1]) if "--rtl" in sys.argv else HERE.parent / "rtl"
RAMP2, SET2, STEP, ROT1 = 2, 3, 4, 11
V_MAX, SLEW, TIMEOUT = 16384, 4, 16383
fails = 0


def line(ok, text):
    global fails
    fails += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {text}")


def build(d):
    env = dict(os.environ, VERILATOR_ROOT=str(V / "share/verilator"))
    exe = V / "bin/verilator" if (V / "bin/verilator").exists() else "verilator"
    src = (RTL / "identify.v").read_text()
    has_imax = "i_max" in src[:src.index(");")]                  # the port list
    b = subprocess.run([str(exe), "--cc", "--exe", "--build", "-Wno-fatal", "--public-flat-rw", "--top-module", "identify",
                        "-Mdir", str(d), "-CFLAGS", "-O1" + (" -DHAS_IMAX" if has_imax else ""),
                        str(RTL / "identify.v"), str(RTL / "mul_dsp.v"), str(HERE / "identify_audit_harness.cpp"), "-o", "t"],
                       env=env, capture_output=True, text=True)
    if b.returncode:
        print(b.stdout[-3000:], b.stderr[-3000:])
        sys.exit(1)
    return d / "t", has_imax


def run(exe, scenario):
    out = subprocess.run([str(exe), scenario], capture_output=True, text=True)
    if out.returncode:
        print(out.stdout[-2000:], out.stderr[-2000:])
        sys.exit(1)
    return {k: int(v) for k, v in (row.split("=", 1) for row in out.stdout.splitlines() if "=" in row)}


def fl(f):
    return f"0x{f:03x}"


def main(d):
    print(f"identify.v against the 2026-12-10 audit findings 11, 13, 21, 22, 29 ({RTL / 'identify.v'})")
    exe, has_imax = build(d)
    if not has_imax:
        print("  (this identify.v has no i_max input: the stand-in's i_max is not connected)")
    ERR = 0x1E | 0x100

    c = run(exe, "clean")
    line(c["active"] == 0 and c["flags"] & 1 and not c["flags"] & ERR and c["pairs"] == 7 and c["r_dv"] > 0,
         f"a clean run from reset ends done in {c['ticks']} ticks: flags {fl(c['flags'])}, {c['pairs']} pole pairs (7), r_dv {c['r_dv']}")

    print("finding 11: RAMP2 walks the open-loop voltage with no limit")
    r = run(exe, "open_ramp2")
    bound = min(V_MAX, 2 * r["vb_ramp1"]) + SLEW
    line(r["active"] == 0 and r["flags"] & 2 and r["vd_min"] >= 0 and r["vd_max"] <= bound,
         f"phase opened in RAMP2 (RAMP1 ended at {r['vb_ramp1']}): active {r['active']} after {r['ticks']} ticks, flags {fl(r['flags'])} "
         f"(want bit 1), vd_set between {r['vd_min']} and {r['vd_max']} (want 0 to {bound})")

    print("finding 13: no timeout in RAMP2, SET2, STEP, ROT1")
    # Each swing starts as the state begins its wait for 'settled' (waiting 0 in RAMP2 and SET2), so the run cannot
    # legitimately leave the state first: then the limit is TIMEOUT ticks from there (plus one 64-tick margin).
    for name, sc in (("RAMP2", f"wobble:{RAMP2}:-1:0"), ("SET2", f"wobble:{SET2}:-1:0"), ("STEP's first wait, repeat 3", f"wobble:{STEP}:3:0"),
                     ("STEP's second wait, repeat 3", f"wobble:{STEP}:3:1"), ("ROT1", f"wobble:{ROT1}:-1:-1")):
        w = run(exe, sc)
        line(w["reached"] and w["active"] == 0 and w["ticks"] <= TIMEOUT + 64 and w["flags"] & 0x101 == 0x101
             and w["vd_set"] == 0 and w["id_ref"] == 0 and w["iq_ref"] == 0,
             f"the current swings +-40 counts from {name} on: active {w['active']} after {w['ticks']} ticks (want 0 within {TIMEOUT + 64}), "
             f"flags {fl(w['flags'])} (want bits 8 and 0)")
    f = run(exe, "flicker")
    line(f["active"] == 0 and f["flags"] & 1 and not f["flags"] & ERR and f["pairs"] == 7,
         f"the sensor flickers between two counts all run long: active {f['active']} after {f['ticks']} ticks, flags {fl(f['flags'])} (want done, no error)")
    k = run(exe, "creep")
    line(k["active"] == 0 and k["flags"] & 0x100,
         f"the rotor creeps a count every 32 ticks all run long: active {k['active']} after {k['ticks']} ticks, flags {fl(k['flags'])} (want bit 8)")

    print("finding 21: 'waiting' is not cleared when a run is abandoned or started")
    a = run(exe, "abandon")
    line(a["waiting_before"] == 1 and a["abandoned_active"] == 0 and a["abandoned_flags"] & 0x10 and a["waiting_after"] == 0,
         f"abandoned in STEP while waiting: active {a['abandoned_active']}, flags {fl(a['abandoned_flags'])}, waiting {a['waiting_after']} afterwards (want 0)")
    line(a["waiting_at_ramp2"] == 0 and a["ramp2_ticks"] >= 0.8 * c["ramp2_ticks"] and a["flags"] & 1 and not a["flags"] & ERR,
         f"started again: waiting {a['waiting_at_ramp2']} on entering RAMP2, {a['ramp2_ticks']} ticks there (a run from reset: {c['ramp2_ticks']}), "
         f"flags {fl(a['flags'])} at the end")

    print("finding 22: the test current bypasses i_max, and i_test is not range-checked")
    m = run(exe, "limit:4000:2000")
    line(m["ref_peak"] <= 2000 and m["i_peak"] <= 2000 * 1.15 and m["flags"] & 1 and not m["flags"] & ERR,
         f"i_test 4000 with i_max 2000: largest reference {m['ref_peak']} (want <= 2000), largest current {m['i_peak']} (want <= 2300), flags {fl(m['flags'])}")
    for it, im, why in ((-4000, 13902, "i_test negative"), (0, 13902, "i_test 0 (its value after reset)"), (20, 13902, "i_test 20, below 64"),
                        (20000, 32767, "i_test 20000, above 16383"), (2000, 0, "i_max 0"), (2000, -100, "i_max negative")):
        q = run(exe, f"refuse:{it}:{im}")
        line(q["ever_active"] == 0 and q["flags"] == 0x10, f"start refused with {why}: ever active {q['ever_active']}, flags {fl(q['flags'])} (want 0x010)")

    print("finding 29: a refused start shows the last motor's figures")
    figs = ("r_dv", "r_di", "r_tau", "r_moved", "r_dvq", "r_ds")
    line(c["ref_flags"] == 0x10 and all(c["ref_" + k] == 0 for k in figs),
         f"after a whole run, a start with the bridge not running: flags {fl(c['ref_flags'])}, figures "
         + ", ".join(f"{k} {c['ref_' + k]}" for k in figs) + " (want 0x010 and all 0)")


if os.environ.get("IDENTIFY_AUDIT_BUILD"):
    where = pathlib.Path(os.environ["IDENTIFY_AUDIT_BUILD"])
    where.mkdir(parents=True, exist_ok=True)
    main(where)
else:
    with tempfile.TemporaryDirectory() as tmp:
        main(pathlib.Path(tmp))
print("FAILED" if fails else "All passed.")
sys.exit(1 if fails else 0)
