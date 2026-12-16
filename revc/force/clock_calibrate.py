"""Can the regulator learn its own sample timing from pulse demand?

A simulation with a fixed shaft and fixed current request. The readout
uses only the demanded pulse fractions and the programmed trigger times.
It cannot see the winding current, true sensor pole or applied voltage.
"""
import argparse
from contextlib import nullcontext
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from .clock_phase import shaft,locked,quantized,predict,ideal,PERIOD,ARM,FPGA,MOTOR
from . import EVIDENCE,GF,clocked
from .reference import rounded
from ..baseline import tab,save
from ..held import need


CENTERED=dict(clarke_center=1.,nearest=1.)
BINS=25
WIDTH=1.e6*PERIOD*.5
AXIS=np.pi/2.
AMPS=1.35


def scan(lag,world=None,settings=None,bins=BINS,angle=AXIS,amps=AMPS,
         restricted=False,drift=0.,symmetric=False):
    # A whole interval of the current sampler, equally spaced along it.
    t=WIDTH*(np.arange(bins)+.5)/bins
    direction=-np.sin(angle-np.arange(3)*np.pi*2./3.)
    out=[]
    if restricted:t=t[(t<2.6)|(t>6.)]
    order=np.r_[t,t[::-1]] if symmetric else t
    for j,d in enumerate(order):
        item=(world or {})|dict(seed=13403*j+432)
        if drift:item.update(r=item.get("r",.765)*(1.+drift*j/(len(order)-1)))
        v=shaft(amps,angle,lag,d,settings,item,.02)
        pulse=np.column_stack((v.pu,v.pv,v.pw))
        voltage=float(np.mean(pulse@direction)*2./3.)
        out.append((d,voltage,min(v.edge_margin_ns),np.mean(v.close_samples)/6.,
                    np.mean(v.q)-amps,*np.mean(pulse,axis=0)))
    y=np.array(out)
    if symmetric:
        left,right=np.split(y,2)
        y=(left+right[::-1])*.5
        y[:,2]=np.minimum(left[:,2],right[::-1,2])
    return y


def infer(t,v,safe=None):
    # A dedicated test with exactly 25 phases, centred in their bins.
    # Uniform integration suppresses the switching-period ripple.
    need(len(t)==len(v) and np.allclose(np.diff(t),WIDTH/len(t)) and
         abs(t[0]*2.-WIDTH/len(t))<1.e-10,"sample phases")
    if safe is not None:
        v=np.interp(t,t[safe],v[safe],period=WIDTH)
    value=v-np.mean(v)
    m=(t<2.3)
    need(np.all(np.diff(v[m])>0.) and value[m][0]<=0.<=value[m][-1],"no clean trigger")
    return np.interp(0.,value[m],t[m])


def best(timing,ctrl):
    tick=(FPGA if ctrl=="RTL" else ARM)*1.e6
    return round(timing/tick)*tick


def analytic(lag,ctrl):
    ideal=brentq(lambda t:predict(1.2,.4,lag,t),0.,2.6)
    return best(ideal+.014+1./36.+(2.5/36. if ctrl=="RTL" else 0.),ctrl)


def fit(t,commands,ctrl,angle=AXIS):
    d=-np.sin(angle-np.arange(3)*np.pi*2./3.)
    need(commands.shape==(len(t),3) and np.isfinite(commands).all(),"calibration pulse data")
    v=commands@d*2./3.
    need(len(v)>=10 and np.min(t)<.3 and np.max(t)>7.85,"calibration coverage")
    need(np.all((t<2.6)|(t>6.)),"near-edge timing in fit")
    phase=.014+1./36.+(2.5/36. if ctrl=="RTL" else 0.)
    scale=np.std(v)
    need(scale>1.e-5,"no phase-dependent pattern")
    def solve(lag,final=False):
        ripple=np.array([
            sum(a*ideal(r,lag*1.e-6,(s-phase)*1.e-6) for a,r in zip(d,pulses))
            for s,pulses in zip(t,commands)])
        fit=np.column_stack((np.ones(len(v)),ripple))
        beta=np.linalg.lstsq(fit,v,rcond=None)[0]
        err=np.std(v-fit@beta)/scale
        return (err,beta) if final else err
    result=minimize_scalar(solve,method="bounded",bounds=(.15,1.75),options={"xatol":.0001})
    e,b=solve(result.x,True)
    return result.x,analytic(result.x,ctrl),e,b[1]


def demo():
    for ctrl,engine,options in (("C",nullcontext(),None),("RTL",clocked.rtl(),CENTERED)):
        with engine:
            for lag in (.3,.5,.8,1.,1.3):
                x=scan(lag,settings=options)
                print(ctrl,lag,"analytic",analytic(lag,ctrl),"scan",round(infer(*x.T[:2]),4),"fit",
                      np.round(fitted(x[(x[:,0]<2.6)|(x[:,0]>6.)],ctrl),4),flush=True)


