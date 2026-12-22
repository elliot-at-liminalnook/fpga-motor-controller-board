"""Time whole 48-byte messages, update and verify timer pages on the same Arm emulators."""
import argparse
from pathlib import Path
import struct
import tempfile
import zlib
from unittest.mock import patch
from . import thumb,standing as s,coast_compare as cc
from .records import OUT,EVIDENCE,check,receipt

HEADERS=['reve/controller/'+i+'.h'for i in ('standing','stamp','rhythm','pace_table')]
TASK='reve/lab/endpoint.c'
INPUTS=[__file__,s.__file__,cc.__file__,*thumb.INPUTS,TASK,*HEADERS,
        EVIDENCE/'standing.json',EVIDENCE/'timer_table.json',EVIDENCE/'array.json']
LABELS=('check_apply','state','check','prepare_review')


def extended(op,core=thumb.decode):
    if op[0].split('.')[0] in ('umlal','umull','smull','smlal','smmul','smmla','smmulr'):
        return thumb.service.Cost(op[1],extra=2)
    return core(op)


def packets():
    p=s.Role(axis=12,profile=8,session=0x100abcdef987ee11,duration=2000)
    t=p.first
    local=0xfffffc00
    def state(k,valid,errors):
        return struct.pack('<QQIII4xQQQQIIII',p.session,t,p.axis,p.profile,p.duration,
            t+(k-1)*500,local+(k-1)*500,t+(valid-1)*1000,local+(valid-1)*1000,
            k,valid,errors,0)
    start=state(2,1,0)
    for name,evt,issue in [('healthy',s.exchange(p,2),0),
         ('old',s.exchange(p,2,raw=s.message(p,0)),s.REPLAY),
         ('late',s.exchange(p,2,delay=946),s.LATE),
         ('damaged',s.exchange(p,2,raw=bytes(48)),s.PACKET_ERR),
         ('payload',s.exchange(p,2,raw=s.message(p,2,d=1)),s.PACKET_ERR),
         ('other',s.exchange(p,2,raw=s.message(p,2,profile=3)),s.BIND)]:
        tick=evt.arrange()
        tick.local=local+1000
        out=struct.pack('<6I',1,int(not issue),issue,0,1 if issue else 2,1000 if issue else 2000)
        final=state(3,1 if issue else 2,int(bool(issue)))
        yield 0,name,bytes(tick),start,final,out
        yield 2,name,bytes(tick),start,start,struct.pack('<I',issue)
    tick=s.exchange(p,3).arrange();tick.local=local+1500
    yield 0,'empty',bytes(tick),state(3,2,0),state(4,2,0),struct.pack('<6I',1,0,s.GAP,0,2,1500)
    for index in range(4):
        q_mA=-17927
        app=index+2
        voltage=48010
        age=20 if index else 65535
        f=-123 if index else 0
        actual=t*1000-333
        body=struct.pack('<BBBBQIQiHHiIHH',0x32,p.axis,index+4,p.profile,p.session,7,
                 actual,q_mA,voltage,8191,f,app,age,1300)
        reply=body+struct.pack('<I',zlib.crc32(body))
        value=struct.pack('<QQIIiiHHHHBBB5x',p.session,actual,7,app,q_mA,f,
                                voltage,8191,age,1300,p.axis,p.profile,index+4)
        yield 1,str(index),value,start,start,reply
    for opt in range(-8,9):
        data=struct.pack('<QQ4I',p.session,28,7,1200,932000+opt*16,980000)
        a=struct.pack('<QQ4I',p.session,28,500000,452000,480000,0)
        b=struct.pack('<QQ4I',p.session,29,980000,932000+opt*16,480000+16*opt,0)
        table=[8000]*60
        for order,pos in enumerate([2,3,4,5,6,7,12,13,14,15,16,17]):
            if (6+(order+1)*abs(opt))//12>(6+order*abs(opt))//12:
                table[3*pos+1]+=16 if opt>0 else -16
        yield 3,str(opt),data,a,b,struct.pack('<Q61I',28,*table,0)


def image(frames,profile=b''):
    def fill(src,n):
        check(len(src)<=n,'overrun')
        return src.ljust(n,b'\x00')
    out=[thumb.HEADER.pack(0x414d3445,len(frames),4+len(profile),88,80,252)]
    for k,case,data,start,end,dest in frames:
        out.append(struct.pack('<I',k)+profile+fill(data,88)+fill(start,80)+
                   bytes(252)+fill(end,80)+fill(dest,252))
    return b''.join(out)


def costs(frames,task=TASK,headers=HEADERS,profile=b'',prefix='endpoint'):
    comparisons=[];tools={}
    with tempfile.TemporaryDirectory(dir=OUT) as wd:
        binary=Path(wd)/'state.dat'
        binary.write_bytes(image(frames,profile))
        for cpu in ('m4','m7'):
            with patch.object(thumb,'decode',extended):
                a,b=thumb.execute(binary,task,headers,save=prefix+'_'+cpu+'.asm',cpu=cpu)
            tools[cpu]=b
            for entry,spec in zip(a,frames,strict=True):
                comparisons.append(dict(cpu=cpu,path=LABELS[spec[0]%4],test=spec[1],**entry))
    return comparisons,tools


def run(record=False):
    rows,tools=costs(list(packets()))
    files=cc.write('endpoint',[('work',rows,False)],record)
    receipt('endpoint',INPUTS,tools,record,files)
    for name,cases in cc.group(rows,['cpu','path']):
        print(name,*[max(r[k]for r in cases)for k in ('optimistic','table','busy')])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
