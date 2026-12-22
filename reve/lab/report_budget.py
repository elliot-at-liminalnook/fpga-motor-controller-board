"""Compare an integer two-at-a-time sender with an independent wire oracle."""
import argparse
import ctypes as ct
from pathlib import Path
import struct
import tempfile
from unittest.mock import patch
import numpy as np

from . import emit_budget as em
from .emit_budget import thumb,host,cc,wire
from .records import EVIDENCE,OUT,receipt,check

JOB='reve/lab/report_case.c'
HEADER='reve/controller/report.h'
INPUTS=[*em.INPUTS,em.__file__,EVIDENCE/'send.json',JOB,HEADER,__file__]
DTYPE=np.dtype([('x','<u2',(3,26)),('center','<f4'),('displacement','<f4'),
                ('packet','<u8'),('tag','<u4'),('prefix','<u4')])
IDS=[5567]
OLD_DECODER=thumb.decode


def decoder(inst):
    op,length,args=inst
    if op.split('.')[0] in ('umlal','smlal'):
        # Charge one extra cycle in both nonoptimistic proxies for
        # the long multiply-accumulate. Record executed mnemonics.
        return thumb.service.Cost(length,extra=1)
    return OLD_DECODER(inst)


def code_test(lib):
    fn=lib.radians
    fn.argtypes=[ct.c_void_p]*4+[ct.c_uint]
    fn.restype=None
    scale=65536/(2*np.pi)
    # The converter is monotone. Check each side of every rounded-code
    # boundary at the nearest binary32 number and its two neighbors.
    c=(np.arange(int(7*scale)+1)+.5)/scale
    x=c.astype('f4')
    z=np.r_[np.float32(0.),x,np.nextafter(x,np.float32(0)),np.nextafter(x,np.float32(8))]
    z=np.r_[z,-z,np.ldexp(np.ones(152,'f4'),np.arange(-149,3))]
    z=np.ascontiguousarray(z,dtype='f4')
    y,q,u=np.zeros((3,len(z)),'<i8')
    fn(*(i.ctypes.data for i in (z,y,q,u)),len(z))
    expected=z.astype('f8')*scale
    oracle=np.rint(expected).astype('i8')
    bad_count=int((u!=oracle).sum())
    disagrees=int((y!=oracle).sum())
    error=np.max(abs(q/2.**30-expected/3.))
    check(bad_count>=2 and disagrees==0 and error<1.e-9,'fixed-point regression')
    j=int(np.flatnonzero(u!=oracle)[0])
    return dict(tests=len(z),legacy=bad_count,miss=disagrees,
                first=float(z[j]),exact=int(oracle[j]),old=int(u[j]),delta_max=float(error))


def library():
    path,info=host.build('report',[JOB],c=True,shared=True)
    lib=ct.CDLL(str(path))
    fn=lib.export_report
    p=ct.c_void_p
    fn.argtypes=[ct.c_int,p,p,ct.c_uint,p,p]
    fn.restype=ct.c_int
    def call(x,tags,handle=None):
        n=len(x)
        data=np.zeros(n,DTYPE)
        data['x'][:,:,1:]=x['x']
        for field in ('center','displacement','packet','tag'):data[field]=x[field]
        out=np.zeros((n,12),'u1')
        marks=np.zeros(n,'u1')
        marks[np.asarray(tags,dtype=int)]=1
        check(data.dtype.itemsize==180,'transfer geometry')
        count=fn(handle.fileno() if handle else -1,wire.CRC.ctypes.data,
                 data.ctypes.data,n,marks.ctypes.data,out.ctypes.data)
        check(count==(int(marks.sum())*2 if handle else 0),'capture failed')
        return out
    return call,dict(**info,angle=code_test(lib))


def challenge(count=10000):
    gen=em.d.c.p.rng('development',5538,'electronics',9098)
    x=np.zeros(count,em.SOURCE)
    x['tag']=np.arange(count)
    x['packet']=gen.integers(0,1<<40,count,dtype=np.uint64)
    x['center']=gen.uniform(-7.,7.,count)
    x['displacement']=gen.uniform(-4.,4.,count)
    x['x']=gen.integers(0,4096,(count,3,25),dtype=np.uint16)
    # Exact threshold and one count either side, both signs, crossing
    # both kinds of halfword boundary and each end of the aperture.
    x['x'][::2]=2048
    for j in range(0,count,2):
        if j:
            x['x'][j-1,:,-1]=2048
            if j%14!=2:x['x'][j,(j//2)%3,(j//6)%25:]+=np.uint16((95+j//150%3) if j%4 else 65536-95-j//150%3)
    # Use one independent signed calculation on all 25 conversions.
    raw=x['x'].astype(np.int32)
    prior=np.full((count,3),2048,np.int32)
    prior[1:]=raw[:-1,:,-1]
    flat=(np.ptp(raw,axis=2)==0).all(axis=1)
    flat[:2]=False
    diff=np.diff(raw,axis=2,prepend=prior[:,:,None])
    jump=(abs(diff)>96).any(axis=(1,2))
    block=raw[:,:,13:]
    clipped=((block<=0)|(block>=4095)).any(axis=(1,2))
    status=0xa0+clipped.astype(int)+flat*2+8*jump
    expected=wire.lane(count,x['tag'],wire.a.g.units(x['center'].astype('f8')),
                  (block-2048).sum(axis=2),status,0x5a)
    return x,expected


def run(record=False,workers=1,quick=False):
    fn,info=library()
    print(info['angle'],flush=True)
    force,expected=challenge()
    check(np.array_equal(fn(force,[]),expected),'pair boundary tests')
    if quick:
        check(not record,'partial record')
        sets=[('-', 'artificial',0,force,expected,[0,1,3,4,51,160])]
    else:
        sets,src=em.d.experiments('confirmation',IDS,em.collect,workers,extra=True)
        check(len(sets)==8*len(IDS)*43,'coverage')
    rows=[]
    total=0
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        image=Path(folder)/'cost.dat'
        with image.open('wb',buffering=0) as f:
            f.write(struct.pack('<6I',0x414d3445,0,256,180,528,12))
            for k,ep,i,inp,exp,tags in sets:
                observed=fn(inp,tags,f)
                bad=np.argwhere(observed!=exp)
                if len(bad):
                    j=bad[0,0]
                    raise ValueError(f'{k} {ep} {i} {j} {exp[j]} != {observed[j]}')
                total+=len(inp)
                rows.extend(dict(motor=k,episode=ep,index=i,sample=j,part=part,
                        status=int(exp[j,10])) for j in tags for part in ('prefix','packet'))
        with image.open('r+b') as f:
            f.seek(4);f.write(struct.pack('<I',len(rows)))
        print('physical words',total,'sampled costs',len(rows),flush=True)
        with patch.object(thumb,'decode',decoder):
            traces,meta=thumb.execute(image,JOB,[em.HEADER,HEADER],cpu='m7',save='report.asm')
    for row,cost in zip(rows,traces,strict=True):row.update(cost)
    summary=[dict(**k,calls=len(g),**{name:max(r[name] for r in g) for name in
              ('instructions','transfers','optimistic','table','busy')})
              for k,g in cc.group(rows,['part'])]
    print(summary)
    if quick:return
    files=cc.write('report_clock',[('calls',rows,True),('load',summary,False)],record)
    receipt('report_clock',INPUTS,dict(compiler=info,driver=src,target=meta,
            frames=total,boundaries=len(force)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--quick',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
