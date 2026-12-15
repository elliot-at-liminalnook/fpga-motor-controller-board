"""Test whether gate timing and bias explain published half-bridge transients."""
from dataclasses import replace,asdict
import argparse
import math
from . import driven as d,probe_response as p,edge_fit as fit,transistor,spice
from .held import HERE,EVIDENCE,WORK,digest,data_hash,canonical,need
from .baseline import rounded,tab,save


def setups():
    # The delays below represent independent turn-on minus turn-off
    # mismatches around the published example. They are not rated inputs.
    x=p.chosen()
    for temperature in (25.,100.):
        for lower,boost in ((5.,5.),(4.7,4.7),(5.,4.6)):
            for output in (10.,80.):
                for gap in (4.,7.,10.,13.,16.):
                    yield d.Driven(loop=x.loop,common=x.common,gate=x.gate,hf=x.hf,driver='upi',
                        lower=lower,boost=boost,output_pf=output,temp=temperature,gap=gap,
                        pull=1.,sink=.47,step_ps=40.,after=145.)


def trial(index,task,load,source):
    z,meta=d.run(task)
    r=d.report(task,z)
    v=p.measure(z,task.up,task.before,source,'gauss',1.)
    raw=p.measure(z,task.up,task.before,source,'ideal',0.)
    return rounded(dict(index=index,load=load,**asdict(task),**v,raw_V=raw['swing_V'],
                    raw_ns=raw['width_ns'],drain_V=r['drain_V'],overlap_A=r['shared_peak_A'],
                    gate_top_V=r['gmax_V'],gate_bottom_V=r['gmin_V'],
                    residual_V_last=r['span_last_V'],balance_nJ=r['balance_nJ'],
                    warnings=len(meta['warnings']),hash=meta['sha256']))


def pick(rows):
    # Gaps can differ between directions. All other conditions are common.
    bank={}
    for r in rows:
        need(r['load']==0 and not r['warnings'],'Fit data')
        tag=(r['lower'],r['boost'],r['temp'],r['output_pf'])
        bank.setdefault(tag,{True:[],False:[]})[r['up']].append(r)
    fit_pairs=[]
    for entry in bank.values():
        if not all(entry.values()):continue
        selected={up:min(rows,key=lambda x:x['score']) for up,rows in entry.items()}
        fit_pairs.append((math.hypot(*(t['score'] for t in selected.values())),selected))
    need(fit_pairs,'Complete example')
    return min(fit_pairs,key=lambda x:x[0])[1]


def verify(record=False,local=False):
    if not transistor.device_model.MODEL.is_file():
        need(not record and not local,'Missing EPC transistor model')
        print('SKIP reference driver')
        return
    source=fit.source()
    amps=p.supply()
    setup=list(setups())
    rows=[]
    for i,t in enumerate(setup):
        for up in (True,False):
            s=replace(t,current=amps[0,up],up=up)
            rows.append(trial(i,s,0,source[0,up]))
        if i%5==0:
            (WORK/'reference-driver-training.csv').write_text(tab(rows))
            print(i+1,len(rows),flush=True)
    winner=pick(rows)
    print('Selected',winner[True]['index'],winner[False]['index'],flush=True)
    cases=[]
    for (load,up),current in amps.items():
        for solver in ('ngspice','xyce'):
            for step in (40.,20.):
                j=winner[up]['index']
                t=replace(setup[j],current=current,up=up,solver=solver,step_ps=step)
                cases.append(trial(j,t,load,source[load,up]))
    need(len(rows)==120 and len(cases)==24 and not any(r['warnings'] for r in rows+cases),'Coverage')
    for k in range(0,len(cases),4):
        group=cases[k:k+4]
        for name,tolerance in (('width_ns',.05),('swing_V',.15),('drain_V',.25)):
            v=[r[name] for r in group]
            need(max(v)-min(v)<tolerance,'Disagreement '+name)
        a=group[1]
        print(a['load'],a['up'],a['width_ns'],a['swing_V'],a['match'])
    data={'reference-driver-training':rows,'reference-driver':cases}
    info=dict(inputs={p.name:digest(p) for p in (p.CURRENTS,p.REFERENCE,fit.TABLE,EVIDENCE/'driver-curve.json')},
          source={k:digest(HERE/k) for k in ('reference_driver.py','driven.py','probe_response.py',
                   'edge_fit.py','commutate.py','driver_curve.py','spice.py')},
          attribution=transistor.source(),upstream=spice.validate()[0],
          selected=[winner[t]['index'] for t in (True,False)],
          reports={k:data_hash(tab(v).encode()) for k,v in data.items()})
    for name,items in data.items():save(EVIDENCE/(name+'.csv'),tab(items),record)
    save(EVIDENCE/'reference-driver.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    opts=parser.parse_args()
    verify(opts.record,opts.local)
