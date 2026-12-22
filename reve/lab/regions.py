"""Integer-nanosecond reservations. Keep command and state windows fixed under log pressure."""
from dataclasses import dataclass,replace,asdict
from itertools import product
import argparse
from revc import transport as old
from revc import bus_time as can
from .records import EVIDENCE,check,receipt
from . import coast_compare as cc

INPUTS=[__file__,old.__file__,can.__file__,can.msg.__file__,cc.__file__,'docs/rev-e/REGION-TEST.md',
 'docs/rev-c/datasheet-log.md',EVIDENCE/'scope.json',EVIDENCE/'region-sources.json']
US=1000
MS=1000*US
ADMIT=945*US
MAX=1542


@dataclass(frozen=True)
class Timing:
    name:str='reserved'
    start:int=20000     # first command becomes available at main network interface
    sample:int=20000
    route:int=4000
    convert:int=12000   # regional copy and parsing budget
    receive:int=25000   # command check per axis (independent)
    finalize:int=20000
    gap:int=1000
    spi:int=10500       # kHz
    cpu:int=20000       # LAN9252 process interface, kHz
    polls:int=1
    delay:int=1500      # combined traversal per station
    busy:int=0          # large blocking data frame on each path
    retry:int=0
    switches:int=1
    harness:int=800     # one transmission and PHY allowance in ns
    ports:int=1         # independently active local data engines


BASE=Timing()
TIMES=[BASE,replace(BASE,name='occupied',busy=1),replace(BASE,name='burst',busy=3),
   replace(BASE,name='slow',start=50000,sample=40000,route=8000,convert=30000,
       receive=50000,finalize=40000,gap=3000,polls=3,delay=4000,harness=1500),
   replace(BASE,name='serial_half',spi=5250,cpu=10000),
   replace(BASE,name='serial_double',spi=21000),
   replace(BASE,name='two_lanes',ports=2),
   replace(BASE,name='retry',retry=1),
   replace(BASE,name='cascade',switches=2),
   replace(BASE,name='loaded',switches=2,busy=1,start=50000,sample=40000,route=8000,
           convert=30000,receive=50000,finalize=40000,gap=3000,polls=3,delay=4000,
           harness=1500,retry=1)]
# The 16-byte header includes session and outer check. Pressure requests
# another frozen stream. Deterministic admission refuses the surplus.
LOGS={'off':(0,0,0),'small':(48,1,1),'half':(88,2,1),'raw':(88,1,1),'flood':(88,1,8)}


def ns(size,rate):return (8000*size+rate-1)//rate


def net(payload):
    check(0<=payload<=1472,'UDP envelope')
    return max(84,70+payload)


def link(n,t):return (8000000*(n+4)+t.spi-1)//t.spi+3000


def scan(m,g,t):
    # Separate selects and a hardware-timed exchange. Each lane serves an
    # equal share or takes one extra turn. Per-lane buffers are independent.
    return (m+min(t.ports,g)-1)//min(t.ports,g)


def count(g,mode):
    n,k,_=LOGS[mode]
    return (g+k-1)//k if n else 0


def summary(kind,axes,g,mode,t,masters,cmd,feed,states,history,last,**kwargs):
    check(len(cmd)==axes and len(feed)==axes,'individual deadlines')
    size,div,pressure=LOGS[mode]
    qty=count(g,mode)*axes//g
    offered=qty*pressure
    check((not qty)==(history==0),'missing response')
    motion=max(cmd)<=ADMIT and states<=MS
    take=motion and history<=MS and last<=MS
    # Need all phases to drain before the next epoch. A missed budget
    # requires recalculation with fewer logs, never spill into motion.
    row=dict(kind=kind,axes=axes,g=g,scenario=t.name,log=mode,masters=masters,
          locations=axes//g,active=min(t.ports,g) if not kind.startswith('fd')else 0,
          payload=qty*size,requested=offered,discarded=offered-(qty if take else 0),
          earliest=min(cmd),accepted=max(cmd),state=states,complete=history,
          resource=last,motion=int(motion),fits=int(take),**kwargs)
    lanes=[dict(axis=i+1,finish_ns=x,lead_ns=MS-x,state_ready_ns=feed[i])
           for i,x in enumerate(cmd)]
    return row,lanes


