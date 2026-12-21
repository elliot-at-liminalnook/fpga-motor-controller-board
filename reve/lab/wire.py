"""Exercise and independently check encoder frame decoding in native C."""
from functools import lru_cache
from itertools import combinations
from collections import namedtuple
import argparse
import ctypes as c
import subprocess

import numpy as np

from .compile import build
from .records import OUT,EVIDENCE,check,compare,csv_text,receipt

INPUTS=[__file__,'reve/lab/compile.py','reve/lab/wire.cpp','reve/tests/wire_unit.c',
        'reve/controller/angle.h',EVIDENCE/'position-sources.json']
FORMAT={'AMT14':1,'AMT12':2,'OA':3,'OA_CRC':4,'AS':5}
Decoded=namedtuple('Decoded','status turn temp bits present')


def library():
    unit,cc=build('wirecheck',['reve/tests/wire_unit.c'],c=True)
    subprocess.run([unit],check=True)
    path,meta=build('wire',['reve/lab/wire.cpp'],shared=True)
    return path,dict(unit=cc,wrapper=meta)


def connect(path=None):
    so=c.CDLL(str(path or OUT/'bin/wire.so'))
    fn=so.wire_receive
    byte=np.ctypeslib.ndpointer(dtype=np.uint8,flags=('C_CONTIGUOUS','ALIGNED'))
    port=np.ctypeslib.ndpointer(dtype=np.uint16,flags=('C_CONTIGUOUS','ALIGNED'))
    fn.restype=c.c_int
    fn.argtypes=[byte,c.c_uint,c.c_uint,c.c_uint,port]
    return fn


def receive(fn,name,raw):
    data=np.ascontiguousarray(raw,dtype=np.uint8)
    check(data.ndim==2 and 0<data.shape[1]<=5,'packet size')
    out=np.zeros((len(data),5),np.uint16)
    check(fn(data,data.shape[1],data.shape[0],FORMAT[name],out)==0,'host decoder')
    return Decoded(*out.T)


@lru_cache
def odd_table():
    return np.array([1-(j.bit_count()&1) for j in range(16384)],dtype=np.uint16)


def crc_reference(block):
    # Polynomial long division on a whole word in contrast to the byte loop.
    check(1<=block.shape[1]<=6,'crc reference')
    n=np.zeros(len(block),dtype=np.uint64)
    for x in block.T:n=(n<<8)+x
    n<<=8
    for k in range(block.shape[1]*8-1,-1,-1):
        n^=((n>>(k+8))&1)*(0x107<<k)
    return n.astype(np.uint8)


