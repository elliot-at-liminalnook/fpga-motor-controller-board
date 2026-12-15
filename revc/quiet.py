"""Zero-signal noise screen for two unchanged current mismatch checks."""
import argparse
import math
from dataclasses import dataclass
import numpy as np
from scipy.special import ndtr
from . import ranges
from .held import EVIDENCE,HERE,WORK,digest,canonical,need,data_hash
from .baseline import tab,rounded,save

RATE=20000
GROUPS=7
RESISTANCE={'P':.003,'arm':.001,'H':.0005}
CONDITION=('trimmed','drift60','initial')
HALL_START={'P':.005/.15,'arm':.002/.05,'H':.001/.025}
HALL_HOT={'P':.00004/.15,'arm':.00003/.05,'H':.000025/.025}


def distribution(bias,sigma,step,n):
    # Probability of each signed sum of n independent, round-to-nearest
    # readings. Evaluate the positive tail as a survival probability.
    need(sigma>0 and step>0 and n>0,'Noise inputs')
    count=math.ceil((abs(bias)+11*sigma)/step)+1
    need(count<2047,'ADC clipping not represented')
    codes=np.arange(-count,count+1)
    upper=(step*(codes+.5)-bias)/sigma
    lower=upper-step/sigma
    raw=np.where(lower>0.,ndtr(-lower)-ndtr(-upper),ndtr(upper)-ndtr(lower))
    m=np.array([1.])
    for _ in range(n):m=np.convolve(m,raw)
    need(np.min(m)>=0. and abs(m.sum()-1.)<1.e-10,'Noise mass')
    # Match the processor comparison arithmetic at the integer thresholds.
    axis=np.arange(-count*n,count*n+1,dtype=np.float32)*np.float32(step/n)
    return axis,m/m.sum()


def std(d):
    x,p=d
    u=x.astype(np.float64)
    mean=np.sum(u*p)
    return math.sqrt(float(np.sum(p*(u-mean)**2)))


def mismatch(primary,second,span,once):
    # For each secondary reading find the entire contiguous run of allowed
    # primary readings. Mirror the controller's single-precision comparison.
    x,px=primary
    y,py=second
    raw=np.float32(span*(1311 if once else 328)/32768.)
    support=raw+np.abs(y)/np.float32(8 if once else 16)
    def count(upper):
        # Binary search the outside interval with strict 'greater than'.
        lo=np.zeros(len(y),dtype=int);hi=np.full_like(lo,len(x))
        while np.any(lo<hi):
            i=(lo+hi)//2
            gap=x[np.minimum(i,len(x)-1)]-y
            advance=(gap<=support) if upper else (gap< -support)
            lo=np.where((lo<hi)&advance,i+1,lo)
            hi=np.where(advance,hi,i)
        return lo
    a=count(False);b=count(True)
    left=np.r_[0.,np.cumsum(px)]
    right=np.r_[np.cumsum(px[::-1])[::-1],0.]
    return float(np.sum(py*(left[a]+right[b])))


def trip(p,q,n):
    # p = probability of warning OR immediate stop, q = immediate stop.
    # Two successive warnings on this phase latch. Store the absorbed
    # probability explicitly so small events do not disappear in 1-S(n).
    need(0.<=q<=p<=1. and n>=0,'Threshold probabilities')
    state=np.array([[1.-p,1.-p,0.],[p-q,0.,0.],[q,p,1.]])
    return min(1.,float(np.linalg.matrix_power(state,n)[2,0]))


def noise(density,tau):
    need(tau>0. and density>0.,'One-sided white noise density')
    return density/math.sqrt(4.*tau)


