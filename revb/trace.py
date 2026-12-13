"""Dual-axis event buffer. One record per 500 us, separate immutable fault record."""
from collections import deque
from struct import Struct
from zlib import crc32
from control import packet,state_word,valid_time

RECORD=Struct('<Qiiiiii')

class Recorder:
    def __init__(self):
        self.ring=deque(maxlen=150)
        self.first=None
        self.post=[]
        self.gaps=0
        self.last=-1

    def push(self,time,position,velocity,iq,fault=0):
        if self.first and len(self.post)==50:
            self.gaps+=1
            return
        # A missing or unencodable sample must never interrupt control. Capture
        # a valid first cause independently of the payload at that instant.
        if type(fault) is bool:fault=int(fault)
        if (not valid_time(time) or time<=self.last or
            type(fault) is not int or not 0<=fault<1<<32):
            self.gaps+=1
            return
        self.last=time
        if fault and not self.first:self.first=(time,fault)
        pairs=(position,velocity,iq)
        if (not all(type(p) in (tuple,list) and len(p)==2 for p in pairs)
            or not all(type(x) is int and -(1<<31)<=x<1<<31 for p in pairs for x in p)):
            self.gaps+=1
            return
        data=RECORD.pack(time,*position,*velocity,*iq)
        if self.first:self.post.append(data)
        else:self.ring.append(data)

    def chunks(self):
        raw=b''.join(self.ring)+b''.join(self.post)
        return self._chunks(raw)

    @staticmethod
    def _chunks(raw):
        for i in range(0,len(raw),256):
            b=raw[i:i+256]
            yield i,b,crc32(b)

def recover(chunks,length):
    if type(length) is not int or not 0<=length<=200:raise ValueError('record count')
    data=bytearray()
    for i,b,crc in chunks:
        if (type(i) is not int or i!=len(data) or type(b) is not bytes or type(crc) is not int
            or not 0<len(b)<=256 or len(data)+len(b)>length*32 or crc32(b)!=crc):
            raise ValueError('chunk')
        data.extend(b)
    if len(data)!=length*32:raise ValueError('missing')
    records=list(RECORD.iter_unpack(data))
    if any(a[0]>=b[0] for a,b in zip(records,records[1:])):raise ValueError('record order')
    return records

def snapshot(node,t,seq,feedback,iq,gap=False):
    # Diagnostics never advance a controller clock or renew a permission.
    if not valid_time(t) or t!=node.now or type(gap) is not bool:raise ValueError('snapshot epoch')
    slots=[]
    for index,(a,pair,i) in enumerate(zip(node.axes,feedback,iq,strict=True)):
        x,v=pair if isinstance(pair,(tuple,list)) and len(pair)==2 else (None,None)
        # Keep diagnostics available even when the sample itself caused the trip.
        values=[state_word(z) for z in (x,v,i)]
        invalid=None in values
        X,V,I=(0,0,0) if invalid else values
        flags=(int(node.motion_allowed(index)) | int(node.latched or a.faulted)<<1 | 16
               | int(invalid)<<6 | int(gap)<<7)
        slots.append((X,V,0,I,round(a.p['continuous']*500),a.applied,flags))
    if not node.session: raise ValueError('inactive')
    return packet(2,node.node,seq,node.session,t,slots)
