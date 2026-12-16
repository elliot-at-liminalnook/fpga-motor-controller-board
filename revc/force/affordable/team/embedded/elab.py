"""Embedded-study copy of the bench driver (lab.py), pointing at team/embedded/sim.

The frozen lab.py is reused read-only for Profile and the input schedule. The
only differences are the C++ source directory and the extended law.def.
Build once through the heavy queue:
    revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.embedded.elab
"""
from __future__ import annotations
import ctypes as ct
import hashlib
import subprocess as sp
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from ... import lab
from .... import finger as f
from ... import jobs as j

HERE = Path(__file__).resolve().parent
SRC = HERE / "sim"
OUT = Path(__file__).resolve().parents[5] / "revc/out/affordable/team/embedded"
RIG, LAW, READOUT = (lab.schema(SRC / (k + ".def")) for k in ("rig", "law", "readout"))
NOPS = 11
OPS = ("add", "mul", "div", "sqrt", "cmp", "exp", "tanh", "trig", "cbrt", "sat", "call")


def _hash():
    h = hashlib.sha256()
    for p in sorted(SRC.iterdir()):
        if p.is_file():
            h.update(p.name.encode()); h.update(p.read_bytes())
    for k in f.sources().values():
        h.update(str(k).encode())
    h.update(" ".join(f.OPTIONS).encode())
    return h.hexdigest()[:20]


def build():
    out = OUT / "build" / _hash()
    obj = out / "trial.so"
    if obj.is_file():
        return obj
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as work:
        here = Path(work)
        (here / "m4").mkdir()
        for k in ("step.c", "execute.hpp"):
            (here / "m4" / k).write_bytes((f.M4 / k).read_bytes())
        f.carry(here)
        (here / "m4/step.c").rename(here / "carried.inc")
        sp.run(["nice", "-n", "12", *f.OPTIONS, "-I", str(here), str(SRC / "main.cpp"),
                "-o", "trial.so"], cwd=work, timeout=600, check=True)
        (here / "trial.so").replace(obj)
    return obj


@lru_cache
def native():
    obj = OUT / "build" / _hash() / "trial.so"
    if not obj.is_file():
        # Only reached inside a queued job in normal use (see module doc).
        obj = build()
    lib = ct.CDLL(str(obj))
    lib.trial.argtypes = [ct.c_int, f.ARRAY, ct.c_int, f.ARRAY, ct.c_int, ct.c_int, f.ARRAY,
                          ct.c_int, f.ARRAY, ct.c_char_p, ct.c_uint]
    lib.trial.restype = ct.c_int
    lib.op_counts.argtypes = [f.ARRAY]
    lib.reset_counts.argtypes = []
    return lib


def parameters(p):
    return np.concatenate((f.parameters(f.WORLD, p.device.world | p.world),
                           f.parameters(f.LOOP, p.device.controller | p.old),
                           f.parameters(RIG, p.rig), f.parameters(LAW, p.law)))


def run(p, u):
    v = parameters(p)
    m = np.require(p.device.tables, dtype=float, requirements=["A", "C"])
    x = np.require(u, dtype=float, requirements=["A", "C"])
    out = np.empty((len(x), len(READOUT)), float)
    why = ct.create_string_buffer(256)
    status = native().trial(len(v), v, m.shape[1], m, len(x), x.shape[1], x, len(READOUT),
                            out, why, len(why))
    if status:
        raise RuntimeError(why.value.decode())
    return out.view([(k, "f8") for k in READOUT]).reshape(-1).view(np.recarray)


def engine(p, job, change=0):
    return run(p, p.device.inputs(job, change))


def result(q, k):
    """Same grading as approach.result, on the embedded bench."""
    if k == 3:
        return j.adjustments({s: engine(q, 3, s) for s in (0, 1, -1)})
    return j.grade(k, engine(q, k), q.device.gap)


def counts():
    a = np.zeros(2 * NOPS)
    native().op_counts(a)
    return {ph: dict(zip(OPS, a[i * NOPS:(i + 1) * NOPS])) for i, ph in enumerate(("inner", "outer"))}


def reset():
    native().reset_counts()


if __name__ == "__main__":
    print(build())
