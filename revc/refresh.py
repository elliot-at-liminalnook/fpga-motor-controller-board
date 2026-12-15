"""Solve the repeated charge balance of the high-side drive supply."""
import argparse
from dataclasses import asdict,dataclass,replace
from functools import lru_cache
import csv
import math
from .held import HERE,ROOT,EVIDENCE,canonical,data_hash,digest,need
from .baseline import rounded,save,tab

BAT='BAT46WJ'
PMEG='PMEG10010ELR-Q'
DATA=HERE/'reference/refresh.csv'
FLOOR=3.8
CEILING=5.25
CLOCK_NS=1000./168.
PINS={'lmg1210':'bf61f8480388e65d8bd8865db921f56bcdf2f00d869ad9881e3940848b7e352a',
      'snvu572':'33e54f1e6f345950039292508e07c49f72535ad57343c4764188c61c4e71cfc1'}

@dataclass(frozen=True)
class Path:
    # Each segment is (bottom current, bottom voltage, combined resistance).
    steps:tuple
    end:float

    def vi(self,i):
        need(i>=0.,'Nonnegative current')
        for low,v,r in reversed(self.steps):
            if i>=low:return v+r*(i-low)
        raise ValueError('Missing zero current point')

    def iv(self,x):
        for low,v,r in reversed(self.steps):
            if x>=v:return low+(x-v)/r
        return 0.

    def reduce(self,x,load,nf,ns):
        # x = (drive supply + phase credit) minus the capacitor voltage.
        # Solve C dx/dt = load - diode_current(x) in ns, nF, V and A.
        need(nf>0 and ns>=0 and load>=0. and x>=self.vi(load)-1e-12,'Recharge branch')
        for low,v,r in reversed(self.steps):
            if x<=v:continue
            eq=v+(load-low)*r
            if low<=load:
                return eq+(x-eq)*math.exp(-ns/(r*nf))
            at_knee=r*nf*math.log((x-eq)/(v-eq))
            if ns<at_knee:return eq+(x-eq)*math.exp(-ns/(r*nf))
            x=v
            ns-=at_knee
        return x

    def cycle(self,load,q,nf,ns):
        # q nC has to be replaced every cycle, on top of the steady load.
        need(load>=0 and ns>0 and nf>0 and q>=0,'Supply conditions')
        width=q/nf
        mid=self.vi(load+q/ns)
        lo=mid
        hi=mid+width
        for _ in range(50):
            x=.5*(lo+hi)
            end=self.reduce(x,load,nf,ns)
            if x-end<width:lo=x
            else:hi=x
        need(abs(x-end-width)<1e-10,'Periodic residual')
        return x,end


@lru_cache(maxsize=48)
def curve(part,upper,ohm,knee):
    # Piecewise interpolation through pulsed forward voltage measurements.
    # No credit for an unknown reduction below the first point in the
    # constant-drop alternative. Above the last point mark extrapolation.
    need(ohm>0. and 0<=knee<=1.,'Recharging path')
    with DATA.open() as f:
        pairs=[(float(r['mA'])*.001,float(r['upper_mV' if upper else 'typical_mV'])*.001)
              for r in csv.DictReader(f) if r['part']==part]
    need(len(pairs)==4,'Diode data')
    points=[(0.,knee*pairs[0][1])]+pairs
    steps=[]
    for (a,u),(b,v) in zip(points,points[1:]):
        need(b>a and v>=u,'Monotone diode path')
        steps.append((a,u+ohm*a,ohm+(v-u)/(b-a)))
    return Path(tuple(steps),pairs[-1][0])


@dataclass(frozen=True)
class Use:
    name:str='reference'
    vdd:float=5.
    gate_nC:float=28.
    diode_nC:float=1.
    leak_mA:float=.15
    bias_mA:float=.52
    back_mA:float=.002
    path_ohm:float=.5
    hot_mohm:float=1.5
    ticks:int=10
    lost_ns:float=25.
    upper:bool=False
    dynamics_nC:float=.5


def uses():
    base=Use()
    high=Use('combined',4.75,34.,3.,9.,.85,.5,.7,2.,10,53.,True,.7)
    return (base,replace(base,name='low rail',vdd=4.75),
            replace(base,name='gate leak',leak_mA=9.),high,
            replace(high,name='regulated',vdd=4.95),
            replace(base,name='upper rail',vdd=5.25,hot_mohm=2.))


