"""Offline reference controller. No device I/O. Times are absolute microseconds internally."""
from collections import deque
from copy import deepcopy
from dataclasses import dataclass
import json
from math import isfinite
import struct
from zlib import crc32
from cases import kt

HEADER=struct.Struct('<BBBBHHI')
SLOT=struct.Struct('<iiiIIHH')
STATE=struct.Struct('<iiiiHHI')

def delta(a,b,n=32):
    h=1<<(n-1)
    return (a-b+h)%(2*h)-h

def packet(kind,node,seq,session,when,slots):
    fmt={1:SLOT,2:STATE}[kind]
    mask=sum(1<<i for i,x in enumerate(slots) if x is not None)
    if len(slots)!=2 or not 1<=node<=254 or not session or not mask:
        raise ValueError("header")
    h=HEADER.pack(1,kind,node,mask,seq,session,when&0xffffffff)
    body=b''.join(fmt.pack(*x) if x is not None else bytes(24) for x in slots)
    return h+crc32(h+body).to_bytes(4,'little')+body

def digest(record):
    return crc32(json.dumps(record,sort_keys=True,allow_nan=False,separators=(',',':')).encode())

class Store:
    """Two-slot model. Commit marker written last. Trusted provisioning only."""
    def __init__(self,identity):
        self.identity=deepcopy(identity)
        self.pages=[None,None]

    def read(self):
        good=[]
        for page in self.pages:
            if not isinstance(page,(list,tuple)) or len(page)!=3:continue
            data,checksum,committed=page
            if committed is not True or type(data) is not dict:continue
            try:
                if (type(checksum) is int and digest(data)==checksum
                    and data['identity']==self.identity and type(data['schema']) is int
                    and data['schema']==1 and type(data['version']) is int and data['version']>0
                    and type(data['offset']) in (float,int) and type(data['gain']) in (float,int)
                    and abs(data['offset'])<=.02 and .98<=data['gain']<=1.02):
                    good.append(data)
            except (KeyError,TypeError,ValueError,OverflowError):
                continue
        return deepcopy(max(good,key=lambda d:d['version'],default=None))

    def save(self,offset,gain,cut=False):
        prev=self.read()
        ver=1 if not prev else prev['version']+1
        if type(offset) not in (float,int) or type(gain) not in (float,int) or not abs(offset)<=.02 or not .98<=gain<=1.02: raise ValueError('trim')
        data=dict(identity=deepcopy(self.identity),version=ver,schema=1,offset=offset,gain=gain)
        self.pages[ver%2]=[data,digest(data),not cut]

@dataclass(frozen=True)
class Knot:
    time:int
    seq:int
    values:tuple
    expires:int

class Axis:
    def __init__(self,p):
        self.p=p
        self.queue=deque()
        self.last=None
        self.enabled=False
        self.faulted=False
        self.support=p['policy']=='support'
        self.deadline=0
        self.applied=0

    def validate(self,slot,now,when):
        pos,vel,torque,k,d,profile,lease=slot
        prev=self.queue[-1] if self.queue else self.last
        if prev:
            elapsed=when-prev.time
            # Between knots limit slope and slew. A first setpoint is a bounded
            # impedance equilibrium, not a position trajectory from rest.
            if (elapsed<=0 or abs(pos-prev.values[0])>self.p['speed']*elapsed or
                    abs(vel-prev.values[1])>self.p['accel']*elapsed):return False
        return (profile==self.p['id'] and abs(pos)<=6_300_000 and abs(vel)<=self.p['speed']*1e6
                and abs(torque)<=kt(self.p)*self.p['continuous']*1e6 and k<=20_000_000
                and d<=2_000_000 and 0<lease<=50 and when<now+100*lease
                and len(self.queue)<8 and (not self.queue or self.queue[-1].time<when))

    def stop(self):
        self.faulted=True
        self.queue.clear()
        self.enabled=False
        self.last=None
        self.support=self.p['policy']=='support'

    def tick(self,now,pos,vel):
        if not self.enabled: return 0.
        if now>=self.deadline or not (isfinite(pos) and isfinite(vel)):
            self.stop()
            return 0.
        if self.queue and self.queue[0].time<now:
            self.stop()
            return 0.
        if self.queue and self.queue[0].time==now:
            self.last=self.queue.popleft()
            self.applied=self.last.seq
        if not self.last: return 0.
        cmd=self.last.values
        if self.queue:
            upcoming=self.queue[0]
            f=(now-self.last.time)/(upcoming.time-self.last.time)
            cmd=[a+f*(b-a) for a,b in zip(cmd,upcoming.values)]
        x,v,t,k,d=cmd[:5]
        a=(t+k*(x*1e-6-pos)+d*(v*1e-6-vel))*1e-6/kt(self.p)
        lim=self.p['continuous']
        return min(lim,max(-lim,a))

class Node:
    def __init__(self,profiles,node=7):
        self.axes=[Axis(p) for p in profiles]
        self.node=node
        self.used=set()
        self.proof=False
        self.stop_active=True
        self.clear_low=False
        self.latched=True
        self.session=0
        self.now=-1

    def trip(self):
        self.proof=False
        self.stop_active=True
        self.clear_low=False
        self.latched=True
        self.session=0
        for axis in self.axes: axis.stop()

    def stop_test(self,asserted):
        if asserted:
            self.trip()
            self.proof=True
        self.stop_active=asserted

    def clear(self,manual,healthy):
        if not healthy:
            self.trip()
            return
        if self.stop_active or not self.latched or not self.proof:return
        if not manual:self.clear_low=True
        elif self.clear_low:
            self.latched=False
            self.proof=False

    def arm(self,session,now,verified):
        if not verified:
            self.trip()
            return False
        if (self.latched or self.session or not 0<session<65536
            or session in self.used or now<self.now):return False
        self.used.add(session)
        self.session=session
        self.seq=None
        self.now=now
        for axis in self.axes:
            axis.deadline=now+5000
            axis.enabled=True
            axis.faulted=False
            axis.applied=0
            axis.support=axis.p["policy"]=="support"
        return True

    def receive(self,b,now):
        if now<self.now:
            self.trip()
            return False
        self.now=now
        if len(b)!=64 or crc32(b[:12]+b[16:])!=int.from_bytes(b[12:16],'little'):return False
        version,kind,node,mask,seq,session,t=HEADER.unpack_from(b)
        when=now+delta(t,now)
        if ((version,kind,node)!=(1,1,self.node) or not 0<mask<4 or not self.session
            or session!=self.session or when%500 or not now<when<=now+100000
            or (self.seq is not None and delta(seq,self.seq,16)<=0)):return False
        pending=[]
        for i,a in enumerate(self.axes):
            slot=SLOT.unpack_from(b,16+24*i)
            if not mask&(1<<i):
                if any(slot):return False
                continue
            if not a.enabled or now>=a.deadline or not a.validate(slot,now,when): return False
            pending.append((a,Knot(when,seq,slot,now+100*slot[-1])))
        for a,knot in pending:
            a.queue.append(knot)
            a.deadline=knot.expires
        self.seq=seq
        return True

    def tick(self,now,feedback,healthy=True):
        if now<self.now or not healthy or len(feedback)!=2:
            self.trip()
            return [0.,0.]
        self.now=now
        return [a.tick(now,*v) for a,v in zip(self.axes,feedback)]
