"""Independent source and ADC for testing unpowered voltage transfer maps.

The algorithm only sees code counts per sweep direction. Geometry, shunts
and current reference are separate perturbations. No energization interface.
"""
from dataclasses import dataclass
import numpy as np

from ..controller import density,identify
from . import relative,sar
from .cohort import rng
from .records import check

FS=1_500_000
CODE_COUNT=4096
TAU=0.0068
DURATION=.034
UT=np.arange(round(FS*DURATION))/FS
MIDDLE=2048.5


@dataclass(frozen=True)
class Errors:
    voltage:float=0.     # 2x half-amplitude change in capacitance vs V/Vref
    curve:float=0.       # parabolic C(V)
    kink:float=0.        # amplitude in codes of a common voltage distortion
    spur:float=0.        # amplitude in codes of a synchronous tone
    memory:float=0.      # fraction replaced by a slow pole approximation
    offset:float=0.      # static input shift along the calibration channel
    distinct:float=0.    # independent channel-dependent disturbance in codes
    drift:float=0.       # relative change in a sweep duration across cycles
    scatter:float=.75    # codes RMS on the voltage input


def m(x,r):
    return r*x/(1+(r-1)*x)


def collision(r=1.002):
    # Starting with a plain exponential, the same comparator decisions result
    # when a voltage reparameterization changes both thresholds and source.
    # Check the constitutive law analytically at each edge and independently
    # by piecewise-linear numerical integration of the second source.
    x=np.arange(1.,4096)/4096.
    y=m(x,r)
    C=r/(r-(r-1)*y)
    derivative=r/(1+(r-1)*x)**2
    charge=C*derivative/r/(1-y)
    drain=C*derivative/y
    dQ=np.max(abs((1-x)*charge-1))
    dD=np.max(abs(x*drain-1))
    check(max(dQ,dD)<1.e-10,'transformed differential equation')
    # Absolute time constants are immaterial. Do not integrate at the
    # singular rails. Compare over more than the entire current study span.
    raw=np.linspace(.025,.975,131073)
    measure=m(raw,r)
    cap=r/(r-(r-1)*measure)
    def compare(f,elapsed):
        dt=np.diff(measure)*.5*(f[1:]+f[:-1])
        return float(max(abs(np.cumsum(dt)-elapsed[1:])))
    charge_time=compare(cap/(r*(1-measure)),np.log((1-raw[0])/(1-raw)))
    fall_time=compare(cap/measure,np.log(raw/raw[0]))
    check(max(charge_time,fall_time)<1.e-7,'independent integration')
    # Linear transfer with one gain and offset from a small independent test.
    a=.03
    slope=(m(.5+a,r)-m(.5-a,r))/(2*a)
    angles=np.arange(3600)*(2*np.pi/3600)
    phases=relative.vectors(angles)
    examples=[]
    for request in [.05,.6,6.,10.,30.,60.]:
        exact=.5+phases*request/200.
        restored=(m(exact,r)-m(.5,r))*200./slope
        error=np.sum(restored*phases*2/3,axis=1)-request
        bins=np.fft.rfft(error)/len(error)
        examples.append(dict(load_A=request,peak_mA=float(max(abs(error)))*1000.,
                      third_rms_mA=float(abs(bins[3]))*np.sqrt(2)*1000.,
                      mean_mA=float(error.mean())*1000))
    return dict(r=r,unit_step_error=float(np.max(abs(y-x))*4096),
        fraction_error_up=float(dQ),fraction_error_down=float(dD),
        interval_error_up=charge_time,interval_error_down=fall_time,examples=examples)


def response(e):
    # Numerically integrate dt/dvoltage for each transient. The solver that
    # estimates the converter has no access to this table or its time axis.
    t=np.linspace(0.,8.,32769)
    x=-np.expm1(-t)
    capacitance=lambda v:1+e.voltage*(v-.5)+e.curve*(v-.5)**2
    def piece(v):
        c=capacitance(v)
        check(np.min(c)>.4,'nonphysical capacitance')
        return np.r_[0.,np.cumsum(.5*(c[1:]+c[:-1])*np.diff(t))],v
    return piece(x),piece(1-x)


