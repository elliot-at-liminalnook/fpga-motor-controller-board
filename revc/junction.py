"""Cross-check the temperature of individual switches using derived manufacturer data.

Independent implementation of a temperature estimator. The two networks
represent correlations above a sensor, never two supplies of cooling.
"""
import argparse
from functools import lru_cache
import json
import math
import numpy as np
import scipy
from .held import HERE,EVIDENCE,need,canonical,digest
from .commercial import M,loss_w,PROF,PROFILES,OUT
from .baseline import save,tab,rounded
from .tools.hot_reference import NETWORK,REV
from .thermal import Heat

DATA=json.loads(NETWORK.read_text())
need(DATA['commit']==REV,'Heat data commit')
MODELS=DATA['models']
REDUCE={'x1':115.,'n1':140.,'c1':140.}


@lru_cache(maxsize=24)
def network(model,plate,coupled=False):
    """Return state-space dynamics and the readout of each junction minus sensor.

    Default follows the MPAT convention that pad power equals injected
    switch loss instantaneously. Optional coupled mode sends actual junction
    heat flux to its pad. This changes only the transient.
    """
    f=MODELS[model]
    n=9 if plate else 8
    cap=f['C_solid'][:n]
    links=[(i,j,g) for i,j,g in f['coupling'] if max(i,j)<n]
    R=np.array(f['R_junction'])
    tau=np.array(f['tau_junction'])
    if coupled:
        core=Heat.physical(cap+list(tau/R),f['to_air'][:n]+[0.]*6,
             links+[(k,n+k,1./R[k]) for k in range(6)],np.eye(n+6)[:,n:])
    else:
        core=Heat.physical(cap,f['to_air'][:n],links,np.eye(n)[:,:6])
    a=np.zeros((n+7,n+7))
    b=np.zeros((n+7,6))
    h=np.zeros((6,n+7))
    nodes=len(core.A)
    a[:nodes,:nodes]=core.A
    b[:nodes,:]=core.B
    # Nonloading first-order thermistor sensor follows local copper.
    a[-1,[6,-1]]=np.array([1.,-1.])/f['tau_read']
    h[:,-1]=-1.
    h[:,n:n+6]=np.eye(6)
    if not coupled:
        a[n:n+6,n:n+6]=-np.diag(1./tau)
        b[n:n+6,:]=np.diag(R/tau)
        h[:,:6]=np.eye(6)
    return Heat(a,b),h


@lru_cache(maxsize=300)
def rise(model,dt=math.inf,coupled=False):
    ans=[]
    for plate in [False,True]:
        plant,h=network(model,plate,coupled)
        ans.append(h@plant.step(dt)[1])
    return np.array(ans)


def distribution(model,volts,hz,amps,angles=None):
    """Per-angle arrays of fixed heat and squared on-state current per switch.

    A row without angles uses the exact mean over one electrical revolution.
    Pair order within each phase is upper, lower.
    """
    f=MODELS[model]
    need(volts>0. and hz>0. and amps>=0.,'Invalid operating point')
    if angles is None:
        sq=np.full((1,6),.25*amps**2)
        hard_bar=np.full((1,6),amps/math.pi)
        hard_sq=sq
        diode_bar=hard_bar
    else:
        theta=np.asarray(angles).reshape(-1,1)
        signed=amps*np.cos(theta-[0.,math.tau/3,2*math.tau/3])
        z=np.repeat(signed,2,axis=1)*np.tile([1.,-1.],3)
        hard_bar=np.maximum(0.,z)
        hard_sq=hard_bar**2
        diode_bar=np.maximum(0.,-z)
        sq=.5*z*z
    k=hz*(1.+hz*f['hard_s_per_Hz'])
    fixed=sq*np.tile(f['R_added'],3)
    fixed+=.5*hz*volts*f['fixed_J_V']
    fixed+=2.*hz*f['diode_Vs']*diode_bar
    fixed+=k*(hard_bar*volts*np.tile(f['hard_J_VA'],3)+hard_sq*f['hard_J_A2'])
    return fixed,sq


def watts(model,coeffs,temp):
    fixed,sq=coeffs
    f=MODELS[model]
    return fixed+sq*f['R25']*(1.+f['alpha']*(np.clip(temp,-55.,200.)-25.))


