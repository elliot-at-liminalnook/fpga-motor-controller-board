"""Independent sampled R-L motor and hold, with a finite digital aperture."""
from dataclasses import dataclass
from functools import lru_cache
import math
import cmath
from .held import need
from .excite import RATE

PERIOD=1./RATE
STEP=PERIOD/1800.
EXTRA=.0067+.0005+.001


@lru_cache(maxsize=12)
def aperture(average,sample,delay_us=0):
    # Build finite impulse weights by convolving rectangular windows.
    taps=[1]
    for width in ((32,32,900) if average else (128,128,128)):
        nxt=[]
        value=0
        for j in range(len(taps)+width-1):
            if j<len(taps):
                value+=taps[j]
            if j>=width:
                value-=taps[j-width]
            nxt.append(value)
        taps=nxt
    norm=sum(taps)
    # Each pipelined box beyond the first adds one bit period to the
    # data age. One SD bit flies between the model pins in both cases.
    last=sample-(48 if average else 26)-2-4-delay_us*36
    return tuple((last-2*j,w/norm) for j,w in enumerate(taps))


@dataclass(frozen=True)
class Sample:
    R:float
    decay:float
    mean:float
    weights:tuple

    def signal(self,z):
        # Voltage u[k] held over interval k. x[k+1]=a*x[k]+b*u[k].
        x0=(1-self.decay)/(self.R*(z-self.decay))
        sensed=sum((s*x0+v/self.R)*z**lag for lag,s,v in self.weights)
        physical=self.mean*x0+(1.-self.mean)/self.R
        # One interval from the arithmetic launch to the newly latched duty.
        return sensed/z,physical/z


@lru_cache(maxsize=256)
def plant(average,sample,uH,resistance,delay_us=0):
    need(resistance>0. and uH>0. and delay_us>=0,'R-L model range')
    k=PERIOD*resistance/(uH*1.e-6)
    avg=-math.expm1(-k)/k
    groups={}
    for tick,weight in aperture(average,sample,delay_us):
        lag,phase=divmod(tick,1800)
        x=math.exp(-phase*k/1800.)
        pair=groups.setdefault(lag,[0.,0.])
        pair[0]+=weight*x
        pair[1]+=weight*(1-x)
    return Sample(resistance,math.exp(-k),avg,tuple((lag,*p) for lag,p in sorted(groups.items())))


def gains(kp,ki,volts):
    # The centered modulator uses trunc(900/sqrt(3)) = 519 ticks per
    # normalized unit of voltage. The inherited half-bus comment is stale.
    scale=volts*519./(900.*80.)
    return kp/4096*scale,ki/32768*scale


def discrete(p,freq,g):
    z=cmath.exp(1j*math.tau*freq/RATE)
    sense,output=p.signal(z)
    control=g[0]+g[1]/(1.-1./z)
    loop=control*sense
    current=control*output/(1.+loop)
    return loop,current


def margins(p,g):
    def lower(k,target):
        def value(f):
            return abs(discrete(p,f,g)[k])
        l=1.
        # First falling crossing. Must expose multiple crossings separately.
        for r in (200.,400.,600.,800.,1000.,1200.,1500.,2000.,2500.,3000.,4000.,5000.,6500.,8000.,9999.):
            if value(r)<target:
                break
            l=r
        else:
            return None
        for j in range(26):
            mid=(l+r)*.5
            if value(mid)<target:
                r=mid
            else:
                l=mid
        return r
    unity=lower(0,1.)
    bandwidth=lower(1,math.sqrt(.5))
    # Principal angle at the first crossover in the trial range.
    if unity is None or bandwidth is None: return None
    phase=math.degrees(cmath.phase(discrete(p,unity,g)[0]))
    return unity,180.+phase if phase<0. else phase-180.,bandwidth


def step(p,g,n=140):
    # Independent recurrence, unit command and zero initial energy.
    bias=0.
    x=[0.]
    u=[0.]
    curve=[]
    for j in range(n):
        q=sum(s*x[j+lag]+v*u[j+lag]/p.R for lag,s,v in p.weights if j+lag>=0)
        e=1.-q
        bias+=e*g[1]
        u.append(bias+e*g[0])
        curve.append(p.mean*x[j]+(1.-p.mean)*u[j]/p.R)
        x.append(p.decay*x[j]+(1.-p.decay)*u[j]/p.R)
    return curve
