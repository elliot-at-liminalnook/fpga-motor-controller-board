"""Test both ends of timing mismatch for the output and moving reference."""
from . import pause as q
from .pause import st,replace,product,check,circuit,gate_grid,line,cc,argparse,receipt,EVIDENCE,gather
from .crest import tables
INPUTS=[*q.INPUTS,q.__file__,__file__,EVIDENCE/'pause.json',EVIDENCE/'pause-costs.csv',
        'docs/rev-e/SKEW-TEST.md']
DESIGNS=[(29,6.2),(36,8.2)]
SCENES=[st.Run('nominal',low=5.25,high=4.13,common=.11),
        st.Run('return',volts=47.,low=5.25,high=5.20,loop=2.1,common=.23),
        st.Run('cool',volts=55.,low=5.25,high=5.25,loop=3.,common=.16,t=0.),
        st.Run('outer',volts=55.,low=5.25,high=5.25,loop=3.,common=.23)]


def study():
    for (n,r),z,gap,kind,a in product(DESIGNS,SCENES,(-8.,0.,8.),
                                ('load','dc','split','other'),(-72.,72.)):
        base=replace(q.pause(z,n),gap=q.pause(z,n).gap+gap,characteristic=kind,ohms=r)
        yield base,25.,a,50.,'ngspice'
        if kind=='split':
            for which in (.99,1.01):yield replace(base,ohms=r*which),25.,a,50.,'ngspice'
        if kind=='split' and gap==8. and a==-72.:
            for engine in ('ngspice','xyce'):yield base,25.,a,25.,engine


def label(z):
    n,r=min(DESIGNS,key=lambda t:abs(t[1]-z.ohms))
    return dict(cycles=n,nominal=r,skew_ns=round(z.gap+q.BASE_NS-n/.48,6),
                   factor=round(z.ohms/r,2))


def compare(records):
    trials=[]
    for (z,pf,a,dt,engine),b in records.items():
        if engine!='xyce':continue
        ref=records.get((z,pf,a,dt,'ngspice'))
        if not ref:continue
        for tag,t in [('solver',b),('step',records.get((z,pf,a,50.,'ngspice')))]:
            if not t:continue
            errs={k:abs(t[k]-ref[k])for k in line.LIMIT}
            bad=[k for k,v in errs.items()if v>=line.LIMIT[k]]
            if ref['issues']!=t['issues']:bad.append('decision')
            trials.append(dict(label=z.label,**label(z),type=tag,violations=' '.join(bad),**errs))
    return trials


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    ranks=tables('pause-costs')
    check([(int(t['cycles']),float(t['R']))for t in ranks[:2]]==DESIGNS,'ranking')
    jobs=list(study())
    with circuit.solvers():
        tool=gate_grid.info()
        check(tool['device']==line.SETUP['device'],'device')
        log,records=gather(jobs,workers)
    first=[dict(k,**label(t[0]))for k,t in zip(log,jobs,strict=True)]
    grid=[dict(v,**label(t[0]))for t,v in records.items()]
    pairs=compare(records)
    result=cc.write('skew',[('attempts',first,False),('grid',grid,True),('pairs',pairs,False)],record)
    receipt('skew',INPUTS,dict(circuit=tool,primary=len(jobs),complete=len(grid),
                      compared=len(pairs)),record,result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
