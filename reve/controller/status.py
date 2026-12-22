"""Decode 48-byte measured state without inventing a force or a timestamp."""
from dataclasses import dataclass
import struct
import zlib

FMT=struct.Struct('<BBBBQIQiHHiIHH')
OBSERVATIONS=(None,'output_uNm','normal_uN','shear_uN')


@dataclass(frozen=True)
class Reading:
    axis:int
    profile:int
    session:int
    epoch:int
    active:bool
    inhibited:bool
    hold:bool
    reduced_braking:bool
    aperture_ns:int
    q_mA:int
    supply_mV:int
    shaft14:int
    channel:str|None
    measurement:int|None
    measurement_age_us:int|None
    applied:int
    error_ns:int


def decode(word,*,axis,profile,session,epoch):
    """Identity and epoch must come from the active mapping, never from word."""
    if type(word)is not bytes or len(word)!=48 or zlib.crc32(word[:44])!=int.from_bytes(
             word[44:],'little'):
        raise ValueError('damaged status')
    code,i,flags,m,s,n,t,q,v,a,f,h,age,b=FMT.unpack(word[:44])
    if ((code,i,m,s,n)!=(0x32,axis,profile,session,epoch) or not 1<=i<=254 or
        not 1<=m<=254 or not s or not n or not t or not b or h>n or a>=16384 or flags>=64):
        raise ValueError('wrong instrument or stale record')
    active,cut,hold,limited=[bool(flags&1<<k)for k in (2,3,4,5)]
    channel=OBSERVATIONS[flags&3]
    if active and (cut or not h) or hold and not active:
        raise ValueError('contradictory permissions')
    if not channel and (f or age!=65535) or channel and age==65535:
        raise ValueError('missing channel or age')
    return Reading(i,m,s,n,active,cut,hold,limited,t,q,v,a,channel,f if channel else None,
                   age if channel else None,h,b)