@dataclass(frozen=True)
class Pulse:
    use:Use
    part:str=BAT
    knee:float=0.
    current:float=-60.
    nf:float=470.
    hz:float=60.e3
    duty:float=.92

    @property
    def path(self):
        return curve(self.part,self.use.upper,self.use.path_ohm,self.knee)

    def conditions(self):
        u=self.use
        need(self.hz>0 and 0.<self.duty<1. and self.nf>0 and u.ticks>0 and
             u.lost_ns>=0 and 4.75<=u.vdd<=5.25,'Trial conditions')
        period=1e9/self.hz
        high=period*self.duty-u.ticks*CLOCK_NS
        refresh=period*(1.-self.duty)-u.ticks*CLOCK_NS-u.lost_ns
        need(high>0 and refresh>0,'Missing charge interval')
        q=u.gate_nC+u.dynamics_nC+u.diode_nC
        q+=(period-refresh)*u.bias_mA*.001+high*u.leak_mA*.001+high*u.back_mA*.001
        rail=u.vdd+self.current*.001*u.hot_mohm
        return period,refresh,high,q,rail

    def result(self):
        period,t,high,q,source=self.conditions()
        base=self.use.bias_mA*.001
        a,b=self.path.cycle(base,q,self.nf,t)
        best=source-self.path.vi(base+q/t)
        low=source-a
        peak=self.path.iv(a)
        least=self.path.iv(b)
        need(peak>=base+q/t-1e-10 and least<=base+q/t+1e-10 and
             low<=best+1.e-9 and best<=source-b+1.e-9,'Mean charge bound')
        return dict(profile=self.use.name,part=self.part,knee=self.knee,amp=self.current,
            nF=self.nf,kHz=self.hz*.001,duty=self.duty,source_V=source,
            recharge_ns=t,high_ns=high,replace_nC=q,mean_mA=(q/t+base)*1.e3,
            peak_mA=peak*1.e3,final_mA=least*1.e3,low_V=low,high_V=source-b,
            infinite_C_V=best,headroom_V=low-FLOOR,
            below=int(low<FLOOR),above=int(source-b>CEILING),
            past_curve=int(peak>self.path.end),shortage=int(best<=FLOOR))


def options():
    for u in uses():
        for part in (BAT,PMEG):
            for knee in (0.,1.):
                for hz in (40.e3,60.e3,100.e3):
                    for duty in (.5,.85,.92,.95):
                        for amp in (-60.,-30.,0.,30.,60.):
                            for nf in (220.,470.,1000.,2200.):
                                yield Pulse(u,part,knee,amp,nf,hz,duty)

def challengers():
    base,_,leak,high,tight,_=uses()
    for u,part,knee,hz,nf in (
        (base,BAT,0.,60000.,470.),(high,BAT,1.,60000.,470.),
        (leak,BAT,0.,40000.,2200.),(high,PMEG,0.,60000.,470.),
        (high,PMEG,1.,60000.,1000.),(tight,PMEG,1.,40000.,1000.),
        (tight,PMEG,1.,60000.,1000.),(high,BAT,0.,100000.,2200.)):
        yield Pulse(u,part,knee,-60.,nf,hz)


def spice_test(test,xyce,ns):
    """Use an explicit storage capacitor. Halve the step in each solver.

    A hinge expansion, a series resistance and a pulsed load implement
    the same piecewise characteristics. The equation solver uses the
    voltage breakpoints. No simulator receives analytic recharge times.
    """
    from . import spice
    import numpy as np
    period,t,high,q,source=test.conditions()
    expected=test.result()
    start=expected['high_V']
    off=period-t
    bias=test.use.bias_mA*.001
    r0=test.use.path_ohm*.5
    # Keep a physical resistor in series. Expand the remaining
    # conductance curve as the changes in slope at each breakpoint.
    terms=[]
    last=0.
    for i,v,r in test.path.steps:
        slope=1./(r-r0)
        terms.append(f'({slope-last:.14g})*max(0.,V(in,hb)-{v-i*r0:.14g})')
        last=slope
    t1=off-.005
    t2=off+.005
    body=f"""Vavailable rail 0 {source:.15g}
Rpath rail in {r0:.13g}
Cboot hb 0 {test.nf:.12g}n
.ic V(hb)={start:.15g}
Rlogic recharge 0 1Meg
Vclock recharge 0 PWL(0 0 {t1:.13g}n 0 {t2:.13g}n 1 {period+10:.13g}n 1)
Bdiode in hb I={{ V(recharge)*({'+'.join(terms)}) }}
Bdraw hb 0 I={{ (1.-V(recharge))*{q/off:.15g}+V(recharge)*{bias:.15g} }}"""
    y,m=spice.solve('floating rail',body,['V(hb)','I(Vavailable)'],period*1.e-9,ns*1.e-9,xyce,
                  reltol=1e-7,method='gear')
    seconds,v,back=np.array(y).T
    need(abs(v[0]+seconds[0]*1.e9*q/off/test.nf-start)<1.e-6,'Wrong initial voltage')
    low=min(v)
    end=v[-1]
    peak=max(-back)
    # Independent charge balance uses only samples of input current.
    nc=-np.trapezoid(back,seconds)*1e9-(q+bias*t)
    return rounded(dict(solver=m['solver'],max_step_ns=ns,
                min_V=low,delta_min_mV=1000.*(low-expected['low_V']),
                end_V=end,period_drift_mV=1000.*(end-start),
                solver_peak_mA=peak*1e3,delta_mA=peak*1e3-expected['peak_mA'],excess_nC=nc,
                warnings=len(m['warnings']),deck=m['sha256']))


