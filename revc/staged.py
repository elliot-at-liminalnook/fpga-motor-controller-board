"""Receive a full report, then validate three pairs of edge captures."""
from contextlib import contextmanager
from dataclasses import dataclass,fields
import argparse
import json
import math
from . import width_report as wr,alignment as al,exchange,sentry,readhead as rh
from .held import HERE,EVIDENCE,WORK,digest,data_hash,need,canonical
from .variants import unique
from .baseline import tab,save,rounded

COLUMNS=('period span edge_valid elapsed signed_u signed_v bad difference drift '
         'rx_busy rx_data edge_busy edge_data rise0 rise1 rise2 fall0 fall1 fall2 '
         'w0 w1 w2 w3 w4 w5 w6 u_word v_word t0 t1 t2').split()
FIELDS=(*rh.FIELDS,*COLUMNS)
CHANGES=('first','late','early','latest','earliest','stale','history','empty','header',
         'session','zero','shifted','overwrite','absent','old','reversed','six')
FILES=('receive_pulse.h','report_stage.c','edge_stage.c','check_timing.hpp')


def adapt(src):
    sample=src[src.index('struct PulseExperiment {'):src.index('    void capture(')]
    sample=unique(sample,'PulseClock observer{};','PhaseCheck observer{};')
    sample=unique(sample,'        for(auto& v:rig.ctrl.pending)',
                  '        observer.begin(rig.ctrl);\n        for(auto& v:rig.ctrl.pending)')
    return '#include "check_timing.hpp"\n'+sample+'''    void capture(Circuit& rig,unsigned j,const std::vector<Circuit::Event>& events) {
        observer.inspect(rig,j,events,start,ticks_per_epoch,initial,fault);
    }
};
'''


@contextmanager
def build():
    with wr.build(True) as (wd,tool,info):
        changes={}
        for p in FILES:
            path=wd/'m0'/p
            path.write_bytes((HERE/'m0'/p).read_bytes())
            changes['m0/'+p]=digest(path)
        for name,body in (
              ('m0/edge_clock.hpp',adapt((HERE/'m0/edge_clock.hpp').read_text())),
              ('m4/live.cpp',unique((wd/'m4/live.cpp').read_text(),'int observe[17]','int observe[26]'))):
            (wd/name).write_text(body)
            changes[name]=digest(wd/name)
        info['stages']=changes
        info['replaced_monitor']=info.pop('monitor')
        for binary,file in (('report','report_stage'),('edges','edge_stage')):
            info[binary]=exchange.single(wd,tool,binary,'m0/'+file+'.c',file,sentry.M0)
        tool(*wr.g.m4run.CXX,'m4/read_fixture.cpp','-l:libunicorn.so.2','-o','simulation')
        yield wd,tool,info


@dataclass(frozen=True)
class Trial(wr.Schedule):
    jitter:float=0.
    change:int=0
    issue:str='clean'

    @property
    def tag(self):
        return f't{self.jitter:g}_{self.change}_{self.issue}_'+super().tag

    def line(self):
        need(self.issue in (*CHANGES,'clean') and 0.<=self.jitter<=300. and
             abs(self.change)<=20000,'Clock perturbation')
        wire=wr.Schedule(**{f.name:getattr(self,f.name) for f in fields(wr.Schedule)})
        return unique(wire.line(),wire.trial.run.name,self.trial.run.name).rstrip()+f' {self.jitter} {self.change} {self.issue}\n'


def trials():
    for job in wr.trials():
        yield Trial(**vars(job))
    for issue in CHANGES:
        yield Trial(rh.Test('independent_'+issue,speed=6.,demand=.05),16,factor=.52,
                    jitter=100.,issue=issue)
    for s in list(al.conditions())[9:]:
        for phase in (.02,.51,.98):
            for skew in (-3.,3.):
                yield Trial(rh.Test('reference',speed=6.,demand=.05),16,skew,3.,factor=.52,
                        interval=round(50*s.f,6),phase=phase,jitter=100.)
    for ppm in (100,-100,500,-500,1000,-1000,2000,-2000,5000,-5000,10000,-10000):
        yield Trial(rh.Test('step',speed=6.,demand=.05),16,3.,3.,factor=.52,jitter=100.,change=ppm)
    for point in (3733.01,4000.99):
        yield Trial(rh.Test('guard_band',speed=6.,demand=.05),16,factor=.52,jitter=100.,interval=point)


def select(j,k):
    # Integer verification of a clamped jitter sequence, including
    # interpolation backwards through the synthetic pre-enable window.
    a=(k+411)&0xffffffff
    a^=(a<<13)&0xffffffff
    a^=a>>17
    a^=(a<<5)&0xffffffff
    dist=(((a*2654435761)&0xffffffff)%17)-8
    def nearest(x):return (1 if x>=0 else -1)*math.floor(abs(x)+.5)
    t=round(j.phase*1e6)+k*round(j.interval*1e6)+max(0,k-j.start)*nearest(j.interval*j.change)
    return (t+nearest(j.jitter*j.interval*dist*2.5))//1000000


