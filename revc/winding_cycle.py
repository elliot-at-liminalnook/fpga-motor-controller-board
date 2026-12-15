"""Resolve rotating current inside ideal centered pulses at multiple switching rates.

A periodic angular solution sums all previous voltage pulses in the winding.
No controller, measurement circuit, dead time or switch voltage drop dynamics
are executed here. Keep the actual closed-loop and overload tests separate.
"""
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
import argparse
import math
import numpy as np
from . import installed_support as ins,bus_pulses as bp,actuator as ac
from .held import HERE,EVIDENCE,canonical,digest,data_hash,need
from .baseline import rounded,tab,save

PHASES=np.exp(-1j*math.tau*np.arange(3)/3)


@dataclass(frozen=True)
class Point:
    axis:ac.Axis
    v:float
    hz:int
    amps:float
    speed:float
    factor:float=1.

    def __post_init__(self):
        need(self.v>0 and 0<self.hz and self.amps>=0 and .5<=self.factor<=1.5,
             'Motor coordinates')

    @property
    def inductance(self):return self.axis.L*self.factor

    @property
    def a(self):return self.axis.Rs/(self.inductance*self.hz)

    @property
    def step(self):return self.axis.poles*self.speed*self.axis.G/self.hz

    @property
    def emf(self):return 2./3.*self.axis.K*self.speed*self.axis.G

    @property
    def z(self):return self.axis.Rs+1j*self.hz*self.step*self.inductance

    @property
    def request(self):return self.amps*self.z+self.emf

    @property
    def margin(self):
        return self.v*self.axis.util-math.sqrt(3.)*abs(self.request)

    def centered(self,rotation):
        """rotation is the angular phasor at the PWM midpoint."""
        v=np.real(rotation[:,None]*PHASES*self.request)
        need(self.margin>=0.,'Needs voltage limiting')
        return .5+(v-.5*(v.max(axis=1)+v.min(axis=1))[:,None])/self.v

    def source(self,width):
        """One-period current contribution from centered rectangular voltages."""
        q=(self.v/self.axis.Rs)*2.*math.exp(-.5*self.a)*np.sinh(.5*self.a*width)
        return q-q.mean(axis=1)[:,None]


def winding(p,n):
    """Solve Y(theta+delta)=exp(-a)*Y(theta)+B(theta) for each harmonic.

    The three-wire winding responds only to leg voltages minus their mean.
    Y adds the known sinusoidal back-voltage response back to the current.
    An odd grid avoids a self-conjugate Nyquist bin on a fractional shift.
    """
    need(n>=15 and n%2 and n%3==0,'Angular grid')
    mid=np.exp((1j*math.tau/n)*np.arange(n))
    width=p.centered(mid)
    contribution=p.source(width)
    denominator=np.exp(1j*p.step*np.fft.fftfreq(n,1./n))-math.exp(-p.a)
    y=np.fft.ifft(np.fft.fft(contribution,axis=0)/denominator[:,None],axis=0)
    need(np.max(abs(y.imag))<1.e-8 and np.max(abs(y.real.sum(axis=1)))<1.e-8,
         'Angular inversion')
    return mid[:,None]*PHASES,width,y.real


def history(p,angles):
    """Direct time-domain summation at arbitrary angles, independent of FFT."""
    n=math.ceil(36./p.a)
    k=np.arange(1,n+1)
    weights=np.exp(-p.a*(k-1))
    mid=np.exp(1j*(np.array(angles)[:,None]-p.step*k))
    width=p.centered(mid.ravel())
    b=p.source(width).reshape(len(angles),n,3)
    return (b*weights[None,:,None]).sum(axis=1)


@lru_cache(maxsize=8)
def gauss(order):
    x,w=np.polynomial.legendre.leggauss(order)
    return (1.+x)/2.,w/2.


