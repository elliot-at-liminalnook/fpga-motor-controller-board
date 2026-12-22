"""Choose one set of fixed gains per sensing option before challenge cases."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import itertools
import json
import statistics
from dataclasses import replace,asdict

from . import balance_cases as dev
from .balance import check
from .balance import Control,EVIDENCE,cc,receipt,RAD

b=dev.b
INPUTS=[*dev.INPUTS,dev.__file__,__file__,EVIDENCE/'wheel.json']
INDICES=range(7910,7926)
SIGNS=list(itertools.product([1,-1],repeat=2))


def grid():
    for mode in b.MODES:
        for (dist,effort),speed,(pole,time),amps in itertools.product(
                [( .14,1.),(.10,2.),(.06,2.),(.05,3.5)],
                [.095,.18],
                [(0.,.045)] if mode=='gyro' else [(.35,.045),(1.5,.045),(4.,.085)],
                [2.7,4.5]):
            yield Control(mode,pole,speed,time,dist,.1,effort,amps)


def signed(s,shove,angle):
    return replace(s,start=3.*angle*RAD,push=20.*shove)


def report(key,rows):
    worst=lambda k:max(x[k] for x in rows)
    avg=lambda k:round(statistics.mean(float(x[k]) for x in rows),8)
    return dict(**key,n=len(rows),passes=sum(x['passed'] for x in rows),
        clean=sum(x['balance'] for x in rows),traction=sum(x['traction'] for x in rows),
        stops=sum(x['cut']>=0 for x in rows),above_speed=sum(x['above_rated'] for x in rows),
        peak_A=worst('current_A'),peak_m=worst('peak_m'),peak_deg=worst('peak_deg'),
        avg_est_deg=avg('pitch_error_deg'),avg_J=avg('winding_J'),avg_draw_J=avg('link_in_J'),
        avg_return_J=avg('link_out_J'),worst_slip=worst('friction_required'))


def rank(x):
    return -x['passes'],x['peak_m'],x['peak_deg'],x['avg_J'],x['code']


def finalists():
    settings=json.loads((EVIDENCE/'balance_select.json').read_text())['results']['winners']
    result=[Control(**settings[k]) for k in b.MODES]
    check(all(x in set(grid()) for x in result),'unknown balance program')
    return result


def run(workers=1,record=False):
    check(1<=workers<=4,'workers')
    lib,info=b.library()
    fn=b.connect(lib)
    items={x.code:x for x in grid()}
    check(len(items)==160,'grid size')
    for u in items.values():u.pack()
    def series(i):
        trial=b.sample('selection',i)
        noise=b.noise('selection',i)
        data=[]
        for shove,angle in SIGNS:
            s=signed(trial,shove,angle)
            for code,u in items.items():
                data.append(b.score(s,b.execute(fn,s,u,noise),
                          dict(index=i,estimator=u.estimator,code=code)))
        print('selection',i,len(data),flush=True)
        return data
    with ThreadPoolExecutor(workers) as pool:
        table=sum(pool.map(series,INDICES),[])
    stats=[report(k,w) for k,w in cc.group(table,['estimator','code'])]
    chosen={}
    for key,kids in cc.group(stats,['estimator']):
        winner=min(kids,key=rank)
        chosen[key['estimator']]=asdict(items[winner['code']])
        print(winner,flush=True)
    outputs=cc.write('balance_select',[('trials',table,True),('stats',stats,False)],record)
    receipt('balance_select',INPUTS,dict(compilation=info,candidates=len(items),trials=len(table),
             winners=chosen),record,outputs)


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--record',action='store_true')
    cmd.add_argument('--workers',type=int,default=1)
    run(**vars(cmd.parse_args()))
