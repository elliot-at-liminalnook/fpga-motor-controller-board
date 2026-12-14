"""Compare each capacitor in the routed bank under sustained regenerative current.

The disconnected battery and constant motor-side return are stress cases.
The low-frequency sharing study excludes switching edges and ceramic
bypasses. Preserve the separate short-pulse evidence.
"""
from dataclasses import asdict,replace
from collections import Counter
import argparse
import math
from pathlib import Path
import numpy as np
from bank_cycle import Scenario,BRAKES,CAPS,interval,evolve,OUT,N,model
from bank_ports import CAN,FOLDER
from inventory import BOARD,digest,table,write

CURRENT=3.2  # B40910 p9, 125 °C and 100 kHz. Frequency correction unknown.


def settings():
    base=Scenario()
    return [
        (base,[10.,15.,30.,45.,60.,75.,90.,105.,115.,120.]),
        (replace(base,label='return',swap=True),[30.,90.]),
        (replace(base,label='short',loop_uH=.5),[30.,90.]),
        (replace(base,label='long',loop_uH=10.),[30.,90.]),
        (replace(base,label='min_cap',cap_uF=80.),[30.,90.]),
        (replace(base,label='mixed',cap_uF=80.,corner='D1.CL',corner_esr=.022),[30.,90.]),
        (replace(base,label='matched_low_resistance',esr=.011),[30.,90.]),
        (replace(base,label='mixed_esr',cap_uF=80.,corner='D1.CL'),[30.,90.]),
        (replace(base,label='stacked',cap_uF=80.,corner='D1.CL',loop_uH=.5,load=.81),[30.,90.]),
        (replace(base,label='high_current',load=.81),[30.,90.,120.]),
        (replace(base,label='weak_brakes',load=.99,ref1=2.516,ref2=2.516),[60.,120.]),
        (replace(base,label='close_triggers',ref1=2.516,ref2=2.484),[30.,60.,90.]),
        (replace(base,label='slow',comparator_us=4.,gate_us=.6),[30.,90.])]


def rises(mask):
    return np.flatnonzero((mask[1:]) & (~mask[:-1]))+1


