"""Evaluate process and land alternatives for U2401 after reading Texas Instruments.

Quantities are geometric direct contact patches before reflow, for named
sensitivity cases only. Do not change manufacturer acceptance automatically.
"""
import itertools
import json
import math
import numpy as np
import shapely as sh
from shapely import affinity
from corner_fit import land,shape
from alignment import TRIALS
from inventory import BOARD,OUT,digest,write,table
from ti_audit import area_ratio


def offsets(radius):
    for k in range(8 if radius else 1):
        yield tuple(radius*g(k*math.pi/4.) for g in (math.cos,math.sin))


def points(reading,process):
    keys=[]
    leads=[]
    for side,depth in itertools.product((2.9,3.,3.1),(.15,.25,.30)):
        initial=shape(side,depth,reading,.5,32)
        for x,y in offsets(process.radius):
            for yaw in ([0.,-process.yaw,process.yaw] if process.yaw else [0.]):
                lead=affinity.translate(affinity.rotate(initial,yaw,origin=(0.,0.)),x,y)
                leads.append(lead)
                keys.append([side,depth,x,y,yaw])
    return keys,np.asarray(leads)


def fixtures():
    # Outer growth only, centered aperture translation along both axes.
    yield 'maker',0.,0.,.25
    yield 'same stencil',.10,0.,.25
    for g in (.05,.10):
        for w in (.25,.28,.30):
            for p in (.025,.05,.0625,.075):
                if min(p-.5*(w-.25),g-p-.5*(w-.25))>=-1.e-8:
                    yield f'{g:g}_{w:g}_{p:g}',g,p,w


def evaluate(cases,reading,trial,tag,grow,shift,width):
    p=TRIALS[trial]
    keys,contacts=cases
    exposed=land(.05,grow,max(p.edge,p.mask-.025),48)
    nominal=land(.05,grow,0.,48)
    center=1.325+shift
    a=width/2.-.05
    stencil=sh.box(center-a,center-a,center+a,center+a).buffer(.05,quad_segs=48)
    if not nominal.buffer(1.e-7).covers(stencil):
        raise ValueError('Inconsistent aperture and copper')
    deposit=np.asarray([affinity.translate(stencil,x,y) for x,y in offsets(p.paste)])
    contact_area=sh.area(contacts)
    base=sh.intersection(exposed,contacts)
    bare=sh.area(base)
    patch=sh.area(sh.intersection(base[:,None],deposit[None,:]))
    frac=patch/contact_area[:,None]
    vol=100.*(stencil.area/land(.05,0.,0.,48).area-1.)
    i,j=np.unravel_index(frac.argmin(),frac.shape)
    return dict(trial=trial,reading=reading,proposal=tag,outer_mm=grow,center_move_mm=shift,
             paste_width_mm=width,volume_change_pct=vol,ratio100=area_ratio(width,width,.05,.1),
             copper_cases=bare.size,copper_zero=int((bare<1.e-10).sum()),
             min_copper_mm2=bare.min(),min_copper_fraction=(bare/contact_area).min(),
             process_cases=frac.size,process_zero=int((patch<1.e-10).sum()),
             min_mm2=patch.min(),min_fraction=frac[i,j],worst_lead=str(keys[i]),
             worst_stencil=str(list(offsets(p.paste))[j]))


def run(folder):
    target=json.loads((folder/'phy-layout.json').read_text())
    assert digest(BOARD)==target['sha256']
    rows=[]
    for reading in ('edge','metal'):
        for trial in TRIALS:
            samples=points(reading,TRIALS[trial])
            for case in fixtures():
                rows.append(evaluate(samples,reading,trial,*case))
    table(folder/'phy-process.csv',rows)
    write(folder/'phy-process.json',dict(sha256=target['sha256'],rows=len(rows),
         trials=list(TRIALS),proposals=list(fixtures()),observed_csv=digest(folder/'phy-process.csv'),
         layout=digest(folder/'phy-layout.json')))
    for trial in ('tight','study','loose'):
        for only in ('maker','equal','any'):
            selected={r['proposal'] for r in rows if (only=='any' or
                     only=='maker' and r['proposal']=='maker' or only=='equal' and r['paste_width_mm']==.25)}
            groups=[min([r for r in rows if r['trial']==trial and name==r['proposal']],
                         key=lambda t:(t['min_fraction'],-t['process_zero'])) for name in selected]
            top=max(groups,key=lambda t:(t['min_fraction'],-t['process_zero'],-t['volume_change_pct'],t['proposal']))
            print(trial,only,top['proposal'],'min frac',round(top['min_fraction'],5),
                  'zeros',top['process_zero'],'out of',top['process_cases'])
    return rows


if __name__=='__main__':
    run(OUT/'live')
