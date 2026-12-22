"""Both switch paths, from pre-fault equilibrium through signed interruption."""
from dataclasses import dataclass,replace
import argparse
import math
from unittest.mock import patch
from . import spillway as s
from .spillway import Trip,k,cc,check,receipt,EVIDENCE,np,i,b

INPUTS=[*s.INPUTS,s.__file__,__file__,EVIDENCE/'spillway.json','docs/rev-e/ONSET-TEST.md']
TRIGGER=52.8
ORIGIN=20.


@dataclass(frozen=True)
class Onset:
    initial:float=0.
    width:float=10.
    delay:float=550.
    extra_ohm:float=0.


def resistance(a):
    return 2*(.002077 if a.temp==25. else .003654)+.004+.00050


def estimate(a,o):
    direction=1 if a.case=='local' else -1
    r=.00205+resistance(a)+o.extra_ohm
    V=42.-direction*o.initial*r
    check(0<=o.initial<=35 and o.width>0 and a.case!='ordinary','initial values')
    limit=(42. if direction>0 else V)/r
    rise=-math.log((limit-TRIGGER)/(limit-o.initial))*a.uH*1000/r
    return V,ORIGIN+.5*o.width+rise+o.delay


def release(a,o):
    """Independent damped series RLC peak at ideal abrupt collapse, ignoring diode action."""
    V,_=estimate(a,o)
    c=a.nF*1.e-9
    L=(a.esl+2*(a.common_nH+.47+.05)+a.bulk_nH)*1.e-9
    R=a.esr+resistance(a)+o.extra_ohm
    w=1./math.sqrt(L*c)
    loss=R/(2*L)
    d=w*w-loss*loss
    if d>0:
        t=math.atan2(math.sqrt(d),loss)/math.sqrt(d)
    elif d<0:
        t=math.atanh(math.sqrt(-d)/loss)/math.sqrt(-d)
    else:t=1./w
    peak=V*math.exp(-loss*t)/(L*w)
    return dict(fast_stored_uJ=.5*c*(42.-.00205*o.initial)**2*1.e6,
                ideal_increment_A=peak,ideal_total_A=o.initial+peak,ideal_peak_ns=t*1.e9)


def body(a,x,o):
    V,off=estimate(a,o)
    collapse=a.case=='local'
    def rail(v,short):
        return f'PWL(0 {v:.12g} {ORIGIN:g}n {v:.12g} {ORIGIN+o.width:g}n 0)' if short else str(v)
    changes={'Vpack ':f'Vpack source 0 {rail(42.,not collapse)}',
             'Vbulk ':f'Vbulk storage 0 {rail(V,collapse)}',
             'Rbulk ':f'Rbulk storage term {o.extra_ohm+.004:.12g}',
             'Vref ':f'Vref drv x PWL(0 {a.supply:g} {off:.9f}n {a.supply:g} {off+a.fall:.9f}n 0)'}
    circuit=s.clipping(a,x,'long' if a.slow else 'short')
    for pref,value in changes.items():
        line,=[r for r in circuit.splitlines() if r.startswith(pref)]
        circuit=circuit.replace(line,value)
    return circuit


