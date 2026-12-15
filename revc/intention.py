"""Proposed independently bound four-axis torque intent on an emulated Armv6-M."""
import argparse
from dataclasses import dataclass,replace
import random
import struct
import zlib
from . import arm_tools,exchange,sentry,m4run,messages,transport
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import save,tab


PREFIX=struct.Struct('<BBBBQIQI')
CELL=struct.Struct('<BBh')
BINDING=struct.Struct('<QII I 4I 4i 4i')
EVENT=struct.Struct('<IIQQI4i48s')
HEADER='ready reject instructions words literals redirects ordinary busy slow'.split()
FILES=('processor.hpp','watch.c','intention.c','intent_cpu.hpp','test_intention.cpp')
ZERO=(0,)*4
PERMIT=0x26


@dataclass(frozen=True)
class Bound:
    session:int=0x89abcdef12345678
    tag:int=0x84213ad2
    group:int=6
    keys:tuple=((21,1),(22,2),(23,3),(24,2))
    # Testing ceilings in units of one eighth of a monitor ADC code.
    cap:tuple=(7447,9830,9830,9830)
    step:tuple=(2000,2400,2400,2400)
    slot:int=0

    def native(self):
        return BINDING.pack(self.session,self.tag,self.group,self.slot,
                 *(x+256*y for x,y in self.keys),*self.cap,*self.step)


def encode(cfg,sequence,due,values):
    need(len(values)==len(cfg.keys)==4,'Member count')
    p=PREFIX.pack(PERMIT,cfg.group,1,4,cfg.session,sequence,due,cfg.tag)
    return messages.wrap(p+b''.join(CELL.pack(*key,v) for key,v in zip(cfg.keys,values)))


