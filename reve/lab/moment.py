"""Virtual unpowered lever. Each installed path is independent of the calibration code."""
import argparse
from dataclasses import replace,dataclass
import numpy as np
from ..controller import metrology as host
from . import qualify_effort as q
from .qualify_effort import j,m,check,cc,receipt
from .records import EVIDENCE

INPUTS=[*q.INPUTS,q.__file__,host.__file__,'docs/rev-e/MOMENT-TEST.md',
        'reve/reference/moment.tsv',EVIDENCE/'moment-sources.json',EVIDENCE/'fine_selection.json']
METHODS=('paired','undersized','rough','unmarked','gravity','bent','zero','curve',
         'attachment','repair','biased','declared')
TASKS=('P','arm','H')
STEEL=1.-1.2/7950.
CODE=5.e6/128./8388608.
G=9.80665
LENGTH=280.
DURATION=host.WINDOW/7200.


@dataclass(frozen=True)
class Origin:
    scale:float
    empty:float
    error:float
    retention:float
    cubic:float
    bias:float

    def read(self,torque,remanence=0.):
        return self.scale*torque+self.empty+self.bias*(self.cubic*(torque/self.bias)**3+
                                                           self.retention*remanence)


@dataclass(frozen=True)
class Loading:
    center:float       # mm displacement of true origin
    separation:float   # mm under zero force
    arm_error:float    # independent effective contact movement per point, mm
    gravity:float      # local acceleration
    force:float        # effective N
    pitch:float        # initial angle in radians
    height:float       # mm on edge
    offset:float       # torque from lever imbalance
    slip:float         # mm correlation with sign
    new_zero:float     # offset in service following calibration
    tilt:float         # extra slope common to sign of load
    spring:float       # effective material modulus in N/mm²


def distance(x,u:Loading):
    # Uniform cantilever, point load at x mm. Integrate horizontal
    # projection along an approximation of the bent neutral line.
    # Local angle change = end slope times 2s-s² on normalized arc [0,1].
    I=20.*u.height**3/12.
    bend=x*abs(x)*u.force/(2.*u.spring*I)
    check(np.max(abs(bend))<.18,'beam beyond selected angle')
    theta=u.pitch-u.tilt*np.sign(x)
    a=theta-bend*(1.-.25*(1.+np.sqrt(3./5.))**2)
    b=theta-.75*bend
    c=theta-bend*(1.-.25*(1.-np.sqrt(3./5.))**2)
    return x*(5.*np.cos(a)+8.*np.cos(b)+5.*np.cos(c))/18.,bend


def stage(s,kind,lot,index,k=0):
    check(kind in METHODS,'unknown fixture')
    b=s.bias_scale
    task=s.task
    draw=m.cohort.rng(lot,index,'assembly',65100+k)
    def vary(mag):return draw.uniform(-mag,mag)
    wt={'P':.2,'arm':2.,'H':(2. if kind=='undersized' else 10.)}[task]
    t=kind in ('rough','unmarked')
    ref=t or kind=='gravity'
    gravity=G*(1.+vary(.0027))
    known=gravity*(1.+vary(.00005))
    weight_error=vary(.005 if t else .00005)
    force=wt*gravity*STEEL*(1.+weight_error)
    w=wt*(G if ref else known*STEEL)
    spans=.5 if t else .03
    end=.2 if t else .01
    slope=np.deg2rad(2. if t else .5)
    thick=10.
    # Choose a different thin section for each nominal load. The
    # slope formula is only a screening model, including for the thin arm.
    if kind=='bent':thick=dict(P=1.4,arm=3.,H=4.75)[task]
    shift=vary(1.2)
    pitch=vary(slope)
    movement=vary(.35)
    zero=vary(.002)*b
    preload=vary(.06)*b
    spring=69000.*(1.+vary(.04))
    retention=.0016 if kind=='zero' else 0.
    cubic=.001 if kind=='curve' else 0.
    changed=zero if kind=='repair' else 0.
    sensor=Origin(s.gain,s.zero,s.noise/j.SENSOR[task][1],retention,cubic,b)
    u=Loading(shift,LENGTH+vary(spans),end,gravity,force,pitch,thick,preload,
         movement if kind=='attachment' else 0.,changed,
         np.deg2rad(.10) if kind=='bent' else 0.,spring)
    if kind in ('biased','declared'):
        u=replace(u,force=force*1.004)
    error_force=.008 if kind=='rough' else (.0042 if kind=='declared' else .00011)
    error_span=.90 if kind=='rough' else .05
    # Deliberately retain understated declarations in corrupt cases.
    ref=host.Reference(w,LENGTH,error_force,error_span,.001 if kind=='rough' else .00007,
                         b,replace(s,condition='small').tone,True,True)
    return sensor,u,ref


def generate(s,t,u,lot,index,k=0):
    draw=m.cohort.rng(lot,index,'observer',65100+k)
    pose=np.asarray(host.LEVELS)
    # Fixed effective points with a repeatability term added on each use.
    slots=draw.uniform(-.8,.8,5)[(2.*pose+2).astype(int)]
    slip=np.sign(pose)*u.slip
    x=.5*u.separation*pose-u.center+slip+(slots+draw.uniform(-.2,.2,len(pose)))*u.arm_error
    horizontal,bend=distance(x,u)
    duty=(pose!=0.)*horizontal*.001*u.force
    # A small, constant unbalanced bar is tared with the bar installed.
    truth=u.offset+duty
    prior=np.r_[0.,np.sign(pose[:-1])]
    memory=np.where(pose==0.,prior,0.)
    a=t.read(truth,memory)
    all_means=np.r_[t.empty,a,t.read(0.,-1.)]
    v=all_means[:,None]+draw.normal(0.,t.error,(len(a)+2,host.WINDOW))
    # Input quantization of the previous strain channel, after settling.
    qcode=CODE/j.SENSOR[s.task][1]
    measured=np.round(v/qcode)*qcode
    check(abs(measured).max()<j.SENSOR[s.task][0],'reference exceeds rated input')
    read=host.Readback(measured[0],measured[1:-1],measured[-1],host.LEVELS,True,True)
    return read,dict(arm_max_mm=max(abs(x)),
             max_deg=float(np.rad2deg(max(abs(bend)))),low_Nm=min(truth),high_Nm=max(truth))


