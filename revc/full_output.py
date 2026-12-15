"""Separate the 30/60 A controller target from torque at 12 to 1.

These are synthetic combinations of branch demand. Include no extra
credit for regenerative braking. Never use an aggregate result as evidence
that the individual branch can actually deliver or survive the command.
"""
import argparse
from dataclasses import replace
from itertools import product
import math

from . import route_budget as r
from .held import HERE,EVIDENCE,digest,need,data_hash,canonical
from .baseline import tab,rounded,save

b,ip,h = r.b,r.ip,r.h
PROTECT = b.PROTECT


def group(path,phases,job,mode,amps=0.):
    edge, = set((p.length,p.contacts,p.gauge) for key,p in zip(path.setting.jobs,phases,strict=True)
                if h.LABEL[key]==job)
    key, = [k for k,y in h.LABEL.items() if y==job]
    wire = h.Edge('uniform',edge[0],3,edge[1],edge[2])
    need(mode in ('idle','hold','run','peak'),'Unrecognized task')
    i,vel = h.demand(key,mode,path.system.gear)
    if job=='H' and mode!='idle':
        need(0.<amps<=60.,'Phase condition')
        i = amps
    return ip.module(path.system,job,wire,i,vel,PROTECT,path.setting)


def caps(path,phases):
    low = path.system.profile.low*(1.-path.setting.drop_target)
    normal,high = {},{}
    for job in r.JOBS:
        def bound(mode,amp):
            x = group(path,phases,job,mode,amp)
            return ip.ceiling(x,low,path.system.profile.full)
        normal[job] = max(bound(key,30.) for key in ('idle','hold','run'))
        high[job] = max(normal[job],bound('peak',60.))
    return normal,high


def fit(path,simultaneous):
    tree,dc,phases = path.topology()
    s = path.setting
    need(isinstance(simultaneous,int) and 0<=simultaneous<=s.axes,'Simultaneous limits')
    phases = [replace(p,gauge=h.choose(s,30.)) if key=='H' else p
              for p,key in zip(phases,s.jobs,strict=True)]
    running,boost = caps(path,phases)
    low = path.system.profile.low*(1.-s.drop_target)
    n = tree.n-s.axes
    steady = [ip.shared_power(path.system,PROTECT)/low]+[0.]*(n-1)
    extra = [[] for _ in range(n)]
    for key in s.jobs:
        k = h.LABEL[key]
        steady.append(running[k])
        extra.append([boost[k]-running[k]])
    for i,parent in tree.up:
        steady[parent] += steady[i]
        extra[parent].extend(extra[i])
    high = [z+sum(sorted(items,reverse=True)[:simultaneous])
            for z,items in zip(steady,extra,strict=True)]
    fixed = ip.series(s,n,PROTECT)
    fitted,drop = ip.minimum(tree,s,dc,fixed,steady,high)
    return ip.Wiring(tree,fitted,phases,s,steady,high,drop)


def ratings(path,w,work,steady,pulse,count):
    """Count waiting controllers. Every axis still has powered services."""
    s = path.system
    n = s.axes//3
    need(work in ('run','idle','hold') and 0<=count<=n and (work=='idle' and steady==0. or 0.<steady<=pulse) and 0.<pulse<=60.,'Output test')
    choices = [(k,group(path,w.phases,k,work,steady)) for k in r.JOBS]
    heavy = group(path,w.phases,'H','run',pulse)
    lower = s.profile.low*(1.-w.setting.drop_target)
    ceiling = s.profile.full
    primary = ip.shared_power(s,PROTECT)/lower
    draws = {'burst':ip.ceiling(heavy,lower,ceiling)}
    draws.update({job:ip.ceiling(branch,lower,ceiling) for job,branch in choices})
    q = [primary]+[draws['burst']]*count+[draws['H']]*(n-count)+[draws['arm']]*n+[draws['P']]*n
    need(len(q)==s.axes+1,'Accounting error')
    ticks = sum(math.ceil(v*8.) for v in q)
    allowed = 142.5*(s.axes/24.)
    selected = [z for job,z in choices if job!='H' or count<n]
    if count:selected.append(heavy)
    required = max(unit.motor.vbus(unit.i,unit.speed) for unit in selected)
    room = lower-required
    return dict(grant_A=ticks/8.,raw_A=sum(q),limit_A=allowed,spare_A=allowed-ticks/8.,
                required_V=required,available_V=lower,headroom_V=room,
                burst_branch_A=draws['burst'],ordinary_branch_A=draws['H'],
                admissible=int(room>=0. and ticks/8.<=allowed))

