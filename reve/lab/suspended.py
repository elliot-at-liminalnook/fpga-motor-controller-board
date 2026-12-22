"""Swing a real mass on the proposed support under the recorded grip.
Replay the original decision too. A changed detector invalidates a trace.
"""
import argparse
from dataclasses import dataclass,replace,astuple
import ctypes as ct
import csv
from multiprocessing import get_context
import numpy as np
from . import rebound as r,driven as v
from .rebound import EVIDENCE,F64,NAT,base,check,P,receipt,write
from . import coil as c
from .coast_compare import group

INPUTS=[*v.INPUTS,*r.INPUTS,r.__file__,__file__,'reve/controller/damper.h','reve/lab/suspended.c',
        v.__file__,EVIDENCE/'driven.json',EVIDENCE/'driven-chosen.csv','revc/force/bench/base.hpp']
COLS=('height speed slip_l slip_r floor shear left right energy dissipated position velocity amps '
      'loss_R loss_D draw transfer arm_work balance request volts force read trigger asked base_load '
      'guard issue accel').split()
NATIVE=None


def library():
    lib,meta=r.build('suspended',['reve/lab/suspended.c'],c=True,shared=True)
    fn=ct.CDLL(str(lib)).e_suspended
    u=ct.c_uint
    fn.argtypes=[F64,u,F64,u,NAT,u,u,NAT,u]
    fn.restype=ct.c_int
    return fn,meta


@dataclass(frozen=True)
class Setup:
    label:str
    unit:c.Design
    cap:float
    voltage:float=0.
    retain:float=0.
    age:int=1
    mass:float=.008
    resolution:float=6/4096
    dead:float=0.
    sign:int=1
    change:c.Change=c.NOM
    parts:int=1
    revoke:int=3000
    fault:int=0


FIXED=Setup('fixed',c.Design(c.O,0.,0.,0.),1.5)
DRAWS=[('development',0,8),('selection',1,120)]


def options():
    with (EVIDENCE/'driven-chosen.csv').open() as f:
        chosen={(s['core'],float(s['cap'])):(float(s['volts_N']),float(s['retain']))
                for s in csv.DictReader(f)}
    yield FIXED
    for cap,a in v.designs():
        name=a.core.name+('_narrow' if cap<.2 else '')
        idle=Setup(name,a,cap)
        yield idle
        if a.core==c.O:continue
        gain,old=chosen[(a.core.name,cap)]
        primary=replace(idle,label=name+'_active',voltage=gain,retain=old)
        yield primary
        if a.core!=c.H or cap<.2:continue
        for n,edits in [('broken',dict(change=c.STRESS[2],voltage=0.)),
            ('hot',dict(change=c.HOT)),('large',dict(mass=.18)),('wrong',dict(sign=-1)),
            ('late',dict(age=4)),('age2',dict(age=2)),('scale',dict(parts=4)),
            ('low_bits',dict(resolution=6/256)),('dead',dict(dead=.030)),
            ('missing',dict(fault=1)),('stale',dict(fault=2)),('cut',dict(revoke=2250)),
            ('write',dict(fault=3))]:
            yield replace(primary,label=name+'_'+n,**edits)


def draw():
    for stage,page,size in DRAWS:
        seed=base.seed(stage,page)
        o=P.bank(seed)
        need=c.G*o['m'][:r.h.BATCH]/(.55*o['mu'][:r.h.BATCH].sum(1))
        good=np.flatnonzero((need>=4.55)&(need<=6.10)&(need<=o['kin'][:r.h.BATCH]*6.55))
        for i in good[:size]:yield stage,page,int(i)


def solve(fn,obs,seed,i,loss,setting):
    z=setting
    body=v.model(z.unit,z.change)
    d=P.bank(seed)
    limit=min(.001*z.cap,.0008*z.unit.core.one_way_mm/max(1.,z.unit.leverage))
    params=np.array([d['m'][i],*.8*d['kobj'][i],*d['mu'][i],d['kin'][i],
             loss,2.,P.EVENT,z.parts,*astuple(r.OFF)[2:]],float)
    config=np.array([*astuple(body),z.mass,z.age,z.voltage,z.retain,1.5,z.resolution,
            z.dead,z.sign,d['seed'][i],limit,z.revoke,z==FIXED,z.fault],float)
    data=np.empty((len(obs),len(COLS)))
    error=fn(params,len(params),config,len(config),obs,len(obs),obs.shape[1],data,data.shape[1])
    check(not error and np.isfinite(data).all(),('motion',error,i,z))
    w=dict(zip(COLS,data.T,strict=True))
    check(max(np.max(abs(w[k])) for k in ('energy','balance'))<1.e-9,('power',z,i))
    return w


def changed(p,w):
    diff=np.flatnonzero(p.alarm!=w['trigger'])
    return int(diff[0]) if len(diff) else -1


