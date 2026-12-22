"""Manufactured counter observations. The true shaft is used only in the experiment."""
from dataclasses import dataclass
import numpy as np
from . import alarm_confirm as orig,rating,travel
from ..controller import disc_zero as reg

d=orig.d
p=d.c.p
check=d.check
T=p.T
DEG=np.pi/180
FAMILIES=('HEDS','K','KK','P','PP','capacitive')
INPUTS=[*orig.INPUTS,*travel.INPUTS,orig.__file__,rating.__file__,reg.__file__,__file__,
        'reve/reference/reflect.tsv',orig.EVIDENCE/'reflect-sources.json','docs/rev-e/DISC-TEST.md']


def intervals(a,b,delta):
    """Phase error is at pulse centers. Check ordering even at the wrap."""
    v=np.array([-.5*a,.25+delta-.5*b,.5*a,.25+delta+.5*b])
    if np.min(np.diff(np.r_[v,v[0]+1]))<=0:raise ValueError('phase order')
    return v


def count(angle,cycles,boundaries):
    """Signed cumulative quadrature count. Never alias across multiple edges."""
    scaled=angle*(cycles/T)-boundaries[0]
    whole=np.floor(scaled)
    part=np.searchsorted(boundaries[1:]-boundaries[0],scaled-whole,side='right')
    return whole.astype(np.int64)*4+part


def shift(theta,error,phase):
    """Exact ray in coordinates of the rotating artwork."""
    a=theta+phase
    return np.arctan2(error*np.sin(a),1.-error*np.cos(a))


@dataclass(frozen=True)
class Reader:
    radius:float
    phase:float
    delay:float
    boundaries:np.ndarray
    amplitude:float

    def sample(self,geometry,move,t,slip=0.):
        x,vel=move(t-self.delay)
        angle=x+slip-self.phase
        if self.radius:
            angle=angle+shift(angle,geometry.e/self.radius,geometry.bearing)
        else:
            # An explicit acceleration-lag surrogate. No claim on the AMT ASIC.
            angle=angle+vel*self.delay+self.amplitude*np.sin(x+geometry.bearing)
        return count(angle,geometry.cycles,self.boundaries)


@dataclass(frozen=True)
class Optic:
    name:str
    e:float
    bearing:float
    cycles:int
    heads:tuple
    jitter:float

    @property
    def edges(self):return self.cycles*4*len(self.heads)

    def observe(self,move,t,slip=0.):
        return [h.sample(self,move,t,slip) for h in self.heads]

    def limit(self):
        if self.name=='capacitive':return 7500.
        return 30_000.*60./self.cycles*min(1.-self.e/h.radius for h in self.heads)


def device(x,name):
    rand=p.rng(x.lot,x.index,'assembly',67190+list(d.c.DUTY).index(x.b.motor))
    a=rand.uniform
    e=a(.05,.30)
    beta=a(0,T)
    angle=a(0,T)
    repeat=a(-.02,.02)*DEG
    if name=='capacitive':
        h=Reader(0.,angle,a(25,250)*1.e-6,intervals(a(.49,.51),a(.49,.51),0.),a(.12,.25)*DEG)
        return Optic(name,0.,beta,2048,(h,),repeat)
    check(name in FAMILIES and name!='HEDS','reflective family')
    k=name[0]=='K'
    heads=[]
    for j in range(len(name)):
        da,db=(15,25) if k else (16,16)
        widths=intervals(.5+a(-da,da)/360.,.5+a(-db,db)/360.,a(-12,12)/360.)
        center=angle+j*(np.pi+a(-.006,.006))
        heads.append(Reader(a(10.94,11.06),center,a(.4,2.)*1.e-6,widths,0.))
    return Optic(name,e,beta,204 if k else 408,tuple(heads),repeat)


def turn(x,disc):
    """One marked positive mechanical turn. Only observed counts and voltages leave this function."""
    t=np.arange(16385)*T/16384/5.
    def move(u):
        return 5.*u+.1*np.sin(5.*u),5.*(1.+.1*np.cos(5.*u))
    dev=x.d.plant
    theta,speed=move(t-dev.delay)
    generated=dev.machine.coefficient(theta)*speed[:,None]
    line=generated-np.roll(generated,-1,axis=1)
    hw=p.READS['local']
    rand=p.rng(x.lot,x.index,'calibration',23488+list(d.c.DUTY).index(x.b.motor))
    gain=1+rand.uniform(-hw.gain,hw.gain,3)
    offset=rand.uniform(-hw.offset,hw.offset,3)
    measured=p.digitize(line,hw,gain,offset,rand)
    dark=p.digitize(np.zeros((128,3)),hw,gain,offset,rand)
    return sum(disc.observe(move,t)),measured,dark


def indexed(x,name,pairs):
    disc=device(x,name)
    try:model=reg.register(disc.edges,*turn(x,disc),pairs)
    except ValueError as exc:return disc,None,str(exc)
    return disc,model,''


def trace(t,disc):
    x=t.row.nominal
    time=(np.arange(t.log['inputs'])-.5)*d.sc.SLOT
    slip=(1.5*DEG if t.episode=='moved' else 0.)+disc.jitter
    def move(u):return d.pos.sweep(x.b,u)
    records=disc.observe(move,time,slip)
    if t.episode in ('lost_optical','shared_angle'):
        for h in records:h[t.at:]=h[t.at-1]
    return records,move(time)[0]


def tolerances(cycles):
    pitch=11*T/cycles
    return dict(cycles=cycles,pitch_um=1000*pitch,thin_um=1000*pitch*(.5-.9/1.9),
        thick_um=1000*pitch*(1.1/2.1-.5),pixels_at_1200dpi=pitch*1200/25.4,
        max_rpm=60*30000/cycles)
