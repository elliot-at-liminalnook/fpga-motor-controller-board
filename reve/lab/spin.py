"""Apply a setup draft to the ordinary 75-set, 20 kHz rotary controller."""
import argparse
from multiprocessing import get_context
from . import intake as z,disks as d,rotary as rot
from .intake import check,api,pulse,wire,w,p,replace,rng,cc,receipt,EVIDENCE
from .disks import ct,np,DT,F32,F64,N
INPUTS=[*z.INPUTS,*d.INPUTS,*rot.INPUTS,rot.__file__,z.__file__,__file__,
        'reve/lab/shaftmotor.hpp','docs/rev-e/SPIN-TEST.md',
        'reve/evidence/intake.json','reve/evidence/disk_cases.json']
DRIVE=None
STEPS=('original','gains','accel','both')


def compile_spin():
    global DRIVE
    fw=z.build()
    lib,info=rot.library('shaftmotor.hpp','el_measured')
    fn=ct.CDLL(str(lib)).el_bridge
    fn.argtypes=[ct.c_int,F32,F64,F64,ct.POINTER(rot.Buffers),F64]
    fn.restype=ct.c_int
    DRIVE=fn
    return dict(setup=fw,library=info)


def adapt(b,draft,estimate=True):
    """Use pulse measurements for E, profile priors for the comparison.

    Declare the inductance ordering (the tested motors are isotropic).
    Isotropize the three physical losses for the rotating integrator.
    No true parameter is used to compute controller coefficients.
    """
    h=b.item
    key,head=h.key,h.req.authority
    e=head.approved
    g=h.winding
    motor=w.winding(key)
    check(h.sensor=='core'and motor.Lq==motor.Ld and draft.revision==h.req.revision,
          'observed assembly')
    y=rng(h.lot,h.i,'electronics',18020)
    c=rot.c
    spec=c.Spec(motor=key,reader=h.sensor,case='rest',n=20,initial=0.,limit=e.current_ceiling,
         supply=12.,span=100.,gain=tuple(y.uniform(-.002,.002,3)),bias=tuple(y.uniform(-.006,.006,3)))
    fit=c.s.Fit(h.pickup,draft.rotor,True,'')
    x=c.prepare(z.WIRE,h.lot,h.i,spec,fit)
    output=rot.package(x,h.stage,N*10)
    _,tables=output.owners
    config,guide,applied,law,_,_=tables
    # Transfer the same assembly's physical parameters to the rotating model.
    config[:3]=np.mean(g.ohm),g.q_H,g.u_H
    config[4]=g.bus
    applied[:6]=g.cap,g.curve,g.clamp,g.fall_delay,g.gap,g.rise
    # A 168 MHz stage counter only during the held commissioning pulse.
    # The operational stage uses the fitted policy and 480 MHz raw timing.
    if estimate:
        avgL=float(np.trace(draft.winding.L)*.5)
        avgR=float(np.trace(draft.winding.R)*.5)
        config[20:22]=avgR,avgL
        guide[:2]=avgL/rot.T
        dt=rot.sc.s.b.TS
        ki=avgR*dt*(2.*np.pi*draft.bandwidth)
        law[2:5]=ki/np.expm1(avgR*dt/avgL),ki/np.expm1(avgR*dt/avgL),ki
    check(abs(config[22]-draft.rotor.K)<1.e-10 and abs(config[19]-e.current_ceiling)<1.e-10
          and law[-1]==12 and config[29]==3 and config[31]==0.,'policy mapping')
    return output


def instance(sample,draft,k):
    b=sample.item
    initial=d.scenario(b.lot,b.i,b.key,k)
    m=replace(initial.true,K=b.pickup.machine.K,supply=b.winding.bus)
    law=replace(initial.control,K=draft.rotor.K)
    return replace(initial,true=m,control=law)


def evaluate(data,case,style):
    law,plant,route,_,out=d.arguments(case,style)
    result=DRIVE(N,law,plant,route,ct.byref(data),out)
    check(result>=0,'configuration '+str(result))
    return result,d.split(out)


def tryout(key='M83',i=11991):
    print(compile_spin(),flush=True)
    sample=z.baseline(key,'development',i,z.WIRE,z.PULSE)
    draft=api.review(sample.item.req,sample.packet,3150.)
    data=adapt(sample,draft)
    for a in (0,1):
        case=instance(sample,draft,a)
        result,q=evaluate(data,case,'learn')
        print(result,case.true,d.metrics(case,q,'learn'),flush=True)
        print('work',q['shaft'][-1],q['source'][-1],q['net'][-1],flush=True)
        if result:continue
        for kind in ['estimated','request','simple']:
            for dt in (0.,.00025,.00036,.00045):
                f=d.estimate(case,result,q,radius=.014,obs=kind,delay=dt)
                print(kind,dt,*[round(u,5)for u in (f.inertia/case.true.inertia,f.sliding/case.true.sliding,
                      f.viscous/case.true.viscous,f.validation,f.condition)],f.reason()[:20],flush=True)

CONFIRM=range(12110,12118)
SELECT=range(12100,12103)
STEPS=(*STEPS,'nameplate')


