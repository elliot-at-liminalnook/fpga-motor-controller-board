"""Conditional phase-overload windows. No fault rating is established here."""
from dataclasses import dataclass,replace
import argparse
from itertools import product
import math
from .held import ROOT,HERE,EVIDENCE,need,canonical,digest
from .stage import read,PROFILES,PROF
from .baseline import save,tab,rounded

SOURCES=HERE/'reference/current-sources.csv'
H=PROF['H']
REGRESSION=EVIDENCE/'sweep.csv'


@dataclass(frozen=True)
class Path:
    name:str
    gain_error:float  # Relative to true phase current
    zero:float        # A, combined offset allowance at the measurement point
    mV_A:float
    lag:float         # us, provisional delay or positive-filter first moment
    reference:float=.002
    propagation:float=.055  # us, comparator
    comparator:float=9.2    # mV incl. hysteresis and common-mode estimate
    overdrive:float=20.     # mV
    step:float=1.
    mismatch:float=0.       # us, max |L/R - tau| for external shunt paths
    extra_lead:float=0.     # us, max positive L/R - tau


# Current error allocations in the study, with independent divider and logic assumptions.
EXT=Path('external_equalized',.0204,.045,25.,.16)
MODULE=Path('internal_shunt',.0148,.080,20.,.25)
HALL=Path('hall_analog',.015,.164,25.,.15)
VARIANTS=(
    Path('hall_flag',0.,0.,25.,0.,reference=.103,propagation=.25,
         comparator=0.,overdrive=0.,step=1.2),
    Path('isolated_flag',.0201,0.,.5,0.,reference=.0111,propagation=.41,
         comparator=3.,overdrive=10.),
    HALL,replace(HALL,name='hall_slow',lag=.5),
    MODULE,replace(MODULE,name='internal_small_signal',gain_error=.007),
    replace(MODULE,name='internal_slow',lag=5/math.log(100)),
    EXT,
    replace(EXT,name='external_hold',lag=1.16),
    replace(EXT,name='external_hold_close',lag=1.16,mismatch=.20,extra_lead=.20),
    replace(MODULE,name='internal_hold_study',lag=1.25),
    replace(EXT,name='external_close',mismatch=.20,extra_lead=.20),
    replace(EXT,name='external_lag',mismatch=.40,extra_lead=0.),
    replace(EXT,name='external_raw',mismatch=6.13,extra_lead=6.13),
)


def slope(bus,inductance,speed):
    """Driven phase in an isolated star. No shunt bypass or shorted winding."""
    need(bus>0. and inductance>0. and speed>=0,'Fault condition')
    return (2./3.)*(bus+speed*H['gear']*H['kt'])/inductance


def limits(p,normal,ceiling,rate,spike_mv=0.,veto_us=.1,reverse=None):
    if reverse is None: reverse=rate
    need(reverse>=rate and 0<=p.gain_error<1 and 0<=p.reference<1 and p.step>=1 and
         p.mV_A>0 and 0<=p.extra_lead<=p.mismatch and
         min(spike_mv,p.zero,p.lag,p.propagation,p.comparator,p.overdrive,veto_us,rate)>=0 and
         ceiling>normal>0,'Detector inputs')
    g,r=p.gain_error,p.reference
    off=p.zero+(p.comparator+spike_mv)/p.mV_A
    # No nuisance stop even for the most sensitive channel. The lead
    # term can lift the reported value above the true waveform peak.
    lo=((1+g)*(normal+rate*p.extra_lead)+off)/(1-r)
    # Stop by ceiling with the least sensitive channel. Account for
    # overdrive before crediting a propagation measurement.
    delay=p.propagation+veto_us+p.lag+p.mismatch
    # A preceding fall can be faster than a rise because resistance aids it.
    # Allow a lag from the entire mismatch or a lead from the opposite slew.
    change=rate*(delay-p.mismatch)+max(rate*p.mismatch,reverse*p.extra_lead)
    hi=((1-g)*(ceiling-change)-off-p.overdrive/p.mV_A)/((1+r)*p.step)
    # Static incompatibility cannot be fixed by a faster comparator.
    static_lo=((1+g)*normal+off)/(1-r)
    static_hi=((1-g)*ceiling-off)/(1+r)
    min_peak=((lo*(1+r)*p.step+off+p.overdrive/p.mV_A)/(1-g))+change
    extra=(hi-lo)*(1-r*r)*p.mV_A/(1-r+(1+r)*p.step)
    return dict(lower_A=lo,upper_A=hi,width_A=hi-lo,static_width_A=static_hi-static_lo,
                minimum_ceiling_A=min_peak,delay_us=delay,dynamic_budget_A=change,extra_disturbance_mV=extra,
                result='static conflict' if static_hi<=static_lo else
                       'timing or overdrive gap' if hi<=lo else 'conditional interval')


