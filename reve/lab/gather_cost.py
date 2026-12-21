"""Costed individual samples. Check each result independently of the C path."""
import argparse
import tempfile
from pathlib import Path
import struct

import numpy as np
from . import thumb,coast_compare as cc
from .records import check,receipt,OUT
from .cohort import rng

JOB='reve/lab/gather_case.c'
HDR=['reve/controller/'+k+'.h' for k in ['gather','linearize','observe','vector']]
INPUTS=[*thumb.INPUTS,JOB,*HDR,__file__]


def images():
    gen=rng('development',4002,'electronics',5101)
    lookup=np.trunc((np.arange(4096)[None,:]-2048)/np.array([97,133,117])[:,None]).astype('<i2')
    lookup[:,:3]=-32768
    lookup[:,-2:]=-32768
    lookup[2,990]=-32768
    records=[];cases=[]
    for n in (*range(1,20),25):
        for mapped in (0,1):
            for event in ('clean','random','zero','rail','invalid','high','skip','past'):
                a=(26-n)//2
                x=gen.integers(1800,2270,size=(3,25),dtype='<u2')
                if event=='random':x=gen.integers(8,4080,size=(3,25),dtype='<u2')
                if event=='zero':x[1,a+n-1]=0
                if event=='rail':x[0,a]=4095
                if event=='invalid':x[2,a+n//2]=990
                if event=='high':x[0,a+n//2]=65535
                if event=='skip':x[0,a-1]=0
                if event=='past':x[0,(a+n)%25]=0
                sequence=x[:,a:a+n].astype('i4')
                actual=sequence-2048
                bad=(sequence==0)|(sequence>=4095)
                if mapped:
                    adjust=np.take_along_axis(lookup,sequence&4095,axis=1).astype('i4')
                    actual=32*actual+adjust
                    bad|=(adjust==-32768)|(actual>=65535)|(actual<=-65536)
                flag=int(bad.any())
                body=x.tobytes()+struct.pack('<2xIII',a,n,mapped)
                tag=struct.pack('<I',flag)
                answer=struct.pack('<3iI',*actual.sum(axis=1),flag)
                records.append(lookup.tobytes()+body+bytes(20)+tag+answer)
                cases.append(dict(n=n,table_enabled=mapped,test=event,fail=flag))
    header=thumb.HEADER.pack(0x414d3445,len(records),lookup.nbytes,len(body),4,16)
    return header+b''.join(records),cases


def run(record=False):
    image,rows=images()
    results=[];system={}
    with tempfile.TemporaryDirectory(dir=OUT) as fold:
        binary=Path(fold)/'ranges.dat'
        binary.write_bytes(image)
        for name in ('m4','m7'):
            measured,info=thumb.execute(binary,JOB,HDR,save=name+'-gather.asm',cpu=name)
            system[name]=info
            results+=[dict(cpu=name,**r,**m) for r,m in zip(rows,measured,strict=True)]
    group=[]
    for tags,batch in cc.group(results,['cpu','table_enabled','n']):
        group.append(dict(**tags,cases=len(batch),**{k:max(z[k] for z in batch)
                       for k in ('optimistic','table','busy','instructions','transfers')}))
    files=cc.write('gather',[('calls',results,True),('chunks',group,False)],record)
    receipt('gather',INPUTS,system,record,files)
    print(len(results),'integer sum and rejection comparisons across two cores')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