@dataclass(frozen=True)
class Check:
    motor:str='P'
    backup:str='hall'
    state:str='trimmed'
    n:int=GROUPS
    multiplier:float=1.
    adc:float=.5

    def params(self):
        part=self.motor
        R=RESISTANCE[part]
        quantum=3.3/4096/(50.*R*(1. if part=='P' else .66))
        plate=0 if self.state=='trimmed' else 60 if self.state=='drift60' else None
        shift=(10.e-6 if plate is None else 100.e-9*plate)/R
        primary=39.e-9/R
        lag=1./(math.tau*1.1e6)
        if self.backup=='dual':
            density=40.e-9/R
            second=(25.e-6 if plate is None else 250.e-9*plate)/R
            slow=1./(math.tau*400000.)
        else:
            need(self.backup in ('hall','wide','narrow'),'Backup channel')
            density=170.e-6 if self.backup=='narrow' else 130.e-6
            slow={'hall':500.e-9,'narrow':1./(math.tau*250000.),
                  'wide':1./(math.tau*1.1e6)}[self.backup]
            second=HALL_START[part] if plate is None else HALL_HOT[part]*plate
            need(self.backup!='narrow' or self.state=='trimmed','Unmodeled sensor drift')
        def combine(u,t):return math.hypot(noise(u,t)*self.multiplier,self.adc*quantum)
        return quantum,shift,combine(primary,lag),-second,combine(density,slow),slow

    def compute(self):
        step,offset,sa,other,sb,lag=self.params()
        span=ranges.PROF[self.motor]['span']
        a=distribution(offset,sa,step,self.n)
        b=distribution(other,sb,step,self.n)
        p=mismatch(a,b,span,False)
        q=mismatch(a,b,span,True)
        encounter=trip(p,q,2000)
        # Two separate phases in the illustration. Ignore the other stops.
        both=encounter*(2.-encounter)
        # Squaring a tiny nonzero warning probability can underflow.
        # Report no extrapolation beyond the stated 1,000 s range.
        hazard=q+p*(p-q)
        mean=(1.+p-q)/(hazard*RATE) if hazard>1.e-3/RATE else math.inf
        def report(value):return value if value>=1.e-9 else '<1e-9 in model'
        return rounded(dict(motor=self.motor,backup=self.backup,state=self.state,n=self.n,
              multiplier=self.multiplier,lsb_mA=1000*step,bias_mA=1000*offset,
              other_mA=1000*other,primary_frame_mA=1000*std(a),second_frame_mA=1000*std(b),
              q_100Hz_mA=1000*math.sqrt(2./3.*200/RATE)*std(a),
              lag_ns=lag*1.e9,adjacent_corr=math.exp(-1./(self.n*RATE*lag)),
              warning=report(p),instant=report(q),within_100ms_two=report(both),
              mean_s_one=mean if mean<1.e3 else 'outside screen'))


def cases():
    for part in RESISTANCE:
        for detector in ('hall','wide','dual'):
            for state in CONDITION:
                yield Check(part,detector,state)
        if part=='P':yield Check(part,'narrow')
    for n in (6,7,10,14):
        for scale in (.5,1.,1.5,2.):
            for choice in ('hall','dual'):
                if n==7 and scale==1.:continue
                yield Check('P',choice,n=n,multiplier=scale)

def simulate(t,seed=124964,blocks=512):
    # Direct samples with integer ADC codes, two independent phases and
    # 100 ms per trial. Compare the probability of a stop by the last tick.
    generator=np.random.Generator(np.random.PCG64(seed))
    step,offset,sa,other,sb,_=t.params()
    span=np.float32(ranges.PROF[t.motor]['span'])
    def groups(bias,sigma):
        x=generator.normal(bias,sigma,(8,2,2000,t.n))
        return np.rint(x/step).sum(axis=-1).astype(np.float32)*np.float32(step/t.n)
    caught=0
    exceed=0
    need(blocks>0 and blocks%8==0,'Trial count')
    for _ in range(blocks//8):
        x=groups(offset,sa);y=groups(other,sb)
        delta=np.abs(x-y)
        instant=delta>np.float32(1311./32768.)*span+np.abs(y)/8
        warning=delta>np.float32(328./32768.)*span+np.abs(y)/16
        exceed+=int(np.sum(warning))
        instant[:,:,1:]|=warning[:,:,1:]&warning[:,:,:-1]
        caught+=int(instant.any(axis=(1,2)).sum())
    return dict(seed=seed,trials=blocks,stops=caught,over=exceed,
                tested_phase_windows=blocks*4000)


def verify(record=False):
    tests=list(cases())
    rows=[t.compute() for t in tests]
    example=rows[0]
    p=example['within_100ms_two']
    stats=simulate(tests[0])
    n=stats['trials']
    print('Zero input',p,'paired screen',stats,flush=True)
    need(len(rows)==58 and .60<p<.70 and
         abs(stats['stops']/n-p)<5.*math.sqrt(p*(1.-p)/n),'Recheck modeled stop frequency')
    n=stats['tested_phase_windows']
    p=example['warning']
    need(abs(stats['over']/n-p)<5.*math.sqrt(p*(1.-p)/n),'Recheck warning frequency')
    need(rows[6]['backup']=='dual' and rows[6]['warning']=='<1e-9 in model',
         'Recheck candidate')
    report=tab(rows)
    info=dict(report=data_hash(report.encode()),draws=stats,runner=digest(HERE/'quiet.py'),
              readings=digest(HERE/'m4/step.c'),profiles=digest(ranges.stage.PROFILES),
              note='Illustrative white noise over a constant input. Not observed incidence.')
    (WORK/'quiet.csv').write_text(report)
    save(EVIDENCE/'quiet.csv',report,record)
    save(EVIDENCE/'quiet.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
