"""What the robot needs from its host link. OUR SIMULATION, robot.c.

independent/commercial/bin/light python3 -B -m independent.commercial.studies.fleet.need PART --record   (repository root)
PART is one name in PARTS, up to a minute each. `all` needs bin/heavy.
Rule fixed before the sweeps ran: a timing error is "hidden" when its RMS is at most one third of the
RMS error the joints cause by themselves. Independent errors then add at most 5 % (sqrt(1+1/9)=1.054).
"""
import argparse, json, math
import numpy as np
from pathlib import Path
from .robot import *
OUT=HERE/'results/need.json'; RATES=(100,250,500,1000,2000); SKEW=(5e-6,50e-6,100e-6,300e-6,1e-3)
# A cable or direct joint: loss 0.4 % (published measurement), drag 0.017 N.m (project), no play.
GOOD=dict(fric0=.017,fric1=.004,**ENCODER)
SOFT={}                                                     # 60 N.m/rad per joint, 1,614 N.m/rad gear
STIFF=dict(kp=600.,kd=5.,kg=21762.,dg=4.,kc=1e6,dc=400.)     # project's stiff heavy joint, rigid object
FINE=dict(dt=5e-6,loop_hz=200000.,T_end=1.2)                 # resolves 5 us
def r3(d): return {k:float(f'{v:.3g}') for k,v in d.items()}
def tip_stiffness(kp,kg):
    """Stiffness of one six-joint limb at its tip, radial direction, mid pose."""
    k=1/(1/kp+1/kg); phi=np.array([.75,-.75]*3); l=.8/6
    J=np.array([[-sum(l*math.sin(phi[i]) for i in range(j,6)) for j in range(6)],[sum(l*math.cos(phi[i]) for i in range(j,6)) for j in range(6)],[1.]*6])
    return np.linalg.inv(J@J.T/k)
def grasp(L,joint):
    b=dict(L=L,**joint); ref=run(GRASP,**b,**IDEAL_HOST); e=lambda **k: r3(grasp_error(run(GRASP,**b,**k),ref)); o={}
    o['joint_errors']={n:e(**IDEAL_HOST,**v) for n,v in dict(friction=FRICTION,play=PLAY,encoder=ENCODER,zero_0p05deg=ZERO,all_planetary=REAL,all_cable=GOOD).items()}
    o['rate_naive']={r:e(rate=r,lead=0,extrap=0) for r in RATES}
    o['rate_velocity_hold']={r:e(rate=r,lead=1,extrap=1) for r in RATES}
    o['rate_centred']={r:e(rate=r,lead=2,extrap=1) for r in RATES}
    rf=run(GRASP,**b,**IDEAL_HOST,**FINE); base=run(GRASP,**b,**FINE,lead=0)
    o['skew_uncorrected_1kHz']={f'{s*1e6:g}':r3(grasp_error(run(GRASP,**b,**FINE,lead=0,skew=s),base)) for s in SKEW}
    b1=run(GRASP,**b,**FINE,lead=1)
    o['skew_known_and_corrected_1kHz']={f'{s*1e6:g}':r3(grasp_error(run(GRASP,**b,**FINE,lead=1,skew=s),b1)) for s in SKEW}
    def many(**k):
        x=[grasp_error(run(GRASP,**b,**k,seed=i),ref) for i in range(8)]; return r3({n:max(q[n] for q in x) for n in x[0]})
    for r in (250,500):
        o[f'jitter_{r}Hz_worst_of_8']={f'{j*1e6:g}':many(rate=r,lead=2,jitter=j) for j in (0,30e-6,100e-6,300e-6,1e-3)}
        o[f'lost_frames_{r}Hz_worst_of_8']={f'{d:g}':many(rate=r,lead=2,drop=d) for d in (.001,.01,.1)}
    o['delay_250Hz_uncorrected']={f'{d*1e3:g}ms':e(rate=250,lead=0,delay=d) for d in (0,1e-3,4e-3)}
    # Does the timing error add on top of the joint errors the way the rule assumes?
    a=dict(rate=250,lead=2,jitter=300e-6,drop=.01); o['planetary_plus_250Hz_300us_1pct']=many(**a,**REAL)
    o['cable_plus_250Hz_300us_1pct']=many(**a,**GOOD); o['wmax_rad_s']=round(ref['wmax'],2); return o
