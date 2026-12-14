"""Freeze the actual two-axis pulse outputs at different instants."""
from dataclasses import dataclass,asdict,replace
import argparse
import math
import shutil
import subprocess as sp
from .trials import PLANT,model,build,analog,HDL,HERE,EVIDENCE,need,canonical,digest
from .baseline import tab,rounded,save


@dataclass(frozen=True)
class Test:
    name:str
    amps:float=-25.
    volts:float=33.6
    speed:float=12.
    angle:float=0.
    uH:float=16.
    comparator_ns:float=320.
    corner:int=1
    stride:int=36
    refine:int=1
    extended:int=1

    def line(self):
        return ' '.join(map(str,asdict(self).values()))+'\n'


FIELDS='''gates conducting initial_A initial_q_A peak_A contact peak_tick phase_tick
          withdrawal_tick last_tick tail_A low_q_A high_q_A impulse_Nms initial_J max_J'''.split()


def run(tests):
    model.check_sources()
    analog.verify()
    trial=model.target('tools/stall.cpp',extra=PLANT)
    exe=build.compile_top('stall',trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    out=sp.check_output(['nice','-n','12',str(exe)],cwd=exe.parent,env=build.environment(),timeout=480,
                        input=''.join(t.line() for t in tests),text=True)
    rows=[]
    blocked=[]
    for s in out.splitlines():
        code,name,offset,rule,*xs=s.split()
        if code=='X':
            blocked.append(dict(case=name,offset=int(offset),first_trip_tick=int(rule),feedback=int(xs[0])))
            continue
        need(code=='R','Unrecognized freeze')
        data=dict(zip(FIELDS,map(float,xs),strict=True))
        need(all(map(math.isfinite,data.values())),'Freeze data')
        rows.append(rounded(dict(case=name,tick=int(offset),rule=rule,**data)))
    return rows,blocked,dict(inputs=build.inputs(trial),tools=build.versions(),flags=trial.flags,
                 python=digest(HERE/'stall.py'),cases=list(map(asdict,tests)))


def jobs(fine=False):
    for name,amps,v,w,L,ns,corner in (
        ('base',-25.,33.6,12.,16.,320.,1),
        ('regen',-30.,33.6,12.,16.,650.,2),
        ('forward',30.,33.6,12.,16.,650.,2),
        ('stationary',30.,33.6,0.,16.,650.,2),
        ('zero_request',0.,33.6,12.,16.,650.,2),
        ('depleted',30.,23.2,12.,8.8,650.,2),
        ('high',30.,42.,12.,8.8,650.,2),
        ('stress',30.,50.4,12.,8.8,650.,2),
        ('stress_reverse',-30.,50.4,12.,8.8,650.,2),
        ('stress_angle',30.,50.4,12.,16.,320.,1),
        ('early',30.,50.4,12.,8.8,320.,0),
        ('rated',30.,50.4,12.,16.,320.,1)):
        case=Test(name,amps,v,w,30. if name=='stress_angle' else 0.,L,ns,corner)
        if fine:
            if name in ('base','stress','stress_reverse','zero_request'):
                yield replace(case,name='all_'+name,stride=1,extended=0)
        else:
            yield case
            if name in ('base','stress'):
                yield replace(case,name='fine_'+name,refine=2)
                yield replace(case,name='finer_'+name,refine=4)
                for deg in (15.,30.,45.,60.,90.,150.,270.):
                    yield replace(case,name=name+'_at_'+str(int(deg)),angle=deg,extended=0)


def summarize(rows,blocked,info):
    from collections import defaultdict
    from .held import data_hash
    groups=defaultdict(list)
    for row in rows:
        groups[(row['case'],row['rule'])].append(row)
    cases={x['name']:x for x in info['cases']}
    need(not blocked and {k for k,rule in groups}==set(cases),'Pre-fault controller did not run')
    summary=[]
    important=[]
    series=[]
    numerical=[]
    for (name,rule),z in sorted(groups.items()):
        t=cases[name]
        offsets={v['tick'] for v in z}
        need(len(offsets)==len(z) and set(range(0,1800,t['stride']))<=offsets,
             'Incomplete freeze window '+name)
        w=max(z,key=lambda y:y['peak_A'])
        peaks=[y['peak_A'] for y in z]
        active=[y['withdrawal_tick'] for y in z if y['withdrawal_tick']>=0]
        timed=sum(a>=125. for a in peaks)
        if rule not in ('missing','writer'):
            need(len(active)==len(z) and not timed,'Uncontained '+name+' '+rule)
        if rule=='quick':
            need(max(active)<=36 and max(y['last_tick'] for y in z)<=50 and max(peaks)<45.,
                 'Early halt estimate')
        if rule=='writer_guard':
            need(max(active)<=2160,'No response to frozen writer')
        summary.append(rounded(dict(**t,rule=rule,starts=len(z),peak_A=max(peaks),
            peak_tick=w['tick'],over_60=sum(a>60 for a in peaks),over_72=sum(a>72 for a in peaks),
            phase_events=sum(v['phase_tick']>=0 for v in z),still_granted=len(z)-len(active),
            stopped_at_125=timed,slowest_grant_removal_us=max(active)/36 if active else '',
            peak_end_A=max(v['tail_A'] for v in z),max_abs_impulse_mNms=max(abs(x['impulse_Nms']) for x in z)*1e3,
            field_A_mJ=max(x['max_J'] for x in z)*1e3)))
        important.append(w)
        if name.startswith('all_'):
            series.extend(rounded(dict(case=name,tick=a['tick'],rule=rule,commands=a['gates'],
                conduction=a['conducting'],peak_A=a['peak_A'],withdrawal_tick=a['withdrawal_tick']))
                for a in z)
        if name in ('base','stress'):
            x,y=({e['tick']:e for e in groups[(prefix+name,rule)]} for prefix in ('fine_','finer_'))
            need(set(x)==set(y)==offsets,'Inconsistent refinement')
            a=max(abs(v['peak_A']-x[v['tick']]['peak_A']) for v in z)
            b=max(abs(x[k]['peak_A']-y[k]['peak_A']) for k in x)
            need(b<.12,'Review numerical sensitivity')
            numerical.append(rounded(dict(case=name,rule=rule,first_delta_A=a,second_delta_A=b)))
    need(len(series)==4*2*1800 and len(numerical)==16,'Freeze sweep coverage')
    info.update(rows_sha256=data_hash(tab(rows).encode()),blocked=blocked,
        numerical=numerical,count=len(rows),
        scope='Executed contacts frozen into modeled electronics. Fixed rail and imposed speed. '
              'Fast and pattern veto latencies are independent feasibility bounds.')
    return summary,important,series,info


def verify(record=False):
    summary,worst,series,info=summarize(*run([*jobs(),*jobs(True)]))
    save(EVIDENCE/'stall.csv',tab(summary),record)
    save(EVIDENCE/'stall-worst.csv',tab(worst),record)
    save(EVIDENCE/'stall-phase.csv',tab(series),record)
    save(EVIDENCE/'stall.json',canonical(info),record)
    print(info['count'],'PWM freezes,',len(summary),'groups,',
          sum(r['over_72'] for r in summary if r['name'].startswith('all_') and r['rule']=='watch'),
          'dense reference points above 72 A')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
