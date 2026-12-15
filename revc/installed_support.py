"""Count secondary brakes in the installed robot's power and cable budgets.

Use the same base motor torque trials. The independent mechanisms are
hypothetical. Successful power flow cannot qualify a mechanical system.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools
import math
import json
from . import rail_choice as rail, installed_power as ip, distribution as dist
from . import support
from .held import HERE,ROOT,EVIDENCE,canonical,need,digest,data_hash
from .baseline import save,rounded,tab
from .source_window import read

@lru_cache(maxsize=1)
def counts():
    return {(r['window'],r['job'],int(r['gear'])):int(r['installed'])
            for r in read('rail-choice-storage.csv') if r['window'] in ('8','9','10')
            and r['condition']=='change' and float(r['speed_ratio'])==1.
            and float(r['extra_trip_V'])==0.}


@dataclass(frozen=True)
class Installation(rail.Loadout):
    extra:str='none'

    def __post_init__(self):
        super().__post_init__()
        need(self.extra in ('none','heavy','both') and self.profile.label in ('8','9','10'),
             'Support study')

    def store(self,k):
        return {'installed':counts()[self.profile.label,k,self.reduction(k)]}

    @property
    def brakes(self):
        return 'motor' if self.extra=='none' else self.extra

    def pair(self,k):
        if k=='P':
            return ()
        if k=='H' and self.extra!='none':
            return (100,90)
        if k=='arm' and self.extra=='both':
            return (70,60)
        return (80,) if k=='H' else (60,)

    def brake(self,k):
        path=self.pair(k)
        if not path:
            return None
        b=support.BRAKES
        return {name:sum(b[i][name] for i in path) for name in ('open_W','pull_W','mass_g')}


def identify(s):
    return dict(window=s.profile.label,implementation=s.name,axes=s.axes,reduction=s.gear,
                arrangement=s.extra)


def simultaneous(s,w,k,a=dist.REFERENCE):
    """Bound all k-subsets. Count joint groups, including both coils if fitted.

    All drives support the stationary load. Coils draw either holding or
    pull-in power. The branch bound covers the specified voltage interval.
    On each edge add that subtree's k largest increments. They need not be
    the same subset at successive edges. Only a path within the allowed
    drop can establish the bound. No rotating load or driver dynamics.
    """
    n=len(w.dc)-s.axes
    v=s.profile.low
    low=v*(1.-w.setting.drop_target)
    high=s.profile.full
    devices=ip.loads(s,w.phases,'hold',a,w.setting)
    which=[i+n for i,d in enumerate(devices) if s.brake(d.k)]
    need(type(k) is int and 1<=k<=len(which),'Unsupported group size')
    amps=[ip.shared_power(s,a)/low]+[0.]*(n-1)
    amps.extend(ip.ceiling(u,low,high) for u in devices)
    extra=[[] for _ in amps]
    def reserve(y):return math.ceil(8.*y)/8.
    up=[]
    for j in which:
        d=devices[j-n]
        full=replace(d,support=s.brake(d.k)['pull_W']/a.coil_efficiency)
        bound=ip.ceiling(full,low,high)
        need(bound>=amps[j],'Brake allowance')
        extra[j]=[bound-amps[j]]
        up.append(reserve(bound)-reserve(amps[j]))
    granted=sum(map(reserve,amps))+sum(sorted(up,reverse=True)[:k])
    for j,p in w.tree.up:
        amps[p]+=amps[j]
        extra[p].extend(extra[j])
    upper=[x+sum(sorted(q,reverse=True)[:k]) for x,q in zip(amps,extra,strict=True)]
    drop=[]
    protected=ip.series(w.setting,n,a)
    for e,r,i,p in zip(w.dc,protected,upper,w.tree.parent,strict=True):
        drop.append((drop[p] if p>=0 else 0.)+(2.*e.R(w.setting)+r)*i)
    need(upper[0]<=granted+1.e-9,'Ceiling without quantization')
    return granted,upper,drop,which


def releases(s,w):
    a=dist.REFERENCE
    lo=s.profile.low
    groups=s.axes*2//3
    for k in (1,2,4,8,groups):
        granted,upper,drop,which=simultaneous(s,w,k,a)
        actual=dist.release(s,a,k)
        worst=lo-max(drop[j] for j in which)
        valid=max(drop)<=w.setting.drop_target*lo
        if valid:
            need(upper[0]>=actual['supply_A']-1.e-4 and
                 worst<=24.+actual['min_for_24V']+1.e-5,'Stationary voltage or current miss')
        yield rounded(dict(**identify(s),groups=k,source_V=lo,
            example_H=actual['highest_H'],example_A=actual['supply_A'],
            example_room_V=actual['min_for_24V'],example_pulse_W=actual['active_coils_W'],
            bound_A=upper[0],booked_A=granted,max_drop_pct=max(drop)*100./lo,
            within_drop=int(valid),min_room_V=worst-24. if valid else '',
            reserve_extra_A=.95*150.*s.axes/24.-granted if valid else ''))


def totals(s):
    out={}
    for metric in ('mass_g','open_W','pull_W'):
        out[metric]=(s.axes//3)*sum(s.brake(k)[metric] for k in ('arm','H'))
    out['brakes']=(s.axes//3)*sum(len(s.pair(k)) for k in ('arm','H'))
    return out


def drive(s,w):
    a=dist.REFERENCE
    lo=s.profile.low
    hi=s.profile.full
    def call(e,v=lo):
        return ip.solve(s,*w.paths(),e,v,a)[0]
    run=call('run')
    help_=call('help')
    brake=call('brake',hi)
    avail=s.axes/24.*150.*.95
    reserve=[rail.booked(s,w,i,lo) for i in (30.,60.)]
    need(run['source_A']<=reserve[0] and help_['source_A']<=reserve[1] and
         min(run['headroom_V'],help_['headroom_V'])>0.,'Moving case')
    need(math.isclose(run['coil_W']*a.coil_efficiency,totals(s)['open_W']),'Coil watts')
    return rounded(dict(**identify(s),**totals(s),wire_g=w.grams,wire_USD=w.usd,
        available_A=avail,booked_run_A=reserve[0],booked_help_A=reserve[1],
        first_full_V=rail.first_floor(s,w,avail),extra_A=avail-reserve[1],
        run_A=run['source_A'],run_W=run['source_W'],joint_W=run['joint_output_W'],
        efficiency_pct=run['joint_eff_pct'],hold_W=call('hold')['source_W'],
        full_help_A=help_['source_A'],return_A=brake['source_A'],return_W=brake['source_W'],
        return_lift_V=brake['highest_V']-hi,coil_input_W=run['coil_W']))


def systems():
    for name,axes,v,g,b in itertools.product(('region','buy'),(24,48),('8','9','10'),
                                             (8,12),('none','heavy','both')):
        yield Installation(name,axes,rail.LIMITS[v],g,extra=b)


def inputs():
    """Refuse to apply the brake and storage results to other study inputs."""
    rows={}
    for base,scope,parts in [('rail-choice',HERE,['supply','storage']),('load-path',ROOT,['alternate'])]:
        path=EVIDENCE/(base+'.json')
        record=json.loads(path.read_text())
        for p,h in record['inputs'].items():
            need(digest(scope/p)==h,'Changed input '+p)
        rows[str(path.relative_to(ROOT))]=digest(path)
        for kind in parts:
            name=(base if base!='load-path' else 'path')+'-'+kind+'.csv'
            p=EVIDENCE/name
            need(digest(p)==record['tables'][kind],'Source mismatch '+name)
            rows[str(p.relative_to(ROOT))]=digest(p)
    for p in ('installed_support.py','source_window.py','feed.py'):
        rows['revc/'+p]=digest(HERE/p)
    return rows


def references():
    """Reconcile the baseline, including the same battery and cable options."""
    return {(x['window'],x['implementation'],int(x['axes']),int(x['reduction'])):x
            for x in read('rail-choice-supply.csv') if float(x['offer_A'])==int(x['axes'])*6.25
            and x['window'] in ('8','9','10')}


def parked(s,alternates):
    d={}
    for k,r in [('arm',8),('H',10)]:
        label='heavy' if k=='H' else k
        pair=s.pair(k)
        d[label+'_parked_Nm']=''
        if len(pair)==1:
            continue
        x=alternates[k,f'{pair[0]}x{s.reduction(k)}',f'{pair[1]}x{r}']
        for q,name in [('mass_g','two_bodies_g'),('open_W','open_W'),('pull_W','pull_W')]:
            need(math.isclose(s.brake(k)[q],float(x[name])),'Mechanical pairing')
        d[label+'_parked_Nm']=float(x['load_limit_Nm'])
    return d


def verify(record=False):
    metadata=dict(inputs=inputs(),tables={})
    prior=references()
    choices={(x['job'],x['primary'],x['support']):x for x in read('path-alternate.csv')
             if x['torque_scale']=='0.7'}
    motion=[]
    pull=[]
    for s in systems():
        w=ip.sized(s,dist.REFERENCE)
        d=drive(s,w)
        d.update(parked(s,choices))
        groups=list(releases(s,w))
        if s.extra=='none':
            base=prior.pop((s.profile.label,s.name,s.axes,s.gear))
            fields='wire_g wire_USD booked_run_A booked_help_A first_full_V run_A run_W full_help_A return_A'
            for col in fields.split():
                need(float(base[col])==d[col],'Base reservation '+col)
            need(float(base['release_A'])==groups[-1]['example_A'] and
                 float(base['release_room_V'])==groups[-1]['example_room_V'],'Base release')
        motion.append(d)
        pull.extend(groups)
    need(not prior and len(motion)==72 and len(pull)==360,'Incomplete installation comparison')
    for label,table in [('motion',motion),('release',pull)]:
        body=tab(table)
        save(EVIDENCE/('installed-support-'+label+'.csv'),body,record)
        metadata['tables'][label]=data_hash(body.encode())
    save(EVIDENCE/'installed-support.json',canonical(metadata),record)
    print(len(motion),'motion cases,',len(pull),'release groups, 24 baselines reproduced.')
    print(sum(1-r['within_drop'] for r in pull),'unresolved drops,',
          sum(r['within_drop'] and r['min_room_V']<0 for r in pull),'below coil request.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
