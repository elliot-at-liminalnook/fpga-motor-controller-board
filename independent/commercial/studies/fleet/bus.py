"""Event-by-event model of moteus drives on CAN FD, and simpler sums for EtherCAT and CANopen.

OUR SIMULATION, fed by vendor-encoded frame sizes, vendor firmware timing from the emulator,
pi3hat timing read out of the maker's driver, and adapter delays taken from published measurements.
"""
import heapq, json, math
from pathlib import Path
import numpy as np
from .frames import time_us, payloads, arbitration_key, dlc
HERE=Path(__file__).resolve().parent; BASE=HERE.parents[1]
Q=(0.,.5,.9,.99,1.)
def _rows(p): return [json.loads(x) for x in p.read_text().splitlines()]
class Drive:
    """Delays of one moteus board at its default rate, drawn from the emulator's five stored quantiles."""
    def __init__(s,board='c1'):
        r=next(x for x in _rows(BASE/'emulator/results/latency.jsonl') if x['firmware']=='pinned' and x['pwm_arg']==0 and x['board']=='moteus-'+board)
        g=lambda k:[r[k][q]/170 for q in ('min','p50','p90','p99','max')]
        s.effect,s.reply=g('frame_to_duty_effect'),g('frame_to_reply')
        b=next(x for x in _rows(HERE/'results/probe.jsonl') if x['kind']=='broadcast_query' and x['board']==board and x['case']=='command_200us_before')
        h=lambda k:[b[k][q] for q in ('min','p50','p90','p99','max')]; s.breply,s.bsnap=h('query_to_reply_us'),h('snapshot_time_about_mean_us')
    @staticmethod
    def draw(q,rng,n=None): return np.interp(rng.random(n),Q,q)
class Host:
    """send/recv: adapter delay per frame, us. jitter: spread of the release instant (exponential mean).
    gap: idle time the adapter leaves after each of its own frames. usb: extra uniform wait. spi: pi3hat, every byte of every bus goes through one busy-waiting thread."""
    def __init__(s,send,recv,jitter=5.,gap=0.,usb=0.,spi=False,ports=1): s.__dict__.update(send=send,recv=recv,jitter=jitter,gap=gap,usb=usb,spi=spi,ports=ports)
# PCIe 45 us each way: Kvaser's published test of its own PCIe card. Not a PEAK figure.
# mjcanfd: delay fitted to the maker's one-drive rate (1,600 Hz) and gap to its ten-drive rate (410 Hz); the
# eight points between test the model. The PCIe gap is a guess, so designs keep 20 % of every period free.
HOSTS=dict(pcie=Host(45,45,gap=10.),mjcanfd=Host(130,130,usb=40.,gap=80.),pi3hat=Host(0,0,spi=True,ports=5))
def spi_us(n):
    """pi3hat.cc AuxSpi: hold 3+3+3+3+3 us around an address byte and n data bytes at 10 MHz."""
    return 15+.8*(1+n)

def frame_us(rng,n,ext,stuff=.25,**k):
    a,b=time_us(n,extended=ext,stuff='min',**k),time_us(n,extended=ext,**k); return a+(b-a)*stuff*2*rng.random()

