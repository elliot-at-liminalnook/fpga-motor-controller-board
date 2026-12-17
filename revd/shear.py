"""Frequency-domain hypotheses, not measured grasp contacts."""
from __future__ import annotations
from dataclasses import dataclass
import argparse
import numpy as np
from scipy.optimize import nnls
from .study import require,pack,EVIDENCE,check_or_save
from .recovery import P,SEED

# Relative to mm lever geometry. Each loss element has a positive strength.
RELAX=1/(2*np.pi*np.array([.5,2.,8.,25.,70.,200.,700.]))
PSI=6894.757293168

def material(name,magnitude=True):
    # Young's moduli in Pa. Keep the two interpretations of 'dynamic'
    # separate. Low-frequency anchors are explicit assumptions.
    if name=='silicone':
        f=np.array([1.,10.,30.,50.,70.,90.])
        storage=1000.*np.array([95.,104.,112.,114.,122.,123.])
        eta=np.array([.055,.10,.13,.145,.14,.17])
        return 85.e3,f,storage*(1+1j*eta)
    raw=dict(soft=(.9,[36,57,76,95],[.72,.78,.80,.80]),
             medium=(2.7,[77,113,145,175],[.57,.62,.64,.65]),
             firm=(11.8,[186,186,266,298],[.28,.33,.36,.37]))
    pressure,E,loss=raw[name]
    f=np.array([5.,15.,30.,50.])
    storage=PSI*np.array(E)
    eta=np.array(loss)
    if magnitude: storage/=np.sqrt(1+eta**2)
    return 10*pressure*PSI,f,storage*(1+1j*eta)


def basis(f):
    s=2j*np.pi*np.array(f)[...,None]*RELAX
    return s/(1.+s)


def fit(name,magnitude=True):
    stat,f,v=material(name,magnitude)
    # E* = equilibrium spring + seven Maxwell branches in parallel.
    a=basis(f)/abs(v[:,None])
    b=(v-stat)/abs(v)
    coef,_=nnls(np.vstack((a.real,a.imag)),np.r_[b.real,b.imag])
    return np.r_[stat,coef]


@dataclass(frozen=True)
class Layer:
    kind:str
    area_mm2:float
    thick_mm:float
    shunt:float=0.
    magnitude:bool=True

    def stiffness(self):
        require(self.thick_mm>0 and self.area_mm2>0 and self.shunt>=0,'geometry')
        # Nominally incompressible, bonded simple shear G ~= E/3.
        k=fit(self.kind,self.magnitude)*(.001*self.area_mm2/self.thick_mm/3.)
        k[0]+=self.shunt
        return k

    def dynamic(self,f,object_k=np.inf):
        k=self.stiffness()
        pad=k[0]+basis(f)@k[1:]
        return pad/(1.+pad/object_k)


LAYERS={
    'silicone':Layer('silicone',200.,2.),
    'large':Layer('silicone',320.,2.),
    'soft':Layer('soft',144.,3.),
    'supported':Layer('soft',100.,3.,1800.),
    'medium':Layer('medium',100.,3.),
    'mediumThin':Layer('medium',100.,1.5),
    'firm':Layer('firm',100.,3.),
}


def overview():
    o=P.bank(SEED)
    k=.8*o['kobj'][:96]
    w=np.sqrt(k.sum(1)/o['m'][:96])
    def band(a):
        return np.percentile(a,[10,50,90]).tolist()
    # In the rigid limit use a single series estimate based on a mean side.
    ko=k.mean(1)
    loss=12*w/ko
    f=w/(2*np.pi)
    eta=np.interp(f,material('silicone')[1],np.imag(material('silicone')[2])/np.real(material('silicone')[2]))
    result=dict(hz=band(f),required_eta=band(loss),silicone_drag=band(eta*ko/w),fits={},layers={})
    for name in ('silicone','soft','medium','firm'):
        E=fit(name)
        _,freq,target=material(name)
        out=E[0]+basis(freq)@E[1:]
        result['fits'][name]=dict(E=E.tolist(),error=abs(out/target-1.).tolist(),
                                   tan=(out.imag/out.real).tolist())
    for name,l in LAYERS.items():
        body={}
        for ratio in (1.,4.,1.e5):
            # Use the original mode only as a frequency for impedance comparison.
            # The actual natural frequency changes with additional compliance.
            z=l.dynamic(f,ko*ratio)
            body[str(ratio)]=dict(drag=band(z.imag/w),shear_k=band(z.real),loss=band(z.imag/z.real))
        k0=l.stiffness()[0]
        body.update(k0=k0,strain_at_1_77N=1.765197*1000/(l.thick_mm*k0))
        result['layers'][name]=body
    return result


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--record',action='store_true')
    result=overview()
    check_or_save(EVIDENCE/'shear.json',pack(result),a.parse_args().record)
    for name,body in result['fits'].items():
        print(name,'worst error',round(100*max(body['error']),1),'%')
    for name,b in result['layers'].items():
        print(name,'strain',round(b['strain_at_1_77N'],2),'drag',
              [round(b[x]['drag'][1],2) for x in ['1.0','4.0','100000.0']])
