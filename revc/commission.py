"""Compare two calibration rollback policies at the executable command boundary."""
import argparse
import dataclasses as dc
import struct
import subprocess as sp
from collections import Counter
from hashlib import sha256
from zlib import crc32
from . import messages as wire,stage
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import save,tab
from .native import compile_native

BODY=struct.Struct('<4sBBBB7Q9I4iI')
STATE=struct.Struct('<IIQQQ')
OLD=407
NEXT=408
COLD=2147483647
BOOT=0x80000000abcdef12
EMPTY=b'\xff'*128
CASES=('P','arm','H6','H7')
CAUSES=('ok','approval','missing','conflict','uncommitted','installed','hello','proof')


def seal(data):
    need(len(data)==120,'Calibration body')
    return data+struct.pack('<II',crc32(data),0xc1170b1e)


def sample(path,rev):
    motor='H' if path.startswith('H') else path
    p=stage.PROF[motor]
    axis=CASES.index(path)+1
    return seal(BODY.pack(b'CCAL',1,axis,p['id'],axis,rev,
               *(0x100000000*i+axis for i in range(1,6)),0x73,3,7,
               round(p['span']*1e9/1638.4),round(p['peak']*1e3),round(p['continuous']*1e3),
               round(p['R']*1e6),round(p['L']*1e9),round(p['kt']*1e6),round(p['gear']*1e3),
               -200000 if rev==OLD else 35000,128,-128,20,0x210))


def hello(s,epoch=BOOT):
    body=BODY.unpack(s[:120])
    return wire.Hello(s[5],s[6],body[6],epoch,body[11],sha256(s[:120]).digest()[:16],
                      sha256((HERE/'network/route.hpp').read_bytes()).digest()[:16]).encode()


def motion(s,n,epoch=COLD+1):
    return wire.Packet(1,s[5],1,s[6],epoch,n,(3+n)*1000,(0,0,(n-1)*20000,0,0)).encode()


def receipt(s,session):
    serial=s[16:24]+s[8:16]+struct.pack('<Q',session)
    return serial+struct.pack('<II',crc32(serial),0xc1170b1e)


@dc.dataclass(frozen=True)
class Attempt:
    new:bytes
    old:bytes
    approved:bytes
    installed:bytes
    expected:bytes
    broadcast:bytes
    proof:int=127
    event:int=0
    high:int=COLD
    reservation:int=COLD+1
    session:int=COLD+1
    request:int=COLD+1
    witness:bytes=b''

    @classmethod
    def trial(cls,path):
        v=sample(path,NEXT)
        h=hello(v)
        return cls(v,sample(path,OLD),v,v[16:68],h,h)

    def packet(self):
        data=(self.approved+self.expected+self.new+self.old+self.installed+self.broadcast+
              STATE.pack(self.proof,self.event,self.high,self.reservation,self.session)+
              motion(self.approved,1,self.request)+
              motion(self.approved,2,self.request))
        data+=self.witness or (receipt(self.approved,self.high)*2+receipt(self.approved,self.reservation)*2)
        need(len(data)==820,'Record size')
        return data


def flip(s,bit):
    i=bit//8
    return s[:i]+bytes([s[i]^(1<<(bit%8))])+s[i+1:]


