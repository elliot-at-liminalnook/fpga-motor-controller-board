"""Run the programmable-logic path of the pinned friction-free clamp test.

The project's saved Verilator build is checked against the pin. Runs that change
the sensor recompile only the pinned test bench and link it to the saved logic,
which takes seconds. With no change that program must repeat the saved trace.

FQ=1 rounds the sensor input to the Arm path's 12-bit steps, 8 A / 1638.4 = 4.883 mA.
FHOLD holds each rounded value for that many 36 MHz ticks: 257 gives seven values per
50 us update, as on the Arm path. The noise field is the pinned stimulus field:
uniform, fresh every 36 MHz tick, in amperes either side.

rerun             the saved program, compared with the recorded trace
drag N            fixed friction of N newton-metres at the output
reverse FQ HOLD   rounded sensor input (0 1 = control: must equal the saved program)
noise A [DRAG]    sensor noise of +-A amperes, with optional friction
preload GF FQ     same clamp, average force moved by GF gram-force, rounding FQ
Each command takes about a minute under bin/light.
"""
import fcntl, hashlib, json, os, shutil, subprocess as sp, sys
from pathlib import Path
import numpy as np
from studies.smoothfinger import pinned as p

RESULT = p.HERE / "logic.json"
VERILATOR = Path.home() / ".local/opt/arch-verilator/usr/share/verilator/include"


def relink():
    """Compile the pinned test bench with one rounding hook and link the saved, unchanged logic."""
    check(); wd = p.OUT / "reverse"; exe = wd / "Vmachine"
    if exe.exists() and exe.stat().st_mtime > Path(__file__).stat().st_mtime: return wd
    tmp = p.OUT / f"reverse.{os.getpid()}"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    sp.run(["tar", "x", "-C", str(tmp)], input=p.git("archive", p.PIN, "revc/plant", "revc/tools/dyno.cpp"), check=True)
    lab = tmp / "revc/plant/lab.hpp"
    text = p.swap(lab.read_text(), "pcb.sensor_mv[i]=(fault.flip_current && i<3)?-mv:mv;", """pcb.sensor_mv[i]=(fault.flip_current && i<3)?-mv:mv;
            { static const double fq=std::getenv("FQ")?std::atof(std::getenv("FQ")):0.;
              static const int fh=std::getenv("FHOLD")?std::atoi(std::getenv("FHOLD")):1;
              static double keep[6]={}; const double lsb=8./1638.4*5.; // mV per 12-bit code at 5 mOhm
              if(fq>0){ if(now%unsigned(fh)==0)keep[i]=std::round(pcb.sensor_mv[i]/(fq*lsb))*fq*lsb; pcb.sensor_mv[i]=keep[i]; } }""")
    lab.write_text(p.swap(text, "#pragma once\n", "#pragma once\n#include <cstdlib>\n"))
    sp.run(["g++", "-Os", "-w", "-DVERILATOR=1", "-DVM_COVERAGE=0", "-DVM_SC=0", "-DVM_TIMING=0", "-DVM_TRACE=0", "-faligned-new", "-fcf-protection=none",
            "-I", str(SAVED), "-I", str(VERILATOR), "-I", str(VERILATOR / "vltstd"), str(tmp / "revc/tools/dyno.cpp"),
            *(str(SAVED / f) for f in ("verilated.o", "verilated_threads.o", "Vmachine__ALL.a")), "-pthread", "-latomic", "-o", str(tmp / "Vmachine")], check=True)
    shutil.copy(SAVED / "sin1024.hex", tmp); shutil.rmtree(wd, ignore_errors=True); tmp.replace(wd); return wd


SAVED = p.REPO / "revc/out/model/dynamic_composite-e2fc7663b0016ed5d9"  # the project's own earlier build, read only


