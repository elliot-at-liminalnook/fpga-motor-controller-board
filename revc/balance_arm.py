"""Counterbalancing a shoulder and elbow can save current and also lift a released load.

Two ideal zero-free-length springs with reference directions fixed to the
robot body. This model grants no power-off holding or safety qualification.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import math

from . import limb_budget as lb
from .held import HERE,EVIDENCE,ROOT,digest,canonical,data_hash,need
from .baseline import rounded,tab,save

SOURCE = 'https://pagesperso.ls2n.fr/~briot-s/PubliConf/BriotArakelian_IFToMM2015.pdf'
SHA = '374afe2e92afaba95e93a69aedc30c2bdb2a37b5d0360e6cbd8e44e07dd064f9'
JOBS = ('region','local')
PROFILES = ((.16,.10),(.12,.08))  # moving anchor radius and upright anchor height, m
LOADS = (0.,.5)
K = (.08*12,.05*8)
ETA = (.9,.8)
GEAR = tuple(a*b for a,b in zip(K,ETA,strict=True))
WINDING = (.039,.100)


@dataclass(frozen=True)
class Device:
    layout:str='region'
    added:float=1.   # × allowance of 200 g at elbow, 50 g at tip
    ratio:float=1.   # fraction of empty horizontal moments
    high:float=0.   # fractional shoulder spring error
    low:float=0.    # fractional elbow spring error
    rest:float=0.   # positive unstretched length, m
    def __post_init__(self):
        need(self.layout in JOBS and 0.<=self.added<=5. and 0.<=self.ratio<=2. and
             -1.<=self.high<=1. and -1.<=self.low<=1. and 0.<=self.rest<=.1,'Balance settings')

    def arm(self,payload=0.):
        need(payload>=0.,'Positive payload')
        return lb.Arm(self.layout,fingers=4,backup_kg=.30+.20*self.added,payload=.05*self.added+payload)

    def gravity(self,payload=0.):
        m = moments(self.arm(payload))
        return m['shoulder_Nm']-m['elbow_Nm'],m['elbow_Nm']

    @property
    def strength(self):
        a,b = self.gravity()
        return a*self.ratio*(1.+self.high),b*self.ratio*(1.+self.low)

    def geometry(self,payload=0.,pitch=0.):
        return Model(self.arm(payload),self.strength,self.rest,math.radians(pitch))


@lru_cache(maxsize=64)
def moments(arm):
    return lb.model(arm)


def spring(x,moment,anchors,rest):
    """Torque about absolute angle, potential energy, length and tension."""
    a,b = anchors
    length = math.sqrt(a*a+b*b-2.*a*b*math.sin(x))
    extension = max(0.,length-rest)
    k = moment/(a*b)
    force = k*extension
    return a*b*force/length*math.cos(x),.5*force*extension,length,force


@dataclass(frozen=True)
class Model:
    arm:lb.Arm
    target:tuple
    rest:float
    pitch:float

    def plant(self):
        return dynamics(self)

    def elastic(self,x,y):
        return spring(x,self.target[0],PROFILES[0],self.rest),spring(x+y,self.target[1],PROFILES[1],self.rest)

    def residual(self,x,y):
        m = self.plant()
        i,j = self.elastic(x,y)
        elbow = m[4]*math.cos(x+y+self.pitch)-j[0]
        return m[3]*math.cos(x+self.pitch)-i[0]+elbow,elbow

    def torque(self,x,y,u=0.,v=0.,du=0.,dv=0.):
        a,b,d,left,right,c = self.plant()
        shift = c*(1.-math.cos(y))
        h,e = self.residual(x,y)
        z = c*math.sin(y)
        return ((a-2.*shift)*du+(b-shift)*dv+h-z*v*(2.*u+v),
                (b-shift)*du+d*dv+e+z*u*u)

    def energy(self,x,y,u,v):
        a,b,d,left,right,c = self.plant()
        shift = c*(1.-math.cos(y))
        i,j = self.elastic(x,y)
        kinetic = .5*((a-2.*shift)*u*u+2.*(b-shift)*u*v+d*v*v)
        potential = left*math.sin(x+self.pitch)+right*math.sin(x+y+self.pitch)+i[1]+j[1]
        return kinetic+potential

    def derivative(self,x,y,u,v):
        a,b,d,left,right,c = self.plant()
        shift = c*(1.-math.cos(y))
        a -= 2.*shift
        b -= shift
        i,j = self.elastic(x,y)
        z = c*math.sin(y)
        right = right*math.cos(x+y+self.pitch)-j[0]
        h = -left*math.cos(x+self.pitch)+i[0]-right+z*v*(2.*u+v)
        e = -right-z*u*u
        det = a*d-b*b
        need(det>0.,'Inconsistent inertias')
        return u,v,(d*h-b*e)/det,(a*e-b*h)/det


@lru_cache(maxsize=128)
def dynamics(model):
    m = moments(model.arm)
    return (m['HH'],m['HE'],m['EE'],m['shoulder_Nm']-m['elbow_Nm'],m['elbow_Nm'],
            model.arm.upper*m['elbow_Nm']/lb.G)


def limit(g,r,theta):
    # Amplitude of g cos(x + tilt) - r cos(x). This form avoids cancellation.
    return math.hypot(g*math.sin(theta),g*math.cos(theta)-r)


def maximum(d,pitch):
    """Exact per-joint maximum over independent angles and endpoint uncertainties."""
    need(0.<=pitch<=180. and d.rest==d.high==d.low==0.,'Ideal spring interval only')
    theta = math.radians(pitch)
    result = [0.,0.]
    for payload in LOADS:
        z = [max(limit(g,r*factor,theta) for factor in (.9,1.1))
             for g,r in zip(d.gravity(payload),d.strength,strict=True)]
        result = [max(a,b) for a,b in zip(result,(sum(z),z[1]),strict=True)]
    return result


def across(layout):
    for tilt in (0.,10.,20.,30.,45.,60.,90.):
        best = (math.inf,)
        for j in range(151):
            unit = Device(layout,ratio=j*.01)
            h,e = maximum(unit,tilt)
            # Minimize the larger share of the respective continuous examples.
            merit = max(h/(30.*GEAR[0]),e/(10.*GEAR[1]))
            best = min(best,(merit,j,h,e))
        peak,n,h,e = best
        plain = maximum(Device(layout,0.,0.),tilt)
        full = maximum(Device(layout),tilt)
        yield rounded(dict(layout=layout,tilt_deg=tilt,no_assist_H_Nm=plain[0],
            no_assist_elbow_Nm=plain[1],full_H_Nm=full[0],full_elbow_Nm=full[1],
            ratio=n*.01,worst_H_Nm=h,worst_elbow_Nm=e,H_A=h/GEAR[0],elbow_A=e/GEAR[1],
            fraction=peak,unassisted_fraction=max(plain[0]/(30.*GEAR[0]),plain[1]/(10.*GEAR[1]))))


def operating(d):
    for payload,pitch in product(LOADS,(0.,30.)):
        m = d.geometry(payload,pitch)
        right = m.residual(0.,0.)
        lift = m.torque(0.,0.,du=49.,dv=25.)
        still = [z/k for z,k in zip(right,K,strict=True)]
        heat = sum(1.5*r*i*i for i,r in zip(still,WINDING,strict=True))
        en = m.elastic(0.,0.)
        yield rounded(dict(layout=d.layout,ratio=d.ratio,extra_g=d.added*250.,free_mm=d.rest*1000.,
            payload_kg=payload,pitch_deg=pitch,H_hold_A=still[0],elbow_hold_A=still[1],copper_W=heat,
            H_lift_A=lift[0]/GEAR[0],elbow_lift_A=lift[1]/GEAR[1],spring_J=en[0][1]+en[1][1],
            shoulder_N=en[0][3],forearm_N=en[1][3]))


def weight(layout,a,b):
    # Balance the forearm first. The added weight also increases the
    # gravity moment of the upper arm by m*g*l.
    base = Device(layout,0.,0.)
    model = base.geometry()
    x,y = base.gravity()
    l = model.arm.upper
    m = y/(lb.G*b)
    n = (x/lb.G+m*l)/a
    i,j = model.torque(0.,0.,du=49.,dv=25.)
    i -= x+y
    j -= y
    i += (a*a*n+m*(l-b)**2)*49.-m*b*(l-b)*25.
    j += m*b*b*25.-m*b*(l-b)*49.
    return rounded(dict(layout=layout,back_m=a,forearm_m=b,shoulder_kg=n,elbow_kg=m,
             total_kg=n+m,HH_add=n*a*a+m*(l-b)**2,HE_add=-m*b*(l-b),EE_add=m*b*b,
             H_lift_A=i/GEAR[0],elbow_lift_A=j/GEAR[1]))

def drift(machine,start,dt,stop=.05):
    """Free motion from release, absent motor torque, friction and brake response."""
    initial = machine.energy(*start)
    state = start
    peak = 0.
    worst = 0.
    def z(q):
        return machine.arm.upper*math.sin(q[0]+machine.pitch)+(machine.arm.reach-machine.arm.upper)*math.sin(
            q[0]+q[1]+machine.pitch)
    def offset(k,scale):
        return tuple(x+scale*v for x,v in zip(state,k,strict=True))
    for i in range(round(stop/dt)):
        a = machine.derivative(*state)
        b = machine.derivative(*offset(a,dt/2.))
        c = machine.derivative(*offset(b,dt/2.))
        d = machine.derivative(*offset(c,dt))
        state = offset(tuple((w+2.*x+2.*y+v)/6. for w,x,y,v in zip(a,b,c,d,strict=True)),dt)
        peak = max(peak,abs(z(state)-z(start)))
        worst = max(worst,abs(machine.energy(*state)-initial))
    return dict(dz_mm=(z(state)-z(start))*1000.,peak_mm=peak*1000.,
                H_deg=math.degrees(state[0]-start[0]),elbow_deg=math.degrees(state[1]-start[1]),
                H_rad_s=state[2],elbow_rad_s=state[3],residual_J=worst)


def releases(layout):
    start = (0.,0.,0.,0.)
    d = Device(layout)
    q = 1.23
    events = [('none',Device(layout,0.,0.),0.,0.,start),('level',d,0.,0.,start),
              ('payload',d,.5,0.,start),('tilted',d,0.,30.,start),
              ('lighter',replace(d,ratio=q),0.,0.,start),
              ('over',replace(d,high=.1,low=.1),0.,0.,start),
              ('under',replace(d,high=-.1,low=-.1),0.,0.,start),
              ('mismatch',replace(d,high=.1,low=-.1),0.,0.,start),
              ('shoulder_lost',replace(d,high=-1.),0.,0.,start),
              ('elbow_lost',replace(d,low=-1.),0.,0.,start),
              ('rest_length',replace(d,rest=.01),0.,0.,start),
              ('moving',d,0.,0.,(0.,0.,1.5,.75)),
              ('bent',d,.5,30.,(-.6,1.2,0.,0.))]
    for label,balancer,load,pitch,initial in events:
        machine = balancer.geometry(load,pitch)
        fine = drift(machine,initial,.0001)
        coarse = drift(machine,initial,.0002)
        delta = abs(coarse['dz_mm']-fine['dz_mm'])
        need(delta<1.e-6 and max(fine['residual_J'],coarse['residual_J'])<1.e-8,
             'Unresolved free release '+label)
        yield rounded(dict(layout=layout,event=label,payload_kg=load,pitch_deg=pitch,**fine,delta_mm=delta))


def verify(record=False,local=False):
    if local:
        need(digest(ROOT/'docs/datasheets/revc/briot2015.pdf')==SHA,'Gravity reference PDF')
    working = []
    for layout in JOBS:
        for count,scale,rest in ((0.,0.,0.),(1.,.75,0.),(1.,1.,0.),(1.,1.23,0.),(2.,1.,0.),(1.,1.,.01)):
            working.extend(operating(Device(layout,count,scale,rest=rest)))
    sets = {'conditions':working,
            'bounds':[row for layout in JOBS for row in across(layout)],
            'motion':[row for layout in JOBS for row in releases(layout)],
            'weight':[weight(k,a,b) for k,a,b in product(JOBS,(.1,.2),(.1,.16))]}
    note = dict(method=SOURCE,sha256=SHA,section='II C.1 and C.2, p. 3, Fig. 2',
           inputs={p:digest(HERE/p) for p in ('balance_arm.py','limb_budget.py','evidence/limb-budget.json')},
           files={})
    for name,rows in sets.items():
        out = tab(rows)
        note['files'][name] = dict(rows=len(rows),sha256=data_hash(out.encode()))
        save(EVIDENCE/('balance-arm-'+name+'.csv'),out,record)
    save(EVIDENCE/'balance-arm.json',canonical(note),record)
    print(len(working),'loads,',len(sets['bounds']),'angle bounds,',len(sets['motion']),'free releases')


if __name__=='__main__':
    flags = argparse.ArgumentParser(description=__doc__)
    flags.add_argument('--record',action='store_true')
    flags.add_argument('--local',action='store_true')
    verify(**vars(flags.parse_args()))