def trials(path):
    t=Attempt.trial(path)
    a,b=t.new,t.old
    for side in ('new','old'):
        # Either physical slot can hold the active profile.
        other='old' if side=='new' else 'new'
        for i in range(1024):
            yield 'current_bit','block',dc.replace(t,**{side:flip(a,i),other:b})
            yield 'older_bit','run',dc.replace(t,**{side:a,other:flip(b,i)})
        for i in range(129):
            partial=a[:i]+EMPTY[i:]
            pair={side:partial,other:b}
            yield 'before_activation','run' if i<128 else 'block',dc.replace(
                t,approved=b,broadcast=hello(b),expected=hello(b),**pair)
            yield 'after_activation','block' if i<128 else 'run',dc.replace(t,**pair)
            yield 'interrupted_erase','run',dc.replace(t,**{side:a,other:EMPTY[:i]+b[i:]})
    for i in range(512):
        yield 'hello_bit','block',dc.replace(t,broadcast=flip(t.broadcast,i))
    for i in range(52):
        yield 'physical_tag','block',dc.replace(t,installed=flip(t.installed,i*8))
    for i in range(60):
        h=flip(t.broadcast[:60],i*8)
        yield 'valid_wrong_hello','block',dc.replace(t,broadcast=wire.wrap(h))
    for i in range(120):
        j=seal(flip(a[:120],i*8))
        yield 'resealed_record','block',dc.replace(t,new=j)
    for bit in range(7):
        yield 'proof_missing','block',dc.replace(t,proof=127^(1<<bit))
    for pos,n in ((4,2),(7,0),(8,0),(16,0),(24,0),(56,0),(64,0),(68,129),(72,0),
                  (76,0),(80,0x7fffffff),(84,0),(88,0),(92,0),(96,0),(100,3141594),
                  (104,0x80000000),(108,-1025),(112,1025),(116,0x201)):
        v=bytearray(a[:120])
        size=1 if pos<8 else 8 if pos<64 else 4
        v[pos:pos+size]=(n%(1<<(8*size))).to_bytes(size,'little')
        row=seal(v)
        # Even an approval with the same bad data must respect decoder bounds.
        yield 'beyond_decoder','block',dc.replace(t,approved=row,new=row)
    yield 'perfect','run',t
    yield 'empty','block',dc.replace(t,new=EMPTY,old=EMPTY)
    yield 'same_generation','block',dc.replace(t,old=seal(flip(a[:120],8*100)))
    yield 'boot_replay','block',dc.replace(t,broadcast=hello(a,BOOT-1))
    yield 'torn_session','block',dc.replace(t,reservation=COLD)
    yield 'another_reservation','block',dc.replace(t,reservation=COLD+2)
    yield 'lost_power_after_reserve','block',dc.replace(t,high=COLD+1)
    yield 'subsequent_reserve','run',dc.replace(t,high=COLD+1,reservation=COLD+2,session=COLD+2,request=COLD+2)
    yield 'old_command','block',dc.replace(t,request=COLD)
    yield 'authorization_held','block',dc.replace(t,event=5)
    yield 'no_restart','block',dc.replace(t,event=6)
    for kind,ev in [('detached',1),('hello_changed',2),('proof_lost',3),('lost_banks',4),('stop',7)]:
        yield kind,'stop',dc.replace(t,event=ev)
    previous=receipt(a,COLD)
    current=receipt(a,COLD+1)
    image=previous*2+current*2
    for i in range(1024):
        yield 'receipt_bit','block',dc.replace(t,witness=flip(image,i))
    for i in range(33):
        portion=current[:i]+EMPTY[:32-i]
        yield 'first_issue_cut','block',dc.replace(t,witness=previous*2+portion+previous)
        yield 'other_issue_cut','block' if i<32 else 'run',dc.replace(t,witness=previous*2+current+portion)
    yield 'reused_issue','block',dc.replace(t,witness=current*4)
    yield 'wrong_device','block',dc.replace(t,witness=receipt(sample('arm' if path=='P' else 'P',NEXT),COLD)*2+
                                          current*2)
    yield 'common_invalid_crc','block',dc.replace(t,witness=previous*2+flip(current,198)*2)
    # The visible profile and clock rewind together. A surviving independent
    # receipt can reject these. Once all references rewind, the queue cannot know.
    rewind=dc.replace(t,approved=b,expected=hello(b),broadcast=hello(b),
                      new=EMPTY,high=COLD-1,reservation=COLD,session=COLD,request=COLD)
    yield 'rolled_back_host','block',dc.replace(rewind,witness=image)
    yield 'rolled_back_generation','block',dc.replace(t,witness=receipt(b,COLD)*2+receipt(b,COLD+1)*2)
    yield 'rolled_back_high','block',dc.replace(t,witness=receipt(a,COLD+1)*2+current*2)
    yield 'all_references_rolled_back','escape',rewind

def verify(record=False):
    files=[HERE/p for p in ('network/commission.hpp','network/message.hpp','network/route.hpp')]
    binary,info=compile_native('commission',HERE/'test/commission.cpp',files)
    info['recipes']={k:digest(HERE/k) for k in ('commission.py','messages.py','stage.py')}
    info['parameters']=digest(stage.PROFILES)
    info['runs']=[]
    rows=[]
    for path in CASES:
        jobs=list(trials(path))
        data=b''.join(t.packet() for _,_,t in jobs)
        raw=sp.run([binary],input=data,stdout=sp.PIPE,check=True,timeout=60).stdout
        info['runs'].append(dict(path=path,inputs=data_hash(data),result=data_hash(raw)))
        scores={}
        for i,((case,want,t),line) in enumerate(zip(jobs,raw.splitlines(),strict=True)):
            status,fallback,admit,enabled,load,after,start,ghost,confirmed,unguarded,highest=map(int,line.split())
            need(not ghost,'Nonzero reference while inhibited')
            if want=='block':
                need(not (admit or enabled or load or after or start) and highest in (t.high,t.session),
                     f'Unintended motion {path} {case} {i} {line!r}')
            else:
                need(not status and admit==2 and start==4000 and highest==t.session,
                     f'Incorrect restart {case} {i} {line!r}')
                if want=='stop':
                    need((enabled,load,after)==(10,9,0),'Late inhibition')
                else:
                    need((enabled,load,after)==(43,42,33),'Missing load')
            scores.setdefault((case,want),Counter()).update(
                {'trials':1,'naive_wrong_record':fallback,'nonzero':int(load>0),'active_after':int(after>0),
                 'session_updates':int(highest!=t.high),'receipt_blocked':int(unguarded and not confirmed),CAUSES[status]:1})
        for (case,want),score in scores.items():
            rows.append(dict(path=path,condition=case,expected=want,
                             **{k:score[k] for k in ('trials','naive_wrong_record','nonzero','active_after',
                                                       'session_updates','receipt_blocked',*CAUSES)}))
    summary=Counter()
    for r in rows:summary[r['expected']]+=r['trials']
    info.update(summary=summary,table=data_hash(tab(rows).encode()))
    need(sum(r['naive_wrong_record'] for r in rows if r['condition']=='current_bit')==8192,
         'Lost rollback controls')
    need(sum(r['receipt_blocked'] for r in rows if r['condition']=='rolled_back_host')==4,
         'Lost independent receipt check')
    need(summary['escape']==4 and summary['stop']==20,'Shared trust and dynamic tests')
    save(EVIDENCE/'commission.csv',tab(rows),record)
    save(EVIDENCE/'commission.json',canonical(info),record)
    print(sum(summary.values()),'boot trials',dict(summary))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
