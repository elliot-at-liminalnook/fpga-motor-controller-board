"""Direct channel decay and absolute pin limits through the slower switching tests."""
from . import resistor as r
from .resistor import (k,q,st,replace,product,check,circuit,gate_grid,line,cc,argparse,
                       receipt,EVIDENCE,patch)
from .crest import tables
import numpy as np
from multiprocessing import get_context
INPUTS=[*r.INPUTS,r.__file__,__file__,EVIDENCE/'resistor.json',EVIDENCE/'resistor-costs.csv',
        'docs/rev-e/DISCHARGE-TEST.md']


def decay(task,raw):
    d=st.ev.d
    model=d.device(task.temp)
    # On a rising pole the lower device is outgoing. Only one member
    # of an up/down pair carries positive forward channel current at t=0.
    result=[]
    for key,z in zip(('l','h'),raw,strict=True):
        a,b,c=[z['i'+key+s]for s in 'gds']
        current=d.channel(model,a,b,c)
        if current[0]<1.:continue
        t=z['t']*1.e9-task.before
        gate=a-c
        opening=(t<task.gap)
        live=t[opening & (current>1.)]
        check(len(live)>0 and len(t[~opening])>1,'missing off waveform')
        left=t[opening][-1]
        after=t[current>1.]
        end=max(after)
        result.append(dict(outgoing=key,initial_A=current[0],fall_ns=live[-1],
             clears=int(live[-1]<left),remaining_A=current[opening][-1],last_ns=end,
             bounce_A=max(current[~opening]),gate_at_next=gate[opening][-1]))
    check(len(result)<=1,'two conducting switches at start')
    return result[0] if result else dict(outgoing='',initial_A='',fall_ns='',clears='',
                     remaining_A='',last_ns='',bounce_A='',gate_at_next='')


def event(job):
    solver=st.em.capture
    data={}
    def read(*a,**kw):
        x,y=solver(*a,**kw)
        data.update(decay(a[0].task(a[1]),y))
        return x,y
    with patch.object(st.em,'capture',read):
        return (*q.d.solve(job),data)


def tasks(n,res):
    with patch.object(k,'DESIGNS',[(n,res)]):
        for job in k.study():yield 'skew',job
    for z,*args in q.d.stress(res):yield 'supply',(q.pause(z,n),*args)
    for job in r.corner(n,res):yield 'new',job
    for temp,rail,common,err,a in product((30.,85.),(48.,55.),(.025,.12,.2,.27),(.99,1.01),(-72.,72.)):
        z=st.Run('joint','split',rail,5.25,4.22,2.,8.,temp,res*err,common)
        yield 'joint',(q.pause(z,n),10.,a,50.,'ngspice')


def sweep(pool,n,res):
    jobs=list(tasks(n,res))
    attempts=[];results=[];pairs=[]
    for j,((tag,job),(start,record,time)) in enumerate(zip(jobs,pool.imap(event,[t for _,t in jobs]),strict=True)):
        base=dict(set=tag,clocks=n,R=res,trial=j)
        attempts.append(dict(**base,**start))
        if record is not None:
            check(time and (abs(job[2])<1. or time['outgoing']),'missing channel')
            results.append(dict(**base,**record,**time))
        if j%50==49:print(res,j+1,len(results),flush=True)
    lookup={jobs[v['trial']][1]:v for v in results}
    for (a,b,c,d,solver),u in lookup.items():
        if solver!='xyce':continue
        for method,key in [('engine',(a,b,c,d,'ngspice')),('mesh',(a,b,c,50.,'ngspice'))]:
            if key not in lookup:continue
            other=lookup[key]
            errors={k:abs(u[k]-other[k])for k in line.LIMIT}
            bad=[k for k,v in errors.items()if v>=line.LIMIT[k]]
            if u['issues']!=other['issues']:bad.append('decision')
            dt=''
            if u['outgoing']:
                dt=abs(other['fall_ns']-u['fall_ns'])
                if dt>.15 or u['clears']!=other['clears']:bad.append('turnoff')
            pairs.append(dict(R=res,trial=u['trial'],method=method,issues=' '.join(bad),off=dt,**errors))
    signal=[v for v in results if v['outgoing']]
    low=min(v['pin_min_V']for v in results)
    top=max(v['pin_above_V']for v in results)
    minimum=min(.3+low,.3-top)*1000.
    summary=dict(clocks=n,R=res,n=len(jobs),solved=len(results),missing=len(jobs)-len(results),
        failures=sum(not v['inside']for v in results),reserve_mV=minimum,
        lacking=sum(v['pin_min_V']<-.25 or v['pin_above_V']>.25 for v in results),
        comparisons=len(pairs),differences=sum(bool(v['issues'])for v in pairs),
        positive=len(signal),not_clear=sum(not v['clears']for v in signal),
        release=max(v['fall_ns']for v in signal),final=max(v['last_ns']for v in signal),
        return_A=max(v['bounce_A'] for v in signal))
    print(summary,flush=True)
    return summary,results,attempts,pairs


def run(record=False,workers=1):
    source=tables('resistor-costs')
    check(1<=workers<=4,'worker count')
    overview=[];output=[];logs=[];pairs=[]
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==line.SETUP['device'],'device')
        with get_context('fork').Pool(workers)as pool:
            for value in r.RESISTANCE:
                n=min(int(x['cycles'])for x in source if float(x['R'])==value and int(x['target']))
                p,a,b,c=sweep(pool,n,value)
                overview.append(p);output.extend(a);logs.extend(b);pairs.extend(c)
    files=cc.write('discharge',[('summary',overview,False),('attempts',logs,True),
                  ('grid',output,True),('pairs',pairs,False)],record)
    receipt('discharge',INPUTS,dict(circuit=tool,attempts=len(logs),solved=len(output)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
