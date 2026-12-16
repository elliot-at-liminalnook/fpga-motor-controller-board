"""Run Revision C's actual 17-bit current transform in the pressure bench."""
from contextlib import contextmanager
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess as sp

import numpy as np

from .. import build,clarke
from ..held import HDL,canonical,digest,need,data_hash
from . import HERE,OUT,ROOT
from . import finger
from .modulator import carry


SOURCE=HERE/"logic"
ROM=HDL[-1]
FLAGS=("-O3","-fPIC","-ffp-contract=off","-DFORCE_CLOCKED","-std=c++17")
OPTIONS=("-Wno-WIDTH",)


def description(source):
    return dict(flags=FLAGS,options=OPTIONS,tools=build.versions(),pins=build.PINS,rom_path=str(ROM),
        sources=finger.sources()|{str(f.relative_to(ROOT)):digest(f) for f in (
            HDL[5],HDL[6],ROM,Path(clarke.__file__),Path(__file__),*sorted(SOURCE.glob("*.*"))
        ) if f.is_file()},rtl=digest(source))


def compile_logic():
    source=clarke.wide()
    meta=description(source)
    folder=OUT/"logic"/data_hash(canonical(meta).encode())[:20]
    folder.mkdir(exist_ok=True,parents=True)
    artifact=folder/"pressure.so"
    note=folder/"receipt"
    if (artifact.is_file() and note.is_file() and note.read_text()==digest(artifact)
        and (folder/"inputs.json").is_file() and (folder/"inputs.json").read_text()==canonical(meta)):
        return artifact,meta
    (folder/"inputs.json").write_text(canonical(meta))
    # Verilator embeds the file name in the binary. Use the original table
    # at its absolute location so the experiment need never change cwd.
    text=source.read_text()
    need(text.count('"sin1024.hex"')==1 and '"' not in str(ROM),"sine ROM")
    core=folder/"foc_core2.v"
    core.write_text(text.replace('"sin1024.hex"','"'+str(ROM)+'"'))
    (folder/"m4").mkdir(exist_ok=True)
    for f in ("step.c","execute.hpp"):
        (folder/"m4"/f).write_bytes((finger.M4/f).read_bytes())
    carry(folder)
    (folder/"m4/step.c").replace(folder/"carried.inc")
    cmd=["nice","-n","12","verilator","--cc","--exe","--build","-j","1",
         "--top-module","force_current","--Mdir",str(folder),*OPTIONS,
         "-CFLAGS"," ".join(FLAGS),"-LDFLAGS","-shared -Wl,-Bsymbolic-functions -Wl,-z,defs",
         "-o",artifact.name,str(core),str(HDL[6]),str(SOURCE/"force_input.sv"),
         str(SOURCE/"force_current.sv"),str(SOURCE/"entry.cpp")]
    log=folder/"build.log"
    with log.open("w") as f:
        job=sp.run(cmd,cwd=folder,env=build.environment(),stdout=f,stderr=sp.STDOUT,timeout=200)
    if job.returncode:
        raise RuntimeError(str(log)+"\n"+log.read_text()[-1700:])
    need(meta==description(source),"clocked build inputs changed")
    note.write_text(digest(artifact))
    return artifact,meta


@lru_cache(maxsize=1)
def library():
    obj,info=compile_logic()
    return finger.interface(obj),info


@contextmanager
def rtl():
    # Calibrate the probe with the same electronics being evaluated.
    # Do not keep a calibration across a change of controller.
    from .probe_plane import flat
    binary=library()
    flat.cache_clear()
    try:
        with finger.select(binary):
            yield
    finally:
        flat.cache_clear()


def clocks(words):
    x=np.require(words,dtype=float,requirements=["C","A"])
    need(x.ndim==2 and x.shape[1]==9,"nine input words")
    lib,_=library()
    fn=ct.CDLL(lib.library_path).clocks
    fn.argtypes=[ct.c_int,ct.c_int,finger.ARRAY,ct.c_int,finger.ARRAY,ct.c_char_p,ct.c_uint]
    fn.restype=ct.c_int
    y=np.empty((len(x),9))
    reason=ct.create_string_buffer(256)
    status=fn(len(x),x.shape[1],x,y.shape[1],y,reason,len(reason))
    need(status==0,reason.value.decode())
    return y.astype(int)


if __name__=="__main__":
    print(compile_logic()[0],flush=True)
    print(clocks(np.tile([0,0,0,0,0,1000,5500,11372,0],(12,1))))
