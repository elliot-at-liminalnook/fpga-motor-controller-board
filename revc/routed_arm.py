"""Place controllers on the same moving arm using the 30 A wire inventory."""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache

from . import flex_arm as f, full_output as full, arm_loss as loss
from .held import HERE,need,digest
from .baseline import rounded

arm,lb,r=f.arm,f.arm.lb,full.r
LAYOUTS=('central-mcu','region','local')
ALL=(*LAYOUTS,'region-star')
JOBS=('H','arm','P')


@lru_cache(maxsize=6)
def harness(name):
    p=r.Path(name)
    return p,full.fit(p,p.axes)


@lru_cache(maxsize=24)
def route(name,job):
    p,w=harness(name)
    edges=[(edge,feed) for kind,edge,feed in zip(w.setting.jobs,w.phases,w.dc[-p.axes:],strict=True)
           if r.h.LABEL[kind]==job]
    need(len(edges)==8 and len({(e.length,e.area,d.length) for e,d in edges})==1,
         'Inconsistent job routes')
    phase,branch=edges[0]
    length=branch.length
    base=lb.kit('region' if name=='region-star' else name,job)
    tail=phase.grams+phase.length*(lb.grams('sensor loom')+(2. if job!='P' else 0.)*lb.grams('coil lead'))
    # The arm trial uses one-eighth of each feeder group. Some branches
    # of the same job have different gauges. Retain the range below.
    control=length*lb.grams('safety pair')+(length if p.local else .15)*lb.grams('motion pair')
    feeds=[d.grams+control for _,d in edges]
    revised=replace(base,phase=tail,length=phase.length,feed=sum(feeds)/8.,reach=length)
    return revised,phase.R(w.setting),min(feeds),max(feeds)


def price(name):
    p,w=harness(name)
    fixed=r.base(p.system)
    service=r.allowance(p.services())
    final=fixed[0]+service[0]+w.usd,fixed[1]+service[1]+w.grams
    old=r.route(p)
    wire=full.hardware(p,w)
    need(abs(old['drive_USD']+wire['extra_USD']-final[0])<.001 and
         abs(old['drive_g']+wire['extra_g']-final[1])<.001,'Routed total')
    # Independently replace each of the 24 previous branches. Keep the
    # cabinet plant and all fixed services outside the moving-arm model.
    b=p.system
    origin='region' if name=='region-star' else name
    initial=r.b.Robot(origin)
    old_harness=r.b.wiring(initial)
    previous=lb.reconcile(origin)
    before=replace(initial,paired=False,extra_W=0.)
    budget={u['item']:u['qty'] for u in r.b.e.services(before) if u['item'] in r.SERVICE}
    budget['coil lead']+=old_harness.phases[0].length*b.axes*2./3.
    accounted=sum(route(name,j)[0].total*8. for j in JOBS)
    def cabinet(edges,services):
        return sum(edge.grams for edge in edges.dc[:-24])+r.allowance({
            'industrial patch':services['industrial patch'],
            'safety pair':services['safety pair']-sum(d.length for d in edges.dc[-24:])})[1]
    extra=cabinet(w,p.services())-cabinet(old_harness,budget)
    if name=='region-star':extra-=6*lb.grams('regional ends')
    reconciled=accounted+previous['shared_g']+extra
    expected=previous['total_g']+final[1]-r.b.price(initial)['drive_g']
    need(abs(reconciled-expected)<1.e-6,'Moving plus fixed harness mass')
    operating=r.ip.solve(b,*w.paths(),'run',b.profile.low,r.b.PROTECT)[0]
    book=full.ratings(p,w,'run',20.,40.,2)
    return dict(drive_USD=final[0],drive_kg=final[1]*.001,subtotal_kg=reconciled*.001,
                branch_g=accounted,shared_g=reconciled-accounted,
                move_W=operating['source_W'],reserve_A=book['grant_A'],extreme_drop_V=max(w.drop),
                remaining_mV=1000.*(b.profile.low*p.setting.drop_target-max(w.drop)))


