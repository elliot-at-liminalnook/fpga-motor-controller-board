"""Bounded read-only robot recorder transport. No power, restart or clear operation."""
from binascii import crc_hqx
from dataclasses import dataclass
import struct
import zlib

STATUS,MARK,READ,FIRST,RUN,PAUSE,LIVE,NO=1,2,3,4,6,7,8,255
ENTRY=struct.Struct('>IHH24s')
INFO=struct.Struct('>IIHHIHHIIHBB')
REQUEST=struct.Struct('<BBBBHH')
RING=1<<32


def require(condition):
    if not condition:raise ValueError('invalid diagnostic packet, date or frozen context')


def valid(op,index):
    return ((op==READ and index<200) or (op==STATUS and index<2) or
            (op in (FIRST,MARK,PAUSE,LIVE) and not index) or (op==RUN and index>0))


def ask(op,index=0,count=1,bank=0,incident=0):
    """One 8-byte slot per axis, following external session and deadline validation."""
    require(type(count)is int and count in (1,2) and (count==1 or op==READ))
    require(op!=LIVE and all(type(x)is int and 0<=x<=65535 for x in (bank,incident)))
    require(all(type(x)is int and 0<=x<=255 for x in (op,index)))
    require(valid(op,index+count-1))
    return REQUEST.pack(op,index,count,0,bank,incident)


def serial(request,identity):
    require(type(request)is bytes and len(request)==8 and type(identity)is int and 0<identity<RING)
    op,start,count,_,bank,event=REQUEST.unpack(request)
    require(request==ask(op,start,count,bank,event))
    def one(index):
        head=struct.pack('>IHHBB',identity,bank,event,op,index)
        return head+crc_hqx(head,65535).to_bytes(2,'big')
    return tuple(one(start+j)for j in range(count))


def reply(raw):
    require(type(raw)is bytes and len(raw)==36 and crc_hqx(raw,65535)==0)
    op,index=raw[:2]
    require(valid(op,index) or op==NO)
    return op,index,raw[2:34]


def identity_tag(session,epoch):
    require(type(session)is int and 0<session<1<<64 and type(epoch)is int and 0<epoch<RING)
    return struct.pack('<QI',session,epoch)


def frame(session,epoch,pair):
    """One 88-byte message per admitted axis. No implicit retry, no unbounded queue."""
    require(len(pair)<=2)
    for raw in pair:reply(raw)
    payload=identity_tag(session,epoch)+b''.join(pair).ljust(72,b'\0')
    return payload+struct.pack('<I',zlib.crc32(payload))


def unpack(raw,session,epoch):
    require(type(raw)is bytes and len(raw)==88 and raw[:12]==identity_tag(session,epoch)
            and zlib.crc32(raw)==0x2144df1c)
    require(any(raw[12:48]) or not any(raw[48:84]))
    return tuple(reply(raw[i:i+36])for i in (12,48)if any(raw[i:i+36]))


def date(word,anchor):
    """Extend a period count within half a wrap of an external capture anchor."""
    require(type(word)is int and 0<=word<RING and type(anchor)is int and anchor>=0)
    dx=(word-anchor)%RING
    require(dx!=RING//2)
    if dx>RING//2:dx-=RING
    require(anchor+dx>=0)
    return anchor+dx


@dataclass(frozen=True)
class Incident:
    identity:int
    generation:int
    total:int
    trigger:int
    events:int
    stride:int
    early:bool
    partial:bool

    @classmethod
    def begin(cls,response,format_page,identity,anchor):
        kind,idx,body=response
        require(kind==STATUS and idx==0 and len(body)==32)
        s,t,bank,count,_,_,_,mark,_,_,length,remaining=INFO.unpack(body)
        require(identity and s==identity and 0<bank<65535 and count<65535 and
                51<=length<=200 and not remaining)
        current=date(t,anchor)
        when=date(mark,current)
        require(0<=current-when<RING//2)
        kind,idx,body=format_page
        require(kind==STATUS and idx==1 and len(body)==32)
        sid,tick=struct.unpack('>II',body[:8])
        stride,version,status=body[-3:]
        require(sid==s and version==1 and 0<stride<=63 and status&11==8)
        require(0<date(tick,current)-current<=240 and bool(status&128)==(length<200))
        return cls(s,bank,length,when,count,stride,bool(status&128),bool(status&64))

    def requests(self):
        for j in range(0,self.total,2):
            yield ask(READ,j,min(2,self.total-j),self.generation,self.events)

    def assemble(self,replies,closing):
        """Supply only the opening incident's authenticated, epoch-bound replies."""
        require(self==closing and len(replies)==self.total)
        article=[]
        for j,(op,index,body) in enumerate(replies):
            require(op==READ and index==j and len(body)==32)
            t,mask,flags,payload=ENTRY.unpack(body)
            at=date(t,self.trigger)
            require(not article or article[-1][0]<at)
            require((j==self.total-51)==bool(flags&(1<<6))==(at==self.trigger))
            article.append((at,mask,flags,payload))
        return article
