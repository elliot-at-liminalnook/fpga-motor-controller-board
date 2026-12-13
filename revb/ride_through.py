"""Isolated controller after battery opening. No credit after an electrical veto."""
from math import sqrt,expm1,isclose
from itertools import product
import csv,sys
from cases import H,kt,check
from support import descent

def simulate(count,load,winding,policy,delay,banks=1,dt=20e-6,cap=.00173,initial_V=50.4):
    # The separate control supply is assumed viable only while modeled link is in range.
    # Keep H effort per amp for comparability. 90% of braking work is available before
    # explicit dissipation. This is a sensitivity, not an identified generator model.
    check(count in (1,2) and policy in ('fixed','taper') and banks in (0,1)
          and 0<dt<=50e-6 and 0<cap and 24<=initial_V<=50.4 and 0<=delay<=.05
          and 0<load<kt(H)*H['continuous'] and 1<=winding<=1.4,'trial bounds')
    J=H['inertia']
    K=kt(H)
    v=H['speed']
    e0=e=.5*cap*initial_V**2
    heat=copper=board=gear=0.
    on=False
    V=peak=low=initial_V
    time=travel=held=0.
    result='timeout'
    steps=0
    while time<1.0:
        steps+=1
        check(steps<2/dt,"integration progress")
        stopped=v==0
        if stopped and held>=delay-1e-12:
            result='rest_and_wait'
            break
        if not 24<=V<58:
            result='low_link' if V<24 else 'high_link'
            break
        # Staged rise over 12 control epochs. Requests are recomputed at 20 kHz.
        if stopped:
            amps=load/K
        elif time==0 or abs(time*20000-round(time*20000))<1e-7:
            epoch=round(time*20000)
            amps=H['continuous']*min(1,(1+epoch)/12)
            if policy=='taper':
                amps=min(amps,load/K+4+3*v)
        effort=K*amps
        accel=0 if stopped else (load-effort)/J
        # Split integration at every update and zero-speed crossing.
        boundary=(int(time*20000+1e-7)+1)/20000
        h=min(dt,boundary-time)
        if stopped:h=min(h,delay-held)
        if accel<0:h=min(h,-v/accel)
        check(h>0,'integration')
        loss_c=count*1.5*H['R']*winding*amps*amps
        loss_b=2+count*(1.5*(H['fet']+H['shunt'])*amps**2+.05*amps)
        p=.9*count*effort*v-loss_c-loss_b
        slope=.9*count*effort*accel
        k=2*banks/(6*cap) if on else 0.
        def link_after(x):
            # Exact solution of dE/dt = p + slope*t - k*E over a fixed state.
            if k==0:return e+x*(p+.5*slope*x)
            a=-expm1(-k*x)/k
            return e+(p-k*e)*a+slope*(x-a)/k
        # Split at a local extremum before locating a threshold crossing.
        def crossing(f,h):
            lo=0.
            for _ in range(44):
                mid=(lo+h)*.5
                if f(mid):h=mid
                else:lo=mid
            return h
        d0=p-k*e
        d1=p+slope*h-k*link_after(h)
        rising=d0>0 if abs(d0)>1e-8 else slope>0
        if abs(d0)>1e-8 and abs(d1)>1e-8 and (d0>0)!=(d1>0):
            h=crossing(lambda x:(p+slope*x>k*link_after(x))!=rising,h)
        target=(54 if not on and banks else 58) if rising else (52 if on else 24)
        threshold=.5*cap*target**2
        crossed=link_after(h)>=threshold if rising else link_after(h)<=threshold
        if crossed:
            h=crossing(lambda x:link_after(x)>=threshold if rising else link_after(x)<=threshold,h)
        old=e
        e=threshold if crossed else link_after(h)
        step=h*(v+.5*h*accel)
        v=max(0.,v+accel*h)
        if v<1e-9:v=0.
        travel+=step
        if stopped:held+=h
        check(time+h>time,(time,h,V,p,slope))
        time+=h
        work=count*effort*step
        gear+=work*.1
        copper+=loss_c*h
        board+=loss_b*h
        if on:heat+=old+p*h+.5*slope*h*h-e
        V=sqrt(2*e/cap)
        peak=max(peak,V)
        low=min(low,V)
        if crossed:
            if target in (24,58):
                result='low_link' if target==24 else 'high_link'
                break
            on=target==54
    residual=count*(.5*J*(H['speed']**2-v*v)+load*travel)-(e-e0+heat+copper+board+gear)
    check(abs(residual)<1e-7,'energy conservation')
    remaining=0. if result=='rest_and_wait' else max(0.,delay-held)
    fallback=descent(v,load,remaining,18,18,40,J)
    check(fallback['status'] in ('bounded_model','work_exceeded'),'fallback dynamics')
    return dict(count=count,load_Nm=load,R_factor=winding,policy=policy,delay_ms=delay*1000,
                banks=banks,result=result,elapsed_ms=1000*time,speed_at_exit=v,
                travel_rad=travel,held_ms=1000*held,min_V=low,max_V=peak,final_V=V,
                dump_J=heat,copper_J=copper,board_J=board,gear_J=gear,
                fallback=fallback['status'],extra_deg=fallback['travel_deg'],brake_J_each=fallback['work_J'])

def run():
    writer=None
    for args in product((1,2),(3,9),(1,1.4),('fixed','taper'),(.005,.020,.050),(0,1)):
        coarse=simulate(*args,dt=10e-6)
        fine=simulate(*args,dt=5e-6)
        check(fine['result']==coarse['result'],('outcome changed',coarse,fine))
        fine['diff_V']=max(abs(fine[k]-coarse[k]) for k in ('min_V','max_V'))
        fine['diff_rad']=abs(fine['travel_rad']-coarse['travel_rad'])
        check(fine['diff_V']<1e-5 and fine['diff_rad']<1e-7 and
              abs(fine['elapsed_ms']-coarse['elapsed_ms'])<1e-5,'event convergence')
        if writer is None:
            writer=csv.DictWriter(sys.stdout,fieldnames=list(fine),lineterminator='\n')
            writer.writeheader()
        writer.writerow(fine)
if __name__=='__main__':run()
