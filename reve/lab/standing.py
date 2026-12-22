"""Time-bounded local programs. Send actual bytes and independently compute every vote."""
import ctypes as ct
import argparse
import struct
import zlib
from dataclasses import dataclass,replace
import numpy as np

from .compile import build
from .records import EVIDENCE,check,receipt,OUT
from . import cohort,coast_compare as cc

SOURCE='reve/lab/standing.c'
HEADER='reve/controller/standing.h'
INPUTS=[SOURCE,HEADER,'docs/rev-e/STANDING-TEST.md',__file__,cohort.__file__,cohort.PATH,
        'revc/messages.py','revc/network/route.hpp',cc.__file__]
U32,U64=ct.c_uint32,ct.c_uint64
PACKET=struct.Struct('<BBBBQIQqiiHHI')
STATUS=['available','accepted','error','reason','epoch','remaining']
BIND,SOURCE_LOST,CLOCK,END,FIRST,PACKET_ERR,LATE,REPLAY,GAP,LAST=(1<<n for n in range(10))
MAX=(1<<64)-1
HOME=((1<<32)-10000)//1000*1000


class Fix(ct.Structure):
    _fields_=[('session',U64),('first',U64),('axis',U32),('profile',U32),('duration',U32)]


class Tick(ct.Structure):
    _fields_=[('time',U64),('local',U64),('qualified',U32),('received',U32),
              ('status',U32),('length',U32),('finished',U64),('data',ct.c_ubyte*48)]


class Vote(ct.Structure):
    _fields_=[(key,U32) for key in STATUS]


@dataclass(frozen=True)
class Role:
    session:int=0x100000003
    first:int=HOME
    axis:int=29
    profile:int=7
    duration:int=12000
    def code(self):return Fix(**vars(self))


@dataclass(frozen=True)
class Event:
    time:int
    local:int
    raw:bytes=b''
    delay:int=434
    qualified:int=1
    received:int=1
    status:int=0
    length:int=48
    def arrange(self):
        stamp=self.time+self.delay-1000
        return Tick(self.time,self.local,self.qualified,self.received if self.raw else 0,
                    self.status,self.length,stamp,(ct.c_ubyte*48).from_buffer_copy(self.raw or bytes(48)))


