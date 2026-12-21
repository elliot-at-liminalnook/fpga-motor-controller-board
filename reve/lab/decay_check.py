"""Re-test selected electrical estimators on fresh electronics and fault cases."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse
import gzip
import json

import numpy as np

from . import decay_search as ds,learn as lab,pulse
from .records import EVIDENCE,check,compare,csv_text,receipt
from ..controller import identify

LOT='challenge'
DEVICES=range(1900,1918)
FAULTS=range(1930,1938)
MODELS=[('M83','S'),('D50','S'),('MJ','G'),('MAD','G'),('GBM','I')]
PHYSICAL=('plain','hot','weak','short','asymmetric','axis','delay','capacitance',
          'unrepeatable','saturating','loaded','moved')
CHANNEL=('drop','phase_map','differential','gain','bus_error','stale','unplugged')
WITNESS=EVIDENCE/'decay-search.json'
INPUTS=[*ds.INPUTS,ds.__file__,__file__,WITNESS,'docs/rev-e/DECAY-HOLDOUT.md']
MEASURES=['peak_A','reaction_Nm','heat_J','shaft_J','balance_J','stop','source_J','rad',
          'last_A','max_peak_fraction']
METHODS=ds.MODES


def corrupt(data,kind):
    c=data.capture
    if c is None:return data
    bad=c
    if kind=='phase_map':bad=replace(c,amp=c.amp[..., [0,2,1]])
    elif kind=='drop':bad=replace(c,complete=False)
    elif kind=='differential':bad=replace(c,amp=c.amp*np.array([1.,.92,1.]))
    elif kind=='gain':bad=replace(c,amp=c.amp*.91)
    elif kind=='bus_error':bad=replace(c,bus=c.bus*.92)
    elif kind=='stale':bad=replace(c,falling_s=c.falling_s[:,::-1])
    elif kind=='unplugged':bad=replace(c,falling_s=None)
    else:raise ValueError('fault')
    return replace(data,capture=bad)


def metadata(key,stage,low,index,adverse,w,base,record,h):
    m={k:record.stats.get(k,'') for k in MEASURES}
    ran=m['peak_A']!=''
    energy=m['source_J'] if ran and not m['stop'] else ''
    for k in ['heat_J','balance_J','source_J','shaft_J']:
        if m['stop']:m[k]=''
    return dict(index=index,motor=key,switch=stage,supply='low' if low else 'normal',
          condition=adverse,preflight=int(not ran),seconds=w.duration if w else '',
          used=w.repeats if w else 0,longest_us=w.lengths[-1]*1.e6 if w else '',
          shaft_excess=int(bool(ran and m['rad']>h.approved.travel_rad)),
          torque_excess=int(bool(ran and m['reaction_Nm']>h.approved.reaction_Nm)),
          winding_excess=int(bool(energy!='' and energy>w.energy)),
          peak_over=int(bool(ran and m['peak_A']>h.approved.current_ceiling)),
          R_u=base.ohm[0],R_v=base.ohm[1],R_w=base.ohm[2],L_u=base.u_H,L_q=base.q_H,
          charge_F=base.cap,gate_s=base.gap,**m)


def attempt(fn,key,stage,low,index,adverse,mesh=1):
    h,base=lab.draw(key,stage,LOT,index,low,adverse,mesh)
    why=''
    w=None
    try:
        w=ds.allowed(h,32)
        record=lab.bench(fn,key,h,base,w,LOT,index,adverse)
    except identify.Refusal as exc:
        record=lab.Evidence(None,None,None,{})
        why=str(exc)
    results=[]
    extra=CHANNEL if index in FAULTS and adverse=='plain' else ()
    for event in (adverse,*extra):
        specimen=corrupt(record,event) if event!=adverse else record
        entry=metadata(key,stage,low,index,event,w,base,specimen,h)
        for method in METHODS:
            use=specimen
            if use.capture and method in ('difference','single','gap'):
                # This variant has no independent phase timing instrument.
                use=replace(use,capture=replace(use.capture,falling_s=None))
            result=lab.verdict(use,h,base,method,8)
            if why:result['reason']=why
            if result['estimated']:
                # Compare the largest *predicted* inductance to actual
                # largest incremental inductance at a q-axis working point.
                # Report the q-axis reduction separately since eigenvalues
                # can exchange order on a salient rotor.
                change=(1.-base.remaining)*(1.-(1.+(base.limit/base.knee_A)**2)**-1.5)
                err_axis=max(0.,(1.-result['error_L'])/(1.-change)-1.)
                result.update(q_drop=change,extrapolation_lower=err_axis)
            else:
                result.update(q_drop='',extrapolation_lower='')
            results.append(dict(**entry,**result))
    return results


def batch(pair):
    fn,index=pair
    if index in DEVICES:
        cases=product(lab.PROFILES,lab.STAGES,(True,False))
        return [r for key,stage,low in cases for r in attempt(fn,key,stage,low,index,'plain')]
    return [r for key,stage in MODELS for event in PHYSICAL
            for r in attempt(fn,key,stage,True,index,event)]


def verification(fn):
    # Refine a few nominal, difficult and failed cases with the same device,
    # analog capture schedule and converter draws. ADC noise is sampled again
    # at identical random variates. Non-smooth thresholding may change a word.
    rows=[]
    for key,stage in MODELS:
        for condition in ('plain','weak','saturating','capacitance'):
            def timed(mesh):
                return next(r for r in attempt(fn,key,stage,True,1930,condition,mesh)
                            if r['method']=='timed')
            first=timed(1)
            other=timed(4)
            def delta(name):
                return abs(first[name]-other[name]) if first[name]!='' and other[name]!='' else ''
            rows.append(dict(motor=key,switch=stage,condition=condition,peak_delta_A=delta('peak_A'),
                    energy_change_J=delta('source_J'),delta_error_R=delta('error_R'),
                    delta_error_L=delta('error_L'),accept_1=first['accepted'],
                    accept_4=other['accepted'],correct_1=first['credible'],correct_4=other['credible']))
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    s=json.loads(WITNESS.read_text())['results']['selected']
    check(all(s[name]['method']=='timed' and s[name]['repeats']==32 and s[name]['block']==8
              for name in ['normal','low']),'selection changed')
    lib,meta=pulse.library()
    fn=pulse.connect(lib)
    normal=[]
    adverse=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for block in pool.map(batch,product([fn],[*DEVICES,*FAULTS])):
            index=block[0]['index']
            (normal if index in DEVICES else adverse).extend(block)
            print(index,len(normal),len(adverse),flush=True)
    summary=ds.summarize(normal,['supply','method'])
    fault=ds.summarize(adverse,['condition','method'])
    files=[]
    refinements=verification(fn)
    check(len(normal)==7128 and len(adverse)==4560 and len(refinements)==20,'challenge counts')
    for suffix,part in [('check',summary),('fault',fault),('refine',refinements),
                    ('motors',ds.summarize(normal,['supply','method','motor'])),
                    ('stages',ds.summarize(normal,['supply','method','switch'])),
                    ('check-trials',normal),('fault-trials',adverse)]:
        zipped=suffix.endswith('trials')
        path=EVIDENCE/('decay-'+suffix+'.csv'+('.gz' if zipped else ''))
        data=csv_text(part)
        compare(path,gzip.compress(data.encode(),mtime=0,compresslevel=6) if zipped else data,record)
        files.append(path)
    print([r for r in summary if r['method']=='timed'])
    receipt('decay-check',INPUTS,dict(devices=list(DEVICES),faults=list(FAULTS),build=meta,
              lot=LOT,nominal=summary,challenge=ds.summarize(adverse,['method'])),record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--workers',type=int,default=1)
    run(**vars(p.parse_args()))
