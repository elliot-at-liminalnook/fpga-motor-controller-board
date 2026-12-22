"""LMG1205 hypotheses driving the same EPC2361 model and switching loop as the LMG1210 study."""
from dataclasses import dataclass,replace
from multiprocessing import get_context
from unittest.mock import patch
from math import atanh
from scipy.optimize import brentq
from . import load_line as line
from .load_line import (product,circuit,gate_grid,check,cc,em,pe,ev,argparse,receipt,EVIDENCE)
from . import recharge
from revc import driver_curve as dc

INPUTS=[*recharge.INPUTS,recharge.__file__,*line.INPUTS,line.__file__,__file__,
        dc.__file__,EVIDENCE/'recharge.json',EVIDENCE/'line.json']
AMPS=(-72.,-56.,-25.,-1.,0.,1.,25.,56.,72.)
SELECT=(-72.,-56.,0.,56.,72.)


def curves(kind):
    """Match specified loads, or the static voltage points, independently."""
    def typical(drop,amps):
        def shape(s):return dc.PathIV(s,drop/atanh(.1/s),0.)
        return shape(brentq(lambda q:shape(q).current(5.)-amps,amps,amps*1.5))
    static=(typical(.21,1.2),typical(.06,5.))
    transient=tuple(p.strength(p.duration()/delay)for p,delay in zip(static,(7.,3.5)))
    check(kind in ('dc','load','split','other'),'driver approximation')
    return {'dc':static,'load':transient,'split':(static[0],transient[1]),
            'other':(transient[0],static[1])}[kind]


@dataclass(frozen=True)
class Run:
    label:str
    characteristic:str='load'
    volts:float=42.
    low:float=5.15
    high:float=4.45
    loop:float=.8
    gap:float=0.
    t:float=125.
    ohms:float=4.7
    common:float=.05


VENUES=(Run('low',high=4.1),Run('work'),Run('static','dc'),Run('unequal','split',gap=-8.),
        Run('reverse','other',gap=8.),Run('clamp','split',47.,5.25,5.25,gap=-8.),
        Run('full','split',55.,5.25,5.25,gap=-8.),
        Run('wide','split',55.,5.25,5.25,loop=3.,gap=-8.,common=.15),
        Run('cool','dc',47.,5.25,5.25,t=0.,gap=-8.))


def jobs():
    for z,amps in product(VENUES,AMPS):
        yield z,amps,50.,'ngspice'
        if amps in SELECT:
            for solver in ('ngspice','xyce'):yield z,amps,25.,solver


def event(job):
    z,amps,step,solver=job
    approx=curves(z.characteristic)
    base=pe.mode(z.volts)
    setup=replace(base.corner,driver='projected',delta=z.gap,boost=z.high,lower=z.low,
             loop=z.loop,temp=z.t,common=z.common)
    mode=replace(base,name=z.label,corner=setup,r=z.ohms)
    info=dict(label=z.label,kind=z.characteristic,input_A=amps,step=step,engine=solver)
    # No change to the C circuit or source. Both pins use the same external
    # resistor. A physical split-output driver has unmodeled pin inductance.
    with patch.object(ev.d,'paths',lambda name:approx):
        try:
            data,_=em.capture(mode,amps,ps=step,solver=solver,tail=395.,keep=True)
        except (ValueError,RuntimeError)as err:
            return info,None,type(err).__name__
    flags=[]
    checks={'gate':data['gmax_V']<=6. and data['gmin_V']>=-4.,
          'fet':data['drain_V']<100.,'slew':data['slope_V_ns']<=50.,
          'output':data['pin_min_V']>=-.3 and data['pin_above_V']<=.3,
          'self':data['hb_max_V']<=100. and data['hb_min_V']>=0.,
          'switch':data['min_phase_V']>=-5. and data['phase_max_V']<=90.,
          'together':data['shared_peak_A']<=1.,'tail':not data['quality']}
    flags=[k for k,test in checks.items()if not test]
    return info,dict(info,**data,issues=' '.join(flags),inside=int(not flags)),''


def comparisons(cases):
    pairs=[]
    for z,amps in product(VENUES,SELECT):
        for rule,x,y in [('step',(50.,'ngspice'),(25.,'ngspice')),
                         ('solver',(25.,'ngspice'),(25.,'xyce'))]:
            a=cases.get((z,amps,*x));b=cases.get((z,amps,*y))
            values={k:abs(b[k]-a[k]) if a and b else ''for k in line.LIMIT}
            diff=[k for k,limit in line.LIMIT.items()if values[k]!=''and values[k]>=limit]
            if a and b and a['issues']!=b['issues']:diff.append('decision')
            status='incomplete'if not a or not b else 'different' if diff else 'close'
            pairs.append(dict(label=z.label,input_A=amps,method=rule,result=status,
                         difference=' '.join(diff),**values))
    return pairs


def run(record=False,workers=1):
    check(1<=workers<=4,'process limit')
    tasks=list(jobs());lookup={};attempts=[]
    with circuit.solvers():
        meta=gate_grid.info()
        check(meta['device']==line.SETUP['device'],'check EPC2361 model')
        with get_context('fork').Pool(workers) as pool:
            for n,(key,(info,result,reason)) in enumerate(zip(tasks,pool.imap(event,tasks),strict=True),1):
                attempts.append(dict(info,solved=int(bool(result)),error=reason))
                if result:lookup[key]=result
                if n%10==0:print(n,len(tasks),len(lookup),flush=True)
    pairs=comparisons(lookup)
    curves_data=[dict(choice=choice,pin=pin,duration=c.duration(),at_5V=c.current(5.),
             at_test=c.current(.21 if pin=='pull'else .06),**vars(c))for choice in ('dc','load')
             for pin,c in zip(('pull','sink'),curves(choice))]
    files=cc.write('small_edge',[('stages',curves_data,False),('runs',attempts,False),
        ('cases',list(lookup.values()),True),('comparison',pairs,False)],record)
    receipt('small_edge',INPUTS,dict(tasks=len(tasks),solved=len(lookup),sources=meta),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