def solve(model,board,coeffs,gain,prior=None):
    """Solve for per-device junction temperature including on-resistance feedback."""
    n=coeffs[0].shape[0]
    shape=(n,6)
    baseline=np.full(shape,board,dtype=float)
    junction=baseline.copy()
    if prior is None:
        prior=np.zeros((2,n,6))
    for it in range(80):
        q=watts(model,coeffs,junction)
        estimates=prior+q@gain.transpose(0,2,1)
        calculated=baseline+np.maximum(estimates.max(axis=0),0.)
        tol=float(np.max(np.abs(calculated-junction)))
        junction=calculated
        if tol<1e-8:
            return junction,q,estimates,it+1
    raise ValueError('Thermal feedback has not converged')


def scenario(model,job,bus,hz,cool,hold,continuous=None,peak=None,ambient=40.,
             pulse=.2,angles=360,coupled=False):
    p=PROF[job]
    m=M[model]
    if continuous is None:
        continuous=p['continuous']
    if peak is None:
        peak=p['peak']
    R,C,_=m['cooling'][cool]
    theta=math.tau*np.arange(angles)/angles if hold else None
    p0=loss_w(model,bus,hz,continuous)
    p1=loss_w(model,bus,hz,peak)
    sensor0=ambient+p0*R
    sensor1=sensor0+(p1-p0)*R*(-math.expm1(-pulse/(R*C)))
    steady=rise(model,math.inf,coupled)
    step=rise(model,pulse,coupled)
    c=distribution(model,bus,hz,continuous,theta)
    d=distribution(model,bus,hz,peak,theta)
    j0,q0,offset,n0=solve(model,sensor0,c,steady)
    # At pulse start the prior junction-to-sensor differences are steady.
    # Use the end-of-pulse Rds for the added heat during this interval.
    prior=offset-q0@step.transpose(0,2,1)
    j1,q1,_,n1=solve(model,sensor1,d,step,prior)
    a0,k0=np.unravel_index(np.argmax(j0),j0.shape)
    a1,k1=np.unravel_index(np.argmax(j1),j1.shape)
    return rounded(dict(model=model,job=job,V=bus,Hz=hz,cooling=cool,ambient_C=ambient,
          regime='hold' if hold else 'rotating',network='coupled' if coupled else 'sensor',
          continuous_A=continuous,peak_A=peak,duration_ms=pulse*1e3,
          board_C=sensor0,board_limit_C=m['maxTemp'],board_W=p0,boost_board_W=p1,
          steady_peak_C=float(j0.max()),first_reduction_C=REDUCE[model],
          comparison_limit_C=m['maxJunctionTemp'],steady_angle_deg=float(a0*360/angles) if hold else '',
          steady_switch=int(k0),max_allocated_W=float(q0.sum(axis=1).max()),
          end_board_C=sensor1,end_peak_C=float(j1.max()),end_angle_deg=float(a1*360/angles) if hold else '',
          end_switch=int(k1),peak_allocated_W=float(q1.sum(axis=1).max()),
          steady_margin_C=float(min(m['maxTemp']-sensor0,REDUCE[model]-j0.max())),
          pulse_margin_C=float(min(m['maxTemp']-sensor1,REDUCE[model]-j1.max())),
          iterations=max(n0,n1)))

# Static defaults transcribed from bldc_servo_structs.h (family 1,2,3).
# End-of-band values are negative in firmware. Cap cannot go below zero.
BAND={'x1':(90.,15.,-20.),'n1':(50.,25.,-20.),'c1':(50.,25.,-3.)}


def thermal_limit(model,sensor,junction):
    onset,width,end=BAND[model]
    start=M[model]['maxCurrent']
    frac=np.maximum(np.maximum(0.,(sensor-onset)/width),(junction-REDUCE[model])/25.)
    return np.maximum(0.,start+(end-start)*frac)


def limit_temps(model,current):
    onset,width,end=BAND[model]
    start=M[model]['maxCurrent']
    need(0<=current<=start,'Thermal threshold outside current rating')
    frac=(start-current)/(start-end)
    return (onset+frac*width,REDUCE[model]+frac*25.)


def duty_term(model,angles,bus,path):
    """Change from half duty in i^2 (A^2) per A^3 at stationary centered PWM."""
    if not path:
        return 0.,0.
    phi=np.asarray(angles).reshape(-1,1)
    phase=np.cos(phi-[0.,math.tau/3,2*math.tau/3])
    v=path*phase/bus
    duty=v-.5*(v.min(axis=1,keepdims=True)+v.max(axis=1,keepdims=True))
    need(np.max(np.abs(duty))*M[model]['maxCurrent']<.5,'Saturated duty test')
    sq=np.repeat(phase**2*duty,2,axis=1)*np.tile([1.,-1.],3)
    return np.tile(MODELS[model]['R_added'],3)*sq,sq


