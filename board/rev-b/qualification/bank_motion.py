"""Apply the two-axis H stopping-energy screen to the wired brake thresholds.

A falling power request drives the board from an initially charged link. The
battery accepts no current and the two winding sources split the power.
No ARM/FPGA commands or measured motors are involved.
"""
import csv
from dataclasses import replace,asdict
import math
from pathlib import Path
import sys

import numpy as np

from bank_ripple import observe
from bank_cycle import Scenario,N,M,CAPS,interval,initial,OUT,model
from inventory import BOARD,digest,write,table,ROOT

# Keep the two controller models local. Both trees define feedback.py.
sys.path.insert(0,str(ROOT/'revb'))
try:
    from shared_dump import pulse
    from cases import H,kt
finally:
    sys.path.pop(0)


def source(voltage,slope,power):
    """Positive root of (V + R I) I = P, stable for nearly zero R."""
    if voltage<=0. or slope<=0. or power<0.:
        raise ValueError('Check regeneration or voltage range')
    return 2.*power/(voltage+math.sqrt(voltage*voltage+4.*slope*power))


def envelope(amps,load,loss):
    peak,width=pulse(load,loss,amps)
    joint=kt(H)*amps
    accel=(joint-load)/H['inertia']
    stop=H['speed']/accel
    # Check by integrating joint torque over angular travel, including the
    # driving load. Recompute the loss in physical units per axis.
    theta=width*(H['speed']-.5*accel*width)
    generated=2*joint*theta
    if loss:
        generated*=.9
        generated-=width*(2.+3.*(H['R']+H['shunt']+H['fet'])*amps**2+.1*amps)
    if abs(generated-.5*peak*width)>1.e-8:
        raise ValueError('Stop work mismatch')
    return peak,width,generated,stop


def motion(s,amps=30.,load=9.,loss=False,h=.07,dt=.1,failed=0,*,demand=None,limit_ms=None):
    peak,width,target,stop=envelope(amps,load,loss) if demand is None else demand
    net,steps=interval(s,h,dt)
    comparator=round(s.comparator_us/dt)
    transport=round(s.gate_us/dt)
    if (min(transport,comparator)<1 or abs(transport*dt-s.gate_us)>1.e-9 or
        abs(comparator*dt-s.comparator_us)>1.e-9 or failed not in (0,1,2)):
        raise ValueError('Invalid tick or missing brake')
    sdt=dt*1.e-6
    block=round(1000./dt)
    n=math.ceil(width/(block*sdt))+1
    if limit_ms is not None and n>limit_ms:
        n=limit_ms
        span=min(width,n*block*sdt)
        target=peak*span*(1.-span/(2.*width))
    slope=[float(z['supply'][-2]) for z in net]
    read=[z['supply'].copy() for z in net]
    for r in read:
        r[-2]=0.
    x=initial(s)
    before=x.copy()
    cap,r=s.caps()
    per=np.zeros((n,N))
    drive=np.zeros(n*block+transport,dtype=np.int8)
    totals=np.zeros(2)
    losses=energy=plate=0.
    source_peak=branch=top=0.
    peak_i=np.zeros(2)
    counts=np.zeros(2,dtype=int)
    cmd=failed
    first_trip=None
    logic=timer_a=timer_b=0
    basis=0
    rows=[]
    for ms in range(n):
        zs=np.empty((block,M))
        start=ms*block
        powers=peak*np.maximum(0.,1.-(start+np.arange(block)+.5)*sdt/width)
        for j in range(block):
            t=start+j
            switches=int(drive[t])
            if switches!=basis:
                if (switches&1) and not (basis&1):
                    counts[0]+=1
                if (switches&2) and not (basis&2):
                    counts[1]+=1
                basis=switches
            step,sense,A=steps[4*switches+logic]
            x[-2]=source(float(read[switches]@x),slope[switches],float(powers[j]))
            zs[j]=x
            a,b=sense@x
            timer_a=timer_a+1 if (a>=0)!=bool(logic&1) else 0
            timer_b=timer_b+1 if (b>=0)!=bool(logic&2) else 0
            # A missing branch leaves the comparator active but inhibits
            # its switch. The missing load draws no current.
            drive[t+transport]=logic&~cmd
            if timer_a>=comparator:
                timer_a=0
                logic^=1
            if timer_b>=comparator:
                timer_b=0
                logic^=2
            x=step@x
        bank,uv,q=observe(net,zs,drive[start:start+block])
        if abs(q[:,1]*zs[:,-2]-powers).max()>1.e-6:
            raise ValueError('Source power does not match braking demand')
        energy+=float(powers.sum())*sdt
        losses+=float(q[:,3].sum())*sdt
        plate+=float(q[:,2].sum())*sdt
        peak_i=np.maximum(peak_i,zs[:,N:N+2].max(axis=0))
        peak_power=s.load*(zs[:,N:N+2]**2).max(axis=0)
        totals+=s.load*(zs[:,N:N+2]**2).sum(axis=0)*sdt
        source_peak=max(source_peak,float(zs[:,-2].max()))
        branch=max(branch,float(q[:,0].max()))
        if first_trip is None and branch>=58.05:
            first_trip=(start+int(np.argmax(q[:,0]>=58.05)))*sdt
        top=max(top,float(uv.max()))
        per[ms]=np.mean(bank**2,axis=0)
        rows.append(dict(ms=ms,V=float(q[:,0].max()),regen_A=float(zs[:,-2].max()),
                         D1_peak_W=float(peak_power[0]),D2_peak_W=float(peak_power[1]),
                         cap_A=float(np.sqrt(per[ms].max()))))
    stored=.5e-6*(cap@(x[:N]**2-before[:N]**2)+s.loop_uH*(x[N:N+2]@x[N:N+2]))
    residual=energy-losses-stored
    if abs(energy-target)>1.e-6 or abs(residual)>energy*.001:
        raise ValueError(f'Integrated work mismatch {energy} {target} {residual}')
    period=np.sqrt(per.mean(axis=0))
    maximum=np.sqrt(per.max(axis=0))
    partrows=[dict(ref=model().parts[k].ref,port=k,rms_A=float(period[i]),peak_bin_rms_A=float(maximum[i]),
                   cap_uF=float(cap[i]),esr_mOhm=float(r[i]*1.e3),estimate_J=float(per[:,i].sum()*r[i]*.001))
              for i,k in enumerate(CAPS)]
    summary=dict(peak_W=peak,positive_ms=width*1000.,stop_ms=stop*1000.,regen_A=source_peak,energy_J=energy,
                 branch_V=branch,cap_V=top,cap_rms_A=float(period.max()),cap_bin_rms_A=float(maximum.max()),
                 D1_peak_A=float(peak_i[0]),D2_peak_A=float(peak_i[1]),D1_J=float(totals[0]),D2_J=float(totals[1]),
                 first58_ms=None if first_trip is None else first_trip*1000.,D1_events=int(counts[0]),D2_events=int(counts[1]),rail_J=plate,stored_J=float(stored),
                 check_J=float(residual),end_V=float(x[:N].mean()),interval_ms=n)
    return summary,partrows,rows


