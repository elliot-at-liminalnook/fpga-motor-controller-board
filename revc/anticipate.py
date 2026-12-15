"""Trade off reference voltage against feedback gain without changing motor parameters."""
import argparse
import cmath
import math
from functools import lru_cache
from itertools import product
from . import frequency as freq,tuned as t
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save,tab,rounded
from .variants import unique

o=t.o
d=t.d
rr=t.rr
RATIOS=(1.,1.25,1.5,2.)
WEIGHTS=(0.,.2,.3,.35,.4,.5,.6,.7,.8,1.)
RANGES=('normal','warm','soft','cold')


@lru_cache(maxsize=128)
def sampled(path,corner,delay):
    # Average the actual shifted conversion groups. A negative fraction
    # refers to the previous period, including the input held then.
    parts=d.case(path,'lag_clean_240')[0].line().split()
    n,shift=map(int,parts[6:8])
    sensor=float(parts[28])*1e-9
    r,l=t.actual(t.est.Trial('H6' if path=='H7' else path,corner).target())
    k=50e-6*r/l
    groups={}
    for i in range(n):
        pos=4*math.floor((i+.5)*8400/(4*n)+.5)
        x=(pos-shift)/8400.-(sensor+delay*1e-6)/50e-6
        epoch=math.floor(x)
        weight=math.exp(-k*(x-epoch))
        a,b=groups.get(epoch,(0.,0.))
        groups[epoch]=(a+weight/n,b+(1.-weight)/n)
    return freq.Sample(r,math.exp(-k),-math.expm1(-k)/k,tuple((a,*z) for a,z in groups.items())),l


def factors(r,l,ratio):
    return .31*r/math.expm1(50.e-6*r/l),.31*ratio*r


def unit(p,g,feedforward,steps=200):
    u=[0.]
    sense=[0.]
    y=[]
    integral=0.
    for i in range(steps):
        measured=sum(a*sense[i+k]+b*u[i+k]/p.R for k,a,b in p.weights if i+k>=0)
        error=1.-measured
        integral+=g[1]*error
        u.append(feedforward+integral+error*g[0])
        y.append(p.mean*sense[i]+(1.-p.mean)*u[i]/p.R)
        sense.append(p.decay*sense[i]+(1.-p.decay)*u[i]/p.R)
    return y


def screen(paths=d.rf.CONFIGS):
    for path,corner,delay in product(paths,RANGES,(0,5)):
        p,l=sampled(path,corner,delay)
        for dr,dl in [(0,0),*product((-.05,.05),repeat=2)]:
            scale=p.R*(1.+dr)
            for ratio in RATIOS:
                g=factors(scale,l*(1.+dl),ratio)
                unity,phase,_=freq.margins(p,g)
                a=unit(p,g,0.)
                b=unit(p,g,scale)
                # Require at least -3 dB through 1 kHz. Check a uniform
                # grid through the target, not the open-loop crossover.
                signals=[]
                for hz in range(25,1001,25):
                    z=cmath.exp(1j*math.tau*hz/20000)
                    loop,out=freq.discrete(p,hz,g)
                    signals.append((out,p.signal(z)[1]*scale/(1.+loop)))
                for factor in WEIGHTS:
                    maximum=max(x+factor*(y-x) for x,y in zip(a,b))
                    gain=min(abs(x+factor*y) for x,y in signals)
                    overshoot=max(0.,(maximum-1)*100.)
                    yield dict(path=path,condition=corner,extra_us=delay,R_pct=100*dr,L_pct=100*dl,
                           integral=ratio,anticipation=factor,unity_Hz=unity,phase_deg=phase,
                           min_gain=gain,overshoot_pct=overshoot,
                           passed=int(gain>=math.sqrt(.5) and phase>=45. and overshoot<=15.))


def select(rows):
    groups={}
    for r in rows:groups.setdefault((r['path'],r['integral'],r['anticipation']),[]).append(r)
    summaries=[]
    for (p,m,b),g in groups.items():
        # Normalized low-frequency tracking delay from the series
        # expansion. Use this to rank ramps, then run the drive.
        summaries.append(rounded(dict(path=p,integral=m,anticipation=b,
           cases=len(g),failed=sum(not x['passed'] for x in g),
           min_gain=min(x['min_gain'] for x in g),min_phase=min(x['phase_deg'] for x in g),
           peak_pct=max(x['overshoot_pct'] for x in g),resistive_lag_frames=(1.-b)/(.31*m))))
    picks={}
    for p in sorted({s['path'] for s in summaries}):
        pool=[s for s in summaries if s['path']==p and not s['failed']]
        def best(choices):
            item=min(choices,key=lambda s:(s['resistive_lag_frames'],-s['min_phase']))
            return item['integral'],item['anticipation']
        picks[p]=dict(base=(1.,0.),integral=best(s for s in pool if not s['anticipation']),
                      voltage=best(s for s in pool if s['integral']==1.),combined=best(pool))
    return summaries,picks

