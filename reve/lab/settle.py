"""Find where a sampled velocity response removes or adds vibration.
No gravity term is needed after subtracting the observed static pull.
"""
from dataclasses import dataclass
from itertools import product
from functools import lru_cache
import argparse
import numpy as np
from scipy.linalg import expm
from scipy.integrate import solve_ivp

from .records import EVIDENCE,check,receipt
from .coast_compare import write

FILES=[__file__,'reve/reference/settle.tsv',EVIDENCE/'settle-sources.json',
       'docs/rev-e/SETTLE-TEST.md','revc/force/affordable/team/manip/model.py',
       'revc/force/bench/object.hpp','revd/fixture.cpp','revd/reaction.py']
T=.001
CENTERS=(20.,35.,55.,80.,100.)
GAINS=(.001,.002,.003,.004,.005,.006,.0075,.009,.011,.013,.015,.0175,.020,.025)
DESIGNS=np.array(list(product(GAINS,CENTERS)))
MASS=(.10,.18,.27,.36)
STIFFNESS=(3097.,5000.,8000.,11000.,15770.)
DAMPING=4.
PRECISION=1.


@dataclass(frozen=True)
class Reading:
    kg:float
    cancellation:float
    age:int


HEADS={
    'unloaded':(Reading(0.,0.,0),),
    'pads':(Reading(.008,0.,0),),
    'wrist':(Reading(.18,0.,0),),
    'sync':tuple(Reading(.18,v,0) for v in (.94,1.06)),
    'late':tuple(Reading(.18,v,2) for v in (.94,1.06)),
    'heavy':tuple(Reading(.43,v,2) for v in (.94,1.06)),
}
ORDINARY=((1, .75),(1,1.5),(1,2.5),(2,1.5))
ADVERSE=((2,3.),(3,1.),(4,2.),(7,1.),(1,5.))


@lru_cache(maxsize=4096)
def step(m,k,b,ms):
    # y: object, x: support above it. Positive force raises the object.
    r=1000./ms
    a=np.array([[0.,1.,0.,0.,0.],
                [-k/m,-b/m,k/m,b/m,0.],
                [0.,0.,0.,1.,0.],
                [0.,0.,0.,-r,r],
                [0.,0.,0.,0.,0.]])
    return expm(T*a)[:4,:]


def dynamics(m,k,b,ms,periods,head,design=DESIGNS):
    # At the sample edge read the last velocity command and current
    # motion. Hold the new command over the exact continuous step.
    check(isinstance(periods,int) and 0<periods<=30 and head.age>=0,'delay')
    unit,center=design.T
    n=5+periods+head.age
    eye=np.eye(n)
    y,v,x,speed,previous=eye[:5]
    act=(previous-speed)*1000./ms
    force=(x-y)*k+(speed-v)*b+head.kg*act
    cancel=eye[-1] if head.age else act
    reading=force-head.kg*head.cancellation*cancel
    matrix=np.zeros((len(unit),n,n))
    cmd=-unit[:,None]*eye[4+periods]-center[:,None]*x
    hold=step(m,k,b,ms)
    matrix[:,:4,:4]=hold[:,:4]
    matrix[:,:4,:]+=hold[None,:,4:]*cmd[:,None,:]
    matrix[:,4,:]=cmd
    matrix[:,5,:]=reading
    if periods>1:matrix[:,6:5+periods]=eye[5:4+periods]
    if head.age:
        matrix[:,5+periods,:]=act
        if head.age>1:matrix[:,6+periods:]=eye[5+periods:-1]
    return matrix


def spectrum(m,k,b,ms,periods,head,design=DESIGNS):
    eig=np.linalg.eigvals(dynamics(m,k,b,ms,periods,head,design))
    worst=np.take_along_axis(eig,np.argmax(abs(eig),axis=1)[:,None],axis=1).ravel()
    return -np.log(abs(worst))/T,np.abs(np.angle(worst))/(2.*np.pi*T)


def case_list(id,mode):
    support=ORDINARY if mode=='ordinary' else ADVERSE
    for (age,ms),m,k,head in product(support,MASS,STIFFNESS,HEADS[id]):
        yield m,k,DAMPING,ms,age,head