def encode(name,reading,temperature=33351):
    # The caller supplies *physical* count width. OA simple reports the
    # position on a 14-bit fraction with two zero low bits as a hypothesis.
    n=4096 if name in ('AMT12','OA','OA_CRC') else 16384
    pos=np.asarray(reading)
    check(pos.ndim==1 and pos.dtype.kind in 'iu' and (pos>=0).all() and (pos<n).all(),'invalid rotor code')
    p=pos.astype(np.uint16)
    if name=='OA_CRC':
        t=np.broadcast_to(temperature,p.shape).astype(np.uint16)
        q=np.column_stack((p,p>>8,t,t>>8)).astype(np.uint8)
        return np.column_stack((q,crc_reference(q)))
    if name=='AS':
        v=p|((1-odd_table()[p])<<15)
        return np.column_stack((v>>8,v)).astype(np.uint8)
    check(name in FORMAT,'unknown encoder')
    p=p*(16384//n)
    p|=(odd_table()[p&0x2aaa]<<15)|(odd_table()[p&0x1555]<<14)
    return np.column_stack((p,p>>8)).astype(np.uint8)


def verify(fn,name):
    n=4096 if name in ('AMT12','OA','OA_CRC') else 16384
    pos=np.arange(n)
    codes=encode(name,pos)
    report=receive(fn,name,codes)
    check(not report.status.any() and (report.turn==pos*(65536//n)).all() and
          (report.bits==(n.bit_length()-1)).all(),'round trip')
    check((report.present==int(name=='OA_CRC')).all() and
          (report.temp==(33351 if name=='OA_CRC' else 0)).all(),'temperature')
    return n


def flips(fn,name,distance):
    q=encode(name,np.array([0]))
    b=q.shape[1]
    indices=np.array(list(combinations(range(b*8),distance)))
    words=(np.uint64(1)<<indices.astype(np.uint64)).sum(axis=1)
    mask=(words[:,None]>>(8*np.arange(b,dtype=np.uint64))).astype(np.uint8)
    # Count all combinations of 1..4 flipped data bits on one disclosed
    # nominal reading. Framing and timing are assumed perfect here.
    out=receive(fn,name,mask^q)
    ok=out.status==0
    delta=np.minimum(out.turn.astype(int),65536-out.turn.astype(int))
    changed=ok&(delta>0)
    tolerated=np.floor(65536./360.)   # study, one mechanical degree
    under=changed&(delta<=tolerated)
    large=under&(delta*20>65536.*5/360.)
    return dict(format=name,bits=distance,attempts=len(mask),no_code_error=int(ok.sum()),
            changed_angle=int(changed.sum()),small_wrong=int(under.sum()),
            small_over_5_deg_el_p20=int(large.sum()),changed_temperature=int(
                (ok&(out.temp!=33351)).sum()) if name=='OA_CRC' else 0)


def ambiguous(fn):
    # A nominal thermistor value at each possible 16-bit count in place of
    # the angle reply. Count valid interpretations, no probability model.
    x=np.arange(65536,dtype=np.uint32)
    samples=np.column_stack((x,x>>8)).astype(np.uint8)
    rows=[]
    for name in FORMAT:
        word=receive(fn,name,samples)
        right=word.status==0
        wrong=right&(word.turn!=0)
        small=wrong&(np.minimum(word.turn.astype(int),65536-word.turn.astype(int))<=65536/360.)
        rows.append(dict(format=name,words=len(x),same_length=int(name!='OA_CRC'),
              accepted=int(right.sum()),nonzero=int(wrong.sum()),within_1_degree=int(small.sum()),
              all_zero=int(right[0]),all_one=int(right[-1])))
    return rows


def timing():
    # Only command/response serialization and named waits.
    result=[]
    for name,rate,prologue,inner,payload,profile in (
            ('OA',2.,5.,3.2,20,'angle timing'),
            ('OA_CRC',2.,5.,3.2,50,'3.2 us assumed for combined'),
            ('AMT14',2.,5.,3.,20,'lower bound'),
            ('AMT12',2.,5.,3.,20,'lower bound'),
            ('AS',5.25,.35+16/5.25,.35+.35,16,'SPI register plus reply'),
            ('AS_10',10.,.35+16/10.,.35+.35,16,'SPI ceiling, setup unresolved')):
        t=prologue+inner+payload/rate
        result.append(dict(format=name,Mbps=rate,single_us=round(t,6),
                 double_us=round(t*2,6),slack_in_50us=round(50-t,6),
                 two_in_50us=round(50-2*t,6),
                 half_clock_less_51ns=round(500/rate-51,5) if name.startswith('AS') else '',
                 additional_guard='not included',timing=profile))
    return result


def run(record=False):
    path,info=library()
    fn=connect(path)
    nominal={key:verify(fn,key) for key in FORMAT}
    rows=[flips(fn,key,k) for key in FORMAT for k in range(1,5)]
    check(all(not r['no_code_error'] for r in rows if r['bits']==1),'single corrupt bit')
    words=ambiguous(fn)
    outputs=[]
    for name,data in [('damage',rows),('formats',words),('times',timing())]:
        p=EVIDENCE/('wire-'+name+'.csv')
        compare(p,csv_text(data),record)
        outputs.append(p)
    receipt('wire',INPUTS,dict(coverage=nominal,build=info,temperature_code=33351),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(ap.parse_args().record)
