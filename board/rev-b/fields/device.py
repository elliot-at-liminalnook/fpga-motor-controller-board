"""Independent IPT067N20NM6 engineering proxy. No vendor netlist.

References to figures and tables use Infineon revision 2.1, 2023-10-10.
Voltage, ampere, degree Celsius, nanosecond, nanocoulomb, nanofarad.
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import numpy as np
from scipy.optimize import brentq


# Fig. 11 and tables 5–6. A floor, slow and fast exponential, and
# a descending straight line below the knee. Freeze C for negative V.
GD=(.018291,.303042,29.94838,.228199,.93623,0.,0.)
DS=(.583990,1.904685,30.38279,.497471,.97333,.01601332,112.88126)
CGS=5.571
TEMP=np.arange(-50.,176.,25.)
# Figs. 9 and 10, VGS=10V, 126A and ID=251 uA respectively.
RD_RATIO=(.62,.73,.855,1.,1.17,1.365,1.58,1.825,2.09,2.40)
THRESH=(4.05,3.94,3.83,3.70,3.56,3.39,3.20,2.97,2.68,1.90)
# VTH is the low-current threshold. The center of the transfer curve
# lies above it. These fits interpolate graph 7, including the 15 V
# limiting point in graph 5 at 25 C. Intermediate temperatures are assumed.
COLD=(4.80489,.267002,14.05571,7.37892,2.34244,1.99)
HOT=(4.10660,.484204,9.82832,7.31226,2.20185,1.99)


def capacitance(params,v):
    a,b,c,d,e,s,t=params
    x=np.maximum(v,0.)
    return a+b*np.exp(-x/c)+d*np.exp(-x/e)+s*np.maximum(t-x,0.)


def charge(params,v):
    a,b,c,d,e,s,t=params
    x=np.maximum(v,0.)
    return a*x-b*c*np.expm1(-x/c)-d*e*np.expm1(-x/e)+.5*s*(t*t-np.maximum(t-x,0.)**2)+capacitance(params,0.)*np.minimum(v,0.)


def stored(params,v):
    """Integral of v C(v) dv from zero. Output in nJ."""
    a,b,c,d,e,s,t=params
    x=np.maximum(v,0.)
    u=np.minimum(x,t)
    def piece(y,k):
        return k*k*(1.-(1.+y/k)*np.exp(-y/k))
    return a*x*x*.5+b*piece(x,c)+d*piece(x,e)+s*(.5*t*u*u-u**3/3.)+.5*capacitance(params,0.)*np.minimum(v,0.)**2


def gate_threshold(t):
    assert TEMP[0]<=t<=TEMP[-1]
    return np.interp(t,TEMP,THRESH)


def resistance_scale(t):
    assert TEMP[0]<=t<=TEMP[-1]
    return np.interp(t,TEMP,RD_RATIO)


def charge_code(p):
    a,b,c,d,e,s,t=p
    u='max(v,0)'
    base=(f'{a}*{u}+{b*c:.12g}*(1-exp(-{u}/{c}))+{d*e:.12g}*(1-exp(-{u}/{e}))'
          f'+{capacitance(p,0.):.12g}*min(v,0)')
    if s:
        base+=f'+{s/2:.12g}*({t*t:.14g}-max({t}-{u},0)*max({t}-{u},0))'
    return base


@lru_cache(None)
def lifetime(slope,target):
    """Fit the ideal single-lifetime diode charge during an imposed ramp.

    Start at 50 A. The excess-charge ODE gives zero stored carriers
    at x ns past current zero where x = tau*(1-exp(-(50/slope+x)/tau)).
    The extracted triangle has area slope*x²/2.
    """
    x=math.sqrt(2.*target/slope)
    return brentq(lambda tau:x+tau*math.expm1(-(50./slope+x)/tau),.01,500.)


@lru_cache(None)
def recovery(slope,charge_ns,duration,part=.25):
    """Fit a one-state diffusion model for a chosen recovery definition.

    The applied diode current is -slope*x at time x after the zero
    crossing. Once the sharp junction stops injecting, its peak reverse
    current falls exponentially with time constant lam. Integrate the
    initial triangle and tail and use the selected endpoint current.
    """
    assert 0.<part<1. and duration>0. and slope>0.
    factor=math.log(1./part)
    def area(x):
        return slope*x*(.5*x+(duration-x)/factor)
    x=brentq(lambda a:area(a)-charge_ns,0.,duration)
    lam=(duration-x)/factor
    tau=brentq(lambda t:(t-lam)*(-math.expm1(-(50./slope+x)/t))-x,lam,500.)
    exchange=lam*tau/(tau-lam)
    return tau,exchange,x,lam


@dataclass(frozen=True)
class Transistor:
    temp:float=25.
    shift:float=0.
    gain:float=1.
    rd:float=1.
    gd:float=1.
    ds:float=1.
    gs:float=1.
    rg:float=2.7
    transit:float=lifetime(1.,339.)
    exchange:float=0.

    @classmethod
    def case(cls,kind='diffuse',slope=1.,factor=1.,part=.25,**kw):
        q,t={.1:(63.,56.),1.:(339.,36.)}[slope]
        if kind=='diffuse':
            # Only typical duration is published. Scaling time with
            # sqrt(Q) preserves the assumed shape at the same ramp rate.
            tau,te,_,_=recovery(slope,q*factor,t*math.sqrt(factor),part)
            return cls(transit=tau,exchange=te,**kw)
        if kind=='sharp':
            return cls(transit=lifetime(slope,q*factor),**kw)
        if kind=='none':
            return cls(transit=0.,**kw)
        raise ValueError(kind)

    @property
    def threshold(self):
        return gate_threshold(self.temp)+self.shift

    @property
    def coefficients(self):
        frac=np.clip((self.temp-25.)/150.,0.,1.)
        x,s,a,k,h,j=np.array(COLD)*(1.-frac)+np.array(HOT)*frac
        # Enforce the 251 uA point for the interpolated slope. The
        # saturation correction there is below 1 ppm.
        v0=self.threshold-s*np.log(np.expm1(np.sqrt(.000251/(a*self.gain))/s))
        return v0,s,a*self.gain,k,h,j

    @property
    def ratio(self):
        return resistance_scale(self.temp)*self.rd

    def sat(self,v):
        v0,s,a,k,h,j=self.coefficients
        x=s*np.logaddexp(0.,(np.asarray(v)-v0)/s)
        return a*x*x/(1.+(x/k)**h)**(j/h)

    def current(self,vg,vd):
        x=vg-np.minimum(vd,0.)
        z=self.sat(x)
        r=self.ratio*(.00436+.00435/(1.05+np.maximum(x-self.shift-6.55,0.)))
        return z*np.tanh(vd/(.001+z*r))

    def resistance(self,vg,idrain):
        return brentq(lambda x:self.current(vg,x)-idrain,0.,30.)/idrain

    @property
    def diode(self):
        # Effective parameters at 27 C simulator temperature throughout.
        # Choose ideality and series resistance to interpolate fig 12.
        # Force 0.91 V at 126 A at 25 C (table 7). High T is a sensitivity.
        f=np.clip((self.temp-25.)/150.,0.,1.)
        vf=.91-.245*f
        v1=.64-.275*f
        n=1.28+.16*f
        vscale=n*8.617333262e-5*300.15
        rs=(vf-v1-vscale*math.log(126.))/125.
        Is=126./math.expm1((vf-rs*126.)/vscale)
        return Is,n,rs

    def diode_cards(self,k,s,d):
        branch=[f'Vdio{k} {s} body{k} 0']
        if not self.exchange:
            return branch+[f'Dbody{k} body{k} {d} db']
        # q' = i - q/tau. The state voltage is q/tau. The idealized
        # junction injects (1+tau/T) times the DC diode current, while
        # a controlled source subtracts q/T. This preserves DC behavior.
        # As reverse voltage develops, i approaches -q/T continuously.
        assert self.transit>0. and self.exchange>0.
        return branch+[f'Rseries{k} body{k} entry{k} {self.diode[-1]:.13g}',
                       f'Dbody{k} entry{k} {d} db',
                       f'Gtail{k} {d} entry{k} state{k} 0 {self.transit/self.exchange:.13g}',
                       f'Fstore{k} 0 state{k} Vdio{k} 1',
                       f'Rstore{k} state{k} 0 1',f'Cstore{k} state{k} 0 {self.transit:.13g}n']

    def functions(self):
        v,s,a,k,h,j=self.coefficients
        Is,n,rs=self.diode
        assert min(self.rg,self.gd,self.gs,self.ds,self.rd,self.gain)>0 and self.transit>=0
        # Limit exp() far outside the physical gate range. Smooth channel
        # saturation and soft threshold. Use an auxiliary node to avoid
        # expanding the transfer function repeatedly in the channel.
        tau=self.transit
        if self.exchange:
            Is*=1.+tau/self.exchange
            rs=tau=0.
        return [f'.model db D(is={Is:.12g} n={n:.12g} rs={rs:.12g} tt={tau:.12g}n tnom=27)',
                f'.func positive(u) {{{s:.12g}*ln(1+exp(min(160,(u-{v:.12g})/{s:.12g})))}}',
                f'.func saturate(x) {{{a:.12g}*x*x/pow(1+pow(x/{k:.12g},{h:.12g}),{j/h:.12g})}}',
                f'.func slope(u) {{{self.ratio:.12g}*(.00436+.00435/(1.05+max(u-{6.55+self.shift:.12g},0)))}}',
                '.func channel(v,u,z) {z*tanh(v/(.001+slope(u)*z))}',
                f'.func qgd(v) {{{self.gd:.12g}*({charge_code(GD)})}}',
                f'.func qds(v) {{{self.ds:.12g}*({charge_code(DS)})}}']

    def cards(self,tag,drain,gate,source,scale=1.):
        """Report channel, diode and terminal current separately.

        Mirror the current of a 1 nF integrator driven by Q in nC. Scaling
        both elements by a reciprocal factor leaves physical current fixed.
        """
        assert scale>0
        k=tag
        d,g,s=f'd{k}',f'g{k}',source
        u=f'(v({g},{s})-min(v({d},{s}),0))'
        out=[f'Vdr{k} {drain} {d} 0',f'Rig{k} {gate} {g} {self.rg}',
             f'Cgs{k} {g} {s} {CGS*self.gs:.12g}n',
             f'Bsat{k} sat{k} 0 V=saturate(positive({u}))',
             f'Vch{k} {d} chan{k} 0',
             f'Bch{k} chan{k} {s} I=channel(v({d},{s}),{u},v(sat{k}))',
             *self.diode_cards(k,s,d)]
        for suffix,node,func in [('s',s,'qds'),('g',g,'qgd')]:
            name=k+suffix
            out.extend([f'Bq{name} y{name} 0 V={func}(v({d},{node}))/{scale:.12g}',
                        f'Vq{name} y{name} x{name} 0',
                        f'Cq{name} x{name} 0 {scale:.12g}n',
                        f'Fq{name} {d} {node} Vq{name} 1'])
        return out
