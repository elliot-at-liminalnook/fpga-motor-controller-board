"""One-cycle communication budgets. Integer ns, rounded against the deadline."""
from dataclasses import dataclass
from . import bus_time as can
from .held import need


def up(n,d):
    need(type(n)==type(d)==int and n>=0 and d>0,'Serialization units')
    return (n+d-1)//d


MS=1_000_000
# D-C51, with an additional 5 us for relative clock error.
READY=945_000
# Ethernet IP/UDP VLAN, header of our own, maximum tagged wire span.
UDP,META,MAX_ETH=70,16,1542
DATA=can.msg.LENGTH[1]
need(DATA==can.msg.LENGTH[2]==48,'Update command and state sizes together')


@dataclass(frozen=True)
class Scenario:
    name:str='isolated'
    # Intentional single-cycle stressors, not device bounds.
    release:int=20_000
    switch:int=4_000
    gateway:int=12_000
    sample:int=20_000
    check:int=25_000
    finish:int=20_000
    handoff:int=1_000
    block:int=0
    retry:int=0
    loop:int=1_500
    poll:int=1
    spi_kHz:int=10_500
    pdi_kHz:int=20_000


STRESS=(Scenario(),Scenario('occupied',block=1),Scenario('retry',retry=1),
        Scenario('slow',release=50_000,switch=8_000,gateway=30_000,sample=40_000,
                 check=50_000,finish=40_000,handoff=3_000,loop=4_000,poll=3),
        Scenario('burst',block=4,release=50_000,retry=1),
        Scenario('slow_serial',spi_kHz=5_250,pdi_kHz=10_000))


def wire(octets,mbit):
    return up(octets*8000,mbit)


def udp(payload):
    # Includes preamble and inter-frame gap.
    need(type(payload)==int and 0<=payload<=1472,'Unfragmented IPv4 payload')
    return max(84,UDP+payload)


def blocking(rate,s):
    return s.block*wire(MAX_ETH,rate)


def serial(length,s):
    # Additional 4-byte transport prefix. Exchange state and command together
    # where the topology permits. One timed select per motor.
    return up((length+4)*8_000_000,s.spi_kHz)+3000


def frame(n,rate,wide=False):
    return can.maximum(n,wide)[0].ns(rate)


def retry(n,rate,s,wide=False):
    return s.retry*(frame(n,rate,wide)+25_000)


def diag_count(axes,div):
    # A divided stream rotates the assigned motors on successive cycles.
    need(div in (0,1,2) and (not div or axes%div==0),'Unbalanced diagnostic rate')
    return axes//div if div else 0


@dataclass(frozen=True)
class Local:
    approved:int
    state:int
    recorder:int
    free:int


def local(backend,g,div,received,s):
    """One gateway or endpoint. Finish times for the last motor in the group."""
    k=diag_count(g,div)
    if backend=='logic':
        return Local(received+s.check,s.sample,s.sample if k else 0,0)
    ready=received+s.gateway
    if backend=='serial':
        service=serial(DATA,s)
        end=max(ready,s.sample)+g*service
        done=end+k*service
        return Local(end+s.check,end,done if k else 0,done)
    if backend.startswith('can'):
        # Each region has a separate motion link per two motors. The local
        # sync packet uses the already-disciplined gateway's timer at t=0.
        need(g%2==0,'Pair count')
        rate=int(backend[3:])
        unit=frame(DATA,rate)+s.handoff
        start=max(ready,frame(META,rate)+s.handoff)
        last=start+2*unit+retry(DATA,rate,s)
        state=max(last,s.sample)+2*unit
        done=state+diag_count(2,div)*unit
        return Local(last+s.check,state,done if k else 0,done)
    raise ValueError(backend)


def endpoint(axes,g):
    need(type(axes)==type(g)==int and axes>=g>0 and axes%g==0,'Group count')
    return axes//g


@dataclass(frozen=True)
class Result:
    command:int
    state:int
    diag:int
    next_free:int
    down:int
    up:int
    first:int
    stamp:int

    def slack(self):
        return min(READY-self.command,MS-self.state,MS-self.diag,MS-self.next_free)


def direct(axes,g,div,rate,s):
    # Dedicated host ports and independent parallel channel engines.
    endpoint(axes,g)
    count=diag_count(g,div)
    turn=frame(DATA,rate)+s.handoff
    beacon=frame(META,rate)+s.handoff
    stamp=max(s.release,beacon)
    first=stamp+turn+s.check
    sent=stamp+g*turn+retry(DATA,rate,s)
    state=max(sent,s.sample)+g*turn
    ready=state+count*turn
    return Result(sent+s.check,state+s.finish,ready+s.finish if count else 0,ready,
                  beacon+(2*g+count)*turn,0,first,beacon)


def merge(jobs,rate,s):
    """Work-conserving single port, control first after the current packet.

    Jobs are (release, role, index, length). When a queue drains the
    'occupied' fixture inserts a full packet just before the next release.
    """
    pending=list(jobs)
    t=0
    stamps={}
    while pending:
        if all(j[0]>t for j in pending):
            t=min(j[0] for j in pending)+blocking(rate,s)
        j=min((x for x in pending if x[0]<=t),key=lambda x:(x[1],x[0],x[2]))
        pending.remove(j)
        t+=wire(j[3],rate)
        need((j[1],j[2]) not in stamps,'Duplicate output')
        stamps[j[1],j[2]]=t
    return stamps


