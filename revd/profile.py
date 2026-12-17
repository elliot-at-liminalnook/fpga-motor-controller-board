"""Map an actuator specification to the existing 20 kHz C bench."""
from __future__ import annotations
from dataclasses import dataclass, replace
from typing import NamedTuple
import numpy as np
from revc.force.affordable import integrate as I, station as S
from . import drives
from .study import require

J,B,C=I.J,I.B,I.C


@dataclass(frozen=True)
class Design:
    path: str='C'
    spring: float=2000.
    curve: float=0.
    extra: float=0.
    knee: float=0.
    backing: float=1.
    guide: float=60.
    amplitude: float | None=None
    hold: float=.32
    delay: float=.80
    speed: float=78.
    gentle: float=60.
    ramp: float=1.
    estimate: float | None=None

    def nominal(self,case):
        p=drives.drive(case,self.path)
        nominal=p.law
        vibration=self.amplitude
        if vibration is None:
            vibration={'C':3.,'budget':10.,'directAC':.30}.get(self.path,
                      nominal['coulomb']+nominal['traction']*4.5)
        vib=min(vibration/nominal['newton_A'],.95*nominal['max_I'])
        feed=self.estimate if self.estimate is not None else self.curve
        w=dict(guide_k=self.guide,output_dry=0.,series=case.world['series']*(self.spring/600.),
               curve=self.curve,progressive=self.extra,knee=self.knee)
        w.update(C.device_face(case))
        w['face_stiff']*=self.backing
        return p.modify(world=w,rig=C.K1.CELL,law=dict(guide=self.guide,spring=self.spring,
               spring_curve=feed,dither=vib,dither_hz=239.,dither_rad=.3,
               omega=self.speed,near_rate=self.gentle))

    def post(self):
        return I.G|dict(dg_ramp=self.ramp,hold_A=self.hold,hold_delay=self.delay,relax=1.)


class Reading(NamedTuple):
    ripple_gf: float
    selected: float
    seconds: float
    attempts: int
    fallback: int
    travel_mm: float
    peak_N: float
    trip: int
    scale: float


def commission(q,design,scale,*,retune=True):
    # q contains both hidden world and interface. Only signal traces are
    # used in decision rules. Nominal controller constants do not vary with
    # the manufactured world. The actuator path itself is disclosed.
    air=replace(q,device=replace(q.device,gap=.05)).modify(world=C.STATION_OBJECT)
    # The archived free-air binary precedes the backing history parameter.
    # It cannot engage the loaded backing in a motionless tare. Keep that
    # parameter in the loaded station and every deployed task.
    free=replace(air,rig={k:v for k,v in air.rig.items() if k!='softening'})
    zero=C.K1.free_air_tare(free)
    bk=C.A.breakaway(free)
    dry,fallback,_=C.A.coulomb_from(bk,air)
    law=design.post()|dict(coulomb=dry,tare=zero,load_scale=scale)
    stop=replace(q.device,gap=.0005).inputs(3,0)
    scores=[]
    travel,peak=0.,0.
    tripped=False
    for proportion in ((1.,0.,.5) if retune else (1.,)):
        tr=q.law["traction"]*proportion
        y=B.run(B.wrap(air.modify(law=law|dict(traction=tr))),stop)
        stats=J.common(y)
        travel=max(travel,stats['travel_mm'])
        peak=max(peak,stats['peak_N'])
        tripped|=bool(stats['trip'])
        raw=y.sensed[-6000:].reshape(-1,20).mean(1)
        ripple=float(np.ptp(raw)*scale/I.GF)
        scores.append((ripple,tr))
        if ripple<=5. or tripped: break
    rms,chosen=min(scores)
    read=Reading(rms,chosen,bk['seconds']+.060+len(scores)*len(stop)/J.HZ,len(scores),
                 int(fallback),travel,peak,int(tripped),scale)
    return B.wrap(q.modify(law=law|dict(traction=chosen))),read


def inherited(case,design):
    """Use C's synthetic manufacturing distribution only for a paired screen."""
    n=design.nominal(case)
    w,r=C.A.draw(case,n)
    p=n.modify(world=w,rig=r)
    scale=S.gain(*S.observations(p.rig,case.seed+37*case.index))
    return commission(p,design,scale)
