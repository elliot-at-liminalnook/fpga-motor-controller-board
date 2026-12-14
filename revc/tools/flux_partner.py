"""Independent rotor-frame replay using pinned motulator inside the offline sandbox."""
import sys
import math
import json
from pathlib import Path
import cmath
sys.path[:0]=['/tool',f'/deps/usr/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages']
import numpy as np
import scipy
import tqdm
from motulator.drive.model import SynchronousMachine,SaturatedSynchronousMachinePars


def replay(test):
    # Reconstruct the flux-current relation by trapezoidal integration
    # of the incremental slope. No inverse or field values from the plant.
    p=test['parameters']
    dm=.002
    amps=np.arange(0.,150.+.5*dm,dm)
    slope=p['inductance']*1.e-6*(p['fraction']+(1-p['fraction'])/(1+(amps/p['knee'])**2))
    values=np.r_[0.,np.cumsum(.5*dm*(slope[1:]+slope[:-1]))]
    pm=.08*p['magnet']/(1.5*7)
    active=False
    def magnetic(psi):
        rel=complex(psi)-pm
        radius=abs(rel)
        if radius<1.e-18:return 0j
        if active and radius>values[-1]:raise ArithmeticError('Extrapolation of flux map')
        return float(np.interp(radius,values,amps))*rel/radius
    par=SaturatedSynchronousMachinePars(n_p=7,R_s=.039,i_s_dq_fcn=magnetic)
    if abs(par.psi_f-pm)>1.e-11:raise ArithmeticError('Unresolved permanent magnet flux')
    motor=SynchronousMachine(par)
    active=True
    psi=complex(par.psi_f)
    orientation=1.+0j
    def derivative(f,u):
        motor.state.psi_s_dq=f
        motor.state.exp_j_theta_m=u
        motor.set_outputs(0.)
        return motor.rhs(0.)
    err=err_sq=tau_err=passage=0.
    torque=ref=peak=0.
    count=0
    for text in Path(test['path']).read_text().splitlines():
        step,d,q,w,i,j,torque_in,theta=map(float,text.split())
        if step!=p['tape']:raise ValueError('Unmatched exchange')
        h=step/36000000.
        motor.inp.u_s_ab=complex(d,q)
        motor.inp.w_M=w
        k1,r1=derivative(psi,orientation)
        a=motor.out.tau_M
        k2,r2=derivative(psi+k1*h*.5,orientation+r1*h*.5)
        b=motor.out.tau_M
        k3,r3=derivative(psi+k2*h*.5,orientation+r2*h*.5)
        c=motor.out.tau_M
        k4,r4=derivative(psi+k3*h,orientation+r3*h)
        e=motor.out.tau_M
        psi+=h*(k1+2*k2+2*k3+k4)/6.
        orientation+=h*(r1+2*r2+2*r3+r4)/6.
        derivative(psi,orientation)
        diff=abs(motor.out.i_s_ab-complex(i,j))
        err=max(err,diff);err_sq+=diff*diff
        got=float((a+2*b+2*c+e)/6.)
        tau_err=max(tau_err,abs(got-torque_in))
        torque+=got;ref+=torque_in
        passage=max(passage,abs(orientation-cmath.exp(7j*theta)))
        peak=max(peak,abs(motor.out.i_s_ab))
        count+=1
    return dict(trial=p['name'],exchanges=count,us=p['tape']/36.,
        peak_A=float(peak),largest_vector_error_A=float(err),rms_A=math.sqrt(err_sq/count),
        max_torque_error_Nm=tau_err,mean_torque_Nm=torque/count,
        reference_Nm=ref/count,position_error=float(passage))


cases=json.loads(Path('cases.json').read_text())
data=[replay(c) for c in cases]
Path('compare.json').write_text(json.dumps(dict(versions=dict(numpy=np.__version__,
   scipy=scipy.__version__,tqdm=tqdm.__version__),result=data),allow_nan=False))
