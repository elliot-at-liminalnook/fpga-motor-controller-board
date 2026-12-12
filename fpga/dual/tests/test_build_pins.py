#!/usr/bin/env python3
"""build.py part 4 (pin_check.py), the check that every pin of the placed design is on the ball board/dual/circuit.py
gives it: shown able to fail. (Audit 2026-12-10, finding 30: part 4 used to count buffers and compare nothing.)

WHAT IT USES: the last real build (build/tang25k_pnr.json, the placed and routed design, and build/balls.json,
apicula's place-to-ball table that build.py writes). So run build.py first; without them this exits 2, "not run".

THE CASES. Each is the real placement, or a copy with one thing changed, put through pin_check.check():
  as built         every comparison passes (a port in make_cst.PENDING, on the board and not yet in the RTL, is OPEN)
  cst_swapped      a .cst with the balls of inh[0] and inl[0] (high and low gate command of one leg) swapped, and the
                   placement nextpnr would make from it (the two buffers' places swapped too). placed against the
                   .cst still agrees; "circuit" must FAIL and name both ports. This is the case the audit described.
  cst_only         the same .cst, with the real placement: "cst" must FAIL (nextpnr not obeying a line looks so).
  weak             one buffer's BEL_STRENGTH set to 3, a place the placer chose: "strength" must FAIL.
  bel_unknown      one buffer moved to a place that is no ball: "cst" and "circuit" must FAIL.
  two_modules      the routed file with a second module: "module" must FAIL with a message, not a traceback.
  renamed          the one module called something else than "top": must still be checked (the old KeyError).
With --full it also does the case for real: build.py --cst <swapped copy> --stop-after-pins, nextpnr and all (a few
minutes), and build.py must exit 1 with part 4's "circuit" line failing on inh[0] and inl[0].

NOT COVERED: whether apicula's pin table is right (it is the only open one). "listed" (circuit.py's pins against
the design's ports) has no planted case.

use: python3 test_build_pins.py [--full]       exit 0 pass, 1 fail, 2 not run (no build to read)
"""
import copy
import json
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
DUAL = HERE.parent
sys.path.insert(0, str(DUAL))
import make_cst  # noqa: E402
import pin_check  # noqa: E402

BUILD = DUAL / "build"
A, B = "inh[0]", "inl[0]"


def swapped_cst(text):
    balls = pin_check.cst_balls(text)
    out = re.sub(rf'IO_LOC "{re.escape(A)}" \w+;', f'IO_LOC "{A}" {balls[B]};', text)
    out = re.sub(rf'IO_LOC "{re.escape(B)}" \w+;', f'IO_LOC "{B}" {balls[A]};', out)
    assert out != text
    return out


def buffer_of(top, port):
    name, i = (port.split("[")[0], int(port.split("[")[1][:-1])) if "[" in port else (port, 0)
    bit = top["ports"][name]["bits"][i]
    for cname, c in top["cells"].items():
        if c["type"] in ("IBUF", "OBUF", "TBUF", "IOBUF") and bit in sum(c["connections"].values(), []):
            return cname
    raise KeyError(port)


