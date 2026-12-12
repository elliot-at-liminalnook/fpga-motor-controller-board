"""Differential magnetic pickup per unit current slew, using the filled PCB."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve
from dc import Mesh, Z
from loops import choices, source, pad, sheet
from magnetic import Current, vertical


def pairs():
    for m in range(2):
        for j,ch in enumerate('ABC'):
            amp='U'+str(2+21*m+3*j)
            shunt='R'+str(1+49*m+j)
            yield f'M{m+1}{ch}',[(f'M{m+1}_SNS_{sign}_{ch}', shunt+'.'+str(k+3),
                                 amp+'.'+str(k+2)) for k,sign in enumerate('PN')]
        for j,ch in enumerate('ABZ'):
            rx='U'+str(48+2*m)
            socket='J'+str(10+m)
            yield f'ENC{m+1}{ch}',[(f'M{m+1}_ENC_{ch}{sign}',socket+'.'+str(3+j*2+k),
                                     rx+'.'+str([2,6,10][j]+[0,[-1,1,-1][j]][k]))
                                    for k,sign in enumerate('PN')]
    for socket in ('J7','J8'):
        yield 'CAN_'+socket,[('CANH',socket+'.3','U46.7'),('CANL',socket+'.4','U46.6')]


def victim(nets,pair,h,height):
    # +1 A on the positive conductor from shunt/socket to receiver,
    # returning through the negative conductor. Close across both packages.
    points=np.array([pt for net,_,_ in pair for _,paths in nets[net]['polys'] for pt in paths[0]])
    bounds=(*np.floor(points.min(axis=0)-1),*np.ceil(points.max(axis=0)+1))
    pads={}
    field=None
    residual=[]
    for (net,a,b),sign in zip(pair,(1,-1)):
        data=nets[net]
        term={a:sign,b:-sign}
        pads.update({k:pad(data,k) for k in term})
        mesh=Mesh(data,h,term,bounds=bounds)
        if field is None:
            field=Current(h,mesh.label.shape[1:],np.array(bounds[:2])+h/2)
        v,p=mesh.solve(term)
        assert abs(p-mesh.quantities(v)['loss_W'])<1e-8
        sheet(field,mesh,v,pads)
        residual.append(mesh.solve_info['residual'])
    for a,b in ((pair[0][2],pair[1][2]),(pair[1][1],pair[0][1])):
        field.post(pads[a],Z[0],-height,1.,.12)
        field.segment(pads[a],pads[b],1.,-height,.12)
        field.post(pads[b],-height,Z[0],1.,.12)
    assert np.linalg.norm(field.net)<2e-5
    return field,max(residual)


def project(field,h):
    # Move current moments, keeping both their sum and centroid.
    size=np.ceil(np.array(field.shape)*field.h/h).astype(int)+3
    out=Current(h,tuple(size),field.origin-h)
    out.z=field.z
    out.net=field.net.copy()
    for key,grid in field.xy.items():
        y,x=np.where(np.any(grid!=0,axis=0))
        if len(y):
            out.deposit(field.origin+field.h*np.column_stack((x,y)),grid[:,y,x].T,*key)
            for axis in (0,1):
                assert abs(out.xy[key][axis].sum()-grid[axis].sum())<1e-8
    return out


def mutual(a,b):
    """Signed mutual inductance in nH. Correlate the two current distributions."""
    assert a.h==b.h and max(np.linalg.norm(c.net) for c in (a,b))<2e-5
    x,y=[a.origin[k]-b.origin[k]+a.h*np.arange(1-b.shape[1-k],a.shape[1-k])
         for k in (0,1)]
    rho=y[:,None]**2+x**2
    total=0.
    for (z,r),g in a.xy.items():
        if not np.any(g):
            continue
        for (w,s),f in b.xy.items():
            if not np.any(f):
                continue
            corr=fftconvolve(g,f[:,::-1,::-1],axes=(-2,-1)).sum(axis=0)
            total+=np.sum(corr/np.sqrt(rho+(z-w)**2+(r*r+s*s)/2))
    if a.z and b.z:
        x,y,l,u,i,r=np.array(a.z).T
        for xx,yy,ll,uu,j,s in b.z:
            dist=np.sqrt((x-xx)**2+(y-yy)**2+(r*r+s*s)/2)
            total+=np.sum(vertical(l,u,ll,uu,dist)*i*j)
    return float(total*.1)


def pickups(target,shape,origin,z,r):
    """Flux in an arbitrary window of source mesh loops, by reciprocity."""
    from eddy import curl
    x,y=[origin[k]-target.origin[k]+target.h*np.arange(1-target.shape[1-k],shape[1-k]+1)
         for k in (0,1)]
    rho=y[:,None]**2+x**2
    potential=0
    for (w,s),grid in target.xy.items():
        kernel=.1/np.sqrt(rho+(z-w)**2+(r*r+s*s)/2)
        potential+=fftconvolve(kernel[None,:,:],grid,mode="valid",axes=(-2,-1))
    return curl(potential,target.h)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('geometry',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--grid',type=float,nargs='+',default=[.25,.2,.16])
    parser.add_argument('--sense',type=float,default=.05)
    parser.add_argument('--height',type=float,default=.5)
    parser.add_argument('--margin',type=float,default=12.)
    parser.add_argument('--loops',nargs='+')
    parser.add_argument('--split',action='store_true')
    parser.add_argument('--mhz',type=float,nargs='+')
    parser.add_argument('--window',type=float,default=20.)
    np.random.seed(147)
    args=parser.parse_args()
    doc=json.load(gzip.open(args.geometry))
    data=doc['nets']
    assert doc['sha256']==hashlib.sha256((Path(__file__).resolve().parents[1]/'kicad/dual.kicad_pcb').read_bytes()).hexdigest()
    with args.out.open('w') as f:
        writer=None
        for h in args.grid:
            targets={}
            for name,pair in pairs():
                v,error=victim(data,pair,args.sense,args.height)
                targets[name]=project(v,h),error
                del v
            for choice in choices():
                if args.loops and choice[0] not in args.loops:
                    continue
                if args.mhz:
                    from eddy import analyze
                    receivers={k:v for k,(v,err) in targets.items()}
                    assert max(err for _,err in targets.values())<1e-6
                    for row in analyze(data,choice,h,args.split,args.margin,args.window,args.mhz,receivers):
                        row.update(sha256=doc["sha256"],sense_mm=args.sense,receiver_z_mm=-args.height)
                        if writer is None:
                            writer=csv.DictWriter(f,fieldnames=row)
                            writer.writeheader()
                        writer.writerow(row)
                    print(h,choice[0],"frequency sweep",args.mhz,flush=True)
                    f.flush()
                    continue
                src,_,_,err=source(data,choice,h,args.split,args.margin,1.,.6)
                worst={}
                for name,(target,residual) in targets.items():
                    m=mutual(src,target)
                    row=dict(sha256=doc['sha256'],source=choice[0],target=name,h_mm=h,
                             sense_mm=args.sense,margin_mm=args.margin,receiver_z_mm=-args.height,
                             split=int(args.split),M_nH=m,mV_at_100_A_us=100*m,
                             residual=max(max(err),residual))
                    if writer is None:
                        writer=csv.DictWriter(f,fieldnames=row)
                        writer.writeheader()
                    writer.writerow(row)
                    worst[name]=abs(m)
                f.flush()
                peak=max(worst,key=worst.get)
                print(h,choice[0],peak,round(worst[peak],5),'nH',flush=True)
                del src


if __name__=='__main__':
    main()