def fitted(observations,ctrl):
    return fit(observations[:,0],observations[:,5:],ctrl)


def warm():
    for ctrl,context,opts in (("C",nullcontext(),None),("RTL",clocked.rtl(),CENTERED)):
        with context:
            for lag in (.3,.8,1.3):
                x=scan(lag,settings=opts)
                base=infer(*x.T[:2])
                for change in (0.,.001,.005,.01):
                    for sweep in (False,True):
                        x=scan(lag,settings=opts,restricted=True,drift=change,symmetric=sweep)
                        tau,delay,residue,k=fitted(x,ctrl)
                        yield rounded(dict(controller=ctrl,lag_us=lag,warming_pct=change*100.,
                            reverse=int(sweep),restricted_bins=len(x),periods=len(x)*(1+int(sweep)),
                            expected_trigger_us=analytic(lag,ctrl),uniform_cold_us=base,
                            fit_us=tau,trigger_us=delay,deviation_ns=1000.*(delay-analytic(lag,ctrl)),
                            residual_pct=residue*100.,fit_coefficient=k,closest_ns=min(x[:,2])),9)


SEED=7313753


def devices(n=24,seed=SEED):
    rng=np.random.default_rng(seed)
    for i in range(n):
        lag=rng.uniform(.3,1.3)
        angle=rng.uniform(-np.pi,np.pi)
        world=dict(r=rng.uniform(.65,.98),l=rng.uniform(.00014,.00019),bus=rng.uniform(11.4,12.6),
            pole_nf=rng.uniform(.4,1.6),switch_r=rng.uniform(.004,.008),prop_ns=rng.uniform(8.,28.),
            dead=rng.uniform(48.e-9,64.e-9),skew_ns=rng.uniform(-4.,4.),
            offset=rng.uniform(-.0005,.0005),adc_gain=rng.uniform(.999,1.001),
            common_A=rng.uniform(-.005,.005))
        yield i,lag,angle,world


def permits(lag,trigger,err,k):
    return .18<=lag<=1.6 and err<.03 and -.09<k<-.012


def validation(n=24):
    # None of the fitted settings uses the evaluator's current. Retain
    # the true response and both current errors for fault investigation.
    for name,ctrl,settings in (("C","C",None),("original","RTL",{}),("center","RTL",CENTERED)):
        with clocked.rtl() if ctrl=="RTL" else nullcontext():
            for i,lag,angle,w in devices(n):
                x=scan(lag,w,settings,restricted=True,drift=.005,symmetric=True)
                tau,delay,residue,k=fitted(x,ctrl)
                allowed=permits(tau,delay,residue,k)
                fixed=quantized(ctrl,.8)
                d=delay if allowed else fixed
                for amps in (.0013,.5,1.4,-1.4):
                    for rule,time in (("zero",0.),("fixed",fixed),("learn",d),
                                      ("warm",d),("perfect",analytic(lag,ctrl))):
                        test_lag=lag*1.2 if rule=="warm" else lag
                        r=locked(amps,angle,test_lag,time,settings,w)
                        yield rounded(dict(axis=name,seed=SEED,unit=i,plan=rule,kernel_us=lag,
                            fit_us=tau,allowed=int(allowed),trigger=d,residual_pct=residue*100.,
                            k=k,nearest_cal_ns=min(x[:,2]),**w,**r),8)


def summary(data):
    for name in ("C","original","center"):
        for rule in ("zero","fixed","learn","warm","perfect"):
            rows=[r for r in data if r["axis"]==name and r["plan"]==rule]
            def v(k):return np.array([r[k] for r in rows])
            def a(k):return abs(v(k))
            e=a("bias_mA")
            tiny=np.isclose(v("target_A"),.0013)
            q=v("motor_error_mA")
            yield rounded(dict(axis=name,plan=rule,n=len(rows),units=len(set(v("unit"))),
                used=len(set(v("unit")[v("allowed")>0])),
                min_cal_ns=min(v("nearest_cal_ns")),min_test_ns=min(v("closest_ns")),
                median_fit_ns=1000.*np.median(abs(v("fit_us")-v("kernel_us"))),
                worst_fit_ns=1000.*max(abs(v("fit_us")-v("kernel_us"))),
                median_mA=np.median(e),p95_mA=np.percentile(e,95),worst_mA=max(e),
                under_gf=int(sum(e*.001*MOTOR<=GF)),p95_gf=np.percentile(e,95)*.001*MOTOR/GF,
                low_wrong=int(sum(q[tiny]+1.3<0.)),low_max_mA=max(abs(q[tiny])),
                low_med_mA=np.median(abs(q[tiny]))),8)


def main(record):
    cases=list(warm())
    save(EVIDENCE/"clock_warm.csv",tab(cases),record)
    rows=list(validation())
    group=list(summary(rows))
    save(EVIDENCE/"clock_timing.csv",tab(group),record)
    from . import OUT
    (OUT/"clock_timing_cases.csv").write_text(tab(rows))
    print(tab(group),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
