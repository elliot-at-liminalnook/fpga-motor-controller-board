"""Exercise the gate handoff over different operating, peak and fault assumptions."""
from dataclasses import asdict,dataclass,replace
import argparse
import math
from . import event_pair as ev,gate_grid as grid,driven as d,transistor
from .held import HERE,EVIDENCE,WORK,digest,data_hash,canonical,need
from .baseline import rounded,tab,save

TICK=1.e3/168.   # ns
AMPS=(-60.,-30.,0.,30.,60.)
# Ten ticks correspond to the executed candidate. Other counts are
# engineering alternatives and change pulse timing and distortion.
DESIGNS=((1.5,10),(2.2,10),(3.3,10),(4.7,10),(2.2,6),(3.3,8))


@dataclass(frozen=True)
class Corner:
    label:str
    scenario:str='operation'
    rail:float=48.
    temp:float=25.
    driver:str='loaded'
    loop:float=.8
    common:float=.05
    gate:float=1.
    hf:float=8.
    delta:float=0.
    boost:float=4.6
    lower:float=5.
    pf:float=25.
    resistor_scale:float=1.

    def event(self,nominal,ticks,i):
        r=self.resistor_scale*nominal
        return d.Driven(driver=self.driver,pull=r,sink=r,output_pf=self.pf,gap=ticks*TICK+self.delta,
                   loop=self.loop,common=self.common,gate=self.gate,hf=self.hf,rail=self.rail,
                   temp=self.temp,boost=self.boost,lower=self.lower,current=i,step_ps=50.,after=235.)


def conditions():
    # Vary one assumption first, then combine them. The min/max driver
    # endpoints and supply conditions need not occur simultaneously.
    base=Corner('nominal')
    high=replace(base,label='charged',rail=50.4,temp=125.)
    quick=replace(high,label='strong',driver='strong',boost=5.25,lower=5.25,
                  delta=-3.4,pf=10.,resistor_scale=.99)
    split=replace(quick,label='unequal',driver='sinkweak')
    poor=replace(high,label='low_supply',driver='weak',delta=3.4,
                 boost=3.8,lower=4.75,gate=2.,pf=80.,resistor_scale=1.01)
    far=replace(split,label='long',loop=1.6,gate=2.,common=.15,hf=12.)
    short=replace(split,label='short',loop=.4,gate=.5,common=.02,hf=5.)
    brake=replace(split,label='brake',rail=60.,scenario='branch disturbance')
    return (base,replace(base,label='static',driver='static'),replace(base,label='hot',temp=125.),
             high,quick,split,poor,far,short,replace(far,label='long_8s',rail=33.6),brake,
             replace(brake,label='brake_short',loop=.4,gate=.5,common=.02,hf=5.),
             replace(brake,label='brake_long',loop=1.6,gate=2.,common=.15,hf=12.))


def operations():
    for c in conditions():
        for r,ticks in DESIGNS:
            for i in AMPS:yield c,r,ticks,i


def capture(c,r,ticks,i,step=50.,solver='ngspice',tail=235.,keep=False):
    task=replace(c.event(r,ticks,i),step_ps=step,solver=solver,after=tail)
    test,_,z=ev.pair(task,keep)
    scenario=c.scenario if c.scenario!='operation' or abs(i)<=30. else 'peak'
    return dict(corner=c.label,scenario=scenario,nominal_ohm=r,ticks=ticks,
                voltage_slew=' '.join(ev.stress(test)) or 'no flag',
                over_1A=int(test['shared_peak_A']>1.),**test),z

def run():
    rows=[]
    problems=[]
    for number,params in enumerate(operations()):
        c,r,ticks,i=params
        try:
            data,_=capture(*params)
            rows.append(data)
        except (ValueError,RuntimeError) as err:
            print(number,params,'failed',str(err)[-170:],flush=True)
            problems.append(dict(index=number,condition=c.label,ohm=r,ticks=ticks,current=i,
                                 error=type(err).__name__))
        if number%10==9:
            print(c.label,number+1,len(rows),len(problems),flush=True)
            (WORK/'gate-choices.csv').write_text(tab(rows))
    return rows,problems

def quality(r):
    bad=[]
    if r['warning_count']:bad.append('warning')
    if max(r['span_last_A'],r['span_last_V'])>.15:bad.append('tail')
    if abs(r['input_check_nJ'])>5.:bad.append('energy')
    if abs(r['residual_storage_nJ'])>1.:bad.append('storage')
    return ' '.join(bad)


