"""Conditional mass, acceleration and payload comparison for a horizontal two-link arm.

All lengths, grouping and placements are examples. Preserve the total installed
bill separately. The rigid point-mass equations do not simulate an actual limb.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import math

from . import catch_path as c, robot_bill as b
from .held import HERE,EVIDENCE,digest,need,canonical,data_hash
from .baseline import rounded,save,tab

G = 9.80665
FAMILY = ('region','central-mcu','local','buy')
ITEMS = b.e.INSTALL
JOBS = ('H','arm','P')


def grams(item):
    return float(ITEMS[item]['grams'])


@dataclass(frozen=True)
class Kit:
    motor:float
    brakes:float
    sensors:float
    mating:float
    controller:float
    cooler:float
    converter:float
    hardware:float
    phase:float
    length:float
    feed:float
    reach:float

    @property
    def end(self):
        return self.motor+self.brakes+self.sensors+self.mating

    @property
    def node(self):
        return self.controller+self.cooler+self.converter+self.hardware

    @property
    def total(self):
        return self.end+self.node+self.phase+self.feed


@lru_cache(maxsize=24)
def kit(name,job):
    """Allocate each end of a branch once. All masses are in grams."""
    need(name in FAMILY and job in JOBS,'Branch job')
    s = b.Robot(name)
    w = b.wiring(s)
    motor = grams('base '+job)
    sensors = grams('load '+job)+grams('position')
    brakes = 0. if job=='P' else s.brake(job)['mass_g']
    engine = s.plan.engine(job)
    purchased = engine in b.w.DRIVE_MARKET
    boards,_,complete = b.w.manufacture(s,1)
    board, = [q['installed_g'] for q in boards if q['board']==job+'-'+engine]
    fan = plate = finished = 0.
    if purchased:
        market = {q['product']:q['each_g'] for q in complete}
        finished = market[b.w.DRIVE_MARKET[engine]]
        if s.cooler(job)!='none':
            fan = market[b.w.FANS[s.cooler(job)]]
    else:
        plate = grams('plate '+job)
    supported = int(job!='P')
    controller = board+finished+supported*b.price(s)['secondary_board_g']/16.
    hardware = (1.+int(purchased)+supported)*grams('attachment')
    # One motor connector at each end. Assign one DC connector at the
    # card, the other at the fixed hub. Divide connector sets equally.
    ends = grams('motor pair')+.5*(1.+supported)*grams('signal ends')
    hardware += ends+grams('DC pair')
    release = 2.*supported*grams('release converter')
    edges = [(q,d) for k,q,d in zip(w.setting.jobs,w.phases,w.dc[-s.axes:],strict=True)
             if b.ip.h.LABEL[k]==job]
    need(len(edges)==8 and len({(q.grams,d.length) for q,d in edges})==1,'Common branch size')
    q,d = edges[0]
    phase = q.grams+q.length*(grams('sensor loom')+2.*supported*grams('coil lead'))
    feed = sum(t.grams for _,t in edges)/8.+d.length*grams('safety pair')
    feed += (d.length if s.plan.layout.startswith('local') else .15)*grams('motion pair')
    return Kit(motor,brakes,sensors,ends,controller,plate+fan,release,hardware,phase,q.length,feed,d.length)


def reconcile(name):
    """Everything except the three kinds of branch stays at the fixed hub."""
    s = b.Robot(name)
    units = b.price(s)
    w = b.wiring(s)
    old = replace(s,paired=False,extra_W=0.)
    shared = sum(r['grams'] for r in b.e.services(old)
                 if r['area']=='links' or (r['area']=='infrastructure' and r['item']!='release converter')
                 or r['item'] in ('host','main ends','regional ends','industrial patch','data ends'))
    shared += units['cell_g']+sum(q.grams for q in w.dc[:-s.axes])
    shared += grams('DC pair')*s.axes
    # Separate uplink and frame support at each regional hub.
    extra = w.dc[1].length*grams('safety pair')*6 if s.plan.shared else 0.
    shared += extra+6.*(grams('attachment')+b.w.gateway(s).estimate(b.e.SETTING)['installed_g'])
    branches = sum(kit(name,k).total*8 for k in JOBS)
    need(abs(shared+branches-units['subtotal_g'])<1.e-6, 'Installed mass reconciliation')
    return dict(name=name,shared_g=shared,branches_g=branches,total_g=units['subtotal_g'])


@dataclass(frozen=True)
class Arm:
    name:str='region'
    upper:float=.24
    reach:float=.40
    fingers:int=1
    linear:float=1. # kg per metre of structure
    backup_kg:float=.30 # independent transmission at the elbow
    payload:float=0.
    card_floor:float=0.
    distal_slack:bool=False

    def __post_init__(self):
        need(self.name in FAMILY and 0.<self.upper<self.reach and self.fingers in (1,2,3,4) and
             min(self.linear,self.backup_kg,self.payload,self.card_floor)>=0. and
             (self.name=='region' or self.card_floor==0.),'Arm inputs')
        for k,x in [('arm',self.upper),('P',self.reach)]:
            y = self.location(x)
            q = kit(self.name,k)
            need(0.<=y<=x and x-y<=q.length+1.e-8 and y<=q.reach+1.e-8,'Insufficient straight reach')

    def location(self,x):
        if self.name in ('buy','local'):return x
        if self.name=='central-mcu':return 0.
        return max(self.card_floor,self.reach-kit(self.name,'P').length)

    def parts(self):
        """(description, kg, inner coordinate, outer coordinate)."""
        for job,x,count in [('arm',self.upper,1),('P',self.reach,self.fingers)]:
            q = kit(self.name,job)
            y = self.location(x)
            scale = .001*count
            yield job+' body',q.end*scale,x,x
            yield job+' electronics',q.node*scale,y,y
            for group,total,length,start,end in [('phase',q.phase,q.length,y,x),('feed',q.feed,q.reach,0.,y)]:
                moving = min(1.,(end-start)/length)
                yield job+' '+group,total*moving*scale,start,end
                slack = end if self.distal_slack else start
                yield job+' '+group+' slack',total*(1.-moving)*scale,slack,slack
        yield 'upper member',self.linear*self.upper,0.,self.upper
        yield 'lower member',self.linear*(self.reach-self.upper),self.upper,self.reach
        yield 'elbow transmission',self.backup_kg,self.upper,self.upper
        yield 'payload',self.payload,self.reach,self.reach


def integral(start,end):
    return .5*(start+end),(start**2+start*end+end**2)/3.


def moments(a,b,pivot):
    """Means of r, s, r², rs and s² along a rigid member.

    At full extension r is the distance to shoulder and s to elbow for
    points on the forearm, zero otherwise. Integrate a crossing line in parts.
    """
    need(0.<=a<=b and pivot>0.,'Mass span')
    r,r2 = integral(a,b)
    if b<=pivot:
        return r,0.,r2,0.,0.
    left = max(a,pivot)
    weight = (b-left)/(b-a) if b>a else 1.
    s,s2 = integral(left-pivot,b-pivot)
    return r,s*weight,r2,weight*(s2+pivot*s),s2*weight


@lru_cache(maxsize=512)
def body(arm):
    parts = list(arm.parts())
    calc = [tuple(m*y for y in moments(a,b,arm.upper)) for _,m,a,b in parts]
    total = sum(m for _,m,_,_ in parts)
    moving = sum(m for _,m,_,b in parts if b>0.)
    return total,moving,*(sum(x) for x in zip(*calc,strict=True))


def model(a,backup=(90,10)):
    total,moving,h,e,j,cross,little = body(a)
    # Rotors at the shoulder turn about a fixed base. All the parallel
    # elbow rotors turn with the first link plus their own reduced motion.
    rotor = .045+12.**2*c.BRAKES[100]['J_micro']*1.e-6
    rotor += backup[1]**2*c.BRAKES[backup[0]]['J_micro']*1.e-6
    elbow = .005/8.**2+sum(c.BRAKES[k]['J_micro']*1.e-6 for k in (70,60))
    return dict(branch_kg=total,moving_kg=moving,shoulder_Nm=G*h,elbow_Nm=G*e,
                body_H_kgm2=j,body_arm_kgm2=little,HH=j+rotor+elbow,
                HE=cross+elbow*8.,EE=little+elbow*64.)


def load(a,acc,relative,backup=(90,10)):
    m = model(a,backup)
    sh = m['shoulder_Nm']+m['HH']*acc+m['HE']*relative
    el = m['elbow_Nm']+m['HE']*acc+m['EE']*relative
    return sh,el

@lru_cache(maxsize=1)
def limits():
    import csv
    with (EVIDENCE/'path-alternate.csv').open() as fp:
        d = {r['job']:float(r['load_limit_Nm']) for r in csv.DictReader(fp) if
            r['torque_scale']=='0.7' and (r['primary'],r['support']) in [('100x12','90x10'),('70x8','60x8')]}
    need(len(d)==2,'Parked cases')
    return d['H'],d['arm']


def payload(a,acc,relative):
    """Available tip mass at the initial instant. Negative means already over."""
    need(a.payload==0. and min(acc,relative)>=0.,'Positive load case')
    m = model(a)
    h,e = load(a,acc,relative)
    u,v = a.reach,a.reach-a.upper
    dynamic = G+acc*u+relative*v
    hold_h,hold_e = limits()
    # Different questions. Fixed 40 A heavy movement, 60 A peak goal,
    # 30 A nominal ongoing heavy, 10 A ongoing arm and 30 A arm peak.
    def motion(delta):
        return min((delta-h)/(dynamic*u),(9.6-e)/(dynamic*v))
    continuous = min((25.92-m['shoulder_Nm'])/(G*u),(3.2-m['elbow_Nm'])/(G*v))
    stationary = min((hold_h-m['shoulder_Nm'])/(G*u),(hold_e-m['elbow_Nm'])/(G*v))
    spare = min(motion(34.56),continuous,stationary)
    spare60 = min(motion(51.84),continuous,stationary)
    first = min((motion(34.56),'motion'),(continuous,'holding current'),(stationary,'parked example'))[1]
    if spare>=0.:
        x = replace(a,payload=spare)
        sh,el = load(x,acc,relative)
        p,q = load(x,0.,0.)
        need(abs(max(sh-34.56,el-9.6,p-25.92,q-3.2,p-hold_h,q-hold_e))<1.e-8,
             'Inverse tip load')
    return dict(name=a.name,upper_m=a.upper,reach_m=u,fingers=a.fingers,each_kg_m=a.linear,
        distal_slack=int(a.distal_slack),
        elbow_drive_kg=a.backup_kg,arm_card_m=a.location(a.upper),P_card_m=a.location(a.reach),**m,
        shoulder_rad_s2=acc,elbow_relative_rad_s2=relative,shoulder_total_Nm=h,elbow_total_Nm=e,
        shoulder_A=h/.864,elbow_A=e/.32,arm_motion_on_H_Nm=m['HE']*relative,
        shoulder_motion_on_arm_Nm=m['HE']*acc,
        motion40_kg=motion(34.56),motion60_kg=motion(51.84),steady_kg=continuous,
        parked_kg=stationary,first40=first,screen40_kg=spare,screen60_kg=spare60,
        motion40_inside=int(spare>=0.),motion60_inside=int(spare60>=0.),
        same_H_inertia=int(m['body_H_kgm2']<=.18),same_arm_inertia=int(m['body_arm_kgm2']<=.045))


def residual(moment,second,length):
    """Moments left for nonnegative mass along a horizontal radius."""
    need(length>0.,'Residual arm reach')
    if moment<0. or second<0.:
        return 'over budget',''
    if moment==0. and second==0.:
        return 'empty',0.
    if second==0. or second>moment*length:
        return 'unreachable moment ratio',''
    return 'minimum mass',moment**2/second


def consistent(a):
    """Can residual point masses make the individual old scalar models?"""
    m = model(a)
    h = (c.T-m['shoulder_Nm'])/G
    e = (3.2-m['elbow_Nm'])/G
    j = .18-m['body_H_kgm2']
    k = .045-m['body_arm_kgm2']
    hs,hm = residual(h,j,a.reach)
    es,em = residual(e,k,a.reach-a.upper)
    return dict(name=a.name,upper_m=a.upper,reach_m=a.reach,fingers=a.fingers,each_kg_m=a.linear,
         elbow_drive_kg=a.backup_kg,card_m=a.location(a.reach),left_H_kgm=h,left_H_kgm2=j,
         H_status=hs,H_min_added_kg=hm,left_arm_kgm=e,left_arm_kgm2=k,arm_status=es,
         arm_min_added_kg=em)


def designs():
    for name,(upper,reach),fingers,(density,body) in product(
            FAMILY,((.15,.26),(.20,.35),(.24,.40)),(1,2,4),((0.,0.),(1.,.30),(2.,.60))):
        a = Arm(name,upper,reach,fingers,density,body)
        yield a
        if name=='region':
            yield replace(a,card_floor=.15)


def verify(record=False):
    reconciled = [reconcile(n) for n in FAMILY]
    parts = [dict(name=n,job=k,**vars(kit(n,k)),total=kit(n,k).total) for n,k in product(FAMILY,JOBS)]
    checks = [consistent(a) for a in designs()]
    slack = [payload(replace(a,distal_slack=True),49.,25.) for a in designs()]
    rows = [payload(a,acc,rel) for a in designs() for acc,rel in
            ((0.,0.),(49.,0.),(49.,25.),(100.,0.),(100.,50.))]
    inputs = [HERE/(p+'.py') for p in ('limb_budget','catch_path','robot_bill','workshop','economics','installed_power')]
    inputs.extend([b.w.REF/'install-budgets.csv',c.co.support.TABLE,EVIDENCE/'robot-bill.json',
                   EVIDENCE/'path-alternate.csv',HERE/'plant/articulation.hpp'])
    info = dict(inputs={str(p.relative_to(HERE)):digest(p) for p in inputs},gravity=G,
                held_torques=limits(),tables={},excludes=['actual frame and transmission',
                'acceleration at speed','misalignment','emergency catch','mechanical qualification'])
    for key,items in [('groups',parts),('mass',reconciled),('motion',rows),('moments',checks),('slack',slack)]:
        body = tab([rounded(r) for r in items])
        save(EVIDENCE/('limb-budget-'+key+'.csv'),body,record)
        info['tables'][key] = dict(rows=len(items),sha256=data_hash(body.encode()))
        print(key,len(items))
    save(EVIDENCE/'limb-budget.json',canonical(info),record)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
