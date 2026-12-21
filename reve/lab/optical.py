"""Uncalibrated disk and real encoder frames for a two-pickup experiment.

All length parameters in metres. True edge IDs, times, and geometry are
kept outside the service algorithm. Absolute alignment is unobservable.
"""
from dataclasses import dataclass,replace
import numpy as np

from ..controller import marks,identify
from . import wire,openrotor as p
from .cohort import rng
from .records import check,EVIDENCE

A=p.RAD
TURN=p.T
MM=.001
INPUTS=[*p.INPUTS,__file__,marks.__file__,EVIDENCE/'indexing-sources.json',
        EVIDENCE/'whole.json','docs/rev-e/INDEX-TEST.md','docs/rev-d/PRINT.md']
RATE=4000.
SPEEDS=(5.,-5.,11.,-11.,8.,-8.)
READERS=('core','OA','poll','light')


@dataclass(frozen=True)
class Geometry:
    count:int
    pitch:np.ndarray
    gradient:np.ndarray
    hub:complex
    axis:float
    radii:tuple
    positions:tuple
    threshold:np.ndarray
    jitter:float
    gate_latency:np.ndarray
    thickness:float
    wobble:float

    def fixed(self,port):
        # Solve where the projected ray at the given observation radius
        # meets a physical edge in the rotating disk coordinates. Hub
        # eccentricity and printed edge angular errors need not be small.
        r=self.radii[port]
        phi=self.positions[port]
        rho=np.full_like(self.pitch,self.axis)
        for _ in range(6):
            bearing=self.pitch+self.gradient*(rho-self.axis)/self.axis
            local=self.hub*np.exp(-1j*bearing)
            rho=np.sqrt(r*r-local.imag**2)-local.real
        point=self.hub+rho*np.exp(1j*(self.pitch+self.gradient*(rho-self.axis)/self.axis))
        check(np.max(abs(abs(point)-r))<1.e-11,'intersection refinement')
        return phi-np.angle(point)+self.threshold[port]/r

    def viable(self):
        # No CAD or obstruction model. Only pitch order, dark plateau
        # width for a nominal half-pitch slit and clearance in one slot.
        edge=np.diff(np.sort(self.pitch%TURN))
        # The final circular gap is included as well.
        angles=np.sort(self.pitch%TURN)
        edge=np.r_[edge,angles[0]+TURN-angles[-1]]
        residual=self.axis*(edge.min()-np.pi/self.count)
        axial=.0031-self.thickness-2*self.wobble
        return residual,axial


@dataclass(frozen=True)
class Build:
    radius:float=.032
    placement:float=.00025       # standard deviation in coupled slots
    setting:float=.00012         # individual head radius
    plate:float=.00023           # wheel press offset
    edge:float=.00011            # standard deviation along the circumference
    slope:float=.030             # d(tangential error)/d(radius)
    repeat:float=.000007         # random edge noise
    shape:float=.000012          # fixed differential threshold shift
    strain:float=.0025           # twofold angular distortion
    angle_sd:float=.45*A


def wheel(lot,index,n,gap,spec=Build(),fault='plain'):
    r=spec.radius
    g=rng(lot,index,'assembly',9180)
    b=rng(lot,index,'mechanics',9180)
    e=rng(lot,index,'electronics',9180)
    # Slots one and two are closed. A 3-pitch gap is visible without a
    # separate index input. The irregular locations are *not* given to fit.
    pitch=TURN*np.r_[0,3:n]/n
    shift=b.uniform(0.,TURN)
    err=b.normal(0.,spec.edge,len(pitch))
    deform=spec.strain*np.sin(2*pitch+shift)
    detail=spec.strain*.30*np.sin(3*pitch+.7*shift)
    bias=g.normal(0.,spec.placement)
    R=r+bias+g.normal(0.,spec.setting,2)
    if fault=='radius':R[1]+=.0012
    angles=(0.,gap+g.normal(0.,spec.angle_sd))
    gradient=b.normal(0.,spec.slope,len(pitch))
    if fault=='systematic':gradient+=.12*np.sin(pitch+1.)
    hub=g.normal(0.,spec.plate)+1j*g.normal(0.,spec.plate)
    threshold=e.normal(0.,40.e-6,(2,1))+e.normal(0.,spec.shape,(2,len(pitch)))
    # A differential error locked to the wheel can survive any number
    # of unchanged passes. Compare a common disturbance separately.
    if fault in ('periodic','common'):
        f=100.e-6*np.sin(2*pitch+2.)
        threshold[1]+=f
        if fault=='common':threshold[0]+=f
    t=e.uniform(7.,24.,(2,2))*1.e-6
    thickness=b.uniform(.85e-3,1.5e-3)
    wobble=g.uniform(.06e-3,.46e-3)
    if fault=='axial':wobble+=.001
    return Geometry(n,pitch+err/r+deform+detail,gradient,hub,r,tuple(R),angles,threshold,
               spec.repeat,t,thickness,wobble)