def spread(axes,g,div,trunk,backend,s):
    """One tagged multicast time packet followed by one command per group."""
    groups=endpoint(axes,g)
    count=diag_count(g,div)
    sync=udp(META)
    app=udp(META+g*DATA)
    debug=udp(META+count*DATA) if count else 0
    core_wait=blocking(trunk,s)
    edge_wait=blocking(100,s)
    master=s.release+core_wait+wire(sync,trunk)
    beacon=master+s.switch+edge_wait+wire(sync,100)
    up_jobs=[]
    ends=[]
    for i in range(groups):
        master+=wire(app,trunk)
        # Store the full frame before forwarding. Allow another blocking
        # packet at the edge only if its queue can drain after the beacon.
        born=master+s.switch
        delivery=max(beacon,born+(edge_wait if born>beacon else 0))+wire(app,100)
        x=local(backend,g,div,delivery,s)
        ends.append(x)
        ret=x.state+s.gateway+edge_wait+wire(app,100)
        up_jobs.append((ret+s.switch,0,i,app))
        if count:
            diag=x.recorder+s.gateway
            ret=max(ret,diag+(edge_wait if diag>ret else 0))+wire(debug,100)
            up_jobs.append((ret+s.switch,1,i,debug))
    arrivals=merge(up_jobs,trunk,s)
    last=max(arrivals[0,i] for i in range(groups))+s.finish
    log=max(arrivals[1,i] for i in range(groups))+s.finish if count else 0
    # Even if the last group is late, all other ready traffic drains in
    # at most one additional blocker and a full burst of our own frames.
    demand=groups*(wire(app,trunk)+wire(debug,trunk))
    need(max(arrivals.values())<=max(j[0] for j in up_jobs)+core_wait+demand,'Trunk bound')
    return Result(max(x.approved for x in ends),last,log,
                  max(master,max(arrivals.values()),max(x.free for x in ends)),
                  wire(sync,trunk)+groups*wire(app,trunk),demand,
                  min(x.approved for x in ends),beacon)


def drain(items,wait):
    """Latest completion, using the jobs' individual latest release times.

    At the start of the last continuously busy interval at most one blocker
    remains. Each still-unserved job has its release bound at or after that
    start. Maximize over that suffix, including equal-time arrivals.
    """
    finish=0
    for t,duration in sorted(items):
        finish=max(t+wait,finish)+duration
    return finish


def cover(axes,g,div,trunk,backend,s):
    """Envelope independent of the order and phasing of the ready messages.

    Assume a highest-priority run cannot be interrupted except by traffic
    already on the wire or the limited train of blockers in this fixture.
    """
    groups=endpoint(axes,g)
    count=diag_count(g,div)
    sync=udp(META)
    app=udp(META+g*DATA)
    debug=udp(META+count*DATA) if count else 0
    core_wait=blocking(trunk,s)
    edge_wait=blocking(100,s)
    master=s.release+core_wait+wire(sync,trunk)
    beacon=master+s.switch+edge_wait+wire(sync,100)
    state_jobs=[]
    trace_jobs=[]
    for group in range(groups):
        master+=wire(app,trunk)
        delivery=max(beacon,master+s.switch+edge_wait)+wire(app,100)
        x=local(backend,g,div,delivery,s)
        ret=x.state+s.gateway+edge_wait+wire(app,100)
        state_jobs.append((ret+s.switch,wire(app,trunk)))
        if count:
            end=max(ret,x.recorder+s.gateway+edge_wait)+wire(debug,100)
            trace_jobs.append((end+s.switch,wire(debug,trunk)))
    demand=groups*(wire(app,trunk)+wire(debug,trunk))
    # A queued state can be held by a diagnostic that already started.
    earlier=max(core_wait,wire(debug,trunk))
    done=drain(state_jobs+trace_jobs,core_wait)
    states=min(done,drain(state_jobs,earlier))
    return Result(x.approved,states+s.finish,done+s.finish if count else 0,max(master,x.free,done),
                  wire(sync,trunk)+groups*wire(app,trunk),demand,0,beacon)


def process(bytes_,s):
    """LAN9252 serial port. Aligned transfer, FIFO available in full chunks."""
    need(bytes_>0 and bytes_%4==0 and s.poll>0,'Unaligned process access')
    pieces=up(bytes_,64)
    # 2 setup registers, one or more status reads per FIFO burst,
    # one completion check. Include 3 bytes per serial command.
    registers=3+s.poll*pieces
    octets=7*registers+3*pieces+bytes_
    gaps=registers+pieces
    return up(octets*8_000_000,s.pdi_kHz)+gaps*1000


