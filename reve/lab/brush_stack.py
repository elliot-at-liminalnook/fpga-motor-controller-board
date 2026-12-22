"""Brushed hand experiment. Isolate D measurement, scalar tasks and extra recovery code."""
import argparse
from contextlib import contextmanager
import ctypes as ct
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch
import numpy as np

from revd import sample as D, shear as rubber
from . import rebound as r,brush as b
from .rebound import P,base,check,write,EVIDENCE,receipt
from .records import OUT,ROOT,manifest,digest,canonical

K=D.K
F=base.f
WORK=OUT/'fingers'/'brush'
LOGIC=ROOT/'reve/controller/catch.h'
PAST=D.T.EVIDENCE/'sample.jsonl.gz'
INPUTS=[*b.INPUTS,b.__file__,b.STOCK,EVIDENCE/'brush.json',
        *r.INPUTS,r.__file__,__file__,LOGIC,K.__file__,D.__file__,rubber.__file__,PAST,
        'revd/fixture.cpp','revd/visco.hpp','revd/sample.cpp']


@dataclass(frozen=True)
class Catch:
    name:str
    initial:float=6.55
    high:float=6.55
    late:int=10
    rate:float=440.
    extra:float=440.
    predict:float=0.
    reserve:float=0.


ORIGINAL=Catch('old')


def key():
    return dict(files=manifest(INPUTS),sample=D.T.pack(K.manifest('sample')),
                stock=base.h.T.pack(base.sources()))


def directory():
    return WORK/sha256(canonical(key()).encode()).hexdigest()[:24]


def edit(s,old,new):
    check(s.count(old)==1,old)
    return s.replace(old,new)


def compile_here():
    home=directory()
    home.mkdir(exist_ok=True,parents=True)
    so=home/'brush.so'
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        here=Path(tmp)
        (here/'m4').mkdir()
        for f in ('step.c','execute.hpp'):
            (here/'m4'/f).write_bytes((F.finger.M4/f).read_bytes())
        F.finger.carry(here)
        (here/'m4/step.c').rename(here/'carried.inc')
        K.copy_sampled(here)
        s=F.CPP.read_text()
        s=edit(s,'struct Supervisor {','''thread_local ECatchPlan mode{};
extern "C" int schedule(int size,const double *coeff){
    if(size!=7)return 1;
    mode=touch::unpack<ECatchPlan>(coeff,size);
    return 0;
}
struct Supervisor {
    ECatch catch_state{};''')
        s=edit(s,'else if(alarm) request=min(high,request+rate*.001);',
             '''else if(alarm) {
            if(mode.high) {
                double active=ecatch_next(&catch_state,&mode,estimate,1,2,1);
                // A failure cannot count. Continue only as an unqualified
                // trajectory with base pressure. This is not a safe state.
                request=active<0.?base:active;
            } else request=min(high,request+rate*.001);
        }''')
        s=edit(s,'double(allowed),s.bulk_a,s.bulk_b,','double(c.catch_state.bad),s.bulk_a,s.bulk_b,')
        (here/'src.cpp').write_text('#include "sample.cpp"\n#include "catch.h"\n'+s)
        cmd=[*F.finger.OPTIONS,'-I',tmp,'-I',str(K.SIM),'-I',str(D.T.HERE),
              '-I',str(LOGIC.parent),'src.cpp','-o','brush.so']
        subprocess.run(cmd,cwd=tmp,timeout=500,check=True)
        check(home==directory(),'changed during build')
        (here/'brush.so').replace(so)
    (home/'hash').write_text(digest(so))
    return home


@lru_cache
def library():
    home=directory()
    so=home/'brush.so'
    check(so.exists() and digest(so)==(home/'hash').read_text(),'build using brush_stack under queue')
    x=ct.CDLL(str(so))
    u=ct.c_int
    f=F.lab.A
    x.d_set.argtypes=x.schedule.argtypes=[u,f]
    x.d_set.restype=x.schedule.restype=u
    x.d_grip.argtypes=[u,f,u,f]*2+[f,u,u,u,f,ct.c_char_p,ct.c_uint]
    x.d_grip.restype=u
    x.trial.argtypes=[u,f,u,f,u,u,f,u,f,ct.c_char_p,ct.c_uint]
    x.trial.restype=u
    return x


@contextmanager
def route(plan,sampler):
    x=library()
    cfg=np.array(astuple(plan)[1:],float) if plan else np.zeros(7)
    sense=np.array(astuple(sampler),float)
    D.validate(sampler)
    check(not x.schedule(len(cfg),cfg) and not x.d_set(len(sense),sense),'bad configuration')
    with patch.object(F,'native',lambda:x.d_grip):
        yield x


def previous(data):
    row,=data
    name=row['trial'];i=row['axis']
    # The historical base recalibrates without this extra pickup.
    with patch.object(D,'library',library):
        actual=D.experiment(i,name)
    check(D.T.pack(dict(axis=i,trial=name,**actual))==D.T.pack(row),('replay',name,i))
    return dict(axis=i,trial=name,peak=actual['worst_A'],wins=sum(actual['wins'].values()),
                heat=actual['max_J'],trip=actual['trip'])


def fixtures():
    cases=D.T.data('sample')
    other=('archived','thin','lost','thick','latency','matched','short','filter','quarter')
    return [(row,) for row in cases if row['trial']=='thin_slow' or
            row['axis']==0 and row['trial'] in other]


def build(record=False,workers=1):
    check(1<=workers<=4,'workers')
    with base.linked():
        base.load()
        home=compile_here()
        library()
        print('built',home.name,flush=True)
        with get_context('fork').Pool(workers) as pool:
            result=list(pool.map(previous,fixtures(),chunksize=1))
        seed,dev,info=r.devices('development',0,0)
        y=r.force(dev,0,seed,.55)
        with route(ORIGINAL,D.Acquisition()):
            replay=r.force(dev,0,seed,.55)
        delta={name:float(np.max(abs(y[name]-replay[name]))) for name in F.FIELDS}
        check(max(delta.values())<1.e-9,('old law differs',delta))
        rows=[('replay',result,False)]
        files=write('brush_stack',rows,record)
        receipt('brush_stack',INPUTS,dict(binary=digest(home/'brush.so'),build=key(),
               replay=delta,count=len(result)),record,files)
    print('reproduced',len(result),'max error',max(delta.values()))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    build(**vars(cli.parse_args()))
