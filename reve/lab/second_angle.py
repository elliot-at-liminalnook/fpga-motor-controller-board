"""Coarse latches or incremental optical counter. Actual rotor drives the sensor only."""
from dataclasses import dataclass
import numpy as np

from .sidecar import c,SLOT
from .records import check

TAU=np.pi*2
RADM=np.pi/(180*60)
TRACK=2000


def sweep(b,t):
    return c.s.trajectory(b.case,b.angle,b.phase,b.initial)(t+b.warm*c.s.T)


def hysteresis(field,up,down):
    """Resolve a Schmitt latch forward. Assume known initial polarity within its band."""
    check(np.all(up>down),'latch thresholds')
    k=np.arange(len(field)).reshape(-1,1)
    passed=field>=up
    below=field<=down
    last=np.maximum.accumulate(np.where(passed|below,k,-1),axis=0)
    return np.where(last<0,field[0]>0,passed[last,np.arange(field.shape[1])])


def sectors(bits):
    key=bits[:,0].astype(int)+2*bits[:,1]+4*bits[:,2]
    centers=np.array([-1,0,2,1,4,5,3,-1])[key]
    return centers


@dataclass(frozen=True)
class Positions:
    hall:np.ndarray       # sector, negative if illegal
    disk:np.ndarray       # electrical angle after index alignment, radians
    signals:np.ndarray    # raw three Hall outputs
    counts:np.ndarray     # edges from an independent mechanical reference
    strong_mT:float
    accuracy_rad:float
    rate_hz:float
    acceleration:float


def sense(x,count,mode='nominal'):
    m=x.d.plant.machine
    rand=c.p.rng(x.lot,x.index,'electronics',99070+list(c.DUTY).index(x.b.motor))
    # Sample the separate angle channel one half period before the new
    # command. No data arriving at the future actuation center are used.
    t=(np.arange(count)-.5)*SLOT
    a=rand.uniform
    delay=a(6.,25.,3)*1.e-6
    pickup=a(-2.,2.,3)*np.pi/180.
    fields=a(21.,39.)*(.36 if mode=='weak' else 1.)
    variation=a(.94,1.06,3)
    phase=a(-np.pi,np.pi,3)
    machine,_=sweep(x.b,t[:,None]-delay)
    e=m.axis(machine)*m.order-(np.arange(3)*TAU/3.+pickup)
    hall_field=fields*variation*(np.cos(e)+.035*np.cos(3*e+phase))
    latch=hysteresis(hall_field,a(1.,5.,3),a(-5.,-1.,3))
    state=sectors(latch)

    # Count edges of a nominal 500-cycle wheel. Model periodic placement
    # errors and quadrature asymmetry independently of the primary sensor.
    pos,vel=sweep(x.b,t-a(.4,2.)*1.e-6)
    center=a(0.,TAU)
    # A separate mechanical datum leaves a small index registration error.
    mount=a(-6.,6.)*RADM
    if mode=='moved':mount+=1.5*np.pi/180.
    amp=a(4.,40.)*RADM
    off=a(0.,TAU)
    err=amp*np.sin(pos+off)
    line=(pos-center+mount+err)*TRACK/TAU
    widths=a(-.16,.16,4)
    # The nearest boundary representation changes at half a pitch.
    upper=np.floor(line+.5).astype(int)
    edges=upper-(line-upper<widths[upper%4])
    read=center+(edges+.5)*TAU/TRACK
    angle=c.p.delta(m.axis(read)*m.order,0.)
    hz=np.max(np.abs(vel))*500/TAU
    accel=np.max(np.abs(np.diff(vel)),initial=0.)/SLOT
    return Positions(state,angle,latch,edges,fields,amp,hz,accel)
