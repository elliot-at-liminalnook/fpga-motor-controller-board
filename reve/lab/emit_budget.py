"""Charge the real processor for forming the front half of the sensor check."""
import argparse
import ctypes as ct
from pathlib import Path
import struct
import tempfile
import numpy as np

from . import monitor_wire as wire
from .inspect_budget import thumb,host,cc
from .monitor_wire import d
from .records import EVIDENCE,OUT,check,receipt

JOB='reve/lab/emit_case.c'
HEADER='reve/controller/sender.h'
INPUTS=[*wire.INPUTS,*wire.trial.INPUTS,wire.trial.__file__,*thumb.INPUTS,host.__file__,cc.__file__,
        EVIDENCE/'logic_sensor.json',EVIDENCE/'expanded.json',JOB,HEADER,__file__]
SOURCE=np.dtype([('x','<u2',(3,25)),('tag','<u2'),('center','<f4'),('displacement','<f4'),
                 ('packet','<u8'),('prefix','<u4')])
IDS=[5526]


def unpack(t):
    raw=t.row.inputs[:,:,:3]
    centers=wire.a.a.take(raw)
    inp=np.zeros(len(raw),SOURCE)
    inp['x']=centers.transpose(0,2,1)+2048
    inp['tag']=np.arange(len(inp))
    inp['center']=t.row.planned[:,0]
    inp['displacement']=t.row.planned[:,1]
    inp['packet']=t.signals.raw
    check(np.all(inp['center']==t.row.planned[:,0]) and
          np.all(inp['displacement']==t.row.planned[:,1]),'lost precision')
    mask,bits=wire.assemble(t.signals,raw)
    exp=np.frombuffer(bits,dtype='u1',offset=2).reshape(-1,26)[:,:12]
    return inp,exp,mask


def capture(source=JOB):
    path,info=host.build('emit',[source],c=True,shared=True)
    fn=ct.CDLL(str(path)).export_checks
    p=ct.c_void_p
    fn.argtypes=[ct.c_int,p,p,ct.c_uint,p,p]
    fn.restype=ct.c_int
    def call(inp,selected,handle=None):
        n=len(inp)
        out=np.zeros((n,12),'u1')
        marks=np.zeros(n,'u1')
        marks[np.asarray(selected,dtype=int)]=1
        check(inp.dtype==SOURCE and SOURCE.itemsize==172 and inp.flags.c_contiguous,'record shape')
        count=fn(handle.fileno() if handle else -1,wire.CRC.ctypes.data,inp.ctypes.data,n,
                 marks.ctypes.data,out.ctypes.data)
        check(count==(int(marks.sum())*2 if handle else 0),'send input capture')
        return out
    return call,info


def collect(trials):
    groups=[]
    for t in trials:
        a,b,m=unpack(t)
        first=d.first(m!=0)
        tags=tuple(sorted({k for k in (0,1,2,47,48,49,len(a)//2,first,first-1,len(a)-1)
                           if 0<=k<len(a)}))
        groups.append((t.row.nominal.b.motor,t.episode,t.row.nominal.index,a,b,tags))
    return groups


def simulate(lines,fn,emit=True):
    records=[]
    total=0
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        image=Path(folder)/'send.dat'
        with image.open('wb',buffering=0) as f:
            f.write(struct.pack('<6I',0x414d3445,0,256,172,528,12))
            for k,ep,i,inp,exp,tags in lines:
                observed=fn(inp,tags,f)
                bad=np.argwhere(observed!=exp)
                if len(bad):
                    j=bad[0,0]
                    raise ValueError(f'{k} {ep} {i} {j} {exp[j]} != {observed[j]}')
                total+=len(inp)
                records.extend(dict(motor=k,episode=ep,index=i,sample=j,part=part,
                    status=int(exp[j,10])) for j in tags for part in ('prefix','packet'))
        with image.open('r+b') as f:
            f.seek(4);f.write(struct.pack('<I',len(records)))
        print('physical records',total,'sampled costs',len(records),flush=True)
        if emit:traces,meta=thumb.execute(image,JOB,[HEADER],cpu='m7',save='send.asm')
    if not emit:return total
    for row,cost in zip(records,traces,strict=True):row.update(cost)
    return total,records,meta


def run(workers=1,record=False):
    encode,info=capture()
    sets,src=d.experiments('confirmation',IDS,collect,workers,extra=True)
    check(len(sets)==8*len(IDS)*43,'motion coverage')
    total,rows,target=simulate(sets,encode)
    summary=[dict(**k,calls=len(g),**{name:max(r[name] for r in g) for name in
              ('instructions','transfers','optimistic','table','busy')})
              for k,g in cc.group(rows,['part'])]
    print(summary)
    files=cc.write('send',[('calls',rows,True),('load',summary,False)],record)
    receipt('send',INPUTS,dict(compiler=info,driver=src,target=target,frames=total),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