def message(role,k,**override):
    data=dict(version=49,axis=role.axis,mode=5,profile=role.profile,token=role.session,
             seq=1+k//2,when=role.first+k*500,x=0,speed=0,effort=0,p=0,d=0,crc=0)
    check(override.keys()<=data.keys(),'packet fields')
    data.update(override)
    body=PACKET.pack(*data.values())[:-4]
    return body+zlib.crc32(body).to_bytes(4,'little')


def exchange(role,k,**changes):
    raw=b'' if k%2 else message(role,k)
    return replace(Event(role.first+500*k,0xfffffb00+500*k,raw),**changes)


def library():
    return build('standing',[SOURCE],c=True,shared=True)


def connect(path=None):
    fn=ct.CDLL(str(path or OUT/'bin/standing.so')).standing
    fn.argtypes=[ct.POINTER(Fix),U64,U32,ct.POINTER(Tick),ct.POINTER(Vote),U32,U32]
    fn.restype=U32
    return fn


def oracle(role,events,mark=0,startup=1):
    """Compute absolute expiry with Python integers. No checksum or clock code in common."""
    valid=role.axis in range(1,255) and role.profile in range(1,255) and role.session>mark
    good=startup==1 and role.duration in (2000,12000,32000)
    good&=role.first%1000==0 and 1000<=role.first<=MAX-32000
    result=[]
    epoch=0
    cutoff=own=prev_local=prior=0
    refused=0
    reason=0 if valid and good else BIND
    for k,t in enumerate(events):
        if not reason:
            if t.qualified!=1:reason|=SOURCE_LOST
            if max(t.time,t.local)>MAX-32000:reason|=LAST
            if k==0:
                if t.time!=role.first:reason|=CLOCK
            else:
                if t.time!=prior+500 or abs(t.local-prev_local-500)>1:reason|=CLOCK
                if (t.time>=cutoff or t.local>=own or t.time<cutoff-role.duration or
                       t.local<own-role.duration):reason|=END
        if reason:
            result.append((0,0,0,reason,0,0))
            continue
        prior,prev_local=t.time,t.local
        if not t.raw or not t.received:problem=GAP
        elif t.received!=1 or t.status or t.length!=48:problem=PACKET_ERR
        elif k%2 or not 0<=t.delay<=945:problem=LATE
        elif zlib.crc32(t.raw)!=0x2144df1c:problem=PACKET_ERR
        else:
            header,identity,fields=t.raw[:12],t.raw[12:24],t.raw[24:44]
            if header!=bytes([49,role.axis,5,role.profile])+role.session.to_bytes(8,'little'):problem=BIND
            elif identity!=struct.pack('<IQ',1+k//2,prior):problem=REPLAY
            elif any(fields):problem=PACKET_ERR
            else:problem=0
        if not problem:
            epoch=1+k//2
            cutoff=t.time+role.duration
            own=t.local+role.duration
        elif t.received and t.raw:refused+=1
        left=min(cutoff-prior,own-prev_local) if epoch else 0
        if epoch==0:reason=FIRST
        elif left<500:reason=END
        result.append((int(not reason),int(not problem),problem,reason,epoch,left))
    return refused,np.asarray(result,dtype=np.uint32)


def prepare(events):
    return (Tick*len(events))(*(v.arrange() for v in events))


def verify(fn,role,events,mark=0,startup=1):
    expected,limits=oracle(role,events,mark,startup)
    entries=prepare(events)
    output=(Vote*len(entries))()
    size=sum(map(ct.sizeof,(Tick,Fix,Vote)))
    rejected=fn(ct.byref(role.code()),mark,startup,entries,output,len(entries),size)
    got=np.frombuffer(output,dtype=np.uint32).reshape(-1,len(STATUS))
    if not np.array_equal(limits,got):
        row=np.where(np.any(limits!=got,axis=1))[0][0]
        raise ValueError(('authority mismatch',role,row,events[row],limits[row],got[row]))
    check(rejected==expected,'rejection count')
    return got


def scenarios():
    base=Role()
    msg=message(base,2)
    for bit in range(384):
        raw=bytearray(msg)
        raw[bit//8]^=1<<(bit%8)
        yield 'bit',bit,base,{2:dict(raw=bytes(raw))},{}
    for key,value in [('version',0x21),('mode',4),('axis',30),('profile',255),
            ('token',base.session-1),('seq',0),('seq',3),('when',base.first),
            ('x',1),('speed',-2**31),('effort',1),('p',1),('d',65535)]:
        yield 'field_'+key,value,base,{2:dict(raw=message(base,2,**{key:value}))},{}
    for key,values in dict(delay=[-1,0,1,120,943,944,945,946,950,1000],
            received=[0,2],length=[0,44,47,49,64],status=[1,2,4,8]).items():
        for value in values:
            yield key,value,base,{2:{key:value}},{}
    for key,values in dict(axis=[0,255],profile=[0,255],session=[0],
           duration=[0,1999,2001,11999,32001],first=[100,HOME+1,MAX-615]).items():
        for value in values:
            yield 'installation_'+key,value,replace(base,**{key:value}),{},{}
    for n,settings in enumerate([dict(mark=base.session),dict(mark=base.session+1),dict(startup=0)]):
        yield 'startup',n,base,{},settings
    for t in [0,1,4,6]:
        for key in ['local','time']:
            for change in (-1000,-500,-4,-1,1,2,500):
                yield 'clock_'+key+str(t),change,base,{t:{key:getattr(exchange(base,t),key)+change}},{}
        yield 'stop',t,base,{t:dict(qualified=0)},{}
    yield 'old_odd',1,base,{1:dict(raw=message(base,0))},{}
    yield 'never',0,base,{0:dict(raw=b'')},{}
    for us in (2000,12000,32000):
        role=replace(base,duration=us)
        for length in range(0,us//1000+2):
            hole={t:dict(raw=b'') for t in range(2,2+length*2,2)}
            yield 'gap_'+str(us),length,role,hole,{}
            for sign in (-1,1):
                drifting={k:dict(**hole.get(k,{}),local=0xfffffb00+(500+sign)*k) for k in range(80)}
                yield f'drift_{us}_{sign}',length,role,drifting,{}


def run(record=False):
    path,info=library()
    fn=connect(path)
    rows=[]
    for name,val,g,settings,kw in scenarios():
        # Invalid 64-bit schedules are rejected on installation. Use no
        # packet beyond their representable interval.
        n=1 if g.first>MAX-40000 else 80
        events=[exchange(g,k,**settings.get(k,{})) for k in range(n)]
        z=verify(fn,g,events,**kw)
        refused=np.flatnonzero(z[:,3])
        first=int(refused[0]) if len(refused) else -1
        check(first<0 or not z[first:,0].any(),'unauthorized restart')
        rows.append(dict(test=name,value=val,n=len(events),first_loss=first,
            reason=int(z[first,3]) if first>=0 else 0,second_accept=int(z[2,1]) if n>2 else -1,
            second_error=int(z[2,2]) if n>2 else -1,renewals=int(z[:,1].sum()),
            offered=int(z[:,0].sum())))
    check(all(x['second_error']==PACKET_ERR for x in rows if x['test']=='bit'),'damaged command')
    output=cc.write('standing',[('votes',rows,False)],record)
    receipt('standing',INPUTS,dict(compilation=info,decisions=sum(x['n'] for x in rows),
            cases=len(rows),packet=PACKET.size),record,output)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true')
    run(**vars(args.parse_args()))
