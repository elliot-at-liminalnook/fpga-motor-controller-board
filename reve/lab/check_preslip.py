"""Compare the mechanical fixture to separate continuous equations and path integrals."""
import argparse
import ctypes as ct
import numpy as np
from scipy.integrate import solve_ivp
from . import microslip as m
from .microslip import check,j,cc,d,b,receipt


def stand():
    lib,meta=d.build('material_response',['reve/lab/material_response.cpp'],shared=True)
    kit=ct.CDLL(str(lib))
    osc=kit.sinusoid
    osc.argtypes=[ct.c_double]*8+[ct.c_int,ct.c_double,ct.c_int,b.F64]
    osc.restype=ct.c_int
    part=kit.displacement
    part.argtypes=[b.F64]*3+[ct.c_int,b.F64]
    part.restype=ct.c_int
    return osc,part,meta


def drive(total,hz,amp,visc,phase,scale,bound,reach,shape):
    """Continuous initial-value problem. Fix load and friction caps."""
    J=.1*total
    K=.09*total*(2.*np.pi*175.)**2
    C=.18*total*.12*2.*np.pi*175.
    top=bound*scale*np.array([.2,.5,.3])
    gain=top/(scale/K*reach*np.array([.18,1.,6.]))
    def f(t,a):
        pos,speed=a[:2]
        applied=amp*np.sin(2.*np.pi*hz*t+phase)
        memory=np.clip(a[2:],-top,top)
        if shape==1:
            moving=np.sign(speed)*memory<top
            rate=moving*speed*gain
        else:rate=gain*(speed-abs(speed)*memory/top)
        z=(applied-K*pos-(C+visc)*speed-np.sum(memory))/J
        return speed,z,*rate
    def sol(time,maximum,rtol):
        ans=solve_ivp(f,(0.,float(time[-1])),np.zeros(5),t_eval=time,method='DOP853',
               max_step=maximum,rtol=rtol,atol=1.e-5*rtol)
        check(ans.success,'IVP')
        q,v=ans.y[:2]
        return np.column_stack([q,v,q*K+v*C])
    return sol


def independent(osc):
    n=800
    for shape in (1,2):
        for scale,f,ratio in [(1.6,50.,.50),(.14,12.5,.20),(8.64,95.,.06)]:
            J={1.6:.05,.14:.0005,8.64:.2}[scale]
            case=[J,f,1.13*scale,J*.31,-.12,scale,.22,ratio,shape]
            fn=drive(*case)
            t=np.arange(1,n+1,dtype=float)*j.T
            r=fn(t,.00015,1.e-9)
            q=fn(t,.00007,1.e-11)
            delta=max(abs(q[:,2]-r[:,2]))
            for step in (1,3,6,12):
                out=np.empty((n*step,6))
                rc=osc(*case,j.T/step,n*step,out)
                check(not rc and np.isfinite(out).all(),'independent mechanical solver')
                err=np.max(abs(out[step-1::step,:3]-q),axis=0)
                check(min(np.diff(out[:,4]))>=-1.e-14 and max(abs(out[:,3]))<1.e-10,
                      'energy conservation')
                yield dict(shape=shape,B=scale,Hz=f,travel=ratio,steps=step,rad=err[0],rad_s=err[1],
                      Nm=err[2],per_bias=err[2]/scale,adaptive=delta/scale,
                      dissipated_J=out[-1,4],closure_J=max(abs(out[:,3])))


def paths(fn):
    """Integrate individual stress paths by fixed trapezoids in displacement."""
    rows=[]
    rng=m.cohort.rng('development',8600,'mechanics',48800)
    for shape in (1,2):
        n=600
        cap=10.**rng.uniform(-3.,2.,n)
        start=rng.uniform(-2.,2.,n)*cap
        gain=10.**rng.uniform(-2.,6.,n)
        x=10.**rng.uniform(-8.,1.5,n)*rng.choice([-1.,1.],n)*cap/gain
        x[-1]=0.
        r=np.empty((n,3))
        terms=np.column_stack([start,gain,np.full(n,shape-1),np.zeros(n)])
        check(fn(terms,cap,x,n,r)==0,'single path')
        z=np.clip(start,-cap,cap)[:,None]
        u=x[:,None]*np.linspace(0.,1.,8193)
        a=gain[:,None]*u
        c=cap[:,None]
        if shape==1:f=np.maximum(-c,np.minimum(c,z+a))
        else:
            q=c*np.sign(u)
            f=q+(z-q)*np.exp(-abs(a/c))
        end=max(abs(r[:,0]-f[:,-1])/cap)
        mean=max(abs(r[:,1]-np.trapezoid(f,dx=1./8192))/cap)
        dissipated=(r[:,1]*x+.5*(start**2-r[:,0]**2)/gain)*gain/cap**2
        check(end<1.e-12 and mean<1.e-6 and np.min(dissipated)>-1.e-12 and np.min(r[:,2])>=0.,
              ('stress integral',end,mean,min(dissipated),min(r[:,2])))
        rows.append(dict(shape=shape,n=n,end=end,mean=mean,min_loss=min(dissipated)))
    return rows


def run(record=False):
    osc,part,meta=stand()
    detail=paths(part)
    results=list(independent(osc))
    for row in results:
        if row['steps']==3:print(row)
    files=cc.write('preslip',[('trajectory',results,False),('path',detail,False)],record)
    receipt('preslip',[*m.INPUTS,__file__,'reve/lab/material_response.cpp'],dict(build=meta),
                 record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
