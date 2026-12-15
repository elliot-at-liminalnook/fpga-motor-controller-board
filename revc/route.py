"""Schedule, interrupt and manually restart individual motor queues."""
import argparse
import dataclasses as dc
from collections import Counter,defaultdict
import math
import subprocess as sp
from . import messages as m
from .held import HERE,WORK,EVIDENCE,need,data_hash,canonical,digest
from .baseline import save,tab,rounded


BASE=4294963000  # cross the low 32-bit wrap during the first trajectory
LOCAL=120000
TICK=50
SESSION=0x800000002
STATES=('blocked','waiting','tracking','fallback')
CAUSES=('initial','clear','stop','power','sensor','support','clock','deadline','expired','gap','continuity')
ADMIT=('ok','type','authority','epoch','order','late','early','range','capacity','path','integrity')
HEALTH=63
PRESS=128
RESET=256
HALT=64


@dc.dataclass
class Run:
    name:str
    mode:int=1
    loss:int=0
    axis:int=1
    end:int=14000
    watermark:int=SESSION-1
    manual:tuple=(100,)
    changes:dict=dc.field(default_factory=dict)
    deliveries:dict=dc.field(default_factory=lambda:defaultdict(list))

    def frame(self,n,**kw):
        # A constant acceleration of 100 rad/s² gives 50 n² microradians
        # at n milliseconds. The other modes share the torque ramp.
        when=BASE+3000+1000*n
        x=self.mode
        p=50*n*n if x>=3 else 0
        v=100000*n if x>=2 else 0
        result=m.Packet(1,self.axis,x,1,SESSION,n+1,when,
                        (p,v,10000*n,32768 if x>=3 else 0,16384 if x>=2 else 0))
        return dc.replace(result,**kw)

    def send(self,at,packet):
        need(0<=at<=self.end,'Delivery outside trial')
        self.deliveries[at//TICK*TICK].append((at%TICK,packet if type(packet)==bytes else packet.encode()))

    def regular(self,stop=6,skip=()):
        for n in range(stop):
            if n not in skip:self.send(1250+1000*n,self.frame(n))
        return self

    def write(self):
        lines=[f'{self.name} {self.axis} {self.mode} {self.loss} {self.end//TICK+1} {self.watermark}']
        active={}
        for t in range(0,self.end+1,TICK):
            active.update(self.changes.get(t,{}))
            state=active.get('bits',HEALTH)
            if t in self.manual:state|=PRESS
            master=active.get('frozen',BASE+t+active.get('step',0))
            obs=active.get('measured',0.)
            local=LOCAL+t+active.get('local',0)
            session=active.get('session',SESSION)
            sent=sorted(self.deliveries.get(t,[]),key=lambda item:item[0])
            text=' '.join(f'{offset} {packet.hex()}' for offset,packet in sent)
            lines.append(f'{master} {local} {session} {state} {obs} {len(sent)} {text}')
        return '\n'.join(lines)+'\n'


def jobs():
    for mode in range(1,5):
        for loss in range(3):
            j=Run(f'drop_{mode}_{loss}',mode,loss,end=32500).regular()
            if loss==2:j.changes[7900]=dict(measured=.001)
            yield j
    # Precedence of fault vs commit, including during a fallback.
    for cut in (3000,8000,11000,11500):
        for name,bits in (('stop',HEALTH|HALT),('power',HEALTH^8),('support',HEALTH^16),
                          ('sensor',HEALTH^4),('proof',HEALTH^2),('identity',HEALTH^1)):
            r=Run(f'{name}_{cut}',loss=2).regular()
            r.changes={cut:dict(bits=bits),cut+100:dict(bits=HEALTH)}
            yield r
    for disruption,effect in (
         ('time_invalid',dict(bits=HEALTH^32)),('time_stall',dict(frozen=BASE+4950)),
         ('time_skip',dict(step=50)),('time_reverse',dict(step=-150)),
         ('local_stall',dict(local=-50)),('local_slow',dict(local=-2)),('local_fast',dict(local=2)),
         ('session_change',dict(session=SESSION+1)),('position',dict(measured=8.1)),
         ('reset',dict(bits=HEALTH|RESET))):
        r=Run(disruption,loss=2,manual=(100,6000)).regular()
        r.changes={5000:effect}
        if disruption=='reset':r.changes[5050]=dict(bits=HEALTH)
        yield r
    for n in (1,2,3):
        yield Run(f'skip_{n}',loss=0).regular(8,range(2,2+n))
    r=Run('stationary_gap',mode=3)
    for i in (0,1,3,4):
        r.send(1250+1000*i,r.frame(i,data=(0 if i<3 else 30,0,0,32000,3000)))
    yield r
    for kind in ('old','new','held','stale','automatic'):
        r=Run('restart_'+kind,manual=(100,7050) if kind!='automatic' else (100,)).regular(3)
        next_session=SESSION+int(kind!='old')
        r.changes={5000:dict(bits=HEALTH|HALT),5100:dict(bits=HEALTH,session=next_session)}
        if kind=='held':
            r.changes[5000]['bits']|=PRESS
            r.changes[5100]['bits']|=PRESS
        r.send(8250,r.frame(7,session=SESSION if kind=='stale' else next_session,
                            count=1,data=(0,0,0,0,0)))
        yield r
    r=Run('never_armed',manual=()).regular()
    yield r
    r=Run('pre_restart',manual=(1200,))
    r.send(1250,r.frame(0))
    yield r
    r=Run('edge_window')
    r.send(999,r.frame(0))
    r.send(1000,r.frame(0))
    r.send(2950,r.frame(1))
    r.send(3951,r.frame(2))
    yield r
    r=Run('repeated').regular(2)
    for at in range(3000,10000,500):r.send(at,r.frame(1))
    yield r
    for mode in (1,2,3,4):
        r=Run('wrong_'+str(mode),mode).regular(1)
        x=r.frame(1)
        send=lambda obj:r.send(2250,obj)
        send(dc.replace(x,session=SESSION-1))
        send(dc.replace(x,profile=2))
        send(dc.replace(x,axis=2))
        send(dc.replace(x,flags=mode%4+1))
        send(dc.replace(x,time=x.time+1))
        send(dc.replace(x,data=(0,0,32000001,0,0)))
        send(dc.replace(x,count=1))
        send(dc.replace(x,time=x.time-1000))
        send(dc.replace(x,data=(0,0,2000000,x.data[3],x.data[4])))
        bad=bytearray(x.encode());bad[30]^=1
        send(bytes(bad))
        send(x)
        yield r
    r=Run('continuity',mode=3)
    r.send(1250,r.frame(0,data=(10001,0,0,32768,16384)))
    yield r
    for name,position,velocity in (('acceleration',51,0),('rate',0,20000001),
                                   ('travel',8000001,0)):
        r=Run('bound_'+name,mode=3).regular(1)
        r.send(2250,r.frame(1,data=(position,velocity,0,32768,16384)))
        yield r
    r=Run('count_end')
    r.send(1250,r.frame(0,count=0xffffffff))
    r.send(2250,r.frame(1,count=1))
    yield r
    for axis in (1,2):
        r=Run('shared_'+str(axis),axis=axis,end=24500)
        for k in range(20):
            for who in (1,2):
                if who==1 and k>5:continue
                r.send(1250+1000*k,dc.replace(r.frame(k),axis=who))
            report=m.Packet(2,1,m.ESTIMATE,1,SESSION,k,BASE+1000*k,(0,0,100,123,10))
            r.send(1300+1000*k,report)
            r.send(1400+1000*k,m.Packet(4,1,0,1,SESSION,k+1,BASE+1000*k,(16,0)))
        yield r


@dc.dataclass(frozen=True)
class Observation:
    state:str
    why:str
    highest:int
    count:int
    support:bool
    enabled:bool
    applied:int
    q:float
    w:float
    tau:float
    kp:float
    kd:float
    messages:tuple


def read_line(name,i,line):
    label,frame,state,why,highest,used,support,enabled,count,*values=line.split()
    data=tuple(map(float,values[:5]))
    result=tuple(ADMIT[int(x)] for x in values[6:])
    need(name==label and i==int(frame) and len(result)==int(values[5]) and
         all(math.isfinite(x) for x in data),'Trace alignment')
    return Observation(STATES[int(state)],CAUSES[int(why)],int(highest),int(used),
              bool(int(support)),bool(int(enabled)),int(count),*data,result)


def run(items,compiled=None):
    exe,meta=compiled or m.compiled('route')
    data=''.join(r.write() for r in items)
    output=sp.check_output([str(exe)],text=True,input=data,cwd=WORK,timeout=25)
    lines=iter(output.splitlines())
    traces={}
    for r in items:
        track={t:read_line(r.name,t//TICK,next(lines)) for t in range(0,r.end+1,TICK)}
        for t,q in track.items():
            need(len(q.messages)==len(r.deliveries.get(t,())) and q.count<=4,'Missing packet')
            need(q.enabled==(q.state in ('tracking','fallback')),'Command enable')
            if not q.enabled:need(not any((q.q,q.w,q.tau,q.kp,q.kd,q.applied)),'Retained output')
            need(abs(q.q)<=8. and abs(q.w)<=20. and abs(q.tau)<=32.,'Bounds')
        traces[r.name]=track
    need(next(lines,None) is None and len(traces)==len(items),'Job collision')
    meta.update(inputs=data_hash(data.encode()),trace=data_hash(output.encode()),
                samples=sum(map(len,traces.values())),program=digest(HERE/'route.py'),
                encoder=digest(HERE/'messages.py'))
    return traces,meta


def summary(r,track):
    changes=Counter(k for q in track.values() for k in q.messages)
    def first(pred,start=0):
        return next((t for t,x in track.items() if t>=start and pred(x)),-1)
    live=first(lambda x:x.enabled)
    stop=first(lambda x:x.state=='blocked',max(100,live)) if live!=-1 else -1
    actions=[t for t,x in track.items() if x.state=='tracking']
    loss=first(lambda x:x.state=='fallback')
    return rounded(dict(job=r.name,mode=r.mode,reaction=('release','damp','hold')[r.loss],
            first_us=live,last_tracking_us=max(actions,default=-1),
            fallback_us=loss,blocked_us=stop,last_cause=track[r.end].why,
            accepted=changes['ok'],rejected=sum(changes.values())-changes['ok'],
            max_depth=max(x.count for x in track.values()),peak_rad=max(abs(x.q) for x in track.values()),
            peak_speed=max(abs(x.w) for x in track.values()),peak_Nm=max(abs(x.tau) for x in track.values())))


def check(traces):
    def at(name,t):return traces[name][t]
    def silent(name,start=0):
        need(all(not v.enabled for t,v in traces[name].items() if t>=start),'Output retained '+name)
    def reply(name):
        return [r for v in traces[name].values() for r in v.messages]
    for m_ in range(1,5):
        for loss in range(3):
            name=f'drop_{m_}_{loss}'
            sample=traces[name]
            end=8050 if m_>=3 else 11000
            for t,r in sample.items():
                if 3000<=t<end:
                    k=min((t-3000)*.001,5.)
                    want=[.00005*k*k if m_>=3 else 0.,.1*k if m_>=2 else 0.,.01*k]
                    need(r.state=='tracking' and r.applied==1+math.floor(k) and
                         max(abs(a-b) for a,b in zip(want,(r.q,r.w,r.tau)))<2.e-12,'Motion interpolation')
                    need(abs(r.kp-(150*32768/65535 if m_>=3 else 0.))<1e-10 and
                         abs(r.kd-(5*16384/65535 if m_>=2 else 0.))<1e-10,'Gain conversion')
                elif end<=t<end+20000 and loss:
                    need(r.state=='fallback' and r.support==(loss==2) and
                         (r.q,r.w,r.tau,r.kp,r.kd)==((.001 if loss==2 else 0.),0.,0.,
                                                     (150. if loss==2 else 0.),5.),'Fallback error')
                else:need(not r.enabled,'Early or late motion')
        need(reply('wrong_'+str(m_))=='ok epoch type type type early range order order path integrity ok'.split(),
             'Packet priority')
    for cut in (3000,8000,11000,11500):
        for kind in ('stop','power','support','sensor','proof','identity'):
            name=f'{kind}_{cut}'
            silent(name,cut)
            need(at(name,cut).why==(kind if kind in ('sensor','power','support') else 'stop') and
                 not at(name,cut).count,'Lost stop precedence')
    for k in ('time_invalid','time_stall','time_skip','time_reverse'):
        need(at(k,5000).state=='fallback' and at(k,5000).why=='clock' and
             all(q.state=='fallback' for t,q in traces[k].items() if t>=5000),'Clock handoff')
    for k in ('local_stall','local_slow','local_fast','session_change','position','reset'):
        silent(k,5000)
    for k in ('restart_old','restart_held','restart_automatic','restart_stale'):
        silent(k,5000)
    need(at('restart_new',9950).state=='waiting' and at('restart_new',10000).enabled and
         at('restart_new',10000).highest==SESSION+1,'Fresh restart lost')
    silent('never_armed')
    silent('pre_restart')
    silent('continuity')
    need(at('continuity',3000).why=='continuity','Initial position jump')
    need(reply('edge_window')==['early','ok','ok','late'],'Horizon off by one')
    need(reply('repeated')==['ok']*2+['order']*8+['authority']*6,'Repeat')
    silent('repeated',7000)
    need(reply('count_end')==['ok','order'],'Counter reuse')
    need(reply('bound_acceleration')==['ok','path'] and
         reply('bound_travel')==reply('bound_rate')==['ok','range'],'Limits')
    need(at('skip_1',6000).applied==4,'One lost stationary update')
    for name in ('skip_2','skip_3'):silent(name,7000)
    path=traces['stationary_gap']
    need(path[5000].q==0 and abs(path[5500].q-.000015)<1e-12 and
         abs(path[5500].w-.045)<1e-12 and abs(path[6000].q-.00003)<1e-12,'Jump over missing knot')
    need(at('shared_1',10950).applied==6 and at('shared_2',24500).applied==20,'Cross-axis use')
    silent('shared_1',11000)
    need(all(v.enabled for t,v in traces['shared_2'].items() if t>=3000),'Unrelated timeout')


def verify(record=False):
    items=list(jobs())
    traces,meta=run(items)
    need(len(traces)==70,'Coverage')
    check(traces)
    out=[summary(j,traces[j.name]) for j in items]
    frames=[]
    for name,track in traces.items():
        if name not in ('stationary_gap','shared_1','shared_2','drop_4_2','restart_new','restart_held',
                        'time_skip','wrong_3','stop_8000'):continue
        for at,r in track.items():
            if at%500 and not r.messages and r.state==track[at-TICK].state:continue
            frames.append(rounded(dict(job=name,t_us=at,**{**dc.asdict(r),'messages':' '.join(r.messages)})))
    meta.update(table=data_hash(tab(out).encode()),review=data_hash(tab(frames).encode()),
          decisions=Counter(y for x in traces.values() for v in x.values() for y in v.messages))
    save(EVIDENCE/'route.csv',tab(out),record)
    save(EVIDENCE/'route-trace.csv',tab(frames),record)
    save(EVIDENCE/'route.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