def explain(y,z,m,n,t):
    bad=changed(y,m);other=changed(z,n)
    start=int(np.argmax(y.alarm)) if y.alarm.any() else len(y)
    equal=int(bad<0 and other<0)
    check(all(np.array_equal(m[k][:P.EVENT],n[k][:P.EVENT]) for k in m),'leaked event')
    check(not np.count_nonzero(m['volts'][:max(0,min(start,bad if bad>=0 else start))]),'early')
    result=P.traction(r.injected(y,m),r.injected(z,n))
    good=int(result['success'] and result['detected'] and result['moved'])
    def peak(*keys):
        return max(np.max(abs(w[k])) for k in keys for w in (m,n))
    pos=peak('position')*1000.
    over=int(pos>t.cap or pos*t.unit.leverage>t.unit.core.one_way_mm*.8 or peak('amps')>.50)
    def error(key):return np.max(abs(y[key if key!='asked' else 'reading']-m[key]))
    alarm_time=min(start,P.EVENT+800)
    return dict(matched=equal,breakpoint=bad,other=other,clearance=1000.*np.min(m['height'][P.EVENT:]),
        start_mm=1000.*m['height'][alarm_time],
        tail=max(abs(m['speed'][-6900:]))*1000.,rescue=good if equal else -1,over=over,
        guard=int(peak('guard')),issue=int(peak('issue')),
        passed=int(equal and good and not (over or peak('guard'))),slide=result['slide_mm'],
        recovered=result['recovered'],valid=result['control_valid'],peak_N=result['peak_N'],
        sag_mm=pos,coil_mm=pos*t.unit.leverage,peak_A=peak('amps'),peak_V=peak('volts'),
        dynamic_um=np.ptp(m['position'][P.EVENT:])*1.e6,
        copper_uJ=1.e6*m['loss_R'][-1],draw_uJ=1.e6*m['draw'][-1],
        transfer_uJ=1.e6*m['transfer'][-1],arm_uJ=1.e6*m['arm_work'][-1],
        imbalance=peak('energy','balance'),record_mN=1000.*error('asked'),
        floor_um=error('height')*1.e6,signal_N=peak('force'),delay=t.age)


def execute(task):
    stage,page,i=task
    seed,dev,_=r.devices(*task)
    tag=dict(stage=stage,page=page,pair=i)
    row=dict(**tag,available=int(bool(dev)),payload=P.bank(seed)['m'][i])
    if not dev:return row,[],[]
    data=[];traces=[]
    y,z=[r.force(dev,i,seed,drop) for drop in (.55,1.)]
    code=16800+120*page+i
    first,second=[r.inputs(x,stage,code,.010) for x in (y,z)]
    for opt in options():
        m,n=[solve(NATIVE,ob,seed,i,drop,opt) for drop,ob in [(.55,first),(1.,second)]]
        score=explain(y,z,m,n,opt)
        if opt==FIXED:
            check(score['matched'] and score['record_mN']<.001,('locked replay',task,score))
        data.append(dict(**tag,mode=opt.label,**score))
        if stage=='development' and i==next(draw())[-1] and opt.label in (
                'NCC','fixed','NCC_active','ideal','ND91_active','NCC_wrong','NCC_dead'):
            for k in range(P.EVENT-1000,len(y),10):
                traces.append(dict(**tag,mode=opt.label,ms=(k-P.EVENT)*.05,
                            **{name:m[name][k] for name in ('height','speed','shear','position',
                              'velocity','amps','volts','read','trigger','base_load','guard','accel')}))
    print(stage,i,sum(x['matched'] for x in data),sum(x['passed'] for x in data),flush=True)
    return row,data,traces


def combine(data):
    for tag,rows in group(data,['mode']):
        clean=[t for t in rows if t['matched']]
        def n(k):return sum(t[k] for t in clean)
        def peak(k):return max((t[k] for t in clean),default=0.)
        yield dict(**tag,attempts=len(rows),valid=len(clean),rescued=n('rescue'),passed=n('passed'),
             clearance=sum(t['clearance']<18. for t in clean),guard=n('guard'),travel=n('over'),
             rebound=sum(not t['recovered'] for t in clean),amps=peak('peak_A'),volts=peak('peak_V'),
             sag=peak('sag_mm'),energy=peak('draw_uJ'),unbalanced=peak('imbalance'))


def run(record=False,workers=1):
    global NATIVE
    check(1<=workers<=4,'workers')
    NATIVE,meta=library()
    cases=list(draw())
    with base.linked():
        base.load()
        with get_context('fork').Pool(workers) as pool:cases=list(pool.map(execute,cases,chunksize=1))
    roster=[entry[0] for entry in cases]
    data=sum([entry[1] for entry in cases],[])
    traces=sum([entry[2] for entry in cases],[])
    groups=list(combine(data))
    files=write('suspended',[('roster',roster,False),('outcomes',data,True),
                ('groups',groups,False),('traces',traces,True)],record)
    receipt('suspended',INPUTS,dict(n=len(roster),tested=len(data),native=meta),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
