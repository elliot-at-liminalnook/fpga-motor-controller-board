"""Investigate residual torque after the diodes stop conducting in the lumped model."""
import argparse
import numpy as np
from . import open_spice as pair,passive as m,coast_compare as cc
from .records import EVIDENCE,receipt,check

INPUTS=[*pair.INPUTS,pair.__file__,__file__,EVIDENCE/'shutdown_spice.json',
        EVIDENCE/'impedance-sources.json']
VARIANTS=[('original',1.,1.,1.,5),('coarse',1.,1.,1.,20),('large',4.,1.,1.,5),
          ('small',.25,1.,1.,2.5),('extra_R',1.,10.,1.,5),('extra_loss',1.,100.,1.,5),
          ('half_L',1.,1.,.5,5)]


def calculate(x,cap,t,y,poles):
    # In this interval all three pole voltages must be strictly between the
    # diode limits. Removing common mode gives L i'' + R i' + i/C = -e'.
    # Include the particular solution for the moving rotor's periodic forcing.
    inductance=x['Lq']
    damping=x['R']/(2.*inductance)
    rate=np.sqrt(1./(inductance*cap)-damping**2)
    forced=[]
    gradient=[]
    predicted=[]
    quiet=t-t[0]
    for j in range(3):
        _,terms,angle=pair.signal(x,j)
        f=np.zeros_like(t)
        slope=np.zeros_like(t)
        g=np.zeros_like(t)
        for k,amplitude,offset in terms:
            if k%3==0:continue
            w=k*x['omega']*x['pole']
            h=x['K']*(2./3)*amplitude*np.exp(1j*(w*t+k*angle+offset))
            g+=h.real
            solution=-1j*w*x['omega']*h/(1./cap-w*w*inductance+1j*w*x['R'])
            f+=solution.real
            slope+=(1j*w*solution).real
        forced.append(f)
        gradient.append(g)
        a=y[0,j]-f[0]
        b=((poles[0,j]-np.mean(poles[0])-x['omega']*g[0]-x['R']*y[0,j])/inductance
             -slope[0]+damping*a)/rate
        predicted.append(f+(a*np.cos(quiet*rate)+b*np.sin(quiet*rate))*np.exp(-quiet*damping))
    truth=y-np.array(forced).T
    k=np.argmax(np.ptp(truth,axis=0))
    z=truth[:,k]
    edges=np.flatnonzero((z[:-1]<0.)&(z[1:]>=0.))
    times=t[edges]-z[edges]*np.diff(t)[edges]/np.diff(z)[edges]
    check(len(times)>=3,'fewer than two periods')
    period=np.median(np.diff(times))
    g=np.array(gradient).T
    tor=np.sum(g*y,axis=1)
    th=np.sum(g*np.array(predicted).T,axis=1)
    end=t[-1]-t[0]
    rms=lambda value:np.sqrt(np.trapezoid(value**2,t)/end)
    mismatch=np.max(abs(y-np.array(predicted).T),axis=1)
    info=dict(t0_us=1.e6*t[0],us=end*1.e6,kHz=.001/period,theory_kHz=rate*.001/(2.*np.pi),
          cycles=len(times)-1,oscillation_A=max(abs(z)),end_A=max(abs(y[-1])),
          predicted_decay_us=1.e6/damping,peak_Nm=max(abs(tor)),rms_Nm=rms(tor),
          signed_Nm=np.trapezoid(tor,t)/end,negative_uNs=1.e6*np.trapezoid(np.maximum(-tor,0.),t),
          deviation_rms_A=rms(mismatch),difference_Nm=rms(tor-th))
    return info,np.column_stack((t,y[:,k],np.array(predicted)[k],tor,th))


def run(record=False):
    rows=[]
    series=[]
    info=[]
    with pair.solvers() as sources:
        for x,dt,scale in pair.cases():
            if dt!=20 or scale!=1 or x['episode']!='frozen' or x['motor'] not in ('D50','BW'):continue
            for label,amount,R,L,step in VARIANTS:
                if x['motor']=='BW' and label!='original':continue
                ref=dict(x,R=x['R']*R,Lu=x['Lu']*L,Lq=x['Lq']*L)
                body=pair.circuit(ref,m.Circuit(),amount)
                cap=ref['cap']*amount
                duration=380.e-6 if x['motor']=='BW' else 110.e-6
                for xy in (False,True):
                    print(x['motor'],label,xy,flush=True)
                    raw,runinfo=pair.spice.solve('free ringing',body,pair.OUTPUT,duration,step*1.e-9,
                                                 xy,method='gear',reltol=1.e-6)
                    a=np.array(raw)
                    t=a[:,0]
                    bus=a[:,1]
                    poles=a[:,7:]
                    margin=np.min(np.minimum(poles+ref['diode'],bus[:,None]+ref['diode']-poles),axis=1)
                    last=np.flatnonzero(margin<0.)
                    check(len(last)>0,'no conduction')
                    start=int(last[-1])+1
                    check(start<len(t)-2,'still conducting')
                    result,lines=calculate(ref,cap,t[start:],a[start:,4:7],poles[start:])
                    tag=f"{x['motor']}_{label}_{runinfo['solver']}"
                    info.append(dict(name=tag,**runinfo))
                    rows.append(dict(name=tag,nF=cap*1.e9,uH=ref['Lq']*1.e6,ohm=ref['R'],
                                ns=step,rail_V=max(bus),**result))
                    if label!='coarse':
                        for row in lines[::max(1,len(lines)//1400)]:
                            series.append(dict(name=tag,t=row[0],phase=row[1],analytic=row[2],
                                              torque=row[3],model=row[4]))
    files=cc.write('ring',[('summary',rows,False),('traces',series,True)],record)
    receipt('ring',INPUTS,dict(sources=sources,decks=info),record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
