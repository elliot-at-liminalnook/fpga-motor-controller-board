"""Exercise a finite reference correction on motion, abrupt increments and pulse faults."""
import argparse
import csv
import cmath
import math
from itertools import product
from . import anticipate as a,increment as jump
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import tab,save,rounded
from .variants import unique

VALUES=(0.,.75,1.,1.25,1.5)
EXERCISE=(0.,1.,1.5)


def shape(root):
    def change(name,*pairs):
        p=root/'m4'/name
        s=p.read_text()
        for x,y in pairs:s=unique(s,x,y)
        p.write_text(s)
    # The integral is still driven by actual error. The additional term
    # equals beta times a one-period difference of the reference part of
    # the unsaturated controller, with no differentiated measurements.
    change('step.c',('    float d_i,q_i;', '    float d_i,q_i,prior_request;'),
           ('    float resistive;', '    float lead;'),
           ('    const float q_v=accu_q+s->kp*err+distance*s->ff_V+s->resistive*demand;',
            '''    const float correction=s->kp*(demand-h->prior_request)+s->ki*demand;
    h->prior_request=demand;
    const float q_v=accu_q+s->kp*err+distance*s->ff_V+s->lead*correction;'''))
    change('execute.hpp',('sizeof(History)==40','sizeof(History)==44'))
    change('live.cpp',('beta<=1.', 'beta<=1.5'),('s.resistive=r*beta;','s.lead=beta;'))


def motion_patch(root):
    a.patch(root)
    shape(root)


def step_patch(root):
    jump.patch(root)
    shape(root)


def effective(y,lead):
    return [now+lead*(now-old) for now,old in zip(y,[0.,*y[:-1]],strict=True)]


def sweep():
    for path in a.d.rf.CONFIGS:
        worst={k:[] for k in (*VALUES,2.)}
        for c,h,dr,dl in product(a.RANGES,(0,5),(-.05,0,.05),(-.05,0,.05)):
            p,l=a.sampled(path,c,h)
            g=a.factors(p.R*(1+dr),l*(1+dl),1.)
            y=a.unit(p,g,0.)
            margin=a.freq.margins(p,g)[1]
            responses=[(a.freq.discrete(p,hz,g)[1],1.-cmath.exp(-1j*math.tau*hz/20000))
                       for hz in range(25,1001,25)]
            for k,s in worst.items():
                endpoint=max(0.,100*(max(effective(y,k))-1))
                gain=min(abs(out*(1+k*factor)) for out,factor in responses)
                s.append((endpoint,margin,gain))
        for k,s in worst.items():
            bad=sum(z>15 or m<45 or g<math.sqrt(.5) for z,m,g in s)
            yield rounded(dict(path=path,lead=k,cases=len(s),misses=bad,
              peak_pct=max(z for z,_,_ in s),min_margin=min(m for _,m,_ in s),min_gain=min(g for _,_,g in s)))


def selected(setup,values=EXERCISE):
    for t,f,c,role,x,y,text in setup:
        if role not in ('voltage','wide','missing','third'):continue
        for lead in values:
            spec=text.rsplit(' ',2)[0]+f' 1 {lead}\n'
            yield t,f,c,lead,x,y,spec


def verify(record=False):
    grid=list(sweep())
    need(all((r['misses']>0)==(r['lead']==2.) for r in grid),'Revisit allowed reference gains')
    picks={p:{'base':(1.,0.),'voltage':(1.,0.),'integral':(1.,0.)} for p in a.d.rf.CONFIGS}
    motion=[]
    transients=[]
    pulses=[]
    traces=[]
    with (EVIDENCE/'anticipation.csv').open() as f:
        old={(r['path'],r['corner'],float(r['A'])):r for r in csv.DictReader(f) if r['fit']=='base'}
    for j,state,primary in a.execute(list(selected(a.jobs(picks))),motion_patch):
        t,f,c,lead,*_=j
        score=a.o.assess(t,f,state)
        if '_clean_' not in f:
            pulses.append(dict(lead=lead,**score))
            continue
        r=a.t.score(j,state)
        if lead==0:
            reference=old[t.path,c,float(t.run.request)]
            for k in ('peak_A','plateau_rms_A','ramp_rms_A','command_rms_A','extreme_A'):
                need(r[k]==float(reference[k]),'Reference mismatch')
        motion.append(r)
        if len(motion)%30==0:print('Motion',len(motion),flush=True)
    with (EVIDENCE/'increment.csv').open() as f:
        steps={(r['path'],r['corner'],float(r['angle_deg']),int(r['frame'])):r
               for r in csv.DictReader(f) if r['setting']=='base'}
    for j,state,secondary in a.execute(list(selected(jump.jobs(picks))),step_patch):
        t,f,c,lead,angle,*_=j
        pair=list(jump.assess(j,state))
        if lead==0:
            for s in pair:
                prior=steps[t.path,c,angle,s['frame']]
                for k in ('overshoot_pct','rise90_us','settled5_us','max_phase_A'):
                    need(s[k]==float(prior[k]),'Step mismatch')
        transients+=pair
        if c=='normal' and angle==38.:
            for r in state[280:635]:
                traces.append(dict(path=t.path,lead=lead,**{k:r[k] for k in ('frame','request_uA',
                    'winding','peak','estimate','active','latched','pulse_bad')}))
        if len(transients)%48==0:print('Increments',len(transients),flush=True)
    need(len(grid)==24 and len(motion)==120 and len(pulses)==36 and len(transients)==288,'Test inventory')
    info=dict(motion=primary,steps=secondary)
    info['sources']={s:digest(HERE/s) for s in ('shaped.py','increment.py','anticipate.py','tuned.py','frequency.py',
              'identify.py','observed.py','request_report.py','dual_input.py','evidence/identified.csv',
              'evidence/anticipation.csv','evidence/increment.csv')}
    info['tables']=[data_hash(tab(k).encode()) for k in (grid,motion,pulses,transients,traces)]
    save(EVIDENCE/'lead-grid.csv',tab(grid),record)
    save(EVIDENCE/'lead-motion.csv',tab(motion),record)
    save(EVIDENCE/'lead-faults.csv',tab(pulses),record)
    save(EVIDENCE/'lead-steps.csv',tab(transients),record)
    save(EVIDENCE/'lead-traces.csv',tab(traces),record)
    save(EVIDENCE/'lead.json',canonical(info),record)
    print('Stopped',sum(r['stop']>=0 for r in transients)//2,'over 15%',
          sum(r['overshoot_pct']!='' and r['overshoot_pct']>15. for r in transients))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
