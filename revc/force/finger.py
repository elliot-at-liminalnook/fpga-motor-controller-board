"""One-axis force bench. Compile local C and C++, run single-threaded trials.

The world and controller are separate. The controller never receives
true force, magnet harmonics or the actual dynamics of a test object.
"""
import ctypes as ct
from contextvars import ContextVar
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
import re
import subprocess as sp
from tempfile import TemporaryDirectory

import numpy as np

from ..held import canonical, data_hash, digest, need
from ..native import CXX
from . import HERE, ROOT, OUT
from .cogging import simulation_map, torque
from .detent import Readhead, calibration_turns, learn
from .modulator import carry

SRC = HERE/"bench"
M4 = HERE.parent/"m4"
FS = 20000
DT = 1./FS
OPTIONS = (*CXX, "-O3", "-fPIC", "-shared", "-ffp-contract=off")
ARRAY = np.ctypeslib.ndpointer(dtype=np.float64, flags=("C_CONTIGUOUS", "ALIGNED"))


def schema(name):
    fields = {}
    for line in (SRC/(name+".def")).read_text().splitlines():
        if not line.strip() or line.startswith("//"):
            continue
        match = re.fullmatch(r"FIELD\((\w+), ([.e+\-\d]+)\)\s*(?://.*)?", line)
        need(match is not None and match[1] not in fields, f"field {line}")
        fields[match[1]] = float(match[2])
    return fields


WORLD, LOOP, INPUT, TRACE = map(schema, ("world", "loop", "input", "trace"))


def sources():
    return {str(x.relative_to(ROOT)): digest(x) for x in sorted([
        *(p for p in SRC.iterdir() if p.is_file()),
        M4/"step.c", M4/"execute.hpp", HERE.parent/"plant/loadcell.hpp",
        HERE.parent/"plant/motor.hpp", HERE.parent/"plant/charge.hpp", HERE.parent/"plant/inline.hpp",
        HERE/"carry.inc", HERE/"modulator.py", HERE/"emulate.py", Path(__file__),
    ])}


_engine=ContextVar("offline_force_library",default=None)


def library():
    active=_engine.get()
    return active if active is not None else native_library()


@contextmanager
def select(binary):
    token=_engine.set(binary)
    try:
        yield
    finally:
        _engine.reset(token)


@lru_cache(maxsize=1)
def native_library():
    info = dict(sources=sources(), compiler=sp.check_output(
        ["g++", "--version"], text=True).splitlines()[0], flags=OPTIONS)
    key = data_hash(canonical(info).encode())[:20]
    folder = OUT/"native"/key
    folder.mkdir(parents=True, exist_ok=True)
    obj = folder/"bench.so"
    checksum = folder/"digest"
    if not (obj.is_file() and checksum.is_file() and checksum.read_text()==digest(obj)):
        with TemporaryDirectory(dir=folder) as tmp:
            here = Path(tmp)
            (here/"m4").mkdir()
            for name in ("step.c", "execute.hpp"):
                (here/"m4"/name).write_bytes((M4/name).read_bytes())
            carry(here)
            (here/"m4/step.c").rename(here/"carried.inc")
            sp.run(["nice", "-n", "12", *OPTIONS, "-I", str(here),
                    str(SRC/"bench.cpp"), "-o", "bench.so"], cwd=here,
                   timeout=120, check=True)
            need(sources()==info["sources"], "sources changed while building")
            (here/"bench.so").replace(obj)
            checksum.write_text(digest(obj))
    return interface(obj),info


def interface(obj):
    lib = ct.CDLL(str(obj))
    fn = lib.simulate
    fn.library_path = str(obj)
    fn.restype = ct.c_int
    fn.argtypes = [ct.c_int, ARRAY, ct.c_int, ARRAY, ct.c_int,
                    ct.c_int, ARRAY, ct.c_int, ARRAY, ct.c_int, ARRAY,
                    ct.c_char_p, ct.c_uint]
    return fn


def parameters(base, actual):
    values = actual or {}
    extra = set(values)-set(base)
    need(not extra, f"invalid parameters {extra}")
    v = np.asarray(list((base|values).values()), dtype=float)
    need(v.shape==(len(base),) and np.isfinite(v).all(), "scalar settings")
    return v


def schedule(duration, **changes):
    n = round(duration*FS)
    need(0<n<=10_000_000 and abs(duration*FS-n)<1.e-6, "complete frames")
    need(not set(changes)-set(INPUT), "unknown stimulus")
    u = np.empty((n,len(INPUT)), dtype=float)
    for j,(k,v) in enumerate((INPUT|changes).items()):
        u[:,j] = v
    return u


def tables(plant, learned, n=16384):
    """Compute magnetic potential by direct integration of the complex series."""
    orders = np.arange(1,len(plant))
    integ = np.r_[0j, -plant[1:]/(1j*orders)]
    return np.ascontiguousarray((torque(plant,n),torque(integ,n),torque(learned,n)))


@lru_cache(maxsize=16)
def maps(reader=Readhead(), seed=1337, order=96, n=16384):
    model = simulation_map()
    turns = calibration_turns(model,reader,seed)
    data = tables(model,learn(turns,order),n)
    data.flags.writeable = False
    return data


def run(u, world=None, loop=None, lookup=None):
    """Return named record columns. Times correspond to frame starts."""
    fn, _ = library()
    w = parameters(WORLD,world)
    c = parameters(LOOP,loop)
    x = np.require(u, dtype=float, requirements=["C","A"])
    tab = maps() if lookup is None else np.require(lookup,dtype=float,requirements=["C","A"])
    need(x.ndim==2 and x.shape[1]==len(INPUT) and 0<len(x)<=10_000_000
         and tab.ndim==2 and tab.shape[0]==3 and 512<=tab.shape[1]<=1048576,
         "simulation input lengths")
    y = np.empty((len(x),len(TRACE)))
    reason = ct.create_string_buffer(256)
    status = fn(len(w),w,len(c),c,len(x),x.shape[1],x,y.shape[1],y,
                tab.shape[1],tab,reason,len(reason))
    need(status==0, reason.value.decode())
    return y.view([(k,"f8") for k in TRACE]).reshape(-1).view(np.recarray)


def balance(trace):
    """Residual after useful work, thermal loss and energy storage in joules."""
    return trace.source-trace.work-trace.heat-trace.loss-trace.energy
