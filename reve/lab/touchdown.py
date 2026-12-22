"""Search scheduled and feedback landing laws with no contact oracle."""
from dataclasses import dataclass,astuple
import ctypes as ct
from . import flight as fl
from .flight import p,s,a,l,check,replace,np,product,EVIDENCE,receipt,argparse

SOURCE='reve/lab/impact_estimate.cpp'
LAW='reve/controller/touchdown.h'
PLAN='docs/rev-e/TOUCHDOWN-TEST.md'
INPUTS=[*fl.INPUTS,fl.__file__,SOURCE,LAW,PLAN,__file__,EVIDENCE/'flight.json']
SELECTION=range(12900,12916)
CONFIRMATION=range(12930,12962)
LIMIT=4.*8.35*l.G
FIELDS='peak travel last speed end_low end_high touch alarm effort complete stop'.split()


@dataclass(frozen=True)
class Candidate:
    scheduled:int=0
    until:int=0
    respond:int=0
    pull:float=0.
    rate:float=50.
    zeta:float=.75
    ceiling:float=31.5

    def mode(self):
        if not self.scheduled:return 'feedback'
        return 'clock' if not self.pull else 'retract'


def choices():
    grid=[Candidate()]
    for rate,zeta,limit in product((32.,46.,60.,78.),(.5,.75,1.,1.25),(31.5,34.)):
        c=Candidate(rate=rate,zeta=zeta,ceiling=limit)
        grid.append(c)
        for gate in (14,20,26,32,38):
            base=replace(c,scheduled=1,respond=gate)
            grid.append(base)
            for duration,pull in product((6,10,14,18,22,26,30),(10.,18.,25.,31.5)):
                if duration<=gate:grid.append(replace(base,until=duration,pull=pull))
    return grid


def start(r):
    check(.004<=r.clearance<=.009,'clearance draw')
    return replace(r,clearance=.014+.80*(r.clearance-.0065))


def fit():
    so,meta=s.r.build('impact_estimate',[SOURCE],shared=True)
    func=ct.CDLL(str(so)).sweep_landings
    n=ct.c_int
    ptr=ct.c_void_p
    func.argtypes=[n,ptr,n,n,ptr,n,ptr,n]
    func.restype=n
    return func,meta


def ranking(row):
    return (-row['clear'],-row['good'],row['worst'],row['mean'],row['id'])


def predict(ids,lot,options,encoder,func):
    axes=[]
    for i in ids:
        x,_,gear,law=l.bench(encoder,lot,i,'M83',12,1.2,scatter=True)
        axes.append([*astuple(start(gear)),x.d.plant.machine.K,law.offset,law.scale])
    data=np.array(axes,dtype=float)
    laws=np.array([astuple(c)for c in options],dtype=float)
    curves=np.zeros((len(ids),len(options),len(FIELDS)))
    rc=func(len(data),data.ctypes.data,data.shape[1],len(laws),laws.ctypes.data,laws.shape[1],
        curves.ctypes.data,len(FIELDS))
    check(not rc and np.isfinite(curves).all(),'mechanical search')
    return curves


def run(record=False):
    func,meta=fit()
    so,link=l.sc.wire.library()
    grid=choices()
    with p.j.extended():
        curves=predict(SELECTION,'selection',grid,l.sc.wire.connect(so),func)
    records=[]
    for j,c in enumerate(grid):
        values=dict(zip(FIELDS,curves[:,j,:].T,strict=True))
        peak=values['peak']
        win=values['complete']>0.
        records.append(dict(id=j,mode=c.mode(),**c.__dict__,good=int(win.sum()),
            clear=int(sum(win&(peak<=LIMIT))),worst=max(peak),mean=np.mean(peak),
            high=int(sum(peak>LIMIT)),failed=int(sum(values['stop']>0.)),
            travel=max(values['travel'])))
    finalists={}
    for kind in ('feedback','clock','retract'):
        candidates=sorted((r for r in records if r['mode']==kind),key=ranking)
        # Preserve the best and diversify the first phase timing or gain.
        winners=[candidates[0]]
        for candidate in candidates[1:]:
            if len(winners)>=4:break
            if all(abs(candidate['rate']-w['rate'])>=12 or abs(candidate['respond']-w['respond'])>=6
                   or abs(candidate['until']-w['until'])>=4 for w in winners):winners.append(candidate)
        finalists[kind]=[r['id']for r in winners]
    records=sorted(records,key=ranking)
    selected=list(dict.fromkeys([0]+sum(finalists.values(),[])))
    trials=[dict(device=i,id=k,**dict(zip(FIELDS,curves[j,k,:],strict=True)))
             for j,i in enumerate(SELECTION)for k in selected]
    files=p.cc.write('touchdown',[('rank',records,False),('prediction',trials,False)],record)
    receipt('touchdown',INPUTS,dict(plant=meta,encoder=link,options=len(grid),
            trials=len(grid)*len(SELECTION),choices=selected),record,files)
    print(len(grid),finalists)
    for row in records:
        if row['id']in selected:print(*list(row.values())[:13])


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
