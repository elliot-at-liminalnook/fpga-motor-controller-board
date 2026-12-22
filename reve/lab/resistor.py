"""Search further out on the loss vs output reserve curve."""
from unittest.mock import patch
from . import skew as k
from .skew import q,st,replace,product,check,circuit,gate_grid,line,cc,argparse,receipt,EVIDENCE,gather
INPUTS=[*k.INPUTS,k.__file__,__file__,EVIDENCE/'skew.json','docs/rev-e/RESISTOR-TEST.md']
RESISTANCE=(9.1,10.,11.,12.)
TICKS=(40,46,54)


def rank(grid):
    scores=[]
    for n,r in product(TICKS,RESISTANCE):
        signal=[t for (z,*_),t in grid.items()if abs(z.ohms/r-1)<.011 and
                z.label in ('nominal','outer') and abs(t['gap']-n/.48-round(t['skew_ns']))<1.e-4]
        phase=[t for (z,*_),t in grid.items()if z.ohms==r and z.label in ('running','braking','extreme')
                  and abs(t['gap']-n/.48+8.)<1.e-4]
        group=signal+phase
        check(group and len(group)<=66,'test sizes')
        headroom=min(min(.3+t['pin_min_V'],.3-t['pin_above_V'])for t in group)*1000.
        failed=66-sum(t['inside']for t in group)
        u=max(t['bridge_uJ']for t in phase if abs(t['current'])==56.)
        v=max(abs(t['mean_60k_mV'])for t in phase if abs(t['current'])<1.)
        scores.append(dict(cycles=n,R=r,ok=int(not failed),target=int(not failed and headroom>=50.),
            fails=failed,complete=len(group),margin_mV=headroom,loss_W=u*.06,error_mV=v,
            overlap=max(t['shared_peak_A']for t in group),max_V=max(t['phase_max_V']for t in group)))
    return sorted(scores,key=lambda t:(-t['target'],-t['ok'],t['fails'],t['loss_W'],t['error_mV']))


def search():
    with patch.object(q,'R',RESISTANCE),patch.object(q,'TICKS',TICKS):
        for job in q.study():
            yield round(.48*(job[0].gap+q.BASE_NS+8)),job
    for n in TICKS:
        with patch.object(k,'DESIGNS',[(n,r)for r in RESISTANCE]):
            for job in k.study():
                z,_,_,dt,_=job
                if dt==50 and z.label in ('nominal','outer')and abs(k.label(z)['skew_ns'])==8.:
                    yield n,job


def corner(n,r):
    for temp,rail,gap,a in product((25.,100.),(42.,50.4),(-8.,8.),(-72.,-56.,-.75,.75,56.,72.)):
        z=st.Run('challenge','split',rail,5.25,4.22,1.4,gap,temp,r,.2)
        yield q.pause(z,n),15.,a,50.,'ngspice'


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==line.SETUP['device'],'device')
        ticks,base=zip(*search())
        check(len(set(base))==792,'distinct points')
        start,grid=gather(base,workers)
        for n0,task,entry in zip(ticks,base,start,strict=True):
            change=task[0].gap+q.BASE_NS-n0/.48
            entry.update(cycles=n0,skew_ns=round(change,4))
            if task in grid:grid[task].update(cycles=n0,skew_ns=round(change,4))
        scores=rank(grid)
        print(scores[0],flush=True)
        n,r=scores[0]['cycles'],scores[0]['R']
        with patch.object(k,'DESIGNS',[(n,r)]):
            group=list(k.study())
            small=list(q.d.stress(r))
            jobs=group+[(q.pause(z,n),*t)for z,*t in small]+list(corner(n,r))
            logs,extra=gather(jobs,workers)
            logs=[dict(v,**k.label(task[0]))for v,task in zip(logs,jobs,strict=True)]
            for t,row in extra.items():row.update(**k.label(t[0]))
            timing=k.compare({j:extra[j]for j in group if j in extra})
        second=jobs[len(group):len(group)+len(small)]
        pairs=q.d.contrasts({i:extra[j]for i,j in zip(small,second,strict=True)if j in extra},r)
    result=cc.write('resistor',[('grid-log',start,True),('grid',list(grid.values()),True),
        ('costs',scores,False),('log',logs,True),('stress',list(extra.values()),True),
        ('timing',timing,False),('pairs',pairs,False)],record)
    receipt('resistor',INPUTS,dict(circuit=tool,primary=len(grid),selected=n,resistance=r,
                    challenges=len(extra),compared=len(pairs)+len(timing)),record,result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
