"""Couple a moving-coil suspension to the same sticking objects as the grip response.
Do not use a loudspeaker or an unqualified support to carry a load.
"""
import argparse
from dataclasses import dataclass, replace, asdict, astuple
from itertools import product
import numpy as np
from numpy.polynomial import Polynomial

from . import settle
from .coast_compare import write
from .records import receipt,EVIDENCE,check
INPUTS=[__file__,settle.__file__,'docs/rev-e/COIL-TEST.md',
        'reve/reference/voice.tsv',EVIDENCE/'voice-sources.json']
G=9.80665


@dataclass(frozen=True)
class Coil:
    name:str
    newton_amp:float
    ohm:float
    henry:float
    kg:float
    one_way_mm:float
    k:float=0.
    drag:float=0.


H=Coil('NCC',5.3,6.5,.00125,.0038,2.8)
M=Coil('LVCM',3.75,4.9,.0016,.027,0.)  # set only when certified travel is mapped
S=Coil('ND91',4.59,4.3,.00083,.0048,4.6,1000./.96,.0048*2*np.pi*74./4.24)
O=Coil('ideal',0.,1.,.0002,0.,100.)
SPRINGS=(0.,500.,1000.,1500.,2000.,2700.,3200.,3900.,4700.,5600.,6800.,
         8200.,10000.,12000.,15000.,18000.,22000.,27000.,33000.,47000.)
DASH=(1.,5.,10.,20.,30.,40.,50.,65.,80.,95.,110.,130.,160.,200.,250.,300.,380.,470.)
RATIOS=tuple(float(i) for i in range(1,13))
OBJECTS=tuple(product(settle.MASS,settle.STIFFNESS))
GENERIC=.18


@dataclass(frozen=True)
class Change:
    name:str='nominal'
    mass:float=1.
    guide:float=1.
    magnetic:float=1.
    R:float=1.
    spring:float=1.
    wire:bool=True
    fitting:float=.001
    viscous:float=1.
    suspension:float=1.


NOM=Change()
HOT=Change('hot',magnetic=.90,R=1.30)
TRAIN=(NOM,HOT,Change('load',mass=1.2),Change('loose',spring=.9),Change('tight',spring=1.1))
STRESS=(replace(HOT,name='soft',mass=1.2,spring=.9,suspension=.8),
        Change('light',mass=.8,spring=1.1,suspension=1.2),
        Change('broken',wire=False),
        Change('loaded',mass=2.,fitting=.003),
        Change('loss',viscous=.50,guide=.50))


@dataclass(frozen=True)
class Design:
    core:Coil
    leverage:float
    guide:float
    damping:float
    def key(self):
        return dict(core=self.core.name,lever=self.leverage,spring=self.guide,guide_D=self.damping)

    def body(self,q=NOM):
        # Carriage moves vertically, armature horizontally on the base.
        # Body inertia seen through the lever goes as ratio squared.
        c=self.core
        r=self.leverage
        mass=GENERIC*q.mass
        added=(c.kg+q.fitting)*r*r
        force=c.newton_amp*q.magnetic*r*q.wire
        drag=self.damping*q.guide+c.drag*q.viscous*r*r
        k=self.guide*q.spring+c.k*q.suspension*r*r
        return Body(mass+added,k,drag,force,c.ohm*q.R,c.henry,mass)


@dataclass(frozen=True)
class Body:
    inertia:float
    k:float
    drag:float
    drive:float
    resistance:float
    inductance:float
    carried:float


def samples():
    for c in (H,S):
        for scale,guide in product(RATIOS,SPRINGS):
            if c.k+guide:yield Design(c,scale,guide,1.)
    for guide,b in product(SPRINGS[1:],DASH):
        yield Design(O,0.,guide,b)


def dynamics(x,m,k,d=settle.DAMPING):
    # y,dy,x,dx,i. Force on the object is k(x-y)+d(dx-dy).
    M,K,B,f,R,L,_=astuple(x)
    return np.array([[0.,1.,0.,0.,0.],[-k/m,-d/m,k/m,d/m,0.],[0.,0.,0.,1.,0.],
            [k/M,d/M,-(k+K)/M,-(d+B)/M,f/M],[0.,0.,0.,-f/L,-R/L]])


def denominator(x,m,k,d=settle.DAMPING):
    # Eliminate current and the two displacements in the frequency domain.
    # Use a different scaling (100/s) from the direct state matrix.
    s=Polynomial([0.,100.])
    plant=m*s**2
    load=k+d*s
    mount=x.inertia*s**2+x.k+x.drag*s
    port=x.inductance*s+x.resistance
    return ((plant+load)*(mount*port+x.drive**2*s)+plant*port*load).roots()*100.


