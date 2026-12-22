"""Torque cut-off after a controller fault. Our simulation, SI units, no measurement.
Inputs: revb/profiles.json at pin e77d0b55 (git show). Notes used: docs/rev-c/LOAD-PATH.md
(3.20 and 17.28 N m loads), MOTION.md (2-mass stiffness), TORQUE.md (20 mm finger lever),
ISLAND.md (470 uF, 100 uF), RECOVERY.md (1 degree exploratory travel).
Torque sign: positive = the direction the faulty drive pushes AND gravity pulls."""
import json, math, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
PIN='e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
def profiles():
    return json.loads(subprocess.check_output(['git','-C',str(ROOT),'show',PIN+':revb/profiles.json']))
# load N m; K joint stiffness N m/rad; lever m (None: no notes value); cap F; pole pairs ASSUMED 7
EXTRA=dict(P=dict(name='finger',load=0.,K=54.4,lever=.020,cap=100e-6,pp=7),
           arm=dict(name='arm',load=3.20,K=5441.,lever=None,cap=470e-6,pp=7),
           H=dict(name='leg',load=17.28,K=21762.,lever=None,cap=470e-6,pp=7))
def joints():
    p=profiles(); return {k:{**p[k],**EXTRA[k]} for k in EXTRA}
def lam(j): return j['kt']/(1.5*j['pp'])            # flux linkage per phase, peak convention
def rise(j,I):                                      # 0..I at stall with largest q voltage bus/sqrt3
    return j['L']/j['R']*-math.log(1-I*j['R']/(j['bus']/math.sqrt(3)))
def runaway(j,I,w0,until,eta=1.,dt=2e-6,tmax=.5):
    """Stuck worst direction current command from zero (healthy) to I. Returns t, w, excess travel."""
    t=x=0.;w=w0;i=0.;Vm=j['bus']/math.sqrt(3)
    while t<tmax:
        e=j['kt']/1.5*w*j['gear']
        i=min(I,i+dt*(Vm-j['R']*i-e)/j['L'])
        i=max(i,0.)
        a=(j['kt']*i*j['gear']*eta+j['load'])/j['inertia']
        w+=a*dt;x+=(w-w0)*dt;t+=dt
        if until(t,w,x):return t,w,x
    return None,w,x
def short_damping(j):                               # low-speed N m s/rad at the joint, eta=1
    return j['kt']**2/(1.5*j['R'])*j['gear']**2
def short_iq(j,w):                                  # steady symmetrical short, amplitude and iq
    we=w*j['gear']*j['pp'];z2=j['R']**2+(we*j['L'])**2
    return we*lam(j)/math.sqrt(z2),we*lam(j)*j['R']/z2
