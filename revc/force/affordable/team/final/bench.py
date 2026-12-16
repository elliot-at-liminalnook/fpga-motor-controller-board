"""Frozen loader for the two C++ bench snapshots the final candidates run on.

What this is: a copy of the investigators' bench loaders (team/learn/bench.py,
itself a copy of team/control/bench.py, both mirrors of the frozen
revc/force/affordable/lab.py native/run/engine) that compiles sources copied
into THIS directory, so later edits by investigators cannot change the final run.

Two snapshots, copied 2026-12-16 18:06 EST, byte-identical to the sources at
that time (sha256 checked by test_final.py against SOURCES.sha256):
  sim/        = team/learn/sim  (learn build 203eabbf446ba89e99be9e52): adds the
                relaxation predictor law fields relax, relax_min, relax_jump,
                relax_t0, relax_T, relax_max (plus learn's bank/nn estimator, off).
  sim_creep/  = team/control/sim (control build 590fea37f5a6b2238449b51d): adds
                control's gated creep fields creep_ki, creep_max, creep_vfc,
                creep_vmin, ... (plus control's mode 5 impulse hold, unused).
The learn copy does NOT contain control's creep fields, and porting C++ by hand
under a freeze deadline is a larger risk than a second snapshot, so creep
candidates run on sim_creep (deviation recorded in NOMINATION.md).

Both compile into revc/out/affordable/team/final/build/<hash>/ where <hash>
covers the compiler, flags, the original reference sources, every file in the
snapshot and this driver. With all added law fields at their defaults each
snapshot is bit-identical to the frozen bench (test_final.py proves it).

Build (once, through the heavy queue):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.final.bench
"""
from __future__ import annotations
import ctypes as ct
import json
from dataclasses import dataclass, field, replace
from functools import lru_cache
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from ... import lab
from ...learn import check
from ...jobs import Case
from .... import finger as f
from .....held import digest, canonical, data_hash

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = ROOT / "revc/out/affordable/team/final"
I = ct.c_int
A = f.ARRAY
SNAPSHOTS = ("sim", "sim_creep")
SCHEMA = {s: {k: lab.schema(HERE / s / (k + ".def")) for k in ("rig", "law", "readout")}
          for s in SNAPSHOTS}


@dataclass(frozen=True)
class FProfile:
    """Same fields as lab.Profile plus the snapshot it runs on."""
    device: Case
    rig: dict = field(default_factory=dict)
    law: dict = field(default_factory=dict)
    world: dict = field(default_factory=dict)
    old: dict = field(default_factory=dict)
    snap: str = "sim"

    def modify(self, rig=None, law=None, world=None, old=None):
        return replace(self, rig=self.rig | (rig or {}), law=self.law | (law or {}),
                       world=self.world | (world or {}), old=self.old | (old or {}))

    def parameters(self):
        S = SCHEMA[self.snap]
        unknown = set(self.law) - set(S["law"])
        check(not unknown, f"unknown law fields {unknown}")
        unknown = set(self.rig) - set(S["rig"])
        check(not unknown, f"unknown rig fields {unknown}")
        return np.concatenate((f.parameters(f.WORLD, self.device.world | self.world),
                               f.parameters(f.LOOP, self.device.controller | self.old),
                               f.parameters(S["rig"], self.rig), f.parameters(S["law"], self.law)))


def wrap(p, snap="sim"):
    """Convert a frozen lab.Profile into an FProfile on a snapshot."""
    check(snap in SNAPSHOTS, "unknown snapshot " + snap)
    return FProfile(p.device, dict(p.rig), dict(p.law), dict(p.world), dict(p.old), snap)


def manifest(snap):
    src = HERE / snap
    original = f.sources()
    original.update({str(p.relative_to(f.ROOT)): digest(p)
                     for p in sorted((f.HERE / "logic").glob("*.hpp"))})
    return dict(compiler=sp.check_output(["g++", "--version"], text=True).splitlines()[0],
                flags=f.OPTIONS, reference=original, snapshot=snap,
                simulation={p.name: digest(p) for p in sorted(src.iterdir()) if p.is_file()},
                driver=digest(Path(__file__)))


@lru_cache
def library_path(snap):
    info = manifest(snap)
    return OUT / "build" / data_hash(canonical(info).encode())[:24] / "trial.so", info


def build_hash(snap):
    return library_path(snap)[0].parent.name


def build(snap):
    """Compile if needed. Call only through the heavy queue when stale."""
    obj, info = library_path(snap)
    out = obj.parent
    out.mkdir(parents=True, exist_ok=True)
    stamp = out / "sha256"
    if not (obj.is_file() and stamp.is_file() and digest(obj) == stamp.read_text()):
        with TemporaryDirectory(dir=out) as work:
            here = Path(work)
            (here / "m4").mkdir()
            for k in ("step.c", "execute.hpp"):
                (here / "m4" / k).write_bytes((f.M4 / k).read_bytes())
            f.carry(here)
            (here / "m4/step.c").rename(here / "carried.inc")
            sp.run(["nice", "-n", "12", *f.OPTIONS, "-I", str(here),
                    str(HERE / snap / "main.cpp"), "-o", "trial.so"], cwd=work, timeout=300, check=True)
            check(manifest(snap) == info, "changed during compile")
            (here / "trial.so").replace(obj)
            stamp.write_text(digest(obj))
    (out / "manifest.json").write_text(json.dumps(info, indent=1, sort_keys=True))
    return obj


@lru_cache
def native(snap):
    obj = library_path(snap)[0]
    check(obj.is_file(), f"final bench {snap} not built; run team/final/bench.py through team/q")
    stamp = obj.parent / "sha256"
    check(stamp.is_file() and digest(obj) == stamp.read_text(), "final bench library changed after build")
    lib = ct.CDLL(str(obj))
    lib.trial.argtypes = [I, A, I, A, I, I, A, I, A, ct.c_char_p, ct.c_uint]
    lib.trial.restype = I
    return lib


def run(p, u):
    x = np.require(u, dtype=float, requirements=["A", "C"])
    check(x.ndim == 2 and x.shape[1] == len(f.INPUT) and 0 < len(x) <= 5000000, "bad input")
    R = SCHEMA[p.snap]["readout"]
    out = np.empty((len(x), len(R)), float)
    why = ct.create_string_buffer(256)
    v = p.parameters()
    m = np.require(p.device.tables, dtype=float, requirements=["A", "C"])
    status = native(p.snap).trial(len(v), v, m.shape[1], m, len(x), x.shape[1], x,
                                  len(R), out, why, len(why))
    check(status == 0, why.value.decode())
    return lab.records(R, out)


def engine(p, job, change=0):
    """Snapshot engine for FProfile; frozen lab.engine for a plain lab.Profile."""
    if isinstance(p, FProfile):
        return run(p, p.device.inputs(job, change))
    return lab.engine(p, job, change)


if __name__ == "__main__":
    for s in SNAPSHOTS:
        print(s, build(s))
