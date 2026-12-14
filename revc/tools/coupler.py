"""Live motulator partner. Run inside the read-only, network-free C test container."""
import cmath
import json
import math
from pathlib import Path
import struct
import subprocess
import sys

sys.path[:0]=['/tool',f'/deps/usr/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages']
import numpy
import scipy
import tqdm
from motulator.drive.model import SynchronousMachine,SynchronousMachinePars,MechanicalSystem


class Machine:
    def __init__(self,params):
        p=params
        poles=7
        self.g=p['gear']
        self.eta=p['eff']
        self.machine=SynchronousMachine(SynchronousMachinePars(
            poles,p['R'],p['L'],p['L'],p['kt']/(1.5*poles)))
        self.rotor=MechanicalSystem(p['inertia']/(self.g*self.g),p['viscous']/(self.g*self.g))
        self.rotor.set_external_load_torque(lambda t:self.load)
        self.load=0.
        self.now=0.
        self.angle=math.radians(p['angle_deg'])/poles
        self.y=(self.machine.state.psi_s_dq,cmath.exp(1j*self.angle*poles),
                cmath.exp(1j*self.angle),0.)
        self.max_torque=0.
        self.disagreement=0.

    def outputs(self,t,y):
        mot,rot=self.machine,self.rotor
        mot.state.psi_s_dq,mot.state.exp_j_theta_m,rot.state.exp_j_theta_M,rot.state.w_M=y
        rot.set_outputs(t)
        mot.inp.w_M=rot.out.w_M
        mot.set_outputs(t)
        tau=mot.out.tau_M
        rot.inp.tau_M=tau*(self.eta if tau*rot.out.w_M>=0 else 1/self.eta)

    def rhs(self,t,y):
        self.outputs(t,y)
        return (*self.machine.rhs(t),*self.rotor.rhs(t))

    def advance(self,alpha,beta,load,dt):
        self.load=load/self.g
        self.machine.inp.u_s_ab=complex(alpha,beta)
        def add(state,k,weight):
            return tuple(a+weight*b for a,b in zip(state,k))
        y=self.y
        t=self.now
        k1=self.rhs(t,y)
        k2=self.rhs(t+.5*dt,add(y,k1,.5*dt))
        k3=self.rhs(t+.5*dt,add(y,k2,.5*dt))
        k4=self.rhs(t+dt,add(y,k3,dt))
        f,z,r,w=[a+dt*(p+2*q+2*m+n)/6 for a,p,q,m,n in zip(y,k1,k2,k3,k4)]
        self.angle+=cmath.phase(r/y[2])
        self.y=(f,z/abs(z),r/abs(r),w.real)
        self.now+=dt
        self.disagreement=max(self.disagreement,abs(self.y[1]-self.y[2]**7))
        self.outputs(self.now,self.y)
        self.max_torque=max(self.max_torque,abs(self.machine.out.tau_M))
        return (*self.machine.meas_currents(), self.angle/self.g,self.rotor.meas_speed()/self.g)


def simulate(ticks,extra):
    if sys.byteorder!='little':
        raise RuntimeError('Use a little-endian host for pipe doubles')
    params=json.loads(Path('/work/input.json').read_text())
    if params['locked'] or params['periods']*1800%ticks:
        raise ValueError('Need a moving motor and an integral number of exchanges')
    sims=[Machine(params) for i in range(2)]
    tx=struct.Struct('<17d')
    rx=struct.Struct('<10d')
    errors=[[0.]*5 for s in sims]
    count=params['periods']*1800//ticks
    with subprocess.Popen(['/machine','parameters.txt','cycles.csv','events.csv','detail.csv'],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as m:
        try:
            for j in range(count):
                buf=m.stdout.read(tx.size)
                if len(buf)!=tx.size:
                    raise IOError('Short simulation response '+repr(buf[:48])+m.stderr.read(1200).decode())
                values=tx.unpack(buf)
                dt=values[0]
                if abs(dt-ticks/36.e6)>2.e-14:
                    raise RuntimeError('Wrong exchange time')
                response=[]
                for k,s in enumerate(sims):
                    pos=1+8*k
                    alpha,beta,load=values[pos:pos+3]
                    # Optional disturbance is known only to the partner.
                    # No predicted current or motion is passed into advance.
                    if k==0 and .003<=s.now<.007:
                        load+=extra
                    y=s.advance(alpha,beta,load,dt)
                    response.extend(y)
                    for n,f in enumerate(y):
                        errors[k][n]=max(errors[k][n],abs(f-values[pos+3+n]))
                m.stdin.write(rx.pack(*response))
                m.stdin.flush()
            m.stdin.close()
            if m.stdout.read(1) or m.wait(timeout=10)!=0:
                raise RuntimeError(m.stderr.read(1600).decode())
            summary=json.loads(m.stderr.read())
        except Exception:
            m.kill()
            raise
    report=dict(count=count,exchange_ticks=ticks,run=summary,extra_load_Nm=extra,
        max_predictor_error=errors,max_torque_Nm=[s.max_torque for s in sims],
        max_electrical_angle_closure=[s.disagreement for s in sims],
        seconds=[s.now for s in sims],
        versions=dict(python=sys.version.split()[0],numpy=numpy.__version__,scipy=scipy.__version__,
                      tqdm=tqdm.__version__))
    Path('partner.json').write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    simulate(int(sys.argv[1]),float(sys.argv[2]))
