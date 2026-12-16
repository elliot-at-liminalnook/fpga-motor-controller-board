"""Loader for the learn investigator copy of the affordable C++ bench.
(Copied from team/control/bench.py by the learn investigator; only paths changed.)

Mirrors revc/force/affordable/lab.py (native, run, engine) but compiles
team/learn/sim/ into revc/out/affordable/team/learn/build/<hash>/.
The frozen bench is never edited. New controller fields are appended to
the copied law.def, so the parameter vector differs from lab.Profile's;
CProfile.parameters() uses the copied schema.

Build a fresh library through the heavy queue:
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.learn.bench
"""
from __future__ import annotations
import ctypes as ct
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
SRC = HERE / "sim"
ROOT = HERE.parents[4]
OUT = ROOT / "revc/out/affordable/team/learn"
I = ct.c_int
A = f.ARRAY

RIG, LAW, READOUT = (lab.schema(SRC / (k + ".def")) for k in ("rig", "law", "readout"))
# LEARN_PIN=<build dir> pins an earlier library and the law.def copied beside it,
# so experiments can continue while a rebuild waits in the heavy queue.
import os
PIN = os.environ.get("LEARN_PIN")
if PIN:
    LAW = lab.schema(Path(PIN) / "law.def")


@dataclass(frozen=True)
class CProfile:
    """Same fields as lab.Profile; parameters() follows the copied law.def."""
    device: Case
    rig: dict = field(default_factory=dict)
    law: dict = field(default_factory=dict)
    world: dict = field(default_factory=dict)
    old: dict = field(default_factory=dict)

    def modify(self, rig=None, law=None, world=None, old=None):
        return replace(self, rig=self.rig | (rig or {}), law=self.law | (law or {}),
                       world=self.world | (world or {}), old=self.old | (old or {}))

    def parameters(self):
        unknown = set(self.law) - set(LAW)
        check(not unknown, f"unknown law fields {unknown}")
        unknown = set(self.rig) - set(RIG)
        check(not unknown, f"unknown rig fields {unknown}")
        return np.concatenate((f.parameters(f.WORLD, self.device.world | self.world),
                               f.parameters(f.LOOP, self.device.controller | self.old),
                               f.parameters(RIG, self.rig), f.parameters(LAW, self.law)))


def wrap(p):
    """Convert a frozen lab.Profile into a CProfile (same device and knobs)."""
    return CProfile(p.device, dict(p.rig), dict(p.law), dict(p.world), dict(p.old))


def manifest():
    original = f.sources()
    original.update({str(p.relative_to(f.ROOT)): digest(p)
                     for p in sorted((f.HERE / "logic").glob("*.hpp"))})
    return dict(compiler=sp.check_output(["g++", "--version"], text=True).splitlines()[0],
                flags=f.OPTIONS, reference=original,
                simulation={p.name: digest(p) for p in sorted(SRC.iterdir()) if p.is_file()},
                driver=digest(Path(__file__)))


def library_path():
    info = manifest()
    return OUT / "build" / data_hash(canonical(info).encode())[:24] / "trial.so", info


def build():
    """Compile if needed. Call only through the heavy queue when stale."""
    obj, info = library_path()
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
                    str(SRC / "main.cpp"), "-o", "trial.so"], cwd=work, timeout=300, check=True)
            check(manifest() == info, "changed during compile")
            (here / "trial.so").replace(obj)
            stamp.write_text(digest(obj))
    return obj


@lru_cache
def native():
    obj = Path(PIN) / "trial.so" if PIN else library_path()[0]
    check(obj.is_file(), "learn bench not built; run bench.py through team/q")
    lib = ct.CDLL(str(obj))
    lib.trial.argtypes = [I, A, I, A, I, I, A, I, A, ct.c_char_p, ct.c_uint]
    lib.trial.restype = I
    return lib


def run(p, u):
    x = np.require(u, dtype=float, requirements=["A", "C"])
    check(x.ndim == 2 and x.shape[1] == len(f.INPUT) and 0 < len(x) <= 5000000, "bad input")
    out = np.empty((len(x), len(READOUT)), float)
    why = ct.create_string_buffer(256)
    v = p.parameters()
    m = np.require(p.device.tables, dtype=float, requirements=["A", "C"])
    status = native().trial(len(v), v, m.shape[1], m, len(x), x.shape[1], x,
                            len(READOUT), out, why, len(why))
    check(status == 0, why.value.decode())
    return lab.records(READOUT, out)


def engine(p, job, change=0):
    return run(p, p.device.inputs(job, change))


if __name__ == "__main__":
    print(build())
