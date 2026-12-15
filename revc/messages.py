"""A proposed per-axis motion, state, identity and power contract."""
import argparse
import dataclasses as dc
import random
import struct
import subprocess as sp
import zlib
from .held import EVIDENCE,HERE,WORK,canonical,data_hash,digest,need,Mismatch
from .baseline import save
from .native import compile_native


# Two high nibbles identify version and packet type in the first byte.
# The checksum detects accidental damage. It does not authenticate a peer.
VERSION=2
HEAD=struct.Struct('<BBBBQIQ')
CMD=struct.Struct('<qiiHH')
REPORT=struct.Struct('<qiihH')
POWER=struct.Struct('<HH')
ID=struct.Struct('<BBBBQQQ16s16s')
LENGTH={1:48,2:48,3:64,4:32,5:32}
MODES={'torque':1,'velocity':2,'position':3,'spring':4}
MEASURED,ESTIMATE,STOP,LIMIT,TRUSTED,FAULT,LOST=(1<<i for i in range(7))


def wrap(body):
    return body+struct.pack('<I',zlib.crc32(body))


@dc.dataclass(frozen=True)
class Hello:
    axis:int
    profile:int
    device:int
    boot:int
    features:int
    calibration:bytes
    firmware:bytes

    def encode(self):
        need(all(type(x)==int and 0<x<2**64 for x in (self.device,self.boot)) and
             type(self.features)==int and 0<=self.features<2**64 and
             all(type(x)==bytes and len(x)==16 and any(x) for x in (self.calibration,self.firmware)),
             'Discovery data')
        identity(self.axis,self.profile)
        return wrap(ID.pack(16*VERSION+3,self.axis,0,self.profile,self.device,self.boot,self.features,
                            self.calibration,self.firmware))


def identity(axis,profile):
    need(all(type(v)==int and 1<=v<=254 for v in (axis,profile)),'Invalid identity')


@dc.dataclass(frozen=True)
class Packet:
    kind:int
    axis:int
    flags:int
    profile:int
    session:int
    count:int
    time:int
    data:tuple

    def encode(self):
        identity(self.axis,self.profile)
        need(all(type(x)==int for x in (self.kind,self.flags,self.count,self.session,self.time))
             and self.kind in (1,2,4,5) and 0<self.session<2**64 and
             int(self.kind!=2)<=self.count<2**32 and 0<self.time<2**64 and
             type(self.data)==tuple and all(type(x)==int for x in self.data),'Header or type')
        if self.kind==1:
            need(self.flags in MODES.values() and len(self.data)==5,'Motion mode')
            form=CMD
        elif self.kind==2:
            need(0<=self.flags<128 and self.flags&3!=3 and len(self.data)==5 and
                 (self.flags&3 or not self.data[2]),'Torque source or state')
            form=REPORT
        else:
            need(self.flags==0 and len(self.data)==2 and all(0<=a<=4095 for a in self.data),'Power limits')
            form=POWER
        try:
            raw=form.pack(*self.data)
        except struct.error as err:
            raise Mismatch('Unrepresentable field') from err
        return wrap(HEAD.pack(16*VERSION+self.kind,self.axis,self.flags,self.profile,
                              self.session,self.count,self.time)+raw)


def decode(raw):
    need(type(raw)==bytes and raw and raw[0]>>4==VERSION,'Wire version')
    kind=raw[0]&15
    need(kind in LENGTH and len(raw)==LENGTH[kind] and wrap(raw[:-4])==raw,'Length or integrity')
    if kind==3:
        _,axis,zero,profile,*body=ID.unpack(raw[:-4])
        need(not zero,'Discovery flags')
        msg=Hello(axis,profile,*body)
    else:
        form={1:CMD,2:REPORT,4:POWER,5:POWER}[kind]
        msg=Packet(kind,*HEAD.unpack_from(raw)[1:],form.unpack(raw[HEAD.size:-4]))
    need(msg.encode()==raw,'Invalid fields')
    return msg


