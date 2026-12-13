"""Offline direct-current screen of the actual RevB-H copper."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import time

import numpy as np

from metal import Cache,FOLDER,BOARD,table,LAYERS
from sheets import Network,Process
from loads import links,loads,power_nets,geometry
from compare import compare


def collect(net,name,sol,cuts,detail=False):
    n=sol.n
    stats=sol.summary()
    use=n.diam<1.
    current=np.abs(sol.barrel)
    assert use.any()
    i,k=np.unravel_index(np.argmax(current*use[:,None]),current.shape)
    jmax=current[i,k]/sol.mat.area[i]
    hottest=np.max((current/sol.mat.area[:,None])[use])
    pinmax=max(abs(a) for p,a in stats['pin_A'].items() if p.startswith('Q')) if any(p.startswith('Q') for p in stats['pin_A']) else 0.
    row=[sol.total,sol.drop,sol.resistance,sol.watts,*stats['sheet_W'],sol.barrel_w.sum(),
         current[i,k],*n.xy[i],n.diam[i],LAYERS[k],jmax,hottest,pinmax,
         stats['face_peak_Amm2'],sol.residual,stats['energy_error_W']]
    yield 'loss',row
    if name in cuts:
        result=compare(sol,cuts[name])
        yield 'slice',result
    for p,amps in stats['pin_A'].items():
        yield 'pin',[n.pin[p],p,amps,sol.port[n.pin[p]]]
    if detail:
        for j,b in enumerate(n.m.barrels):
            x,y,d,p,l=b
            yield 'barrel',[x,y,d,p,*sol.barrel[j],sol.barrel_w[j].sum()]


HEADERS=dict(
 loss='A Mean_mV R_mOhm W '+' '.join(layer+'_W' for layer in LAYERS)+
      ' Holes_W MaxVia_A X_mm Y_mm D_mm FromLayer AtMaxCurrent_Amm2 MaxVia_Amm2 MaxSwitchPin_A MaxTriangle_Amm2 Residual_A Mismatch_W',
 slice='Axis From_mm To_mm Simple_mOhm SimpleFine_mOhm Field_mOhm MeanFlow_A Ratio Min_mm2 At_mm '+' '.join(layer+'_mm' for layer in LAYERS)+' Floating_A Foil_A Ring_A EdgeCorrection_A',
 pin='Port Pin Current_A Voltage_mV',
 barrel='X_mm Y_mm D_mm Pin F_to_1_A 1_to_2_A 2_to_3_A 3_to_4_A 4_to_B_A W',
 mesh='Nodes Unused Area_mm2 SimplificationError_mm2 Skipped_mm2 Faces'
)


def study(db,keys,h,proc,folder,verbose=False):
    t0=time.monotonic()
    base=folder/f'{h:g}'
    rows=defaultdict(list)
    for net in keys:
        tm=time.monotonic()
        m=db.read(net)
        network=Network(m,links(net),h,verbose=verbose)
        mat=network.compile(proc)
        rows['mesh'].append([net,'all',network.size,mat.unused,network.area,network.error,network.ignored,
                             sum(len(q.mesh.tri) for q in network.sheets)])
        cuts=geometry(m)
        for name,amps in loads(net).items():
            sol=mat.solve(amps)
            for kind,vals in collect(net,name,sol,cuts,True):
                if kind=='loss':
                    print(f'{net:9s} {name:10s} {sol.drop:8.3f} mV {sol.watts:8.4f} W '
                          f'{vals[11]:6.3f} A via {vals[18]:6.3f} A pin {vals[19]:7.1f} A/mm²',flush=True)
                if kind=='slice' and verbose:
                    print('  cut',*vals[:8])
                rows[kind].append([net,name,*vals])
            del sol
        del mat,network,m
        print('  seconds',round(time.monotonic()-tm,3),flush=True)
    base.mkdir(exist_ok=True,parents=True)
    for name,values in rows.items():
        table(base/f'{name}.csv','Net Case '+HEADERS[name],values)
    (base/'parameters.json').write_text(json.dumps(dict(pcb=db.header['sha256'],nets=keys,
            spacing_mm=h,process=proc.__dict__),indent=2)+'\n')
    print('Total seconds',round(time.monotonic()-t0,2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--folder',type=Path,default=FOLDER)
    parser.add_argument('--board',type=Path,default=BOARD)
    parser.add_argument('--out',default='dc')
    parser.add_argument('--h',nargs='+',type=float,default=[.28,.14,.07])
    parser.add_argument('--nets',nargs='+',default=power_nets())
    parser.add_argument('--wall',type=float,default=.025)
    parser.add_argument('--foil',type=float,default=.035)
    parser.add_argument('--temp',type=float,default=100.)
    parser.add_argument('--verbose',action='store_true')
    a=parser.parse_args()
    c=Cache(a.folder/'metal.zip',a.board)
    for h in a.h:
        study(c,a.nets,h,Process(a.temp,a.foil,a.wall),a.folder/a.out,a.verbose)
