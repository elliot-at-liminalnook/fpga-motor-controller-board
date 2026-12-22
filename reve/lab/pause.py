"""Compare dead time and series gate resistance jointly without adding power dampers."""
from . import damp as d
from .damp import (st,replace,product,check,circuit,gate_grid,line,cc,argparse,
                   receipt,EVIDENCE,gather)
INPUTS=[*d.INPUTS,d.__file__,__file__,EVIDENCE/'damp.json','docs/rev-e/PAUSE-TEST.md']
TICKS=(29,36,48)
R=(5.6,6.2,6.8,8.2)
BASE_NS=1000./168.*10.


def pause(z,ticks):
    return replace(z,gap=z.gap+ticks*1000./480.-BASE_NS)


def study():
    runs=[st.Run('running','split',42.,5.25,4.1,common=.10,gap=-8.),
          st.Run('braking','split',47.,5.25,5.2,loop=2.,common=.23,gap=-8.),
          st.Run('extreme','split',55.,5.25,5.25,loop=3.,common=.23,gap=-8.)]
    for n,r,z,amps in product(TICKS,R,runs,(-72.,-56.,-.75,.75,56.,72.)):
        yield pause(replace(z,ohms=r),n),25.,amps,50.,'ngspice'


def score(grid):
    candidates=[]
    for n,r in product(TICKS,R):
        group=[t for (z,*_),t in grid.items()if z.ohms==r and abs(z.gap+8.+BASE_NS-n/.48)<.01]
        if not group:continue
        check(all(abs(t['gap']-n/.48+8.)<1e-4 for t in group),'clock scale')
        headroom=min(min(.3+t['pin_min_V'],.3-t['pin_above_V'])for t in group)*1000.
        failed=18-sum(t['inside']for t in group)
        u=max(t['bridge_uJ']for t in group if abs(t['current'])==56.)
        v=max(abs(t['mean_60k_mV'])for t in group if abs(t['current'])<1.)
        candidates.append(dict(cycles=n,R=r,ok=int(not failed),target=int(not failed and headroom>=50.),
            fails=failed,complete=len(group),margin_mV=headroom,loss_W=u*.06,error_mV=v,
            overlap=max(t['shared_peak_A']for t in group),max_V=max(t['phase_max_V']for t in group)))
    return sorted(candidates,key=lambda t:(-t['target'],-t['ok'],t['fails'],t['loss_W'],t['error_mV']))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==line.SETUP['device'],'device')
        first,grid=gather(list(study()),workers)
        ranks=score(grid)
        r,n=ranks[0]['R'],ranks[0]['cycles']
        print(ranks[0],flush=True)
        jobs=list(d.stress(r))
        updated=[(pause(z,n),*t)for z,*t in jobs]
        logs,extra=gather(updated,workers)
    pairs=d.contrasts({i:extra[j]for i,j in zip(jobs,updated,strict=True)if j in extra},r)
    result=cc.write('pause',[('attempts',first+logs,False),('grid',list(grid.values()),True),
           ('costs',ranks,False),('stress',list(extra.values()),True),('pairs',pairs,False)],record)
    receipt('pause',INPUTS,dict(circuit=tool,primary=len(grid),selected=n,resistance=r,
                    challenges=len(extra),compared=len(pairs)),record,result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
