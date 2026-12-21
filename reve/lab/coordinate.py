"""Independent torque check after choosing the optical layout on new challenges."""
import argparse
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from ..controller import spatial,coast,registration,identify
from . import gate_check as gc,whole as wh,wire,coast_compare as cc,openrotor as p,reciprocity
from .records import EVIDENCE,check,receipt

LOT='confirmation'
IDS=range(2450,2466)
PORTS=wh.before.PORTS
CASES=('plain','unequal','pitch','extra','six','distorted','trapezoid','shaft',
       'iron','periodic_edge','clock','shift','invert','scale','wrong_mark')
GEOMETRY=(96,50.3,6)
INPUTS=[*wh.INPUTS,*gc.INPUTS,__file__,wh.__file__,registration.__file__,EVIDENCE/'pickup.json']


def assembly(fn,lot,i,motor,reader,f):
    d=p.setup(motor,reader,'local',lot,i,f)
    if f in ('unequal','trapezoid'):
        d=replace(d,machine=wh.before.Foreign(**vars(d.machine),shape=f))
    if f=='six':
        d=replace(d,sensor=replace(d.sensor,bias=d.sensor.bias+((.54*p.RAD,2.,6),)))
    fault={'periodic_edge':'periodic','wrong_mark':'flipped_mark'}.get(f,f)
    turns=p.observations(fn,d,lot,i,fault)
    return d,turns,fault


def geometry(fn,d,lot,i,fault):
    n,a,h=GEOMETRY
    sensor=d.sensor
    if fault=='shift':
        sensor=replace(sensor,zero=sensor.zero+.03)
    if fault=='six':fault='plain'   # already in the actual motor sensor
    poses=[]
    for j,pos in enumerate((a,gc.B)):
        y=gc.sample(fn,lot,i,sensor.kind,n,pos,h,fault,sensor,pose=j)
        poses.append(gc.repeat.check_interval(y[2],y[4]))
    return poses


def safety(d,fit):
    metric=p.score(d,fit)
    theta=np.arange(4096)*p.T/4096
    chart=(fit.axis(d.sensor.quantized(theta))-fit.phi)/fit.m
    errors=p.delta(chart,theta*d.sensor.sign+d.sensor.zero)
    offset=np.angle(np.exp(1j*errors).mean())
    residue=p.delta(errors,offset)/p.RAD
    rms=p.rms(residue)
    worst=max(abs(residue))
    return dict(electrical=metric['credible'],rms_e=metric['angle_rms_deg'],
           rms_m=rms,peak_m=worst,geometry=int(rms<=.05 and worst<=.15),
           scale_pct=metric['actual_scale_error_pct'],identity=metric['identity'])


def record(d,model,reason,ordinal,method,noise=None):
    keys='electrical rms_e rms_m peak_m geometry scale_pct identity'.split()
    scores='within rms_pct worst_pct peak_ratio'.split()
    vals=dict.fromkeys(keys+scores,'')
    ok=clear=0
    noisy=alg=''
    if model is not None:
        fit=model if method=='previous' else model.base
        mag=4 if method=='previous' else 0
        vals.update(safety(d,fit))
        v=reciprocity.physical(d,model,'magnitude',mag)
        vals.update({key:v[key] for key in scores})
        ok=int(vals['electrical'] and vals['within'])
        clear=int(ok and vals['geometry'])
        noisy=reciprocity.physical(d,model,'magnitude',mag,noise=noise)['rms_pct']
        alg=100*model.held_rms if hasattr(model,'held_rms') else ''
    return dict(**ordinal,method=method,issued=int(not reason),why=reason,
           fit=int(model is not None),usable=int(ok and not reason),wrong=int(not ok and not reason),
           all_good=int(clear and not reason),geometry_or_drive_bad=int(not clear and not reason),
           filtered=int(bool(reason) and ok),**vals,read_rms=noisy,predicted=alg)


def exercise(fn,i,motor,reader,f,lot=LOT):
    d,t,fault=assembly(fn,lot,i,motor,reader,f)
    base=coast.review(t[:4],t[4:],d.case,'detail')
    initial=base.warning(d.case)
    cols=dict(index=i,motor=motor,encoder=reader,case=f)
    noise=p.rng(lot,i,'noise',13100).normal(0.,d.sensor.sigma,8192)
    data=[record(d,base.model,initial,cols,'previous',noise)]
    for method in ('spatial','optical'):
        try:
            if method=='spatial':m=spatial.learn(t[:4],t[4:],d.case,base)
            else:m=registration.anchored(t,d.case,*geometry(fn,d,lot,i,fault))
        except identify.Refusal as exc:
            m=None
            reason=str(exc)
        else:reason=m.warning()
        data.append(record(d,m,reason,cols,method,noise))
    return data


def block(args):
    fn,i=args
    return [r for (m,s) in PORTS for f in CASES for r in exercise(fn,i,m,s,f)]


def report(rows):
    result=[]
    for key,g in cc.group(rows,['case','method']):
        a=[r for r in g if r['issued']]
        def total(n):return sum(int(r[n]) for r in g)
        q=lambda k,t=.95:cc.quantile(a,k,t)
        result.append(dict(**key,attempts=len(g),proposed=len(a),torque_and_angle=total('usable'),
              mistaken=total('wrong'),position_also=total('all_good'),
              denied_known_good=total('filtered'),uncomputed=len(g)-total('fit'),
              wrong_orientation=sum(1-r['identity'] for r in a),rms_m95=q('rms_m'),angle95=q('rms_e'),
              torque50=q('rms_pct',.5),torque95=q('rms_pct'),noisy95=q('read_rms')))
    return result


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    lib,flags=wire.library()
    fn=wire.connect(lib)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for a in pool.map(block,[(fn,i) for i in IDS]):
            rows+=a
            print(a[0]['index'],len(rows),flush=True)
    check(len(rows)==3*len(PORTS)*len(CASES)*len(IDS),'count')
    files=cc.write('coordinate',[('summary',report(rows),False),('trials',rows,True)],record)
    receipt('coordinate',INPUTS,dict(lot=LOT,ids=list(IDS),optical=GEOMETRY,forms=CASES,
        ports=PORTS,commands=flags),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
