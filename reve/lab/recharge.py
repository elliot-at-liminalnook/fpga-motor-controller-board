"""How close can the stocked gate drivers keep their high-side supplies?"""
from dataclasses import dataclass
from . import floating as fl,driver_check as d
from .floating import r,h,p,m,f,ct,ARRAY,np,build,replace,get_context,product,check
from .driver_check import argparse,EVIDENCE,receipt,patch
from .records import OUT
C='reve/lab/recharge.c'
INPUTS=[*fl.INPUTS,fl.__file__,*d.INPUTS,d.__file__,__file__,C,EVIDENCE/'driver_check.json']
STAND=CHARGE=None
NF=(470.,1000.,2200.)


@dataclass(frozen=True)
class Rail:
    use:r.Use
    path:r.Path
    nf:float
    nominal:float
    floor:float
    ceiling:float
    clamp:float
    init:float


def circuit(name,stress,nf,level=None):
    """Interpolate from the 0.1 mA and strong-current points on the same corner."""
    gan=name in ('small','slow')
    check(gan or name=='interlock','which supply')
    if gan:
        feed=5.05 if stress else 5.
        diode,full,current,slope=(.65,1.,.1,3.6) if stress else (.45,.90,.1,1.85)
        gate=34. if stress else 28.
        idle,loss,back=(2.5,9.,1.)if stress else (1.5,.15,.1)
        V=4.5 if stress else 5.
        low,high,entry=4.,5.5,4.45
        ohm=2 if stress else 1.5
        recovery=4.
    else:
        feed=11.4 if stress else 12.
        diode,full,current,slope=(.85,1.,.08,2.5) if stress else (.55,.88,.08,1.5)
        gate=78. if stress else 58.
        idle,loss,back=(.5,.01,.5)if stress else (.2,.001,.1)
        V=16.
        low,high,entry=10.,16.,10.5
        ohm=7 if stress else 4.
        recovery=10.
    path=.7 if stress else .5
    use=r.Use(name,feed if level is None else level,gate,recovery,loss,idle,back,path,ohm,
              10,53.,stress,.7 if stress else .5)
    # The two published diode points do not bound the curve. Straight
    # interpolation from 100 uA to the 80/100 mA point is a hypothesis.
    line=(full-diode)/(current-.0001)
    x=(current+.0001)*.5
    pl=((0.,diode*.76,diode*.24/.0001+path),
           (.0001,diode+.0001*path,line+path),
           (x,diode+line*(x-.0001)+x*path,line+path),
           (current,full+current*path,slope+path))
    return Rail(use,r.Path(pl,current),nf,feed,low,high,V,entry)


def rails(model):
    levels=(4.75,4.95,5.05,5.15,5.20)if model!='interlock'else (10.8,11.4,12.)
    yield 'typ',circuit(model,False,1000.)
    for nf,v in product(NF,levels):
        yield 'upper',circuit(model,True,nf,v)


def compile_solver():
    path,meta=build.build('recharge',[C],c=True,shared=True)
    fn=ct.CDLL(str(path)).regulated
    fn.argtypes=[ct.c_int,ARRAY,ARRAY,ARRAY]+[ct.c_double]*4
    fn.restype=ct.c_int
    return fn,meta


def apply(fn,cap,raw,initial=None):
    initial=cap.init if initial is None else initial
    source=np.ascontiguousarray(raw,dtype=float)
    check(source.ndim==2 and source.shape[1]==3 and np.isfinite(source).all(),'charge')
    data=np.zeros((len(source),5))
    current=cap.use.bias_mA*.001
    k=fn(len(source),np.array(cap.path.steps),source,data,initial,cap.nf,current,cap.clamp)
    check(k==0 and np.isfinite(data).all() and min(data[:,3])>=-1.e-7,'replenishment')
    need=(data[-1,1]-initial)*cap.nf+sum(source[:,0])+current*sum(source[:,1])
    check(abs(need-np.sum(data[:,3]))<1.e-4,'charge balance')
    return data


def independent(fn):
    """Integrate fixed recharge windows with midpoint steps independent of the C solution."""
    for name in ('small','interlock'):
        for high,duty,nf in product((False,True),(.6,.92),NF):
            z=circuit(name,high,nf)
            period=1e9/60000.
            time=period*(1.-duty)-112.
            v=z.use
            packet=v.gate_nC+v.dynamics_nC+v.diode_nC+period*duty*.001*(v.leak_mA+v.back_mA+v.bias_mA)
            x=apply(fn,z,[[packet,time,v.vdd]]*300)
            top=x[-1,1]
            # Numerical closure of one full cycle at the recorded root.
            a=top-packet/nf
            dt=time/1024.
            def velocity(y):return (z.path.iv(v.vdd-y)-v.bias_mA*.001)/nf
            for _ in range(1024):
                a=min(z.clamp,a+dt*velocity(a+.5*dt*velocity(a)))
            discrepancy=abs(top-a)
            check(discrepancy<2.e-6,'recovery disagreement')
            yield dict(model=name,upper=int(high),duty=duty,nf=nf,v=top,delta=discrepancy)


