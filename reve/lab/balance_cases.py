"""Check the balance fixture with generalized momenta and matched diagnostic trials."""
import argparse
from dataclasses import replace
import numpy as np
from scipy.integrate import solve_ivp
from . import balance as b
from .balance import WHEEL,Scenario,Control,check,EVIDENCE,cc,receipt,COUNT,DT,RAD

INPUTS=[*b.INPUTS,'docs/rev-e/BALANCE-SPLIT.md',b.__file__,__file__]
DEVICES=range(7900,7904)


def conversion(row,s):
    t=row['theta']
    x=s.body
    # Cartesian center-of-mass velocities. Wheel energies distinguish spin
    # relative to ground and rotor motion relative to the pitching load.
    X=row['v']+x.h*np.cos(t)*row['w']
    Z=-x.h*np.sin(t)*row['w']
    T=x.M*(X*X+Z*Z)*.5+x.I*row['w']**2*.5
    T+=(x.m+x.J/x.r**2)*row['v']**2
    V=x.M*b.G*x.h*(np.cos(t)-np.cos(s.start))
    err=b.score(s,row,{})['mechanical_error_J']
    reference=T+V
    check(np.max(np.abs(reference-row['energy']))<2.e-11 and err<3.e-4,'energy closure')
    return float(np.max(np.abs(reference-row['energy'])))


def compare(fn):
    # Act on each of ten prior intervals with the torque actually applied
    # in a single rigid-body step. Integrate canonical momenta independently.
    s=replace(Scenario(),subdiv=1)
    trial=b.execute(fn,s,Control(),np.zeros((COUNT,2)))
    conversion(trial,s)
    m=s.body
    source=m.M*m.h
    ref=np.vstack([trial[k] for k in ['x','theta','v','w']]).T
    def mass(th):
        q=source*np.cos(th)
        return np.array([[m.M+2.*(m.m+m.J/m.r**2),q],[q,m.I+m.M*m.h**2]])
    evidence=[]
    for j in (0,8,240,777,1199,1200,1240,1300,1601,2981):
        q=ref[j-1] if j else np.array([0.,s.start,0.,0.])
        push=trial['load'][j]
        wheel=trial['torque'][j]
        def slope(time,y):
            theta=y[1]
            u,w=np.linalg.solve(mass(theta),y[2:])
            spin=u/m.r-w
            drive=wheel-2.*(m.viscous*spin+m.friction*np.tanh(spin/.1))
            road=m.rolling*(m.M+2.*m.m)*b.G*np.tanh(u/.008)
            # p_theta includes M h cos(theta) times axle velocity.
            pdot=source*np.sin(theta)*(b.G-u*w)
            return u,w,push+drive/m.r-road,pdot-drive+m.point*push*np.cos(theta)
        original=np.r_[q[:2],mass(q[1])@q[2:]]
        result=solve_ivp(slope,[0.,DT],original,method='DOP853',atol=1.e-14,rtol=1.e-11)
        y=result.y[:,-1]
        value=np.r_[y[:2],np.linalg.solve(mass(y[1]),y[2:])]
        difference=np.abs(value-ref[j])
        check(result.success and np.max(difference)<3.e-6,('mechanical step',j,difference))
        evidence.append(dict(k=j,effort_Nm=wheel,push_N=push,**dict(zip(
               ('distance_m','angle_rad','speed_m_s','rate_rad_s'),difference,strict=True))))
    return evidence


def controls():
    for name in b.MODES:yield Control(estimator=name,pole=0. if name=='gyro' else 1.5)


def variants(s):
    yield 'base',s
    yield 'fine',replace(s,subdiv=20)
    yield 'hot',replace(s,drift=.40*RAD,offset=.35*RAD)
    yield 'empty',replace(s,start=0.,push=0.)
    yield 'uncalibrated',replace(s,mislevel=.02,uncertainty=.02,offset=.50*RAD)
    yield 'high_imu',replace(s,lever=.30)
    yield 'bias',replace(s,accel_error=.020*b.G)
    yield 'link',replace(s,drop_begin=1206,drop_end=1212)
    yield 'host',replace(s,remote=1,delay=8)
    yield 'lag',replace(s,remote=1,delay=38)
    yield 'power',replace(s,cut=1206)
    yield 'shove',replace(s,push=40.)
    yield 'traction',replace(s,body=replace(s.body,grip=.15))


def run(record=False):
    lib,info=b.library()
    fn=b.connect(lib)
    other=compare(fn)
    rows=[];waves=[]
    for i in DEVICES:
        truth=b.sample('development',i) if i!=7900 else Scenario()
        noises=b.noise('development',i)
        for ctrl in controls():
            for key,case in variants(truth):
                row=b.execute(fn,case,ctrl,noises)
                mismatch=conversion(row,case)
                meta=dict(index=i,scenario=key,mode=ctrl.estimator)
                summary=b.score(case,row,meta)
                rows.append(dict(**summary,independent_error=mismatch))
                if i==7900:
                    waves.extend(b.trace(row,meta,20))
                    if key in ('base','link','lag'):print(key,ctrl.estimator,summary['outcome'],
                                   summary['peak_deg'],summary['peak_m'],summary['end_deg'])
    files=cc.write('wheel',[('development',rows,False),('momenta',other,False),
                     ('example',waves,True)],record)
    receipt('wheel',INPUTS,dict(compilation=info,scenarios=len(rows),observations=len(waves),
          gains=b.gains(),profiles=b.MODES),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
