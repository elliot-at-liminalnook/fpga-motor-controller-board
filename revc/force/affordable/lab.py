"""Local C++ bench for affordable drives and unmodified reference controller."""
from __future__ import annotations
import ctypes as ct
from dataclasses import dataclass,field,replace
from functools import lru_cache
import re
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from . import HERE,OUT
from .learn import check
from .jobs import HZ,Case
from .. import finger as f
from ...held import digest,canonical,data_hash

SRC=HERE/"sim"
I=ct.c_int
A=f.ARRAY


def schema(path):
    names={}
    for line in path.read_text().splitlines():
        if line.startswith("//") or not line: continue
        m=re.fullmatch(r"FIELD\((\w+),\s*([0-9.+eE-]+)\)(?:\s*//.*)?",line)
        check(m is not None and m[1] not in names,"bad field "+line)
        names[m[1]]=float(m[2])
    return names


RIG,LAW,READOUT=(schema(SRC/(k+".def")) for k in ("rig","law","readout"))


@dataclass(frozen=True)
class Profile:
    device:Case
    rig:dict=field(default_factory=dict)
    law:dict=field(default_factory=dict)
    world:dict=field(default_factory=dict)
    old:dict=field(default_factory=dict)

    def modify(self,rig=None,law=None,world=None,old=None):
        return replace(self,rig=self.rig|(rig or {}), law=self.law|(law or {}),
                       world=self.world|(world or {}),old=self.old|(old or {}))

    def parameters(self):
        return np.concatenate((f.parameters(f.WORLD,self.device.world|self.world),
           f.parameters(f.LOOP,self.device.controller|self.old),
           f.parameters(RIG,self.rig),f.parameters(LAW,self.law)))


def reference(device):
    return Profile(device,rig={"legacy":1})


def manifest():
    original=f.sources()
    original.update({str(p.relative_to(f.ROOT)):digest(p)
                     for p in sorted((f.HERE/"logic").glob("*.hpp"))})
    return dict(compiler=sp.check_output(["g++","--version"],text=True).splitlines()[0],
                flags=f.OPTIONS,reference=original,
                simulation={p.name:digest(p) for p in sorted(SRC.iterdir()) if p.is_file()},
                driver=digest(Path(__file__)))


@lru_cache
def native():
    info=manifest()
    out=OUT/"build"/data_hash(canonical(info).encode())[:24]
    out.mkdir(parents=True,exist_ok=True)
    obj=out/"trial.so"
    stamp=out/"sha256"
    if not(obj.is_file() and stamp.is_file() and digest(obj)==stamp.read_text()):
        with TemporaryDirectory(dir=out) as work:
            here=Path(work)
            (here/"m4").mkdir()
            for k in ("step.c","execute.hpp"):
                (here/"m4"/k).write_bytes((f.M4/k).read_bytes())
            f.carry(here)
            (here/"m4/step.c").rename(here/"carried.inc")
            sp.run(["nice","-n","12",*f.OPTIONS,"-I",str(here),
                    str(SRC/"main.cpp"),"-o","trial.so"],cwd=work,timeout=180,check=True)
            check(manifest()==info,"changed during compile")
            (here/"trial.so").replace(obj)
            stamp.write_text(digest(obj))
    lib=ct.CDLL(str(obj))
    lib.trial.argtypes=[I,A,I,A,I,I,A,I,A,ct.c_char_p,ct.c_uint]
    lib.trial.restype=I
    return lib


def args(p):
    v=p.parameters()
    m=np.require(p.device.tables,dtype=float,requirements=["A","C"])
    check(m.ndim==2 and m.shape[0]==3,"wrong magnet arrays")
    return len(v),v,m.shape[1],m


def records(s,data):
    return data.view([(k,"f8") for k in s]).reshape(-1).view(np.recarray)


def run(p,u):
    x=np.require(u,dtype=float,requirements=["A","C"])
    check(x.ndim==2 and x.shape[1]==len(f.INPUT) and 0<len(x)<=5000000,"bad input")
    out=np.empty((len(x),len(READOUT)),float)
    why=ct.create_string_buffer(256)
    status=native().trial(*args(p),len(x),x.shape[1],x,len(READOUT),out,why,len(why))
    check(status==0,why.value.decode())
    return records(READOUT,out)


def engine(p,job,change=0):
    return run(p,p.device.inputs(job,change))