def check():
    made = json.loads((SAVED / "inputs.json").read_text())["inputs"]
    for f, want in made.items():
        if f.startswith("revc/out"): continue  # generated logic; covered by the byte-identical trace below
        if hashlib.sha256(p.git("show", f"{p.PIN}:{f}")).hexdigest() != want: raise SystemExit("saved build differs from the pin: " + f)
    if hashlib.sha256((SAVED / "Vmachine").read_bytes()).hexdigest() != (SAVED / "receipt").read_text().strip(): raise SystemExit("saved program changed")


def saved():
    check(); wd = p.OUT / "saved"; wd.mkdir(parents=True, exist_ok=True)
    for f in ("Vmachine", "sin1024.hex"):
        if not (wd / f).exists() or (wd / f).read_bytes() != (SAVED / f).read_bytes(): shutil.copy(SAVED / f, wd / f)
    return wd


def rerun(drag=0., frames=16000, start=14400, amp=.0007, noise=0., preload=p.PRELOAD, fq=None, hold=1):
    """Run the project's saved program, or the relinked one when fq is given. Returns scores and the raw trace."""
    wd = saved() if fq is None else relink()
    head = f"P_small 24 0.35 900.0 0.02 10 0.7 0.0005 0.005 0.01 5 8 1.0 0.0 {noise} 2.5 1.1 0.006742499999999999 35 13075 2183 1 1 0 {frames} 1743312 0\n"
    task = "".join(f"2 7 {s*preload!r} {s*amp!r} 0.0 0.0 0.37 0 {drag!r} 1.0 3000.0 ok 2000 50\n" for s in (1, -1))
    raw = sp.run(["./Vmachine"], input=head + task, cwd=wd, text=True, capture_output=True, check=True, env={**os.environ, "FQ": str(fq or 0), "FHOLD": str(hold)}).stdout
    out = {}
    for a in (0, 1):
        y = p.parse(raw, a, frames); out[a] = p.score(y, a, start, frames, amp, preload)
        out[a]["sensed_minus_true_ma"] = float(1e3*np.std((y[:, p.SENSED] - y[:, p.Q])[start:]))
    return out, raw


if __name__ == "__main__":
    short = dict(frames=8000, start=6400); a = sys.argv[1:]
    def keep(name, r):
        lock = open(p.OUT / "logic.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)  # two short runs may finish together
        out = json.loads(RESULT.read_text())
        out["results"][name] = {"axis_a": r[0], "axis_b": r[1], "command": "bin/light python3 -B -m studies.smoothfinger.logic " + " ".join(a)}
        print(name, [{k: round(v, 3) for k, v in r[x].items()} for x in r], flush=True); RESULT.write_text(json.dumps(out, indent=1) + "\n")
    if a == ["rerun"]:
        r, raw = rerun(); keep("as pinned", r); old = p.REPO / "revc/out/force/fpga-ideal.txt"
        if old.exists():
            same = raw == "".join(l for l in old.open() if l.startswith("P_small ")); print("byte identical", same)
            out = json.loads(RESULT.read_text()); out["byte_identical_to_recorded_trace"] = same; RESULT.write_text(json.dumps(out, indent=1) + "\n")
    elif a[0] == "drag": keep(f"friction {float(a[1])!r} N.m", rerun(float(a[1]), **short)[0])
    elif a[0] == "reverse":
        fq, hold = float(a[1]), int(a[2]); r, raw = rerun(fq=fq, hold=hold, **short)
        if fq == 0:
            same = raw == rerun(**short)[1]; print("relinked program repeats the saved one", same)
            if not same: raise SystemExit("the relinked program differs")
        keep(f"sensor input rounded to {fq:g} codes, held {hold} ticks", r)
    elif a[0] == "noise":
        d = float(a[2]) if len(a) > 2 else 0.; keep(f"sensor noise +-{float(a[1]):g} A, friction {d!r} N.m", rerun(d, noise=float(a[1]), **short)[0])
    elif a[0] == "preload":
        gf, fq = float(a[1]), float(a[2]); keep(f"preload {gf:+g} gf, rounded to {fq:g} codes", rerun(preload=p.PRELOAD + gf*p.LEVER*p.GF, fq=fq, hold=257, **short)[0])
    else: raise SystemExit(__doc__)
