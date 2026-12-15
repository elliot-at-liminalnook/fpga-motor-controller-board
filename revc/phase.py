"""Choose sampling times on one set of loads. Challenge on a different set."""
from dataclasses import replace
import argparse
import math
from statistics import fmean
from . import frontend as f, sensing, ranges
from .held import EVIDENCE,WORK,HERE,need,canonical,data_hash,digest
from .baseline import tab,rounded,save


def sample(c,when,kind='pos',speed=1.,angle=38.,trial='search',steps=1):
    label=f'{trial}_{c}_{when}_{kind}_{speed}_{angle}'
    r=f.drive('H',label,c,kind,'middle',speed,angle,steps)
    return replace(r,shift=r.shift-4*when)


def training():
    # Compare conversion instants around each carrier extremum. The
    # starting angle is fixed and all three commands get the same scale.
    for c in (3,5):
        for delay in (-3,0,3,5,6,7,8,9,10,11,12,14,16,20):
            for kind in ('zero','neg','pos','work'):
                for v in (1.,2.):
                    yield f.Test(sample(c,delay,kind,v))


def scores(batch,rows):
    for c in (3,5):
        for time in sorted({(2100-t.run.shift)//4 for t in batch}):
            part=[r for t,r in zip(batch,rows,strict=True)
                  if t.run.carrier==c and 2100-t.run.shift==time*4]
            need(len(part)==8,'Conversion set')
            small=[abs(r['error_A']) for r in part if abs(r['target_A'])<=.05]
            work=[abs(r['error_A']) for r in part if r['target_A']==30.]
            yield rounded(dict(carrier_kHz=20*c,ticks=time,delay_ns=time*1e9/42e6,
                 during=sum(r['during'] for r in part),poor=sum(r['grade']!='mean-in' for r in part),
                 max_mA=max(small)*1e3,avg_mA=fmean(small)*1e3,work_mA=max(work)*1e3))


def choose(scores_by_delay):
    choice={}
    for c in (3,5):
        part=[r for r in scores_by_delay if r['carrier_kHz']==20*c]
        need(part,'Absent carrier')
        # Minimize the count of missed means before worst small-current
        # error. Use the working-level result and delay as tie breakers.
        best=min(part,key=lambda r:(r['poor'],r['max_mA'],r['work_mA'],r['ticks']))
        choice[c]=best['ticks']
    return choice


def examine(chosen):
    for c,offset in chosen.items():
        for level in ('zero','pos','neg','work'):
            for speed,angle in ((0.,7.),(.625,131.),(-1.,255.),(1.5,16.),(-2.,89.),(2.5,205.)):
                # Test a range of sensor and trigger errors. Do not move
                # the trigger with the actual amplifier lag.
                for code,change in (('held',0),('one_before',-1),('one_after',1),
                                    ('faster',0),('slower',0),('freeze',0),('noisy',0),
                                    ('inductor',0),('matched',0),('mismatch',0)):
                    run=sample(c,offset+change,level,speed,angle,code)
                    if code=='faster':run=replace(run,lag=f.AMP*.8)
                    if code=='slower':run=replace(run,lag=f.AMP*1.2)
                    if code=='noisy':yield sensing.configuration(run,'hall')
                    elif code in ('inductor','matched','mismatch'):
                        yield f.Test(run,nH=.5,tune={'inductor':0.,'matched':1.,'mismatch':.8}[code])
                    else:yield f.Test(run,mode=2 if code=='freeze' else 1)
        for level in ('pos','neg','work','peak'):
            for speed in (-1.,1.,2.):
                for steps in (1,4):
                    run=sample(c,offset,level,speed,57.,'resolution'+str(steps),steps)
                    yield f.Test(run)
        for speed in (0.,.9,1.75,2.75,3.25):
            for level in ('zero','work','peak'):
                run=sample(c,offset,level,speed,70.,'travel')
                yield f.Test(run)


def challenge(rows):
    tags=['held','one_before','one_after','faster','slower','freeze','noisy',
          'inductor','matched','mismatch','travel']
    for c in (3,5):
        for name in tags:
            part=[r for r in rows if r['case'].startswith('H_'+name+'_'+str(c)+'_')]
            need(len(part)==(15 if name=='travel' else 24),'Missing test set '+name)
            small=[r for r in part if abs(r['target_A'])<=.05]
            regular=[r for r in part if r['target_A']==30.]
            def largest(block):
                tests=[abs(r['error_A']) for r in block if r['grade'].startswith('mean')]
                return max(tests)*1e3 if tests else ''
            yield rounded(dict(carrier_kHz=20*c,test=name,trials=len(part),
                misses=sum(r['grade']!='mean-in' for r in part),
                stops=sum(r['grade']=='stop' for r in part),outside=sum(r['grade']=='range' for r in part),
                small_mA=largest(small),work_mA=largest(regular),
                reversed=sum(r['grade'].startswith('mean') and r['target_A']*r['mean_A']<0. for r in small),
                worst_A=max(r['peak_A'] for r in part),min_clocks=min(r['budget_cycles'] for r in part)))


def agreement(rows):
    by={r['case']:r for r in rows}
    for r in rows:
        if 'resolution1_' not in r['case']:continue
        b=by[r['case'].replace('resolution1_','resolution4_')]
        yield rounded(dict(case=r['case'],grade=r['grade'],refined=b['grade'],
                 delta_mean_mA=(b['mean_A']-r['mean_A'])*1e3,delta_peak_A=b['peak_A']-r['peak_A'],
                 stop_1=r['stop_frame'],stop_4=b['stop_frame']))


def verify(record=False):
    train=list(training())
    rows,info=f.execute(train,'selection')
    report=list(scores(train,rows))
    selected=choose(report)
    print('Selected',selected,flush=True)
    need(selected=={3:8,5:9},'Reassess selection')
    cases=list(examine(selected))
    need(len(set(x.name for x in cases))==len(cases),'Duplicate test name')
    checked,meta=f.execute(cases,'examination')
    results=list(challenge(checked))
    refinement=list(agreement(checked))
    print(tab(results),flush=True)
    print(tab(refinement),flush=True)
    need(len(rows)==224 and len(checked)==558 and len(results)==22 and len(refinement)==24,
         'Timing validation coverage')
    need(all(r['grade']==r['refined'] and r['stop_1']==r['stop_4']
             and abs(r['delta_mean_mA'])<5. and abs(r['delta_peak_A'])<.15 for r in refinement),
         'Current change under refinement')
    for c in (60,100):
        by={r['test']:r for r in results if r['carrier_kHz']==c}
        need(by['held']['misses']==by['noisy']['misses']==by['matched']['misses']==0,
             'Nominal window changed')
        need(by['mismatch']['reversed']>0 and by['inductor']['stops']>0 and
             by['travel']['worst_A']>62.,'Review held-out challenges')
    tables={'phase-training':rows,'phase-choice':report,'phase-test':checked,
            'phase-challenge':results,'phase-steps':refinement}
    doc=dict(selection=info,challenge=meta,chosen={str(k):v for k,v in selected.items()},
         signature={k:digest(HERE/k) for k in ('phase.py','sensing.py','quiet.py')},
         reports={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for key,values in tables.items():save(EVIDENCE/(key+'.csv'),tab(values),record)
    save(EVIDENCE/'phase.json',canonical(doc),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
