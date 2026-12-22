"""A marked-turn calibration fixture and separate simulated Hall and count hardware."""
from dataclasses import dataclass,replace
import numpy as np
from ..controller import sectors,coast,identify
from . import balance as b,openrotor as p,cohort
from .records import check
TAU=np.pi*2
CPR=3200
RAD=b.RAD
INPUTS=[*p.INPUTS,*b.INPUTS,sectors.__file__,__file__,b.__file__,
       'docs/rev-e/WHEEL-COUNT-TEST.md','reve/evidence/motor_docs-sources.json',
       'reve/evidence/systems-sources.json','reve/evidence/position-sources.json']


@dataclass(frozen=True)
class Rotor:
    drive:p.Device
    bias:float
    initial:float
    code:tuple
    edge:tuple
    band:tuple
    delta:float=.0
    distortion:float=.0008
    def counts(self,position):
        # Free-running quadrature, signed pins. Subtract the starting count
        # only inside the angle and motion consumers.
        d=position-self.initial
        q=(d+self.distortion*np.sin(4.*d+.41))*CPR/TAU+self.bias
        return self.drive.sensor.sign*np.rint(q).astype(np.int64)
    def electrical(self,position):
        m=self.drive.machine
        return m.order*m.axis(position)
    def hall(self,position,direction):
        edge=np.asarray(self.edge)+direction*np.asarray(self.band)
        a=self.electrical(position)-self.delta
        j=np.searchsorted(edge,np.remainder(a-edge[0],TAU)+edge[0],side='right')-1
        return np.array(self.code)[j]


def fixture(lot,i):
    drive=p.setup('BW','core','local',lot,i)
    random=cohort.rng(lot,i,'assembly',81321)
    placement=random.uniform(-np.pi,np.pi)
    edges=placement+np.arange(6)*TAU/6+random.uniform(-4.,4.,6)*RAD
    band=random.uniform(.3,1.5,6)*RAD
    words=np.roll([1,5,4,6,2,3],random.integers(6))[::int(random.choice([-1,1]))]
    initial=cohort.rng(lot,i,'electronics',35002).uniform(0.,TAU)
    return Rotor(drive,b.sample(lot,i).encoder_bias,float(initial),tuple(map(int,words)),
                 tuple(edges),tuple(band))


def acquire(rotor,lot,index,j,speed,condition='nominal',rate=4000):
    """An independent DAQ with bipolar line voltage taps. There is no AS5047 input."""
    d=rotor.drive
    g=cohort.rng(lot,index,'noise',8300+j)
    time=np.arange(round(rate*TAU/abs(speed))+1)/rate
    path=p.trajectory(time[-1],speed,cohort.rng(lot,index,'task',8300+j),'plain')
    voltage,omega=path(time-d.delay)
    phase=d.machine.coefficient(voltage)*omega[:,None]
    lines=phase-np.roll(phase,-1,axis=1)
    recorded=p.digitize(lines,d.interface,d.scale,d.offset,g)
    quiet=p.digitize(np.zeros((128,3)),d.interface,d.scale,d.offset,g)
    sign=1 if speed>0 else -1
    position=path(time-1.e-6)[0]
    raw=rotor.counts(position)
    # The mark is independent. Synchronization at the beginning of
    # calibration does not persist through arbitrary later startups.
    relative=raw-raw[0]
    words=rotor.hall(path(time-6.e-6)[0],sign)
    if condition=='missing' and j==0:words[242]=0
    if condition=='cut' and j==4:words[150:]=words[149]
    if condition=='phase' and j==5:recorded[:]= -recorded[:,[2,1,0]]
    if condition=='inverted' and j==5:relative*=-1
    if condition=='wrong':relative=relative//2
    if condition=='creep' and j>=4:
        words=replace(rotor,delta=.18).hall(position,sign)
    if condition=='polarity':recorded=-recorded;quiet=-quiet
    check(condition in ('missing','cut','phase','inverted','wrong','creep','polarity','nominal'),
          'Hall fixture')
    word=np.asarray(np.rint(relative*(65536./CPR)),dtype=np.int64)&65535
    turn=coast.Turn(d.case.label,sign,1./rate,word,recorded,quiet,True,j)
    return turn,words


def calibration(rotor,lot,index,condition='nominal'):
    rows=[acquire(rotor,lot,index,j,speed,condition) for j,speed in enumerate(p.SCHEDULE)]
    return sectors.assess(rows[:4],rows[4:],rotor.drive.case)


def grid(rotor,fit,direction,steps=8192):
    theta=(np.arange(steps)+.25)*TAU/steps
    sign=fit.trained.phase_sign
    code=rotor.hall(theta,direction)
    m=rotor.drive.machine
    actual=m.axis(theta)
    initial=np.array([fit.center[fit.word.index(x)] for x in code])
    error=sectors.difference(initial,sign*actual)
    # Fraction of nominal torque from a unit current vector, including
    # the independent non-sinusoidal phase linkage gradients.
    voltage=m.coefficient(theta)
    target=initial*sign
    contribution=np.cos(target[:,None]+np.array([0.,-TAU/3.,TAU/3.]))
    value=(contribution*voltage).sum(axis=1)/m.K
    return dict(steps=steps,p95_deg=float(np.quantile(abs(error),.95)/RAD),
           peak_deg=float(max(abs(error))/RAD),rms_deg=float(np.mean(error**2)**.5/RAD),
           fundamental=float(min(np.cos(error))),worst=float(min(value)),
           above=float(max(value)),wrong=int(np.sum(value<=0.)),weak=int(np.sum(value<.80)))


def exercise():
    for i in range(8100,8108):
        r=fixture('development',i)
        try:
            fit=calibration(r,'development',i)
            print(i,fit.trained.m,round(fit.error/RAD,2),grid(r,fit,1))
        except identify.Refusal as ex:print(i,str(ex))


if __name__=='__main__':exercise()
