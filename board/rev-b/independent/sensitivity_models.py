"""First-board risk questions for SALib. No hardware limits are assigned here."""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator

# SI except where explicitly stated. Independent uniform screens, not data fits.
CHARGING={
    'zener_pF':(24.,130.),'clamp_pF':(2.,10.),'layout_pF':(2.,12.),
    'diode_pF':(.3,5.),'external_pF':(20.9,23.1),'current_mA':(.43,.57),
    'leakage_mA':(-.10,.10),'threshold_V':(8.5,9.8),'series_ohm':(990.,1010.)}
FITTED=dict(CHARGING,diode_pF=(.3,1.5),external_pF=(313.5,346.5),
            pull_ohm=(3861.,3939.),drive_V=(13.,16.1),reset_ohm=(250.,600.))
MOTOR={
    'inductance_uH':(12.8,19.2),'resistance_mohm':(29.25,48.75),
    'bus_V':(36.,50.4),'sense_gain':(.98,1.02)}
THERMAL={
    'contact_W_m2K':(750.,3000.),'cooling_K_W':(.5,1.5),
    'ambient_C':(25.,45.),'conduction':(.75,1.25),
    'edges':(.6,1.4),'board':(.8,1.2),'bias':(.8,1.2)}


def detect(x,remote=True):
    """Constant drain voltage. Solve the two-capacitor current step in ns."""
    zener,clamp,layout,diode,external,charge,extra,threshold,series=x.T
    c1=layout+external
    c2=diode
    if remote:
        c2=c2+clamp+zener
    else:
        c1=c1+clamp+zener
    if np.any(charge+extra<=0.) or np.any(np.minimum(c1,c2)<=0.):
        raise ValueError('No finite positive charge time')
    c=c1+c2
    flat=threshold*c/(charge+extra)
    offset=series*.001*c2**2/c
    tau=series*.001*c1*c2/c
    # Solve t + offset*(1-exp(-t/tau)) = flat by monotone bracketing.
    a=np.maximum(0.,flat-offset)
    b=flat
    for _ in range(28):
        t=.5*(a+b)
        under=t-offset*np.expm1(-t/tau)<flat
        a=np.where(under,t,a)
        b=np.where(under,b,t)
    return (200.+.5*(a+b))*.001


def assisted(x):
    """Time to a sustained high drain trip with a step at the gate driver's OUTH.

    Solve the two real poles explicitly. OUTH begins charging the remote
    capacitance during the 200 ns leading blank, while the reset sink is on.
    """
    z,clamp,layout,diode,blank,charge,extra,target,series,pull,drive,reset=x.T
    c=layout+blank
    d=z+clamp+diode
    if np.any(np.minimum.reduce([c,d,charge+extra,series,pull,drive,reset])<=0.):
        raise ValueError('Nonpositive detector condition')
    g=1.e3/series
    h=1.e3/pull

    def response(sink,amp,pin,anode):
        a,b=(g+sink)/c,-g/c
        f,j=-g/d,(g+h)/d
        diff=np.hypot(a-j,2.*np.sqrt(b*f))
        slow=(a+j-diff)*.5
        fast=slow+diff
        determinant=(g+sink)*(g+h)-g*g
        p=((g+h)*amp+g*h*drive)/determinant
        q=(g*amp+(g+sink)*h*drive)/determinant
        u,v=pin-p,anode-q
        k=((a-slow)*u+b*v)/diff
        l=(f*u+(j-slow)*v)/diff

        def elapsed(t):
            xslow=np.exp(-slow*t)
            xfast=np.exp(-fast*t)
            return p+(u-k)*xslow+k*xfast,q+(v-l)*xslow+l*xfast
        return elapsed

    start=response(1.e3/reset,0.,0.,0.)(200.)
    active=response(0.,charge+extra,*start)
    left,right=np.zeros_like(target),np.full_like(target,10000.)
    if np.any(start[0]>=target) or np.any(active(right)[0]<target):
        raise ValueError('No bracket for detector threshold')
    for _ in range(38):
        mid=.5*(left+right)
        before=active(mid)[0]<target
        left=np.where(before,mid,left)
        right=np.where(before,right,mid)
    return (.5*(left+right)+200.)*.001


def loop(x,config,delay):
    """One-axis small-signal command. Calculate crossover without searching in Hz."""
    inductance,resistance,bus,gain=x.T
    resistance=resistance*.001
    if np.any(inductance<=0.) or np.any(resistance<=0.) or delay<1:
        raise ValueError('Invalid motor screen')
    a=np.exp(-resistance/(config['hz']*inductance*1.e-6))
    b=(1.-a)/resistance
    v=bus*config['scale']/(900*config['span'])
    p=v*config['kp']/4096.
    i=v*config['ki']/32768.
    # |z-1|²=y. Unity loop gain gives a quadratic with one positive root.
    factor=(b*gain)**2
    g=(1.-a)**2-factor*p*(p+i)
    y=(np.hypot(g,2*i*np.sqrt(a*factor))-g)/(2.*a)
    if np.any((y<=0.)|(y>4.)):
        raise ValueError('No in-band crossover')
    w=np.arccos(1-y/2.)
    z=np.exp(1j*w)
    pi=p+i/(1-1/z)
    gain_complex=pi*b*gain/(z-a)/z**delay
    if np.max(abs(abs(gain_complex)-1))>1.e-9:
        raise ValueError('Unity gain equation')
    phase=180.+np.degrees(np.angle(pi)-np.angle(z-a)-delay*w)
    frequency=w*config['hz']/(2*math.pi)
    # Track the real current, not just the sensed current. Include 500 samples.
    amps=np.zeros(len(x))
    integral=np.zeros_like(amps)
    peak=np.zeros_like(amps)
    queue=[np.zeros_like(amps) for _ in range(delay)]
    for j in range(500):
        error=1.-gain*amps
        integral+=i*error
        queue.append(p*error+integral)
        amps=a*amps+b*queue.pop(0)
        if j==delay and np.max(abs(amps-b*(p+i)))>1.e-12:
            raise ValueError('Linear response initial step')
        peak=np.maximum(peak,amps)
    return dict(crossover_Hz=frequency,margin_deg=phase,overshoot_pct=100*(peak-1.),residual=abs(amps-1.))


