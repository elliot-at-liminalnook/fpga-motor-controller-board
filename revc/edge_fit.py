"""Challenge a nonlinear switching model against published reference plots."""
from dataclasses import replace,asdict
import argparse
import csv
import math
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import find_peaks
from . import commutate as c,edge_reference,transistor,spice
from .held import HERE,WORK,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

# Relative comparison weights set from the scope reading resolution,
# rounded up to allow for waveform digitization. They are not error bars.
WEIGHT=dict(width_ns=.5,swing_V=1.,period_ns=.20,decay_ns=.03)
TABLE=edge_reference.TABLE
RIPPLE=(48.-12.)/2.2*.25*4.
LOADS=(0,10,30)


def source():
    with TABLE.open() as f:
        rows=list(csv.DictReader(f))
    need([(int(r['load_A']),r['transition']) for r in rows]==[(x,y) for x in LOADS for y in ('up','down')],
         'Unrecognized waveform cases')
    return {(int(r['load_A']),r['transition']=='up'):dict(width_ns=float(r['t10_90_ns']),
                  swing_V=float(r['swing_V']),period_ns=float(r['period_ns']) if r['period_ns'] else '',
                  decay_ns=float(r['decay_per_ns']) if r['decay_per_ns'] else '') for r in rows}


def stimulus(load,up):
    # Constant-current approximation over a single edge. In a 48 to 12
    # buck the start of the high pulse coincides with the current minimum.
    return load+(.5 if not up else -.5)*RIPPLE


def trace(t,v,up,start):
    step=.025
    lo=np.median(v[t<start-2.])
    hi=np.median(v[t>t[-1]-12.])
    scale=1. if up else -1.
    diff=float((hi-lo)*scale)
    need(40.<diff<56.,'Transition span')
    ns=np.arange(start-2.,t[-1],step)
    u=(np.interp(ns,t,v)-lo)*scale
    a,b=c.timing(ns,u,start,True,diff)
    mid=c.crossing(ns,u,.5*diff,start)
    subset=np.flatnonzero((ns>mid)&(ns<mid+7.))
    k=subset[np.argmax(u[subset])]
    peak=float(u[k]-diff)
    magnitude=max(peak,.05)
    # Upward edges have enough cycles to estimate the dominant ringing.
    # Use a wider search than the nearly identical periods on the plots.
    observations=dict(width_ns=b-a,swing_V=peak,period_ns='',decay_ns='',residual_V='')
    if not up or peak<.1:return observations
    clip=(ns>=ns[k])&(ns<ns[k]+23.)
    x=ns[clip]-ns[k]
    y=u[clip]-diff
    peaks=find_peaks(y,prominence=magnitude*.05,distance=int(1.3/step))[0]
    if not len(peaks):return observations
    w=math.tau/x[peaks[0]]
    if not .30<w<6.:return observations
    def diff_fit(params):
        peak,decay,f,phase=params
        return peak*np.exp(-decay*x)*np.cos(f*x+phase)-y
    m=least_squares(diff_fit,[magnitude,.1,w,0.],
          bounds=([.01,0.,.30,-1.6],[max(1.,magnitude*4.),2.,6.,1.6]),loss='soft_l1',f_scale=.4)
    need(m.success,'Transient sinusoid fit')
    _,d,w,_=m.x
    return dict(**{**observations,'period_ns':float(math.tau/w),'decay_ns':float(d),
                   'residual_V':float(np.sqrt(np.mean(m.fun**2)))})


def price(point,observation):
    differences={}
    cost=0.
    for field,scale in WEIGHT.items():
        x=observation[field]
        y=point[field]
        v='' if x=='' or y=='' else x-y
        differences['delta_'+field]=v
        if y!='':cost+=400. if v=='' else (v/scale)**2
    return dict(**differences,score=math.sqrt(cost))


def challenge():
    # The source and sink resistances include the external 1 and .47 ohm
    # from sheet 2. The loaded estimate uses 10 to 90% RC equivalents.
    switches=[(.7,.4),(8./(math.log(9.)*3.),4./(math.log(9.)*3.)),(1.4,.8)]
    for L in (.24,.36,.50,.80):
        for fraction in (.04,.14,.25):
            for hf in (2.,5.,12.):
                for turnon,turnoff in switches:
                    for gate in (.5,2.):
                        yield c.Edge(up=True,current=stimulus(0,True),loop=L,common=L*fraction,
                           gate=gate,hf=hf,pull=1.+turnon,sink=.47+turnoff,after=145.,step_ps=50.)