def patch(root):
    t.patch(root)
    def change(name,*pairs):
        path=root/'m4'/name
        body=path.read_text()
        for before,after in pairs:body=unique(body,before,after)
        path.write_text(body)
    change('step.c',('} Settings;','    float resistive;\n} Settings;'),
           ('accu_q+s->kp*err+distance*s->ff_V;',
            'accu_q+s->kp*err+distance*s->ff_V+s->resistive*demand;'))
    change('execute.hpp',('sizeof(Settings)==8772','sizeof(Settings)==8776'))
    change('live.cpp',('        s.ki=strength*r;', '''        double ratio,beta;
        require(bool(tuning>>ratio>>beta) && ratio>=1. && ratio<=2. && beta>=0. && beta<=1.,"gain trial");
        s.ki=strength*r*ratio;
        s.resistive=r*beta;'''))


def jobs(picks):
    for job in t.trials(t.load_fits()):
        trial,f,corner,source,a,b,text=job
        if source!='individual':continue
        for key in ('base','integral','voltage'):
            ratio,value=picks[trial.path][key]
            yield trial,f,corner,key,a,b,text.strip()+f' {ratio} {value}\n'
    # Recheck the monitor with known faults at the modified output.
    for path in d.rf.CONFIGS:
        for issue in ('wide','missing','third'):
            trial,f=d.case(path,'lag_'+issue+'_240')
            item=next(v for v in t.trials(t.load_fits(),[path],['normal']) if v[3]=='individual')
            ratio,value=picks[path]['voltage']
            yield trial,f,'normal',issue,item[4],item[5],item[-1].strip()+f' {ratio} {value}\n'


def execute(items,implementation=patch):
    with rr.build(variant=implementation,extra=o.FILES) as (wd,tool,info):
        info['edge_program']=rr.ex.single(wd,tool,'quick','m0/quick_edge.c','edge_stage',rr.sentry.M0)
        info['runs']=[]
        for i in range(0,len(items),6):
            group=items[i:i+6]
            text=''.join(o.encode(trial,f) for trial,f,*_ in group)
            inputs=''.join(job[-1] for job in group)
            traffic=b''.join(d.traffic(trial,f) for trial,f,*_ in group)
            (wd/'jobs').write_text(text)
            (wd/'tuning').write_text(inputs)
            (wd/'traffic').write_bytes(traffic)
            result=tool('bash','-ec','exec ./simulation <jobs')
            info['runs'].append(dict(stimuli=data_hash(text.encode()),configuration=data_hash(inputs.encode()),
                                    traffic=data_hash(traffic),response=data_hash(result.encode())))
            lines=iter(result.splitlines())
            for job in group:yield job,o.decode(job[0],lines),info
            need(next(lines,None) is None,'Extra drive trials')


def verify(record=False):
    import csv
    with (EVIDENCE/'tuned.csv').open() as f:
        baseline={(r['path'],r['corner'],float(r['A'])):r for r in csv.DictReader(f) if r['fit']=='individual'}
    curves=list(screen())
    selection,picks=select(curves)
    metrics=[]
    faults=[]
    points=[]
    for job,rows,info in execute(list(jobs(picks))):
        trial,case,corner,name,*_=job
        score=o.assess(trial,case,rows)
        if name in ('wide','third','missing'):
            faults.append(score)
            continue
        r=t.score(job,rows)
        ref=baseline[trial.path,corner,float(trial.run.request)]
        if name=='base':
            for k in ('peak_A','plateau_rms_A','ramp_rms_A','command_rms_A','extreme_A'):
                need(r[k]==float(ref[k]),'Baseline changed')
        r['gain'],r['beta']=picks[trial.path][name]
        metrics.append(r)
        if corner=='normal' and trial.run.request==30. and trial.path=='H6':
            for s in rows:
                points.append(dict(fit=name,**{k:s[k] for k in ('frame','order','request_uA','winding','peak',
                                                               'estimate','a','b','c','pulse_bad','off')}))
        if len(metrics)%15==0:print('Compared',len(metrics),'drives',flush=True)
    need(len(metrics)==120 and len(faults)==12 and len(curves)==6400 and len(points)==2520,'Inventory')
    info.update(grid=data_hash(tab([rounded(x) for x in curves]).encode()),picks=picks)
    info['sources']={s:digest(HERE/s) for s in ('anticipate.py','frequency.py','tuned.py','identify.py',
              'observed.py','paced.py','request_report.py','dual_input.py','evidence/identified.csv','evidence/tuned.csv')}
    info['tables']=[data_hash(tab(k).encode()) for k in (selection,metrics,faults,points)]
    save(EVIDENCE/'anticipation-grid.csv',tab(selection),record)
    save(EVIDENCE/'anticipation.csv',tab(metrics),record)
    save(EVIDENCE/'anticipation-faults.csv',tab(faults),record)
    save(EVIDENCE/'anticipation-trace.csv',tab(points),record)
    save(EVIDENCE/'anticipation.json',canonical(info),record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
