"""How do the supply wire and its source affect a rising-voltage stop?

Bounds apply to a single local drive with nonnegative returns after gate turnoff.
The commutation and clamp at an actual break remain separate engineering holds.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
import argparse
import math
from itertools import product

from . import robot_bill as b, voltage_veto as v
from .baseline import rounded, save, tab
from .held import HERE, EVIDENCE, digest, need, canonical, data_hash

JOBS = ('H','arm','P')
PERIOD_US = 1.e6/60000.


class Unloaded(b.Robot):
    def brake(self,k):
        # Exclude the coil load completely during simultaneous return.
        return None


@lru_cache(maxsize=160)
def conditions(s):
    need(s.name in ('local','region','central-mcu') and s.paired, 'Custom controls only')
    wire = b.wiring(s)
    free = Unloaded(**vars(s))
    case,flow,_,_ = b.ip.solve(free,*wire.paths(),'brake',s.profile.full,b.PROTECT)
    current = {j:0. for j in JOBS}
    for job,amps,back in zip(wire.setting.jobs,wire.bound[-s.axes:],flow.amps[-s.axes:],strict=True):
        k = b.ip.h.LABEL[job]
        current[k] = max(current[k],amps,abs(back))
    # Enclose both comparison cases, including the preceding study's mean.
    return max(v.returning(s.cells,s.gear),case['highest_V']),current


def tail(lo,hi,emf,cmin,cmax,field,rectified,r,feed,L,source):
    """Terminal voltage after an ideal veto. SI units. See FEED-STOP.md.

    The input is an ideal one-way source (zero volts for an isolated freewheel).
    Maximize over the possible capacitor voltage when active drive ends.
    """
    need(all(math.isfinite(x) for x in (lo,hi,emf,cmin,cmax,field,rectified,r,feed,L,source)) and
         0.<lo<=hi and 0.<cmin<=cmax and min(emf,field,rectified,r,feed,L,source)>=0. and
         (L>0. or max(source,feed)==0.),'Tail conditions')
    if lo<=emf:
        return math.inf, math.inf
    j = .5*L*feed**2
    def excursion(x):
        # Wire charge divided by C. Positive motor current only reduces this.
        drop = x-source
        rise = math.hypot(drop,math.sqrt(2.*j/cmin))-drop
        return (x-emf)**2+2.*((field+j)/cmin+max(0.,source-emf)*rise)
    height = max(excursion(lo),excursion(hi))
    # Maximum field in the line, even if the capacitor starts below the source.
    i = math.hypot(feed,max(0.,source-lo)*math.sqrt(cmax/L)) if L else 0.
    return emf+math.sqrt(height)+r*(rectified+i), i


@dataclass(frozen=True)
class Exposure:
    mode:str = 'steer'
    wire_uH:float = 2.
    stress:float = 1.
    duration_ns:float = 100.
    delay_us:float = 5.
    heavy_speed:float = 1.
    extra:int = 0
    imposed_A:float = 0.

    def __post_init__(self):
        need(self.mode in ('alone','divert','steer','fed') and self.wire_uH>0. and
             self.stress>=0. and 0.<=self.duration_ns<=1000. and self.delay_us>=0. and
             self.heavy_speed>0. and self.imposed_A>=0. and
             type(self.extra) is int and self.extra>=0,'Feed stress')


@lru_cache(maxsize=8192)
def stage(s,job,x):
    need(job in JOBS, 'Phase')
    budget = float(s.stock['budget_V'])
    n = s.store(job)['installed']-s.missing+(x.extra if job=='H' else 0)
    m = v.cut.Storage(job,s.reduction(job),s.cells,speed=x.heavy_speed if job=='H' else 1.,
                      headroom={9:50.,10:55.}[s.cells]-budget)
    return n,m.model(),budget


def screen(s,job,x,upper,pf,ceiling=None):
    n,m,budget = stage(s,job,x)
    mean,current = conditions(s)
    amps = m.i if ceiling is None else ceiling
    need(amps>=0. and math.isfinite(amps),'Phase ceiling')
    feed = 0. if x.mode=='alone' else x.imposed_A or x.stress*current[job]
    sense = v.Scenario('separate',upper,pf=pf,duration_ns=x.duration_ns,downstream_us=x.delay_us)
    first,_,qual,short,long = sense.limits()
    supply = mean+sense.lift_V
    c = n*96. # µF
    r = .03/n
    slew = (amps+feed)/c
    pulse = v.interference(sense.injected_V,x.duration_ns*.001,PERIOD_US,short)
    step = (amps+feed)*r
    ripple = slew*PERIOD_US/4.
    early = first-(supply+ripple+step+pulse)
    hidden = step+slew*long+pulse
    delay = sense.sensor.delay_us+x.delay_us
    lo = first-hidden-slew*delay
    hi = qual+hidden+slew*delay
    # Active switching can end with a resistive step. Retain this even
    # when the supply wire has an entirely separate absorbing circuit.
    before = hi+step
    entering = feed if x.mode in ('steer','fed') else 0.
    live = supply if x.mode=='fed' else 0.
    ind = x.wire_uH*1.e-6
    field = m.L*amps**2
    after,imax = tail(lo,hi,m.emf,c*1.e-6,(n+s.missing)*180.e-6,field,2./math.sqrt(3.)*amps,r,entering,ind,live)
    supported = math.isfinite(after)
    late = budget-max(before,after)
    return dict(layout=s.name,cells=s.cells,gear=s.gear,scene=s.condition,mode=x.mode,
        wire_uH=x.wire_uH,scale=x.stress,override_A=x.imposed_A,noise_ns=x.duration_ns,delay_us=x.delay_us,
        speed_factor=x.heavy_speed,extra=x.extra,upper_k=upper,pF=pf,job=job,active=n,
        speed_rad_s=m.w,emf_V=m.emf,winding_A=amps,bound_dc_A=current[job],feed_A=feed,
        source_ceiling_V=live,wind_mJ=1000.*field,wire_mJ=1000.*.5*ind*feed**2,
        interruption_100ns_V=x.wire_uH*feed/.1,mean_V=mean,ripple_V=ripple,step_V=step,
        pulse_V=pulse,lag_V=slew*long,earliest_V=first,qualify_V=qual,
        first_room_V=early,turnoff_low_V=lo,turnoff_high_V=hi,before_V=before,
        after_V=after if supported else '',line_peak_A=imax if supported else '',
        budget_V=budget,late_room_V=late if supported else '',
        minimum_V=min(early,late) if supported else '',
        status='unsupported speed' if not supported else
             'window' if early>0. and late>=0. else 'early' if early<=0. and late>=0. else
             'late' if early>0. else 'both miss')


def choices(s,x):
    for upper,pf in product(v.DIVIDERS['separate',s.cells],v.FILTERS):
        rows = [screen(s,k,x,upper,pf) for k in JOBS]
        yield rows


def best(s,x):
    grid = list(choices(s,x))
    valid = [p for p in grid if all(r['minimum_V']!='' for r in p)]
    group = max(valid,key=lambda p:min(r['minimum_V'] for r in p)) if valid else grid[0]
    early = min(group,key=lambda r:r['first_room_V'])
    late = min(group,key=lambda r:r['late_room_V'] if r['late_room_V']!='' else -math.inf)
    out = {k:val for k,val in group[0].items() if k in ('layout','cells','gear','scene','mode',
           'wire_uH','scale','override_A','noise_ns','delay_us','speed_factor','extra','upper_k','pF')}
    out.update(tried=len(grid),supported=len(valid),inside=sum(all(r['status']=='window' for r in p) for p in grid),
        first_V=early['first_room_V'],first_job=early['job'],late_V=late['late_room_V'],last_job=late['job'],
        minimum_V=min(r['minimum_V'] for r in group) if valid else '',
        active_24=8*sum(r['active'] for r in group),budget_V=early['budget_V'])
    return out,group

def combinations():
    # Individual settings for comparing the effects of different mechanisms.
    yield Exposure('alone')
    yield Exposure('divert')
    for mode in ('steer','fed'):
        for u in (.65,2.):
            for x in (Exposure(mode,u),Exposure(mode,u,stress=2.),Exposure(mode,u,duration_ns=300.),
                      Exposure(mode,u,delay_us=10.),Exposure(mode,u,heavy_speed=2.),
                      Exposure(mode,u,heavy_speed=4.)):
                yield x


def combined(s,extra):
    """One setting must cover the full declared subset. No per-event retuning."""
    cases = [Exposure('fed',u,stress=q,duration_ns=300.,extra=extra)
             for u,q in product((.65,2.),(1.,2.))]
    # The fed case already encloses steer and divert at a fixed exposure.
    options = []
    for upper,pf in product(v.DIVIDERS['separate',s.cells],v.FILTERS):
        rows = [screen(s,k,x,upper,pf) for k,x in product(JOBS,cases)]
        early = min(rows,key=lambda t:t['first_room_V'])
        late = min(rows,key=lambda t:t['late_room_V'])
        value = min(early['first_room_V'],late['late_room_V'])
        options.append(dict(layout=s.name,cells=s.cells,gear=s.gear,scene=s.condition,
            extra_H=extra,added_24=extra*8,upper_k=upper,pF=pf,first_job=early['job'],
            first_V=early['first_room_V'],last_job=late['job'],last_uH=late['wire_uH'],late_V=late['late_room_V'],
            minimum_V=value,meets=int(early['first_room_V']>0. and late['late_room_V']>=0.)))
    return dict(**max(options,key=lambda t:t['minimum_V']),tried=len(options),
                inside=sum(t['meets'] for t in options))


def verify(record=False):
    overview,details,robust,grid = [],[],[],[]
    for cells,gear,scene in [(*x,'slower') for x in b.SCOPE]+[(10,12,'tight')]:
        for layout in ('region','local','central-mcu'):
            s = b.Robot(name=layout,cells=cells,gear=gear,condition=scene)
            for x in combinations():
                summary,axes = best(s,x)
                overview.append(summary)
                details.extend(axes)
            for n in range(4):
                robust.append(combined(s,n))
            if layout=='region':
                for group in choices(s,Exposure('fed')):
                    grid.extend(group)
    files = [HERE/(p+'.py') for p in ('feed_stop','voltage_veto','robot_bill','installed_power',
                'island','cutoff_room','actuator','reservoir')]+[EVIDENCE/f for f in
                ('robot-bill.json','voltage-veto.json','installed-power.json','rail-choice-supply.csv',
                 'cutoff-inventory.csv')]
    info = dict(inputs={str(p.relative_to(HERE)):digest(p) for p in files},tables={},
        excluded=['reverse wire after stop','contacts and arc dynamics','active source above allowance',
                  'actual line current bound','coil release energy','high-frequency switching peaks'])
    for name,rows in [('windows',overview),('axes',details),('combined',robust),('grid',grid)]:
        body = tab([rounded(r) for r in rows])
        save(EVIDENCE/('feed-stop-'+name+'.csv'),body,record)
        info['tables'][name] = dict(rows=len(rows),sha256=data_hash(body.encode()))
        print(name,len(rows))
    save(EVIDENCE/'feed-stop.json',canonical(info),record)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(**vars(parser.parse_args()))