def solve(path,w,work,steady,pulse,count):
    """Cross-check the worst-voltage reservation at a single full-network operating point."""
    s = path.system
    branches = {j:group(path,w.phases,j,work,steady) for j in r.JOBS}
    boost = group(path,w.phases,'H','run',pulse)
    load = []
    for key in w.setting.jobs:
        if key=='H' and count>0:
            load.append(boost)
            count -= 1
        else:load.append(branches[h.LABEL[key]])
    need(not count,'Too many requests')
    n = len(w.dc)-s.axes
    fixed = ip.series(w.setting,n,PROTECT)
    resistance = [2.*e.R(w.setting)+z for e,z in zip(w.dc,fixed,strict=True)]
    shared = [ip.shared_power(s,PROTECT)]+[0.]*(n-1)
    def demands(v):
        cache = {}
        active = []
        for m,u in zip(load,v[n:],strict=True):
            if (m,u) not in cache:cache[m,u] = m.point(u)[0]
            active.append(cache[m,u])
        return shared+active
    low = s.profile.low
    flow = w.tree.solve(low,resistance,demands)
    need(all(i<=y+1.e-7 for i,y in zip(flow.amps,w.bound,strict=True)) and
         min(flow.voltage)>=low*(1.-w.setting.drop_target)-1.e-8,'Lost feeder bound')
    check = sum(demands(flow.voltage))+sum(i*i*z for i,z in zip(flow.amps,resistance,strict=True))
    need(abs(check-flow.source_w)<1.e-5,'Network energy')
    return dict(actual_A=flow.amps[0],minimum_V=min(flow.voltage),
                peak_lead_A=max(flow.amps[n:]),hub_W=flow.source_w)


def hardware(path,w):
    prior = path.wires()
    def phase(x):
        return next(e.area for e,k in zip(x.phases,x.setting.jobs,strict=True) if k=='H')
    return rounded(dict(**r.identity(path),before_mm2=phase(prior),after_mm2=phase(w),
             original_g=prior.grams,extra_g=w.grams-prior.grams,extra_USD=w.usd-prior.usd,
             original_main_mm2=prior.dc[0].area,after_main_mm2=w.dc[0].area,
             wire_running_A=w.running[0],wire_all_A=w.bound[0],drop_V=max(w.drop)))


def sweep(path,w):
    n = path.axes//3
    for work,ordinary,peak in (('run',20.,40.),('run',20.,60.),('run',30.,60.),
                               ('hold',30.,60.),('idle',0.,60.)):
        for amount in range(n+1):
            r0 = ratings(path,w,work,ordinary,peak,amount)
            result = solve(path,w,work,ordinary,peak,amount)
            need(r0['grant_A']+1.e-7>=r0['raw_A']>=result['actual_A']-1.e-7,'Uncovered draw')
            yield rounded(dict(**r.identity(path),work=work,base_H_A=ordinary,
                              pulse_H_A=peak,count=amount,**r0,**result))


def verify(record=False):
    rows,changes,omissions = [],[],[]
    for name,cells,axes in product(('central-mcu','region','local'),(9,10),(24,48)):
        p = r.Path(name,cells=cells,axes=axes)
        try:w = fit(p,axes)
        except h.WireLimit as exc:
            omissions.append(dict(**r.identity(p),reason=str(exc)))
            continue
        changes.append(hardware(p,w))
        rows.extend(sweep(p,w))
    meta = dict(files={},omissions=omissions,inputs={p:digest(HERE/p) for p in (
        'full_output.py','route_budget.py','robot_bill.py','installed_power.py','feed.py',
        'harness.py','drive_heat.py','evidence/route-budget.json','evidence/robot-bill.json')})
    for key,table in [('loads',rows),('hardware',changes)]:
        out = tab(table)
        meta['files'][key] = dict(rows=len(table),sha256=data_hash(out.encode()))
        save(EVIDENCE/('full-output-'+key+'.csv'),out,record)
    save(EVIDENCE/'full-output.json',canonical(meta),record)
    print(len(changes),'wiring changes,',len(omissions),'unavailable,',len(rows),'power cases')


if __name__=='__main__':
    flags = argparse.ArgumentParser(description=__doc__)
    flags.add_argument('--record',action='store_true')
    verify(**vars(flags.parse_args()))