def projected(x,table):
    """Steady pad and sensor temperatures for the same filled-board model."""
    conductance,cool,ambient,*scales=x.T
    if np.min(cool)<=0. or np.min(conductance)<=0. or np.min(scales)<0.:
        raise ValueError('Passive thermal network inputs')
    mats=np.array(table['curves'])
    f=PchipInterpolator(np.log(table['contact']),mats,extrapolate=False)
    values=f(np.log(conductance))
    if not np.isfinite(values).all():
        raise ValueError('No contact extrapolation')
    weights=np.stack(scales,axis=1)
    out={}
    for j,probe in enumerate(table['probes']):
        row=values[:,j,:]
        to_body=np.sum(row[:,4:8]*weights,axis=1)/(row[:,8]+1./cool)
        out[probe]=ambient+np.sum(row[:,:4]*weights,axis=1)+row[:,9]*to_body
    return out


def columns(samples,model,table):
    if model=='ishigami':
        from SALib.test_functions import Ishigami
        return dict(control=Ishigami.evaluate(samples))
    if model=='detector':
        return dict(local_us=detect(samples,False),remote_us=detect(samples))
    if model=='assisted':
        return dict(fitted_us=assisted(samples))
    if model=='motor':
        return {f'{k}_{n}clock':arr for n in (1,2)
               for k,arr in loop(samples,table['motor'],n).items() if k in ('margin_deg','overshoot_pct')}
    if model in ('frame','sink'):
        p=projected(samples,table['thermal'])
        a,b=table['thermal']['probes']
        return dict(switch_pad_C=p[a],sensor_lag_C=p[a]-p[b])
    raise ValueError('Unknown sensitivity model')


def models():
    return dict(ishigami={n:(-math.pi,math.pi) for n in 'xyz'},detector=CHARGING,
                motor=MOTOR,sink=THERMAL,frame=dict(THERMAL,cooling_K_W=(1.5,2.5)),assisted=FITTED)


def assess(small,full,confidence):
    a,b,c=map(np.asarray,(small,full,confidence))
    if (not a.size or a.shape!=b.shape or b.shape!=c.shape
            or not all(np.all(np.isfinite(j)) for j in (a,b,c)) or np.any(c<0)):
        raise ValueError('Missing or invalid sensitivity estimate')
    return float(np.max(abs(b-a))),float(c.max())


def run(table,n=8192):
    """Seeded, nested Saltelli designs. Use the same runs for related outputs."""
    from SALib.sample import sobol as sample
    from SALib.analyze import sobol as analyze
    if n<256 or n&(n-1):
        raise ValueError('Need a power of two')
    out={}
    for j,(model,ranges) in enumerate(models().items()):
        seed=20261213+j
        names=list(ranges)
        design=dict(num_vars=len(names),names=names,bounds=list(ranges.values()))
        x=sample.sample(design,n,calc_second_order=False,seed=seed)
        print(model,'base',n,'evaluations',len(x),flush=True)
        if x.shape!=(n*(len(names)+2),len(names)):
            raise ValueError('Saltelli design size')
        for key,y in columns(x,model,table).items():
            if not np.all(np.isfinite(y)) or len(y)!=len(x) or np.ptp(y)==0.:
                raise ValueError('Empty, constant or nonfinite study')
            def indices(data,num):
                r=analyze.analyze(design,data,calc_second_order=False,seed=seed,
                                  num_resamples=num,parallel=False)
                return np.stack([r['S1'],r['ST']]),np.stack([r['S1_conf'],r['ST_conf']])
            small,_=indices(y[:len(y)//4],16)
            full,conf=indices(y,100)
            change,half=assess(small,full,conf)
            # The first matrix in each block has no repeated columns.
            levels=np.percentile(y[::len(names)+2],[5.,50.,95.])
            leader=int(np.argmax(full[1]))
            out[model+'_'+key]=dict(seed=seed,problem=design,N=n,evaluations=len(y),
                leader=names[leader],peak_total=float(full[1,leader]),small=small.tolist(),full=full.tolist(),
                half95=conf.tolist(),quantiles=levels.tolist(),change=change,half=half)
            print(' ',key,names[leader],round(full[1,leader],4),'max Δ',round(change,4),
                  'half interval',round(half,4),flush=True)
    return out


if __name__=='__main__':
    import sys,json
    from pathlib import Path
    sys.path.insert(0,'/tool/src')
    table=json.loads(Path('/work/models.json').read_text())
    Path('/work/sobol.json').write_text(json.dumps(run(table),allow_nan=False,indent=2)+'\n')
