"""Compare backup current technologies under identical digital trip rules."""
from dataclasses import replace
from collections import Counter
import math
import argparse
from . import frontend as f,quiet as q
from .held import HERE,WORK,EVIDENCE,need,digest,canonical,data_hash
from .baseline import tab,save,rounded


def configuration(drive,channel,state='trimmed',level=1.,seed=645851):
    R=f.SHUNT[drive.motor]
    dual=channel=='dual'
    need((dual and drive.motor=='P') or channel in ('hall','wide','narrow'),'Receiver kind')
    need(channel!='narrow' or state=='trimmed','No transfer of drift data between sensors')
    lag={'hall':500.,'wide':f.AMP,'dual':1.e9/(math.tau*400000.),
         'narrow':1.e9/(math.tau*250000.)}[channel]
    density=40.e-9/R if dual else 170.e-6 if channel=='narrow' else 130.e-6
    noise=q.Check(drive.motor,channel,state,multiplier=level)
    _,a,sa,b,sb,_=noise.params()
    t=f.Test(drive,noise=level,witness=level,adc=.5,
             other_lag=lag,other_density=density,other_offset=b,offset=a,seed=seed,
             conductor=R if dual else .0007,
             other_limit=1.45/(R*50.) if dual else 0.)
    for one,two in zip(t.sigmas(),(sa,sb),strict=True):
        need(abs(math.hypot(one,t.adc*3.3/4096/t.scale)-two)<1.e-11,'Analog scaling')
    return t


def trials():
    for channel in ('hall','wide','narrow','dual'):
        # 100 ms per trial at zero command with switching present.
        for seed in range(16):
            r=f.drive('P',f'idle_{channel}_{seed}',3,'zero',speed=0.)
            yield configuration(replace(r,frames=2000,tail_n=1800),
                                channel,seed=1588201+seed*7919)
    for part in ('P','arm','H'):
        for channel in (('hall','dual') if part=='P' else ('hall','wide')):
            for state in q.CONDITION:
                for k in ('zero','pos','neg','work','peak'):
                    for speed in (0.,1.):
                        r=f.drive(part,f'check_{channel}_{state}_{k}_{speed}',3,k,speed=speed)
                        yield configuration(r,channel,state)
            for k in ('work','zero'):
                for fault in ('ok','half','invert','common'):
                    # Moderate positive demand leaves room for a common
                    # measurement error without deliberately clipping.
                    r=f.drive(part,f'fault_{channel}_{k}_{fault}',3,k,speed=0.,angle=0.)
                    r=replace(r,test=fault,origin=240,frames=640,tail_n=250)
                    yield configuration(r,channel)
            if channel=='dual':
                for mode in (1,2):
                    for lag in (.5,2.9,4.9):
                        for correction in (0.,.8,1.,1.2):
                            for k in ('work','pos'):
                                r=f.drive('P',f'transfer_{mode}_{lag}_{correction}_{k}',3,k)
                                yield replace(configuration(r,'dual'),nH=lag,tune=correction,mode=mode,
                                              other_nH=lag,other_tune=correction)


def score(test,row):
    if test.run.test=='ok':return row['grade']
    t=row['stop_frame']
    if 0<=t<test.run.origin:return 'preexisting stop'
    if t>=0:
        return 'zero stop' if test.run.request==0. else 'fault trip'
    if test.run.request==0.:return 'quiet on zero'
    return 'escaped'


def verify(record=False):
    batch=list(trials())
    need(len(batch)==len({t.name for t in batch}),'Repeated sensing case')
    rows,info=f.execute(batch,'sensing')
    for t,r in zip(batch,rows,strict=True):
        r['outcome']=score(t,r)
        r['fault_delay_us']=(r['stop_frame']-t.run.origin)*50 if (
             t.run.test!='ok' and r['stop_frame']>=t.run.origin) else ''
    for tag in ('idle','check','transfer','fault'):
        print(tag,Counter(r['outcome'] for r in rows if '_'+tag+'_' in r['case']),flush=True)
    for channel in ('hall','wide','narrow','dual'):
        idle=[r for r in rows if 'idle_'+channel+'_' in r['case']]
        need(len(idle)==16,'idle trials')
        print('Stops per 16 at rest',channel,sum(r['grade']=='stop' for r in idle),flush=True)
    for r in rows:
        if '_fault_' in r['case'] and r['target_A']!=0.:
            print(*(r[k] for k in ('case','mean_A','peak_A','stop_frame','stop_flags','outcome')),
                  flush=True)
    label={r['case']:r for r in rows}
    for motor,candidate in [('P','dual'),('arm','hall'),('H','hall')]:
        tag=f'{motor}_fault_{candidate}_work_'
        need(label[tag+'ok']['stop_frame']==-1,'False stop '+tag)
        for failure in ('invert','half'):
            need(label[tag+failure]['outcome']=='fault trip','Missed primary fault '+tag+failure)
        need(label[tag+'common']['outcome']=='escaped','Check common gain '+tag)
    need(len(batch)==340 and not any(r['grade']=='stop' for r in rows
             if 'P_idle_dual_' in r['case']),'Check redundant shunt')
    need(sum(r['grade']=='stop' for r in rows if 'P_idle_hall_' in r['case'])>=5,
         'Review Hall noise sensitivity')
    need(label['H_fault_hall_work_common']['mean_A']>55. and
         label['H_check_hall_trimmed_neg_1.0']['mean_A']>0.,'Check hidden errors')
    report=tab(rows)
    info.update(script=digest(HERE/'sensing.py'),model=digest(HERE/'quiet.py'),
                report=data_hash(report.encode()))
    save(EVIDENCE/'sensing.csv',report,record)
    save(EVIDENCE/'sensing.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
