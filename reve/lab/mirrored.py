"""Test a moving-mass calibration proposal through the switched motor."""
import argparse
from multiprocessing import get_context
from . import spin as s, parabola as pb
from .spin import ct,d,z,DT,cc,np,rot,rng,api,replace,check,N,receipt
from ..controller import mirror as m
from .parabola import fit,theory,Refusal,MASS
INPUTS=[*s.INPUTS,s.__file__,*pb.INPUTS,pb.__file__,m.__file__,__file__,
      'reve/lab/gravity_motor.hpp','docs/rev-e/MIRROR-TEST.md',
      'reve/evidence/spin.json','reve/evidence/gravity.json']
SELECTION=('plain','paired_error','angle','cut','far')
NORMAL=(*SELECTION,'mount','friction','low_angle')
CHALLENGE=('scale','clock','alias','tilt','angle','sag','extra','load','narrow',
           'low_tilt','eccentric','oblique','slant')
MODELS=('forward','sine','projected')


def build():
    info=z.build()
    lib,compiler=rot.library('gravity_motor.hpp','el_tilted')
    tool=ct.CDLL(str(lib)).el_bridge
    tool.argtypes=[ct.c_int,s.F32,s.F64,s.F64,ct.POINTER(rot.Buffers),s.F64]
    tool.restype=ct.c_int
    s.DRIVE=tool
    return dict(electric=info,compiled=compiler)


def unit(b,draft,name,j):
    h=b.item
    lot,i,key=h.lot,h.i,h.key
    parent=pb.physical(lot,i,key,'scale'if name=='alias'else
                       'tilt' if name=='low_tilt'else name,j)
    # Recover exact mechanical model inputs from the reduced benchmark.
    # The independent constant bearing bias is unchanged with a moving mass.
    bias=d.scenario(lot,i,key,0).true.bias
    p=parent.true
    sign=1 if p.spring>=0 else -1
    phi=np.arctan2(sign*(p.bias-bias),sign*p.spring)
    if name=='low_angle':phi+=.060
    if name=='oblique':phi+=.26
    if name=='slant':phi+=.20+.06*j
    scale=.91 if name in ('paired_error','cut','low_angle','alias','low_tilt')else 1.
    if name=='sag':scale=1.-j*.05
    local=replace(draft,rotor=replace(draft.rotor,K=draft.rotor.K*scale))
    k=h.pickup.machine.K
    load=replace(p,direction=phi,bias=bias,spring=sign*np.hypot(p.bias-bias,p.spring),
                 K=k,supply=h.winding.bus)
    case=replace(parent,true=load,name=name,control=replace(parent.control,K=local.rotor.K))
    return case,s.adapt(b,local)


def episode(case,data,j,reverse,save):
    law,plant,route,_,out=d.arguments(case,'learn')
    if reverse:
        route=route.copy()
        route[:,:3]*=-1
    # Keep the measured transfer interval and timing process. Randomize
    # encoder and current noise separately between starts.
    stream=rng(case.lot,case.identifier,'noise',37000+j*2+int(reverse))
    data.seed=int(stream.bit_generator.random_raw())
    spec=data.owners[1]
    noise=spec[-1].reshape((-1,2))
    stream.shuffle(noise[:,0])
    status=s.DRIVE(N,law,plant,route,ct.byref(data),out)
    a=d.split(out)
    signal=fit.align(a['estimated'],DT,.00025)
    dt=DT*(1.04 if case.name=='clock'else 1.)
    record=fit.Motion(case.key,j,dt,a['angle'],signal,status==0)
    fields=dict(lot=case.lot,index=case.identifier,motor=case.motor,case=case.name,
             position=j,reverse=int(reverse),offset=case.true.direction,arm=case.actual_add,
             scale=case.control.K/case.true.K,status=status,peak=max(a['current_peak']),
             clip=int(sum(abs(a['amps'])>=case.control.amps-1e-6)),extreme=max(abs(a['x'])))
    traces=[]
    if save:
        for i in range(0,N,8):
            traces.append(dict(position=j,reverse=int(reverse),ms=i*.5,
                request=route[i,0],shaft=a['x'][i],encoder=a['angle'][i],
                motor=a['torque'][i],proxy=signal[i],demand=a['amps'][i],current=a['iq'][i]))
    return record,fields,traces