def summary(rows):
    for scenario in ('operation','peak','branch disturbance'):
        for r,n in DESIGNS:
            block=[x for x in rows if x['nominal_ohm']==r and x['ticks']==n and
                   x['scenario']==scenario]
            available=[x for x in block if not quality(x)]
            need(available,'No resolved solver cases')
            def worst(k):return max(available,key=lambda x:x[k])
            def least(k):return min(available,key=lambda x:x[k])
            def name(x):return x['corner']+' '+str(int(x['current']))+' A'
            def count(label):return sum(label in ev.stress(x) for x in available)
            yield rounded(dict(scenario=scenario,ohm=r,ticks=n,nominal_ns=n*TICK,
                   complete=len(block),usable=len(available),pin=count('pin'),gate=count('gate'),
                   voltage=count('voltage'),transient=count('transient'),slope=count('slope'),
                   ampere=sum(t['over_1A'] for t in available),
                   no_flag=sum(int(not ev.stress(t) and not t['over_1A']) for t in available),
                   high_V=worst('drain_V')['drain_V'],voltage_case=name(worst('drain_V')),
                   low_V=least('pin_min_V')['pin_min_V'],low_case=name(least('pin_min_V')),
                   overlap_A=worst('shared_peak_A')['shared_peak_A'],
                   overlap_case=name(worst('shared_peak_A')),
                   maximum_charge_nC=worst('overlap_nC')['overlap_nC'],
                   switch_uJ=worst('bridge_uJ')['bridge_uJ'],switch_case=name(worst('bridge_uJ'))))


def comparisons(rows):
    from collections import defaultdict
    # Select maxima by rule and keep ties deterministic. Include a
    # no-fault control. For a failure use a refined view before ranking.
    reasons=defaultdict(list)
    for name in ('operation','peak','branch disturbance'):
        for metric in ('drain_V','shared_peak_A','pin_min_V','pin_above_V','bridge_uJ'):
            f=min if metric=='pin_min_V' else max
            j=f((j for j,t in enumerate(rows) if t['scenario']==name),key=lambda j:rows[j][metric])
            reasons[j].append(metric)
    for j,t in enumerate(rows):
        if quality(t):reasons[j].append('convergence')
    reasons[next(j for j,v in enumerate(rows) if v['nominal_ohm']==2.2 and
            v['ticks']==10 and v['current']==-30. and v['corner']=='nominal')].append('control')
    return reasons


def match(row):
    return next(c for c in conditions() if c.label==row['corner']),row['nominal_ohm'],row['ticks'],row['current']


def refine(rows):
    cols=dict(grid.LIMIT,pin_above_V=.01,gmax_V=.01,gmin_V=.01)
    # Larger overlap impulses still require the same absolute precision.
    # Report any disagreements without changing a component rating.
    raw=[]
    details=[]
    faults=[]
    for j,reasons in sorted(comparisons(rows).items()):
        param=match(rows[j])
        variants=[rows[j]]
        for method in ('ngspice','xyce'):
            for step in (25.,12.5):
                try:
                    r,_=capture(*param,step=step,solver=method,tail=335.)
                    raw.append(dict(case=j,**r))
                    variants.append(r)
                except (ValueError,RuntimeError) as err:
                    faults.append(dict(case=j,solver=method,step=step,error=type(err).__name__))
                    print('Refinement failed',faults[-1],str(err)[-120:],flush=True)
        comparable=len(variants)==5 and not any(quality(t) for t in variants[1:])
        y=rows[j]
        result=dict(index=j,reason=' '.join(reasons),corner=y['corner'],nominal_ohm=y['nominal_ohm'],
                    ticks=y['ticks'],current=y['current'],clean_refinement=int(comparable),
                    original_flag=quality(y),initial_voltage=y['voltage_slew'],initial_overlap=y['over_1A'])
        failed=[]
        if comparable:
            v,ng,x,xy=variants[1:]
            for k,limit in cols.items():
                delta=max(abs(ng[k]-v[k]),abs(xy[k]-x[k]),abs(ng[k]-xy[k]))
                result['fine_'+k]=ng[k]
                result['difference_'+k]=delta
                result['coarse_'+k]=abs(ng[k]-y[k])
                if delta>=limit:failed.append(k)
            if any((v['voltage_slew'],v['over_1A'])!=(y['voltage_slew'],y['over_1A'])
                   for v in variants[1:]):failed.append('classification')
        else:
            failed.append('unresolved')
            for k in cols:
                for prefix in ('fine_','difference_','coarse_'):result[prefix+k]=''
        result['review']=' '.join(failed)
        details.append(rounded(result))
        print(j,result['corner'],result['review'] or 'agree',flush=True)
    return raw,details,faults,cols


def finish(rows,problems,record):
    for row in rows:
        row['solver_issue']=quality(row)
    ranked=list(summary(rows))
    fine,comparison,lost,limits=refine(rows)
    need(len(rows)+len(problems)==390 and len(ranked)==18 and
         len(fine)+len(lost)==4*len(comparison),'Corner coverage')
    need(len(rows)==len({(x['corner'],x['nominal_ohm'],x['ticks'],x['current']) for x in rows}),
         'Duplicate case')
    files={'gate-choices':rows,'gate-ranking':ranked,'gate-refined':fine,'gate-recheck':comparison}
    meta=grid.info()
    meta.update(study=digest(HERE/'gate_choices.py'),profiles=[asdict(x) for x in conditions()],
          failed=problems,failed_rechecks=lost,limits=limits,
          hashes={k:data_hash(tab(v).encode()) for k,v in files.items()})
    print(tab(ranked))
    for k,data in files.items():save(EVIDENCE/(k+'.csv'),tab(data),record)
    save(EVIDENCE/'gate-choices.json',canonical(meta),record)


def verify(record=False,local=False):
    if not transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP stress study')
        return
    finish(*run(),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    opts=parser.parse_args()
    verify(opts.record,opts.local)
