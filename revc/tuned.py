"""Feed inferred parameters into the emulated drive, keeping the simulated motor separate."""
import argparse
import csv
from statistics import fmean
from . import identify as est
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import tab,save,rounded
from .variants import unique

o=est.o
d=o.d
rr=o.rr
CHOICES=('known','fixed','command','scaled','individual','terminal','delayed')
VARIANTS=('normal','warm','soft','sag','unreported')


def patch(root):
    o.patch(root)
    f=root/'m4/live.cpp'
    s=f.read_text()
    s=unique(s,'struct Circuit;', 'static std::ifstream tuning("tuning");\nstruct Circuit;')
    s=unique(s,'int frames=0,origin=0,oversample=0,take=0;',
             'int frames=0,origin=0,oversample=0,take=0,extra_delay=0;')
    s=unique(s,'        m.check();','''        double model_R,model_L;
        require(bool(tuning>>voltage>>m.R>>m.L>>m.switch_R>>m.pole_C>>extra_delay>>model_R>>model_L)
            && model_R>0. && model_L>0. && extra_delay>=0 && extra_delay<10,"calibration input");
        m.check();''')
    s=unique(s,'double r=m.R+m.wire_R+m.shunt_R+m.switch_R;','double r=model_R;')
    s=unique(s,'strength*r/std::expm1(frame_s*r/m.L);','strength*r/std::expm1(frame_s*r/model_L);')
    # Delay each turn-on only in the downstream plant. The independent
    # timer inputs remain on the near side of this modeled driver lag.
    s=unique(s,'            auto events=schedule();','''            auto events=schedule();
            if(extra_delay) {
                for(auto& ev:events)if(ev.type==CLOSE)ev.t+=extra_delay*tick;
                std::sort(events.begin(),events.end());
            }''')
    f.write_text(s)


def actual(cfg):
    return (cfg['R']+cfg['wire']+cfg['shunt']+cfg['switch'],cfg['L']*1.e-6)


def trials(settings,paths=d.rf.CONFIGS,corners=VARIANTS):
    for path in paths:
        profile='H6' if path=='H7' else path
        base=est.Trial(profile).target()
        for corner in corners:
            p=est.Trial(profile,corner).target()
            truth=actual(p)
            for kind in ('work',d.ranges.TINY[profile[0] if profile[0]=='H' else profile]):
                t,f=d.case(path,'lag_clean_240',kind,.25)
                # Name and inputs of all drive runs are identical except
                # the separate electrical parameters and identified values.
                for method in CHOICES:
                    if method=='known':cal=truth
                    elif method=='fixed':cal=actual(base)
                    else:cal=settings[profile,corner,method]
                    text=' '.join(map(str,[p['dc'],p['R'],p['L']*1.e-6,p['switch'],p['cap']*1.e-9,
                                  p['blank']//16-10,*cal]))+'\n'
                    yield t,f,corner,method,cal,truth,text


def load_fits():
    selected={}
    with (EVIDENCE/'identified.csv').open() as f:
        for r in csv.DictReader(f):
            if r['seed']=='1' and r['phase']=='0':
                key=(r['path'],r['corner'],r['method'])
                need(key not in selected,'Duplicate estimate')
                selected[key]=(float(r['fit_mohm'])*1.e-3,float(r['fit_uH'])*1.e-6)
    return selected


def execute(jobs):
    with rr.build(variant=patch,extra=o.FILES) as (wd,tool,info):
        info['edge_program']=rr.ex.single(wd,tool,'quick','m0/quick_edge.c','edge_stage',rr.sentry.M0)
        info['runs']=[]
        for i in range(0,len(jobs),len(CHOICES)):
            group=jobs[i:i+len(CHOICES)]
            text=''.join(o.encode(t,f) for t,f,*_ in group)
            inputs=''.join(job[-1] for job in group)
            traffic=b''.join(d.traffic(t,f) for t,f,*_ in group)
            (wd/'jobs').write_text(text)
            (wd/'tuning').write_text(inputs)
            (wd/'traffic').write_bytes(traffic)
            result=tool('bash','-ec','exec ./simulation <jobs')
            info['runs'].append(dict(stimuli=data_hash(text.encode()),configuration=data_hash(inputs.encode()),
                                    traffic=data_hash(traffic),response=data_hash(result.encode())))
            lines=iter(result.splitlines())
            for job in group:yield job,o.decode(job[0],lines),info
            need(next(lines,None) is None,'Extra drive trials')

def score(job,rows):
    t,f,corner,method,(r,l),(rt,lt),_=job
    stats=d.audit(t,f,rows)
    if stats['off']<0:
        summary=o.assess(t,f,rows)
        rms=summary['plateau_rms_A']
        peak=summary['plateau_peak_A']
        reserve=summary['margin_ticks']
    else:
        # Preserve stops if a bad fit drives a protection limit.
        o.clock(rows,'lag')
        rms=peak=reserve=''
        for i,row in enumerate(rows):
            if i and row['active']:
                need(o.check_capture(rows[i-1],row)[0]==row['pulse_bad'],'Monitor disagreement')
    error=[x['winding']-x['request_uA']*1e-6 for x in rows if x['active']]
    need(error,'No active periods')
    return rounded(dict(path=t.path,corner=corner,fit=method,A=t.run.request,
              speed_rad_s=t.run.speed,R_error_pct=100*(r/rt-1),L_error_pct=100*(l/lt-1),
              frames=len(error),off=stats['off'],peak_A=stats['peak_A'],reserve=reserve,
              plateau_rms_A=rms,max_plateau_A=peak,command_rms_A=o.sqrtmean(error),
              ramp_rms_A=o.sqrtmean(error[290:510]) if len(error)>=510 else '',
              extreme_A=max(map(abs,error)),mean_A=fmean(error)))


def verify(record=False):
    jobs=list(trials(load_fits()))
    rows=[]
    tracks=[]
    known={}
    for job,state,info in execute(jobs):
        t,f,corner,method,cal,truth,_=job
        r=score(job,state)
        if method=='known':
            known=r
            baseline=state
        if method=='fixed' and corner in ('normal','sag','unreported'):
            need(baseline==state,'Same settings did not reproduce')
        need(t.path==known['path'] and t.run.request==known['A'] and corner==known['corner'],'Wrong reference')
        r.update(trial=t.name,mean_change_A=fmean(abs(x['winding']-y['winding'])
                 for x,y in zip(state,baseline,strict=True)),
                 delta_rms_A=r['command_rms_A']-known['command_rms_A'])
        rows.append(rounded(r))
        if t.path=='H6' and corner in ('soft','warm') and t.run.request==30. and method in ('known','fixed','individual'):
            for a in state[280:520]:
                tracks.append(dict(method=method,corner=corner,**{k:a[k] for k in
                    ('frame','request_uA','winding','estimate','peak','active','pulse_bad','off')}))
        if len(rows)%14==0:print(len(rows),t.path,corner,'stops',sum(z['off']>=0 for z in rows),flush=True)
    need(len(rows)==280 and len(tracks)==1440,'Tuning inventory')
    info['sources']={s:digest(HERE/s) for s in ('tuned.py','identify.py','observed.py','paced.py','request_report.py',
                                             'dual_input.py','evidence/identified.csv','evidence/identification.json')}
    info['tables']=[data_hash(tab(k).encode()) for k in (rows,tracks)]
    save(EVIDENCE/'tuned.csv',tab(rows),record)
    save(EVIDENCE/'tuning-trace.csv',tab(tracks),record)
    save(EVIDENCE/'tuned.json',canonical(info),record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