def source(lot,index,e,directions=8):
    check(1<=directions<=64,'sweep count')
    fixed=rng(lot,index,'assembly',30100)
    base=TAU*fixed.uniform(.93,1.07)
    up,down=base*fixed.uniform(.992,1.008,2)
    low,drop=fixed.uniform(.0002,.005,2)
    pulse=fixed.uniform(0,2*np.pi)
    side=response(e)
    inst=rng(lot,index,'task',30101)
    previous=0.
    for repeat in range(directions):
        scale=1+e.drift*(repeat-(directions-1)/2)/directions
        for k,tau in enumerate([up,down]):
            # The preceding level never reaches the asymptote exactly.
            elapsed=(UT+inst.random()/FS)/(scale*tau)
            time,ideal=side[k]
            # Interpolate with an initial condition from the preceding level.
            initial=np.interp(previous,
                              ideal[::-1] if k else ideal,time[::-1] if k else time)
            v=np.interp(elapsed+initial,time,ideal)
            previous=v[-1]
            if e.memory:
                v=(1-e.memory)*v+e.memory*(np.exp(-elapsed/5) if k else -np.expm1(-elapsed/5))
            u=(low+(1-drop-low)*v)*4096-MIDDLE
            u+=e.kink*np.sin(2*np.pi*v*3.2)+e.spur*np.cos(2*np.pi*1200*UT+pulse)
            yield k,u


def converter(d,voltage,T,channel,noise):
    # Only the ADC is observed during this isolated ramp. Shunt and front
    # end gain, drift and offset belong to the subsequent high current test.
    if isinstance(d,sar.Digitizer):
        edges=sar.ladder(d.weights(T)[channel])
        return np.clip(np.searchsorted(edges,voltage+noise,side='right'),0,4095)
    y=np.zeros_like(voltage)
    if d.challenge:
        y=np.interp(voltage,np.arange(-2304,2305,16),d.shape[channel])
    else:
        for phase,freq,mag in d.shape:
            y+=mag*np.sin(voltage*freq[channel]+phase[channel])
    code=voltage+y+d.thermal_curve[channel]*(T-25)*np.sin(voltage/13)+noise
    return np.clip(np.floor(code+MIDDLE),0,4095).astype(int)


def recording(d,lot,index,temperature,e=Errors(),cycles=8):
    # Channel-specific effects can break the transfer from a test pin.
    phase=rng(lot,index,'electronics',3349).uniform(0,np.pi*2,3)
    hist=np.zeros((3,2,CODE_COUNT),dtype=np.int64)
    noise=rng(lot,index,'noise',101000+int(temperature))
    for side,u in source(lot,index,e,cycles):
        for k in range(3):
            n=noise.normal(0,e.scatter,len(u))
            x=u+e.offset+e.distinct*np.cos(phase[k]+u/29.)
            word=converter(d,x,temperature,k,n)
            hist[k,side]+=np.bincount(word,minlength=4096)
    return hist


def histogram(data):
    readings=np.asarray(data)
    check(readings.ndim==2 and readings.shape[1]==3 and readings.min()>=-2048 and
          readings.max()<=2047 and (readings==np.floor(readings)).all(),'raw current')
    return np.stack([np.bincount(x.astype(int)+2048,minlength=4096) for x in readings.T])


def sample(d,T,I,gen,n):
    if isinstance(d,sar.Digitizer):
        return d.raw([I],T,gen,n)[:,0,:]
    level=d.analog(np.array([I]),T)
    return np.clip(np.rint(level+gen.normal(0,d.short,(n,3))),-2048,2047)


def quiet(d,T,gen,n=16384,lie=0.):
    values=sample(d,T,[lie,-lie/2,-lie/2],gen,n)
    identify.zero(values,d.code,still=True,supported=True,inhibited=True,witness=True)
    return histogram(values)


def scale_data(d,lot,index,T,*,test_counts=122.88,gain_error=0.,offset_A=0.,
               n=16384,change=0.,wrong=False,run=0):
    # Observed reference and raw histograms for four isolated, static jobs.
    # Nominal currents are 0.6 and 6 A. No commanded magnitude in the fit.
    g=rng(lot,index,'calibration',10000+int(T)+run*100)
    currents=np.array([[-1.,1.]]*2)*test_counts*d.code*g.uniform(.96,1.04,(2,2))
    reference=currents*(1.+gain_error)+offset_A
    records=[]
    for k,direction in enumerate([[1,-1,0],[1,0,-1]]):
        sets=[]
        for j in [0,1]:
            x=np.array(direction)*currents[k,j]*(1.+g.uniform(-change,change))
            if wrong:x=x[[1,0,2]]
            sets.append(histogram(sample(d,T,x,g,n)))
        records.append(sets)
    return np.array(records),reference

