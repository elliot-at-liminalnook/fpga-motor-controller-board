"""Challenge a time-limited local balance response across held-out installations."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from . import balance_choose as choose
from .balance_choose import b,check,EVIDENCE,cc,receipt,RAD

INPUTS=[*choose.INPUTS,choose.__file__,__file__,EVIDENCE/'balance_select.json',
        'docs/rev-e/BALANCE-CASES.md']
GROUP=range(7950,7982)
BEGIN=1206


def scenarios(s):
    for shove,angle in choose.SIGNS:
        key='base' if (shove,angle)==(1,1) else f'sign_{shove}_{angle}'
        yield key,choose.signed(s,shove,angle)
    yield 'low',replace(s,supply=16.)
    yield 'force',replace(s,push=40.)
    yield 'grip',replace(s,body=replace(s.body,grip=.25))
    yield 'pitch',replace(s,lever=.30)
    yield 'zero',replace(s,offset=s.offset+.5*RAD,drift=.35*RAD)
    yield 'datum',replace(s,mislevel=.02,uncertainty=.02)
    yield 'weaker',replace(s,loss=.65)
    yield 'one',replace(s,loss=1.)
    yield 'delayed_imu',replace(s,imu_lag=.003)
    yield 'power',replace(s,hold=64,cut=BEGIN)
    yield 'imu',replace(s,hold=64,blind=1)
    yield 'counts',replace(s,hold=64,blind=2)
    for lease in (2,12,32):
        for pause in (1,3,11,10000):
            if pause==1 and lease!=2:continue
            name='silent' if pause==10000 else str(pause)
            yield f'gap_{lease}_{name}',replace(s,hold=2*lease,drop_begin=BEGIN,
                                                     drop_end=BEGIN+2*pause)
    for lag in (0,1,4,10,25,40,55):
        yield f'remote_{lag}',replace(s,remote=1,delay=2*lag)


def stats(all_rows):
    overview=[]
    for tag,kids in cc.group(all_rows,['scenario','estimator']):
        detail=choose.report(tag,kids)
        q=cc.quantile
        details=dict(pitch_p95=q(kids,'peak_deg'),error_p95=q(kids,'pitch_error_deg'),
            travel_p95=q(kids,'peak_m'),rms_p95=q(kids,'current_rms_A'),
            restored_p95=q([x for x in kids if x['resettled_s']!=''],'resettled_s'),
            earliest=min(x['cut'] for x in kids),latest=max(x['cut'] for x in kids),
            highest=float(max(x['mechanical_error_J'] for x in kids)))
        overview.append({**detail,**details})
    return overview


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,info=b.library()
    fn=b.connect(path)
    winners=choose.finalists()
    for u in winners:u.pack()
    def series(i):
        m=b.sample('challenge',i)
        noise=b.noise('challenge',i)
        scores=[];waves=[]
        for name,s in scenarios(m):
            for u in winners:
                tag=dict(index=i,scenario=name,estimator=u.estimator)
                q=b.execute(fn,s,u,noise)
                z=b.score(s,q,tag)
                if name.startswith('gap_'):
                    expire=s.drop_begin-2+s.hold
                    expected=expire if expire<s.drop_end else -1
                    # A prior trip can spoil a valid comparison.
                    if z['cut']>=0:
                        check(z['cut']!=expected or z['status']==4,'expiry reason')
                    if expected>=0:
                        check(0<=z['cut']<=expected,'drive still active after expiry')
                scores.append(z)
                if i==7950 and name in ('base','force','pitch','zero','power',
                        'gap_2_3','gap_12_3','gap_32_silent','remote_4','remote_40','remote_55'):
                    waves.extend(b.trace(q,tag,5))
        print(i,len(scores),flush=True)
        return scores,waves
    with ThreadPoolExecutor(workers) as thread:
        sets=list(thread.map(series,GROUP))
    data=sum((z for z,_ in sets),[])
    examples=sum((a for _,a in sets),[])
    overview=stats(data)
    for x in overview:
        if x['estimator']=='offset':print(x['scenario'],x['passes'],x['stops'],
                     x['avg_J'],x['peak_deg'],x['error_p95'])
    files=cc.write('wheel_motion',[('scores',data,True),('comparisons',overview,False),
                 ('traces',examples,True)],record)
    receipt('wheel_motion',INPUTS,dict(calls=len(data),compiled=info,
                 controllers=[x.code for x in winners]),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
