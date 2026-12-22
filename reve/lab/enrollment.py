"""Bind E's first serial reference to C's approved installation and separate receipts."""
import argparse
from dataclasses import dataclass,replace
import ctypes as c
import hashlib
import struct
from revc import commission as old
from . import standing as s,learn,compile as tool,coast_compare as cc
from . import renewal as r
from .records import check,receipt,EVIDENCE,ROOT,digest

JOB='reve/lab/enrollment.cpp'
ARTIFACTS=['reve/controller/'+k for k in ('standing.h','cycle.h','rtl/renewal.sv','rtl/split.sv')]
INPUTS=[old.__file__,old.wire.__file__,s.__file__,tool.__file__,learn.__file__,learn.catalog.__file__,
       *ARTIFACTS,JOB,'reve/controller/enrollment.h','reve/reference/motors.psv',
       *['revc/network/'+k+'.hpp'for k in ('commission','route','message')],
       EVIDENCE/'split.json',r.__file__,__file__]
CLAIM=struct.Struct('<5Q3I')
WAYS={'BW':(2700,2700,1),'M83':(60000,30000,10),'D63':(30000,15000,8)}
START=0xa99ef0fe908b5471
GEN=553
REV=5
ALERT={1:'No complete review of the installed components. Check both records.',
       2:'This startup attempt is spent. Keep motion disabled.',
       4:'The motor station disagrees with its approved role. Check both labels.',
       8:'The last startup number differs. Recover the independent service record.',
       16:'The clock or start date is inconsistent. Re-establish time first.',
       32:'The calibration changed. Compare the accepted record before a new test.',
       64:'A required check is missing. Inspect the stop and support evidence.',
       128:'The startup number is stale or exhausted. Check both witnesses.',
       4096:'The recorded startup is incomplete. Preserve both copies.',
       8192:'The requested role differs from the reviewed installation.'}


def result(code):
    if not code:return 'Matched offline records only. No power permission.'
    if (code>>8)&15:
        return 'Check equipment, calibration and software identity. Keep the drive disabled.'
    for bit in (4096,8192,1,2,4,8,16,32,128,64):
        if bit&code:return ALERT[bit]
    raise ValueError(code)


@dataclass(frozen=True)
class Boot:
    approved:bytes
    expected:bytes
    one:bytes
    two:bytes
    installed:bytes
    software:bytes
    check:int
    records:bytes
    host:tuple
    observer:tuple
    current:tuple
    start:int
    clear:int

    def bytes(self):
        return (self.approved+self.expected+self.one+self.two+self.installed+self.software+
            struct.pack('<I',self.check)+self.records+CLAIM.pack(*self.host)+
            CLAIM.pack(*self.observer)+struct.pack('<4QI',*self.current,self.start,self.clear))


def identity(image):
    fields=old.BODY.unpack(image[:120])
    key=hashlib.sha256(image[:120]).digest()[:16]
    code=hashlib.sha256(b''.join((ROOT/k).read_bytes()for k in ARTIFACTS)).digest()[:16]
    return old.wire.Hello(image[5],image[6],fields[6],0xc40102,fields[11],key,code).encode()


def binding(motor,axis=5,sequence=START,version=GEN,first=s.HOME):
    wind=learn.winding(motor)
    peak,base,gear=WAYS[motor]
    profile=7+list(WAYS).index(motor)
    devices=tuple(0x100000000*i+axis for i in range(1,6))
    def slot(g):
        # Test identity binding. These values do not approve an operating profile.
        return old.seal(old.BODY.pack(b'CCAL',1,axis,profile,1,g,*devices,0x73,
             REV,wind.pairs,4882813 if motor=='BW'else 48828125,peak,base,round(wind.R*1.e6),
             round(wind.Ld*1.e9),round(wind.K*1.e6),gear*1000,3600 if g==GEN else 7700,
             0,-1,2,0x210))
    v=slot(version);hello=identity(v)
    claim=(devices[0],version,sequence-1,sequence,first,axis,profile,1)
    return Boot(v,hello,v,slot(version-1),v[16:68],hello,127,
         old.receipt(v,sequence-1)*2+old.receipt(v,sequence)*2,claim,claim,claim[:3],first-1000,1)


