"""Check reference shaping with peak commands and stale fitted parameters."""
import argparse
from . import shaped as h
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import rounded,save,tab
a=h.a
d=a.d
o=a.o


def scenarios():
    estimates=a.t.load_fits()
    # Include calibrated changes, then leave one or both hot constants
    # stale. The nominal case also exercises a reversed high-speed fixture.
    for path in d.rf.CONFIGS:
        for condition,cal in [('normal','normal'),('warm','warm'),('soft','soft'),
                              ('warm','normal'),('soft','normal'),('sag','normal'),('cold','normal')]:
            profile='H6' if path=='H7' else path
            ref=estimates[profile,cal,'individual']
            p=a.t.est.Trial(profile,condition).target()
            for speed in (-.25,.25):
                trial,f=d.case(path,'lead_clean_240','peak',speed,angle=71.,seed=11)
                for lead in (0.,1.,1.5):
                    text=' '.join(map(str,[p['dc'],p['R'],p['L']*1.e-6,p['switch'],p['cap']*1e-9,0,
                                          *ref,1.,lead]))+'\n'
                    yield trial,f,condition,lead,ref,a.t.actual(p),text,cal


def verify(record=False):
    jobs=list(scenarios())
    rows=[]
    points=[]
    for index,(j,state,info) in enumerate(a.execute([x[:7] for x in jobs],h.motion_patch)):
        trial,f,condition,lead,*_=j
        r=a.t.score(j,state)
        active=[z for z in state if z['active']]
        r.update(commissioned=jobs[index][-1],first_stop=next((x['frame'] for x in state if x['stop']),-1),
                 first_hard=next((x['frame'] for x in state if x['hard']),-1),
                 first_observer=next((x['frame'] for x in state if x['off']),-1),
                 max_observed_A=max(abs(x['estimate']) for x in active),
                 maximum_A=max(abs(x['winding']) for x in active),nominal_peak_A=trial.run.request,
                 at_low_rail=sum(min(x['a'],x['b'],x['c'])<=1792 for x in active))
        rows.append(rounded(r))
        if r['off']>=0:
            for item in state[max(0,r['off']-8):r['off']+1]:
                points.append(dict(row=index,**{k:item[k] for k in ('frame','request_uA','winding','estimate','peak',
                                           'active','hard','stop','latched','pulse_bad','off')}))
        if len(rows)%42==0:print('Peak',trial.path,'stops',sum(r['off']>=0 for r in rows),flush=True)
    need(len(rows)==168,'Peak inventory')
    info['sources']={s:digest(HERE/s) for s in ('lead_limits.py','shaped.py','anticipate.py','tuned.py','identify.py',
            'observed.py','request_report.py','dual_input.py','evidence/identified.csv')}
    info.update(events=points,table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'lead-limits.csv',tab(rows),record)
    save(EVIDENCE/'lead-limits.json',canonical(info),record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
