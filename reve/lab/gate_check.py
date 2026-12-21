"""Relocate one gate to stress the equal-edge assumption without using truth."""
import argparse
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from ..controller import repeat,marks,identify
from . import gate_search as gs,optical as o,openrotor as p,wire,coast_compare as cc
from .records import EVIDENCE,receipt,check

TRIAL='docs/rev-e/OPTICAL-TRIAL.md'
INPUTS=[*gs.INPUTS,__file__,repeat.__file__,EVIDENCE/'optical.json',TRIAL]
LOT='challenge'
MAIN=range(2350,2414)
DEVICES=range(2350,2374)
FAULTS=('periodic','common','extra','six','radius','systematic','radius_slope',
        'axial','miss','swap','clock','delayed','slip','packet','latency','dull','loose',
        'shaft','repeat','jump','iron')
POSES=((96,60.,4),(96,50.3,6))
B=136.


def sample(fn,lot,i,key,n,angle,order,fault,sensor=None,pose=0,scale=.08):
    # Exact motor family doesn't change simulated position input physics.
    # The wheel is unchanged during repositioning. B is reinstalled with
    # a new radius and angle, A stays. Motion and read noise are fresh.
    g=p.rng(lot,i,'assembly',10800)
    size=o.Build()
    if fault=='dull':size=replace(size,shape=.000042,repeat=.000025)
    if fault=='loose':size=replace(size,setting=.0007,edge=.00022,plate=.00048,angle_sd=1.8*o.A)
    if sensor is None:
        sensor=o.reader(lot,i,key,{'periodic':'plain','common':'plain',
                                'repeat':'periodic'}.get(fault,fault))
    if fault=='six':sensor=replace(sensor,bias=sensor.bias+((.54*o.A,2.,6),))
    if fault=='jump' and pose:sensor=replace(sensor,zero=sensor.zero+.16)
    disk=o.wheel(lot,i,n,angle*o.A,size,'systematic' if fault=='radius_slope' else fault)
    if fault=='radius_slope':disk=replace(disk,radii=(disk.radii[0],disk.radii[1]+.0012))
    if pose:
        disk=replace(disk,radii=(disk.radii[0],disk.radii[1]+g.normal(0.,size.setting)),
                       positions=(0.,disk.positions[1]+g.normal(0.,size.angle_sd)))
    if fault=='latency':
        dt=disk.gate_latency.copy()
        dt[1,:]+=.00032
        disk=replace(disk,gate_latency=dt)
    if fault=='iron':
        # Two ports see a shaft-synchronous error even with no edge skew.
        # Use their actual physical phase at the time of beam crossing.
        h=disk.threshold.copy()
        for channel in range(2):
            h[channel]+=disk.radii[channel]*.0032*np.sin(disk.fixed(channel)*2.)
        disk=replace(disk,threshold=h)
    _,_,_,_,age,update=p.SENSORS[key]
    lead=(age+.5*update-13.)*1.e-6
    if fault=='clock':lead+=.00042
    if fault=='delayed':lead+=.00015
    sets=[]
    for j,speed in enumerate(o.SPEEDS):
        history=j+100*pose
        # 'shaft' changes the kinematic coordinate measured by both
        # optical pickups. The deployed reader remains on the original shaft.
        warp=(lambda x:x+scale*np.sin(2*x)/2) if fault=='shaft' else None
        r,t=o.simulate(fn,sensor,disk,lot,i,history,speed,o.RATE,fault,warp)
        sets.append((r,t))
    cfg=marks.Procedure(n,order,1./o.RATE,lead,angle*o.A,22.,True)
    return sensor,disk,[a for a,b in sets],[b for a,b in sets],cfg


def inspect(data):
    try:
        result=repeat.check_interval(data[2],data[4])
    except identify.Refusal as exc:
        return None,str(exc)
    return result,result.warning()


def challenge(fn,i,reader,pose,fault,lot=LOT):
    n,angle,order=pose
    a=sample(fn,lot,i,reader,n,angle,order,fault)
    b=sample(fn,lot,i,reader,n,B,order,fault,pose=1)
    first,fit=o.evaluate(a,lot,i)
    second,_=o.evaluate(b,lot,i)
    c1,why=inspect(a)
    c2,again=inspect(b)
    two=why or again
    comp=peak=''
    if c1 and c2:
        two,d,e=repeat.compare(c1,c2)
        comp=d/o.A
        peak=e/o.A
    width=min(first['available_um'],second['available_um'])
    room=min(first['air_um'],second['air_um'])
    # Fitted map, usable geometry, and correct pairing are separate facts.
    # Missing truth for a map that could not be fitted stays unknown.
    ok=bool(fit and first['met'] and not first['mismatch'] and width>250 and room>0)
    return dict(index=i,encoder=reader,order=order,nominal_deg=angle,fault=fault,**first,
            shift_spacing_deg=c1.spacing/o.A if c1 else '',
            repeat_issued=int(not why),repeat_bad=int(not why and not ok),repeat_why=why,
            moved_issued=int(not two),moved_bad=int(not two and (not ok or second['mismatch']>0)),
            moved_known_good_refused=int(bool(two) and ok and not second['mismatch']),
            unwitnessed=int(not fit),mispaired_again=second['mismatch'],second_met=second['met'],
            comp_deg=comp,comp_max=peak,moved_why=two)


def batch(args):
    fn,i=args
    key=o.READERS[(i-MAIN[0])%4]
    return [challenge(fn,i,key,pose,f) for pose in POSES
             for f in (('plain',*FAULTS) if i in DEVICES else ('plain',))]


def table(rows):
    out=[]
    for props,group in cc.group(rows,['order','fault']):
        def s(c):return sum(int(r[c]) for r in group)
        def q(c,cond='moved_issued'):return cc.quantile([r for r in group if r[cond]],c,.95)
        out.append(dict(**props,devices=len(group),fitted=s('fitted'),propose=s('issued'),
          wrong=s('accepted_bad'),steady=s('repeat_issued'),steady_wrong=s('repeat_bad'),
          moved_proposals=s('moved_issued'),false=s('moved_bad'),
          rejected_known_good=s('moved_known_good_refused'),unknown=s('unwitnessed'),
          wrong_edges=s('mismatch')+s('mispaired_again'),
          raw95=q('raw','fitted'),static95=q('rms','fitted'),accepted95=q('rms'),
          admitted_noise95=q('noise_rms'),repeat95=q('comp_deg')))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    lib,flags=wire.library()
    fn=wire.connect(lib)
    data=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for rows in pool.map(batch,[(fn,i) for i in MAIN]):
            data+=rows
            print(rows[0]['index'],len(data),flush=True)
    check(len(data)==(len(MAIN)+len(DEVICES)*len(FAULTS))*len(POSES),'attempts')
    stats=table(data)
    files=cc.write('pickup',[('cases',stats,False),('trials',data,True)],record)
    receipt('pickup',INPUTS,dict(lot=LOT,commands=flags,layouts=POSES,check_deg=B,
            devices=list(MAIN),stressed=list(DEVICES),faults=FAULTS),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