def trials():
    for name,i,speed in product(('small','slow','interlock'),(11680,11684,11688,11692),
                            (0.,24.,-24.,32.,36.)):
        yield name,i,speed


def measure(key):
    name,i,speed=key
    cfg=d.DRIVERS[name]
    take,fn,_,encoder=STAND
    z=h.explicit(p.Load(motor='M83',stage=cfg.stage,gear=10,clean=False,span=100.,
                   velocity=speed,fast=.035,plateau=.01,early=.003,hold=.005,end=.003))
    with patch.dict(d.LEARN.STAGES,cfg.profile()):
        x=p.configuration(encoder,'confirmation',i,z)
        parts,inputs=p.command(z)
        q=d.pm.q.plan.Joint(z.gear,x.d.m.K,7,60000)
        for task,effort in (('hold',19.2),('push',38.4),('brake',-19.2)):
            a,b=parts[task]
            inputs[a:b,3]=.001*q.request(effort)
        inputs=d.pm.q.r.apply(inputs,8)
        (fault,w),log=m.acquired(take,len(inputs),lambda:p.evaluate(fn,x,z,inputs))
        switch=p.sc.t.power(cfg.stage,'confirmation',i)
    n=len(w['q'])
    check(not fault and n==len(inputs),'fixed speed task')
    log=f.cut(log,0,n)
    result=[];samples=[]
    for j in range(3):
        duty=(log['down_at'][:,j]-log['up_at'][:,j])/fl.T
        for label,rail in rails(name):
            mode=('start','center','end')if rail.nf==1000. else ('center',)
            for reading in mode:
                raw,amps=fl.waveform(log,rail,j,reading)
                out=apply(CHARGE,rail,raw)
                k=int(np.argmin(out[:,0]))
                u=rail.use
                result.append(dict(driver=name,id=i,speed=speed,slot=j,model=label,voltage=u.vdd,
                    cap=rail.nf,read=reading,lowest=out[k,0],highest=max(out[:,1]),ceiling=rail.ceiling,
                    low=int(sum(out[:,0]<rail.floor)),high=int(sum(out[:,1]>rail.ceiling)),
                    limit=rail.floor,below=int(sum(out[:,0]<5.5 if cfg.stage=='S' else out[:,0]<4.)),
                    extreme=int(sum(out[:,2]>rail.path.end)),peak_mA=max(out[:,2])*1000.,
                    area=np.sum(out[:,4]),count=len(out),clamp=int(sum(out[:,4]>0.)),
                    slot_at=k,conditions=next(t for t,(a,b)in parts.items()if a<=k//3<b),
                    max_duty=max(duty),duty=duty[k],amps=amps[k],nC=raw[k,0],ns=raw[k,1],
                    qualification=int(x.d.accepted),measured_peak=max(w['peak']),
                    limited=sum(w['limited']),gap=switch.gap*1e9))
                if reading=='center' and rail.nf==1000. and label=='upper'and i==11680:
                    for t in range(max(0,k-3),min(k+4,len(out))):
                        samples.append(dict(driver=name,speed=speed,phase=j,voltage=u.vdd,tick=t,
                             amps=amps[t],low=out[t,0],high=out[t,1],packet=raw[t,0],time=raw[t,1]))
    return result,samples


def run(record=False,workers=1):
    global STAND,CHARGE
    check(1<=workers<=4,'resources')
    CHARGE,tool=compile_solver()
    verify=list(independent(CHARGE))
    shape,rate=build.build('rush',[d.pm.q.r.FORM],c=True,shared=True)
    d.pm.q.r.CALL=ct.CDLL(str(shape)).shape
    d.pm.q.r.CALL.restype=ct.c_int
    d.pm.q.r.CALL.argtypes=[ct.c_uint,ct.c_uint,ct.c_int,ct.c_void_p,ct.c_void_p]
    STAND,gear=m.library()
    data=[];traces=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for k,(rows,waves) in enumerate(pool.imap(measure,trials()),1):
            data+=rows;traces+=waves
            if k%10==0:print(k,flush=True)
    out=p.cc.write('recharge',[('tests',data,True),('waves',traces,True),('fixed',verify,False)],record)
    receipt('recharge',INPUTS,dict(rows=len(data),solver=tool,controller=gear,rate=rate),record,out)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
