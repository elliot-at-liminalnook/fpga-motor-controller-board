"""Corroborate a repeated pair of actual neighboring sensor codes."""
import argparse
import ctypes as ct
from itertools import product
import numpy as np
from . import motion_union as u
from .motion_union import p,w,receipt,EVIDENCE,check,cc,earlier

CPP='reve/lab/neighbors.c'
INPUTS=[*u.INPUTS,u.__file__,CPP,'reve/controller/neighbors.h',
        EVIDENCE/'union.json','docs/rev-e/NEIGHBORS-TEST.md',__file__]
IDS=range(6100,6164)


def library():
    return p.build('neighbors',[CPP],c=True,shared=True)


def connect(path):
    fn=ct.CDLL(str(path)).neighbor_check
    x=np.ctypeslib.ndpointer(dtype=np.uint16,flags=('C_CONTIGUOUS','ALIGNED'))
    y=np.ctypeslib.ndpointer(dtype=np.int32,flags=('C_CONTIGUOUS','ALIGNED'))
    fn.argtypes=[ct.c_uint,x,ct.c_uint,y]
    fn.restype=ct.c_int
    return fn


def check_idle(fn,bits,raw,counts):
    a=np.column_stack((raw,counts)).astype(np.uint16,order='C')
    out=np.empty(2,np.int32)
    check(a.shape==(len(raw),2) and len(raw) and fn(len(raw),a,bits,out)==0,'sensor inputs')
    return tuple(int(v) for v in out)


def variations(at,bits,angle,disk):
    held=angle.copy()
    held[at:]=angle[at-1]
    flicker=held.copy()
    pitch=1<<(16-bits)
    cycles=np.arange(len(disk)-at)//3
    flicker[at:]^=(cycles%2*pitch).astype(np.uint16)
    # A third position makes the pair rule blind again.
    jitter=held.copy()
    jitter[at:]=((int(held[at])+(cycles%3-1)*pitch)&65535).astype(np.uint16)
    stop=disk.copy()
    stop[at:]=disk[at-1]
    edge=disk.copy()
    edge[at:]+=2
    return dict(healthy=(angle,disk),freeze=(held,disk),both=(held,stop),jitter=(flicker,disk),
                disk=(angle,stop),edge=(angle,edge),three=(jitter,disk))


def score(fn,old,lot,i,motor,scene):
    name,reader,angle,opt,at=p.sensor(lot,i,motor,scene)
    bits=p.c.p.SENSORS[reader][1]
    disk=opt.counts
    body=dict(index=i,motor=motor,task=name,reader=reader,at=at,
           moving=int(name not in ('still','rest_trigger')),future=len(angle)-at,
           span=int(np.ptp(disk[at:])),invalid=int(opt.rate_hz>100000 or opt.acceleration>250000))
    narrow,wide,neighbor={},{},{}
    for case,(a,b) in variations(at,bits,angle,disk).items():
        first,second=p.evaluate(old,u.PAIRS,a,b)
        x,y=check_idle(fn,bits,a,b)
        check(first==x,'different narrow rule')
        narrow[case]=x
        wide[case]=earlier(x,second)
        neighbor[case]=earlier(x,y)
    return [dict(rule=k,**body,**r) for k,r in enumerate((narrow,wide,neighbor))]


def run(record=False):
    binary,report=library()
    base,other=p.library()
    fn=connect(binary)
    old=p.connect(base)
    example=score(fn,old,'challenge',5912,'D63',w.ADDED[3])
    check([r['healthy'] for r in example]==[-1,1226,-1],'lost counterexample')
    data=[]
    for idx,motor,scene in product(IDS,p.c.DUTY,p.SCENES+w.ADDED):
        data.extend(score(fn,old,'confirmation',idx,motor,scene))
    groups=list(w.report(data,['rule']))
    for row in groups:
        row['three_miss']=sum(t['rule']==row['rule'] and t['moving'] and
                           t['three']<t['at'] for t in data)
        print(row)
    files=cc.write('neighbors',[('total',groups,False),('by_task',list(w.report(data,
      ['rule','task'])),False),('details',data,True)],record)
    receipt('neighbors',INPUTS,dict(checker=report,old=other,cases=len(data),
              codes=['narrow','wide','neighbors']),record,files)


if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--record',action='store_true')
    run(**vars(q.parse_args()))