@dataclass(frozen=True)
class Truth:
    first:np.ndarray
    second:np.ndarray
    peak_speed:float


def simulate(fn,sensor,disk,lot,index,j,speed,rate=RATE,fault='plain',warp=None):
    # Take the measured result at each crossing using an independent
    # time parametric encoder history. Uniform effective event timestamps.
    wave=rng(lot,index,'task',9900+j)
    noise=rng(lot,index,'noise',9900+j)
    jitter=rng(lot,index,'link',9900+j)
    shot=rng(lot,index,'observer',9900+j)
    random=rng(lot,index,'electronics',9955)
    drift=rng(lot,index,'drift',9900+j)
    sign=1 if speed>0 else -1
    q=2.28*TURN
    length=round(q*rate/abs(speed))
    time=np.arange(length+1,dtype=float)/rate
    start=wave.uniform(0.,TURN)
    u=wave.uniform(0.,TURN,3)
    k=wave.uniform(0.,1.,3)*np.array([.25,.075,.03])

    def motion(y):
        x=y.copy()
        dx=np.ones_like(y)
        for f,amp,shift in zip((1,3,7),k,u):
            x+=amp/f*(np.sin(f*y+shift)-np.sin(shift))
            dx+=amp*np.cos(f*y+shift)
        return x,dx

    # A record starts at a random rotor angle. Use Newton only in the
    # independent plant to timestamp crossings, with residual readback.
    stop=motion(np.asarray([time[-1]*abs(speed)]))[0][0]
    measured=time-sensor.age+jitter.uniform(-1.,1.,len(time))*sensor.time_uncertainty
    if sensor.interval:
        period=sensor.interval*(1.+random.uniform(-.01,.01))
        measured-=np.remainder(measured+shot.uniform(0.,period),period)
    x,dx=motion(measured*abs(speed))
    theta=start+sign*x
    encoder=theta if warp is None else warp(theta)
    value=sensor.angle(encoder)+noise.normal(0,sensor.sigma,len(theta))
    raw=sensor.raw(value)
    mode=p.SENSORS[sensor.kind][0]
    physical=wire.encode(mode,raw)
    if fault=='packet' and j==2:physical[53,1]^=4
    samples=wire.receive(fn,mode,physical)
    valid=bool(not samples.status.any())
    ports=[]
    which=[]
    for h in range(2):
        fixed=disk.fixed(h)
        travel=(sign*(fixed-start))%TURN
        positions=np.r_[travel,travel+TURN,travel+2*TURN]
        ids=np.tile(np.arange(len(fixed)),3)
        if fault=='slip' and h==1 and j==4:positions+=.03
        positions+=drift.normal(0.,disk.jitter/disk.radii[h],len(positions))
        order=np.argsort(positions)
        ids=ids[order]
        positions=positions[order]
        included=(positions>=0.)&(positions<=stop)
        y=positions[included]
        at=y.copy()
        for _ in range(7):
            a,b=motion(at)
            at-=(a-y)/b
        check(np.max(abs(motion(at)[0]-y))<1.e-11,'crossing time')
        delay=disk.gate_latency[h,int(sign<0)]
        event=at/abs(speed)+delay+shot.normal(0.,2.e-6,len(at))
        event=np.rint(event*168.e6)/168.e6
        allowed=(event>0.)&(event<time[-1])
        label=ids[included][allowed]
        event=event[allowed]
        if fault=='miss' and h==1 and j==0:
            middle=len(event)//2
            label=np.delete(label,middle)
            event=np.delete(event,middle)
        if fault=='swap' and h==1 and j==1:
            event+=TURN/(abs(speed)*disk.count)
        ports.append(event)
        which.append(label)
    record=marks.Capture(samples.turn,*ports,j,valid)
    return record,Truth(*which,float(max(dx)*abs(speed)))