def analyze(method,forward,back,initial,low,high):
    normal=max(abs(low-1.),abs(high-1.))<=.05
    result=dict(**initial,model=method,low=low,high=high,normal=int(normal),estimate='',error='',
                reliable=0,fitted='',held='',condition='',outcome='unresolved',reason='',
                J1='',J2='',J3='',G1='',G2='',G3='')
    try:
        if not forward:raise Refusal('Setup refused.')
        if method=='forward':x=theory.fit_three(forward,'zero')
        else:x=m.fit_three(forward,back,method=='projected')
        result.update(fitted=x.fitted_error,held=x.held_error,condition=x.condition,
                   J1=x.inertia[0],J2=x.inertia[1],J3=x.inertia[2],
                   G1=x.gravity[0],G2=x.gravity[1],G3=x.gravity[2])
        k=theory.infer(x.inertia,x.gravity,MASS)
        err=max(abs(k/low-1.),abs(k/high-1.))
        result.update(estimate=k,error=err,reliable=int(err<=.05))
        if max(x.fitted_error,x.held_error)<=.18:
            result.update(outcome='false_alarm' if normal else 'alarm')
        theory.grade(x,MASS)
        result.update(outcome='consistent'if normal else 'miss')
    except Refusal as exc:result.update(reason=str(exc))
    return result


def trial(job):
    lot,i,key,name,models=job
    base=z.baseline(key,lot,i,z.WIRE,z.PULSE)
    log=[];forward=[];back=[];history=[];rows=[]
    initial=dict(lot=lot,index=i,motor=key,case=name,blocked='')
    try:
        draft=api.review(base.item.req,base.packet,3150.)
        for j in range(3):
            c,data=unit(base,draft,name,j)
            for reverse,bucket in [(False,forward),(True,back)]:
                take=lot=='confirmation'and i==12310 and key=='D63'and name=='angle'
                q,x,y=episode(c,data,j,reverse,take)
                bucket.append(q)
                log.append(x)
                history.extend(y)
    except Refusal as exc:
        initial.update(blocked=str(exc))
    scale=[x['scale']for x in log]or [1.]
    for model in models:rows.append(analyze(model,forward,back,initial,min(scale),max(scale)))
    return rows,log,history


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    info=build()
    rows=[];episodes=[];traces=[];order=[]
    with get_context('fork').Pool(workers)as pool:
        for lot,ids,cases in [('selection',range(12300,12303),SELECTION),
            ('confirmation',range(12310,12318),NORMAL),('challenge',range(12340,12344),CHALLENGE)]:
            models=MODELS if lot=='selection'else [order[0]['model']]
            jobs=[(lot,i,key,name,models)for i in ids for key in d.DESIGNS for name in cases]
            fresh=[]
            for n,(a,b,c)in enumerate(pool.imap(trial,jobs)):
                fresh+=a;episodes+=b;traces+=c
                if n%12==0:print(lot,n,len(episodes),flush=True)
            if lot=='selection':
                for method,g in cc.group(fresh,['model']):
                    errors=[x['error']for x in g if x['error']!='']
                    order.append(dict(**method,miss=sum(x['outcome']=='miss'for x in g),
                        confirmed=sum(x['reliable'] and x['outcome']=='consistent'for x in g),
                        p95=np.quantile(errors,.95) if errors else 1.e9))
                order.sort(key=lambda x:(x['miss'],-x['confirmed'],x['p95']))
                print(order,flush=True)
            rows.extend(fresh)
    scores=[]
    for tag,v in cc.group(rows,['lot']):scores.extend(dict(**tag,**x)for x in pb.scores(v))
    files=cc.write('mirrored',[('selection',order,False),('scores',scores,False),
             ('trials',rows,True),('episodes',episodes,True),('trace',traces,True)],record)
    receipt('mirrored',INPUTS,dict(compiler=info,tests=len(rows),chosen=order[0]['model'],
            episodes=len(episodes),aborted=sum(bool(x['status'])for x in episodes)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