def simulate(per_bus,buses,rate,pattern,host,payload='compact',board='c1',ber=0.,cycles=2000,seed=1,nominal=1e6,data=5e6,compute=100.,ids=None,record=False):
    """pattern
      wait     command+query, wait for the reply, next drive (the simplest library use)
      pipeline all command+query frames at once; replies compete for the bus
      sync     commands without reply, then ONE broadcast query that every drive answers
      react    broadcast query, replies, host computes, commands in the SAME cycle
    Returns times in us relative to each cycle start; NaN = never happened inside the run."""
    rng=np.random.default_rng(seed); d=Drive(board); T=1e6/rate; p=payloads(payload); H=HOSTS[host] if isinstance(host,str) else host
    N=per_bus*buses; eff=np.full((cycles,N),np.nan); snap=eff.copy(); back=eff.copy(); busy=np.zeros(buses); late=np.zeros(cycles,bool); retries=0
    rk=dict(nominal=nominal,data=data); perr=lambda n:1-(1-ber)**(8*dlc(n)+80)
    rel=rng.exponential(H.jitter,cycles)                                        # shared release jitter
    # when each adapter port gets each frame, relative to release
    if H.spi:
        order=[b for b in (0,2,4,1,3) if b<buses]; sp=lambda n:spi_us(3+dlc(n))
    for b in range(buses):
        r=np.random.default_rng([seed,b]); heap=[]; free=hold=0.; fifo_t=0.
        fifo=[]                                                                 # host frames in order: (ready, kind, drive, cycle)
        state=dict(k=-1); replies_seen={}
        def usb(): return r.random()*H.usb
        def push_host(t,kind,dr,k,j):
            nonlocal fifo_t
            if H.spi: t+=0; fifo_t=max(fifo_t,t)
            else: fifo_t=max(fifo_t,t)
            fifo.append((fifo_t,kind,dr,k))
        def cycle_start(k):
            t0=k*T+rel[k]
            if H.spi:
                pos=order.index(b); n=len(order); w=sp(p['command_query' if pattern in('wait','pipeline') else 'command'])
                if pattern in ('pipeline',):
                    for i in range(per_bus): push_host(t0+(i*n+pos+1)*w,'cq',i,k,i)
                elif pattern=='sync':
                    for i in range(per_bus): push_host(t0+(i*n+pos+1)*w,'c',i,k,i)
                    push_host(t0+per_bus*n*w+(pos+1)*sp(p['query']),'q',-1,k,0)
                elif pattern=='react': push_host(t0+(pos+1)*sp(p['query']),'q',-1,k,0)
                else: push_host(t0+(pos+1)*w,'cq',0,k,0)
                return
            t0+=H.send+usb()
            if pattern=='wait': push_host(t0,'cq',0,k,0)
            elif pattern=='pipeline':
                for i in range(per_bus): push_host(t0,'cq',i,k,i)
            elif pattern=='sync':
                for i in range(per_bus): push_host(t0,'c',i,k,i)
                push_host(t0,'q',-1,k,0)
            else: push_host(t0,'q',-1,k,0)
        k=0; cycle_start(0); k=1; nrep={}
        while True:
            # next start of anything
            cand=[]
            if fifo and fifo[0][0]<hold: fifo[0]=(hold,*fifo[0][1:])
            if fifo: cand.append(fifo[0][0])
            if heap: cand.append(heap[0][0])
            nxt=min(cand) if cand else math.inf
            t=max(free,nxt)
            if k<cycles and k*T<=t: cycle_start(k); k+=1; continue
            if not cand: break
            ready=[]                                                            # everyone waiting now arbitrates
            if fifo and fifo[0][0]<=t:
                _,kd,dr,kc=fifo[0]; cid=0x8000+dr+1 if kd=='cq' else dr+1 if kd=='c' else 0x807f; ready.append((arbitration_key(cid),0,None))
            tmp=[h for h in heap if h[0]<=t]
            for h in tmp: ready.append((arbitration_key((h[1]+1)<<8),1,h))
            win=min(ready,key=lambda x:x[0])
            if win[1]==0:
                _,kd,dr,kc=fifo[0]; n=p[dict(cq='command_query',c='command',q='query')[kd]]; dur=frame_us(r,n,kd!='c',**rk)
                if r.random()<perr(n): free=t+dur*r.random()+23; retries+=1; continue
                fifo.pop(0); free=t+dur; hold=free+H.gap
                if kd in('cq','c'):
                    x=free+d.draw(d.effect,r); eff[kc,b*per_bus+dr]=x-kc*T
                if kd=='cq':
                    y=free+d.draw(d.reply,r); snap[kc,b*per_bus+dr]=y-60-kc*T; heapq.heappush(heap,(y,dr,kc))
                if kd=='q':
                    for i in range(per_bus):
                        u=r.random(); y=free+np.interp(u,Q,d.breply); snap[kc,b*per_bus+i]=free+np.interp(u,Q,d.bsnap)-d.bsnap[0]-kc*T; heapq.heappush(heap,(y,i,kc))
            else:
                h=win[2]; dur=frame_us(r,p['reply'],h[1]>=7,**rk)
                if r.random()<perr(p['reply']): free=t+dur*r.random()+23; retries+=1; continue
                heap.remove(h); heapq.heapify(heap); free=t+dur; _,dr,kc=h
                got=free+(sp(6-3)/2 if H.spi else H.recv+usb()); nrep[kc]=nrep.get(kc,0)+1
                if H.spi: got+=(nrep[kc]*len(order)/2)*spi_us(5+dlc(p['reply']))*.5   # shared thread: reads of all buses interleave
                back[kc,b*per_bus+dr]=got-kc*T
                if pattern=='wait' and dr+1<per_bus: push_host(got+H.send+usb() if not H.spi else got+sp(p['command_query']),'cq',dr+1,kc,0)
                if pattern=='react' and nrep[kc]==per_bus:
                    t1=got+compute
                    for i in range(per_bus): push_host(t1+((i+1)*len(order)*sp(p['command']) if H.spi else H.send+usb()),'c',i,kc,0)
            busy[b]+=dur
    if pattern=='react':                                                       # nobody computes before every bus has answered: shift later buses
        last=np.nanmax(back,axis=1); 
        for b in range(buses):
            s=slice(b*per_bus,(b+1)*per_bus); own=np.nanmax(back[:,s],axis=1); eff[:,s]+=(last-own)[:,None]
    r=dict(T=T,effect=eff,snapshot=snap,back=back,load=float(busy.mean()/(cycles*T)),retries=retries); return r