def evaluate(p,n=363,order=4):
    rotation,width,start=winding(p,n)
    indices=np.argsort(-width,axis=1)
    phase=np.take_along_axis(rotation,indices,axis=1)
    y=np.take_along_axis(start,indices,axis=1)
    initial=y
    high,mid,low=np.take_along_axis(width,indices,axis=1).T
    end=.5*(1.-high)
    l=.5*(high-mid)
    r=.5*(mid-low)
    durations=(end,l,r,low,r,l,end)
    moment=np.zeros(n)
    back=p.emf/p.z
    bus,iq,id_,i2,qd2,d2,ripple=np.zeros((7,n))
    sample=[]
    detected=bound=0.
    min_iq,max_iq=math.inf,-math.inf
    interior,wt=gauss(order)
    for k,(switch,dt) in enumerate(zip(bp.UP,durations,strict=True)):
        # Exact RL propagation of the switched voltage between edges.
        # Subtract the sinusoidal response of the rotating back voltage.
        target=(switch-switch.mean())*(p.v/p.axis.Rs)
        modes=y-target
        points=dt[:,None]*interior
        leg=target+modes[:,None,:]*np.exp(-p.a*points)[:,:,None]
        angle=phase[:,None,:]*np.exp(1j*p.step*(moment[:,None]+points-.5))[:,:,None]
        current=leg-np.real(angle*back)
        q=(2./3.)*np.sum(current*angle.real,axis=2)
        d=(2./3.)*np.sum(current*angle.imag,axis=2)
        iq+=dt*(q@wt)
        id_+=dt*(d@wt)
        qd2+=dt*((q*q)@wt)
        d2+=dt*((d*d)@wt)
        i2+=dt*(np.sum(current**2,axis=2)@wt)
        ripple+=dt*(np.sum((current-p.amps*angle.real)**2,axis=2)@wt)
        bus+=dt*((current@switch)@wt)

        # Peak at an endpoint if the exponential derivative dominates
        # the sinusoidal derivative and cannot change sign. Else bound
        # departure from linear interpolation by max|i''| * dt^2 / 8.
        angle0=phase*np.exp(1j*p.step*(moment-.5))[:,None]
        edge=y-np.real(back*angle0)
        moment+=dt
        decay=np.exp(-p.a*dt)[:,None]
        y=target+modes*decay
        edge2=y-np.real(back*phase*np.exp(1j*p.step*(moment-.5))[:,None])
        peak=np.maximum(abs(edge),abs(edge2))
        diff=(p.a**2*abs(modes)+p.step**2*abs(back))*dt[:,None]**2/8.
        delta=np.where(p.a*abs(modes)*decay>=abs(p.step*back),0.,diff)
        detected=max(detected,float(peak.max()),float(abs(current).max()))
        bound=max(bound,float(np.max(peak+delta)))
        min_iq=min(min_iq,float(q.min()))
        max_iq=max(max_iq,float(q.max()))
        if k==0:
            sample.append((edge*angle0.real).sum(axis=1)*2./3.)
        if k==3:
            center=target+modes*np.exp(-p.a*dt*.5)[:,None]-np.real(phase*back)
            sample.append((center*phase.real).sum(axis=1)*2./3.)
    expected=initial*math.exp(-p.a)+np.take_along_axis(p.source(width),indices,axis=1)
    need(np.max(abs(moment-1))<1.e-12 and np.max(abs(y-expected))<1.e-8 and
         np.max(abs(i2-1.5*(qd2+d2)))<1.e-7 and bound+1.e-8>=detected,'Phase identity')
    power=p.v*bus.mean()
    balance=power-p.axis.Rs*i2.mean()-1.5*p.emf*iq.mean()
    need(abs(balance)<2.e-5,'Rotating work balance '+str(balance))
    q0,q1=sample
    return dict(phase_A=detected,phase_upper_A=bound,iq_A=float(iq.mean()),
        id_A=float(id_.mean()),iq_span_sampled_A=max_iq-min_iq,
        iqripple_A=math.sqrt(max(0.,float(qd2.mean()-iq.mean()**2))),
        q_error_mA=float((iq.mean()-p.amps)*1000),
        trough_error_mA=float(1000*(q0.mean()-iq.mean())),
        center_error_mA=float(1000*(q1.mean()-iq.mean())),
        pair_error_mA=float(1000*(.5*(q0.mean()+q1.mean())-iq.mean())),
        copper_W=float(p.axis.R*i2.mean()),
        extra_over_target_W=float(p.axis.R*(i2.mean()-1.5*p.amps**2)),
        ripple_winding_W=float(p.axis.R*ripple.mean()),
        ideal_hub_W=float(power),balance_W=float(balance))


