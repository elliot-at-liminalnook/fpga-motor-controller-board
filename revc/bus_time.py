"""Compute separate arbitration and data time for one successful ISO CAN FD transfer."""
import argparse
from dataclasses import dataclass
from functools import lru_cache
from . import messages as msg
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import rounded,save,tab


DLC=(*range(9),12,16,20,24,32,48,64)
RATES=(2,4,5)
# Example local identifiers for exercising the message codec, independent of routing.
BASE={1:0x100,2:0x200,3:0x500,4:0x040,5:0x140}


def bits(n,width):
    need(type(n)==int and 0<=n<1<<width,'Identifier or field range')
    return [(n>>i)&1 for i in reversed(range(width))]


def plain(n,wide,ident,esi,body):
    need(n in DLC and (body is None or (type(body)==bytes and len(body)==n)),'Payload')
    size=29 if wide else 11
    name=[None]*size if ident is None else bits(ident,size)
    # SOF, base ID, [SRR, IDE, extended ID], RRS, [IDE], FDF, reserved.
    prefix=[0,*name[:11]]+([1,1,*name[11:],0] if wide else [0,0])+[1,0]
    data=[esi,*bits(DLC.index(n),4)]
    if body is None:data.extend([None]*(8*n))
    else:
        for byte in body:data.extend(bits(byte,8))
    return prefix,data


def fixed(n,wide):
    # One BRS and CRC delimiter together cost one nominal and one fast
    # bit for matched sampling fractions. Include the 3-bit intermission.
    return (48 if wide else 29),5+n*8+(27 if n<=16 else 32)+1


@dataclass(frozen=True)
class Time:
    nominal:int
    fast:int

    def ns(self,rate):
        need(rate in RATES,'Unscreened rate')
        return 1000*self.nominal+(1000//rate)*self.fast


def measure(ident,body,wide=False,esi=0):
    """Count actual insertions immediately after the fifth equal bit."""
    need(esi in (0,1) and type(ident)==int and type(body)==bytes,'Known packet')
    first,last=plain(len(body),wide,ident,esi,body)
    a,b=fixed(len(body),wide)
    previous,count=None,0
    whole=first+[1]+last
    for i,x in enumerate(whole):
        count=count+1 if previous==x else 1
        previous=x
        if count==5 and i+1<len(whole):
            if i<len(first):a+=1
            else:b+=1
            previous,count=1-x,1
    return Time(a,b)


@lru_cache(None)
def maximum(n,wide=False,ident=None,esi=0):
    """Resolve every variable bit using a finite-state maximum-cost path.

    Insert on entry if the previous run was full. Keep the most expensive
    prefix at each run state and retain a concrete witness. BRS always
    follows 10 and resets the state, so both phase maxima are simultaneous.
    """
    need(esi in (0,1,None),'ESI')
    first,last=plain(n,wide,ident,esi,None)
    states={(0,0):(0,0,0)}
    for i,x in enumerate(first+[1]+last):
        updated={}
        for (prev,run),(a,b,chosen) in states.items():
            if run==5:
                prev,run=prev^1,1
                if i<=len(first):a+=1
                else:b+=1
            for bit in ((0,1) if x is None else (x,)):
                key=bit,1+run if prev==bit else 1
                value=a,b,(chosen<<1)|bit
                if key not in updated or value[:2]>updated[key][:2]:updated[key]=value
        states=updated
        if i==len(first):
            need(set(states)=={(1,1)},'Rate switch depends on ID')
    aa,bb,word=max(states.values())
    name=(word>>(len(last)+1))
    worst_id=((name>>23)&0x7ff)<<18 | (name>>3)&0x3ffff if wide else (name>>4)&0x7ff
    worst_esi=(word>>(4+8*n))&1
    payload=(word%2**(8*n)).to_bytes(n,'big')
    a,b=fixed(n,wide)
    result=Time(a+aa,b+bb)
    need(aa<=(len(first)+3)//4 and bb<=(len(last)+3)//4,'Insertion bound')
    need((ident is None or worst_id==ident) and (esi is None or worst_esi==esi),'Witness ID or ESI')
    need(measure(worst_id,payload,wide,worst_esi)==result,'Witness replay')
    return result,worst_id,payload,worst_esi


def row(n,wide):
    p,ident,payload,esi=maximum(n,wide)
    a,b=fixed(n,wide)
    z=measure(0,bytes(n),wide)
    return dict(bits=29 if wide else 11,bytes=n,bare_nominal=a,bare_fast=b,nominal=p.nominal,fast=p.fast,
                upper2_ns=p.ns(2),upper4_ns=p.ns(4),upper5_ns=p.ns(5),
                zeros5_ns=z.ns(5),witness_id=hex(ident),witness_payload=payload.hex(),esi=esi)


def samples():
    raw=[]
    for packet in msg.vectors():
        obj=packet.encode()
        k=3 if isinstance(packet,msg.Hello) else packet.kind
        ident=BASE[k]+packet.axis
        t=measure(ident,obj)
        top=maximum(len(obj))[0]
        need(t.nominal<=top.nominal and t.fast<=top.fast,'Packet too long')
        raw.append(dict(kind=k,axis=packet.axis,id=hex(ident),bytes=len(obj),nominal=t.nominal,
                        fast=t.fast,time5_ns=t.ns(5),body_sha256=data_hash(obj)))
    return raw


def moteus(width):
    """Size an example native position request and reply from the register layout."""
    need(width in (2,4),'Register format')
    request=3+3+5*width+3+2
    response=3+5*width+2+3
    return tuple(min(k for k in DLC if k>=n) for n in (request,response))


def verify(record=False):
    matrix=[row(n,w) for w in (False,True) for n in DLC]
    bodies=samples()
    summary={}
    for k in range(1,6):
        times=[r['time5_ns'] for r in bodies if r['kind']==k]
        summary[k]=rounded(dict(samples=len(times),min_ns=min(times),
                                mean_ns=sum(times)/len(times),max_ns=max(times)))
    evidence=dict(timing='1 Mbps nominal, BRS, ESI active, includes gap, no errors',
             proposed=summary,standard_lengths=msg.LENGTH,
             native={str(width):moteus(width) for width in (2,4)},
             samples=data_hash(tab(bodies).encode()),bounds=data_hash(tab(matrix).encode()),
             sources={f:digest(HERE/f) for f in ('messages.py','bus_time.py','evidence/network-clock.json')})
    need(len(bodies)==800 and len(matrix)==32,'Transfer count')
    save(EVIDENCE/'bus-time.csv',tab(matrix),record)
    save(EVIDENCE/'bus-samples.csv',tab(bodies),record)
    save(EVIDENCE/'bus-time.json',canonical(evidence),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