def record(test,point,index,load):
    z,meta=c.run(test)
    response=trace(z['t']*1.e9,z['pole'],test.up,test.before)
    full=c.report(test,z)
    cost=price(point,response)
    return rounded(dict(index=index,average_A=load,**asdict(test),**response,**cost,**full,
                   warnings=len(meta['warnings']),steps=meta['steps'],deck=meta['sha256'])),meta,z


def choose(results):
    # Keep every nonconverged run visible, exclude it from selection.
    valid=[r for r in results if not r['warnings'] and r['period_ns']!='']
    need(valid,'Missing clean reference')
    return min(valid,key=lambda r:r['score'])


def scorecard(results):
    first={}
    for r in results:
        key=r['average_A'],r['up']
        first.setdefault(key,[]).append(r)
    need(len(first)==6,'No opposite reference direction')
    for (load,up),part in first.items():
        need(len(part)==4,'Reference sensitivity count')
        index={(r['solver'],r['step_ps']):r for r in part}
        same=index['ngspice',20.]
        check=index['xyce',20.]
        refinements=[(index[s,40.],index[s,20.]) for s in ('ngspice','xyce')]
        def delta(k):return abs(same[k]-check[k])
        def mesh(k):return max(abs(a[k]-b[k]) for a,b in refinements)
        aligned=all(delta(k)<t and mesh(k)<t for k,t in
                     [('width_ns',.06),('swing_V',.25),('drain_V',.35),('gmax_V',.02)])
        ok=all(same['delta_'+f]!='' and abs(same['delta_'+f])<=limit for f,limit in WEIGHT.items()
               if up or f in ('width_ns','swing_V'))
        yield rounded(dict(load_A=load,edge='up' if up else 'down',
          event_A=same['current'],width_ns=same['width_ns'],peak_V=same['swing_V'],
          period_ns=same['period_ns'],decay_per_ns=same['decay_ns'],
          width_error_ns=same['delta_width_ns'],peak_error_V=same['delta_swing_V'],
          period_error_ns=same['delta_period_ns'],decay_error_per_ns=same['delta_decay_ns'],
          solver_ns=delta('width_ns'),solver_V=delta('swing_V'),mesh_ns=mesh('width_ns'),mesh_V=mesh('swing_V'),
          numerical='agree' if aligned else 'disagree',
          published='within screen' if ok else 'disagreement',warnings=sum(r['warnings'] for r in part)))


def verify(record_run=False,local=False):
    if not transistor.device_model.MODEL.is_file():
        need(not record_run and not local,'Missing local EPC model')
        print('SKIP nonlinear reference transitions. Local EPC file required.')
        return
    point=source()
    train=[]
    failures=[]
    tests=list(challenge())
    for j,t in enumerate(tests):
        try:
            r,_,_=record(t,point[0,True],j,0)
        except (ValueError,RuntimeError) as err:
            print('Failed',j,str(err)[-155:],flush=True)
            failures.append(dict(index=j,**asdict(t),reason=type(err).__name__))
            continue
        train.append(r)
        if j%30==0:print(j,len(train),min(x['score'] for x in train),flush=True)
    (WORK/'fit-sweep.csv').write_text(tab(train))
    picked=choose(train)
    print('Selected',picked,flush=True)
    results=[]
    audit=[]
    z0=tests[picked['index']]
    for load in LOADS:
        for up in (True,False):
            for solver in ('ngspice','xyce'):
                for step in (40.,20.):
                    t=replace(z0,up=up,current=stimulus(load,up),solver=solver,step_ps=step)
                    r,info,z=record(t,point[load,up],len(results),load)
                    results.append(r)
                    audit.append(info)
                    if solver=='ngspice' and step==20.:
                        np.savez(WORK/f'epc156-{load}-{int(up)}.npz',**z)
    detail=list(scorecard(results))
    print(tab(detail),flush=True)
    need(len(tests)==216 and len(train)+len(failures)==len(tests) and len(results)==24,
         'Switching reference coverage')
    need(not failures and not any(z['warnings'] for z in train+results),
         'Check convergence before using a transient')
    need(all(r['numerical']=='agree' for r in detail),'Review numerical discrepancy')
    output={'fit-sweep':train,'fit-reference':results,'fit-comparison':detail}
    root=dict(recipes={k:digest(HERE/k) for k in ('edge_fit.py','commutate.py','edge_reference.py',
                        'spice.py','transistor.py')},source=transistor.source(),upstream=spice.validate()[0],
              limits=WEIGHT,reference=digest(TABLE),guide=edge_reference.SHA,selection=picked['index'],
              calibration_failures=failures,refinement=audit,
              reports={key:data_hash(tab(values).encode()) for key,values in output.items()})
    for key,values in output.items(): save(EVIDENCE/(key+'.csv'),tab(values),record_run)
    save(EVIDENCE/'fit.json',canonical(root),record_run)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    verify(args.record,args.local)