def summary(r,pattern,skip=5):
    e,s,b,T=(r[k][skip:-skip] if k!='T' else r[k] for k in ('effect','snapshot','back','T'))
    done=np.maximum(np.nanmax(e,axis=1),np.nanmax(b,axis=1)); ok=np.isfinite(e).all(1)&np.isfinite(b).all(1)
    spread=lambda x: (np.nanmax(x,axis=1)-np.nanmin(x,axis=1))
    m=np.nanmedian(e,axis=0); mid=e-m; pc=lambda x:[int(round(float(v))) for v in np.nanpercentile(x,[50,99,100])]
    # age of the measurement a drive is acting on just before its next command lands
    loop=(e-s) if pattern=='react' else (e[1:]+T-np.nanmax(s[:-1],axis=1,keepdims=True)*0-s[:-1])
    return dict(cycle_done_us=pc(np.nanmax(b,axis=1) if pattern!='react' else done),missed_cycles=float(np.mean((np.nanmax(b,axis=1) if pattern!='react' else np.nanmax(e,axis=1))>T)),bus_load=round(r['load'],3),
        command_skew_us=pc(spread(e)),command_skew_left_after_host_correction_us=pc(spread(mid)),one_drive_jitter_rms_us=round(float(np.nanstd(mid)),1),snapshot_skew_us=pc(spread(s)),
        measurement_to_action_us=pc(loop),lost=int((~ok).sum()),retries=r['retries'])

MEASURED=dict(devices=list(range(1,11)),mjcanfd_new=[1600,1270,1000,870,750,630,570,500,450,410],mjcanfd_old=[800,500,340,260,200,160,140,120,100,90],peak_usb=[700,690,640,600,570,530,530,530,350,340])
def flat_out_hz(n,host='mjcanfd',payload='maker',trials=400):
    """Back-to-back pipelined cycles: what bandwidth_test measures."""
    r=simulate(n,1,20,'pipeline',host,payload=payload,cycles=trials); return 1e6/float(np.nanmean(np.nanmax(r['back'],axis=1)))

def ethercat(axes,rate,out_b=20,in_b=20,forward_us=1.):
    """One 100 Mbit/s line. Bytes per axis: control word, mode, position, velocity, torque and offsets.
    A frame carries at most 1,486 B of datagrams; 12 B per datagram; 38 B Ethernet overhead with preamble and gap, +2 B EtherCAT header."""
    n=axes*(out_b+in_b); frames=math.ceil(n/1470); wire=(n+frames*(12+2+38+4)+20)*8/100; t=wire+axes*forward_us
    return dict(axes=axes,rate=rate,bytes=n,frames=frames,cycle_us=round(t,1),load=round(t*rate/1e6,3),fits=t<1e6/rate)
def canopen_capacity(rate,pdo_pairs=1,sync_us=time_us(0,extended=False,fd=False)):
    """Classic CAN 1 Mbit/s, one 8-byte command and one 8-byte reply per axis plus one SYNC; all worst-case stuffed."""
    return int((1e6/rate-sync_us)//(2*pdo_pairs*time_us(8,extended=False,fd=False)))
