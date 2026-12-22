"""Change the plant's contact stack only in the isolated two-M4 test."""
from contextlib import contextmanager
import json
from pathlib import Path
import shutil
import sys
from unittest.mock import patch
import numpy as np

from . import arm_job as core
from .arm_job import a,p,g,need,digest,cupboard,check,EMPTY,data_hash
from revc.variants import unique


def install(wd):
    core.install(wd)
    # Fixed wall and passive replaceable tip. Both are massless. Their
    # series path is in parallel with one lumped, one-sided dashpot.
    old=wd/'plant/serial_arm.hpp'
    body=unique(old.read_text(),'    double barrier=1.,contact=0.,damping=0.;','''
    double barrier=1.,contact=0.,damping=0.,spring=0.,travel=0.;
    double soft() const {return spring>0.?spring*contact/(contact+spring):contact;}
    double full() const {return spring>0.?travel*(1.+spring/contact):1.e6;}
    double elastic(double d) const {
        return d*soft()+(contact-soft())*std::max(0.,d-full());
    }
    double potential(double d) const {
        auto extra=std::max(0.,d-full());
        return .5*soft()*d*d+.5*(contact-soft())*extra*extra;
    }''')
    old.write_text(unique(body,'.5*contact*compression*compression','potential(compression)'))
    old=wd/'plant/flex_arm.hpp'
    old.write_text(unique(old.read_text(),'double force=depth*contact+viscous;',
                          'double force=elastic(depth)+viscous;'))
    old=wd/'plant/hand_stop.hpp'
    old.write_text(unique(old.read_text(),'depth*arm.contact+','arm.elastic(depth)+'))
    p.arm_bench.patch(wd,"arm_trial.cpp",
            ("        sensors.configure(std::cin);","""        sensors.configure(std::cin);
        require(bool(std::cin>>arm.spring>>arm.travel>>arm.damping) &&
                arm.spring>=0. && arm.travel>=0. && arm.damping>=0.,"contact model");"""))


@contextmanager
def energy(k,stroke):
    """Reconstruct the force split and potential from kinematics independently.

    Substitute the original linear object's energy before the unchanged
    rigid-body, velocity, backup and drive cut checks. Keep the original
    frame array intact for peak and balance calculations.
    """
    orig=p.F.verify_energy
    def verify(item,y,u):
        x,z=p.arm_trial.fingertip(y['H_q'],y['arm_q'],item.body())
        wall=item.barrier
        d=np.maximum(0.,z-item.height_mm*.001)
        tip=np.minimum(stroke,d/(1.+k/wall)) if k else np.zeros_like(z)
        energy=.5*(k*tip**2+wall*(d-tip)**2)
        return orig(item,y|dict(stored=y['stored']-energy+.5*wall*d*d),u)
    with patch.object(p.F,'verify_energy',verify):yield


def moving_mass(c,y,index):
    # Compare a locked-shaft impact scale against the actual flexible simulation.
    b=c.spec.body()
    plan=p.arm_trial.lb.model(b,c.spec.backup)
    i=max(0,index-1)
    h,e=y['H_q'][i],y['arm_q'][i]
    a1=b.upper*np.cos(h)
    a2=(b.reach-b.upper)*np.cos(h+e)
    jac=np.array([a1+a2,a2])
    cross=(plan['elbow_Nm']/a.G)*b.upper*(np.cos(e)-1.)
    mass=np.array([[plan['HH']+2.*cross,plan['HE']+cross],
                   [plan['HE']+cross,plan['EE']]])
    effective=1./jac.dot(np.linalg.solve(mass,jac))
    v=jac.dot([y['H_w'][i],y['arm_w'][i]])
    return float(effective),float(v)