def check(j,k,r,prev,times):
    if not r['active']:
        need(not any(r[x] for x in COLUMNS[:-5]),'Observer ran when stopped')
        return
    source=j.issue if k>=j.start else 'clean'
    main=j.fault if k>=j.start else 'ok'
    step=r['period']
    span=r['span']
    need(step==(0 if source=='stale' else times[k]-times[k-1]) and
         span==times[k]-times[k-(1 if source=='history' else 32)],'Reference mismatch')
    elapsed={'late':873,'early':799,'latest':872,'earliest':800}.get(source,
               math.ceil(1808.*j.interval/8400.+8.)+2)
    need(elapsed==r['elapsed'],'Packet interval')
    u,v=(int(prev['u_word']),int(prev['v_word'])) if k else (2048,2048)
    counts=[int(prev[f't{q}']) for q in range(3)] if k else [11056]*3
    bits=wr.message(k,u,v,counts)
    if main=='word':bits[3]^=0x4000
    if source=='header':bits[5]^=0x1000
    if source=='six':
        bits[2]^=0x2043
        bits[6]^=65
        u^=67
        v^=2
    need(bits==[int(r[f'w{q}']) for q in range(7)],'Report differs from original')
    gap=center=code=0
    if (not k and j.issue=='first') or main in ('short','status') or source=='empty' or not 800<=elapsed<=872:code=1
    elif not (3733<=step<=4001 and 3733*32<=span<=4001*32):code=2
    elif main=='skip' or source=='header':code=4
    elif main=='word' or source in ('session','zero'):code=8
    elif min(u,v)<1 or max(u,v)>4094:code=16
    else:
        need((r['signed_u'],r['signed_v'])==(u-2048,v-2048),'Current words')
        if source=='old' or r['edge_valid']!=63:code=64
        else:
            for q,count in enumerate(counts):
                a,b=r[f'rise{q}'],r[f'fall{q}']
                if not a<b<1335:
                    code=128
                    gap=center=0
                    break
                target=2790-math.floor(count/8.+.5)
                change=abs(32*8400*(b-a)-target*span)
                diff=abs(32*8400*(a+b)-2810*span)
                gap=max(gap,change)
                center=max(center,diff)
                if change>2.75*32*8400:code+=256<<q
                if diff>32*32*8400:code+=2048<<q
    need((code,gap,center)==(r['bad'],r['difference'],r['drift']),'Edge decision')


def score(s,rows):
    drive=rh.evaluate(s.source,rows)
    times={k:select(s,k) for k in range(-32,len(rows))}
    for k,r in enumerate(rows):check(s,k,r,rows[k-1],times)
    first=next((i for i,r in enumerate(rows) if r['bad']),-1)
    if first>=0:
        need(drive['stop']==first and not any(r['active'] for r in rows[first+1:]),'Veto lost')
    issue=bool(s.delay or s.change or s.fault!='ok' or s.issue not in ('clean','latest','earliest'))
    start=0 if s.issue=='first' else s.start
    clean=rows[:start] if issue else rows
    action=('early' if 0<=first<start else 'caught' if first>=0 else 'escaped') if issue else (
        'inhibit' if first>=0 or drive['stop']>=0 or drive['trip']>=0 else 'ran')
    return rounded(dict(tag=s.tag,case=s.source.name,issue=s.issue,jitter_ns=s.jitter,step_ppm=s.change,
       delay=s.delay,mask=s.mask,fault=s.fault,start=start,first=first,
       response_us=(1+first-start)*50 if first>=start else '',status=action,
       reason=rows[first]['bad'] if first>=0 else 0,phase_A=drive['phase_A'],trip=drive['trip'],
       peak_1ms_A=drive['highest_average_A'],missed=drive['missed_windows'],
       largest=max((q['difference'] for q in clean),default=0)/(32*8400),
       center=max((q['drift'] for q in clean),default=0)/(32*8400),
       **{k:max(r[k] for r in rows) for k in ('rx_busy','rx_data','edge_busy','edge_data')},
       received=max(r['rx_busy']+r['rx_data'] for r in rows),
       captured=max(r['edge_busy']+r['edge_data'] for r in rows)))


def run(items,tag,compiler=build):
    data=[]
    path=WORK/(tag+'-trace.txt')
    grid=wr.g.ar.grids(wr.g.ar.hm.read_checked(),{'warm'})
    stimulus=''
    with compiler() as (wd,tool,meta),path.open('w') as f:
        for i in range(0,len(items),4):
            group=items[i:i+4]
            raw,sig=rh.block(wd,tool,grid,group)
            f.write(raw)
            stimulus+=sig
            it=iter(raw.splitlines())
            for j in group:
                rows=[]
                for frame in range(3200):
                    name,*fields=next(it).split()
                    r=dict(zip(FIELDS,map(float,fields),strict=True))
                    need(name==j.trial.run.name and r['frame']==frame and
                         all(math.isfinite(x) for x in r.values()),'Invalid staged trace')
                    rows.append(r)
                result=score(j,rows)
                print(len(data)+1,j.source.name,result['status'],result['first'],result['reason'],
                      result['received'],result['captured'],flush=True)
                data.append(result)
            need(next(it,None) is None,'Extra stage')
            (WORK/(tag+'.csv')).write_text(tab(data))
    meta.update(stimulus=data_hash(stimulus.encode()),trace=digest(path),curve=data_hash(grid.encode()))
    return data,meta


def verify(record=False):
    items=list(trials())
    need(len(items)==len({j.tag for j in items})==161,'Staged stimuli')
    rows,meta=run(items,'staged')
    base=json.loads((EVIDENCE/'width-report.json').read_text())
    need(meta['code_hash']==base['variants']['width-hybrid']['code_hash'],'Different sender')
    for r in rows:
        if r['case']=='reference':need(r['status']=='ran','Reference tolerance')
        if r['issue'] in ('earliest','latest'):need(r['status']=='ran','Endpoint semantics')
        elif r['issue']=='six':need(r['status']=='escaped','Changed CRC escape')
        elif r['issue']!='clean':need(r['first']==r['start'],'Stage coverage')
    meta.update(table=data_hash(tab(rows).encode()),sources={k:digest(HERE/k) for k in
        ('staged.py','width_report.py','pulse_marker.py','alignment.py','evidence/width-report.json')})
    save(EVIDENCE/'staged.csv',tab(rows),record)
    save(EVIDENCE/'staged.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