def event(a,o,x,keep):
    _,off=estimate(a,o)
    a=replace(a,limit=math.ceil(off+1020.))
    tag=a.tag
    row=dict(command_ns=off,pre_A=o.initial,width_ns=o.width,delay_target_ns=o.delay,R=o.extra_ohm)
    direction=1 if a.case=='local' else -1
    if direction>0:row.update(release(a,o))
    trace=[]
    original=i.grade
    def report(c,t,z):
        # Anchor the usual cut tests at command, including all pre-cut excursions.
        status=original(replace(c,limit=c.limit-off+30.),t-off+30.,z)
        crossing=np.flatnonzero(z['lead']*direction>=TRIGGER)
        onset=(t>=ORIGIN)&(t<off)
        row.update(s.energy(c,t,z))
        delta=z['ia']-z['lead']
        surge=np.argmax(z['ia']*direction*onset)
        watts=z['fast']**2*c.esr
        row.update(crossing_ns=t[crossing[0]] if len(crossing) else '',
                   actual_delay_ns=off-t[crossing[0]] if len(crossing) else '',
                   front_A=z['ia'][surge]*direction,front_ns=t[surge]-ORIGIN,
                   front_lead_A=z['lead'][surge]*direction,front_cap_A=-z['fast'][surge],
                   front_other_A=delta[surge]+z['fast'][surge],rise=abs(z['lead'][0]-direction*o.initial),
                   Wpeak=max(watts),fast_uJ=np.trapezoid(watts,t)*.001,
                   vfast_max=max(z['snub']),vfast_min=min(z['snub']),
                   source_dip_V=min(z['a']),source_peak_V=max(z['a']),
                   post_A=max(abs(z['ia'][t>=off])),trip_valid=int(len(crossing)>0 and t[crossing[0]]<off))
        row['stresses']=int(status['bounds'] and max(row['a_fraction'],row['b_fraction'])<=1.
                         and row['trip_valid'])
        if keep:
            axis=np.unique(np.r_[np.arange(0.,c.limit,5.),np.arange(0.,220.,.5),
                                 np.arange(off-5,off+300,.5)])
            vals={key:np.interp(axis,t,z[key]) for key in
                 ('a','b','ia','ib','lead','sn','fast','snub','ds1','ds2','gs1','gs2','pin')}
            trace.extend(dict(tag=tag,case=c.case,t_ns=v,**{j:y[l] for j,y in vals.items()})
                         for l,v in enumerate(axis))
        return status
    with patch.object(i,'deck',lambda c,y:body(c,y,o)),patch.object(i,'grade',report),\
         patch.object(i,'PROBES',{**i.PROBES,'fast':'I(Lfast)','snub':'V(snub)'}):
        result,_,log=i.trial(a,x)
    return dict(**result,**row),trace,log


def cases():
    # amps here indexes the inherited 10% tail criterion only. Read actual currents.
    long=dict(common_nH=3.,esl=3.,bulk_nH=8.,nH=20.,gate_nH=8.,sink=.52)
    for case in ('local','external'):
        start=Trip(case=case,amps=65. if case=='local' else -65.,temp=125.,aux=False,step=1.)
        for label,nF,esr in [('stock',100.,.04),('damped',220.,.25),('more',220.,.47),('small',22.,.04)]:
            a=replace(start,nF=nF,esr=esr)
            for j,path in enumerate(({},long)):
                if label=='small' and case=='external':continue
                yield replace(a,tag=label+str(j),**path),Onset(initial=30.),2 if j==0 else 1
            if case=='external':continue
            if label!='small':
                for key,kw in [('no_load',dict(initial=0.)),('instant',dict(width=1.)),
                         ('slow',dict(width=100.)),('resistive',dict(extra_ohm=.10)),
                         ('lag',dict(delay=1550.))]:
                    yield replace(a,tag=label+'_'+key),replace(Onset(initial=30.),**kw),1
                for key,kw in [('cold',dict(temp=25.)),('extra',dict(aux=True)),
                        ('close',dict(nH=2.)),('floor',dict(slow=True,**long)),
                        ('step',dict(step=.25))]:
                    yield replace(a,tag=label+'_'+key,**kw),Onset(initial=30.),2 if key=='step' else 1


def run(record=False):
    rows=[];logs=[];trace=[]
    with k.solvers()as tools:
        for a,o,reps in cases():
            for x in (False,True)[:reps]:
                result,samples,log=event(a,o,x,not x and a.tag.endswith(('0','1','floor')))
                rows.append(result);logs.append(log);trace+=samples
                print(len(rows),a.tag,a.case,result['solver'],result['completed'],*(
                      round(result[v],3) for v in ('front_A','block_V','gate_high','pin_high',
                      'device_A','a_fraction','actual_delay_ns','stresses') if v in result),flush=True)
    pairs=[]
    for result in s.previous.pairs(rows):
        line=[r for r in rows if r['tag']==result['tag'] and r['case']==result['case'] and r['completed']]
        spread=''
        if len(line)==2:
            spread=abs(line[0]['device_A']-line[1]['device_A'])
            if spread>=2 or line[0]['stresses']!=line[1]['stresses']:result['compare']='disagree'
        pairs.append(dict(**result,switch_gap_A=spread))
    files=cc.write('onset',[('events',b.columns(rows),False),('pairs',pairs,False),('waves',trace,True)],record)
    receipt('onset',INPUTS,dict(solvers=tools,logs=logs,runs=len(rows),
              solved=sum(z['completed'] for z in rows)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
