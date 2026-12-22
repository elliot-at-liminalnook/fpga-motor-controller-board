"""Replay the eight machines after the vote. Keep work, lag and loading separate."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from . import passive as m,coast_compare as cc
from .records import check,receipt,EVIDENCE

INPUTS=[*m.INPUTS,'docs/rev-e/CUT-TEST.md',EVIDENCE/'uncouple.json',__file__]
LAGS=[0.,.5,3.375,5.,20.,50.,100.,200.,500.]
AXES=['terminal_V','cap_V','phase_A','negative_Nms','path_J','tail_s']
PICKS={'frozen','moving_stale','low_stale','neg_stale','stale_slow'}
PLAN=[
 ('drive',m.Circuit()),
 ('light',m.Circuit(47.e-6,.04)),
 ('short',m.Circuit(short=True)),
 ('rotor',m.Circuit()),
 ('rotor_short',m.Circuit(short=True))]


def jobs(rows):
    for x in rows:
        for name,path in PLAN:
            if name!='drive' and x['delay_us']!=.5:continue
            if name.startswith('rotor'):
                if not x['J']:continue
                path=replace(path,inertia=x['J'])
            yield x,name,path


def cases(fn,job):
    x,name,path=job
    ns=50. if path.short else 6.25
    earlier,_=m.study(fn,x,ns*2.e-9,path=path)
    plot=(x['episode'] in PICKS and x['delay_us']==.5 and name in {'drive','short'})
    r,f=m.study(fn,x,ns*1.e-9,path=path,every=(40 if path.short else 32) if plot else 0)
    check(abs(r['initial_J']-x['field_J'])<1.e-12,'initial state')
    limit=path.Cdc*x['bus']**2
    scale=x['K']*x['limit_A']
    check(abs(r['torque_Nm']-x['torque'])<max(1.e-6,scale*1.e-5),'angular model')
    change={f'change_{k}':r[k]-earlier[k] for k in AXES}
    # Numerical discrepancies must be visible at the comparison thresholds.
    row=dict(number=int(x['number']),motor=x['motor'],episode=x['episode'],event=x['event'],
            model=name,delay_us=x['delay_us'],at_us=x['elapsed_us'],dt_ns=ns,stage=x['stage'],
            omega=x['omega'],input_V=x['bus'],inertia=path.inertia,speed_unqualified=int(x['above_disk']),
            edge=int(x['switching']),limit_A=x['limit_A'],previous_peak=x['peak'],
            previous_Nms=x['impulse'],before_wrong=int(x['reversed']),before_high=int(x['high']),
            **r,**change,
            above=int(r['phase_A']>x['limit_A']),rise_V=r['terminal_V']-x['bus'],
            relative=2.*r['cap_J']/limit,mean_down_Nm=r['negative_Nms']/.002,
            late=int(r['last_A']>.01),reversed=int(r['negative_Nms']>0.),
            hflip=int((r['phase_A']>x['limit_A'])!=(earlier['phase_A']>x['limit_A'])))
    trace=[]
    if plot:
        for values in zip(*f.values(),strict=True):
            trace.append(dict(number=int(x['number']),model=name,**dict(zip(f,values,strict=True))))
    return row,trace


def collect(rows):
    for key,r in cc.group(rows,['model','delay_us']):
        yield dict(**key,n=len(r),**{k:sum(t[k] for t in r) for k in
              ('above','late','reversed','hflip','edge','speed_unqualified')},
            **{k:max(t[k] for t in r) for k in
               ('terminal_V','rise_V','phase_A','tail_s','cap_J','path_J','rectifier_J',
                'rectified_Nms','negative_Nms','residual_J','numerical_J','rotation_error_J')},**{'change_'+k:max(abs(t['change_'+k]) for t in r) for k in AXES})


def run(workers=1,record=False):
    check(1<=workers<=4,'workers')
    program,info=m.library()
    fn=m.connect(program)
    readings=m.snapshots()
    check(sorted({t['delay_us'] for t in readings})==LAGS,'delay coverage')
    rows=[]
    trace=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for result,history in pool.map(lambda job:cases(fn,job),jobs(readings)):
            rows.append(result)
            trace.extend(history)
    summary=list(collect(rows))
    for r in summary:
        print(r['model'],r['delay_us'],r['n'],r['above'],r['late'],r['rise_V'],r['tail_s'],r['path_J'])
    files=cc.write('tail',[('cases',rows,True),('trace',trace,True),('summary',summary,False)],record)
    receipt('tail',INPUTS,dict(program=info,cases=len(rows),traces=len(trace)),record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--workers',type=int,default=1)
    run(**vars(p.parse_args()))