def common(model,bus,hz,cool,ambient,angles,hold,current,path=0.):
    temp=ambient+M[model]['cooling'][cool][0]*loss_w(model,bus,hz,current)
    coeff=distribution(model,bus,hz,current,angles if hold else None)
    if path and hold:
        changes=duty_term(model,angles,bus,path)
        coeff=tuple(x+current**3*y for x,y in zip(coeff,changes))
    junction,q,_,_=solve(model,temp,coeff,rise(model))
    return temp,junction,q


def sustainable(model,bus,hz,cool,ambient,hold,angles=360,path=0.):
    """Highest fixed current satisfying thermal cap for all tested orientations."""
    theta=math.tau*np.arange(angles)/angles
    def margin(i):
        t,j,_=common(model,bus,hz,cool,ambient,theta,hold,i,path)
        return float(thermal_limit(model,t,j.max()))-i
    low,high=0.,M[model]['maxCurrent']
    for _ in range(18):
        m=(low+high)*.5
        if margin(m)>=0.:
            low=m
        else:
            high=m
    return low


def timed(model,bus,hz,cool,hold,initial,peak,ambient=40.,pulse=.2,angles=360,
          dt=.001,coupled=False,slew=10000.,keep=False,euler=False,path=0.):
    """Warm step with algebraic thermal limit checked each dt.

    The limit uses a current request ramp and sensor read at step start.
    Switch power updates from previous temperature, using a virtual sensor.
    No vendor firmware executes here. Count current reduction separately
    from the finite initial command rise. No autonomous reset after cutoff.
    """
    need(0<=initial<=peak<=M[model]['maxCurrent'] and dt>0 and pulse>=dt and
         abs(pulse/dt-round(pulse/dt))<1e-7 and slew>0,'Pulse')
    theta=math.tau*np.arange(angles)/angles
    sensor,j,q=common(model,bus,hz,cool,ambient,theta,hold,initial,path)
    n=len(j)
    refused=thermal_limit(model,sensor,j.max())<initial
    if refused:
        return dict(state='initial hold unavailable',delivered_A='',ceiling_first_ms='',
                    end_sensor_C='',end_hot_C='',lost_impulse_pct='',worst_angle_deg='')
    banks=[]
    for plate in (False,True):
        plant,h=network(model,plate,coupled)
        if euler:
            x,y=np.eye(len(plant.A))+plant.A*dt,dt*plant.B
            need(abs(np.linalg.eigvals(x)).max()<1,'Unstable step')
        else:
            x,y=plant.step(dt)
        banks.append([q@plant.steady.T,x.T,y.T,h.T])
    # Heat coefficients as functions of current. Each component is known
    # to be a polynomial in magnitude at an individual orientation.
    cf=[distribution(model,bus,hz,level,theta if hold else None) for level in (0.,1.,2.)]
    fixed=cf[0][0]
    square=(cf[2][0]+fixed)*.5-cf[1][0]
    linear=cf[1][0]-square-fixed
    ohmic=cf[1][1]
    cubic,duty=duty_term(model,theta,bus,path if hold else 0.)
    # Board power fit is independent of the per-switch allocation.
    from .commercial import quadratic
    a,b,c=quadratic(model,bus,hz)
    R,C,_=M[model]['cooling'][cool]
    fraction=-math.expm1(-dt/(R*C))
    board=np.full(n,sensor,dtype=float)
    demand=initial
    received=np.zeros(n)
    requested=0.
    first=None
    trace=[]
    for k in range(round(pulse/dt)):
        demand=min(peak,demand+dt*slew)
        maximum=thermal_limit(model,board,j.max(axis=1))
        delivered=np.minimum(demand,maximum)
        need(np.min(delivered)>0.,'Thermal cutoff, do not auto-restart')
        if first is None and (delivered<demand-1.e-9).any():
            first=k*dt
        i=delivered[:,None]
        q=watts(model,(fixed+i*(linear+i*(square+i*cubic)),(ohmic+i*duty)*i*i),j)
        board+=fraction*(ambient+R*(c+delivered*(b+delivered*a))-board)
        j=np.repeat(board[:,None],6,axis=1)
        for bank in banks:
            state,F,G,H=bank
            state=state@F+q@G
            bank[0]=state
            j=np.maximum(j,board[:,None]+state@H)
        received+=delivered*dt
        requested+=demand*dt
        if keep:
            trace.append(rounded(dict(ms=(k+1)*dt*1.e3,demand_A=demand,min_A=float(delivered.min()),
                            high_C=float(j.max()),sensor_C=float(board.max()))))
    worst=int(np.argmin(received)) if first is not None else int(np.argmax(j.max(axis=1)))
    rec=rounded(dict(state='reduced' if first is not None else 'full request',
        delivered_A=float(delivered.min()),ceiling_first_ms=first*1e3 if first is not None else '',
        end_sensor_C=float(board.max()),end_hot_C=float(j.max()),
        lost_impulse_pct=float((1.-received.min()/requested)*100),
        worst_angle_deg=worst*360./angles if hold else ''))
    return (rec,trace) if keep else rec

