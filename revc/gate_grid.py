"""Measure switch stress and loss as gate resistance and blanking change together."""
import argparse
from dataclasses import replace
import numpy as np
from . import event_pair as ev,driven as d,spice,transistor
from .held import HERE,EVIDENCE,WORK,canonical,data_hash,digest,need
from .baseline import rounded,save,tab

R=(.5,1.,1.5,2.,2.5,3.,4.,6.)
GAPS=(10.,20.,30.,40.,60.)
AMPS=(-30.,0.,30.)
LIMIT={'pin_min_V':.01,'drain_V':.25,'shared_peak_A':.15,'overlap_nC':.75,'bridge_uJ':.04}


def nominal(r,gap,i):
    return d.Driven(pull=r,sink=r,gap=gap,current=i,step_ps=40.,after=190.)


def trials():
    for gap in GAPS:
        for r in R:
            for i in AMPS:yield nominal(r,gap,i)


def independent():
    cases=((.5,10.,-30.),(1.5,10.,-30.),(2.5,10.,-30.),(4.,10.,-30.),
           (1.5,20.,-30.),(1.5,60.,-30.),(2.5,30.,30.),(2.,40.,0.))
    for index,arg in enumerate(cases):
        for solver in ('ngspice','xyce'):
            for ps in (40.,20.,10.):
                yield index,replace(nominal(*arg),solver=solver,step_ps=ps)


def validation(rows):
    for case in dict.fromkeys(v['case'] for v in rows):
        block=[v for v in rows if v['case']==case]
        refs={(r['step_ps'],r['solver']):r for r in block}
        need(len(refs)==6,'Missing step')
        low=refs[10.,'ngspice']
        delta={}
        for k,eps in LIMIT.items():
            solver=abs(low[k]-refs[10.,'xyce'][k])
            mesh=max(abs(refs[20.,s][k]-refs[10.,s][k]) for s in ('ngspice','xyce'))
            tail=abs(low[k]-refs[40.,'ngspice'][k])
            delta.update({k:low[k],'solver_'+k:solver,'mesh_'+k:mesh,'coarse_'+k:tail})
        valid=all(max(delta['solver_'+k],delta['mesh_'+k],delta['coarse_'+k])<eps
                  for k,eps in LIMIT.items())
        yield rounded(dict(case=case,ohm=low['pull'],gap_ns=low['gap'],amps=low['current'],
                    agree=int(valid),**delta))


def aggregate(rows):
    for gap in GAPS:
        for r in R:
            part=[t for t in rows if t['gap']==gap and t['pull']==r]
            need(len(part)==len(AMPS),'Operating points')
            peak=max(part,key=lambda x:x['drain_V'])
            severe=max(part,key=lambda x:x['shared_peak_A'])
            drop=min(part,key=lambda x:x['pin_min_V'])
            labels={k for t in part for k in ev.stress(t)}
            yield rounded(dict(ohm=r,gap_ns=gap,voltage_slew=' '.join(sorted(labels)) or 'no flag',
                      over_1A=sum(t['shared_peak_A']>1. for t in part),
                      pin_min_V=drop['pin_min_V'],pin_duration_ns=max(t['pin_excess_ns'] for t in part),
                      at_pin_A=drop['current'],drain_V=peak['drain_V'],at_drain_A=peak['current'],
                      simultaneous_A=severe['shared_peak_A'],charge_nC=max(t['overlap_nC'] for t in part),
                      at_simultaneous_A=severe['current'],min_energy_uJ=min(t['bridge_uJ'] for t in part),
                      max_energy_uJ=max(t['bridge_uJ'] for t in part),
                      max_increment_W=60000.e-6*max(t['bridge_uJ'] for t in part)))


def info():
    return dict(software={k:digest(HERE/k) for k in ('driven.py','commutate.py','event_pair.py',
         'driver_curve.py','transistor.py','spice.py','gate_grid.py')},
         driver=digest(EVIDENCE/'driver-curve.json'),device=transistor.source(),solvers=spice.validate()[0])


def verify(record=False,local=False):
    if not transistor.device_model.MODEL.is_file():
        need(not record and not local,'Local model required')
        print('SKIP driver stress and loss')
        return
    base=[]
    cross=[]
    for index,task in enumerate(trials()):
        data,_,_=ev.pair(task)
        base.append(data)
        if index%12==11:
            print(index+1,task.gap,flush=True)
            (WORK/'gate-grid.csv').write_text(tab(base))
    for k,task in independent():
        keep=task.solver=='ngspice' and task.step_ps==10.
        data,_,z=ev.pair(task,keep)
        if keep:
            for j,y in enumerate(z):np.savez(WORK/f'gate-pair-{k}-{j}.npz',**y)
        cross.append(dict(case=k,**data))
    checked=list(validation(cross))
    studies=list(aggregate(base))
    print(tab(checked),flush=True)
    (WORK/'gate-validation.csv').write_text(tab(checked))
    need(len(base)==120 and len(cross)==48 and all(r['agree'] for r in checked),'Numerical comparison')
    need(not any(t['warning_count'] for t in base+cross),'Solver warning')
    need(all(abs(t['input_check_nJ'])<5. and abs(t['residual_storage_nJ'])<1.
             and t['span_last_A']<.15 and t['span_last_V']<.15 for t in base+cross),'Settling')
    need(checked[0]['pin_min_V']<-.60 and checked[1]['pin_min_V']>-.16 and
         checked[1]['shared_peak_A']>15. and checked[4]['shared_peak_A']<.01,'Review benchmark')
    dataset={'gate-grid':base,'gate-cross':cross,'gate-validation':checked,'gate-summary':studies}
    facts=info()
    facts.update(comparison=LIMIT,reports={k:data_hash(tab(x).encode()) for k,x in dataset.items()})
    for k,rows in dataset.items():save(EVIDENCE/(k+'.csv'),tab(rows),record)
    save(EVIDENCE/'gate-grid.json',canonical(facts),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    opts=parser.parse_args()
    verify(opts.record,opts.local)