def maximum(p,threshold,rate,spike_mv=0.,veto_us=.1,reverse=None):
    """Forward calculation independent of the inverse boundary inequalities."""
    off=p.zero+(p.comparator+spike_mv)/p.mV_A
    first=(threshold*(1-p.reference)-off)/(1+p.gain_error)-rate*p.extra_lead
    crossing=(threshold*(1+p.reference)*p.step+off+p.overdrive/p.mV_A)/(1-p.gain_error)
    if reverse is None: reverse=rate
    final=crossing+rate*(p.lag+p.propagation+veto_us)
    final=max(final+rate*p.mismatch,final+reverse*p.extra_lead)
    return first,final


def resistive_width(p,r,rate,L,ohms,ceiling):
    """Sensitivity only. Constant pure delay, ideal clamped bridge, equal phase R."""
    if p.mismatch: return ''
    need(rate>0 and L>0 and 0<=ohms<rate*L/ceiling,'Constant slew comparison')
    a=ohms/L
    if not a: return r['width_A']
    initial=ceiling-(rate/a-ceiling)*math.expm1(a*r['delay_us'])
    return r['width_A']+(initial-ceiling+rate*r['delay_us'])*(1-p.gain_error)/((1+p.reference)*p.step)


def series():
    # Normal winding peaks round up from actual frame-level trials.
    physical=read(REGRESSION)
    names=[('m2','gan36_48',33.),('m2','early50',52.),('m2','rotate1',62.),('m5','low_L',62.)]
    for variant,name,normal in names:
        pair=[r for r in physical if r['variant']==variant and r['case']==name]
        need(len(pair)==2 and all(r['result']=='continued' for r in pair),'Missing reference trial')
        observed=max(float(r['max_phase_A']) for r in pair)
        need(0<=normal-observed<1.,'Update winding reference')
        sample=pair[0]
        for tag,bus,w,L in [('trial',float(sample['V']),abs(float(sample['joint_rad_s'])),float(sample['uH'])),
                           ('charged',50.4,12.,8.8),('backdrive',60.,48.,8.8)]:
            D=slope(bus,L,w)
            reverse=D+72.*H['R']/L
            for p,disturb in product(VARIANTS,(0.,10.,25.,200.)):
                if p.name.endswith('_flag') and disturb:
                    continue
                r=limits(p,normal,72.,D,disturb,reverse=reverse)
                x=.5*(r['lower_A']+r['upper_A'])
                early,late=maximum(p,x,D,disturb,reverse=reverse)
                if r['result']=='conditional interval':
                    need(early>normal and late<72.,'Window inversion')
                else:
                    need(early<=normal or late>=72.,'Rejected a feasible window')
                yield rounded(dict(job=variant+'_'+name,condition=tag,path=p.name,V=bus,speed=w,L_uH=L,
                    simulated_peak_A=observed,normal_A=normal,slope_A_us=D,reverse_A_us=reverse,
                    disturb_mV=disturb,width_with_R_A=resistive_width(p,r,D,L,H['R'],72.),**r))


def verify(record=False,local=False):
    if local:
        for r in read(SOURCES):
            need(digest(ROOT/'docs/datasheets/revc'/r['file'])==r['sha256'],'Changed sensor evidence')
    cases=list(series())
    need(len(cases)==600,'Window count')
    info=dict(inputs={p.name:digest(p) for p in (SOURCES,PROFILES,REGRESSION,HERE/'trip.py')},
              assumptions=[vars(p) for p in VARIANTS])
    save(EVIDENCE/'trip.json',canonical(info),record)
    save(EVIDENCE/'trip.csv',tab(cases),record)
    print(len(cases),'window estimates,',
          sum(r['result']=='conditional interval' for r in cases),'conditional. No path qualified.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    args=parser.parse_args()
    verify(args.record,args.local)