def repeat_checks():
    for j,p in enumerate(challengers()):
        for xyce in (False,True):
            for step in (4.,2.):
                z=spice_test(p,xyce,step)
                ok=(max(abs(z[k]) for k in ('delta_min_mV','period_drift_mV'))<.02 and
                    abs(z['delta_mA'])<.05 and abs(z['excess_nC'])<.005 and not z['warnings'])
                yield dict(case=j,agree=int(ok),**rounded(p.result()),**z)

def duty_bound(p):
    # Find the limiting *continuous* command within a declared search
    # window. Switching-period quantization reviewed separately.
    def margin(d):
        return replace(p,duty=d).result()['headroom_V']
    lo,hi=.5,.97
    if margin(lo)<0:return None
    if margin(hi)>=0:return hi
    for _ in range(39):
        mid=(lo+hi)*.5
        if margin(mid)<0:hi=mid
        else:lo=mid
    return lo


def margins():
    for u in uses()[3:5]:
        for part in (BAT,PMEG):
            for knee in ((0.,1.) if part==PMEG else (0.,)):
                for hz in (40000.,60000.,100000.):
                    for i in (-60.,-30.,30.,60.):
                        for nf in (470.,1000.,2200.):
                            task=Pulse(u,part,knee,i,nf,hz,.92)
                            bound=duty_bound(task)
                            half=round(84e6/hz)
                            count=int(.92*half+.5)
                            point=replace(task,duty=count/half).result()
                            point.update(continuous_search_limit=bound if bound else '',
                                half_count=half,high_count=count,limit_count=math.floor(bound*half) if bound else '',
                                VDD_for_floor=u.vdd-point['headroom_V'],
                                suggested_min_bypass_nF=5.*nf)
                            yield rounded(point)


def startup(part,u,knee,level,nf,ma):
    # Trickle charge through the nominal 1 kohm switch bypass. There
    # is no guarantee that quiescent current applies before turn-on.
    path=curve(part,u.upper,1000.,knee)
    source=u.vdd-level
    base=ma*.001
    limit=source-path.vi(base)
    t=None
    if limit>FLOOR:
        lo=0.
        hi=1.e9
        for _ in range(56):
            mid=.5*(lo+hi)
            if source-path.reduce(source,base,nf,mid)<FLOOR:lo=mid
            else:hi=mid
        need(hi<1.e9,'Trickle did not settle')
        t=hi
    return rounded(dict(profile=u.name,part=part,knee=knee,phase_V=level,nF=nf,load_mA=ma,
              limit_V=limit,reaches_floor=int(t is not None),time_to_3p8_ms='' if t is None else t*1e-6))


def startup_tests():
    for part in (BAT,PMEG):
        for u in (uses()[0],uses()[3],uses()[4]):
            for knee in (0.,1.):
                for phase in (0.,.5,1.):
                    for nf in (470.,1000.,2200.):
                        for ma in (.05,.52,.85):
                            yield startup(part,u,knee,phase,nf,ma)


def verify(record=False,local=False):
    from . import spice
    pins=dict(PINS,epc2361='dfd5f61b9406a5a7e9cb5816f0853f6c5cea632e47b782cd7c57c64638cafb58')
    for k,v in pins.items():
        if local:need(digest(ROOT/f'docs/datasheets/revc/{k}.pdf')==v,'Changed driver input')
    if not local:print('SKIP local PDF pins')
    info,_=spice.validate()
    data={'refresh-grid':[rounded(t.result()) for t in options()],
          'refresh-margin':list(margins()),'refresh-solver':list(repeat_checks()),'refresh-start':list(startup_tests())}
    g,m,s,start=data.values()
    need(len(start)==324,'Start cases')
    print('Trickle reaches floor',sum(x['reaches_floor'] for x in start))
    need(len(g)==5760 and len(m)==216 and len(s)==32,'Supply sweep sizes')
    print('Below, above, past data, charge limited',
          [sum(z[k] for z in g) for k in ('below','above','past_curve','shortage')])
    print('Compared',len(s),'solver cases, agree',sum(z['agree'] for z in s))
    for k in ('delta_min_mV','period_drift_mV','delta_mA','excess_nC','warnings'):
        print('Maximum absolute',k,max(abs(z[k]) for z in s))
    for row in s:
        if not row['agree']:print(row['case'],row['solver'],row['max_step_ns'],'review')
    need(all(z['agree'] for z in s),'Unsettled charge comparison')
    meta=dict(inputs={k:digest(HERE/k) for k in ('refresh.py','reference/refresh.csv','spice.py','m4/step.c','m4/live.cpp')},
          pdf=pins,solvers=info,profiles=[asdict(u) for u in uses()],
          evidence={name:data_hash(tab(rows).encode()) for name,rows in data.items()})
    for name,rows in data.items():save(EVIDENCE/(name+'.csv'),tab(rows),record)
    save(EVIDENCE/'refresh.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--local',action='store_true')
    ap.add_argument('--record',action='store_true')
    opts=ap.parse_args()
    verify(opts.record,opts.local)
