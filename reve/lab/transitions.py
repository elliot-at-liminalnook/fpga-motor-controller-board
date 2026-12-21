"""Volt-seconds by charge integration and a separate mesh. No timing bypass."""
from itertools import product
from dataclasses import replace
import argparse
import subprocess as sp
import json

import numpy as np

from revd.market.refresh import parse
from . import terminal as t,wire,couple as c,coast_compare as cc
from .compile import build
from .records import check,compare,canonical,EVIDENCE,receipt
from .sources import CACHED,verify

PROGRAM='reve/lab/terminal_trial.cpp'
STOCK=EVIDENCE/'edge-stock.json'
INPUTS=[*t.INPUTS,__file__,PROGRAM,'revd/market/refresh.py','docs/rev-e/EDGE-TEST.md']
OFFER={'j3501':('C193413','TLV3501AIDBVR'),'j3601':('C5213958','TLV3601DBVR')}


def prices(record,local):
    scope=verify('capture',local=record or local)['sources']
    if record or local:
        offers={}
        for n,(code,mpn) in OFFER.items():
            item=dict(maker='Texas Instruments',mpn=mpn,code=code)
            data=parse((CACHED/(n+'.html')).read_bytes(),item)
            check(data['tiers'] and not data.get('unverified'),'invalid component')
            offers[n]=dict(**item,**data)
        compare(STOCK,canonical(offers),record)
    value=json.loads(STOCK.read_text())
    for n,(code,mpn) in OFFER.items():
        check((value[n]['mpn'],value[n]['code'],value[n]['sha256'])==
              (mpn,code,scope[n]['sha256']),'timing part')


def run(record=False,local=False):
    prices(record,local)
    program,build_info=build('termbench',[PROGRAM])
    values=sp.check_output([program],text=True).split()
    report=dict(zip(('inverse_V_unit','area_fraction','time_s','balance_J','analytic_A',
                 'transition_A','extra_crossings'),map(float,values),strict=True))
    path,compiler=t.library()
    inp,api=wire.library()
    fn=wire.connect(inp)
    lib=t.connect(path)
    guide=t.oc.guided()
    rows=[]
    for rotor,stage,task in product(c.DUTY,('G','S','I'),('positive','collision','rest')):
        i=3166
        x=c.prepare(fn,'development',i,c.Spec(motor=rotor,case=task,n=110,warm=1030))
        h=t.power(stage,'development',i)
        sensor=t.capture('development',i)
        trials=[]
        # Each solution closes its own loop. ADC codes can diverge even
        # under tiny changes of the numerical integration step.
        for ns,parts in ((12.,1),(3.,1),(1.,2),(.375,4)):
            change=replace(h,interval=ns*1.e-9,refinement=parts)
            z,w,a=t.run(lib,x,change,t.Method(),sensor,guide)
            check(not z['fault'],'mesh failed')
            trials.append((ns,parts,z,w,a))
        finest=trials[-1]
        for ns,parts,z,w,a in trials[:-1]:
            current=w['q']-finest[3]['q']
            torque=w['torque']-finest[3]['torque']
            rows.append(dict(motor=rotor,stage=stage,task=task,step_ns=ns,slices=parts,
                  peak_delta=abs(z['peak']-finest[2]['peak']),
                  first_area_ns=max(abs(a['actual'][0]-finest[4]['actual'][0]).flat)*1.e9,
                  peak_q_delta=max(abs(current)),rms_q_delta=c.p.rms(current),
                  bias_q_delta=np.mean(current),
                  torque_RMS_pct=c.p.rms(torque)*100./(x.d.m.K*x.b.amp),
                  peak_balance=z['conservation'],first_q_delta=abs(current[0]),
                  extra=int(a['multiple'].sum())))
    files=cc.write('transitions',[('mesh',rows,False)],record)
    receipt('transitions',INPUTS,dict(test=report,fixture=build_info,compiler=compiler,wire=api,
            mesh_trials=len(rows)),record,[*files,STOCK])
    print(report)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--local',action='store_true')
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