def loaded(kind,gear,name,cells):
    """Retain exact lead, converter series resistance and modulation allowance."""
    s=ins.Installation(name,24,ins.rail.LIMITS[str(cells)],gear if kind=='H' else 12,extra='both')
    w=ins.ip.sized(s,ins.dist.REFERENCE)
    rows=ins.ip.loads(s,w.phases,'peak',ins.dist.REFERENCE,w.setting)
    return next(m for m in rows if m.k==kind)


def row(p,label,tag):
    mesh=3645 if p.axis.job=='H' and tag=='peak' else 729
    base=dict(job=p.axis.job,gear=int(p.axis.G),layout=label,test=tag,Hz=p.hz,angles=mesh,
              bus_V=p.v,speed_rad_s=p.speed,command_A=p.amps,phase_R_mohm=p.axis.Rs*1000.,
              L_uH=1.e6*p.inductance,modulation=p.axis.util,room_V=p.margin)
    if p.margin<0.:
        return rounded(dict(**base,status='voltage'))
    res=evaluate(p,mesh)
    return rounded(dict(**base,status='calculated',**res))


def installed():
    for k,g in bp.PROFILES:
        for name in ('region','buy'):
            unit=loaded(k,g,name,9)
            n=unit.motor
            rate=unit.hz
            for v in (26.1*.95,37.8):
                for level,i in [('zero',0.),('fine',ac.TARGETS[k]),
                        ('working',unit.i*n.base['continuous']/n.base['peak']),('peak',unit.i)]:
                    for speed in (0.,unit.speed,-unit.speed):
                        for l in ((1.,.55) if k=='H' else (1.,)):
                            yield row(Point(n,v,rate,i,speed,l),name,level)


def controlled():
    # The matched comparison changes rate alone. Use the same physical
    # series resistance and modulation bound even if a product differs.
    for gear,volts,speed in product((8,12),(26.1*.95,37.8,42.),(12.,24.)):
        axis=ac.Axis('H',series=.005,util=.84,reduction=gear/8.)
        for f in (15000,20000,24000,30000,40000,60000):
            for factor in (1.,.55):
                for level,x in [('zero',0.),('peak',60.*8/gear)]:
                    yield row(Point(axis,volts,f,x,speed,factor),'common',level)


def check():
    for gear in (8,12):
        for hz in (15000,60000):
            for speed in (0.,12.,-12.,24.):
                for factor in (1.,.55):
                    a=ac.Axis('H',series=.005,reduction=gear/8.,util=.84)
                    p=Point(a,37.8,hz,60.*8/gear,speed,factor)
                    if p.margin<0.:continue
                    coarse=evaluate(p,729)
                    m=3645
                    x=evaluate(p,m)
                    y=evaluate(p,10935,6)
                    _,_,initial=winding(p,m)
                    select=np.arange(0,m,83)
                    b=history(p,math.tau*select/m)
                    err=float(abs(initial[select]-b).max())
                    phase=y['phase_A']-x['phase_A']
                    work=y['copper_W']-x['copper_W']
                    sensor=y['pair_error_mA']-x['pair_error_mA']
                    need(err<.005 and abs(phase)<.01 and abs(work)<.002 and abs(sensor)<.05,
                         'Rotating resolution '+str((p,err,phase,work,sensor)))
                    yield rounded(dict(gear=gear,Hz=hz,speed_rad_s=speed,L_ratio=factor,
                         history_error_A=err,coarse_correction_A=x['phase_A']-coarse['phase_A'],
                         peak_change_A=phase,copper_change_W=work,
                         sample_change_mA=sensor,energy_error_W=y['balance_W']))


def verify(record=False):
    src=['winding_cycle.py','bus_pulses.py','actuator.py','installed_support.py',
         'installed_power.py','harness.py','rail_choice.py','drive_heat.py']
    doc=dict(inputs=ins.inputs(),tables={})
    for n in src:
        doc['inputs']['revc/'+n]=digest(HERE/n)
    for name,items in [('motors',installed()),('matched',controlled()),('mesh',check())]:
        rows=list(items)
        body=tab(rows)
        save(EVIDENCE/('winding-'+name+'.csv'),body,record)
        doc['tables'][name]=data_hash(body.encode())
        print(name,len(rows),'outside voltage',sum(m.get('status')=='voltage' for m in rows))
    save(EVIDENCE/'winding-cycle.json',canonical(doc),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
