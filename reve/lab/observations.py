"""Arm execution of a fixed observation link. Independent generation and state oracle."""
import argparse
import ctypes as ct
import struct
import zlib
from . import endpoint as e
from .records import check,receipt,EVIDENCE
from .compile import build
HEADER='reve/controller/observation.h'
TASK='reve/lab/observation.c'
INPUTS=[*e.INPUTS,e.__file__,__file__,HEADER,TASK,'reve/lab/compile.py',
        'docs/rev-e/PORT-TEST.md','reve/reference/port.tsv',EVIDENCE/'port-sources.json']
MASK=0xffffffff
STAMP=MASK+1
VALUES=(-8388608,-1,0,8388607)
NAME=0x93822292


def packet(when=STAMP,serial=1,kind=1,instance=NAME,valid=1,flags=0,values=VALUES):
    body=struct.pack('<4BIII',0xe5,kind,valid,flags,instance,serial,when&MASK)
    body+=b''.join(int(i).to_bytes(3,'little',signed=True)for i in values)
    return body+struct.pack('<I',zlib.crc32(body))


def vector(name,issue,*,data=None,start=STAMP,delta=0,age=450,kind=1,seq=1,
           period=250,ok=1,n=32,fault=0,values=VALUES):
    event=start+delta
    if data is None:data=packet(start,seq,kind,values=values)
    wire=struct.pack('<QQII',event+age,event,ok,n)+data
    def state(t,advance,reason):
        return struct.pack('<Q8I',t,NAME,kind,seq+advance,period,395,472,reason,0)
    before=state(start,0,fault)
    after=state(start if issue else start+period,int(not issue),issue)
    out=struct.pack('<II4i',issue,0 if issue else age,*((0,)*4 if issue else values))
    return 0,name,wire,before,after,out


def frames():
    for kind in range(1,5):
        yield vector('class_'+str(kind),0,kind=kind)
    for edge in range(-3,4):
        yield vector('phase_'+str(edge),2 if abs(edge)>2 else 0,delta=edge)
    for j in [1,2,3,0xffffffa0]:
        yield vector('wrap_'+str(j),0,start=STAMP-j,seq=MASK-1)
    for n in (0,1,31,33):yield vector('count_'+str(n),32,n=n)
    for us in [-20,0,394,395,472,473,1000,STAMP]:
        yield vector('age_'+str(us),16 if us<395 or us>472 else 0,age=us)
    for name,flag,args in [
        ('missing_clock',2,dict(ok=0)),('already_stopped',16,dict(fault=16)),
        ('overflow',1,dict(seq=MASK)),('reboot',1,dict(seq=0)),
        ('duration',1,dict(period=400)),('limit',1,dict(start=(1<<64)-497,period=500)),
        ('replayed',4,dict(seq=2,data=packet(serial=1))),('gap',4,dict(data=packet(serial=2))),
        ('future',2,dict(data=packet(when=3))),('old',2,dict(data=packet(when=STAMP-3))),
        ('timestamp_minus',0,dict(data=packet(when=STAMP-2))),
        ('timestamp_plus',0,dict(data=packet(when=2))),
        ('other_sensor',1,dict(data=packet(kind=3))),
        ('reinstalled',1,dict(data=packet(instance=NAME-1))),
        ('flag',8,dict(data=packet(flags=1))),('fault',8,dict(data=packet(valid=0))),
        ('unobservable',0,dict(values=(0,0,0,0)))]:
        yield vector(name,flag,**args)
    for j in range(256):
        data=bytearray(packet())
        data[j//8]^=1<<(j%8)
        yield vector('damage_'+str(j),8,data=data)


def native(tests):
    lib,tool=build('observation',[TASK],c=True,shared=True)
    fn=ct.CDLL(str(lib)).entry
    fn.argtypes=[ct.c_void_p]*4
    fn.restype=None
    for _,name,wire,begin,end,out in tests:
        state=ct.create_string_buffer(begin,len(begin))
        result=ct.create_string_buffer(b'\xff'*len(out),len(out))
        fn(None,wire,state,result)
        check(state.raw==end and result.raw==out,name)
    return tool


def run(record=False):
    tests=list(frames())
    tool=native(tests)
    work,meta=e.costs(tests,TASK,[HEADER],prefix='observe')
    for line in work:line['path']='consume'
    files=e.cc.write('observations',[('costs',work,True)],record)
    receipt('observations',INPUTS,dict(native=tool,arms=meta,trials=len(tests)),record,files)
    for key,rows in e.cc.group(work,['cpu']):
        print(key,len(rows),*[max(item[k]for item in rows)for k in ('instructions','table','busy')])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