def reference(sensor,x=None):
    theta=np.linspace(0.,TURN,4096,endpoint=False) if x is None else x
    return theta,sensor.angle(theta),sensor.quantized(theta)


def score(sensor,fit,lot,i):
    theta,x,q=reference(sensor)
    target=sensor.zero+sensor.sign*theta
    raw=x-target
    # Zero can be shifted by any constant. This evaluates *shape*.
    def metrics(reading):
        error=marks.wrap(fit.correct(reading)-target)
        residual=marks.wrap(error-np.angle(np.mean(np.exp(1j*error))))/A
        return float(np.sqrt(np.mean(residual**2))),float(max(abs(residual)))
    a,b=metrics(x)
    c,d=metrics(q)
    changed=x+rng(lot,i,'noise',10101).normal(0.,sensor.sigma,len(x))
    e,f=metrics(sensor.raw(changed)*(TURN/(1<<p.SENSORS[sensor.kind][1])))
    return dict(raw=p.rms(raw)/A,smooth=a,smooth_max=b,rms=c,worst=d,
                noise_rms=e,noise_peak=f,met=int(c<=.05 and d<=.15))


def reader(lot,i,key,adverse='plain'):
    d=p.setup('M83',key,'local',lot,i,adverse)
    return d.sensor


def turnset(fn,lot,i,key,n,gap,build=Build(),speed=SPEEDS,fault='plain',rate=RATE):
    head=reader(lot,i,key,fault)
    device=wheel(lot,i,n,gap,build,fault)
    # Mean age comes from the nominal interface. Do not use actual age.
    _,_,_,_,age,update=p.SENSORS[key]
    lead=(age+.5*update-13.)*1.e-6
    if fault=='clock':lead+=.00042
    if fault=='delayed':lead+=.00015
    sets=[simulate(fn,head,device,lot,i,j,v,rate,fault)
          for j,v in enumerate(speed)]
    cfg=marks.Procedure(n,6,1./rate,lead,gap,22.,True)
    return head,device,[r for r,g in sets],[g for r,g in sets],cfg


def evaluate(config,lot,i,method='pair'):
    head,device,records,ground,cfg=config
    good=0
    available=0
    mismatched=0
    bad=0
    width,room=device.viable()
    fit=None
    stats=dict.fromkeys('raw smooth smooth_max rms worst noise_rms noise_peak met'.split(),'')
    try:
        windows=[]
        for record,g in zip(records,ground,strict=True):
            event=marks.locate(cfg,record,method=='pitch')
            if method=='pair':
                labels=g.first[event.first]
                mismatched+=int(np.sum(labels!=g.second[event.second]))
            windows.append(event)
        fit=marks.solve(windows,cfg,method)
        why=fit.warning()
    except identify.Refusal as exc:
        why=str(exc)
    if fit is not None:
        stats=score(head,fit,lot,i)
        good=int(stats['met'] and not mismatched and width>.00025 and room>0)
        available=int(not why)
        bad=int(available and not good)
    details=dict(singular=fit.singular if fit else '',rms_fit=fit.rms/A if fit else '',
          held=fit.held/A if fit else '',error_repeat=fit.disagreement/A if fit else '',
          separation=fit.quality if fit else '')
    return dict(method=method,fitted=int(fit is not None),issued=available,
              accepted_good=available*good,accepted_bad=bad,refused_good=(1-available)*good,
              mismatch=mismatched,reason=why,available_um=1.e6*width,air_um=1.e6*room,
              spacing_deg=(device.positions[1]-device.positions[0])/A,
              dr_mm=(device.radii[1]-device.radii[0])/MM,**details,**stats),fit
