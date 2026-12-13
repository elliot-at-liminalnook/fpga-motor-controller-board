"""Dual-axis event buffer. One record per 500 us, separate immutable fault record."""
from collections import deque
from struct import Struct
from math import isfinite
from zlib import crc32
from control import packet,valid_sample

RECORD=Struct('<Qiiiiii')

class Recorder:
    def __init__(self):
        self.ring=deque(maxlen=150)
        self.first=None
        self.post=[]
        self.gaps=0

    def push(self,time,position,velocity,iq,fault=0):
        if self.first and len(self.post)==50:
            self.gaps+=1
            return
        data=RECORD.pack(time,*position,*velocity,*iq)
        if fault and not self.first:self.first=(time,fault)
        if self.first:self.post.append(data)
        else:self.ring.append(data)

    def chunks(self):
        raw=b''.join(self.ring)+b''.join(self.post)
        for i in range(0,len(raw),256):
            b=raw[i:i+256]
            yield i,b,crc32(b)

def recover(chunks,length):
    data=bytearray()
    for i,b,crc in chunks:
        if i!=len(data) or crc32(b)!=crc or not b or len(b)>256:raise ValueError('chunk')
        data.extend(b)
    if len(data)!=length*32:raise ValueError('missing')
    return list(RECORD.iter_unpack(data))

def snapshot(node,t,seq,feedback,iq,gap=False):
    slots=[]
    for a,pair,i in zip(node.axes,feedback,iq,strict=True):
        x,v=pair if isinstance(pair,(tuple,list)) and len(pair)==2 else (None,None)
        # Keep diagnostics available even when the sample itself caused the trip.
        scaled=[z*1e6 if valid_sample(z) else float("nan") for z in (x,v,i)]
        values=[round(z) if isfinite(z) else None for z in scaled]
        invalid=any(z is None or not -(1<<31)<=z<(1<<31) for z in values)
        X,V,I=(0,0,0) if invalid else values
        flags=(int(a.enabled) | int(node.latched or a.faulted)<<1 | 16
               | int(invalid)<<6 | int(gap)<<7)
        slots.append((X,V,0,I,round(a.p['continuous']*500),a.applied,flags))
    if not node.session: raise ValueError('inactive')
    return packet(2,node.node,seq,node.session,t,slots)
