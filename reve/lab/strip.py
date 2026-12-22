"""Fixed-length current conversion over raw, unpadded, alternating banks."""
from pathlib import Path
import argparse
import struct
import tempfile
import numpy as np
from . import expanded as ex,thumb
from .records import check,receipt,EVIDENCE,OUT,ROOT

SUBJECT='reve/lab/strip.c'
HEADERS=[*ex.HDR,'reve/controller/strip.h']
INPUTS=[*ex.INPUTS,ex.__file__,SUBJECT,HEADERS[-1],__file__,
       EVIDENCE/'expanded-loads.csv',EVIDENCE/'expanded.json','docs/rev-e/PACKING-TEST.md']
DATA=((6,19),(7,0),(12,7))
cc=ex.g.cc


def images():
    rng=ex.g.rng('development',11001,'electronics',6180)
    _,table=ex.samples()
    samples=[];records=[]
    for bank in (0,1):
        for n,a in DATA:
            def add(x,label,m=n,start=bank,visible=n+a,valid=1,deny=False):
                if deny:
                    result=[0,0,0];reject=1
                else:
                    u=x[:,bank,a:a+n].astype(int)
                    v=np.take_along_axis(table,u&4095,axis=1).astype(int)
                    result=v.sum(axis=1)
                    reject=int(np.any((u&0xf000)!=0) or np.any(v==ex.INVALID))
                ack=rng.choice([0,0,2,2048])
                words=struct.pack('<10I3iI',m,start,visible,valid,ack,0,0,0,0,int(ack)|reject,
                                  *result,reject)
                records.append(table.tobytes()+x.tobytes()+words)
                samples.append(dict(bank=bank,n=n,event=label,rejected=reject))
            x=rng.integers(0,65536,(3,2,25),dtype='<u2')
            y=x[:,bank,a:a+n]
            y[:]=rng.integers(15,4070,y.shape)
            add(x,'good')
            add(x,'visible',visible=25)
            add(x,'future',visible=a+n-1,deny=True)
            add(x,'count',visible=26,deny=True)
            add(x,'inactive',valid=0,deny=True)
            add(x,'format',valid=2,deny=True)
            add(x,'bank',start=2,deny=True)
            add(x,'size',m=10,deny=True)
            for k in (18,4022,2047,1,65535):
                y[:]=k
                add(x,'whole_'+str(k))
            for j in range(3):
                for t in range(n):
                    y[:]=18
                    y[j,t]=1
                    add(x,'rail')
                    y[j,t]=2053+(4096<<((t+j)%4))
                    add(x,'malformed')
    head=thumb.HEADER.pack(0x414d3445,len(records),32768,16384+300+16,4,16)
    return head+b''.join(records),samples


def run(record=False):
    data,rows=images()
    with tempfile.TemporaryDirectory(dir=OUT) as wd:
        path=Path(wd)/'span.dat'
        path.write_bytes(data)
        cost,info=thumb.execute(path,SUBJECT,HEADERS,cpu='m7',save='strip.asm')
    full=[dict(**r,**t)for r,t in zip(rows,cost,strict=True)]
    old={int(t['n']):t for t in ex.b.read('expanded-loads')}
    by_len=[]
    for keys,batch in cc.group(full,['n']):
        row=old[keys['n']]
        by_len.append(dict(**keys,calls=len(batch),**{k:max(t[k]for t in batch)for k in
                ('instructions','transfers','table','optimistic','busy')},was=int(row['table'])))
    print(by_len)
    files=cc.write('strip',[('work',full,True),('groups',by_len,False)],record)
    receipt('strip',INPUTS,dict(compiler=info),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
