"""Writes result.json. Run: ../../bin/light python3 -B run.py"""
import json,math
from pathlib import Path
from model import *
J=joints();out=dict(label='our simulation',pin=PIN)
D=math.radians
def ms(x):return None if x is None else round(1000*x,3)
print('== cut deadlines (ms from wrong torque request to transistors off)')
rows=[]
for k,j in J.items():
    c=j['load']/(j['kt']*j['gear']*j['eff']) if k!='P' else 0
    for tag,I in(('continuous',j['continuous']),('peak',j['peak'])):
        for eta in(1.,j['eff']):
            Tr=j['kt']*j['peak']*j['gear']*j['eff']
            whit=Tr/math.sqrt(j['K']*j['inertia'])   # impact torque equals rated peak
            r=dict(joint=j['name'],fault=tag,A=I,eta=eta,torque=I*j['kt']*j['gear']*eta,
              accel=(I*j['kt']*j['gear']*eta+j['load'])/j['inertia'],rise_ms=ms(rise(j,I)),hit_speed=whit)
            for n,deg in(('x1',1),('x5',5)):r[n]=ms(runaway(j,I,0.,lambda t,w,x:x>=D(deg),eta)[0])
            r['ke2']=ms(runaway(j,I,j['speed'],lambda t,w,x:w>=math.sqrt(2)*j['speed'],eta)[0])
            r['rated_speed']=ms(runaway(j,I,0.,lambda t,w,x:w>=j['speed'],eta)[0])
            r['hit']=ms(runaway(j,I,0.,lambda t,w,x:w>=whit,eta)[0])
            w5=runaway(j,I,j['speed'],lambda t,w,x:t>=.005,eta)[1];w10=runaway(j,I,j['speed'],lambda t,w,x:t>=.010,eta)[1]
            r['w_after_5ms'],r['w_after_10ms']=w5,w10
            r['J_after_10ms']=.5*j['inertia']*w10**2
            t,w,x=runaway(j,I,j['speed'],lambda t,w,x:j['kt']/1.5*math.sqrt(3)*w*j['gear']>=j['bus'],eta,tmax=1.)
            r['emf_reaches_bus_ms'],r['w_end']=ms(t),w
            rows.append(r);print({a:(round(b,3) if isinstance(b,float) else b) for a,b in r.items()})
out['deadlines']=rows
print('== finger into soft contact: speed whose impact force equals 35 N, m=J/r^2');soft=[]
f=J['P'];m=f['inertia']/f['lever']**2
for kc in(1e3,5e3,2e4,f['K']/f['lever']**2):
    v=35/math.sqrt(kc*m);w=v/f['lever'];r=[ms(runaway(f,I,s,lambda t,ww,x:ww>=w,1.)[0]) if w>s else None for I in(2,5) for s in(0.,2.)]
    soft.append(dict(k_N_per_m=kc,v=v,w=w,ms_2A_rest_moving_5A_rest_moving=r));print(soft[-1])
out['finger_contact']=soft
print('== supply cut only, bridge still working');sc=[]
for k,j in J.items():
    for tag,I in(('push peak',j['peak']),('push cont',j['continuous']),('brake peak',-j['peak']),('brake cont',-j['continuous'])):
        for C in(j['cap'],1730e-6):
            for w in((0.,j['speed']) if I>0 else (j['speed'],3*j['speed'])):
                r=supply_cut(j,I,w,C);r=dict(joint=j['name'],case=tag,I=I,w0=w,C_uF=C*1e6,**r);sc.append(r)
                print({a:(round(b,4) if isinstance(b,float) else b) for a,b in r.items()})
for k in('arm','H'):
    j=J[k];I=-j['load']/(j['kt']*j['gear'])
    for C in(j['cap'],1730e-6):
        r=dict(joint=j['name'],case='steady lowering',I=I,w0=j['speed'],C_uF=C*1e6,**supply_cut(j,I,j['speed'],C,hold=True,tmax=.5));sc.append(r)
        print({a:(round(b,4) if isinstance(b,float) else b) for a,b in r.items()})