def compact(z,rc,a,style):
    if rc:
        return {k:''for k in ('rms_mrad','peak_mrad','largest_speed','motion','amp',
           'max_torque','rms_amp','cost_J','avg_bias','end_speed','saturated','command_span',
           'peak_angle','mechanical_work','bridge_work','link_work','work_gap','voltage_clip',
           'torque_err','q_err','peak_proxy','proxy_err','sweep')}
    p=d.metrics(a,z,style)
    gap=z['source'][-1]-z['shaft'][-1]
    delay=DT*.5
    torque=d.fit.align(z['estimated'],DT,delay)
    return dict(**p,mechanical_work=z['shaft'][-1],
                bridge_work=z['source'][-1],link_work=z['net'][-1],work_gap=gap,
                voltage_clip=int(z['limited'].sum()),
                torque_err=np.std(z['torque']-z['amps']*a.control.K),
                q_err=np.std(z['iq']-z['amps']),peak_proxy=max(abs(torque)),
                proxy_err=np.std(z['estimated']-z['torque']),
                sweep=len(z['x'])*10)


def trial(job):
    lot,i,key=job
    base=z.baseline(key,lot,i,z.WIRE,z.PULSE)
    initial=dict(lot=lot,id=i,motor=key)
    try:draft=api.review(base.item.req,base.packet,3150.)
    except api.Refusal as exc:
        return dict(**initial,blocked=str(exc),ohms='',uH='',scale_K='',kp='',ki=''),[],[],[],[]
    driven=adapt(base,draft)
    prior=adapt(base,draft,False)
    # Reject any accidental change of the hidden plant or stored analog draws.
    for j,(x,y)in enumerate(zip(driven.owners[1],prior.owners[1],strict=True)):
        same=x==y
        allow={0:[20,21],1:[0,1],3:[2,3,4]}.get(j,[])
        same[allow]=True
        check(same.all(),'physical setting altered by a controller estimate')
    data=driven.owners[1]
    setup=dict(**initial,blocked='',ohms=data[0][20],uH=data[0][21]*1.e6,
               scale_K=data[0][22],kp=data[3][2],ki=data[3][4])
    shots=[];out=[];rows=[];history=[]
    assembled=[]
    for setting in (0,1):
        physical=instance(base,draft,setting)
        rc,q=evaluate(driven,physical,'learn')
        settings=dict(**initial,position=setting)
        baseline=compact(q,rc,physical,'learn')
        out.append(dict(**settings,method='learn',status=rc,message='',**baseline))
        target=None
        for source,delta in [(b,delay)for b in ('estimated','request','simple')
                             for delay in (0,150,250,350)]:
            tag=dict(**settings,method=source,delay_us=delta,
                     truth_J=physical.true.inertia,truth_b=physical.true.viscous,
                     truth_c=physical.true.sliding,truth_k=physical.true.K)
            fit=None
            try:
                fit=d.estimate(physical,rc,q,radius=.014,obs=source,delay=delta*1.e-6)
                reason=fit.reason()
            except d.Refusal as exc:reason=str(exc)
            if source=='estimated'and delta==250:target=fit
            rows.append(dict(tag,J=fit.inertia if fit else '',b=fit.viscous if fit else '',
                c=fit.sliding if fit else '',relative=fit.validation if fit else '',reason=reason,
                J_error=fit.inertia/physical.true.inertia-1. if fit else '',
                b_error=fit.viscous/physical.true.viscous-1. if fit else '',
                c_error=fit.sliding/physical.true.sliding-1. if fit else ''))
        assembled.append(target)
        def keep(t,name,z):
            path=d.reference(t)
            for n in range(0,N,4):
                history.append(dict(**settings,method=name,ms=n*.5,goal=path[n,0],
                        **{k:float(v[n])for k,v in z.items()}))
        log=(i==min(CONFIRM)and setting==1)
        if log and not rc:keep('learn','learn',q)
        for method in STEPS:
            try:
                law=physical.control
                if method not in ('nameplate','original'):
                    if not target:raise d.Refusal('No commissioned mechanical record')
                    law=d.tuned(target,law,9.,method)
                case=replace(physical,control=law)
                err,v=evaluate(prior if method=='nameplate'else driven,case,'test')
                if log and not err:keep('test',method,v)
                reason='motion truncated'if err else ''
            except d.Refusal as exc:
                err,v,case,reason=-1,{},physical,str(exc)
            out.append(dict(**settings,method=method,status=err,message=reason,
                     **compact(v,err,case,'test')))
    try:
        if not all(assembled):raise d.Refusal('No response estimate.')
        ratio=d.fit.ratio(*assembled,d.STATION)
        reason=assembled[0].reason()or assembled[1].reason()
    except d.Refusal as exc:
        reason=str(exc);ratio=''
    shots.append(dict(**initial,scale=ratio,
        delta=physical.actual_add,predicted=physical.control.K/physical.true.K,
        error=ratio*physical.true.K/physical.control.K-1. if ratio!=''else '',reason=reason))
    return setup,rows,out,shots,history


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    fw=compile_spin()
    jobs=[(lot,i,name)for lot,ix in [('selection',SELECT),('confirmation',CONFIRM)]
                for i in ix for name in d.DESIGNS]
    data=[];motion=[];frames=[];observations=[];pair=[]
    with get_context('fork').Pool(workers)as pool:
        for j,(start,r,x,a,b)in enumerate(pool.imap(trial,jobs)):
            data.append(start);motion+=x;frames+=b;observations+=r;pair+=a
            print(j+1,len(motion),start['blocked'],flush=True)
    files=cc.write('spin',[('startup',data,False),('motion',motion,False),('estimation',observations,True),
                    ('mass',pair,False),('history',frames,True)],record)
    receipt('spin',INPUTS,dict(compilers=fw,cases=len(data),episodes=len(motion),
                complete=sum(int(not x['status'])for x in motion)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
