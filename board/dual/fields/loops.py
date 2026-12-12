#!/usr/bin/env python3
"""Extract a unit commutation loop from the board, including its return."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np

from dc import Mesh, Z, FOIL
from magnetic import Current


def choices():
    for n in range(2):
        for j,phase in enumerate('ABC'):
            hi=1+6*n+2*j
            cap=2+n*59+2*j
            caps=[cap-1,cap,186+n*3+j]
            yield f'M{n+1}{phase}',f'M{n+1}_PH_{phase}',hi,hi+1,caps
    # Incremental brake current commutes from the recirculation diode
    # into the low-side switch. The external resistor current is treated
    # as constant over an edge.
    for j,branch in enumerate('AB'):
        yield 'brake'+branch,'DUMP_SW_'+branch,14+2*j,13+2*j,[173+2*j]


def paths(choice,split,weights=None):
    _,net,hi,lo,caps=choice
    if not split:
        caps=[caps[len(caps)//2]]
    if weights is None:
        weights=[1/len(caps)]*len(caps)
    if len(weights)!=len(caps) or abs(sum(weights)-1)>1e-10:
        raise ValueError("capacitor currents must sum to one ampere")
    vbus={f'C{i}.1':w for i,w in zip(caps,weights)}
    vbus[f'Q{hi}.2']=-1
    phase={f'Q{hi}.3':1,f'Q{lo}.2':-1}
    gnd={f'C{i}.2':-w for i,w in zip(caps,weights)}
    gnd[f'Q{lo}.3']=1
    leads=[(f'Q{k}.2',f'Q{k}.3',1.) for k in (hi,lo)]
    leads.extend((f'C{i}.2',f'C{i}.1',w) for i,w in zip(caps,weights))
    return [('VBUS',vbus),(net,phase),('GND',gnd)],leads


def pad(data,key):
    (layer,k),=data['pads'][key]
    assert layer==0
    pts=np.array(data['polys'][k][1][0])
    return .5*(pts.min(axis=0)+pts.max(axis=0))


def sheet(field,m,v,pads):
    # Finite volume face currents in A. Each face contributes I*h
    # A mm shared equally between the two adjoining cell centres.
    # The DC solver identifies every cell of an electrode as a single
    # node. Complete its current path with radial lines to the centre.
    centers={i:pads[s] for s,i in m.ports.items()}
    barrel=m.barrel_flow(v)
    rings=np.column_stack([m.va,m.vb[:,-1]])
    for k,(x,y,d,_) in enumerate(m.vias):
        point=np.array((x,y))
        for node in rings[k]:
            centers.setdefault(node,point)
        for l,current in enumerate(barrel[k]):
            if abs(current)>1e-12:
                field.post(point,Z[l],Z[l+1],current,d/2)
    residual=0.
    for i,L in enumerate(m.label):
        fx,fy=m.flow(v,i)
        # A softened point kernel approximates the singular cell
        # integral, converging to the same sheet integral as h -> 0.
        r=np.hypot(m.h/2.9732,FOIL[i]/3)
        grid=field.plane(Z[i],r)
        grid[0,:,:-1]+=fx*(m.h/2)
        grid[0,:,1:]+=fx*(m.h/2)
        grid[1,:-1,:]+=fy*(m.h/2)
        grid[1,1:,:]+=fy*(m.h/2)
        field.net[:2]+=np.array([fx.sum(),fy.sum()])*m.h
        div=np.zeros_like(L,dtype=float)
        div[:,:-1]+=fx
        div[:,1:]-=fx
        div[:-1,:]+=fy
        div[1:,:]-=fy
        # All electrode indices precede ordinary nodes.
        sel=(L>=0)&(L<len(centers))
        if np.any(~sel):
            residual=max(residual,float(np.max(abs(div[~sel]))))
        for row,col in zip(*np.nonzero(sel&(abs(div)>1e-12))):
            point=field.origin+np.array((col,row))*m.h
            field.segment(centers[L[row,col]],point,div[row,col],Z[i],r)
        # Some holes are in a soldered contact. Deliver their share
        # from the contact centre to the actual drill coordinates.
        for k,(x,y,_,_) in enumerate(m.vias):
            node=rings[k,i]
            if node<len(m.ports):
                out=(barrel[k,i] if i<3 else 0)-(barrel[k,i-1] if i else 0)
                field.segment(centers[node],(x,y),out,Z[i],r)
    return residual


def source(data,choice,h,split,margin,height,radius,monitor=None,weights=None,network=None):
    circuits,leads=network if network is not None else paths(choice,split,weights)
    pads={key:pad(data[net],key) for net,term in circuits for key in term}
    points=np.asarray(list(pads.values()))
    bounds=(*np.floor(points.min(axis=0)-margin),*np.ceil(points.max(axis=0)+margin))
    if margin==0:
        bounds=(-1.,-1.,301.,147.)
    field=None
    resist=[]
    edge=[]
    residual=[]
    for net,term in circuits:
        if network is not None and not any(term.values()):
            # A multiport basis with no load at the phase port.
            resist.append(0.)
            residual.append(0.)
            edge.append(0.)
            continue
        m=Mesh(data[net],h,term,bounds=bounds)
        v,p=m.solve(term)
        q=m.quantities(v)
        assert abs(p-q['loss_W'])<1e-8
        if field is None:
            field=Current(h,m.label.shape[1:],(np.asarray(bounds[:2])+h/2))
        residual.append(sheet(field,m,v,pads))
        resist.append(p*1e3)
        edge.append(m.solve_info['residual'])
        if monitor is not None:
            monitor(net,m)
        del m,v
    for start,end,amps in leads:
        field.post(pads[start],Z[0],-height,amps,radius)
        field.segment(pads[start],pads[end],amps,-height,radius)
        field.post(pads[end],-height,Z[0],amps,radius)
    return field,resist,residual,edge


def extract(data,choice,h,split=False,margin=12.,height=1.,radius=.6):
    field,resist,residual,edge=source(data,choice,h,split,margin,height,radius)
    xy,z=field.inductance()
    return dict(loop=choice[0],split=int(split),h_mm=h,margin_mm=margin,height_mm=height,
                equivalent_radius_mm=radius,VBUS_mOhm=resist[0],phase_mOhm=resist[1],
                GND_mOhm=resist[2],R_mOhm=sum(resist),L_xy_nH=xy,L_z_nH=z,L_nH=xy+z,
                KCL_max_A=max(residual),solver_residual=max(edge),closure_A_mm=np.linalg.norm(field.net))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('geometry',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--loops',nargs='+')
    parser.add_argument('--grid',default='.2,.125,.08')
    parser.add_argument('--board',action='store_true',help='include the entire return plane')
    parser.add_argument('--sensitivity',action='store_true')
    args=parser.parse_args()
    full=json.load(gzip.open(args.geometry))
    pitches=list(map(float,args.grid.split(',')))
    with args.out.open('w') as f:
        writer=None
        for choice in choices():
            if args.loops and choice[0] not in args.loops:
                continue
            cases=[(h,False,12.,1.,.6) for h in pitches]
            if len(choice[-1])>1:
                cases.extend((h,True,12.,1.,.6) for h in pitches)
            if args.board:
                cases=[(h,False,0.,1.,.6) for h in pitches]
                if len(choice[-1])>1:
                    cases.extend((h,True,0.,1.,.6) for h in pitches)
            if args.sensitivity:
                cases.extend([(pitches[-1],False,24.,1.,.6),
                              (pitches[-1],False,12.,.5,1.2),
                              (pitches[-1],False,12.,2.,.3)])
            for conf in cases:
                row=extract(full['nets'],choice,*conf)
                row['sha256']=full['sha256']
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                f.flush()
                print(choice[0],conf,round(row['R_mOhm'],4),'mOhm',round(row['L_nH'],3),'nH',flush=True)
        assert writer is not None


if __name__=='__main__':
    main()