# Four ordinary divider paths in a removable calibration fixture.
# The simulated source feeds spare measurement inputs only.
RESISTORS=np.array([33.,18.,12.,8.2])*1000
MASK=np.array([[int(x) for x in f'{k:04b}'[::-1]] for k in range(1,15)])


@dataclass(frozen=True)
class Bank:
    scale:float=1.
    tolerance:float=.01
    on_ohm:float=3.7
    channel_ohm:float=.13
    rail_ohm:float=1.9
    fraction:float=0.
    leakage_nA:float=.35
    common:float=.05
    offset:float=.1


def voltages(lot,index,e=Bank()):
    g=rng(lot,index,'assembly',300)
    components=e.scale*RESISTORS*(1.+e.tolerance*g.uniform(-1.,1.,4))
    driver=e.on_ohm+.5*e.channel_ohm*g.uniform(-1.,1.,(2,4))
    driver+=np.array([[-.5],[.5]])*e.rail_ohm
    # The fractional error variant is an adversarial switch imperfection.
    branches=MASK/(components/(1+e.fraction)+driver[1])
    total=branches+(1-MASK)/(components+driver[0])
    leakage=g.uniform(-e.leakage_nA,e.leakage_nA,(14,4)).sum(axis=1)*1.e-9
    result=(branches.sum(axis=1)+leakage/3.3)/total.sum(axis=1)
    return result*4096-MIDDLE+e.offset+e.common*np.sin((result+.14)*np.pi*2)


def taps(d,lot,index,T,bank=Bank(),e=Errors(),n=8192):
    signals=voltages(lot,index,bank)
    phase=rng(lot,index,'electronics',3349).uniform(0,np.pi*2,3)
    g=rng(lot,index,'noise',115000+int(T))
    records=[]
    for x in signals:
        data=[]
        for i in range(3):
            z=x+e.offset+e.distinct*np.cos(phase[i]+x/29.)
            data.append(converter(d,np.full(n,z),T,i,g.normal(0,e.scatter,n))-2048)
        records.append(histogram(np.stack(data).T))
    return np.array(records)


def neutral():
    return [density.Ladder(np.zeros(4096),0.,0.,0.,0)]*3


def expected(d,T,amps):
    """Small-support independent probability calculation for table assessment.

    For the smooth/jagged fixtures additive noise follows the transfer.
    For bit weights the tails hit the actual decision boundaries.
    """
    from scipy.special import ndtr
    check(d.short<3.,'extend the support for a noisier converter')
    if isinstance(d,sar.Digitizer):
        g,b=d.spec(T)
        center=amps/d.code*g+b
        exact=np.stack([sar.ladder(w) for w in d.weights(T)])
    else:
        center=d.analog(amps,T)
        exact=None
    ids=np.floor(center+2048.).astype(int)[...,None]+np.arange(-32,33)
    check(ids.min()>=3 and ids.max()<=4093,'clip region')
    edge=ids[:,:,1:]-1
    thresholds=(edge-2047.5 if exact is None else
                exact[np.arange(3)[:,None],edge])
    mass=np.diff(ndtr((thresholds-center[...,None])/d.short),axis=-1,
                 prepend=0.,append=1.)
    return ids,mass


def transfer(ids,mass,table,code):
    k=np.arange(3)[:,None]
    corrected=table[k,ids]
    check(corrected.min()>-32768,'unsupported')
    value=(ids-2048.+corrected/32.)*code
    return (value*mass).sum(axis=-1)


def diagnostic(hardware,T,job,levels=None):
    levels=np.asarray(levels if levels is not None else (
        [0.,.005,.05,.5,1.,2.5,5.] if job=='P' else [0.,.05,.60,6.,10.,30.,60.]))
    vector=relative.vectors(np.arange(180)*np.pi/90.)
    amps=(levels[:,None,None]*vector).reshape(-1,3)
    return levels,vector,*expected(hardware,T,amps)


def evaluate(diag,lut,scale,job):
    levels,vector,ids,mass=diag
    a=transfer(ids,mass,lut,scale).reshape(len(levels),len(vector),3)
    q=(2/3)*np.sum(vector*a,axis=2)
    error=q-levels[:,None]
    harmonics=np.fft.rfft(error,axis=1)/error.shape[1]
    band=np.sqrt(2.)*np.linalg.norm(harmonics[:,1:6],axis=1)
    maximum=np.max(abs(error),axis=1)
    spec=relative.TARGETS[job]
    over=np.maximum(maximum/(spec['absolute_A']+.005*levels),
                    band/spec['band_noise_A'])
    return over,maximum,band
