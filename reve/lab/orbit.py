"""Verify selected within-cycle cases by chronological integration in phase units."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from math import isfinite
import subprocess as sp

from . import motor_screen as ms
from .compile import build
from .records import compare, check, EVIDENCE, receipt, csv_text

ENGINE='reve/lab/chronological.cpp'
INPUTS=[__file__,ENGINE,'reve/lab/compile.py',ms.__file__,EVIDENCE/'motor-screen.json',
        EVIDENCE/'match-motion.csv',EVIDENCE/'match-options.csv',EVIDENCE/'match-pulse.csv',
        EVIDENCE/'match-sign.csv']
GRID=((243,303,12),(987,1299,30))
# The last case deliberately lies within hundredths of an amp of 72 A.
CASES=[('H','M83',8,9,'rated inputs',(15,20,60)),
       ('H','M83',10,9,'combined',(15,20,40,60,100)),
       ('H','D63',12,9,'rated inputs',(20,)),
       ('H','D50',24,9,'rated inputs',(20,)),
       ('arm','BW',1,9,'rated inputs',(20,)),
       ('arm','N34',8,9,'rated inputs',(20,)),
       ('P','D53',8,9,'rated inputs',(40,)),
       ('H','M83',10,10,'combined',(15,)),
       ('H','M83',11,12,'combined',(15,)),
       ('H','M83',10,12,'combined',(15,20))]


def inputs(s,hz,mode,angles,steps):
    # Translate maker and benchmark values directly for the other solver.
    d=ms.catalog.data()[s.motor]
    load=ms.PROFILE[s.job]
    amp={'hold':load['continuous'],'move':load['continuous'],'zero':0,
         'fine':ms.REQUESTS[s.job],'burst':load['peak']}[mode]
    stressed=s.condition=='combined'
    ratio=s.gear
    K=d['Nm_A']*(.9 if stressed else 1)
    eta=1 if ratio==1 else load['eff']-(.1 if stressed else 0)
    motor_speed=0 if mode=='hold' else load['speed']*ratio
    target=load['kt']*amp*load['gear']*load['eff']/(eta*ratio*K)
    return [s.cells*4.2,hz*1000,d['R_mohm']*.001*(1.30 if stressed else 1)+.005,
            d['L_uH']*1e-6*(.55 if stressed else 1),K,motor_speed,target,int(d['pairs']),
            angles,steps]


def solve(entry):
    program,(s,khz,mode)=entry
    args=[inputs(s,khz,mode,n,k) for _,n,k in GRID]
    request=''.join(' '.join(map(str,row))+'\n' for row in args)
    raw=sp.check_output([program],input=request,text=True,timeout=240)
    p=ms.point(s,khz,mode)
    out=dict(job=s.job,motor=s.motor,gear=s.gear,cells=s.cells,condition=s.condition,
             kHz=khz,mode=mode)
    for grid,aux,text,params in zip(GRID,['rough','fine'],raw.splitlines(),args,strict=True):
        mean,rms,peak,pair,power,resid,i2=map(float,text.split())
        a=ms.waves.evaluate(p,n=grid[0],order=6)
        paired=a['iq_A']+.001*a['pair_error_mA']
        check(all(isfinite(x) for x in [mean,rms,peak,pair,power,resid,i2]), 'solver divergence')
        check(resid<1e-8 and peak>=0 and rms>=0 and i2>=0, 'current continuity')
        if aux=='rough':
            quick=(mean,peak,rms,pair,a['iq_A'],a['phase_A'])
            continue
        out.update(mean_A=mean,ripple_A=rms,sampled_A=pair,peak_A=peak,
                 ideal_W=power,phase_sum_A=resid,power_balance_mW=1000*(power-
                 params[2]*i2-params[4]*params[5]*mean),
                 fft_A=a['iq_A'],fft_peak_A=a['phase_A'],fft_upper_A=a['phase_upper_A'],
                 mean_delta_mA=1000*(mean-a['iq_A']),ripple_delta_mA=1000*(rms-a['iqripple_A']),
                 pair_delta_mA=1000*(pair-paired),power_delta_mW=1000*(power-a['ideal_hub_W']),
                 peak_delta_A=peak-a['phase_A'],
                 step_mean_mA=1000*(mean-quick[0]),step_peak_A=peak-quick[1],
                 step_ripple_mA=1000*(rms-quick[2]),step_pair_mA=1000*(pair-quick[3]),
                 fft_grid_mA=1000*(a['iq_A']-quick[4]),
                 fft_grid_peak_A=a['phase_A']-quick[5])
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'worker budget')
    program,meta=build('orbit',[ENGINE])
    cases=[]
    for j,m,g,c,t,rates in CASES:
        case=ms.Spec(j,m,g,c,t)
        for rate in rates:
            for mode in (('burst','hold','move','zero','fine') if c==9 else ('burst',)):
                cases.append((program,(case,rate,mode)))
    out=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i,row in enumerate(pool.map(solve,cases),1):
            if i%5==0:
                print(i,'of',len(cases),flush=True)
            out.append(row)
    largest={k:max(abs(r[k]) for r in out) for k in list(out[0])[11:]}
    print('maxima',largest)
    limits={'peak_delta_A':.05,'mean_delta_mA':.05,'ripple_delta_mA':.05,
            'pair_delta_mA':.05,'power_balance_mW':.1,'power_delta_mW':.1}
    check(all(largest[k] <= v for k,v in limits.items()),'reconsider numerical match')
    path=EVIDENCE/'orbits.csv'
    compare(path,csv_text(ms.tidy(out)),record)
    receipt('orbit',INPUTS,dict(solver=meta,cases=len(out),meshes=GRID,maxima=largest,
                                repeatability=limits),record,[path])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    args=ap.parse_args()
    run(args.record,args.workers)
