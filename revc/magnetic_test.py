"""Challenge new magnetic feedback on held-out speeds, drift and interference."""
from dataclasses import replace
import argparse
from . import magnetic as m
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save,tab,rounded

MOTIONS=((0.,7.),(.625,131.),(-1.,255.),(1.5,16.),(-2.,89.),(2.5,205.),(4.,45.))
VARIANTS={
    'trimmed':{},
    'hot':dict(delta=.003,offset=.060),
    'asreceived':dict(delta=.004,offset=.040),
    'pickup':dict(pulse=10.,width=250.),
    'extreme':dict(pulse=-100.,width=500.),
    'inductance':dict(nH=.5,tune=.8),
    'unfiltered':dict(nH=2.9),
}


def trials():
    for key in ('7','20early'):
        for model in ('step','tone'):
            for label,params in VARIANTS.items():
                # Keep full motion and comparison set on the nominal inputs.
                moves=MOTIONS if label=='trimmed' else (MOTIONS[0],MOTIONS[2],MOTIONS[5],MOTIONS[6])
                for i,(speed,angle) in enumerate(moves):
                    for k in ('zero','neg','pos','work'):
                        yield m.setup(key,model,k,speed,angle,label,**params,seed=211711+7919*MOTIONS.index((speed,angle)))
            for error in ('ok','half','common','invert'):
                t=m.setup(key,model,'work',1.,38.,'fault'+error,test=error)
                r=replace(t.analog.run,frames=580,origin=240,tail_n=200)
                yield replace(t,analog=replace(t.analog,run=r))
            for k in ('neg','work','peak'):
                for steps in (1,4):
                    yield m.setup(key,model,k,1.,93.,'refine'+str(steps),steps=steps)


def groups(rows):
    for n in (7,20):
        for model in ('step','tone'):
            for label in VARIANTS:
                block=[r for r in rows if r['groups']==n and r['model']==model and
                       r['label'].startswith(label+'_')]
                need(len(block)==(28 if label=='trimmed' else 16),'Holdout coverage')
                def maximum(selection):
                    pick=[abs(r['error_A']) for r in block if selection(r) and r['stop']==-1]
                    return 1000.*max(pick) if pick else ''
                regular=[r for r in block if abs(r['speed_rad_s'])<31.]
                yield rounded(dict(groups=n,model=model,variant=label,cases=len(block),
                  stops=sum(r['stop']>=0 for r in block),misses=sum(r['grade']!='mean-in' for r in block),
                  nominal_motion=len(regular),nominal_misses=sum(r['grade']!='mean-in' for r in regular),
                  small_mA=maximum(lambda r:r['command_A']<=.05),work_mA=maximum(lambda r:r['command_A']>1.),
                  slow_small_mA=maximum(lambda r:r['command_A']<=.05 and abs(r['speed_rad_s'])<31.),
                  reverse=sum(r['wrong_direction'] for r in block),
                  delayed=sum(r['early_busy'] for r in block),spare=min(r['spare_busy'] for r in block),
                  peak_transient_A=max(r['disturbance_A'] for r in block)))


def verify(record=False):
    batch=list(trials())
    rows,info=m.run(batch,'magnetic-test',('magnetic_test.py',))
    roll=list(groups(rows))
    print(tab(roll))
    by={r['case']:r for r in rows}
    refinement=[]
    for test,r in zip(batch,rows,strict=True):
        if r['label'].startswith('fault'):
            failure=r['demand']
            if failure in ('half','invert'):
                need(r['stop']==test.analog.run.origin and r['last_stop']==4,'Failed sensing comparison')
            else:
                need(r['stop']==-1 and (r['mean_A']>55. if failure=='common' else
                     abs(r['mean_A']-30.)<.17),'Unexpected shared gain response')
        if not r['label'].startswith('refine1'):continue
        fine=by[r['case'].replace('refine1','refine4')]
        refinement.append(rounded(dict(case=r['case'],first=r['grade'],second=fine['grade'],
             change_mA=(fine['mean_A']-r['mean_A'])*1000.,change_peak_A=fine['peak_A']-r['peak_A'])))
    print(tab(refinement))
    need(len(batch)==536 and len(roll)==28 and len(refinement)==12,'Magnetic challenge coverage')
    def total(variant,k):
        return sum(r[k] for r in roll if r['variant']==variant)
    need(total('trimmed','misses')==1 and total('trimmed','nominal_misses')==0 and
         total('unfiltered','stops')==26 and total('extreme','reverse')==6 and
         total('inductance','stops')==0,'Reassess magnetic backup sensitivity')
    need(all(r['first']==r['second'] and abs(r['change_mA'])<3.
             and abs(r['change_peak_A'])<.006 for r in refinement),'Integration changed')
    tables={'magnetic-test':rows,'magnetic-groups':roll,'magnetic-refinement':refinement}
    info.update(reports={k:data_hash(tab(z).encode()) for k,z in tables.items()})
    for key,z in tables.items():save(EVIDENCE/(key+'.csv'),tab(z),record)
    save(EVIDENCE/'magnetic-test.json',canonical(info),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
