#!/usr/bin/env python3
"""Would the comparison with Python notice a piece of safety code missing from the compiled runner? SPDX-License-Identifier: MIT

  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.mutants [FIRST LAST]      two minutes for all; writes mutants.json

Each entry breaks one piece of a private copy of engine.cpp or drive.cpp. The safety runs of equal.py must then differ from Python.
OUR SIMULATION. The list began with the 14 changes that an outside reviewer planted and the first 49 runs missed."""
import contextlib, json, subprocess as sp, sys, tempfile, time
from pathlib import Path
from unittest import mock
from .. import fast
from . import equal
HERE = fast.HERE
E, D = "engine.cpp", "drive.cpp"
LIST = [
    ("end stop not refused", E, "if (!(j.lo - 1e-9 <= q && q <= j.hi + 1e-9))", "if (false)"),
    ("fast target not refused", E, "if (step > most)", "if (false)"),
    ("speed not clamped", E, "double b = std::min(std::max(v, -j.velocity), j.velocity);", "double b = v;"),
    ("torque not clamped", E, "f = std::min(std::max(tau, -j.torque), j.torque);", "f = tau;"),
    ("drive's torque limit left out", E, "ks, kd, j.torque / j.gear, j.timeout}", "ks, kd, 1e3, j.timeout}"),
    ("reported fault ignored", E, "if (s.fault != FAST_OK) throw", "if (false) throw"),
    ("drive that switched itself off ignored", E, "if (up[i] && s.run == FAST_OFF) throw", "if (false) throw"),
    ("not-a-number accepted", E, "if (!std::isfinite(x)) throw", "if (false) throw"),
    ("negative stiffness accepted", E, "if (ks < 0 || kd < 0) throw", "if (false) throw"),
    ("sign of the current lost", E, "s.amps *= j.sign;", ""),
    ("sign of the torque lost", E, "s.torque = j.sign * s.torque * j.gear;", "s.torque = s.torque * j.gear;"),
    ("sender's address not checked", E, "js[i].id == (int)(f.id >> 8 & 0x7f)", "true"),
    ("switch-on wait of 5 s", E, 'if (b.t - since > .5) throw Halt{FAULT, "did not', 'if (b.t - since > 5) throw Halt{FAULT, "did not'),
    ("position guard removed", E, "if (std::fabs(off) > most) throw", "if (false) throw"),
    ("carry_on.py does not notice a drive that switched off", E, " || b.last[i].s.run == FAST_OFF) given_up", ") given_up"),
    ("overtemperature read as healthy", D, "kind[code - 32]", "(code == 38 ? (int)FAST_OK : kind[code - 32])"),
    ("overtemperature read as a voltage fault", D, "kind[code - 32]", "(code == 38 ? (int)FAST_VOLTAGE : kind[code - 32])"),
    ("time-out mode read as healthy", D, "m == 11 ? FAST_TIMEOUT :", ""),
]
# Planted by the reviewer, not in the list, with the reason:
SAME = {"late-cycle limit of 10 cycles removed": "simulated time is never late, so no run in either runner reaches it. It matters once the compiled runner has a hardware link, and must be tested then",
        "address filter in drive.cpp dropped": "a second copy: engine.cpp delivers a message only to the joint with that bus and address, so removing this one changes nothing"}


@contextlib.contextmanager
def broken(file, old, new):
    """The compiled runner with one change. Built at -O1, which is quick and gives the same numbers."""
    src = {p.name: p.read_text() for p in fast.SOURCES}; assert src[file].count(old) == 1, (file, old, src[file].count(old)); src[file] = src[file].replace(old, new); fast.OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=fast.OUT) as d:
        for n, t in src.items(): Path(d, n).write_text(t.replace('"../', f'"{HERE.parent}/'))
        so = Path(d, "m.so"); sp.run(["g++", *[x for x in fast.FLAGS if x not in ("-O3", "-Werror")], "-O1", "-w", "-I", str(HERE), *(str(Path(d, n)) for n in src), "-o", str(so), "-ldl"], check=True)
        fast.lib.cache_clear()
        try:
            with mock.patch.object(fast, "build", lambda *a, **k: so): yield
        finally: fast.lib.cache_clear()


def one(name, file, old, new, stop=True):
    seen = []
    with broken(file, old, new):
        for c in equal.cases("safety"):
            try: x = equal.both(**c); differs = not x["equal"]
            except Exception as e: differs = True      # a crash is noticed too
            if differs:
                seen.append(c["note"])
                if stop: break
    return dict(change=name, file=file, noticed=bool(seen), by=seen)


def main(a):
    rows = [one(*m) for m in LIST[int(a[0]) if a else 0:int(a[1]) if len(a) > 1 else None]]
    for r in rows: print("noticed" if r["noticed"] else "MISSED ", r["change"], "|", ", ".join(r["by"]), flush=True)
    p = HERE / "mutants.json"; had = {r["change"]: r for r in json.loads(p.read_text())["changes"]} if p.exists() else {}; had |= {r["change"]: r for r in rows}; names = [m[0] for m in LIST]
    p.write_text(json.dumps(dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.mutants", label="our simulation", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), safety_runs=len(equal.SAFETY), changes=[had[n] for n in names if n in had], left_out=SAME), indent=1) + "\n"); return 0 if all(r["noticed"] for r in rows) else 1


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