@dataclass(frozen=True)
class Arm(lb.Arm):
    def __post_init__(self):
        need(self.name in LAYOUTS and self.upper==.24 and self.reach==.40 and
             self.fingers in (1,2,3,4) and self.payload>=0 and self.card_floor==0. and
             self.linear==1. and self.backup_kg==.30,'Routed limb parameters')

    def location(self,x):
        return x if self.name=='local' else 0.

    def parts(self):
        for job,x,count in [('arm',self.upper,1),('P',self.reach,self.fingers)]:
            y=self.location(x)
            q=route(self.name,job)[0]
            scale=.001*count
            yield job+' body',q.end*scale,x,x
            yield job+' electronics',q.node*scale,y,y
            for label,mass,length,lo,hi in [('phase',q.phase,q.length,y,x),('feed',q.feed,q.reach,0.,y)]:
                fraction=(hi-lo)/length
                need(0.<=fraction<=1.,'Not enough cable')
                yield job+' '+label,mass*scale*fraction,lo,hi
                # The central stationary run stays at the cabinet. Only
                # the last 10 or 15 cm of service cable can move to the tip.
                slack=length-(hi-lo)
                allowed=.10 if label=='phase' else .15
                moving=min(slack,allowed) if self.distal_slack else 0.
                yield job+' '+label+' excess',mass*scale*(slack-moving)/length,lo,lo
                yield job+' '+label+' service',mass*scale*moving/length,hi,hi
        yield 'upper member',self.linear*self.upper,0.,self.upper
        yield 'lower member',self.linear*(self.reach-self.upper),self.upper,self.reach
        yield 'elbow transmission',self.backup_kg,self.upper,self.upper
        yield 'payload',self.payload,self.reach,self.reach


@dataclass(frozen=True)
class Run(f.Run):
    def body(self,assumed=False):
        a=Arm(self.layout,fingers=self.fingers,payload=self.load,distal_slack=self.distal)
        if not assumed:return a
        return replace(a,payload=self.load if self.model_load is None else self.model_load,
                        fingers=self.fingers if self.model_fingers is None else self.model_fingers)

    def motor(self,job):
        q=super().motor(job)
        wire=route(self.layout,job)[1]+arm.drive_heat.TRACE+arm.drive_heat.SENSE[job]
        return replace(q,wire=wire-arm.dc.ref.ranges.PROF[job]['shunt'])


def demand(path,w):
    # Rebuild the simultaneous source and branch currents by walking from
    # each motor to the root. No boost credit for timing or cancellation.
    ordinary,full_power=full.caps(path,w.phases)
    n=len(w.dc)-path.axes
    lower=path.system.profile.low*(1.-path.setting.drop_target)
    shared=r.ip.shared_power(path.system,full.PROTECT)/lower
    steady,peak=([shared]+[0.]*(len(w.dc)-1) for i in range(2))
    for i,job in enumerate(w.setting.jobs,start=n):
        k=r.h.LABEL[job]
        while i!=-1:
            steady[i]+=ordinary[k]
            peak[i]+=full_power[k]
            i=w.tree.parent[i]
    return steady,peak


def loss_at(path,w,currents):
    n=w.tree.n-path.axes
    base=r.ip.series(path.setting,n,full.PROTECT)
    one=[(2.*e.R(path.setting)+v)*i for e,v,i in zip(w.dc,base,currents,strict=True)]
    paths=[]
    for k in range(n,w.tree.n):
        total=0.
        while k!=-1:
            total+=one[k]
            k=w.tree.parent[k]
        paths.append(total)
    return max(paths)


def stress(name,scale):
    p,w=harness(name)
    test=replace(p,contact=scale)
    steady,peak=demand(test,w)
    budget=test.setting.drop_target*test.system.profile.low
    extreme=loss_at(test,w,peak)
    # Second case requires enforceable nonnegative branch reservations.
    # No cancellation with returning motors. No physical limiter is assumed.
    grant=loss_at(test,w,[min(a,142.5) for a in peak])
    warm=max(i*i*r.h.resist(test.setting,e.gauge)/r.h.guide(test.setting,e.gauge)
             for e,i in zip(w.dc,steady,strict=True))
    if scale==1.:
        need(max(abs(a-b) for a,b in zip(steady+peak,w.running+w.bound,strict=True))<1.e-9 and
             abs(extreme-max(w.drop))<1.e-9,'Branch propagation')
    info=dict(extra_g='',extra_USD='',new_drop_V='')
    try:
        new=full.fit(test,test.axes)
        need(abs(max(new.drop)-loss_at(test,new,peak))<1.e-8,'Resized drop')
        info.update(extra_g=new.grams-w.grams,extra_USD=new.usd-w.usd,new_drop_V=max(new.drop))
        result='fits'
    except r.h.WireLimit:
        result='no gauge'
    count=full.ratings(test,w,'run',20.,40.,2)
    return rounded(dict(layout=name,contact_factor=scale,extreme_V=extreme,cap_V=grant,
                 excess_mV=1000.*(extreme-budget),wire_fraction=warm,grant_A=count['grant_A'],
                 outer_current_A=peak[0],fitted=int(extreme<=budget and warm<=1.),
                 conditional=int(grant<=budget and warm<=1.),resized=result,**info))


