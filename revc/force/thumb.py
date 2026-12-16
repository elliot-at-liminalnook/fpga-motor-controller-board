"""Feed the pressure bench directly from emulated Cortex-M4F instructions.

The Arm tools run in the same networkless isolation as the earlier test.
No hardware peripheral, boot vector, ISR, or target image is generated.
"""
from contextlib import contextmanager
from pathlib import Path
from hashlib import sha256
import struct

import numpy as np

from .. import arm_tools,m4run
from ..held import digest,need
from . import ROOT,HERE
from . import finger
from .emulate import recompile
from .modulator import carry


class Runner:
    def __init__(self,wd,tool):
        self.wd=wd
        self.tool=tool
        self.history=[]
        self.original=[]
        self.receiver=[]

    def run(self,shape,inputs,outputs,reason):
        a,nw,nc,t,n,m,q,*_=shape
        with (self.wd/"in.bin").open("wb") as f:
            f.write(struct.pack("<13i",*shape))
            for x in inputs:
                need(x.dtype==np.float64 and x.flags.c_contiguous,"Arm experiment input")
                x.tofile(f)
        target=self.wd/"out.bin"
        target.unlink(missing_ok=True)
        response=self.tool("./experiment").strip()
        if response.startswith("failed "):
            reason.value=response[7:].encode()[:255]
            return 1
        note,frames,peak=response.split()
        need(note=="ok" and int(frames)==a*n and 0<int(peak)<16000,"M4 update count")
        self.history.append(dict(axes=a,frames=int(frames),peak_instructions=int(peak),
            request=digest(self.wd/"in.bin"),response=digest(target)))
        need(target.stat().st_size==sum(y.nbytes for y in outputs),"Arm experiment length")
        with target.open("rb") as f:
            for y in outputs:
                need(y.dtype==np.float64 and y.flags.c_contiguous and
                     f.readinto(y)==y.nbytes and np.isfinite(y).all(),"Arm experiment output")
        # Preserve the complete pre-receiver comparison as well. Strip only
        # appended diagnostics and newly defaulted fields before hashing.
        old_w=list(finger.WORLD).index("inline_adc")
        old_c=list(finger.LOOP).index("physical_adc")
        old_q=list(finger.TRACE).index("frozen_inputs")
        w=inputs[0].reshape(a,-1)
        c=inputs[1].reshape(a,-1)
        nc2=list(finger.LOOP).index("phase_points")
        nq2=list(finger.TRACE).index("used_angle")
        tail=np.asarray(list(finger.LOOP.values())[nc2:])
        prior=np.array_equal(c[:,nc2:],np.broadcast_to(tail,c[:,nc2:].shape))
        if prior:
            before=sha256(struct.pack("<13i",a,nw,nc2,t,n,m,nq2,*shape[7:]))
            for x in (w,c[:,:nc2],*inputs[2:]):
                before.update(np.ascontiguousarray(x))
            after=sha256()
            for x in (outputs[0][...,:nq2],*outputs[1:]):
                after.update(np.ascontiguousarray(x))
            self.receiver.append(self.history[-1]|dict(request=before.hexdigest(),response=after.hexdigest()))
        if prior and not np.any(w[:,old_w]) and not np.any(c[:,old_c]):
            before=sha256(struct.pack("<13i",a,old_w,old_c,t,n,m,old_q,*shape[7:]))
            for x in (w[:,:old_w],c[:,:old_c],*inputs[2:]):
                before.update(np.ascontiguousarray(x))
            after=sha256()
            for x in (outputs[0][...,:old_q],*outputs[1:]):
                after.update(np.ascontiguousarray(x))
            self.original.append(self.history[-1]|dict(request=before.hexdigest(),response=after.hexdigest()))
        return 0

    def __call__(self,nw,w,nc,c,n,ni,x,no,y,nt,lookup,reason,limit):
        return self.run([1,nw,nc,nt,n,ni,no,0,0,0,0,0,0],[w,c,lookup,x],[y],reason)

    def grasp(self,nw,w,nc,c,nt,lookup,n,ni,x,no,y,ns,s,nb,b,nm,m,nf,f,nr,r,nz,z,reason,limit):
        return self.run([2,nw,nc,nt,n,ni,no,ns,nb,nm,nf,nr,nz],
                        [w,c,lookup,x,s,b,m,f,r],[y,z],reason)


def copy(wd):
    from shutil import copyfile
    needed=finger.sources()
    for name,sha in needed.items():
        src=ROOT/name
        if src.parent==HERE:continue
        dst=wd/name
        dst.parent.mkdir(parents=True,exist_ok=True)
        copyfile(src,dst)
        need(digest(dst)==sha,"Arm source changed")
    (wd/"m4").mkdir()
    for name in ("step.c","execute.hpp"):
        copyfile(finger.M4/name,wd/"m4"/name)
    carry(wd)
    copyfile(HERE/"checks/thumb.cpp",wd/"thumb.cpp")
    return dict(source=needed,driver=digest(wd/"thumb.cpp"),adapter=digest(Path(__file__)))


@contextmanager
def emulated():
    from .probe_plane import flat
    with arm_tools.runtime() as (wd,tool,info):
        sources=copy(wd)
        code=recompile(wd,tool)
        flags=[*m4run.CXX,"-I.","-DFORCE_M4","-O3","thumb.cpp","-l:libunicorn.so.2","-o","experiment"]
        tool(*flags)
        info.update(sources=sources,code=code,compile=arm_tools.THUMB,host=flags)
        runner=Runner(wd,tool)
        flat.cache_clear()
        try:
            with finger.select((runner,info)):
                yield runner,info
        finally:
            flat.cache_clear()


if __name__=="__main__":
    x=finger.schedule(.04,target=.01)
    yt=finger.run(x,loop=dict(drive=2))
    with emulated() as (engine,info):
        y=finger.run(x,loop=dict(drive=2))
        need(np.array_equal(yt,y),"M4 and host force result differ")
        print(info["code"],engine.history)