def datagrams(groups,chunk):
    """One command per packet. Do not split a group's input or output block."""
    need(type(chunk)==int and 0<chunk<=1486 and groups>=0,'EtherCAT datagram size')
    while groups:
        k=min(groups,1486//chunk)
        yield max(84,52+k*chunk)
        groups-=k


def chain(axes,g,div,strings,backend,s):
    """Split EtherCAT writes and reads. Dedicated 100 Mbps master per string."""
    need(0<strings<=endpoint(axes,g),'Number of strings')
    groups=up(axes//g,strings)
    need(backend in ('logic','serial','overlap'),'Local EtherCAT interface')
    count=diag_count(g,div)
    extra=serial(DATA,s) if backend!='logic' else 0
    block=g*DATA
    # Output plus combined input state and circular record. Two logical
    # input areas allow separate reads in this experimental schedule.
    need(3*(2*block+count*DATA)<=4096,'Controller memory for triple buffers')
    writes=list(datagrams(groups,block))
    logs=list(datagrams(groups,count*DATA)) if count else []
    transfer=sum(wire(n,100) for n in writes)
    history=sum(wire(n,100) for n in logs)
    clock=wire(84,100)
    prop=groups*s.loop
    # Transmit commands first. Every node waits for a whole frame.
    # State upload and collection are scheduled before command extraction.
    master=s.release+clock+transfer
    sensor=s.sample+g*extra+s.gateway+process(block,s)
    def accepted(frame_return):
        return max(sensor,frame_return)+process(block,s)+s.gateway+g*extra
    first=accepted(s.release+clock+wire(writes[0],100)+prop)+s.check
    command=accepted(master+prop)
    parallel=max(master,sensor)+transfer
    state=parallel+prop+s.finish
    log=0
    if count:
        captured=command+count*extra
        if backend=='overlap':
            # Fixed command slots for all endpoints. Two independent serial
            # engines let the gateway collect records while the EtherCAT
            # controller handles its own memory. Never await a late log.
            first=command+s.check
            slot_start=command-g*extra
            scan_end=s.sample+g*extra
            early=min(count,(slot_start-scan_end)//extra)
            need(0<=early<=count and scan_end+early*extra<=slot_start,'Record slot interference')
            captured=(scan_end+early*extra if early==count else command+(count-early)*extra)
            captured=max(captured,slot_start)
        copied=captured+s.gateway+process(count*DATA,s)
        parallel=max(parallel,copied)+history
        log=parallel+prop+s.finish
    # Every outgoing byte returns on the independent full-duplex direction.
    return Result(command+s.check,state,log,max(command,parallel+prop),
                  2*transfer+history+clock,2*transfer+history+clock,first,s.release+clock+prop)


def native(axes,g,width,s):
    """Serialized request and response fixture. Missing turnaround is a free input."""
    endpoint(axes,g)
    ask,answer=can.moteus(width)
    unit=frame(ask,5,True)+frame(answer,5,True)+2*s.handoff
    base=s.release+g*unit+retry(ask,5,s,True)+s.finish
    return dict(bits=width*8,axes=axes,group=g,ports=axes//g,stress=s.name,
                ask=ask,reply=answer,wire_ns=unit,complete_without_turn_ns=base,
                room_per_reply_ns=(MS-base)//g)


def power(axes,g,stride,rate,s,intent='single'):
    """One monitor permission per motor each ms plus staggered battery traffic.

    Receipts have their own reserved slots in later cycles. No new current
    allocation until independent confirmation of the old release.
    """
    endpoint(axes,g)
    need(g%stride==0,'Uneven power service')
    duration=frame(32,rate)+s.handoff
    offers=g//stride
    need(intent in ('none','single','combined'),'Missing monitor traffic model')
    size=48 if intent=='combined' else 32
    sends={'none':0,'single':g,'combined':up(g,4)}[intent]
    time=max(s.release,frame(META,rate)+s.handoff)
    granted=time+sends*(frame(size,rate)+s.handoff)+retry(size,rate,s)
    check=granted+s.check if sends else 0
    end=granted+2*offers*duration+s.finish
    return dict(axes=axes,group=g,ports=axes//g,stress=s.name,Mbps=rate,
        format=intent,packets=sends,battery_period_ms=stride,offers=offers,receipts=offers,
        signed_ready_ns=check,last_ns=end,slack_ns=min(READY-check,MS-end))


def schedules(axes,div,s):
    for g in (2,3,4):
        if div and g%div:continue
        for rate in (2,4,5):
            value=direct(axes,g,div,rate,s)
            yield 'direct',g,axes//g,rate,'can'+str(rate),g,value,value
    for g in (2,4):
        for trunk in (100,1000):
            for name in ('logic','serial','can2','can4','can5'):
                a=spread(axes,g,div,trunk,name,s)
                b=cover(axes,g,div,trunk,name,s)
                need(all(getattr(a,k)<=getattr(b,k) for k in ('command','state','diag','next_free','stamp')),
                     'Schedule outside analytic envelope')
                yield 'switched',g,1,trunk,name,g,a,b
        for strings in (1,2,4):
            for name in ('logic','serial','overlap'):
                a=chain(axes,g,div,strings,name,s)
                yield 'chain',g,strings,100,name,g*up(axes//g,strings),a,a