def host_closed():
    """Same stiffness law evaluated by the host: does the grasp stay stable?"""
    rows=[]
    for joint,name in ((SOFT,'60 N.m/rad'),(STIFF,'600 N.m/rad')):
        ref=run(GRASP,**joint,**IDEAL_HOST)
        for rate in RATES:
            for d in (.25,1.):
                delay=d/rate
                for local_kd in (0,):
                    try: e=grasp_error(run(GRASP,**joint,closed=1,rate=rate,delay=delay,lead=1),ref); v=dict(rms_n=round(e['rms_n'],3)) if e['peak_n']<500 else dict(unstable=True)
                    except Blowup: v=dict(unstable=True)
                    rows.append(dict(stiffness=name,rate=rate,delay_us=round(delay*1e6),**v))
        for s in SKEW:                                                  # snapshot and apply skew, 1 kHz
            try:
                e=grasp_error(run(GRASP,**joint,**FINE,closed=1,rate=1000,delay=1e-3,skew=s,lead=1),run(GRASP,**joint,**FINE,closed=1,rate=1000,delay=1e-3,lead=1)); v=dict(rms_n=float(f"{e['rms_n']:.3g}")) if e['peak_n']<500 else dict(unstable=True)
            except Blowup: v=dict(unstable=True)
            rows.append(dict(stiffness=name,rate=1000,delay_us=1000,skew_us=round(s*1e6),**v))
    return rows
