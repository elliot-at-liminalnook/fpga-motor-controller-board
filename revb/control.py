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

def valid_time(t):
    return type(t) is int and 0<=t<1<<64

def valid_sample(x):
    return ((type(x) is float and isfinite(x)) or
            (type(x) is int and -(1<<63)<=x<1<<63))

def state_word(x):
    """Encode a signed micro-unit or reject a sample outside the current origin."""
    if not valid_sample(x):return None
    scaled=x*1e6
    if not isfinite(scaled):return None
    word=round(scaled)
    return word if -(1<<31)<=word<1<<31 else None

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
        if now>=self.deadline or state_word(pos) is None or state_word(vel) is None:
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
        if not isfinite(a):
            self.stop()
            return 0.
        lim=self.p['continuous']
        return min(lim,max(-lim,a))

class _Schedule:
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
        if type(asserted) is not bool:
            self.trip()
            return
        if asserted:
            self.trip()
            self.proof=True
        self.stop_active=asserted

    def clear(self,manual,healthy):
        if healthy is not True or type(manual) is not bool:
            self.trip()
            return
        if self.stop_active or not self.latched or not self.proof:return
        if not manual:self.clear_low=True
        elif self.clear_low:
            self.latched=False
            self.proof=False

    def arm(self,session,now,verified):
        if verified is not True or not valid_time(now) or now<self.now:
            self.trip()
            return False
        if (self.latched or self.session or type(session) is not int or not 0<session<65536
            or session in self.used):return False
        self.used.add(session)
        self.session=session
        self.seq=None
        self.now=now
        self.armed_at=now
        for axis in self.axes:
            axis.deadline=now+5000
            axis.enabled=True
            axis.faulted=False
            axis.applied=0
            axis.support=axis.p["policy"]=="support"
        return True

    def receive(self,b,now):
        if not valid_time(now) or now<self.now:
            self.trip()
            return False
        self.now=now
        if not isinstance(b,(bytes,bytearray)) or len(b)!=64 or crc32(b[:12]+b[16:])!=int.from_bytes(b[12:16],'little'):return False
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
        if (not valid_time(now) or now<self.now or healthy is not True
            or not isinstance(feedback,(tuple,list)) or len(feedback)!=2):
            self.trip()
            return [0.,0.]
        self.now=now
        result=[]
        for a,v in zip(self.axes,feedback,strict=True):
            if not isinstance(v,(tuple,list)) or len(v)!=2:
                a.stop()
                result.append(0.)
            else:result.append(a.tick(now,*v))
        return result

@dataclass(frozen=True)
class SupportSample:
    """Coherent external support observation and local release request."""
    stamp:int
    request:bool
    applied:bool
    released:bool
    torque_proven:bool

class Node(_Schedule):
    """Motion scheduler with mandatory transfer proof for each load-bearing axis."""
    def __init__(self,profiles,node=7):
        from support import Support
        super().__init__(profiles,node)
        if len(self.axes)!=2 or any(a.p['policy'] not in ('support','coast') for a in self.axes):
            raise ValueError('two commissioned axis policies required')
        self.guards=[Support() if a.support else None for a in self.axes]

    def trip(self):
        super().trip()
        for guard in self.guards:
            if guard:guard.reset()

    def receive(self,b,now):
        if not valid_time(now) or now<self.now:
            self.trip()
            return False
        # Never queue a movement from before the independent transfer.
        if isinstance(b,(bytes,bytearray)) and len(b)==64:
            for i,g in enumerate(self.guards):
                if g and b[3]&(1<<i) and (not g.opened or now-g.sample>=g.fresh_us):
                    self.now=now
                    return False
        return super().receive(b,now)

    def tick(self,now,feedback,healthy=True,*,support=(None,None)):
        if (not valid_time(now) or now<self.now or healthy is not True
            or not isinstance(support,(tuple,list)) or len(support)!=2):
            self.trip()
            return [0.,0.]
        for a,g,s in zip(self.axes,self.guards,support,strict=True):
            if g is None:continue
            if (not a.enabled or now>=a.deadline or not isinstance(s,SupportSample)
                or not valid_time(s.stamp) or s.stamp<self.armed_at):
                a.stop()
                g.reset()
                continue
            was_active=g.started is not None
            release,motion=g.update(s.request,a.enabled,healthy,s.torque_proven,
                                    s.applied,s.released,now_us=now,sample_us=s.stamp)
            if was_active and not release:
                a.stop()
                g.reset()
            elif not motion and (a.last or a.queue):
                a.stop()
                g.reset()
            a.support=not release
        result=super().tick(now,feedback,healthy)
        for a,g in zip(self.axes,self.guards,strict=True):
            if g and not a.enabled:
                g.reset()
                a.support=True
        return result