def grid(id,mode):
    samples=list(case_list(id,mode))
    measures=np.asarray([spectrum(*spec) for spec in samples])
    rate,hz=measures[:,0,:],measures[:,1,:]
    for i,(gain,c) in enumerate(DESIGNS):
        low=int(np.argmin(rate[:,i]))
        m,k,b,ms,age,head=samples[low]
        yield dict(path=id,grid=mode,samples=len(samples),gain=gain,center=c,
             unstable=int(np.sum(rate[:,i]<=0.)),minimum=rate[low,i],
             median=np.median(rate[:,i]),worst_Hz=hz[low,i],delay=age,ms=ms,
             payload=m,stiffness=k,reading_kg=head.kg,compensate=head.cancellation)


def winner(rows):
    best=max(t['minimum'] for t in rows)
    if best<=0.:return None
    valid=[r for r in rows if r['minimum']>0. and r['minimum']>=best-PRECISION]
    return min(valid,key=lambda t:(t['gain'],t['center']))


def trajectory(idx,design,m,k,b,ms,periods,head):
    # Check a discrete solution against an independent current sample
    # and ODE integration. No history before release from a stretched state.
    d=dynamics(m,k,b,ms,periods,head,np.array([design]))[0]
    z=np.zeros(d.shape[0]);z[0]=-.0001
    y=z[:4].copy()
    observations=[0.]*periods
    accelerations=[0.]*head.age
    last=0.
    errors=[]
    def physical(t,data):
        loc,v,support,u=data
        pull=k*(support-loc)+b*(u-v)
        return (v,pull/m,u,(target-u)*1000./ms)
    for _ in range(160):
        loc,v,support,u=y
        a=(last-u)*1000./ms
        amp=accelerations.pop(0) if head.age else a
        if head.age:accelerations.append(a)
        observed=k*(support-loc)+b*(u-v)+head.kg*(a-amp*head.cancellation)
        target=-observations.pop(0)*design[0]-design[1]*support
        observations.append(observed)
        history=solve_ivp(physical,(0.,T),y,method='DOP853',rtol=1.e-12,atol=1.e-15)
        check(history.success,'continuous comparison')
        y=history.y[:,-1]
        z=d@z
        last=target
        errors.append(np.max(abs((z[:4]-y)/np.array([.0001,.02,.0001,.02]))))
        if abs(z[0])>.01 or abs(u)>1.:break
    return dict(test=idx,samples=len(errors),relative=max(errors),support_mm=1000.*y[2],
                velocity_mm_s=1000.*y[1],amplitude_mm=1000.*y[0])


def compare():
    fixed=[(.2,8000.,4.,1.,1,HEADS['pads'][0]),(.1,15770.,4.,1.,1,HEADS['sync'][1]),
           (.36,3097.,4.,1.5,2,HEADS['wrist'][0]),(.36,3097.,4.,2.5,1,HEADS['heavy'][0]),
           (.27,5000.,4.,.75,1,HEADS['late'][1]),(.1,15770.,4.,2.,4,HEADS['pads'][0])]
    return [trajectory(i,(.009,35.),*g) for i,g in enumerate(fixed)]


def individual(choices):
    for id,pair in choices.items():
        if not pair:continue
        sample=np.array([[pair['gain'],pair['center']]])
        for ms,age in product((.5,.75,1.,1.5,2.,2.5,3.,4.,5.,6.,8.,10.),range(1,13)):
            scenarios=list(product(MASS,STIFFNESS,HEADS[id]))
            records=[spectrum(m,k,DAMPING,ms,age,q,sample) for m,k,q in scenarios]
            val=np.asarray(records)
            worst=np.argmin(val[:,0,0])
            m,k,h=scenarios[worst]
            yield dict(path=id,gain=pair['gain'],center=pair['center'],ms=ms,delay=age,
                unstable=int(sum(val[:,0,0]<=0.)),least=val[worst,0,0],
                median=np.median(val[:,0,0]),Hz=val[worst,1,0],worst_kg=m,worst_k=k,
                cancellation=h.cancellation)


def run(record=False):
    verified=compare()
    table=[item for name in HEADS for grid_name in ('ordinary','adverse') for item in grid(name,grid_name)]
    def locked(name):
        selected=winner([u for u in table if u['path']==name and u['grid']=='ordinary'])
        if not selected:return None
        return dict(gain=float(selected['gain']),center=float(selected['center']))
    choices={name:locked(name) for name in HEADS}
    other=list(individual(choices))
    out=write('settling',[('grid',table,False),('integration',verified,False),
                   ('delay',other,False)],record)
    receipt('settling',FILES,dict(decisions=choices,tests=sum(r['samples'] for r in table),
           seconds=T),record,out)
    print(choices)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