def max_damping(rate,delay,J,bw=1000.):
    """Largest velocity gain a delayed, held, host-side loop keeps stable on inertia J (exact sampled model)."""
    from scipy.linalg import expm
    T=1/rate; m=int(delay//T); d=delay-m*T; a=2*math.pi*bw
    A=np.array([[0,1/J,0],[0,-a,a],[0,0,0]]); E1=expm(A*d); E2=expm(A*(T-d))
    def rho(k):
        n=2+m+1; F=np.zeros((n,n))                                       # v, torque, past commands u[k-1]..u[k-m-1]
        def col(x):
            u=[-k*x[0]]+list(x[2:]); s=E1@np.array([x[0],x[1],u[m+1]]); s=E2@np.array([s[0],s[1],u[m]]); return np.r_[s[:2],u[:m+1]]
        for i in range(n): F[:,i]=col(np.eye(n)[i])
        return max(abs(np.linalg.eigvals(F)))
    lo,hi=0.,1e4*J*rate
    for _ in range(60):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if rho(mid)<1 else (lo,mid)
    return lo
def host_limit():
    J=63e-6*81; rows=[]
    for rate in RATES:
        for delay in (.0005,1/rate):
            k=max_damping(rate,delay,J); hand=J*math.pi/2/(delay+.5/rate+1/(2*math.pi*1000))
            kd=k/2                                                       # 6 dB gain margin
            rows.append(dict(rate=rate,delay_us=round(delay*1e6),kd_limit=float(f'{k:.3g}'),hand_kd_limit=float(f'{hand:.3g}'),
                usable_kd=float(f'{kd:.3g}'),usable_kp_at_damping_1=float(f'{(kd/2)**2/J:.3g}')))
    return rows
def tracking():
    """One arm swinging 1 kg at 2.5 m/s peak."""
    k=dict(L=1,amp=.15,freq=2.65,rot=0.,squeeze=0.,body_m=1.,body_i=.002,T_end=1.2)
    ref=run(GRASP,**k,**IDEAL_HOST); e=lambda **q: r3({n:v for n,v in grasp_error(run(GRASP,**k,**q),ref).items() if 'object' in n})
    v=np.abs(np.diff(ref['body'][:,:2],axis=0)/1e-4); o=dict(peak_tip_m_s=round(float(np.hypot(*v.T).max()),2),peak_joint_rad_s=round(ref['wmax'],1))
    o['joint_errors']={n:e(**IDEAL_HOST,**q) for n,q in dict(friction=FRICTION,play=PLAY,encoder=ENCODER,zero_0p05deg=ZERO,all_planetary=REAL,all_cable=GOOD).items()}
    for n,q in dict(naive=dict(lead=0,extrap=0),velocity_hold=dict(lead=1),centred=dict(lead=2)).items(): o['rate_'+n]={r:e(rate=r,**q) for r in RATES}
    o['skew_uncorrected_along_arm_1kHz']={f'{s*1e6:g}':r3({n:v for n,v in grasp_error(run(GRASP,**{**k,**FINE},pattern=1,lead=0,skew=s),run(GRASP,**{**k,**FINE},lead=0)).items() if 'object' in n}) for s in SKEW}
    return o
def legs():
    o={}
    for L in (4,8):
        b=dict(L=L) if L==4 else dict(L=8,body_m=12.24,body_i=1.1,body_r=.38)     # 8 legs: two machines joined end to end
        def m(ref=None,**k):
            try: r=run(LEGS,**b,**k)
            except Blowup: return dict(fell=True)
            q=dict(peak_leg_n=float(r['f'][:,:,1].max()),peak_total_n=float(r['f'][:,:,1].sum(1).max()),x_mm=float(abs(r['body'][:,0]).max()*1e3),sink_mm=float((.29-r['body'][:,1].min())*1e3),tilt_deg=float(np.degrees(abs(r['body'][:,2]).max())))
            if ref is not None: q['force_split_rms_n']=float(np.sqrt((np.linalg.norm(r['f']-ref['f'],axis=2)**2).mean()))
            return r3(q)
        push=dict(push_n=60. if L==4 else 120.,push_t0=.3,push_dt=.1); land=dict(drop_h=.2); step=dict(drop_h=.1,step_h=.02)
        for tn,t in dict(push=push,landing=land,landing_on_20mm_step=step).items():
            ref=run(LEGS,**b,**t,closed=2,**IDEAL_HOST); d=dict(ideal_host=m(ref,**t,closed=2,**IDEAL_HOST),no_host_help=m(ref,**t,closed=0),ideal_host_planetary_joint=m(ref,**t,closed=2,**IDEAL_HOST,**REAL))
            for r in RATES:
                d[f'trunk_by_host_{r}Hz_one_period_late']=m(ref,**t,closed=2,rate=r,delay=1/r)
                d[f'everything_by_host_{r}Hz_one_period_late']=m(ref,**t,closed=1,rate=r,delay=1/r)
            for s in SKEW: d[f'trunk_by_host_500Hz_skew_{s*1e6:g}us']=m(ref,**t,closed=2,rate=500,delay=2e-3,skew=s,pattern=0)
            o[f'{L}_legs_{tn}']=d
    return o
def rigid_limit():
    """When does 5 us matter? Internal force = pair stiffness x speed x skew. Check in the simulation, then invert."""
    rows=[]
    for name,j in dict(soft=SOFT,stiff=STIFF,very_stiff=dict(kp=3000.,kd=12.,kg=2e5,dg=12.,kc=1e6,dc=400.)).items():
        base=run(GRASP,**j,**FINE,lead=0,rot=0.); r=run(GRASP,**j,**FINE,lead=0,rot=0.,skew=1e-4); f=np.linalg.norm(internal(r['f'])-internal(base['f']),axis=2).max()
        v=np.hypot(*(np.diff(base['body'][:,:2],axis=0)/1e-4).T).max(); K=tip_stiffness(j.get('kp',60.),j.get('kg',1614.))[:2,:2]; k1=np.linalg.eigvalsh(K)
        rows.append(dict(joints=name,limb_tip_stiffness_n_m=[float(f'{x:.3g}') for x in k1],peak_force_100us_n=float(f'{f:.3g}'),
            effective_pair_stiffness_n_m=float(f'{f/(v*1e-4):.3g}'),skew_for_1n_at_1m_s_us=float(f'{1e6/(f/(v*1e-4)):.3g}')))
    sq=[]
    for s in SKEW:                                                        # sudden 20 N extra grip, limbs told at different times
        k=dict(**STIFF,**FINE,lead=0,amp=0.,rot=0.,sq_add=20.,sq_t=.8,rate=1000.); a=run(GRASP,**k); b=run(GRASP,**k,skew=s); e=np.linalg.norm(internal(b['f'])-internal(a['f']),axis=2).max(); d=np.abs(b['body'][:,:2]-a['body'][:,:2]).max()*1e3
        sq.append(dict(skew_us=round(s*1e6),peak_force_n=float(f'{e:.3g}'),object_moves_mm=float(f'{d:.2g}')))
    return dict(planned_motion=rows,pair_stiffness_that_needs_5us_for_1n_at_1m_s=2e5,grip_step_20n=sq)
def faults():
    """Fault at 0.60 s, limbs moving at up to 1 m/s with an object clamped between them. Joints as measured (planetary)."""
    o={}; j=dict(rate=500.,lead=2,**REAL)
    for L in (4,8):
        ok=run(GRASP,L=L,**j); q={}
        def m(**k):
            try: r=run(GRASP,L=L,**{**j,**k})
            except Blowup: return dict(ran_away=True)
            s=r['t']>=.6; e=np.linalg.norm(internal(r['f']),axis=2)[s]; d=np.linalg.norm((r['body']-ok['body'])[s,:2],axis=1)*1e3
            f=np.linalg.norm(r['f'],axis=2)[s]
            return r3(dict(peak_internal_n=e.max(),peak_tip_n=f.max(),object_off_plan_mm=d.max(),off_plan_at_end_mm=d[-1]))
        q['no_fault']=m()
        for ms in (20,50,100):
            q[f'host_pause_{ms}ms_drive_keeps_moving']=m(fault=1,f_t0=.6,f_t1=.6+ms/1e3)
            q[f'host_pause_{ms}ms_drive_holds_after_20ms']=m(fault=1,f_t0=.6,f_t1=.6+ms/1e3,timeout=.02,policy=1)
            q[f'host_pause_{ms}ms_drive_only_damps_after_20ms']=m(fault=1,f_t0=.6,f_t1=.6+ms/1e3,timeout=.02,policy=0)
            q[f'host_pause_{ms}ms_holds_then_host_restarts_over_50ms']=m(fault=1,f_t0=.6,f_t1=.6+ms/1e3,timeout=.02,policy=1,react=.05)
            q[f'host_pause_{ms}ms_position_only_commands']=m(fault=1,f_t0=.6,f_t1=.6+ms/1e3,extrap=0)
            q[f'host_pause_{ms}ms_host_closed_torque_1kHz']=m(fault=1,f_t0=.6,f_t1=.6+ms/1e3,rate=1000.,closed=1,delay=5e-4,lead=1)
        for n,k in dict(limb_bus_dead_100ms_default_timeout_others_carry_on=dict(fault=2,timeout=.1,policy=0),limb_bus_dead_holds_after_20ms_others_carry_on=dict(fault=2,timeout=.02,policy=1),
            limb_bus_dead_damps_after_20ms_others_carry_on=dict(fault=2,timeout=.02,policy=0),limb_bus_dead_holds_after_20ms_others_stop_after_10ms=dict(fault=4,timeout=.02,policy=1,react=.01),
            limb_bus_dead_holds_after_20ms_others_stop_after_50ms=dict(fault=4,timeout=.02,policy=1,react=.05),limb_unpowered_others_carry_on=dict(fault=3),).items():
            q[n]=m(f_t0=.6,f_limb=1,**k)
        o[f'{L}_limbs']=q
    b=dict(LEGS,**REAL); q={}                                     # standing robot is pushed while the host is silent
    for ms in (0,20,50,100):
        for n,c in dict(local_springs=2,host_closed=1).items():
            try: r=run(b,closed=c,rate=500. if c==2 else 1000.,delay=1e-3,push_n=60.,push_t0=.3,push_dt=.1,fault=1,f_t0=.3,f_t1=.3+ms/1e3); q[f'push_with_{ms}ms_host_pause_{n}']=r3(dict(x_mm=abs(r['body'][:,0]).max()*1e3,tilt_deg=np.degrees(abs(r['body'][:,2]).max()),lowest_mm=r['body'][:,1].min()*1e3))
            except Blowup: q[f'push_with_{ms}ms_host_pause_{n}']=dict(fell=True)
    for n,k in dict(one_leg_unpowered=dict(fault=3),one_leg_bus_dead_hold=dict(fault=2,timeout=.02,policy=1),one_leg_bus_dead_damp=dict(fault=2,timeout=.02,policy=0)).items():
        try: r=run(b,closed=2,rate=500.,delay=1e-3,f_t0=.3,f_limb=1,T_end=2.,**k); q[n]=r3(dict(x_mm=abs(r['body'][:,0]).max()*1e3,tilt_deg=np.degrees(abs(r['body'][:,2]).max()),lowest_mm=r['body'][:,1].min()*1e3))
        except Blowup: q[n]=dict(fell=True)
    o['standing_4_legs']=q; return o
PARTS={**{f'grasp_{L}_limbs_{n}':(lambda L=L,j=j:grasp(L,j)) for L in (2,4,8) for n,j in dict(soft=SOFT,stiff=STIFF).items()},
 'tracking':tracking,'host_closed_grasp':host_closed,'host_closed_limit':host_limit,'legs':legs,'rigid_limit':rigid_limit,'faults':faults}
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('part',choices=['all',*PARTS]); a.add_argument('--record',action='store_true'); z=a.parse_args()
    o=json.loads(OUT.read_text()) if OUT.exists() else {}; o.update(label='our simulation',rule='timing RMS <= joint RMS / 3')
    for n in PARTS if z.part=='all' else [z.part]:
        o[n]=PARTS[n](); print(n,'done',flush=True)
        if z.record: OUT.parent.mkdir(exist_ok=True); OUT.write_text(json.dumps(o,indent=1)+'\n')
        else: print(json.dumps(o[n],indent=1))