def vectors(n=160):
    rng=random.Random(0x353)
    for idx in range(n):
        axis=idx%48+1
        profile=1+idx%3
        token=rng.randrange(1,2**64)
        count=(0xffffffff-idx if idx%2 else idx+1)
        stamp=2**32-81000+1000*idx
        yield Hello(axis,profile,rng.randrange(1,2**64),idx+1,0x3ff,rng.randbytes(16),rng.randbytes(16))
        def val(bits):return rng.getrandbits(bits)-(1<<(bits-1))
        p=val(64),val(32),val(32)
        if not idx:p=-(1<<63),-(1<<31),(1<<31)-1
        common=profile,token,count,stamp
        yield Packet(1,axis,1+idx%4,*common,(*p,rng.getrandbits(16),rng.getrandbits(16)))
        yield Packet(2,axis,TRUSTED|(MEASURED if idx%2 else ESTIMATE),*common,(*p,val(16),rng.getrandbits(16)))
        for kind in (4,5):
            yield Packet(kind,axis,0,*common,(rng.getrandbits(12),rng.getrandbits(12)))


def expected(j):
    if isinstance(j,Hello):
        return (3,j.axis,0,j.profile,j.device,j.boot,j.features,
                *[int.from_bytes(s[i:i+8],'little') for s in (j.calibration,j.firmware) for i in (0,8)])
    return (j.kind,j.axis,j.flags,j.profile,j.session,j.count,j.time,*j.data)


def stimuli():
    for i,msg in enumerate(vectors()):
        body=msg.encode()
        need(decode(body)==msg,'Packing mismatch')
        yield body,expected(msg)
        if i>=5:continue
        for bit in range(len(body)*8):
            altered=bytearray(body)
            altered[bit//8]^=1<<(bit%8)
            yield bytes(altered),()
        for n in range(1,len(body)):yield body[:n],()
        yield body+b'\0',()
        for off,val in ((0,0x11),(1,0),(2,255),(3,0),(3,255)):
            changed=bytearray(body[:-4])
            changed[off]=val
            yield wrap(changed),()
        if isinstance(msg,Hello):
            for off,size in ((4,8),(12,8),(28,16),(44,16)):
                yield wrap(body[:off]+bytes(size)+body[off+size:-4]),()
        else:
            for off,size in ((4,8),(16,8)):
                yield wrap(body[:off]+bytes(size)+body[off+size:-4]),()
            if msg.kind!=2:yield wrap(body[:12]+bytes(4)+body[16:-4]),()
            if msg.kind==2:
                for mode in (0,3):yield wrap(body[:2]+bytes([mode])+body[3:-4]),()
            if msg.kind in (4,5):yield wrap(body[:24]+b'\x00\x10'+body[26:-4]),()


def compiled(name):
    return compile_native('cyclic-'+name,HERE/('test/'+name+'.cpp'),
          [HERE/'network/message.hpp']+([] if name=='messages' else [HERE/'network/route.hpp']))


def verify(record=False):
    program,meta=compiled('messages')
    cases=list(stimuli())
    inputs=''.join(body.hex()+'\n' for body,_ in cases)
    output=sp.check_output([str(program)],text=True,input=inputs,cwd=WORK,timeout=20)
    valid=damaged=0
    for (body,expected_fields),line in zip(cases,output.splitlines(),strict=True):
        if expected_fields:valid+=1
        else:
            try:decode(body)
            except Mismatch:pass
            else:raise Mismatch('Malformed message accepted')
            damaged+=1
        need(tuple(map(int,line.split()))==expected_fields,'Other decoder disagreed at '+body.hex())
    need(valid==800 and damaged>1800,'Wire trials')
    meta.update(source=digest(HERE/'messages.py'),inputs=data_hash(inputs.encode()),
                answers=data_hash(output.encode()),valid=valid,damaged=damaged,
                formats={k:j.encode().hex() for k,j in zip(('identity','command','state','offer','receipt'),vectors(1))})
    save(EVIDENCE/'messages.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
