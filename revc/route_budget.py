"""Move the same controller functions along equal physical cable routes.

The central entry starts 15 cm from a common power hub. Keep a single
0.15 m service branch and 0.10 m motor tail on all routes. Only the
division between DC feed and three-phase cable changes.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import math

from . import robot_bill as b
from .baseline import rounded, tab, save
from .held import HERE,EVIDENCE,canonical,data_hash,digest,need

ip,h = b.ip,b.ip.h
MODES = ('central-mcu','region','region-star','local')
JOBS = ('H','arm','P')
DISTANCE = (0.,.24,.4)
REFERENCE = (.25,)*3
SERVICE = ('sensor loom','coil lead','safety pair','motion pair','industrial patch')


@dataclass(frozen=True)
class Path:
    name:str='region'
    run:float=.70
    positions:tuple=DISTANCE
    cells:int=9
    contact:float=1.
    h:float=8.
    axes:int=24
    def __post_init__(self):
        need(self.name in MODES and 0.<=self.run<=3. and len(self.positions)==3
             and all(0.<=v<=2. for v in self.positions) and 0.<self.contact<=4. and 1.<=self.h<=32.
             and self.axes in (24,48) and self.cells in (9,10),'Placement comparison')

    @property
    def remote(self):return self.name!='central-mcu'
    @property
    def local(self):return self.name=='local'
    @property
    def common(self):return self.name in ('local','region')
    @property
    def patch(self):return .15+self.run if self.remote else .15
    @property
    def system(self):return b.Robot(self.name,self.axes,self.cells)
    @property
    def setting(self):return replace(self.system.wire,h=self.h,contact=self.contact)

    def lengths(self,k):
        x = self.positions[JOBS.index(k)]
        trunk = self.patch if self.common else 0.
        if self.local:branch = .15+x
        elif self.common or not self.remote:branch = .15
        else:branch = .15+self.patch
        phase = .10 if self.local else .10+x if self.remote else .25+x+self.run
        need(abs(trunk+branch+phase-(.4+self.run+x))<1.e-12,'Unequal lengths')
        return trunk,branch,phase

    def topology(self):
        s = self.setting
        tree,dc,phases = h.groups(self.system.plan.layout,s)
        if self.common:
            for j in range(1,len(dc)-s.axes):dc[j] = replace(dc[j],length=self.patch)
        for j,key in enumerate(s.jobs):
            _,d,p = self.lengths(h.LABEL[key])
            dc[j-s.axes] = replace(dc[j-s.axes],length=d)
            phases[j] = replace(phases[j],length=p)
        return tree,dc,phases

    def wires(self,thicker=(0,0,0)):
        s = self.setting
        system = self.system
        tree,dc,phases = self.topology()
        need(len(thicker)==3 and all(isinstance(v,int) and 0<=v<=3 for v in thicker),'Wire increments')
        phases = [replace(e,gauge=e.gauge+thicker[JOBS.index(h.LABEL[k])])
                  for k,e in zip(s.jobs,phases,strict=True)]
        need(all(p.gauge<len(h.CABLE) for p in phases),'No listed gauge')
        steady,peak = ip.feeders(system,s,tree,phases,b.PROTECT,s.axes)
        fixed = ip.series(s,len(dc)-s.axes,b.PROTECT)
        fitted,drop = ip.minimum(tree,s,dc,fixed,steady,peak)
        return ip.Wiring(tree,fitted,phases,s,steady,peak,drop)

    def services(self):
        n = self.axes/3
        lengths = [self.lengths(k) for k in JOBS]
        phases = [p for _,_,p in lengths]
        branches = sum(d for _,d,_ in lengths)*n
        return {'sensor loom':sum(phases)*n,'coil lead':sum(phases[:2])*2.*n,
                'safety pair':branches+(self.patch*self.axes/4 if self.common else 0.),
                'motion pair':branches if self.local else self.axes*.15,'industrial patch':self.patch*self.axes/4}


def allowance(budget):
    return tuple(sum(b.item(key)[j]*qty for key,qty in budget.items()) for j in (0,1))


@lru_cache(maxsize=16)
def base(system):
    """Deduct every replaced linear term, including the second coil."""
    fixed = b.price(system)
    wire = b.wiring(system)
    prior = replace(system,paired=False,extra_W=0.)
    services = {r['item']:r['qty'] for r in b.e.services(prior) if r['item'] in SERVICE}
    services['coil lead'] += wire.phases[0].length*system.axes*2/3.
    expected = Path(system.name,positions=REFERENCE,cells=system.cells,axes=system.axes).services()
    need(set(services)==set(expected) and
         all(abs(services[k]-expected[k])<1.e-8 for k in services),'Service inventory')
    usd,mass = allowance(services)
    return fixed['drive_USD']-usd-wire.usd,fixed['drive_g']-mass-wire.grams


def reservation(path,w):
    # Preserve the same two-H allocation. Isolate the per-branch round-up.
    s = path.system
    v = s.profile.low*(1.-w.setting.drop_target)
    a = b.PROTECT
    loads = ip.loads(s,w.phases,'help',a,w.setting)
    booked = [ip.shared_power(s,a)/v]
    booked += [ip.ceiling(unit,v,s.profile.full) for unit in loads]
    def rounded_up(scale):
        ticks = [math.ceil(scale*a) for a in booked]
        need(all(k/scale>=x and k/scale<x+1./scale and k<4096
                 for k,x in zip(ticks,booked,strict=True)),'Branch allocation rounding or overflow')
        return sum(ticks)/scale
    margin = rounded_up(8)
    need(abs(margin-b.rail.booked(s,w,60.,s.profile.low))<1.e-9,'Reservation mismatch')
    return margin,rounded_up(16),rounded_up(64),sum(booked),v-max(u.motor.vbus(u.i,u.speed) for u in loads)


def route(path,thicker=(0,0,0)):
    w = path.wires(thicker)
    s = path.system
    stable = base(s)
    dollars,grams = allowance(path.services())
    fixed = stable[0]+dollars+w.usd,stable[1]+grams+w.grams
    power = ip.solve(s,*w.paths(),'run',s.profile.low,b.PROTECT)[0]
    actual = ip.solve(s,*w.paths(),'help',s.profile.low,b.PROTECT)[0]
    booked,fine,finer,continuous,margin = reservation(path,w)
    allowed = 142.5*(s.axes/24)
    need(actual['source_A']<=booked+1.e-7 and
         actual['max_drop_pct']<=100.*w.setting.drop_target+1.e-7,'Unbounded pulses')
    phases = {k:path.lengths(k)[2] for k in JOBS}
    gauge = {h.LABEL[k]:e.area for k,e in zip(w.setting.jobs,w.phases,strict=True)}
    return dict(drive_USD=fixed[0],drive_g=fixed[1],wire_g=w.grams,wire_USD=w.usd,
             signal_g=grams,signal_USD=dollars,steady_W=power['source_W'],output_W=power['joint_output_W'],
             eff_pct=power['joint_eff_pct'],wire_W=power['motor_wire_W']+power['feed_W'],
             motor_wire_W=power['motor_wire_W'],dc_wire_W=power['feed_W'],
             granted_A=booked,spare_A=allowed-booked,pulse_A=actual['source_A'],pulse_headroom_V=margin,
             raw_A=continuous,ceil16_A=fine,ceil64_A=finer,extra8_A=booked-continuous,
             full_V=s.profile.full,cap_A=allowed,bound_drop_pct=100.*max(w.drop)/s.profile.low,
             **{k+'_phase_m':v for k,v in phases.items()},**{k+'_mm2':v for k,v in gauge.items()})


def baseline():
    for name in MODES:
        p = Path(name,positions=REFERENCE)
        prior,m = b.price(p.system),b.metrics(p.system)
        r = route(p)
        for key,orig in [('drive_USD',prior['drive_USD']),('drive_g',prior['drive_g']),
                         ('steady_W',m['run_W']),('granted_A',m['booked_A']),('wire_g',m['wire_g'])]:
            need(abs(r[key]-orig)<1.e-6,'Reference agreement '+name+' '+key)
        yield rounded(dict(layout=name,**r))

def cases():
    for x in (0,.10,.25,.4,.5,.55,.60,.65,.70,1.,1.4):
        for name in MODES:yield Path(name,run=x)
    for name in MODES:
        for changes in (dict(axes=48),dict(cells=10),dict(h=4.),dict(h=16.),dict(contact=1.5),
                        dict(contact=2.)):
            yield Path(name,**changes)


def identity(path):
    return dict(layout=path.name,run_m=path.run,axes=path.axes,series=path.cells,
                contact_scale=path.contact,wire_cooling_W_m2K=path.h)


def changes():
    base_path = Path('central-mcu')
    ref = route(base_path)
    for inc in product(range(2),repeat=3):
        d = route(base_path,inc)
        yield rounded(dict(**{'add_'+job:n for job,n in zip(JOBS,inc,strict=True)},
                           rise_g=d['drive_g']-ref['drive_g'],rise_USD=d['drive_USD']-ref['drive_USD'],
                           save_W=ref['steady_W']-d['steady_W'],**d))


def transition():
    base_path = Path('central-mcu')
    s = base_path.system
    def test(cm):
        path = replace(base_path,run=cm*.01)
        # No dependence on feeder gauge when the same floor holds.
        tree,dc,phases = path.topology()
        return reservation(path,ip.Wiring(tree,dc,phases,path.setting,[],[],[]))
    # Each motoring branch and the shared load are unchanged except for
    # positive I²R and the ripple term, which has the same fixed upper
    # bound. Verify the transition per centimetre rather than interpolate.
    last = None
    for cm in range(0,101):
        result = test(cm)
        need(last is None or all(a<=b+1.e-8 for a,b in zip(last[:4],result[:4],strict=True)),
             'Nonmonotone reservation')
        last = result
        yield rounded(dict(cm=cm,ceil8_A=result[0],ceil16_A=result[1],ceil64_A=result[2],
                           raw_A=result[3],min_margin_V=result[4]))


def verify(record=False):
    reference = list(baseline())
    good,gaps = [],[]
    for p in cases():
        try:
            row = route(p)
        except h.WireLimit as e:
            gaps.append(dict(**identity(p),failed=str(e)))
            continue
        need(row['pulse_headroom_V']>0. and row['raw_A']<=row['ceil64_A']<=row['ceil16_A']<=row['granted_A']
             and row['extra8_A']<(p.axes+1)*.125,'Reservation ordering')
        good.append(rounded(dict(**identity(p),**row)))
    tables = {'reference':reference,'systems':good,'wires':list(changes()),'reach':list(transition())}
    note = dict(files={},gaps=gaps,inputs={p:digest(HERE/p) for p in
        ('route_budget.py','robot_bill.py','economics.py','installed_power.py','rail_choice.py',
         'harness.py','feed.py','reference/install-budgets.csv','reference/conductors.csv',
         'rtl/allowance.sv','evidence/robot-bill.json')})
    for suffix,rows in tables.items():
        data = tab(rows)
        note['files'][suffix] = dict(rows=len(rows),sha256=data_hash(data.encode()))
        save(EVIDENCE/('route-budget-'+suffix+'.csv'),data,record)
    save(EVIDENCE/'route-budget.json',canonical(note),record)
    print(len(reference),'controls,',len(good),'sized,',len(gaps),'unsupported,',
          len(tables['wires']),'upgrades,',len(tables['reach']),'reach checks')


if __name__=='__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--record',action='store_true')
    verify(**vars(arg.parse_args()))