def edit(src,position,value):
    u=list(src);u[position]=value
    return tuple(u)


def attacks(name,t):
    # Test one cut after each byte in the two new 32-byte records.
    yield 'reference','valid',t
    yield 'mirrored','valid',replace(t,one=t.two,two=t.one)
    for pos in range(64):
        before=t.records[:64]
        tail=t.records[64:64+pos]+bytes([255])*(64-pos)
        yield 'interrupted','block',replace(t,records=before+tail)
    for pos in range(1024):yield 'record_bit','block',replace(t,records=old.flip(t.records,pos))
    for side in ('host','observer'):
        for pos in range(7):
            x=getattr(t,side)
            yield 'wrong_'+side,'block',replace(t,**{side:edit(x,pos,x[pos]+1)})
        yield 'invalid_'+side,'block',replace(t,**{side:edit(t.host,7,2)})
    for pos in range(3):
        yield 'local','block',replace(t,current=edit(t.current,pos,t.current[pos]+1))
    for pos in range(7):yield 'proof','block',replace(t,check=127^(1<<pos))
    for pos in range(52):yield 'equipment','block',replace(t,installed=old.flip(t.installed,pos*8))
    yield 'old_copy','block',replace(t,one=old.flip(t.one,815))
    yield 'start_early','block',replace(t,start=t.start+1)
    yield 'no_stop','block',replace(t,clear=0)
    changed=old.seal(old.flip(t.one[:120],800))
    yield 'conflict','block',replace(t,two=changed)
    yield 'old_image','block',replace(t,software=old.wire.wrap(old.flip(t.software[:-4],430)))
    late=binding(name,first=18446744073709549000)
    yield 'near_wrap','block',late
    yield 'stale_number','block',replace(binding(name,sequence=START-1),current=t.current)
    yield 'calibration','block',replace(binding(name,version=GEN-1),current=t.current)
    yield 'other_station','block',replace(binding(name,axis=14),current=t.current)
    yield 'resubmission','block',replace(t,current=edit(t.current,2,START))
    yield 'all_rolled_back','exposed',binding(name,sequence=START-1)
    yield 'all_changed','exposed',binding(name,axis=14)
    yield 'all_old_cal','exposed',binding(name,version=GEN-1)
    yield 'wrong_label','exposed',t


def checker():
    lib,info=tool.build('enrollment',[JOB],shared=True)
    fn=c.CDLL(str(lib)).check_enrollment
    fn.argtypes=[c.c_char_p,c.c_uint,c.c_void_p,c.c_uint]
    fn.restype=c.c_uint
    def check_once(t):
        data=t.bytes()
        dest=c.create_string_buffer(48)
        code=fn(data,len(data),dest,48)
        check(code!=0xffffffff and not any(dest.raw[24:]),'first image reused')
        check(bool(code)==(not any(dest.raw[:24])),'failed reference must be empty')
        return code,dest.raw[:24]
    return check_once,info


def run(record=False):
    call,info=checker()
    rows=[]
    for name in WAYS:
        t=binding(name)
        for k,(trial,expected,v) in enumerate(attacks(name,t)):
            code,entry=call(v)
            check(bool(code)==(expected=='block'),(trial,k,code))
            if not code:
                drive,gen,prev,session,start,axis,profile,_=v.host
                check(entry==s.message(s.Role(axis=axis,first=start,profile=profile,
                        session=session,duration=2000),0)[:24],'serial identity')
            if trial in ('reference','all_rolled_back')and name=='BW':
                other=r.spec(r.Case('valid' if trial=='reference'else 'boot_reset'))[0]
                check(other[:24]==entry,'hardware reference')
            rows.append(dict(motor=name,index=k,test=trial,truth=expected,error=code,message=result(code),
                image=entry.hex()if not code else '',case=hashlib.sha256(v.bytes()).hexdigest()))
    files=cc.write('enrollment',[('boot',rows,True)],record)
    receipt('enrollment',INPUTS,dict(compiler=info,materials={k:digest(ROOT/k)for k in ARTIFACTS},
           summary={k:sum(v['truth']==k for v in rows)for k in ('block','valid','exposed')}),
            record,files)
    print(len(rows),'cold attempts')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