# Winding plus illustrative switch/shunt path for modulation. No lead loss.
PATH_R={'P':.37,'arm':.105,'H':.042}


def tests():
    for model,job,cool,volts,hz in [
        ('c1','P','none',[24,29.4,33.6,36,48],[30000]),
        ('n1','arm','fan_5v',[29.4,33.6,36,48],[20000]),
        ('x1','arm','none',[29.4,33.6,36,48],[15000,20000]),
        ('n1','H','max',[24,33.6,48],[20000]),
        ('x1','H','fan_12v',[23.2,24,25.2,29.4,29.6,33.6,36,42,48,50.4],[15000,20000,24000]),
        ('x1','H','fan_5v',[24,29.4,33.6,48],[15000,20000]),
        ('x1','H','heatspreader',[24,33.6],[15000]),
    ]:
        for v in volts:
            for f in hz:
                for t in ((25.,40.,50.) if (v in (29.4,33.6,48) and f!=24000) else (40.,)):
                    for hold in ((False,True) if job=='H' else (True,)):
                        yield (model,job,v,f,cool,t,hold)


def evaluate():
    for model,job,bus,hz,cool,ambient,hold in tests():
        p=PROF[job]
        path=PATH_R[job]
        envelope=sustainable(model,bus,hz,cool,ambient,hold,360,path)
        for gear in ([8.,12.] if job=='H' and model=='x1' and hold and ambient==40 else [p['gear']]):
            r=p['gear']/gear
            amps,peak=p['continuous']*r,p['peak']*r
            s=scenario(model,job,bus,hz,cool,hold,amps,peak,ambient)
            # The first results assume no reduction and half conduction duty.
            # The last columns are a separate case with active thermal cap.
            cap=timed(model,bus,hz,cool,hold,amps,peak,ambient,coupled=True,euler=True,path=path)
            _,limit=limit_temps(model,peak)
            yield rounded(dict(**s,gear=gear,duty_path_R=path if hold else 0.,
                               thermal_ceiling_A=envelope,peak_temp_bound_C=limit,**cap))


def studies():
    rows=[]
    trace=[]
    for coupled,euler,path,angles,dt in (
            (False,False,0.,360,1.),(True,False,0.,360,1.),(True,True,0.,360,1.),
            (True,True,.042,360,1.),(True,True,.056,360,1.),(True,False,.042,360,1.),
            (True,False,.042,720,.5),(True,False,.042,1440,.25)):
        r,t=timed('x1',33.6,15000,'fan_12v',True,30.,60.,dt=dt*1e-3,angles=angles,
                coupled=coupled,euler=euler,path=path,keep=True)
        rows.append(dict(coupled=coupled,euler=euler,duty_path_R=path,angles=angles,dt_ms=dt,**r))
        if coupled and euler and path==.042:
            trace=t
    need(abs(rows[-1]['delivered_A']-rows[-2]['delivered_A'])<.05 and
         abs(rows[-1]['ceiling_first_ms']-rows[-2]['ceiling_first_ms'])<1.,
         'Refine the pulse again')
    return rows,trace


def verify(record=False):
    from .commercial import validate
    validate()
    sweep,trace=studies()
    comparison=list(evaluate())
    save(EVIDENCE/'junction.csv',tab(comparison),record)
    save(EVIDENCE/'junction-refine.csv',tab(sweep),record)
    save(EVIDENCE/'junction-pulse.csv',tab(trace),record)
    note=dict(commit=REV,scope='Analytical models of temperature response, no hardware or firmware executed',
              rows=len(comparison),numpy=np.__version__,scipy=scipy.__version__,
              inputs={p.name:digest(p) for p in
                      [NETWORK,OUT,HERE/'junction.py',HERE/'thermal.py',HERE/'commercial.py',PROFILES]})
    save(EVIDENCE/'junction.json',canonical(note),record)
    print(len(comparison),'junction comparisons and',len(sweep),'refinements')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