def trials():
    regular=Scenario()
    lower=replace(regular,label='mixed_esr',cap_uF=80.,corner='D1.CL')
    cheaper=replace(regular,label='higher_R',load=3.)
    for a in [30.,60.]:
        for losses in (True,False):
            yield regular,a,losses,0,.1
        for s in (lower,cheaper,replace(cheaper,label='higher_R_high',load=3.3)):
            yield s,a,False,0,.1
    for s in (regular,replace(cheaper,label='higher_R_high',load=3.3)):
        for failed in (1,2):
            yield s,60.,False,failed,.1
    yield regular,60.,False,0,.05


def converged(coarse,fine):
    # The last comparator event can move across the end of braking. Allow
    # under one half percent of returned work, including the stored term.
    limits=dict(branch_V=.010,cap_rms_A=.010,cap_bin_rms_A=.010,
                D1_J=.005*coarse['energy_J'],D2_J=.005*coarse['energy_J'])
    error={k:abs(coarse[k]-fine[k]) for k in limits}
    if any(not (error[k]<=v) for k,v in limits.items()):
        raise ValueError(f'Resolve changing stop {error}')
    return error


def run(folder):
    rev=digest(BOARD)
    cases=[]
    parts=[]
    settings={}
    for s,a,loss,failed,dt in trials():
        settings[s.label]=asdict(s)
        result,devices,traces=motion(s,a,9.,loss,dt=dt,failed=failed)
        common=dict(id=len(cases)+1,layout=s.label,load_ohm=s.load,phase_A=a,driving_Nm=9.,
                    losses=loss,missing=failed,dt_us=dt)
        print(s.label,a,'loss',loss,'open',failed,dt,'A peak, V, rms, bin, J',
              np.round([result[k] for k in ['regen_A','branch_V','cap_rms_A','cap_bin_rms_A','energy_J','check_J']],5),flush=True)
        cases.append(dict(**common,**result))
        parts.extend(dict(**common,**r) for r in devices)
        if (s.label,a,loss,failed,dt)==('base',60.,False,0,.1):
            table(folder/'bank-moving-trace.csv',traces)
    check,=[v for v in cases if v['layout']=='base' and v['phase_A']==60. and not v['losses']
            and not v['missing'] and v['dt_us']==.1]
    errors=converged(check,cases[-1])
    print('Time resolution',errors)
    files={'bank-moving.csv':cases,'bank-moving-parts.csv':parts}
    for k,v in files.items():
        table(folder/k,v)
    src=[ROOT/'revb'/k for k in ('shared_dump.py','cases.py','profiles.json')]+[
        Path(__file__).with_name(k+'.py') for k in ('bank_motion','bank_ripple','bank_cycle','bank_ports')]
    if digest(BOARD)!=rev:
        raise ValueError('Board changed mid-run')
    write(folder/'bank-moving.json',dict(board_sha256=rev,assumptions=settings,cases=len(cases),
         refinement=errors,inputs={k.name:digest(k) for k in src},
         files={k:digest(folder/k) for k in [*files,'bank-moving-trace.csv']}))


if __name__=='__main__':
    run(OUT/'live')
