"""Compare estimated switching currents and probe response with the initial reference fit."""
from dataclasses import dataclass,replace
import argparse
import csv
import json
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import lfilter, lfilter_zi
from . import edge_fit as fit,commutate as c,spice,transistor
from .held import EVIDENCE,WORK,HERE,need,canonical,digest,data_hash
from .baseline import rounded,tab,save

CURRENTS=EVIDENCE/'ripple-plot.csv'
REFERENCE=EVIDENCE/'fit.json'


def supply():
    with CURRENTS.open() as f:
        return {(int(r['average_A']),up):float(r['up_A' if up else 'down_A'])
                for r in csv.DictReader(f) for up in (True,False)}


def chosen():
    manifest=json.loads(REFERENCE.read_text())
    need(manifest['reference']==digest(fit.TABLE) and manifest['recipes']['edge_fit.py']==digest(HERE/'edge_fit.py'),
         'Refit the original model first')
    return list(fit.challenge())[manifest['selection']]


@dataclass(frozen=True)
class Loaded(c.Edge):
    capacitance:float=0.

    def body(self):
        need(0.<=self.capacitance<=10.,'Probe capacitance')
        parts=super().body()
        if self.capacitance:parts+=f'\nCprobe sw 0 {self.capacitance:.14g}p'
        return parts


def response(t,v,method,band,step=.01):
    need(method in ('ideal','gauss','rc') and ((method=='ideal' and band==0) or
           (method!='ideal' and 0.<band<=5.)) and .001<=step<=.05,'Response model')
    if method=='ideal':return t,v
    axis=np.arange(t[0],t[-1],step)
    y=np.interp(axis,t,v)
    if method=='gauss':
        # Magnitude at the stated bandwidth is 1/sqrt(2). No unknown
        # pure time delay matters for the measured width and overshoot.
        sigma=math.sqrt(math.log(2.))/(math.tau*band*step)
        y=gaussian_filter1d(y,sigma,mode='nearest',truncate=5.)
    else:
        pole=math.exp(-math.tau*band*step)
        b,a=[1.-pole],[1.,-pole]
        y,_=lfilter(b,a,y,zi=lfilter_zi(b,a)*y[0])
    return axis,y


def measure(z,up,start,point,method,band,step=.01):
    t,v=response(z['t']*1e9,z['pole'],method,band,step)
    reported=fit.trace(t,v,up,start)
    cost=fit.price(point,reported)
    ok=all(cost['delta_'+k]!='' and abs(cost['delta_'+k])<=v for k,v in fit.WEIGHT.items()
           if up or k in ('width_ns','swing_V'))
    return dict(**reported,**cost,match=int(ok))


def profiles():
    yield 'ideal',0.
    for mode in ('gauss','rc'):
        for f in (.25,.5,1.,2.):
            yield mode,f


def examine():
    src=fit.source()
    base=chosen()
    audit=[]
    data=[]
    for i,((load,up),current) in enumerate(supply().items()):
        for cap in (0.,4.):
            for solver in ('ngspice','xyce'):
                task=Loaded(**vars(replace(base,current=current,up=up,solver=solver,step_ps=20.)),
                            capacitance=cap)
                z,meta=c.run(task)
                need(not meta['warnings'],'Transient convergence')
                audit.append(meta)
                if solver=='ngspice':np.savez(WORK/f'probe-{load}-{int(up)}-{int(cap)}.npz',**z)
                for mode,bw in profiles():
                    y=measure(z,up,task.before,src[load,up],mode,bw)
                    coarse=measure(z,up,task.before,src[load,up],mode,bw,.02)
                    data.append(rounded(dict(load_A=load,up=up,event_A=current,probe_pF=cap,
                         filter=mode,band_GHz=bw,solver=solver,**y,
                         resample_ns=abs(y['width_ns']-coarse['width_ns']),
                         resample_V=abs(y['swing_V']-coarse['swing_V']),
                         max_unfiltered_V=float(np.max(z['pole'])),min_unfiltered_V=float(np.min(z['pole'])),
                         deck=meta['sha256'])))
        print(i+1,len(data),flush=True)
    return data,audit


def summary(rows):
    for cap in (0.,4.):
        for m,bw in profiles():
            part=[x for x in rows if x['filter']==m and x['band_GHz']==bw and x['probe_pF']==cap]
            a,b=([x for x in part if x['solver']==s] for s in ('ngspice','xyce'))
            need(len(a)==len(b)==6,'Missing probe data')
            def delta(k):return max(abs(x[k]-y[k]) for x,y in zip(a,b))
            def worst(k):return max(abs(x['delta_'+k]) for x in a)
            yield rounded(dict(cap_pF=cap,filter=m,band_GHz=bw,matched=sum(x['match'] for x in a),
                  worst_width_ns=worst('width_ns'),worst_swing_V=worst('swing_V'),
                  solver_ns=delta('width_ns'),solver_V=delta('swing_V'),
                  grid_V=max(x['resample_V'] for x in part),
                  grid_ns=max(x['resample_ns'] for x in part),
                  predicted_30A_up_V=next(x['swing_V'] for x in a if x['up'] and x['load_A']==30),
                  discrepancy=math.sqrt(sum(x['score']**2 for x in a)/6.)))


def verify(record=False,local=False):
    if not transistor.device_model.MODEL.is_file():
        need(not record and not local,'Missing EPC transistor model')
        print('SKIP probe replay. Local model required.')
        return
    rows,logs=examine()
    tests=list(summary(rows))
    print(tab(tests),flush=True)
    need(len(rows)==216 and len(logs)==24 and len(tests)==18,'Response coverage')
    need(all(max(d['solver_ns'],d['grid_ns'])<.03 and max(d['solver_V'],d['grid_V'])<.1
             for d in tests),'Check sampling or solvers')
    files={'probe-response':rows,'probe-summary':tests}
    info=dict(sources={p.name:digest(p) for p in (CURRENTS,REFERENCE,fit.TABLE)},
        recipe={k:digest(HERE/k) for k in ('probe_response.py','commutate.py','edge_fit.py','spice.py')},
        attribution=transistor.source(),upstream=spice.validate()[0],simulations=logs,
        reports={k:data_hash(tab(v).encode()) for k,v in files.items()})
    for name,data in files.items():save(EVIDENCE/(name+'.csv'),tab(data),record)
    save(EVIDENCE/'probe-response.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    opts=parser.parse_args()
    verify(opts.record,opts.local)