def inventory():
    for name in ALL:
        p,w=harness(name)
        sibling='region' if name=='region-star' else name
        a=Arm(sibling,fingers=4)
        terms=lb.model(a)
        packages={}
        for job in JOBS:
            q,ohm,minimum,maximum=route(name,job)
            packages[job+'_phase_m']=q.length
            packages[job+'_feed_m']=q.reach
            packages[job+'_phase_mOhm']=ohm*1000.
            packages[job+'_feed_low_g']=minimum
            packages[job+'_feed_high_g']=maximum
            if name=='region-star':
                regional=route(sibling,job)
                need((ohm,q.node,q.end,q.phase)==(regional[1],regional[0].node,
                     regional[0].end,regional[0].phase),'Star requires another mechanical model')
        yield rounded(dict(layout=name,**price(name),**terms,**packages))


MODES={
    'normal':{},'tuned':dict(band_hz=18.),'floor':dict(supply=24.795),
    'one':dict(fingers=1),'service':dict(distal=True),'loaded':dict(load=.25),
    'alone':dict(law=0),'plan':dict(law=1),'fast':dict(travel=1360,limit=60.),
    'brake':dict(cut=3810,rest=6210),'broken':dict(cut=3810,rest=6210,snapped=3),
    'touch':dict(height_mm=24.,strategy=2,rest=3900,travel=3000,scale=.67),
    'wall':dict(height_mm=24.,strategy=2,rest=2840),
    'fine':dict(steps=2)}
SELECT=tuple(name+'_'+tag for name in LAYOUTS for tag in ('normal','fast','brake','touch'))


def cases():
    for name in LAYOUTS:
        for mode,conditions in MODES.items():
            yield Run(name+'_'+mode,layout=name,**conditions)


def score(item,*signals):
    result=loss.score(item,*signals) if item.cut>=0 else f.score(item,*signals)
    keys='enabled hand_motion_mm hand_drop_mm H_motion_deg arm_motion_deg work_J last5_deg'.split()
    body=lb.model(item.body())
    return rounded(dict(test=item.label.split('_')[-1],fingers=item.fingers,
                    wire_H_mOhm=route(item.layout,'H')[1]*1000.,
                    wire_arm_mOhm=route(item.layout,'arm')[1]*1000.,
                    **body,**{key:result[key] for key in SCORE},
                    **{key:result.get(key,'') for key in keys}))


SCORE=('case layout rate_weight band_Hz correction supply_V steps frames cut separated rise_ms hand_scale '
        'latch first_contact force_N depth_mm net_J in_J back_J tip_peak_mm tip_rms_mm tip_end_mm '
        'H_stop arm_stop H_peak_A arm_peak_A H_clips arm_clips H_flags arm_flags H_max_residual '
        'arm_max_residual peak_in_W peak_back_W H_loss_J arm_loss_J balance_J balance_check_J').split()
FACTORS=(.5,1.,1.025,1.05,1.10,1.25,1.5,2.)


def check(prices,contacts,rows):
    d={x['case']:x for x in rows}
    need(list(d)==[t.label for t in cases()] and len(rows)==len(d),'Installation cases')
    need(len(prices)==len(ALL) and len(contacts)==len(ALL)*len(FACTORS),'Hardware coverage')
    for name in ALL:
        contact=[x for x in contacts if x['layout']==name]
        need([x['contact_factor'] for x in contact]==list(FACTORS) and
             all(a['extreme_V']<b['extreme_V'] for a,b in zip(contact,contact[1:])) and
             all(x['extreme_V']>=x['cap_V'] for x in contact),'Contact trend')
    for name in LAYOUTS:
        a,b=d[name+'_normal'],d[name+'_fine']
        need(all(z['H_stop']==z['arm_stop']==-1 for z in (a,b)) and
             abs(a['tip_peak_mm']-b['tip_peak_mm'])<.10 and abs(a['net_J']-b['net_J'])<.15,
             'Cable resolution')
    need(d['central-mcu_normal']['HH']==d['region_normal']['HH']<d['local_normal']['HH'],
         'Mass follows the moving cable and drive')


def verify(record=False):
    prices=list(inventory())
    contacts=[stress(name,z) for name in ALL for z in FACTORS]
    for p in prices:print(p['layout'],p['drive_USD'],p['drive_kg'],p['move_W'],flush=True)
    rows,series,notes=f.execute(list(cases()),SELECT,score)
    notes['inputs'].update({k:digest(HERE/k) for k in ('routed_arm.py','route_budget.py',
        'full_output.py','robot_bill.py','arm_loss.py','harness.py','evidence/full-output-hardware.csv')})
    check(prices,contacts,rows)
    f.write('routed-arm',record,notes,inventory=prices,contacts=contacts,results=rows,traces=series)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