def simulate(wd,tool,x):
    speed,depth,wall,spring,mm,id_,drag,name,variant=x
    options=dict(barrier=wall,delay=0)
    if variant=='loaded':options.update(load=.25)
    if variant=='late':options.update(delay=3)
    if variant=='slack':options.update(clearance=.15)
    if variant=='refine':options.update(steps=2)
    if variant=='missing':options.update(multiplier=0.)
    if variant=='weak':options.update(primary=12000.)
    c=p.Check(p.approach.make(name,speed,depth,**options))
    # Name and therefore sensor noise are matched between pad alternatives.
    g.grid.LOAD[c.label]=c.spec.load
    t,d=core.prepare(c,0,id_,'test',0)
    from dataclasses import replace
    t=replace(t,body=t.body+' '+str(spring)+' '+str(mm*.001)+' '+str(drag))
    (data,),entry=p.packet(wd,tool,[t])
    with energy(spring,mm*.001):
        s,z,metric,n=core.audit(wd,c,t,data,d,id_,0)
    row,trace=core.results(c,t,id_,0,'test',data,z,s,metric,n)
    arr=data[0]
    i=p.arm_trial.first(arr['force']>0.)
    peak=int(np.argmax(arr['force']))
    touch=int(row['reported'])
    tip=0.
    if spring:
        tip=min(mm,max(arr['depth'])*1000.*wall/(wall+spring))
    mass,v=moving_mass(c,arr,i if i>=0 else peak)
    kink=mm*(1.+spring/wall)
    at_limit=bool(spring and max(arr['depth'])*1000.>=kink)
    end=float(np.max(arr['force'][-100:]))
    accepted=(row['trip']==-1 and i>=0 and touch>=i and not at_limit and end<=1.)
    # Independent undamped impact, all kinetic energy initially along contact normal.
    eff=spring*wall/(spring+wall) if spring else wall
    joules=.5*mass*v*v
    crossing=.5*(kink*.001)**2*eff
    estimate=(np.sqrt(2.*joules*eff) if not spring or joules<=crossing else
            np.sqrt((spring*mm*.001)**2+2.*wall*(joules-crossing)))
    def around(field):return float(np.max(np.abs(field)))
    result=dict(profile=speed,height_mm=depth,wall_Nmm=wall*.001,spring_Nmm=spring*.001,
              stroke_mm=mm,damping=drag,variation=variant,first_touch=i,time_ms=i*.05 if i>=0 else '',
              force_lag_ms=(touch-i)*.05 if i>=0 and touch>=0 else '',peak_at=peak,
              peak_after_ms=(peak-i)*.05 if i>=0 else '',
              mass_kg=mass,speed_m_s=v if i>=0 else '',
              peak_depth_mm=1000.*max(arr['depth']),pad_mm=tip,bottom=int(at_limit),
              energy_peak_N=estimate if i>=0 else '',final_N=end,complete=int(accepted),
              balance_mJ=1000.*around(arr['mismatch']),hit_mJ=joules*1000. if i>=0 else '')
    row.update({key:round(float(v),9) if isinstance(v,(float,np.floating)) else v for key,v in result.items()})
    entry.update(array=data_hash(z.tobytes()),packets=digest(wd/'packets.log'),command=digest(wd/'decision.log'))
    for value in trace:
        value.update({key:row[key] for key in ('profile','height_mm','wall_Nmm','spring_Nmm','stroke_mm','damping','variation')})
    print(speed,depth,wall,spring,mm,id_,drag,variant,row['trip'],round(row['peak_N'],3),
        row['bottom'],round(end,2),int(accepted),flush=True)
    return dict(receipt=entry,trial=row,trace=trace)


def run(requests):
    out=cupboard()
    a.STORE.mkdir(parents=True,exist_ok=True)
    file=Path("reve/out/region_normal.npy")
    check(np.load(file,allow_pickle=False))
    shutil.copyfile(file,a.STORE/file.name)
    with p.fixture(install) as (wd,tool,info):
        meta=dict(build=info,**{k:digest(wd/k) for k in ('m4/arm_trial.cpp',
                   'plant/hand_stop.hpp','plant/flex_arm.hpp','plant/serial_arm.hpp')})
        cases=[simulate(wd,tool,x) for x in requests]
    (out/'arm.json').write_text(json.dumps(dict(meta=meta,cases=cases),allow_nan=False))


if __name__=='__main__':run(json.loads(sys.argv[1]))
