"""Offline reference controller. No device I/O. Times are absolute microseconds internally."""
from collections import deque
from copy import deepcopy
from dataclasses import dataclass
import json
from math import isfinite
from types import MappingProxyType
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
    if (not valid_time(when) or type(kind) is not int or kind not in (1,2)
        or type(node) is not int or not 1<=node<=254
        or type(seq) is not int or not 0<=seq<65536
        or type(session) is not int or not 0<session<65536
        or type(slots) not in (list,tuple) or len(slots)!=2):
        raise ValueError('header')
    slots=tuple(slots)
    fmt={1:SLOT,2:STATE}[kind]
    mask=sum(1<<i for i,x in enumerate(slots) if x is not None)
    if len(slots)!=2 or not mask:
        raise ValueError("header")
    h=HEADER.pack(1,kind,node,mask,seq,session,when&0xffffffff)
    body=b''.join(fmt.pack(*x) if x is not None else bytes(24) for x in slots)
    return h+crc32(h+body).to_bytes(4,'little')+body

def canonical(record):
    return json.dumps(record,sort_keys=True,allow_nan=False,separators=(',',':')).encode()

def digest(record):
    return crc32(canonical(record))

class Store:
    """Two-slot model. Commit marker written last. Trusted provisioning only."""
    def __init__(self,identity):
        self._identity=canonical(identity)
        self.pages=[None,None]

    @property
    def identity(self):
        return json.loads(self._identity)

    def _current(self):
        good=[]
        for index,page in enumerate(self.pages):
            if not isinstance(page,(list,tuple)) or len(page)!=3:continue
            data,checksum,committed=page
            if committed is not True or type(data) is not dict:continue
            try:
                if (type(checksum) is int and digest(data)==checksum
                    and canonical(data['identity'])==self._identity and type(data['schema']) is int
                    and data['schema']==1 and type(data['version']) is int and data['version']>0
                    and type(data['offset']) in (float,int) and type(data['gain']) in (float,int)
                    and abs(data['offset'])<=.02 and .98<=data['gain']<=1.02):
                    good.append((index,data))
            except (KeyError,TypeError,ValueError,OverflowError,RecursionError):
                continue
        if len(good)==2:
            a,b=good[0][1],good[1][1]
            if a['version']==b['version'] and canonical(a)!=canonical(b):
                raise ValueError('conflicting calibration generation')
        return max(good,key=lambda pair:pair[1]['version'],default=(0,None))

    def read(self):
        try:return deepcopy(self._current()[1])
        except ValueError:return None

    def save(self,offset,gain,cut=False):
        if type(cut) is not bool:raise ValueError('commit status')
        active,prev=self._current()
        ver=1 if not prev else prev['version']+1
        if type(offset) not in (float,int) or type(gain) not in (float,int) or not abs(offset)<=.02 or not .98<=gain<=1.02: raise ValueError('trim')
        data=dict(identity=deepcopy(self.identity),version=ver,schema=1,offset=offset,gain=gain)
        # Preserve the actual working copy even if recovery swapped the slots.
        self.pages[1-active]=[data,digest(data),not cut]

@dataclass(frozen=True)
class Knot:
    time:int
    seq:int
    values:tuple
    expires:int
    received:int

