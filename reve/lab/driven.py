"""A sampled shear-to-voltage path with electromechanical damping."""
import argparse
import csv
from dataclasses import replace,asdict
from itertools import product
from functools import lru_cache
import numpy as np
from scipy.linalg import expm
from scipy.integrate import solve_ivp
from . import coil as c
from .coil import write,check,EVIDENCE,receipt
INPUTS=[*c.INPUTS,c.__file__,__file__,'docs/rev-e/DRIVEN-TEST.md',
        EVIDENCE/'coil-chosen.csv',EVIDENCE/'coil.json']
PERIOD=.001
EXTRA=.15    # bridge and winding connections
MASS=.008
# Requested voltage in V per newton, coefficient of previous estimate.
OPTIONS=np.array(list(product(np.arange(0,3.001,.125),
    [0.,.10,.20,.35,.50,.60,.70,.80,.85,.90,.95,.97,.98])))
ADVERSE=[(c.NOM,3,MASS),(c.NOM,4,MASS),(c.NOM,7,MASS),(c.NOM,1,.18),
         (c.NOM,2,.18),(c.NOM,1,.43),*( (q,2,MASS) for q in c.STRESS )]


def designs():
    with (EVIDENCE/'coil-chosen.csv').open() as f:
        for t in csv.DictReader(f):
            motor=next(u for u in (c.H,c.O,c.S) if u.name==t['core'])
            yield float(t['cap']),c.Design(motor,float(t['lever']),float(t['spring']),float(t['guide_D']))


def model(a,q=c.NOM):
    x=a.body(q)
    return replace(x,resistance=x.resistance+EXTRA)


@lru_cache(maxsize=4000)
def continuous(x,m,k):
    a=c.dynamics(x,m,k)
    big=np.zeros((6,6))
    big[:5,:5]=a
    big[4,5]=1./x.inductance
    return expm(PERIOD*big),a[3]


def loop(x,m,k,age,mass,options):
    step,accel=continuous(x,m,k)
    n=6+age
    I=np.eye(n)
    admit=I[:5,:]
    force=np.array([-k,-4.,k,4.,0.])+accel*mass
    gain,keep=options.T
    memory=(1.-keep[:,None])*I[-1]+keep[:,None]*I[5]
    pulse=-gain[:,None]*memory
    a=np.zeros((len(options),n,n))
    a[:,:5]=step[:5,:5]@admit+step[None,:5,5:]*pulse[:,None]
    a[:,5]=memory
    a[:,6,:5]=force
    a[:,7:]=I[6:-1]
    return a


def grid(a,specs,options=OPTIONS):
    params=[];rates=[]
    for (q,age,mass),(m,k) in product(specs,c.OBJECTS):
        x=model(a,q)
        params.append((m,k,q.name,age,mass))
        eig=np.linalg.eigvals(loop(x,m,k,age,mass,options))
        principal=eig[np.arange(len(eig)),np.argmax(abs(eig),axis=1)]
        rates.append((-np.log(abs(principal))/PERIOD,np.abs(np.angle(principal))/PERIOD/(2*np.pi)))
    damping,hz=np.asarray(rates).transpose(1,0,2)
    low=np.argmin(damping,axis=0)
    centers=np.median(damping,axis=0)
    for j,(gain,keep) in enumerate(options):
        i=low[j]
        m,k,name,age,mass=params[i]
        yield dict(**a.key(),volts_N=gain,retain=keep,minimum=damping[i,j],median=centers[j],
                  unstable=int(sum(damping[:,j]<=0.)),n=len(params),Hz=hz[i,j],object=m,
                  stiffness=k,condition=name,sensor=mass,age=age)


def independent(a,m,k,pair,sign):
    # Compare a time-controlled integration with a separately advanced queue.
    gain,keep=pair
    x=model(a)
    vector=np.array([0.,-.02,0.,0.,0.,0.,0.,0.])
    now=vector[:5].copy()
    operator=loop(x,m,k,2,MASS,np.array([[gain*sign,keep]]))[0]
    filt=0.
    delay=[0.,0.]
    error=0.
    def calc(y):
        z,v,d,w,i=y
        force=k*(d-z)+4.*(w-v)
        acc=(x.drive*i-x.k*d-x.drag*w-force)/x.inertia
        return force,acc
    def rates(t,y):
        z,v,d,w,i=y
        force,acc=calc(y)
        return [v,force/m,w,acc,(voltage-x.resistance*i-x.drive*w)/x.inductance]
    for n in range(110):
        f,b=calc(now)
        delay.append(f+b*MASS)
        filt+= (delay.pop(0)-filt)*(1.-keep)
        voltage=-sign*gain*filt
        ans=solve_ivp(rates,[0.,PERIOD],now,method='DOP853',rtol=1.e-11,atol=1.e-14)
        check(ans.success,'time')
        now=ans.y[:,-1]
        vector=operator@vector
        error=max(error,np.max(abs(vector-np.array([*now,filt,*reversed(delay)]))))
        if abs(now[3])>.15:break
    check(error<1.e-8,'independent trajectory')
    return dict(**a.key(),mass=m,pad=k,sign=sign,ticks=n+1,peak_residual=error)


def choose(options):
    best=max(r['minimum'] for r in options)
    return min((r for r in options if best-r['minimum']<=.01),key=lambda r:(r['volts_N'],r['retain']))


def run(record=False):
    points=[(q,age,MASS) for q in c.TRAIN for age in (1,2)]
    allrows=[];chosen=[];stress=[];traces=[]
    for cap,a in designs():
        if a.core==c.O:continue
        options=[dict(cap=cap,**z) for z in grid(a,points)]
        select=choose(options)
        allrows.extend(options)
        chosen.append(select)
        pair=(select['volts_N'],select['retain'])
        neg=(-pair[0],pair[1])
        for spec in [(c.NOM,1,MASS),*ADVERSE]:
            for row in grid(a,[spec],np.array([pair,neg])):
                stress.append(dict(cap=cap,**row))
        for sign in (-1,1):
            for m,k in [(.1,15770.),(.36,3097.)]:
                traces.append(dict(cap=cap,**independent(a,m,k,pair,sign)))
    files=write('driven',[('grid',allrows,False),('chosen',chosen,False),
             ('stress',stress,False),('audit',traces,False)],record)
    receipt('driven',INPUTS,dict(steps=len(points),trials=sum(r['n'] for r in allrows),
              series=EXTRA,dt=PERIOD,head=MASS),record,files)
    for r in chosen:print(r)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
