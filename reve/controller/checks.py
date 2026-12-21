"""Causal monitoring rules separate from trajectory scoring. Array operations batch time.

Inputs at decision k are past or present. All currents cover the central 12
samples from the preceding carrier. Position is at the preceding midpoint.
No fitted trajectory, hidden motor parameter or future measurement enters here.
"""
from dataclasses import dataclass
import numpy as np

SCALE=65536/(2*np.pi)
START_OVERFLOW=2**21
N=12


def units(phi):
    """One wrapped electrical turn on an unsigned 16-bit circle."""
    return np.rint(phi*SCALE).astype(np.int32)&65535


def distance(a,b):
    return np.abs(((a-b+32768)&65535)-32768)


def lag(x,count=1):
    """Delay without wraparound. Prefix has no previous motion or transfer."""
    return np.concatenate([np.broadcast_to(x[0],(count,*x.shape[1:])),x])[:len(x)]


def accumulated(a,k):
    p=np.cumsum(a)
    return p-np.r_[np.zeros(min(k,len(a))),p[:max(0,len(a)-k)]]


def repeated(a):
    index=np.arange(len(a),dtype=int)
    return index-np.maximum.accumulate(np.where(a!=lag(a),index,0))


@dataclass(frozen=True)
class Signals:
    lead:np.ndarray          # code sums signed about center
    second:np.ndarray
    flat:np.ndarray          # primary raw min and max match on all 3
    bad:np.ndarray           # primary clips
    backup_bad:np.ndarray    # secondary clips
    angle:np.ndarray         # primary claimed angle, unsigned turn codes
    hall:np.ndarray          # 0..5 or invalid
    optical:np.ndarray       # independent position, unsigned turn codes
    raw:np.ndarray           # latest primary telegram value
    motion:np.ndarray        # uncapped electrical estimate, radians per 50 us


@dataclass(frozen=True)
class Policy:
    label:str
    position:str              # repeat, stationary, flux, hall, optical or relative
    limit:int                 # electrical turn units, or repeated carrier count
    currents:int              # number of secondary channels observed
    difference:int            # sum tolerance
    imbalance:int             # sum of all lead codes
    standby:int=0             # consecutive flat windows


def checks(sig):
    """Generate all comparable fixed-point differences before thresholding."""
    a=sig.angle
    sec=sig.hall
    ht=distance(a,np.array([0,10923,21845,32768,43691,54613])[sec%6])
    ht=np.where((sec>=6)|(sec<0),START_OVERFLOW,ht)
    # A changing electrical angle must leave the old packet behind.
    # Repeated values can still be legal at rest or near a reversal.
    count=repeated(sig.raw)
    same=np.where(sig.flat,repeated(sig.flat)+1,0)
    movement=accumulated(sig.motion,12)/3.
    slip=distance(units(movement),a-lag(a,12))
    slip[:12]=0
    frozen=np.where(count>=8,np.abs(np.rint(movement*SCALE)),0).astype(int)
    # A local displacement over twelve switching periods need not depend
    # on factory alignment. Check gross static error separately.
    gap=distance(a,sig.optical)
    relative=distance(a-lag(a,12),sig.optical-lag(sig.optical,12))
    compare=abs(sig.lead-sig.second)
    levels=dict(primary=sig.bad,watch=np.abs(np.sum(sig.lead,axis=1)),
                standby=same,repeat=count,stationary=frozen,flux=slip,hall=ht,
                optical=gap,relative=np.maximum(relative,gap//3))
    for n in (1,2,3):
        levels['channels'+str(n)]=np.where(sig.backup_bad[:,:n].any(axis=1),
                            START_OVERFLOW,np.max(compare[:,:n],axis=1))
    return levels


def trip(levels,p):
    active=levels['primary']|(levels['watch']>p.imbalance)
    if p.position!='none':active|=levels[p.position]>p.limit
    if p.currents:active|=levels['channels'+str(p.currents)]>p.difference
    if p.standby:active|=levels['standby']>=p.standby
    return active