class Bridge:
    """Three phases in abc. mode 'off' = six diodes, 'short' = all phases to one rail."""
    def __init__(s,j,w,I,theta=0.,V=None,mode='off',vd=.9,cap=None,free=True):
        s.j,s.w,s.mode,s.vd=j,w,mode,vd;s.V=j['bus'] if V is None else V;s.C=cap or j['cap']
        s.th=theta;s.free=free
        s.i=[-I*math.sin(theta-k*2*math.pi/3) for k in range(3)];s.t=0.;s.loss=s.dio=0.;s.ein=0.
    def emf(s):
        a=lam(s.j)*s.w*s.j['gear']*s.j['pp']
        return [-a*math.sin(s.th-k*2*math.pi/3) for k in range(3)]
    def torque(s):                                  # motor torque from emf shape, valid at w=0
        a=lam(s.j)*s.j['pp'];return sum(-a*math.sin(s.th-k*2*math.pi/3)*x for k,x in enumerate(s.i))
    def step(s,dt):
        j=s.j;R,L=j['R'],j['L'];e=s.emf();i=s.i;eps=1e-9
        if s.mode=='short':
            v=[0.]*3;act=[0,1,2]
        else:
            hi,lo=s.V+s.vd,-s.vd
            v=[lo if x>eps else hi if x<-eps else None for x in i]
            act=[k for k in range(3) if v[k] is not None]
            if not act:
                p,q=max(range(3),key=e.__getitem__),min(range(3),key=e.__getitem__)
                if e[p]-e[q]>hi-lo:v[p],v[q]=hi,lo;act=[p,q]
            if act:
                vn=sum(v[k]-e[k]-R*i[k] for k in act)/len(act)
                for k in range(3):
                    if v[k] is None:
                        f=vn+e[k]
                        if f>hi:v[k]=hi;act.append(k)
                        elif f<lo:v[k]=lo;act.append(k)
        Te=s.torque();old=list(i);into=0.
        if act:
            vn=sum(v[k]-e[k]-R*i[k] for k in act)/len(act)
            new=list(i)
            for k in act:
                new[k]=i[k]+dt*(v[k]-e[k]-R*i[k]-vn)/L
                if s.mode=='off' and i[k]*new[k]<0:new[k]=0.
            d=sum(new)
            live=[k for k in act if abs(new[k])>eps]
            if d and live:
                for k in live:new[k]-=d/len(live)
            elif d:new=[0.]*3
            mid=[(a+b)/2 for a,b in zip(old,new)]
            s.loss+=dt*R*sum(x*x for x in mid)
            if s.mode=='off':
                s.dio+=dt*s.vd*sum(abs(x) for x in mid)
                into=-sum(mid[k] for k in act if v[k]==s.V+s.vd)
                into=max(into,0.);s.V=math.sqrt(s.V**2+2*into*s.V*dt/s.C);s.ein+=into*s.V*dt
            s.i=new
        s.th+=dt*s.w*j['gear']*j['pp']
        if s.free:s.w+=dt*(Te*j['gear']+j['load'])/j['inertia']
        s.t+=dt;return Te
def supply_cut(j,I,w,C,hold=False,uvlo=10.,dt=2e-6,tmax=.2):
    """Bridge still switching, supply gone. I>0 pushes along w. Average dq model, id=0 command.
    Ends when the bus reaches uvlo (ASSUMED 10 V: gate drive then stops, bridge goes off), when it
    reaches 1.25 x nominal, when a braked joint stops, or at tmax. hold=True: load exactly balanced,
    speed constant (steady lowering)."""
    V=j['bus'];t=0.;i=I;T0=abs(I);pk=V;t50=None;s0=w
    while t<tmax:
        wm=w*j['gear'];we=wm*j['pp'];e=lam(j)*we
        vq=j['R']*I+e;vd=-we*j['L']*I
        lim=V/math.sqrt(3)
        if math.hypot(vq,vd)>lim:                   # saturated: steady current allowed by the bus
            q=math.sqrt(max(lim**2-(we*j['L']*i)**2,0.))
            i+=dt*(math.copysign(q,I)-e-j['R']*i)/j['L']
            if i*I<0:i=0.
        else:i=I
        p=1.5*j['R']*i*i+j['kt']*i*wm               # taken from (+) or returned to (-) the bus
        V=math.sqrt(max(V*V-2*p*dt/C,1e-6));pk=max(pk,V)
        if not hold:w+=dt*(j['kt']*i*j['gear']+j['load'])/j['inertia']
        t+=dt
        r=dict(t=t,V=V,peak=pk,w=w,torque_left=abs(i)/T0)
        if V<=uvlo:return dict(end='bus empty',**r)
        if V>=1.25*j['bus']:return dict(end='bus +25%',**r)
        if I<0 and w<=0 and s0>0:return dict(end='joint stopped',**r)
    return dict(end='torque still on',**r)
def drop(load,J,w0,x_ok,t1,Tb,b=0.,dt=1e-5):
    """Travel until stop: gravity, optional shorted winding damping b, ideal brake Tb after t1."""
    t=x=0.;w=w0
    while t<2:
        T=load-b*w-(Tb if t>=t1 else 0.)
        w+=T/J*dt;t+=dt
        if t>=t1 and w<=0:break
        x+=w*dt
    return x,t