def evaluate(a,q):
    x=a.body(q)
    modes=np.linalg.eigvals(np.array([dynamics(x,*z) for z in OBJECTS]))
    loc=np.argmax(modes.real,axis=1)
    pole=modes[np.arange(len(loc)),loc]
    worst=np.argmax(pole.real)
    mass,k=OBJECTS[worst]
    sag=G*max(settle.MASS)*1000./x.k
    return dict(case=q.name,rate=float(-pole[worst].real),mass=mass,pad_k=k,
            median=float(np.median(-pole.real)),max_Hz=float(abs(pole[worst].imag)/2/np.pi),
            sag_mm=sag,coil_mm=sag*a.leverage,inertia=x.inertia,dc_damping=x.drive**2/x.resistance,
            K=x.k)


def search(a):
    rows=[evaluate(a,q) for q in TRAIN]
    limit=min(rows,key=lambda t:t['rate'])
    sag=max(r['sag_mm'] for r in rows)
    return dict(**a.key(),**limit,sag_max=sag,
             stroke_ok=int(a.leverage*sag<=.8*a.core.one_way_mm),
             nominal=rows[0]['rate'],mass_nom=rows[0]['inertia'])


def winners(candidates,cap):
    for coil in (H,S,O):
        offer=[(a,r) for a,r in candidates if a.core==coil and r['sag_max']<=cap and r['stroke_ok']]
        if not offer:continue
        best=max(r['rate'] for a,r in offer)
        choices=[(a,r) for a,r in offer if best-r['rate']<=.01]
        yield min(choices,key=lambda x:(x[1]['mass_nom'],x[1]['sag_max']))[0]


def energy(x,m,k,y):
    pos,vel,u,v,i=y.T
    return .5*(x.inductance*i*i+x.inertia*v*v+m*vel*vel+x.k*u*u+k*(pos-u)**2)


def replay(a,q,m,k):
    # Direct six-term power check with the midpoint rule. Compare to
    # analytical state propagation after a 20 mm/s downward impulse.
    from scipy.linalg import expm
    x=a.body(q)
    y=np.array([0.,-.02,0.,0.,0.])
    A=dynamics(x,m,k)
    roots=denominator(x,m,k)
    eig=np.linalg.eigvals(A)
    err=np.max(np.min(abs(eig[:,None]-roots),axis=1)/np.maximum(1.,abs(eig)))
    ev,V=np.linalg.eig(np.linalg.solve(np.eye(5)-.000025*A,np.eye(5)+.000025*A))
    t=np.arange(4001)
    w=(ev**t[:,None]*np.linalg.solve(V,y))@V.T
    check(abs(w.imag).max()<1.e-9,'imag')
    w=w.real
    yc=expm(A*.2)@y
    half=.5*(w[1:]+w[:-1])
    heat=x.resistance*half[:,4]**2
    visc=settle.DAMPING*(half[:,1]-half[:,3])**2+x.drag*half[:,3]**2
    stored=energy(x,m,k,w)
    loss=np.cumsum(heat+visc)*.00005
    error=np.max(abs(stored[1:]+loss-stored[0]))/stored[0]
    tail=np.sqrt(energy(x,m,k,w[-1]-yc)/stored[0])
    check(err<2.e-9 and error<1.e-9 and tail<.002,('algebra',a,q,m,k,err,error,tail))
    return dict(core=a.core.name,case=q.name,mass=m,pad=k,root_error=err,power_error=error,
             time_error=tail,remaining_pct=100.*energy(x,m,k,yc)/stored[0],
             winding_pct=100.*np.sum(heat)*.00005/stored[0],stroke_um=np.max(abs(w[:,2]))*1.e6,
             current_mA=np.max(abs(w[:,4]))*1000.,mms_200=yc[1]*1000.)


def run(record=False):
    pairs=[(a,search(a)) for a in samples()]
    chosen=[];corpus=[];test=[]
    for cap in (1.5,.15):
        for a in winners(pairs,cap):
            chosen.append(dict(cap=cap,**search(a)))
            for q in TRAIN+STRESS:
                corpus.append(dict(cap=cap,**a.key(),**evaluate(a,q)))
                if q in (NOM,STRESS[2]):
                    for m,k in OBJECTS:
                        test.append(dict(cap=cap,**replay(a,q,m,k)))
    files=write('coil',[('grid',[r for _,r in pairs],False),('chosen',chosen,False),
                ('stress',corpus,False),('audit',test,False)],record)
    receipt('coil',INPUTS,dict(candidates=len(pairs),poses=len(OBJECTS),
               cores=[asdict(c) for c in (O,H,S)],training=[asdict(q) for q in TRAIN],
               challenge=[asdict(q) for q in STRESS],checks=len(test)),record,files)
    for a in chosen:print(a)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
