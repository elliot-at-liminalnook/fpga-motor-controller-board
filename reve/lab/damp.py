"""Evaluate gate resistance against the LMG1205 pin limit before crediting a saving."""
from dataclasses import replace
from . import small_edge as st
from .small_edge import (check,cc,circuit,pe,patch,product,gate_grid,
                         get_context,line,argparse,receipt,EVIDENCE)
INPUTS=[*st.INPUTS,st.__file__,__file__,EVIDENCE/'small_edge.json',
        EVIDENCE/'small_edge-cases.csv.gz','docs/rev-e/DAMP-TEST.md']
PRICE=(2.2,3.3,4.7,5.6,6.8,8.2,10.,12.)
TRIAL=(-72.,-56.,-1.,1.,56.,72.)
WIDE=st.VENUES[7]
TIGHT=st.VENUES[6]


def study():
    for r,design,a in product(PRICE,(TIGHT,WIDE),TRIAL):
        yield replace(design,ohms=r),25.,a,50.,'ngspice'


def stress(r):
    # Deliberately include both wider and tighter loops, with different
    # impedance and direction, supply headroom, and opposite timing skew.
    designs=[(st.Run('floor','load',40.4,5.20,4.05),100.),
          (st.Run('return','other',47.,5.25,4.55,loop=1.,gap=8.,common=.1),10.),
          (st.Run('reverse','dc',47.,5.25,5.25,loop=1.8,gap=-8.,t=0.,common=.12),12.),
          (st.Run('rise','split',47.,5.25,5.2,loop=2.,gap=-8.,common=.23),10.),
          (st.Run('pickup','split',55.,5.25,5.25,loop=3.,gap=-8.,common=.23),10.),
          (st.Run('cold','dc',55.,5.25,5.25,loop=3.,gap=-8.,t=0.,common=.17),85.),
          (st.Run('normal','split',42.,5.25,4.12,loop=.8,gap=-8.,common=.10),10.)]
    for (z,pf),error,a in product(designs,(.99,1.01),(-70.,-53.,-.75,.75,53.,70.)):
        v=replace(z,ohms=r*error)
        yield v,pf,a,50.,'ngspice'
        if error<1. and a in (-70.,.75,53.):
            yield v,pf,a,25.,'ngspice'
            yield v,pf,a,25.,'xyce'


def solve(task):
    z,pf,amps,step,solver=task
    base=pe.mode(z.volts)
    alt=replace(base,corner=replace(base.corner,pf=pf))
    with patch.object(pe,'mode',lambda _:alt):
        tag,result,issue=st.event((z,amps,step,solver))
    meta=dict(tag,resistor=z.ohms,pad=pf,completed=int(result is not None),error=issue)
    if result:check(result['output_pf']==pf and abs(result['ohm']-z.ohms)<1.e-9,'unchanged driver')
    return meta,result


def gather(tasks,workers):
    logs=[];records={}
    with get_context('fork').Pool(workers)as pool:
        for i,(q,(status,answer))in enumerate(zip(tasks,pool.imap(solve,tasks),strict=True),1):
            logs.append(status)
            if answer:records[q]=answer
            if i%10==0:print(i,len(tasks),len(records),flush=True)
    return logs,records


def score(first):
    ranks=[]
    for r in PRICE:
        seen=[v for v in first.values() if v['ohm']==r]
        check(len(seen)>0,'absent grid')
        ok=len(seen)==12 and all(t['inside']for t in seen)
        drop=min(t['pin_min_V']for t in seen)
        top=max(t['pin_above_V']for t in seen)
        margin=1000.*min(.3+drop,.3-top)
        worst=max(t['bridge_uJ'] for t in seen if abs(t['current'])==56.)
        ranks.append(dict(ohms=r,observed=len(seen),ok=int(ok),margin_mV=margin,
                target=int(ok and margin>=50.),uJ=worst,watts=worst*.06,
                drain_peak=max(v['drain_V']for v in seen),least=drop,greatest=top,
                together=max(t['shared_peak_A']for t in seen),
                highest_gate=max(t['gmax_V']for t in seen),failures=sum(not t['inside']for t in seen)))
    order=lambda v:(-v['target'],-v['ok'],v['failures'],
             0. if v['target'] else -v['margin_mV'],v['uJ'],v['ohms'])
    return sorted(ranks,key=order)


def contrasts(grid,r):
    pairs=[]
    for z,pf,amps,dt,program in stress(r):
        if program!='xyce':continue
        for rule,x,y in [('step',(50.,'ngspice'),(25.,'ngspice')),
                         ('solver',(25.,'ngspice'),(25.,'xyce'))]:
            a=grid.get((z,pf,amps,*x));b=grid.get((z,pf,amps,*y))
            delta={k:abs(a[k]-b[k])if a and b else ''for k in line.LIMIT}
            bad=[k for k,v in delta.items() if v!='' and v>=line.LIMIT[k]]
            if a and b and a['issues']!=b['issues']:bad.append('decision')
            pairs.append(dict(label=z.label,amps=amps,comparison=rule,complete=int(bool(a and b)),
                      violations=' '.join(bad),**delta))
    return pairs


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==line.SETUP['device'],'device')
        first,grid=gather(list(study()),workers)
        ranks=score(grid)
        r=ranks[0]['ohms']
        print(ranks[0],flush=True)
        logs,challenge=gather(list(stress(r)),workers)
    calc=contrasts(challenge,r)
    result=cc.write('damp',[('attempts',first+logs,False),('grid',list(grid.values()),True),
           ('choice',ranks,False),('fresh',list(challenge.values()),True),('pairs',calc,False)],record)
    receipt('damp',INPUTS,dict(circuit=tool,primary=len(grid),chosen=r,
                    challenges=len(challenge),compared=len(calc)),record,result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