def main():
    if not (BUILD / "tang25k_pnr.json").exists() or not (BUILD / "balls.json").exists():
        print("not run: no build/tang25k_pnr.json and build/balls.json; run build.py first")
        return 2
    real = json.load(open(BUILD / "tang25k_pnr.json"))["modules"]
    ball_at = json.load(open(BUILD / "balls.json"))
    cst = (DUAL / "tang25k.cst").read_text()
    rows, clock = make_cst.table(), (make_cst.CLOCK_PORT, make_cst.CLOCK_BALL)
    fails = 0

    def report(ok, text):
        nonlocal fails
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {text}")

    def run(modules, cst_text):
        return {k: (ok, t) for k, ok, t in pin_check.check(modules, cst_text, rows, clock, ball_at, make_cst.PENDING)}

    top_name = next(iter(real))
    top = real[top_name]
    got = run(real, cst)
    print("1. as built")
    for k, (ok, t) in got.items():
        print(f"     {'pass' if ok else 'FAIL'} {k}: {t[:200]}")
    report(all(ok for ok, _ in got.values()), "every comparison passes on the real build (ports in make_cst.PENDING are OPEN, not failed)")

    print("2. planted faults")
    import mapping
    mapped = json.loads((BUILD / "tang25k.json").read_text())["modules"]["tang25k_top"]
    report(mapping.startup_buffers(mapped), "all five startup enables follow ok36[1]")
    tbuf = next(c for c in mapped["cells"].values() if c["type"] == "TBUF")
    tbuf["type"] = "OBUF"
    report(not mapping.startup_buffers(mapped), "a push-pull substitution fails")
    tbuf["type"] = "TBUF"
    tbuf["connections"]["OEN"] = ["0"]
    report(not mapping.startup_buffers(mapped), "an always enabled pin fails")
    del mapped
    sw = swapped_cst(cst)
    moved = copy.deepcopy(real)
    a, b = buffer_of(moved[top_name], A), buffer_of(moved[top_name], B)
    at = moved[top_name]["cells"]
    at[a]["attributes"]["NEXTPNR_BEL"], at[b]["attributes"]["NEXTPNR_BEL"] = at[b]["attributes"]["NEXTPNR_BEL"], at[a]["attributes"]["NEXTPNR_BEL"]
    r = run(moved, sw)
    report(r["cst"][0] and not r["circuit"][0] and A in r["circuit"][1] and B in r["circuit"][1],
           f"cst_swapped: placed agrees with the swapped .cst ({r['cst'][0]}), and 'circuit' fails: {r['circuit'][1][-170:]}")
    r = run(real, sw)
    report(not r["cst"][0], f"cst_only: 'cst' fails: {r['cst'][1][-170:]}")
    weak = copy.deepcopy(real)
    weak[top_name]["cells"][a]["attributes"]["BEL_STRENGTH"] = format(3, "032b")
    r = run(weak, cst)
    report(not r["strength"][0], f"weak: 'strength' fails: {r['strength'][1][-120:]}")
    lost = copy.deepcopy(real)
    lost[top_name]["cells"][a]["attributes"]["NEXTPNR_BEL"] = "X40Y18/IOBA"
    r = run(lost, cst)
    report(not r["cst"][0] and not r["circuit"][0], f"bel_unknown: 'cst' and 'circuit' fail: {r['circuit'][1][-120:]}")
    two = dict(real, other={"ports": {}, "cells": {}})
    try:
        r = run(two, cst)
        report(not r["module"][0] and len(r) == 1, f"two_modules: 'module' fails with a message: {r['module'][1][:120]}")
    except Exception as e:                                  # noqa: BLE001
        report(False, f"two_modules: a traceback, not a message: {e!r}")
    r = run({"tang25k_top": top}, cst)
    report(r["module"][0] and r["circuit"][0], f"renamed: the module called 'tang25k_top' is still checked: {r['module'][1]}")

    if "--full" in sys.argv:
        print("3. for real: build.py with the swapped .cst (nextpnr, a few minutes)")
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "swapped.cst"
            f.write_text(sw)
            done = subprocess.run([sys.executable, str(DUAL / "build.py"), "--cst", str(f), "--stop-after-pins"], capture_output=True, text=True)
        lines = [l for l in done.stdout.splitlines() if "circuit.py's ball" in l]
        print("     " + "\n     ".join(l for l in done.stdout.splitlines() if l.strip().startswith(("PASS", "FAIL"))))
        report(done.returncode == 1 and lines and lines[0].strip().startswith("FAIL") and A in lines[0] and B in lines[0],
               f"build.py exits {done.returncode}; its line: {lines[0].strip()[:220] if lines else 'NOT PRINTED'}")
    print("PASS" if not fails else f"FAIL: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
