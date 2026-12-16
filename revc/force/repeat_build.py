"""Private reproduction of the two pressure benches with a bounded initial correction."""
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import ctypes as ct
import subprocess as sp

from . import HERE,OUT,ROOT,finger as f,clocked as l
from .turning import change
from ..held import need,digest,canonical,data_hash,HDL

HEADER=HERE/"repeat_start.hpp"


def inputs(cpu):
    need(cpu in ("arm","fpga"),"unknown processor")
    info=(f.native_library()[1] if cpu=="arm" else l.description(l.clarke.wide()))
    return dict(stage=digest(HEADER),script=digest(Path(__file__)),cpu=cpu,bench=info)


def prepare(work,info):
    for name,sha in info["bench"]["sources"].items():
        path=Path(name)
        if not name.startswith("revc/"):continue
        src=ROOT/path
        dest=work/path.relative_to("revc")
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(src.read_bytes())
        need(digest(dest)==sha,"changed bench "+name)
    carried=work/"derived"
    (carried/"m4").mkdir(parents=True)
    for part in ("step.c","execute.hpp"):
        (carried/"m4"/part).write_bytes((work/"m4"/part).read_bytes())
    f.carry(carried)
    (carried/"m4/step.c").rename(work/"carried.inc")
    bench=work/"force/bench"
    (bench/HEADER.name).write_bytes(HEADER.read_bytes())
    change(bench/"repeat.hpp",
        ("struct Repeat {",'#include "repeat_start.hpp"\nstruct Repeat {\n    Burst authorization{};'),
        ("        if(!enabled) {","        if(!enabled) {\n            if(authorization.arm)authorization.finished=true;"),
        ("        if(!valid || request<=c.period_guard","""        if(!authorization.valid(request)){
            blocked=true;
            return applied=0.;
        }
        if(authorization.arm==1 && previous_cycle.strategy){
            require(period==400,"warm burst period");
            prior=next=Pair(previous_cycle.sine,previous_cycle.cosine);
            require(std::abs(next)<=c.period_bound,"saved contribution out of range");
        }
        if(!valid || request<=c.period_guard"""))
    return bench


def compiled(cpu):
    info=inputs(cpu)
    folder=OUT/"reuse"/data_hash(canonical(info).encode())[:20]
    folder.mkdir(parents=True,exist_ok=True)
    obj=folder/"test.so"
    proof=folder/"digest"
    if not (obj.is_file() and proof.is_file() and proof.read_text()==digest(obj)):
        with TemporaryDirectory(dir=folder) as tmp:
            wd=Path(tmp)
            bench=prepare(wd,info)
            if cpu=="arm":
                cmd=[*f.OPTIONS,"-I",str(wd),str(bench/"bench.cpp"),"-o","test.so"]
                env=None
            else:
                text=l.clarke.wide().read_text()
                need(text.count('"sin1024.hex"')==1 and '"' not in str(l.ROM),"ROM path")
                core=wd/"foc_core2.v"
                core.write_text(text.replace('"sin1024.hex"','"'+str(l.ROM)+'"'))
                logic=wd/"force/logic"
                cmd=["verilator","--cc","--exe","--build","-j","1",
                     "--top-module","force_current","--Mdir",str(wd),*l.OPTIONS,
                     "-CFLAGS"," ".join(l.FLAGS),"-LDFLAGS","-shared -Wl,-Bsymbolic-functions -Wl,-z,defs",
                     "-o",obj.name,str(core),str(HDL[6]),str(logic/"force_input.sv"),
                     str(logic/"force_current.sv"),str(logic/"entry.cpp")]
                env=l.build.environment()
            with (folder/"build.log").open("w") as stream:
                job=sp.run(["nice","-n","12",*cmd],cwd=wd,env=env,timeout=220,
                           stdout=stream,stderr=sp.STDOUT)
            need(job.returncode==0,"custom bench "+(folder/"build.log").read_text()[-1700:])
            need(info==inputs(cpu),"simulation changed")
            (wd/obj.name).replace(obj)
            proof.write_text(digest(obj))
    return obj,info


@lru_cache(maxsize=2)
def library(cpu):
    path,inputs=compiled(cpu)
    fn=f.interface(path)
    fn.plan=ct.CDLL(str(path)).configure_start
    fn.plan.argtypes=[ct.c_double,ct.c_double,ct.c_int,ct.c_int,ct.c_int]
    fn.plan.restype=ct.c_int
    return fn,inputs


@contextmanager
def active(cpu):
    from .probe_plane import flat
    binary=library(cpu)
    flat.cache_clear()
    try:
        with f.select(binary):yield binary
    finally:
        binary[0].plan(0.,0.,0,0,0)
        flat.cache_clear()