class Axis:
    def __init__(self,p):
        # Commission once. Caller-owned configuration may be reused by the
        # host for editing, but cannot change queued motion or fault policy.
        fields=('kt','gear','eff','speed','accel','continuous','peak','span')
        if (type(p) is not dict or type(p.get('id')) is not int or not 0<p['id']<65536
            or type(p.get('policy')) is not str or p['policy'] not in ('coast','support')
            or any(not valid_sample(p.get(k)) or p[k]<=0 for k in fields)
            or not p['continuous']<=p['peak']<=p['span'] or p['eff']>1
            or not kt(p)>0 or not isfinite(kt(p)*p['continuous']*1e6)
            or not p['continuous']<=65535/500 or round(p['continuous']*500)==0):
            raise ValueError('unusable axis profile')
        self.p=MappingProxyType(p.copy())
        self.queue=deque()
        self.last=None
        self.enabled=False
        self.faulted=False
        self.support=self.p['policy']=='support'
        self.deadline=0
        self.applied=0

    def validate(self,slot,now,when):
        pos,vel,torque,k,d,profile,lease=slot
        prev=self.queue[-1] if self.queue else self.last
        if prev:
            # A late packet cannot spend time already spent holding the
            # previous target. Use the same origin for interpolation below.
            elapsed=when-max(prev.time,now)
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
            start=max(self.last.time,upcoming.received)
            f=(now-start)/(upcoming.time-start)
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
        if type(node) is not int or not 1<=node<=254:raise ValueError('node identity')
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

    def poll(self,now):
        """Consume local clock time on every event, even a rejected packet.
        An independent timer must also call this at the actual deadlines.
        """
        if not valid_time(now) or now<self.now:
            self.trip()
            return False
        self.now=now
        for a in self.axes:
            if a.enabled and (now>=a.deadline or (a.queue and now>a.queue[0].time)):
                a.stop()
        return True

    def motion_allowed(self,i):
        return self.axes[i].enabled

    def arm(self,session,now,verified):
        if not self.poll(now) or verified is not True or not valid_time(now+5000):
            self.trip()
            return False
        if (self.latched or self.session or type(session) is not int or not 0<session<65536
            or session in self.used):return False
        self.used.add(session)
        self.session=session
        self.seq=None
        self.armed_at=now
        for axis in self.axes:
            axis.deadline=now+5000
            axis.enabled=True
            axis.faulted=False
            axis.applied=0
            axis.support=axis.p["policy"]=="support"
        return True

    def receive(self,b,now):
        if not self.poll(now):return False
        # Own the bytes from CRC through the final slot read.
        if type(b) not in (bytes,bytearray) or len(b)!=64:return False
        b=bytes(b)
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
            if (not self.motion_allowed(i) or not valid_time(now+100*slot[-1])
                or not a.validate(slot,now,when)):return False
            pending.append((a,Knot(when,seq,slot,now+100*slot[-1],now)))
        for a,knot in pending:
            a.queue.append(knot)
            a.deadline=knot.expires
        self.seq=seq
        return True

    def tick(self,now,feedback,healthy=True):
        if (not self.poll(now) or healthy is not True
            or not isinstance(feedback,(tuple,list)) or len(feedback)!=2):
            self.trip()
            return [0.,0.]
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
        if len(self.axes)!=2:raise ValueError('two commissioned axes required')
        self.guards=[Support() if a.support else None for a in self.axes]
        self.confirmed=[False,False]

    def trip(self):
        super().trip()
        self.confirmed=[False,False]
        for guard in self.guards:
            if guard:guard.reset()

    def poll(self,now):
        if not super().poll(now):return False
        for i,(a,g) in enumerate(zip(self.axes,self.guards,strict=True)):
            if not g:continue
            if (not a.enabled or (g.sample>=0 and now-g.sample>=g.fresh_us)
                or (g.started is not None and not g.opened and now-g.started>=g.release_us)):
                if a.enabled:a.stop()
                self.confirmed[i]=False
                g.reset()
        return True

    def motion_allowed(self,i):
        g=self.guards[i]
        return self.axes[i].enabled and (g is None or (g.opened and self.confirmed[i]))

    def confirm_transfer(self,new_session,now):
        """Local supervisor issues a previously withheld handle after release.
        No lease extension, queue change, re-arm or automatic restart.
        """
        if not self.poll(now):return False
        if (self.latched or not self.session or type(new_session) is not int
            or not 0<new_session<65536 or new_session in self.used):return False
        newly_open=[i for i,g in enumerate(self.guards)
                    if g and g.opened and not self.confirmed[i]
                    and now-g.sample<g.fresh_us and self.axes[i].enabled
                    and now<self.axes[i].deadline]
        if not newly_open:return False
        self.used.add(new_session)
        self.session=new_session
        for i in newly_open:self.confirmed[i]=True
        return True

    def tick(self,now,feedback,healthy=True,*,support=(None,None)):
        if (not self.poll(now) or healthy is not True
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
            if g.failed or (was_active and not release):
                a.stop()
                g.reset()
            elif not motion and (a.last or a.queue):
                a.stop()
                g.reset()
            a.support=not release
        result=super().tick(now,feedback,healthy)
        for i,(a,g) in enumerate(zip(self.axes,self.guards,strict=True)):
            if g and not a.enabled:
                self.confirmed[i]=False
                g.reset()
                a.support=True
        return result

class TransferTrial(Node):
    """Offline candidate for long release. Only a separate trusted supervisor
    may supply a fresh transfer authorization while independent support holds.
    """
    def __init__(self,profiles,node=7):
        super().__init__(profiles,node)
        self.last_transfer=[-1,-1]

    def supervise(self,axis,session,stamp,now):
        if not self.poll(now):return False
        if (type(axis) is not int or axis not in (0,1)
            or type(session) is not int or session!=self.session or not session
            or self.latched or not valid_time(stamp) or not valid_time(stamp+5000)):return False
        g,a=self.guards[axis],self.axes[axis]
        if (not g or g.started is None or g.opened or self.confirmed[axis]
            or not a.enabled or a.queue or a.last or now>=a.deadline
            or now-g.sample>=g.fresh_us or now-g.started>=g.release_us
            or not g.started<=stamp<=now or now-stamp>=g.fresh_us
            or stamp<=self.last_transfer[axis]):return False
        self.last_transfer[axis]=stamp
        # The release timeout is enforced independently by Support.update.
        # Never authorize movement with a supervision message.
        a.deadline=stamp+5000
        return True
