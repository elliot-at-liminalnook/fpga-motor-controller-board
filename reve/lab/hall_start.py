"""Faults that still give neat and repeatable commutation curves."""
from dataclasses import replace
import argparse
import numpy as np
from . import hall_reader as hr,polarity as sign,coast_compare as cc
from .hall_reader import check,identify,b,cohort,RAD
from .records import receipt,EVIDENCE
from ..controller import consistency

INPUTS=[*hr.INPUTS,hr.__file__,__file__,sign.__file__,consistency.__file__,EVIDENCE/'polarity.json']
CASES=('nominal','missing','cut','phase','inverted','wrong','creep','polarity','both','bypass',
       'changed','shared_shift','mirrored')
FIELDS='gain_Nm_A pairs encoder order map_repeat_deg verify_deg min_sector_deg max_sector_deg'.split()
PROBES='steps p95_deg peak_deg rms_deg fundamental worst above wrong weak'.split()


def guarded(voltages,loaded):
    for j,w in enumerate(voltages):
        consistency.voltage(w,sign.FRAME,sign.SERIAL+j)
    check(len(voltages)==2,'voltage witnesses')
    return loaded


def examine(rotor,lot,i,case):
    trial={'both':'polarity','bypass':'polarity','changed':'nominal',
        'shared_shift':'nominal','mirrored':'nominal'}.get(case,case)
    d=rotor.drive
    if trial=='polarity':d=replace(d,scale=-d.scale)
    kind={'both':'shared','changed':'changed_path'}.get(case,case)
    tests=[sign.fixture(d,i,j,kind,lot) for j in range(2)]
    raw=[hr.acquire(rotor,lot,i,j,speed,trial) for j,speed in enumerate(hr.p.SCHEDULE)]
    if case=='mirrored':raw=[(replace(t,sign=-t.sign),w) for t,w in raw]
    fit=hr.sectors.assess(raw[:4],raw[4:],rotor.drive.case)
    return tests,fit


def predict(rotor,lot,i):
    return guarded(*examine(rotor,lot,i,'nominal'))


def measure(index,test,lot='challenge'):
    r=hr.fixture(lot,index)
    tag=dict(index=index,case=test)
    try:witness,fit=examine(r,lot,index,test)
    except identify.Refusal as err:
        return [dict(**tag,fit=0,fixture=0,reason=str(err),direction=direction,
                    **dict.fromkeys(FIELDS+PROBES,'')) for direction in (-1,1)]
    try:guarded(witness,fit)
    except identify.Refusal as err:reason=str(err)
    else:reason=''
    if test=='shared_shift':
        # A later connector change permutes the signals. The six-code
        # alphabet remains valid, as do all transitions around it.
        r=replace(r,code=tuple(r.code[2:]+r.code[:2]))
    checks=dict(gain_Nm_A=fit.trained.K,pairs=fit.trained.pairs,encoder=fit.trained.encoder_sign,
                order=fit.trained.phase_sign,map_repeat_deg=fit.repeat/RAD,verify_deg=fit.error/RAD,
                min_sector_deg=fit.smallest/RAD,max_sector_deg=fit.largest/RAD)
    check(list(checks)==FIELDS,'commissioning readback')
    return [dict(**tag,fit=1,fixture=int(not reason),reason=reason,direction=k,**checks,
                 **hr.grid(r,fit,k)) for k in (-1,1)]


def inspect(indices,conditions,lot):
    values=[]
    for i in indices:
        for v in conditions:values.extend(measure(i,v,lot))
    overview=[]
    for tag,group in cc.group(values,['case']):
        w=[x for x in group if x['fit']]
        both=[x for x in w if x['fixture']]
        def extreme(field,method=max):return method((x[field] for x in w),default='')
        overview.append(dict(**tag,devices=len(group)//2,map=len(w)//2,voltage=len(both)//2,
             initial_deg=extreme('peak_deg'),edge_deg=extreme('verify_deg'),
             weak=sum(x['weak'] for x in w),initial_worst=extreme('worst',min),
             reversed=sum(x['wrong'] for x in w),passed_wrong=sum(x['wrong'] for x in both)))
    return values,overview


def run(record=False):
    raw,stats=inspect(range(8150,8166),CASES,'challenge')
    for s in stats:print(s,flush=True)
    output=cc.write('hall_start',[('angles',raw,True),('summary',stats,False)],record)
    receipt('hall_start',INPUTS,dict(devices=16,positions=8192,probes=len(raw),
            trials=sum(x['steps'] or 0 for x in raw)),record,output)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