def installation(s,kind,lot,index,k=0):
    a,u,ref=stage(s,kind,lot,index,k)
    read,geom=generate(s,a,u,lot,index,k)
    # Never send geom, the physical lever, the installed gain, the service
    # change, the identification seeds or proof readings to host.fit.
    g=host.fit(ref,read)
    return g,a,u,ref,read,geom


def ambiguity(bias,reference):
    # Smooth monotonic counterexample on the interval of interest.
    # Odd response has the same output at zero, +/-half and +/-one.
    limit=max(bias,reference)
    def curve(x):
        return x+.015*x*((x/limit)**2-(reference/limit)**2)*(
                                  (x/limit)**2-(reference/(2.*limit))**2)
    domain=np.linspace(-limit,limit,401)
    samples=reference*np.array(host.LEVELS)
    check(np.all(np.diff(curve(domain))>0.) and
          np.max(abs(curve(samples)-samples))<1.e-12,'indistinguishable reference')
    return abs(curve(bias)-bias)


def compare(s,kind,lot,index,k=0):
    g,a,u,ref,_,geo=installation(s,kind,lot,index,k)
    x=ref.expected_bias
    def criterion(q):
        raw=a.read(q,-1.)+u.new_zero
        return abs((raw-g.zero)/g.slope-q)
    def worst(kind):
        # Error in actual reaction if this sensor reading were held
        # exactly at the requested value, both directions. Include
        # remaining hysteresis and offset after removal and refitting.
        weight=g.single if kind=='single' else g.slope if kind=='pair' else 1.
        zero=g.zero if kind!='unchanged' else 0.
        req=weight*np.array([x,-x])+zero
        worst=0.
        for state in (-1.,1.):
            r=(req-u.new_zero-a.empty-x*state*a.retention)/a.scale
            for _ in range(6):
                error=a.read(r,state)+u.new_zero-req
                deriv=a.scale+3.*a.cubic*(r/x)**2
                r-=error/deriv
            check(np.max(abs(a.read(r,state)+u.new_zero-req))<1.e-10,'inverse')
            worst=max(worst,float(np.max(abs(abs(r)-x))))
        return worst/ref.change*np.sqrt(2)*100.
    paired=worst('pair')
    half=worst('single')
    typical=worst('unchanged')
    return dict(task=s.task,index=index,method=kind,shift_mm=u.center,
              center_mm=g.displacement_mm,position_mm=u.separation,known_weight_N=ref.weight_N,
              actual_N=u.force,true_gain=s.gain,slope=g.slope,error_slope=g.slope-s.gain,
              positive=g.single,odd=g.observed_difference,sigma=g.estimated_noise,drift=g.zero_change,
              usable=int(not g.issues),alert=' '.join(g.issues),reference=g.reference,
              uncertainty=g.allowance,unchanged=typical,one=half,pair=paired,
              absolute_pct=100.*criterion(x)/x,**geo)


def series(rows,field,p):
    return float(np.quantile([r[field] for r in rows],p))


def assess(rows):
    for tag,g in cc.group(rows,['task','method']):
        def count(k):return sum(v[k]<=50. for v in g)
        yield dict(**tag,n=len(g),suggested=sum(v['usable'] for v in g),
                 fail=sum(v['usable'] and v['pair']>50. for v in g),
                 lost=sum(not v['usable'] and v['pair']<=50. for v in g),
                 none=count('unchanged'),single=count('one'),paired=count('pair'),
                 p95prior=series(g,'unchanged',.95),p95single=series(g,'one',.95),
                 p95pair=series(g,'pair',.95),p95shift=series(g,'absolute_pct',.95),
                 p95bound=series(g,'uncertainty',.95),peak_tilt=max(v['max_deg'] for v in g))


def exercise(i,task):
    raw=m.cohort.rng('challenge',i,'electronics',65060+TASKS.index(task))
    base=j.Setting(task,condition='small')
    s=replace(base,zero=base.bias_scale*raw.uniform(-.00035,.00035),
                 gain=raw.uniform(.999,1.001),noise=raw.uniform(.25,.50))
    return [compare(s,h,'challenge',i,TASKS.index(task)) for h in METHODS
            if h!='undersized' or task=='H']


def run(record=False):
    rows=[];blind=[]
    for k in TASKS:
        for i in range(8800,8928):
            rows.extend(exercise(i,k))
        for item in ('paired','undersized') if k=='H' else ('paired',):
            ref=next(z['reference'] for z in rows if z['method']==item and z['task']==k)
            s=j.Setting(k,condition='small')
            d=ambiguity(s.bias,ref)
            blind.append(dict(task=k,method=item,reference_Nm=ref,bias_Nm=s.bias,tone_Nm=s.tone,
                same_stops=5,disagreement_Nm=d,points_pct=100.*np.sqrt(2.)*d/s.tone))
    out=cc.write('moment',[('static',rows,True),('risk',list(assess(rows)),False),
                            ('alias',blind,False)],record)
    receipt('moment',INPUTS,dict(tests=len(rows),stops=len(host.LEVELS)+2,seconds=DURATION),record,out)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
