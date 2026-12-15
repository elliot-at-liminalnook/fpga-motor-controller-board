"""Component-only step tests. Replace the interpolated target and grant together."""
import argparse
import math
from statistics import fmean
from . import anticipate as a
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import tab,save,rounded
from .variants import unique

o=a.o
d=a.d
rr=a.rr


def patch(root):
    a.patch(root)
    p=root/'m4/paired_input.cpp'
    # A discontinuous test reference is intentionally injected AFTER
    # the command queue. Never attribute delivery of this edge to it.
    p.write_text(unique(p.read_text(),'        source.tick(k);','''        source.tick(k);
        if(!source.stop && c.active) {
            double fraction=k<140 ? .4*k/140. : k>=300 && k<540 ? 8./15. : .4;
            double trial=c.request*fraction;
            source.request=std::lround(trial*1.e6);
            source.monitor->allowed=std::lround(trial*8./this->sense.quantum);
        }'''))


def jobs(picks,angles=(8.,38.,68.,98.),cases=('normal','warm','soft')):
    for path in d.rf.CONFIGS:
        settings=a.t.load_fits()
        for item in a.t.trials(settings,[path],cases):
            trial,f,corner,name,x,y,text=item
            if name!='individual' or trial.run.request<1.:continue
            for angle in angles:
                setup,f=d.case(path,'lag_clean_240','work',0.,angle)
                for choice in ('base','voltage'):
                    ratio,value=picks[path][choice]
                    yield setup,f,corner,choice,angle,x,text.strip()+f' {ratio} {value}\n'


def assess(job,rows):
    t,f,corner,choice,angle,*_=job
    o.clock(rows,'lag')
    start=next((r['frame'] for r in rows if not r['active']),-1)
    for i,r in enumerate(rows):
        target=t.run.request*(.4*i/140 if i<140 else 8./15 if 300<=i<540 else .4)
        if r['active']:
            need(abs(r['sent_uA']-target*1.e6)<=.501,'Component stimulus')
            if i:need(o.check_capture(rows[i-1],r)[0]==r['pulse_bad'],'Pulse mismatch')
            encoded={c:math.floor(r[c]/8.+.5)/2. for c in 'abc'}
            rr.independent(t,f,{**r,**encoded})
    trial=dict(path=t.path,corner=corner,setting=choice,angle_deg=angle,stop=start,
               max_phase_A=max(r['peak'] for r in rows))
    for at,sign in [(300,1),(540,-1)]:
        delta=t.run.request*2/15
        before=t.run.request*(.4 if sign==1 else 8/15)
        peak=peak_relative=rise=settle=offset=pad=''
        if start<0 or start>=at+240:
            base=fmean(r['winding'] for r in rows[at-50:at])
            curve=[sign*(r['winding']-before)/delta for r in rows[at:at+240]]
            response=[sign*(r['winding']-base)/delta for r in rows[at:at+240]]
            peak=max(0.,100.*(max(curve)-1.))
            peak_relative=max(0.,100.*(max(response)-1.))
            rise=next((k*50 for k,x in enumerate(curve) if x>=.9),-1)
            last=max((k for k,x in enumerate(curve) if abs(x-1.)>.05),default=-1)
            settle=(last+1)*50 if last<239 else -1
            offset=fmean(curve[-50:])-1.
            pad=min(rr.earlier.margin(r['middle'],r['captured'],r['tx'],64,r['latest'])+r['elapsed_trim']
                    for r in rows[at:at+240])
        yield rounded(dict(**trial,frame=at,direction=sign,step_A=delta,overshoot_pct=peak,
                           rise90_us=rise,settled5_us=settle,from_mean_pct=peak_relative,
                           settled_error_A=offset*delta if offset!='' else '',reserve=pad))


def verify(record=False):
    import json
    picks=json.loads((EVIDENCE/'anticipation.json').read_text())['picks']
    scores=[]
    points=[]
    for job,rows,info in a.execute(list(jobs(picks)),patch):
        t,f,c,setting,angle,*_=job
        scores.extend(assess(job,rows))
        if c=='normal' and angle==38.:
            for r in rows[280:635]:
                points.append(dict(path=t.path,setting=setting,**{k:r[k] for k in ('frame','request_uA',
                    'winding','peak','estimate','active','latched','pulse_bad')}))
        if len(scores)%32==0:print(t.path,len(scores),'steps',flush=True)
    need(len(scores)==192,'Step coverage')
    info['sources']={s:digest(HERE/s) for s in ('increment.py','anticipate.py','tuned.py','identify.py','observed.py',
            'dual_input.py','evidence/anticipation.json','evidence/identified.csv')}
    info['tables']=[data_hash(tab(k).encode()) for k in (scores,points)]
    save(EVIDENCE/'increment.csv',tab(scores),record)
    save(EVIDENCE/'increment-trace.csv',tab(points),record)
    save(EVIDENCE/'increment.json',canonical(info),record)
    print('Stopped',sum(r['stop']>=0 for r in scores)//2,'over 15%',
          sum(r['overshoot_pct']!='' and r['overshoot_pct']>15. for r in scores))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
