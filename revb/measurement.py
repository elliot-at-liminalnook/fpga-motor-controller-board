"""Synthetic readout and closed-loop test fixtures. No hardware I/O."""
from math import exp, log, pi, sin
import cmath
import numpy as np
from cases import P,H,check

def encode(current,step,bits):
    # Preserve clipping as a separate flag, including after rounding at +FS.
    codes=np.rint(np.asarray(current)/step)
    bound=1<<(bits-1)
    invalid=(~np.isfinite(codes))|(codes < -bound)|(codes >= bound)
    return np.clip(np.where(np.isfinite(codes),codes,0),-bound,bound-1)*step,invalid

def adc(p,bits,gain=None,front=50,snr=92,inl=2):
    rng=np.random.default_rng(427+bits)
    scale=p['shunt']*(gain if gain is not None else (75 if bits==16 else 30))
    step=(6.6 if bits==16 else 3.3)/2**bits/scale
    offset_uV,drift_nV,density={50:(10,100,39),20:(15,150,49)}[front]
    offset=offset_uV*1e-6/p['shunt']
    drift=drift_nV*1e-9/p['shunt']+((1e-6 if bits==16 else 3.3*1.75e-6)/scale)
    noise=np.hypot(density*1e-9*100/p['shunt'],step*2**bits/(2*np.sqrt(2))*10**(-(snr if bits==16 else 74.9)/20))
    target=.002 if p==P else .020
    t=np.arange(2000)/20000
    # Synthetic residual nonlinearity and an aliased component from switching pickup.
    def sample(i,temp,sw,angle):
        raw=i*(1+.00005*(temp-25))+offset+drift*(temp-25)
        raw=raw+inl*step*np.sin(2*pi*raw/(173*step))
        raw=raw+rng.normal(0,noise,np.shape(raw+t))+sw*target*(.55*np.cos(angle)+.25*np.sin(2*pi*70*t))
        converted,clipped=encode(raw,step,bits)
        check(not np.any(clipped),'clipped precision test, no valid measurement')
        return converted
    zero=np.mean(sample(0,25,0,0))
    worst=worst_noise=ripple=uncal=worst_ratio=0.
    failures=total=pair_fail=0
    min_signs=30
    for temp in (0,25,60):
        for sw in (0,1):
            for a in np.arange(12)*pi/6:
                levels=np.array([0,-.01,.01,-.1,.1,-.5,.5,-1,1])[:,None]*p['span']
                y=sample(levels,temp,sw,a)-zero
                # Assume known linear drift and gain fit, with 2 K temperature error.
                trimmed=(y-drift*(temp-23))/(1+.00005*(temp-23))
                bias=np.abs(np.mean(trimmed,axis=1)-levels[:,0])
                residual=trimmed-trimmed.mean(axis=1,keepdims=True)
                band=np.abs(np.fft.rfft(residual,axis=1)[:,1:11])/2000
                low=np.sqrt(2*np.sum(band**2,axis=1))
                ratio=bias/(target+.005*abs(levels[:,0]))
                worst_ratio=max(worst_ratio,float(max(ratio)))
                worst=max(worst,float(bias[0]))
                worst_noise=max(worst_noise,float(max(low)))
                uncal=max(uncal,float(abs(y[0].mean())))
                ripple=max(ripple,float(np.std(residual,axis=1).max()))
                failures+=int(np.sum((ratio>1)|(low>target/2)))
                total+=len(bias)
                for direction in (-1,1):
                    req=direction*2.5*target
                    order=rng.permutation(np.repeat([1,-1],15))[:,None]
                    before=sample(req*(1-order)/2,temp,sw,a)
                    after=sample(req*(1+order)/2,temp,sw,a)
                    delta=np.mean((after-before)*order,axis=1)/req
                    signs=int(np.sum(delta>0))
                    min_signs=min(signs,min_signs)
                    pair_fail+=int(signs<29 or abs(delta.mean()-1)>.2 or delta.mean()<=2.046*delta.std(ddof=1)/np.sqrt(30))
    check(total==648 and abs(step*(2**bits)*scale-(6.6 if bits==16 else 3.3))<1e-10,'ADC')
    return dict(cases=total,failures=failures,zero_one_trim_A=uncal,zero_compensated_A=worst,
                worst_bias_ratio=worst_ratio,max_100Hz_rms_A=worst_noise,full_rms_A=ripple,
                pair_conditions=144,pair_fail=pair_fail,min_correct_of_30=min_signs)

def loop(p,delay,fc=1000):
    fs=20000
    a=exp(-p['R']/p['L']/fs)
    b=(1-a)/p['R']
    k=2*sin(pi*fc/fs)
    gain=k/b
    z=cmath.exp(2j*pi*fc/fs)
    ol=gain*(1-a/z)/(1-1/z)*b/(z-a)*z**(-delay)
    pm=180+cmath.phase(ol)*180/pi
    check(abs(abs(ol)-1)<1e-10 and abs(pm-(90-(delay+.5)*360*fc/fs))<1e-8,'crossover')
    def simulate(req):
        q=[0]*delay
        y=u=prev=0
        out=[]
        for value in req:
            err=value-y
            u=max(-p['bus']/2,min(p['bus']/2,u+gain*(err-a*prev)))
            prev=err
            q.append(u)
            y=a*y+b*q.pop(0)
            out.append(y)
        return np.array(out)
    trace=simulate(np.ones(300))
    check(abs(trace[delay]-k)<1e-9 and abs(trace[-1]-1)<1e-6,'step')
    f=np.arange(100,8001,100)
    mag=[]
    for freq in f:
        ref=np.sin(2*pi*freq*np.arange(600)/fs)
        mag.append(float(np.std(simulate(ref)[200:])*2**.5))
    bw=next(int(x) for x,m in zip(f,mag) if m<.70711)-100
    over=float(max(trace)-1)
    return dict(crossover=fc,phase_deg=pm,bw_lower_Hz=bw,overshoot=over,
                settled_us=int(1+np.where(abs(trace-1)>.02)[0][-1])*50,
                pass_model=pm>=45 and over<=.15 and bw>=1000 and delay<=1)

def identify(p,authorization=True,limit=.01):
    if not authorization:return None
    i=energy=0
    points=[]
    for j in range(80):
        u=(1 if j<40 else -1)*p['continuous']*p['R']*.25
        a=exp(-p['R']/p['L']/20000)
        nxt=a*i+(1-a)*u/p['R']
        energy+=abs(u)*max(abs(i),abs(nxt))/20000
        if abs(nxt)>p['continuous']*.3 or energy>limit:return None
        points.append((i,u,nxt))
        i=nxt
    arr=np.array(points)
    (a,b),*_=np.linalg.lstsq(arr[:60,:2],arr[:60,2],rcond=None)
    r=(1-a)/b
    l=-r/log(a)/20000
    check(max(abs(arr[60:,:2]@[a,b]-arr[60:,2]))<1e-10,'held out samples')
    check(abs(r/p['R']-1)<1e-9 and abs(l/p['L']-1)<1e-9,'RL')
    return dict(R=r,L=l,energy_bound_J=energy)

def run():
    check(identify(P,False)==identify(H,True,1e-12)==None,'ID abort')
    return {label:dict(id=identify(p),adc={str(n):adc(p,n) for n in (14,16)},
                       delays=[loop(p,n) for n in range(3)]) for label,p in [('P',P),('H',H)]}

if __name__=='__main__':print(run())
