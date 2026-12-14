"""Offline motulator worker. Input voltages are in stationary α, β coordinates."""
import cmath
from collections import deque
import csv
import json
import math
from pathlib import Path
import sys
import numpy as np
import scipy
import tqdm
from motulator.drive.model import (SynchronousMachine, SynchronousMachinePars,
    SaturatedSynchronousMachinePars, TwoMassMechanicalSystem, MechanicalSystem)
from motulator.common.utils._utils import abc2complex

FS=36.e6


def write(name,records):
    with Path('motor-'+name+'.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def machine(p,n_p,ratio,hot=1.,saturation=0.):
    r=p['R']*hot
    L=p['L']*ratio
    psi=p['kt']/(1.5*n_p)
    if saturation:
        # Synthetic energy-consistent isotropic saturation. A cubic gradient
        # of a fourth order energy function of the armature flux.
        def currents(flux):
            j=(flux-psi)/L
            return j*(1.+saturation*abs(j/30.)**2)
        par=SaturatedSynchronousMachinePars(n_p,r,i_s_dq_fcn=currents)
        if abs(par.psi_f-psi)>1.e-9:
            raise ValueError('Inconsistent permanent magnet flux')
    else:
        par=SynchronousMachinePars(n_p,r,L,L,psi)
    return SynchronousMachine(par)


def locked(m,terminal,dt,n):
    """Fourth-order Runge–Kutta with a fixed rotor. Preserve magnetic state."""
    m.inp.u_s_ab=terminal
    def f(psi):
        m.state.psi_s_dq=psi
        m.set_outputs(0.)
        return m.rhs(0.)[0]
    h=dt/n
    y=m.state.psi_s_dq
    for _ in range(n):
        a=f(y)
        b=f(y+.5*h*a)
        c=f(y+.5*h*b)
        d=f(y+h*c)
        y+=h/6.*(a+2.*b+2.*c+d)
    m.state.psi_s_dq=y
    m.set_outputs(0.)
    return m.out.i_s_dq


def locked_step(cfg,case,n):
    profile=cfg['H']
    m=machine(profile,cfg['n_p'],case['ratio'])
    hz=cfg['control_hz']
    # Continuous H controller. The current estimate comes from the
    # independently integrated flux and the primary scalar gains.
    base=case['bus']*cfg['scale']/(900*profile['span'])
    queue=deque([0.]*case['delay'])
    history=[]
    accum=0.
    for _ in range(500):
        e=1.-m.out.i_s_dq.imag
        accum+=e
        queue.append(base*(cfg['kp']*e/4096.+cfg['ki']*accum/32768.))
        amps=locked(m,1j*queue.popleft(),1./hz,n)
        history.append(float(amps.imag))
    return dict(motulator_pct=100.*(max(history)-1.),motulator_residual_A=abs(history[-1]-1.),
                first_active=int(next(j for j,v in enumerate(history) if v>0.)),peak_A=max(history))


def step_tests(cfg):
    rows=[]
    for case in cfg['linear']:
        a=locked_step(cfg,case,2)
        b=locked_step(cfg,case,4)
        assert a['first_active']==b['first_active']==case['delay']
        rows.append(dict(case,**b,refine_pp=abs(a['motulator_pct']-b['motulator_pct']),
                         error_pp=abs(case['primary_pct']-b['motulator_pct'])))
    write('delay',rows)
    return rows


def replay(cfg,tr,letter,steps=1,swap=False):
    """Use the recorded terminal voltages. Do not copy measured currents to the state."""
    p=cfg[tr['profile']]
    m=machine(p,cfg['n_p'],tr['ratio'])
    m.state.exp_j_theta_m=cmath.exp(1j*tr['angle']*math.pi/6.)
    intervals=np.loadtxt(tr['prefix']+letter+'.csv',skiprows=1,delimiter=',')
    if not np.isfinite(intervals).all():
        raise ValueError('Non-finite fixture data')
    windows,ticks=intervals[:,:2].astype(int).T
    abc=intervals[:,2:5].T
    if swap:
        abc=abc[[0,2,1]]
    if (not np.all(intervals[:,:2]==np.round(intervals[:,:2])) or ticks.min()<1 or ticks.max()>900
        or set(windows)!={-1,0,1,2} or abc.min()<-1.e-6 or abc.max()>p['bus']+1.e-6):
        raise ValueError('Unexpected terminal trace')
    u=abc2complex(abc)
    final=intervals[:,5:]
    # Integrate the independent machine for every voltage interval. Within
    # each interval the stationary, isotropic winding has a single pole.
    # Recover the exact mean and mean square of tick samples from that
    # pole and the two endpoints instead of another 1,080,000 evaluations.
    step=-p['R']/(p['L']*tr['ratio']*FS)
    alpha=math.exp(step)
    den=-np.expm1(step*ticks)
    s=alpha*den/(1-alpha)
    ss=alpha**2*(-np.expm1(2*step*ticks))/(1-alpha**2)
    q=np.zeros(len(u)+1)
    largest=0.
    error_t=0.
    for i,(v,t) in enumerate(zip(u,ticks,strict=True)):
        z=locked(m,v,t/FS,steps*max(1,math.ceil(-step*t/.018)))
        q[i+1]=z.imag
        error_t=max(error_t,float(abs(m.out.tau_M-p['kt']*z.imag)))
        largest=max(largest,float(np.max(abs(m.meas_currents()-final[i]))))
    change=(q[1:]-q[:-1])/den
    steady=q[:-1]+change
    total=ticks*steady-change*s
    square=ticks*steady**2-2.*steady*change*s+change**2*ss
    peak=np.maximum(abs(steady-alpha*change),abs(q[1:]))
    truth=np.loadtxt(tr['prefix']+'.log',delimiter=',',dtype=str)
    result=[]
    for k in range(3):
        row=truth[2*k+int(letter=='B')]
        select=windows==k
        count=int(sum(ticks[select]))
        if count!=160*1800 or row[3]!=tr['profile'] or int(row[5])!=int(letter=='B'):
            raise ValueError('Missing window or mislabeled axis')
        mean=float(total[select].sum()/count)
        rms=math.sqrt(float(square[select].sum()/count))
        top=float(peak[select].max())
        primary=list(map(float,row[10:13]))
        command=float(row[6])
        result.append(dict(profile=tr['profile'],angle_deg=30.*tr['angle'],L_ratio=tr['ratio'],
                           axis=letter,window=k,request_A=command,ticks=count,intervals=int(select.sum()),
                           primary_mean_A=primary[0],observed_mean_A=mean,
                           primary_rms_A=primary[1],observed_rms_A=rms,
                           primary_peak_A=primary[2],observed_peak_A=top,
                           error_A=max(abs(mean-primary[0]),abs(rms-primary[1]),abs(top-primary[2])),
                           peak_phase_error_A=largest,torque_identity_Nm=error_t,
                           estimated_mean_Nm=mean*p['kt'],rms_ripple_A=math.sqrt(max(0.,rms*rms-mean*mean))))
    return result


def terminal_tests(cfg):
    windows=[]
    for i,tr in enumerate(cfg['traces']):
        for letter in ('A','B'):
            windows.extend(replay(cfg,tr,letter))
        print(tr['prefix'],tr['profile'],tr['angle']*30,'electrical degrees',flush=True)
    focus=next(tr for tr in cfg['traces'] if tr['profile']=='H' and tr['angle']==0.)
    negative=replay(cfg,focus,'A',swap=True)
    fine=replay(cfg,focus,'A',steps=2)
    normal=[r for r in windows if r['profile']=='H' and r['angle_deg']==0. and r['axis']=='A']
    delta=max(abs(a[k]-b[k]) for a,b in zip(normal,fine,strict=True)
              for k in ('observed_mean_A','observed_rms_A','observed_peak_A'))
    write('replay',windows)
    write('swapped',negative)
    write('refined',fine)
    return windows,delta,max(t['error_A'] for t in negative)

def torsion(j):
    """Synthetic split and mode. Keep the same total inertia in rigid tests."""
    a=.18*j
    b=j-a
    reduced=a*b/j
    wn=2.*math.pi*90.
    return a,b,reduced*wn**2,2.*.03*wn*reduced


def spring_test(j):
    """Verify the two-mass sign, frequency and damping with no drive or drag."""
    a,b,k,c=torsion(j)
    test=TwoMassMechanicalSystem(a,b,k,c)
    test.state.theta_ML=.02
    t=0.
    h=.00005
    y=np.array([1.+0j,0.,0.,.02])
    def slope(t,x):
        (test.state.exp_j_theta_M,test.state.w_M,test.state.w_L,test.state.theta_ML)=x
        test.set_outputs(t)
        return np.array(test.rhs(t))
    freq=90.*math.sqrt(1.-.03**2)
    rate=2.*math.pi*90.*.03
    error=0.
    momentum=0.
    for i in range(2000):
        v=slope(t,y)
        w=slope(t+.5*h,y+.5*h*v)
        u=slope(t+.5*h,y+.5*h*w)
        z=slope(t+h,y+h*u)
        y+=h/6.*(v+2.*w+2.*u+z)
        t=(i+1)*h
        angle=2.*math.pi*freq*t
        solution=.02*math.exp(-rate*t)*(math.cos(angle)+rate/(2.*math.pi*freq)*math.sin(angle))
        error=max(error,abs(y[3].real-solution))
        momentum=max(momentum,abs(y[1].real*a+y[2].real*b))
    return dict(damped_Hz=freq,angle_error_rad=float(error),momentum_error_Nms=float(momentum))


def move(cfg,experiment,steps,save_wave=False):
    """Average voltage controller for the synthetic H fixture. No RTL feedback here.

    Integrate motulator's rotor-frame flux, electrical and mechanical angles,
    speeds and twist. Accumulate terminal work, losses and external work
    simultaneously to check the electrical/mechanical energy balance.
    """
    tag,mode,elastic,saturation,ratio,heat,delay=experiment
    p=cfg['H']
    gear=p['gear']
    J=p['inertia']/gear**2
    a,b,stiff,damp=torsion(J)
    drag=.001
    m=machine(p,cfg['n_p'],ratio,heat,saturation)
    mech=TwoMassMechanicalSystem(a,b,stiff,damp,drag) if elastic else MechanicalSystem(J,drag)
    # Keep a step load constant inside each sample interval, including the
    # final integration node. Torque and speed here are motor-side quantities.
    disturbance=0.
    mech.set_external_load_torque(lambda t:disturbance)
    ctl=cfg['control_hz']
    dt=1./ctl
    h=dt/steps
    data=[]
    hist=[]
    base=p['bus']*cfg['scale']/(900*p['span'])
    queued=deque([0j]*delay)
    integ=0j
    request=0.
    hold=mode=='hold'
    omega=2.*math.pi*10.
    # ψ, electrical angle phasor, shaft angle phasor, rotor speed,
    # load speed, shaft twist, net work, returned work, heat, load work.
    state=np.array([m.state.psi_s_dq,1.+0j,1.+0j,0.,0.,0.,0.,0.,0.,0.],dtype=complex)
    def apply(t,y):
        m.state.psi_s_dq=y[0]
        m.state.exp_j_theta_m=y[1]
        mech.state.exp_j_theta_M=y[2]
        mech.state.w_M=y[3].real
        if elastic:
            mech.state.w_L=y[4].real
            mech.state.theta_ML=y[5].real
        mech.set_outputs(t)
        m.inp.w_M=mech.out.w_M
        m.set_outputs(t)
        mech.inp.tau_M=m.out.tau_M
    def rhs(t,y):
        apply(t,y)
        f=m.rhs(t)
        g=mech.rhs(t)
        wr=y[3].real
        wl=y[4].real if elastic else wr
        power=1.5*(m.inp.u_s_ab*m.out.i_s_ab.conjugate()).real
        losses=1.5*p['R']*heat*abs(m.out.i_s_ab)**2+drag*wl**2+damp*(wr-wl)**2
        return np.array([*f,*g,*(() if elastic else (0.,0.)),
                         power,max(0.,-power),losses,wl*disturbance])
    def energies(y):
        # With a cubic current map integrate i(ψ) dψ. Permanent flux stays
        # fixed in the rotor frame. Lossless gear, no displaced magnet energy.
        r=abs(y[0]-p['kt']/(1.5*cfg['n_p']))/(p['L']*ratio)
        mag=1.5*p['L']*ratio*(.5*r*r+.25*saturation*r**4/900.)
        kin=.5*J*y[3].real**2
        if elastic:
            kin=.5*(a*y[3].real**2+b*y[4].real**2+stiff*y[5].real**2)
        return kin+mag
    initial=energies(state)
    max_work=0.
    max_sync=0.
    clamps=0
    angle=0.
    drive=0.
    for j in range(int(ctl*(.26 if hold else .14))):
        t=j*dt
        if hold:
            disturbance=.2 if round(.03*ctl)<=j<round(.10*ctl) else 0.
            if j%10==0:
                ref=J*(-omega**2*angle-2.*.8*omega*mech.out.w_M)/p['kt']
                request=float(np.clip(ref,-30.,30.))
        else:
            request=(30. if round(.005*ctl)<=j<round(.045*ctl) else
                     -30. if round(.045*ctl)<=j<round(.125*ctl) else 0.)
        e=1j*request-m.out.i_s_dq
        next_i=integ+e
        v=base*(cfg['kp']*e/4096.+cfg['ki']*next_i/32768.)
        vmax=p['bus']/math.sqrt(3.)
        if abs(v)>vmax:
            clamps+=1
            v*=vmax/abs(v)
        else:
            integ=next_i
        # Sample the angle before queuing. Hold the selected stationary frame
        # voltage for one period, including rotation during that period.
        queued.append(v*state[1])
        m.inp.u_s_ab=queued.popleft()
        prev_angle=state[2]
        for q in range(steps):
            u=t+q*h
            k1=rhs(u,state)
            k2=rhs(u+.5*h,state+.5*h*k1)
            k3=rhs(u+.5*h,state+.5*h*k2)
            k4=rhs(u+h,state+h*k3)
            state+=h/6.*(k1+2.*k2+2.*k3+k4)
        if not np.isfinite(state).all():
            raise ValueError('Non-finite motion state in '+tag)
        apply(t+dt,state)
        angle+=cmath.phase(state[2]*prev_angle.conjugate())
        max_sync=max(max_sync,abs(state[1]-state[2]**cfg['n_p']))
        error=state[6].real-(energies(state)-initial)-state[8].real-state[9].real
        max_work=max(max_work,abs(error))
        twist=state[5].real
        wl=state[4].real if elastic else state[3].real
        q_axis=m.out.i_s_dq.imag
        load_angle=(angle-twist)/gear
        drive=max(drive,abs(m.inp.u_s_ab))
        hist.append((t+dt,q_axis,m.out.i_s_dq.real,wl,twist,load_angle,request,m.out.tau_M))
        if save_wave and j%4==3:
            data.append(dict(t_s=t+dt,request_A=request,q_A=q_axis,d_A=m.out.i_s_dq.real,
                         motor_Nm=m.out.tau_M,load_motor_Nm=disturbance,rotor_rad_s=state[3].real,
                         out_rad_s=wl/gear,out_rad=load_angle,twist_rad=twist,
                         alpha_V=m.inp.u_s_ab.real,beta_V=m.inp.u_s_ab.imag,net_J=state[6].real,
                         returned_J=state[7].real,loss_J=state[8].real,work_error_J=error))
    if save_wave:
        write(tag,data)
    time,q,d,w,twist,theta,cmd,torque=np.array(hist).T
    reversals=np.flatnonzero((time>.045+dt/2)&(w<0.)) if not hold else []
    # Evaluate a settled subinterval at least 5 ms after each current edge.
    settled=(((time>.01)&(time<.045))|((time>.05)&(time<.125))) if not hold else (time>.24)
    return dict(name=tag,mode=mode,flexible=elastic,saturation=saturation,L_ratio=ratio,R_ratio=heat,
                periods=delay,substeps=steps,peak_iq_A=float(abs(q).max()),peak_id_A=float(abs(d).max()),
                peak_torque_Nm=float(abs(torque).max()),peak_twist_rad=float(abs(twist).max()),
                peak_deflection_mrad=float(abs(theta).max()*1000.),end_mrad=float(theta[-1]*1000.),
                final_speed_rad_s=float(w[-1]/gear),peak_speed_rad_s=float(abs(w).max()/gear),
                reversal_ms=float((time[reversals[0]]-.045)*1000.) if len(reversals) else None,
                settled_rms_A=float(np.sqrt(np.mean((cmd[settled]-q[settled])**2))),
                speed_before_reversal_rad_s=float(w[round(.045*ctl)-1]/gear),
                signed_work_J=float(state[6].real),returned_J=float(state[7].real),
                work_error_J=float(max_work),angle_error=float(max_sync),peak_V=float(drive),
                clamps=clamps)


def motion_tests(cfg):
    cases=[
        ('reverse','reverse',False,0.,1.,1.,1),
        ('reverse-flex','reverse',True,0.,1.,1.,1),
        ('reverse-sat','reverse',True,.30,1.,1.,1),
        ('reverse-hot','reverse',True,0.,.8,1.4,1),
        ('reverse-delay','reverse',True,0.,.8,1.,2),
        ('hold','hold',False,0.,1.,1.,1),
        ('hold-flex','hold',True,0.,1.,1.,1),
        ('hold-hot','hold',True,.30,1.2,1.4,1)]
    rows=[]
    for ex in cases:
        coarse=move(cfg,ex,1)
        fine=move(cfg,ex,2,True)
        fine.update(refine_peak_A=abs(fine['peak_iq_A']-coarse['peak_iq_A']),
               refine_travel_mrad=abs(fine['peak_deflection_mrad']-coarse['peak_deflection_mrad']))
        rows.append(fine)
        print(ex[0],fine['peak_iq_A'],fine['work_error_J'],flush=True)
    write('motion',rows)
    return rows


def main():
    cfg=json.loads(Path('setup.json').read_text())
    spring=spring_test(cfg['H']['inertia']/cfg['H']['gear']**2)
    delay=step_tests(cfg)
    motion=motion_tests(cfg)
    replayed,refine,swap=terminal_tests(cfg)
    result=dict(versions=[sys.version.splitlines()[0],'numpy '+np.__version__,'scipy '+scipy.__version__,
                         'tqdm '+tqdm.__version__],
                spring=spring,delay=delay,motion=motion,replay=replayed,refine_A=refine,swap_A=swap)
    Path('motor.json').write_text(json.dumps(result,allow_nan=False,indent=2)+'\n')


if __name__=='__main__':
    main()
