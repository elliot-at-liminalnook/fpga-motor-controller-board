"""Bit-level comparison with an independent 32-bit software vote on the same wire."""
import argparse
import csv
import ctypes as ct
import json
import struct
from pathlib import Path
import tempfile
import numpy as np

from . import monitor_wire as wire,thumb,compile as host,coast_compare as cc
from .records import EVIDENCE,OUT,receipt,digest,check

SRC='reve/lab/inspect_case.c'
HEADER='reve/controller/inspect.h'
INPUTS=[SRC,HEADER,wire.__file__,*thumb.INPUTS,host.__file__,cc.__file__,
       EVIDENCE/'logic_sensor.json',EVIDENCE/'logic-streams.csv',
       EVIDENCE/'readout-sources.json',EVIDENCE/'processors-sources.json',__file__]


def load():
    log=json.loads((EVIDENCE/'logic_sensor.json').read_text())['results']
    where=OUT/'vote_stream/input.bin'
    check(where.is_file() and log['source']==digest(where),'reproduce monitor_wire first')
    with (EVIDENCE/'logic-streams.csv').open() as handle:
        rows=list(csv.DictReader(handle))
    with where.open('rb') as src:
        for r in rows:
            n=int.from_bytes(src.read(2),'big')
            check(n>0 and n==int(r['inputs']),'order')
            payload=np.frombuffer(src.read(n*26),dtype='u1').reshape(n,26)
            yield r,payload
        check(not src.read(1),'untested trailing data')


def software():
    path,cc=host.build('inspect',[SRC],c=True,shared=True)
    run=ct.CDLL(str(path)).capture
    ptr=ct.c_void_p
    run.argtypes=[ct.c_int,ptr,ptr,ct.c_uint,ptr,ptr]
    run.restype=ct.c_int
    return run,cc


def observe(run,packets,path=None,selected=None):
    n=len(packets)
    check(packets.shape==(n,26) and packets.flags.c_contiguous and packets.dtype==np.uint8,
          'record layout')
    output=np.zeros(n,'<u4')
    shots=np.zeros(n,'u1')
    if selected is not None:shots[selected]=1
    saved=run(path.fileno() if path else -1,wire.CRC.ctypes.data,
              packets.ctypes.data,n,shots.ctypes.data,output.ctypes.data)
    check(saved==(int(shots.sum()) if path else 0),'capture')
    return output


def record_inputs(run,path):
    ledger=[]
    total=0
    # Identical flags for every wire word, including records after refusal.
    with path.open('wb',buffering=0) as f:
        header=struct.pack('<6I',0x414d3445,0,256,24,260,4)
        check(len(header)==24,'Thumb record prefix')
        f.write(header)
        for row,packets in load():
            n=len(packets)
            expect=packets[:,24].astype(int)*256+packets[:,25]
            first=int(row['expected'])
            tags=sorted({v for v in (0,1,11,12,47,48,64,n//2,n-1,first,first-1,first+2)
                        if 0<=v<n})
            out=observe(run,packets,f,tags)
            check(np.array_equal(out,expect),'portable alarm disagrees at '+row['number'])
            total+=n
            ledger.extend(dict(stream=row['number'],motor=row['motor'],episode=row['episode'],
                        sample=k,alarm=int(out[k])) for k in tags)
        # Alter valid packets, without recomputing their check byte.
        packets=np.array(next(load())[1][:192],copy=True)
        check(len(packets)==192,'negative cases')
        for i in range(192):packets[i,i//8]^=128>>(i%8)
        got=observe(run,packets,f,np.arange(192))
        check((got&2048).all(),'single-bit change undetected')
        ledger.extend(dict(stream=-1,motor='-',episode='flip',sample=k,alarm=int(v))
                      for k,v in enumerate(got))
    with path.open('r+b') as f:
        f.seek(4);f.write(struct.pack('<I',len(ledger)))
    return ledger,total


def budget(rows):
    # Test alternative arrival times and available link rates. No implicit
    # positive timing credit for unimplemented DMA, dispatch and a hardware veto.
    critical=[max(r[k] for r in rows) for k in ('optimistic','table','busy')]
    costs=[]
    for delay in (5.,2.):
        for divider in (16,8):
            end=delay*168.+96*divider
            for extra in (0,160):
                available=int(2800-end-extra)
                flag=dict(select_us=delay,rate_MHz=168/divider,allowance=extra,
                          arrival_us=round(end/168.,5),available=available,
                          half_clock_ns=round(500.*divider/168.,4))
                for peak,k in zip(critical,('optimistic','table','busy'),strict=True):
                    flag[k+'_room']=available-peak
                    flag[k+'_late']=sum(r[k]>available for r in rows)
                costs.append(flag)
    return costs


def run(record=False):
    op,info=software()
    with tempfile.TemporaryDirectory(dir=OUT) as root:
        path=Path(root)/'costs.dat'
        rows,n=record_inputs(op,path)
        print('words',n,'calls',len(rows),flush=True)
        sim,build=thumb.execute(path,SRC,[HEADER],save='inspect.asm')
    for r,d in zip(rows,sim,strict=True):r.update(d)
    cost=budget(rows)
    print('peaks',max(r['table'] for r in rows),max(r['busy'] for r in rows))
    for r in cost:print(r)
    files=cc.write('inspect',[('calls',rows,True),('timing',cost,False)],record)
    receipt('inspect',INPUTS,dict(test=n,compiler=info,thumb=build),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