def cycle(drive):
    """Use whole cycles of the most frequently operating brake, if available."""
    masks=[(drive&bit)>0 for bit in (1,2)]
    candidates=[rises(m) for m in masks]
    choices=[r[r>=len(drive)//3] for r in candidates]
    marks=max(choices,key=len)
    if len(marks)>=3:
        return slice(int(marks[0]),int(marks[-1])),len(marks)-1
    return slice(len(drive)//2,len(drive)),0


def observe(power,z,d):
    n=len(z)
    i=np.empty((n,N))
    u=np.empty((n,N))
    channels=np.empty((n,6))
    for code,p in enumerate(power):
        idx=d==code
        w=z[idx]
        if len(w)==0:
            continue
        i[idx]=w@p['cap_i'].T
        u[idx]=w@p['cap_v'].T
        channels[idx,0]=w@p['datum']
        channels[idx,1]=w@p['supply']
        channels[idx,2]=np.sum((w@p['rail'])*w,axis=1)
        channels[idx,3]=np.sum((w@p['dissip'])*w,axis=1)
        channels[idx,4:]=w@p['brake_v'].T
    if np.min(channels[:,2:4])< -1.e-7:
        raise ValueError('Negative losses')
    return i,u,channels


def evaluate(s,amps,h=.07,dt=.10,duration=6000.,trace=None):
    power,w,logic,d=evolve(s,h,dt,amps,duration)
    cap,res=s.caps()
    I,U,z=observe(power,w,d)
    j=w[:,N:N+2]
    active=(np.column_stack([d,d])&np.array([1,2]))>0
    mismatch=I.sum(axis=1)+(j*active).sum(axis=1)-amps
    scale=max(1.,amps)
    if abs(mismatch).max()>1.e-9*scale:
        raise ValueError('Bus currents do not balance')
    # Compare integrated external energy with losses and change of storage.
    e=.5*(w[:,:N]**2@cap+s.loop_uH*(j**2).sum(axis=1))*1.e-6
    energy=float(np.trapezoid(z[:,1],dx=dt)*amps*1.e-6)
    balance=energy-float(np.trapezoid(z[:,3],dx=dt))*1.e-6-float(e[-1]-e[0])
    if abs(balance)>max(1.e-5,energy*5.e-4):
        raise ValueError(f'Excess sampled energy error {balance} J at {amps} A')
    window,complete=cycle(d)
    interval_s=(window.stop-window.start)*dt*1.e-6
    y=I[window]
    rms=np.sqrt((y*y).mean(axis=0))
    ac=y.std(axis=0)
    mean=y.mean(axis=0)
    p=s.load*(j[window]**2).mean(axis=0)
    ref=lambda k:model().parts[k].ref
    common=dict(label=s.label,regen_A=amps,mesh_mm=h,dt_us=dt,span_us=duration,
                window_us=round(interval_s*1.e6,5),cycles=complete)
    summary=dict(**common,source_max_V=float(z[:,1].max()),branch_max_V=float(z[:,0].max()),
             branch_window_min_V=float(z[window,0].min()),branch_window_max_V=float(z[window,0].max()),
             max_brake_V=float(z[:,4:].max()),peak_uF_V=float(U.max()),
             peak_cap_A=float(abs(I).max()),max_rms_A=float(rms.max()),max_ac_A=float(ac.max()),
             worst=ref(CAPS[ac.argmax()]),count_above_100k=int((ac>CURRENT).sum()),
             cap_mean_W=float((rms*rms)@res),rail_mean_W=float(z[window,2].mean()),
             check_KCL_A=float(abs(mismatch).max()),check_energy_J=balance,
             source_energy_J=energy,excess58=bool(z[:,0].max()>=58.05))
    for k,bank in enumerate(BRAKES):
        # Include a rising edge coincident with the first sample once.
        edges=rises(active[:,k])
        count=int(((edges>=window.start)&(edges<window.stop)).sum())
        summary.update({bank+'_Hz':round(count/interval_s,3),
                        bank+'_duty':float(active[window,k].mean()),
                        bank+'_resistor_W':float(p[k]),
                        bank+'_peak_A':float(j[:,k].max())})
    parts=[dict(**common,ref=ref(k),key=k,mpn=CAN,cap_uF=float(cap[i]),esr_mOhm=float(res[i]*1.e3),
                max_V=float(U[:,i].max()),min_V=float(U[:,i].min()),peak_A=float(np.abs(I[:,i]).max()),
                cycle_avg_A=float(mean[i]),rms_A=float(rms[i]),ac_A=float(ac[i]),ratio_100k=float(ac[i]/CURRENT),
                estimate_W=float(rms[i]**2*res[i])) for i,k in enumerate(CAPS)]
    if trace is not None:
        export=[]
        for a in range(0,len(w),max(1,round(.5/dt))):
            export.append(dict(us=a*dt,branch_V=z[a,0],motor_V=z[a,1],cmp=int(logic[a]),drive=int(d[a]),
                  D1_A=j[a,0],D2_A=j[a,1],**{ref(k)+'_A':I[a,i] for i,k in enumerate(CAPS)}))
        table(trace,export)
    return summary,parts


def study(folder,short=False):
    sha=digest(BOARD)
    runs=[]
    devices=[]
    params={}
    for config,tests in settings():
        if short and config.label not in ('base','mixed','mixed_esr','weak_brakes'):
            continue
        params[config.label]=asdict(config)
        for load in tests:
            if short and load not in (30.,90.,120.):
                continue
            trace=(folder/f'bank-{config.label}-{load:g}A.csv'
                   if (config.label,load) in [('base',30.),('base',90.),('mixed_esr',30.)] else None)
            result,rows=evaluate(config,load,trace=trace)
            runs.append(result)
            devices+=rows
            print(config.label,load,'A Hz 1,2 / V / worst A rms / over count / kW',
                 round(result['D1_Hz']),round(result['D2_Hz']),round(result['branch_max_V'],3),result['worst'],
                 round(result['max_ac_A'],3),result['count_above_100k'],
                 round((result['D1_resistor_W']+result['D2_resistor_W'])*.001,3),flush=True)
    checks=[]
    for name in ['base','mixed_esr','weak_brakes','close_triggers','stacked']:
        for baseline in [r for r in runs if r['label']==name and r['regen_A'] in (30.,90.,120.)]:
            for tag,h,dt in [('mesh',.14,.10),('time',.07,.05)]:
                test,_=evaluate(Scenario(**params[name]),baseline['regen_A'],h,dt)
                keys=('branch_max_V','max_ac_A','D1_Hz','D2_Hz','D1_resistor_W','D2_resistor_W')
                diff={k:test[k]-baseline[k] for k in keys}
                checks.append(dict(label=name,regen_A=baseline['regen_A'],test=tag,**diff))
                print('refinement',tag,name,baseline['regen_A'],np.round(list(diff.values()),5),flush=True)
    screen(checks)
    base='trial-' if short else ''
    files={base+'bank-cycles.csv':runs,base+'bank-parts.csv':devices,base+'bank-refinement.csv':checks}
    assert len(devices)==len(runs)*N and sha==digest(BOARD)
    for k,v in files.items():
        table(folder/k,v)
    inputs=[folder/f'bank-{r}-{h:g}.json' for r in ('LINK','GND') for h in (.14,.07)]
    inputs.extend(Path(__file__).with_name(name+'.py') for name in ('bank_ripple','bank_cycle','bank_ports'))
    write(folder/(base+'bank-study.json'),dict(board_sha256=sha,conditions=params,runs=len(runs),
            devices=len(devices),maximum_A=max(r['ac_A'] for r in devices),
            inputs={k.name:digest(k) for k in inputs},files={k:digest(folder/k) for k in files},
            scope='Low-frequency estimates only. Frequency, ESR, auxiliary load and commutation remain open.'))


def screen(checks):
    limits=dict(branch_max_V=.010,max_ac_A=.010,D1_Hz=20.,D2_Hz=20.,D1_resistor_W=2.,D2_resistor_W=2.)
    if {r['test'] for r in checks}!={'mesh','time'}:
        raise ValueError('Missing refinement comparison')
    for r in checks:
        for k,v in limits.items():
            if not abs(r[k])<=v:
                raise ValueError(f'Unresolved {k} change {r}')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--trial',action='store_true')
    study(OUT/'live',p.parse_args().trial)
