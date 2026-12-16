"""A force hidden by the acceleration of material beyond the sensor."""
from dataclasses import dataclass
import argparse
import numpy as np
from scipy.optimize import brentq,minimize_scalar

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .oscillate import Tone,bench,traces,direct,signals,NEW
from .reference import rounded


@dataclass(frozen=True)
class Contact:
    load_k: float
    moving: float
    face: float
    cover_k: float
    loss: float=0.
    object_loss: float=0.

    def ratio(self,hz):
        # Force on the beam per unit force on the object. Eliminate
        # surface travel using object compliance, then solve for the load
        # in the backing and infer travel of the sensor-side mounting.
        w=2.*np.pi*hz
        s=self.cover_k+1j*w*self.loss
        surface=self.load_k+1j*w*self.object_loss
        coat=1.-self.face*w*w/surface
        return coat*(1.-self.moving*w*w/s)-self.moving*w*w/surface

    def matrix(self,hz):
        # Different check. Move the foot a unit distance, solve the
        # driven two-mass problem and read the two resulting reactions.
        w=2.*np.pi*hz
        s=self.cover_k+1j*w*self.loss
        surface=self.load_k+1j*w*self.object_loss
        m=np.array([[s-self.moving*w*w,-s,-1.],
                    [-s,s+surface-self.face*w*w,0.],[1.,0.,0.]])
        q=np.linalg.solve(m,[0.,0.,1.])
        return q[2]/(q[1]*surface)

    def modes(self):
        # With neither input force nor damping, eigenfrequencies give
        # the zeroes of measured force. Use a symmetric mass scaling.
        k=self.cover_k
        j=np.diag([1./np.sqrt(self.moving),1./np.sqrt(self.face)])
        w=np.linalg.eigvalsh(j@np.array([[k,-k],[-k,k+self.load_k]])@j)
        return np.sqrt(w)/(2.*np.pi)

    def weakest(self):
        f=self.modes()[0]
        x=minimize_scalar(lambda x:abs(self.ratio(x)),bounds=(.5*f,1.5*f),
                          method="bounded",options=dict(xatol=1.e-10))
        need(x.success,"minimum search")
        return x.x,x.fun


def section(w,force):
    # Independently differentiate the smooth clamped web energy and
    # integrate the cubic distribution of engaged backing springs.
    need(w["face_grade"]==1. and not w.get("face_curve") and w["power"]==1.,
         "study uses a linear spring and optional dissipation")
    L=w["face_span"]
    r=w["face_ramp"]
    def group(x):
        y=max(x-w["face_knee"],0.)
        f=min(y/r,1.)
        load=w["face_stiff"]*(r*f**4/4.+max(0.,y-r))
        tangent=w["face_stiff"]*f**3
        return load,tangent
    b=2.*w["face_web"]*L*L
    def closure(x):
        return w["face_spring"]*x+b*x*(1.-L/np.hypot(x,L))+group(x)[0]-force
    x=brentq(closure,0.,.01,xtol=1.e-17)
    backing,stiff=group(x)
    k=w["face_spring"]+stiff+b*(1.-(L/np.hypot(x,L))**3)
    damping=w["face_dash"]+w["face_visc"]*backing
    return Contact(1./w["pad"],w["tip_mass"],w["face_mass"],k,damping,force*w.get("dissipation",0.))


def check(i,t=Tone(80),seed=NEW,alter=None):
    rig=bench(i,t,seed,adjust=alter)
    w=rig[1]
    c=section(w,t.load)
    weak,low=c.weakest()
    y=dict(traces(rig,t,which=(1,-1)))
    z=signals(rig,t,y)
    k=rig[-1]["first"]+t.window.start
    def h(key): return direct(.5*(y[1][key][k:]-y[-1][key][k:]),t)
    seen=h("beam_force")/h("actual")
    predicted=c.ratio(t.Hz)
    need(abs(predicted-c.matrix(t.Hz))<1.e-11,"independent harmonic solve")
    return rounded(dict(i=i,seed=seed,hz=t.Hz,load_N=t.load,step_gf=t.size/GF,
        object_N_mm=c.load_k*.001,foot_g=c.moving*1.e3,face_mg=c.face*1.e6,
        backing_N_mm=c.cover_k*.001,dash_Ns_m=c.loss,
        minimum_Hz=weak,low_gain=low,ratio=abs(seen),expected=abs(predicted),
        error=abs(seen-predicted),real=seen.real,imag=seen.imag,observed=abs(h("corrected")/h("actual")),
        actual_gf=abs(h("actual"))/GF,measured_gf=abs(h("corrected"))/GF,
        indicated_gf=abs(h("estimated"))/GF,phase_deg=z["pair_phase_deg"],rms_gf=z["rms_gf"],
        valid=z["contact"],balance_nJ=z["balance_nJ"],momentum_nN=z["momentum_nN"]),9)


def challenge(record):
    rows=[]
    # Reference damping ratio between loss stiffness and elastic stiffness
    # at 80 Hz. Every individual time trace uses a fixed contact law.
    for factor in (1.,.65,1.35):
        for loss in (0.,.05,.14,.25,.5):
            for refine in (1,4):
                def adjust(u,w,c,z,first):
                    w["pad"]/=factor
                    w.update(dissipation=loss/(4.*w["pad"]*2.*np.pi*80.),refine=refine)
                r=check(6,alter=adjust)
                rows.append(r|dict(scale=factor,loss80=loss,refine=refine))
                if refine==1:
                    print(factor,loss,*(round(r[k],6) for k in ("minimum_Hz","ratio",
                          "expected","actual_gf","measured_gf","rms_gf")),flush=True)
    save(EVIDENCE/"anti_loss.csv",tab(rows),record)


def main(record):
    rows=[]
    for i in range(15):
        for hz in (50,80,100,200):
            rows.append(check(i,Tone(hz)))
        print(i,*(round(rows[-1][k],6) for k in ("minimum_Hz","low_gain")),
              max(x["error"] for x in rows[-4:]),flush=True)
    save(EVIDENCE/"anti_resonance.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--loss",action="store_true")
    args=p.parse_args()
    (challenge if args.loss else main)(args.record)