def fd(axes,g,mode,t,rate,pack=False):
    # Independent host controller per segment. Fixed ID order. No unbounded retry.
    word=lambda n:can.maximum(n)[0].ns(rate)
    frame=word(48)+t.gap
    announce=word(32)+t.gap if pack else 2*(word(16)+t.gap)
    begin=t.start+t.busy*(word(64)+t.gap)+announce
    begin+=t.retry*(frame+25000)
    cmd=[begin+(j+1)*frame+t.receive for j in range(g)]
    back=max(t.sample,begin+g*frame)
    end=back+g*frame
    q=count(g,mode)
    # Two 44-byte pieces with 4-byte fragment headers for an 88-byte envelope.
    raw=q*(2 if LOGS[mode][0]==88 else 1)
    finish=end+raw*frame
    return summary('fd'+str(rate)+('b' if pack else ''),axes,g,mode,t,axes//g,cmd*(axes//g),
           [t.sample]*axes,end+t.finalize,(finish+t.finalize if raw else 0),finish,
           up=finish-t.start,down=0,buffer=0,shift=0)


def ethernet(axes,g,mode,t,trunk):
    # Store-and-forward switch. Reserve common slots for every gateway
    # at the slowest bound. Independent TX/RX, no interleaving on a port.
    groups=axes//g
    size=net(16+48*g)
    mgmt=[128,net(96)]
    def through(words,output,rate):
        run=wordline(words,rate)
        block=t.busy*ns(MAX,rate)
        # Additional store-and-forward stages carry the same transaction.
        return (t.route+t.harness+ns(max(output,max(words)),rate)+block)*(t.switches-1)+t.route+2*t.harness+run+block
    def wordline(words,rate):return sum(ns(n,rate)for n in words)
    forward=[*mgmt,size]
    sent=wordline(forward,trunk)*groups+t.busy*ns(MAX,trunk)
    # All control messages may arrive at the slow port together. Charging the
    # whole group again bounds available pipelining between trunk and leaf.
    gate=t.start+sent+through(forward,size,100)+t.convert
    bytes_=LOGS[mode][0]
    k=count(g,mode)
    epoch=max(gate,t.sample)
    done=epoch+scan(g,g,t)*link(48,t)
    cmd=[epoch+(j//min(t.ports,g)+1)*link(48,t)+t.receive for j in range(g)]
    # ALL states precede ALL diagnostics on the trunk by schedule.
    slow=through([size,*mgmt],size,100)
    up=groups*wordline([size,*mgmt],trunk)+t.busy*ns(MAX,trunk)
    state=done+t.convert+slow+up
    log=0;end=state
    if k:
        packet_out=net(16+k*bytes_)
        back=through([packet_out],packet_out,100)
        serial=done+scan(k,g,t)*link(bytes_,t)+t.convert
        # Never start competing for a port until the reserved slots end.
        raw=groups*ns(packet_out,trunk)+t.busy*ns(MAX,trunk)
        end=max(state,serial)+back+raw
        up+=raw
        log=end+t.finalize
    return summary('star'+str(trunk),axes,g,mode,t,1,cmd*groups,[t.sample]*axes,
      state+t.finalize,log,end,up=up,down=sent,buffer=0,shift=0)


def ec_chunks(regions,width):
    check(0<width<=1486,'controller block')
    while regions:
        take=min(1486//width,regions)
        yield max(84,52+take*width)
        regions-=take


def mailbox(width,t):
    bursts=(width+63)//64
    regs=3+bursts*t.polls
    clocks=8*(width+bursts*3+regs*7)
    return (clocks*1000000+t.cpu-1)//t.cpu+(bursts+regs)*1000


def ethercat(axes,g,mode,t,masters,lag=False):
    # Isolated masters. Clock, separate writes and reads plus management.
    # All stations wait for the last datagram's return time before processing.
    groups=axes//(g*masters)
    check(axes==groups*g*masters and groups>0,'split')
    k=count(g,mode)
    bytes_=LOGS[mode][0]
    block=48*g
    mem=3*(2*block+bytes_*k+64)
    check(mem<=4096,'process storage')
    traverse=groups*t.delay
    command=sum(ns(n,100)for n in ec_chunks(groups,block))
    health=sum(ns(n,100)for n in ec_chunks(groups,32))
    before=ns(84,100)+health+t.busy*ns(MAX,100)
    begin=t.start+before+command
    snap=t.sample+scan(g,g,t)*link(48,t)
    available=snap+t.convert+mailbox(block,t)
    # State upload and then command fetch on the same PDI. Separate local
    # endpoint serial engine must finish its work by command launch.
    start=max(begin+traverse,available)+mailbox(block,t)+t.convert
    delivered=start+scan(g,g,t)*link(48,t)
    cmd=[start+(j//min(t.ports,g)+1)*link(48,t)+t.receive for j in range(g)]
    state=max(available,begin)+command+traverse
    # Charge both 32-byte management blocks on the wire. Their separate
    # PDI operations use the idle service while axis commands are in flight.
    admin=2*mailbox(32,t)+t.convert
    ready=max(state,start+admin)+health+traverse
    # Management memory consumes separate time. Combining its fields
    # with the cyclic input/output maps still needs actual ESC configuration.
    used=before+2*command+health
    log=0;end=max(ready,delivered)
    rollover=0
    if k:
        step=link(bytes_,t)
        # Read as many *previous period* frames as fit before command slot.
        early=min(k,max(0,(start-snap)//step)*min(g,t.ports))
        captured=(snap+scan(early,g,t)*step if early==k else
                  delivered+scan(k-early,g,t)*step)
        copied=max(captured,start+admin)+t.convert+mailbox(bytes_*k,t)
        logs=sum(ns(n,100)for n in ec_chunks(groups,bytes_*k))
        if lag:
            # Hold all updates until the whole previous scan returns.
            # Permit spill into the following epoch *only* during the gap
            # before its state transfer. No wait on a log is allowed.
            done=ready+logs+traverse
            put=max(captured,start+admin,done)+t.convert+mailbox(bytes_*k,t)
            rollover=put
            end=max(done,delivered,captured,put-snap)
            log=done+t.finalize
        else:
            end=max(ready,copied)+logs+traverse
            log=end+t.finalize
        used+=logs
    return summary('staged' if lag else 'cat',axes,g,mode,t,masters,cmd*(axes//g),[t.sample]*axes,
           state+t.finalize,log,end,up=used,down=used,buffer=mem,shift=rollover)


def arrangement(kind,axes,g,mode,t):
    check(axes in (24,48) and mode in LOGS and g in (1,2,4,8) and axes%g==0,
          'topology')
    if kind in ('fd2','fd5'):return fd(axes,g,mode,t,int(kind[-1]))
    if kind=='fd5b':return fd(axes,g,mode,t,5,True)
    if kind in ('star100','star1000'):return ethernet(axes,g,mode,t,int(kind[4:]))
    if kind in ('cat1','cat2','cat3'):return ethercat(axes,g,mode,t,int(kind[3:]))
    if kind in ('pipe1','pipe2'):return ethercat(axes,g,mode,t,int(kind[-1]),True)
    raise ValueError(kind)


def test_range():
    for axes in (24,48):
        for name in ('fd2','fd5','fd5b','star1000','star100','cat1','cat2','cat3','pipe1','pipe2'):
            for g in (1,2,4,8):
                if name.startswith(('pipe','cat')) and axes%(g*int(name[-1])):continue
                for t in TIMES:
                    if name.startswith('fd'):
                        if t.name in ('two_lanes','cascade','serial_half','serial_double'):continue
                    elif t.name=='retry':continue
                    if name.startswith(('cat','pipe')) and t.name=='cascade':continue
                    yield axes,name,g,t


def run(record=False):
    data=[];delivery=[];missing=[]
    for axes,name,g,t in test_range():
        fixed=None
        for mode in LOGS:
            if name.startswith(('cat','pipe')) and 3*(96*g+64+count(g,mode)*LOGS[mode][0])>4096:
                missing.append(dict(axes=axes,topology=name,g=g,scenario=t.name,mode=mode,
                               reason='process buffers exceed 4096 bytes'))
                continue
            row,plan=arrangement(name,axes,g,mode,t)
            if not fixed:fixed=(plan,row['state'])
            check(fixed==(plan,row['state']),'diagnostics changed delivery')
            data.append(dict(topology=name,**row))
            if g in (2,4) and mode=='raw' and t.name in ('reserved','slow','occupied','loaded','cascade'):
                delivery.extend(dict(topology=name,axes=axes,g=g,scenario=t.name,**s) for s in plan)
    check(len(data)>500 and missing,'coverage')
    output=cc.write('regions',[('all',data,False),('appointments',delivery,True),
                                ('unsupported',missing,False)],record)
    receipt('regions',INPUTS,dict(cases=len(data),unsupported=len(missing),
       controls=[asdict(t)for t in TIMES],offers=LOGS,results_pass=sum(u['fits']for u in data)),
       record,output)
    print(len(data),len(missing))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
