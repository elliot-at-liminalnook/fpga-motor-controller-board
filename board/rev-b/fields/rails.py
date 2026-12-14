"""Compute converter drops from as-filled positive and negative paths.

Run in this order after fields/metal.py. The superposition separates board
loads from phase flows and lets us include their individual returns.
"""
from collections import defaultdict
import sys
from pathlib import Path
import argparse
import json

import numpy as np
from metal import Cache,FOLDER,LEGS,table
from loads import ref,links,loads,model
from sheets import Network
from ground import probes
from rail_budget import Demand,stages,hand


def label(k,n):
    return k+'.'+str(n)


def samples(rail,case):
    """Measure at a complete pad boundary without passing any probe current."""
    if rail in ('GND','LINK'):
        ports=links(rail)
    else:
        ports={}
    lookup={p:k for k,v in ports.items() for p in v}

    def add(k,n):
        if k=='branch':
            assert rail=='GND'
            return 'branch'
        p=ref(k,n)
        if p not in lookup:
            assert model().parts[k].net(n)==rail,(rail,k,n)
            key=label(k,n)
            lookup[p]=key
            ports[key]=[p]
        return lookup[p]

    if rail=='GND':
        for key,group in probes().items():
            p,=group
            assert p not in lookup
            ports[key]=group
            lookup[p]=key
        for name,stage in stages.items():
            add(stage.control,stage.ctl_pin)
            add(stage.low,2)
        for letter in 'VLFDS':
            for edge in 'LH':
                add('LIMIT.'+letter+edge+'R',2)
        add('IN.CUR',4)
        add('SENSB.REF',2)
    if rail=='LINK':
        for key in ('D1.A','D2.A','LIMIT.LL0','LIMIT.LH0','IN.V1'):
            add(key,1)
    if rail in stages:
        st=stages[rail]
        add(st.source,2)
        add(st.top,1)
        letter={'3V3':'V','5V':'F','DRV15':'D','SAFE12':'S'}[rail]
        for edge in 'LH':
            add('LIMIT.'+letter+edge+'0',1)
    if rail=='3V3':
        add('LIMIT.UP',1)
        add('IN.CUR',7)
        for leg in LEGS:
            add(leg+'.BIAS',4)
    # Comparator loads, receiver thresholds and thermistor dividers
    # use different ground contacts. Include each sensor's actual return.
    if rail in ('3V3','GND'):
        logic=rail=='3V3'
        for axis in 'AB':
            for index in '12':
                add('PERMIT'+axis+'.MON'+index,14 if logic else 7)
        for index in '34':
            add('SCAN.SR'+index,16 if logic else 8)
        for prefix in ('T.HOT','T.BAD'):
            add(prefix+('UP' if logic else 'DN'),1 if logic else 2)
        if logic:
            for tag in ('DCOK','VOK','LOK','IOK','BOK'):
                add('LIMIT.'+tag,1)
            add('T.PU',1)
            for leg in LEGS:
                add('T.P'+leg,1)
    currents=defaultdict(float)
    for (k,n),a in case.ports[rail].items():
        currents[add(k,n)]-=a
    return ports,dict(currents),lookup


def run(c,rail,h,folder,*,extra=(),observe=()):
    """Keep the primary terminal list by default.

    For a separate component study, extra single pad IDs are individual
    equipotential contacts. They draw zero additional current. Do not merge
    them or short a package's return pins together through the model.
    With observe, interpolate the existing copper potential instead.
    """
    studies=[Demand(i).all_loads() for i in (0,1)]
    a,b=[samples(rail,d) for d in studies]
    assert a[0]==b[0] and a[2]==b[2]
    for pad in sorted(set(extra)):
        if pad not in a[2]:
            key='probe.'+pad
            assert key not in a[0]
            a[0][key]=[pad]
            a[2][pad]=key
    net=Network(c.read(rail),a[0],h,verbose=True)
    mat=net.compile()
    sensors={}
    columns=list(a[0])
    if observe:
        from voltmeter import observe as read_only
        sensors=read_only(mat,observe)
        for p in sensors:
            a[2][p]='center.'+p
            columns.append(a[2][p])
        print(rail,len(sensors),'pad centers,',sum(len(i)==1 for i,w in sensors.values()),'single-contact islands')
    rows=[]
    others=loads(rail) if rail in ('GND','LINK') else {}
    for name,amps in [('study',a[1]),('high',b[1]),*others.items()]:
        res=mat.solve(amps)
        summary=res.summary()
        peak=abs(res.barrel).max() if len(res.barrel) else 0.
        print(rail,name,'loss W, max distance mV, barrel A, residual A',
              np.round([res.watts,np.ptp(list(res.port.values())),peak,res.residual],8))
        values=[res.v[nodes]@w for nodes,w in sensors.values()]
        rows.append([name,res.watts,peak,res.residual,*res.port.values(),*values])
    base=folder/'dc'/f'{h:g}'/'rails'
    table(base/(rail+'.csv'),'Case Loss_W Peak_A Residual_A '+' '.join(columns),rows)
    (base/(rail+'.json')).write_text(json.dumps(dict(sha256=c.header['sha256'],port=a[2]),sort_keys=True,indent=2)+'\n')


def args():
    p=argparse.ArgumentParser()
    p.add_argument('--h',nargs='+',type=float,default=[.14,.07,.05])
    p.add_argument('--nets',nargs='+',default=[*stages,'LINK','GND'])
    return p.parse_args()


if __name__=='__main__':
    a=args()
    hand()
    c=Cache()
    for h in a.h:
        for rail in a.nets:
            run(c,rail,h,FOLDER)
