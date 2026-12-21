"""Faults in the setup instrument that can hide from its own data checks."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
import argparse

import numpy as np

from . import voltage as v,voltage_check as vc
from ..controller import identify,station
from .cohort import rng
from .records import EVIDENCE,check,compare,csv_text,receipt

DEVICES=range(1640,1664)
LOT='challenge'
TEMP=25


@dataclass(frozen=True)
class Case:
    name:str
    ramp:v.Errors=v.Errors()
    bank:v.Bank=v.Bank()
    lie:float=0.
    ratio:float | None=None
    variation:float=.00002
    wrong:bool=False
    after:tuple=(0.,0.,0.)
    zero:tuple=(0.,0.,0.)
    invert:bool=False


CASES=(
    Case('control'),
    Case('divider 5%',bank=v.Bank(tolerance=.05)),
    Case('divider tenth ohms',bank=v.Bank(scale=.1)),
    Case('divider tenth resistance 0.5 ohm',bank=v.Bank(scale=.1,rail_ohm=.5)),
    Case('divider tenfold ohms',bank=v.Bank(scale=10.,leakage_nA=2.)),
    Case('divider 0.2% high path',bank=v.Bank(fraction=.002)),
    Case('divider 0.5% high path',bank=v.Bank(fraction=.005)),
    Case('buffer ripple 0.3',bank=v.Bank(common=.3)),
    Case('divider pair reversed',invert=True),
    Case('C slope 1%',ramp=v.Errors(voltage=.01)),
    Case('C slope 5%',ramp=v.Errors(voltage=.05)),
    Case('C quadratic 0.25%',ramp=v.Errors(curve=.01)),
    Case('C quadratic 1%',ramp=v.Errors(curve=.04)),
    Case('period shift 1%',ramp=v.Errors(drift=.01)),
    Case('noises 0.1',ramp=v.Errors(scatter=.1)),
    Case('noises 2.2',ramp=v.Errors(scatter=2.2)),
    Case('path ripple 0.1',ramp=v.Errors(distinct=.1)),
    Case('path ripple 0.5',ramp=v.Errors(distinct=.5)),
    Case('path offset 10',ramp=v.Errors(offset=10.)),
    Case('waveform ripple 0.5',ramp=v.Errors(kink=.5)),
    Case('1200 Hz 1',ramp=v.Errors(spur=1.)),
    Case('1200 Hz 5',ramp=v.Errors(spur=5.)),
    Case('lag 0.1%',ramp=v.Errors(memory=.001)),
    Case('lag 1%',ramp=v.Errors(memory=.01)),
    Case('reference +1%',ratio=.01),
    Case('reference +8%',ratio=.08),
    Case('tracking 0.1%',variation=.001),
    Case('tracking 1%',variation=.01),
    Case('phase reversal',wrong=True),
    Case('quiet 50 mA',lie=.05),
    Case('post single +0.1%',after=(.001,0.,0.)),
    Case('post uniform +0.1%',after=(.001,)*3),
    Case('post single 0.6 codes',zero=(.6,0.,0.)),
    Case('post opposed 0.1%',after=(.001,-.001,0.)),
)


def unit(index):
    """Create one clean measurement set, then vary parameters one at a time."""
    s=vc.s
    family=vc.sh.FAMILIES[(index-DEVICES.start)%3]
    d=vc.sh.source('H',family,index,LOT)
    method=vc.RECIPE
    sweeps,taps,diag={},{},{}
    rows=[]
    for item in CASES:
        flags=dict(index=index,family=family,condition=item.name,accepted=0,why='',
                   max_ratio='',highest_miss_A='',levels_failed='',mean_gate='',band_gate='',
                   top_mean_mA='',top_band_mA='',sweep_gap='',divider_rms='')
        e=item.ramp if item.ramp.voltage else replace(item.ramp,voltage=vc.environment(index).voltage)
        if e not in sweeps:
            sweeps[e]=v.recording(d,LOT,index,TEMP,e,method.cycles)
        key=(item.bank,e.offset,e.distinct,e.scatter)
        if key not in taps:
            taps[key]=v.taps(d,LOT,index,TEMP,item.bank,e)
        a=taps[key]
        if item.invert:
            a=a.copy()
            a[[0,9]]=a[[9,0]]
        try:
            maps,error=station.shape(sweeps[e],a,method.algorithm,method.sigma)
            flags.update(sweep_gap=max(m.disagreement for m in maps),divider_rms=error)
            amp=s.amp(d,LOT,index,TEMP,method.amplitudes,misread=item.wrong,
                      err=item.ratio,variation=item.variation)
            fit=station.scale(maps,amp,d.code,error)
            off=v.quiet(d,TEMP,rng(LOT,index,'calibration',20000+TEMP),lie=item.lie)
            table=fit.table(off)
        except identify.Refusal as exc:
            flags['why']=str(exc)
            rows.append(flags)
            continue
        # The independent checker uses a held transfer and imposed currents.
        # Calibration never sees this second realization or its error tables.
        effect=(item.after,item.zero)
        if effect not in diag:
            test=replace(d,gain=d.gain+np.array(item.after),offset=d.offset+np.array(item.zero))
            diag[effect]=v.diagnostic(test,TEMP,'H')
        levels=diag[effect][0]
        ratios,maximum,band=v.evaluate(diag[effect],table,d.code,'H')
        flags.update(accepted=1,max_ratio=max(ratios),
            highest_miss_A=max(levels[ratios>1.]) if max(ratios)>1. else '',
            levels_failed=int((ratios>1.).sum()),mean_gate=int((maximum>(.02+.005*levels)).sum()),
            band_gate=int((band>.01).sum()),top_mean_mA=1000*maximum[-1],top_band_mA=1000*band[-1])
        rows.append(flags)
    return rows


def group(rows):
    result=[]
    for case in CASES:
        b=[r for r in rows if r['condition']==case.name]
        ok=[r for r in b if r['accepted']]
        def high(k):
            return round(float(max(r[k] for r in ok)),8) if len(ok) else ''
        result.append(dict(condition=case.name,attempts=len(b),refused=len(b)-len(ok),
                          pass_devices=sum(r['levels_failed']==0 for r in ok),
                          escapes=sum(r['levels_failed']>0 for r in ok),
                          missed_levels=sum(r['levels_failed'] for r in ok),
                          mean_miss=sum(r['mean_gate'] for r in ok),
                          band_miss=sum(r['band_gate'] for r in ok),
                          worst_ratio=high('max_ratio'),worst_peak_60_mA=high('top_mean_mA'),
                          worst_band_60_mA=high('top_band_mA'),divider_rms=high('divider_rms')))
    return result


def run(workers=1,record=False):
    check(1<=workers<=4,'workers')
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows=[r for block in pool.map(unit,DEVICES) for r in block]
    results=group(rows)
    check(len({r['condition'] for r in rows})==len(CASES) and
          all(r['attempts']==len(DEVICES) for r in results),'challenge coverage')
    paths=[]
    for label,data in [('voltage-stress',results),('voltage-stress-trials',rows)]:
        path=EVIDENCE/(label+'.csv')
        compare(path,csv_text(data),record)
        paths.append(path)
    summary=dict(devices=list(DEVICES),scenarios=len(CASES),attempts=len(rows),
                 refused=sum(1-r['accepted'] for r in rows),lot=LOT,
                 admitted_with_miss=sum(r['escapes'] for r in results))
    print(summary)
    receipt('voltage-stress',[*vc.INPUTS,__file__],summary,record,paths)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
