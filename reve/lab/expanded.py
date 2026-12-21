"""Swap spare RAM for conversion time, keeping rejected raw samples visible."""
import argparse
import ctypes as ct
from pathlib import Path
import struct
import tempfile
import numpy as np
from . import pulse_budget as b,gather_cost as g,thumb,compile as native
from .records import check,receipt,OUT

FILE='reve/lab/expanded_case.c'
HDR=[*g.HDR,'reve/controller/expanded.h']
INPUTS=[*b.INPUTS,b.__file__,FILE,HDR[-1],__file__]
INVALID=1<<22


def samples():
    j,k=np.mgrid[:3,-2048:2048]
    correction=np.trunc(356.*np.sin((k+j*15)*.023)+j*30.).astype('<i2')
    correction[:,(k[0]<-2045)|(k[0]>2045)]=-32768
    corrected=k*32+correction
    lookup=np.where((correction==-32768)|(corrected>=65535)|(corrected<=-65536),
                     INVALID,corrected).astype('<i4')
    return correction,lookup


def images():
    rng=g.rng('development',4452,'electronics',6180)
    correction,lookup=samples()
    rows=[];records=[]
    for n in (*range(1,20),25):
        for event in ('good','large','one','top','two','high','low','mix','all','tail','outside','first'):
            a=(26-n)//2
            x=rng.integers(0,4096,size=(3,25),dtype='<u2')
            y=x[:,a:a+n]
            y[:]=rng.integers(15,4081,size=y.shape,dtype='<u2')
            if event=='large':y[:]=4080
            if event=='one':y[0,n//2]=1
            if event=='top':y[:]=4093
            if event=='two':y[0,-1]=4095;y[2,0]=0
            if event=='high':y[2,-1]=65535
            if event=='low':y[1,-1]=49152+2049
            if event=='mix':y[:]=16;y[2,0]=2
            if event=='all':y[:]=0
            if event=='tail':x[:,(a+n)%25]=1
            if event=='outside':x[:,a-1]=0
            if event=='first':y[:,0]=2048
            raw=y.astype(int)
            values=np.take_along_axis(lookup,raw%4096,axis=1).astype(int)
            reject=int(((raw>=4096)|(values==INVALID)).any())
            body=x.tobytes()+struct.pack('<2xIII',a,n,1)
            answer=struct.pack('<4i',*values.sum(axis=1),reject)
            records.append(lookup.tobytes()+body+bytes(20)+struct.pack('<I',reject)+answer)
            rows.append(dict(n=n,test=event,rejected=reject))
    header=thumb.HEADER.pack(0x414d3445,len(rows),32768,16384+len(body),4,16)
    return header+b''.join(records),rows


def check_init():
    so,flags=native.build('expanded',[FILE],c=True,shared=True)
    expand=ct.CDLL(str(so)).expand_table
    expand.argtypes=[ct.c_void_p]*2
    correction,lookup=samples()
    out=np.zeros_like(lookup)
    asbytes=lambda:expand(correction.ctypes.data,out.ctypes.data)
    check(asbytes() and np.array_equal(lookup,out),'preparation')
    for j,k in [(0,0),(2,4095),(1,4092),(0,2010)]:
        old=correction[j,k]
        correction[j,k]=0 if abs(k-2048)>2045 else 5000
        check(not asbytes(),'bad profile still usable')
        correction[j,k]=old
    return flags


def schedule(chunk,n,cost):
    clock=b.CLOCK['m7']
    q,w=b.jobs('m7','early',cost,True)
    f=[]
    for k in range(n):
        def test(a):return b.timeline(clock,q,chunk,True,False,n,k,a)
        def slack(row):return min(r['slack'] for r in row)
        nominal=test(1.)
        spent=sum(t['cost'] for t in nominal)
        free=int(.8*clock.ticks*3)-spent
        slow=slack(test(1.2))
        f.append(dict(n=n,kind=cost,first=k,total=spent,free=free,margin=slack(nominal),
                      slow=slow,screen=int(min(free,slow)>=0)))
    return max(f,key=lambda row:(min(row['free'],row['slow']),row['margin'],row['free']))


def run(record=False):
    init=check_init()
    data,rows=images()
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path=Path(tmp)/'expanded.dat';path.write_bytes(data)
        cost,log=thumb.execute(path,FILE,HDR,save='expanded.asm',cpu='m7')
    results=[dict(**r,**m) for r,m in zip(rows,cost,strict=True)]
    grouped=[]
    for tags,batch in g.cc.group(results,['n']):
        grouped.append(dict(**tags,**{key:max(s[key] for s in batch)
                     for key in ('instructions','optimistic','table','busy','transfers')}))
    table=[]
    for kind in b.COSTS:
        costs={r['n']:r[kind] for r in grouped}
        costs[0]=0
        for n in (6,8,10,12,16):
            table.append(schedule(costs,n,kind))
            if n==12:print(table[-1])
    files=g.cc.write('expanded',[('calls',results,True),('loads',grouped,False),
                                  ('timing',table,False)],record)
    receipt('expanded',INPUTS,dict(compiler=init,emulation=log),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