def interpolate(start,finish):
    """Halfway steps round toward the endpoint. No iterative error term."""
    distance=abs(finish-start)
    sign=-1 if finish<start else 1
    return tuple(start+sign*((distance*k+10)//20) for k in range(20))


@dataclass(frozen=True)
class Receive:
    cfg:Bound
    wire:bytes
    seq:int
    due:int
    now:int
    prior:tuple
    name:str
    legal:bool
    count:int=48
    errors:int=0

    def native(self):
        return self.cfg.native()+EVENT.pack(self.count,self.errors,self.now,self.due,
                                           self.seq,*self.prior,self.wire)

    def want(self):
        if not self.legal:return (0,)*24
        data=tuple(CELL.unpack_from(self.wire,28+4*j)[-1] for j in range(4))
        return data+interpolate(self.prior[self.cfg.slot],data[self.cfg.slot])


def cases():
    cfg=Bound()
    start=(2**32//1000+1)*1000
    old=(0,500,150,-80)
    change=(5,-100,-149,12)
    accepted=Receive(cfg,encode(cfg,2,start,change),2,start,start-1250,old,'valid',True)
    yield accepted
    for k in range(48*8):
        b=bytearray(accepted.wire)
        b[k//8]^=1<<(k%8)
        yield replace(accepted,wire=bytes(b),legal=False,name='bit_flip')
    for size in (*range(48),49,64,2**32-1):
        yield replace(accepted,count=size,legal=False,name='length')
    for i in range(32):
        yield replace(accepted,errors=1<<i,legal=False,name='peripheral')
    for lead in (-70,0,1,1049,1050,1051,1999,2000,2001,6000,2**32+1250):
        due=start+2**33
        yield replace(accepted,now=due-lead,due=due,wire=encode(cfg,2,due,change),
                      legal=1050<=lead<=2000,name='arrival')
    for seq in (0,1,3,2**32-1):
        yield replace(accepted,wire=encode(cfg,seq,start,change),legal=False,name='sequence')
    for offset in (-2**32,-1000,-1,1,1000,2**32):
        yield replace(accepted,wire=encode(cfg,2,start+offset,change),legal=False,name='target')
    for seq in (1,2,2**32-1):
        for values in (ZERO,change):
            yield replace(accepted,seq=seq,prior=ZERO,wire=encode(cfg,seq,start,values),
                        legal=seq!=1 or values==ZERO,name='session_edge')
    for field,n in ((0,0x21),(0,0x24),(0,0x25),(1,0),(1,7),(1,255),(2,0),(2,4),(3,3),(3,5)):
        p=bytearray(accepted.wire[:-4])
        p[field]=n
        yield replace(accepted,wire=messages.wrap(p),legal=False,name='header')
    for x in (replace(cfg,slot=4),replace(cfg,slot=2**32-1),replace(cfg,group=0),
              replace(cfg,session=0),replace(cfg,tag=0),replace(cfg,cap=(7447,9830,0,9830)),
              replace(cfg,cap=(13108,9830,9830,9830)),replace(cfg,step=(2000,2400,0,2400)),
              replace(cfg,step=(14895,2400,2400,2400))):
        yield replace(accepted,cfg=x,wire=encode(x,2,start,change),legal=False,name='bad_configuration')
    for x in (replace(cfg,session=cfg.session-1),replace(cfg,session=cfg.session+2**32),
              replace(cfg,tag=cfg.tag^1),replace(cfg,keys=cfg.keys[::-1])):
        yield replace(accepted,cfg=x,legal=False,name='different_session_or_map')
    for j in range(4):
        def edit(a,v):return (*a[:j],v,*a[j+1:])
        for k in ((0,1),(1,0),(255,1),(1,255),cfg.keys[(j+1)%4]):
            x=replace(cfg,keys=edit(cfg.keys,k))
            yield replace(accepted,cfg=x,wire=encode(x,2,start,change),name='duplicate_or_reserved',legal=False)
        for k in ((17,cfg.keys[j][1]),(cfg.keys[j][0],91)):
            x=replace(cfg,keys=edit(cfg.keys,k))
            yield replace(accepted,wire=encode(x,2,start,change),name='wrong_member',legal=False)
        for sign in (-1,1):
            for amount in (cfg.cap[j],cfg.cap[j]+1):
                values=edit(change,sign*amount)
                yield replace(accepted,prior=edit(old,sign*cfg.cap[j]),wire=encode(cfg,2,start,values),
                        name='magnitude',legal=amount<=cfg.cap[j])
            for amount in (cfg.step[j],cfg.step[j]+1):
                values=edit(change,sign*amount)
                yield replace(accepted,prior=edit(old,0),wire=encode(cfg,2,start,values),
                        name='rate',legal=amount<=cfg.step[j])
            yield replace(accepted,prior=edit(old,sign*2147483647),name='bad_history',legal=False)
        for value in (-32768,32767):
            yield replace(accepted,wire=encode(cfg,2,start,edit(change,value)),
                          name='signed_extreme',legal=False)
        # A new coherent command in range from the wrong upstream source
        # passes a CRC. The decoder cannot establish the sender's intent.
        yield replace(accepted,wire=encode(cfg,2,start,edit(change,-change[j])),
                      name='coherent_reversal',legal=True)
    rng=random.Random(0x26b6)
    for k in range(1200):
        w=replace(cfg,slot=k%4,cap=(13107,)*4,step=(26214,)*4)
        x=tuple(rng.randint(-13107,13107) for _ in range(4))
        u=tuple(rng.randint(-13107,13107) for _ in range(4))
        if k<8:
            x=((1 if k<4 else -1)*13107,)*4
            u=tuple(-v for v in x)
        seq=k+19
        when=start+1000*k
        yield Receive(w,encode(w,seq,when,u),seq,when,when-rng.randint(1050,2000),x,'ramp',True)


def compile_code(wd,tool,info):
    (wd/'m0').mkdir()
    sources={}
    for k in FILES:
        f=wd/'m0'/k
        f.write_bytes((HERE/'m0'/k).read_bytes())
        sources[k]=digest(f)
    info['sources']=sources
    info['code']=exchange.single(wd,tool,'permit','m0/intention.c','intention',sentry.M0)
    info['host']=m4run.CXX
    tool(*m4run.CXX,'m0/test_intention.cpp','-l:libunicorn.so.2','-o','simulation')


def execute(wd,tool,items):
    (wd/'input.bin').write_bytes(b''.join(x.native() for x in items))
    rows=tool('./simulation').splitlines()
    need(len(rows)==len(items),'Receiver count')
    for i,(x,line) in enumerate(zip(items,rows)):
        values=tuple(map(int,line.split()))
        row=dict(zip(HEADER,values))
        outputs=values[len(HEADER):]
        need(row['ready']==(x.seq if x.legal else 0) and
             (row['reject']==0)==x.legal and outputs==x.want(),f'Permit {i} {x.name} {values}')
        yield x,row,outputs


def verify(record=False):
    with arm_tools.runtime() as (wd,f,info):
        compile_code(wd,f,info)
        items=list(cases())
        stats=[]
        for i,(x,row,values) in enumerate(execute(wd,f,items)):
            stats.append(dict(index=i,case=x.name,member=x.cfg.slot,accept=int(x.legal),**row))
        info.update(test_inputs=digest(wd/'input.bin'))
    tags=sorted({r['case'] for r in stats})
    info.update(method=digest(HERE/'intention.py'),counterpart=digest(HERE/'transport.py'),
                on_bus_ns=transport.frame(48,5),entries=len(stats),checks=data_hash(tab(stats).encode()),
                counts={k:[sum(r['accept'] for r in stats if r['case']==k),
                           sum(1-r['accept'] for r in stats if r['case']==k)] for k in tags},
                peaks={k:max(r[k] for r in stats) for k in HEADER[2:]})
    need(info['counts']['bit_flip']==[0,384] and info['counts']['coherent_reversal']==[4,0],
         'Integrity scope')
    save(EVIDENCE/'intent.csv',tab(stats),record)
    save(EVIDENCE/'intent.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
