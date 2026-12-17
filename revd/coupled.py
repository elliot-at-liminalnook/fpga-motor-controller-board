"""Apply measured and hypothesized build effects to the frozen normal-force bench."""
from __future__ import annotations
from dataclasses import dataclass, replace
from functools import lru_cache
from math import pi,exp
import numpy as np
from . import assembly as A,profile as M,study as T,shop
from revc.force.affordable import pairs as P

@dataclass(frozen=True)
class Control:
    speed:float=78.
    gentle:float=60.
    hold:float=.32
    delay:float=.8
    estimate:float=3.e6
    ramp:float=1.
    vibration:float=1.
    stance:str='mass'
    tuning:bool=True
    period:int=5
    trim:float=1.

    def model(self,layout):
        return M.Design(path=layout.drive,spring=layout.spring,guide=layout.guide_rate,
            extra=layout.end_rate,knee=layout.engagement,backing=layout.normal_scale,
            speed=self.speed,gentle=self.gentle,hold=self.hold,delay=self.delay,
            estimate=self.estimate,ramp=self.ramp)


def instrument(case,s,w,z,m,i,c=Control()):
    """Build truth. Internal parameter overrides are never instructions to the servo.
    Only use this model for a structurally complete unit. Broken connections
    are handled by a separate diagnostic screen, not a normal powered test.
    """
    model=c.model(s)
    q=model.nominal(case)
    n=q.world
    nominal=n['ratio']
    # Ratio stays at nominal in the encoder convention. Incorrect physical
    # conversion, if present, changes effective radius, never servo mpr.
    shift=.00038245935*z['temp_gain'][i]/7.649*w.temperature
    r=dict(
        resolution=2*pi/(s.cpr*nominal),force_period=c.period,
        force_rms=.00104*exp(.20*z['noise'][i]),memory=m['memory'][i],
        bias=m['zero'][i]+m['drift'][i],beta=m['beta'][i]+shift,nonlin=m['nonlin'][i],
        softening=min(.35,.026*exp(.38*z['relax'][i])+.025*w.wear),
        # Eccentricity is varied separately from the magnetic resolution.
        pickup=.05*z['ripple'][i])
    press=A.drives.PATHS[s.drive]
    # Moving mass is an independent challenge, including fixtures and
    # the mounted output instrument. Replace the original specimen mass.
    mass=w.bridge_mass*exp(.09*z['mass'][i])
    params=dict(
        series=m['k1'][i],knee=m['knee'][i],progressive=m['k2'][i],curve=0.,
        face_spring=104.01444*m['firmness'][i],face_dash=.08277206*m['firmness'][i],
        face_knee=m['face_knee'][i],face_stiff=m['face_k'][i],
        face_mass=.0000229022*m['face_height'][i]/.003,
        guide_k=m['guide'][i],output_dry=m['pivot'][i],
        radius=press.radius*m['motion'][i],kt=n['kt']*m['kt'][i],
        r=n['r']*m['resistance'][i],load_mass=mass,
        adc_gain=1.+.015*z['digitizer'][i],offset=.005*z['current'][i],
        shape_deg=.42*z['eccentric'][i],third_deg=.08*z['ripple'][i],
        dry=n['dry']*m['gear'][i]+m['extra'][i],per_load=n['per_load']*m['loss'][i],
        gap=m['lash'][i],viscous=n['viscous']*m['drag'][i],
        pre=3e-6*w.slip_scale*exp(.4*z['gearshift'][i]),hard_share=.25)
    T.require(not (s.cpr<1 or c.period<1 or min(params['kt'],params['r'])<=0),'outside drive model')
    assist=min(q.law['dither']*c.vibration,.95*q.law['max_I'])
    return q.modify(world=params,rig=r,law={'dither':assist,'spring_v':.85*c.trim})


def calibrate(q,s,c=Control(),*,jig_error=0.,scale=None):
    # Static bench noise and accuracy differ. Integrate 800 conversions at rest.
    if scale is None:
        if c.stance=='mass':
            mass=M.S.WEIGHT
            f=mass*(1.+jig_error)
            r=M.I.lab.RIG|q.rig
            gen=np.random.default_rng([q.device.seed,q.device.index,5719])
            z,x=r['bias']+gen.normal(0.,r['force_rms']/np.sqrt(800.),2)
            x+=r['beta']*f+r['nonlin']*(f/r['sensor_range'])**2+r['memory']
            scale=M.S.gain(z,x)
        elif c.stance=='nominal': scale=1.
        else: raise ValueError('unknown reference')
    compatibility=replace(q,rig={k:v for k,v in q.rig.items() if k!='softening'})
    p,receipt=M.commission(compatibility,c.model(s),scale,retune=c.tuning)
    return p.modify(rig={'softening':q.rig['softening']}),receipt


@lru_cache(maxsize=12)
def parts(seed,shop_id,s,w,episode=0,width=48):
    batch=shop.Batch(seed,1,width,episode,shop_id)
    z=A.variables(batch,w)
    m,f=A.construct(z,s,w,force=())
    return z,m


def unit(seed,index,s=A.WIDE,w=A.World(),c=Control(),*,episode=0,width=48):
    # Normal assembly dispersion only. Apply missing-connection faults,
    # station veto and service rates explicitly in the system evaluation.
    shop_id,i=divmod(index,width)
    z,m=parts(seed,shop_id,s,w,episode,width)
    case=M.J.sample(seed,index)
    q=instrument(case,s,w,z,m,i,c)
    return calibrate(q,s,c,jig_error=z['jig'][i])


def jobs(p,i,seed):
    d={k:M.I.one(p,k) for k in M.J.PRESS}
    stop=P.obstacle(p,i//2,seed,False)
    free=P.obstacle(p,i//2,seed,True)
    d[8]=dict(success=stop['success']*free['success'],trip=max(stop['trip'],free['trip']),
              peak_N=stop['peak_N'],detect_ms=stop['detect_ms'],clear=stop['clear'],
              false=free['alarm'],open_ms=free['reach_ms'],travel_mm=max(stop['travel_mm'],free['travel_mm']))
    return d