out['supply_cut']=sc
print('== bridge off, supply already open: current tail into the capacitor');bo=[]
for k,j in J.items():
    for w in(0.,j['speed'],-j['speed']):
        worst=dict(t=0,V=0)
        for n in range(12):
            b=Bridge(j,w,j['peak'],theta=n*math.pi/6);T0=b.torque();t95=None
            while any(abs(x)>1e-6 for x in b.i) and b.t<.02:
                T=b.step(1e-7)
                if t95 is None and abs(b.torque())<=.05*T0:t95=b.t
            worst=dict(t=max(worst['t'],b.t),V=max(worst['V'],b.V))
        w0=b;r=dict(joint=j['name'],w0=w,tail_us=worst['t']*1e6,peak_V=worst['V'],start_V=j['bus'],
          stored_mJ=750*j['L']*j['peak']**2,cap_uF=j['cap']*1e6);bo.append(r);print({a:(round(b,2) if isinstance(b,float) else b) for a,b in r.items()})
out['bridge_off']=bo
print('== overspeed generator: joint speed where a dead bridge starts charging the bus')
out['generator']={j['name']:j['bus']*1.5/math.sqrt(3)/j['kt']/j['gear'] for j in J.values()};print(out['generator'])
print('== windings shorted');sh=[]
for k,j in J.items():
    b=short_damping(j);best=max((short_iq(j,.1*n)[1],.1*n) for n in range(1,5000))
    for mult in(1,3):
        w=mult*j['speed'];A,iq=short_iq(j,w)
        pk=0;Tm=0
        for n in range(6):
            s=Bridge(j,w,0.,theta=n*math.pi/6,mode='short',free=False)
            while s.t<.01:s.step(1e-6);pk=max(pk,max(map(abs,s.i)));Tm=max(Tm,-s.torque()*j['gear'])
        s=Bridge(j,w,0.,mode='short');T5=None
        while s.t<.4:
            s.step(2e-6)
            if T5 is None and s.w<=w/2:T5=s.t
        r=dict(joint=j['name'],w0=w,damping=b,tau_ms=1000*j['inertia']/b,steady_A=A,steady_Nm=iq*j['kt']*j['gear'],
          transient_peak_A=pk,transient_peak_Nm=Tm,rated_peak_A=j['peak'],half_speed_ms=ms(T5),speed_400ms=s.w,creep_linear=j['load']/b)
        sh.append(r);print({a:(round(b,3) if isinstance(b,float) else b) for a,b in r.items()})
out['short']=sh
print('== loaded joint travel to rest: cut at tc (4.8/10/25 ms) then brake torque at tb after cut')
dr=[]
for k in('arm','H'):
    j=J[k];
    # Mayr B.8981 p.15 nominal torque, p.18 DC-side t1 +20 %; full torque only at t1 (late, so pessimistic).
    # Brake on the motor shaft at the joint's own gear, 0.9 backward path as in the project's notes.
    for size,MN,t1 in({'arm':(('60',1.4,15e-3),('70',2.7,20e-3)),'H':(('80',4.,20e-3),('100',9.,30e-3))}[k]):
        Tb=MN*j['gear']*.9
        for start,w0 in(('holding',0.),('moving',j['speed'])):
            for tc in(0.,.0048,.0063,.010,.025):
                if tc:_,w,x=runaway(j,j['peak'],w0,lambda t,ww,x:t>=tc);x+=w0*tc
                else:w,x=w0,0.
                for short in(False,True):
                    y,t=drop(j['load'],j['inertia'],w,None,t1*1.2,Tb,short_damping(j) if short else 0.)
                    dr.append(dict(joint=j['name'],start=start,cut_ms=tc*1e3,brake='Mayr Cobot '+size,joint_Nm=Tb,w_cut=w,
                      shorted=short,travel_deg=math.degrees(x+y),motion_stops_ms=1000*(tc+t),brake_J=.5*j['inertia']*w*w+j['load']*y))
                    r=dr[-1];print(*[round(v,2) if isinstance(v,float) else v for v in r.values()])
out['drop']=dr
Path(__file__).with_name('result.json').write_text(json.dumps(out,indent=1)+'\n')
