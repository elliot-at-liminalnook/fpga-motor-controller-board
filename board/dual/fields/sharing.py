"""Parallel bypass currents from a reciprocal impedance matrix, including copper returns."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np

from eddy import analyze
from loops import choices


BASIS=list(np.eye(3))
PAIRS=[(i,j) for i in range(3) for j in range(i)]
DRIVES=BASIS+[(BASIS[i]+BASIS[j])/2 for i,j in PAIRS]+[np.ones(3)/3]


def reconstruct(impedances):
    # Every run has 1 A total and all three pads present (even the zero-current ones).
    z=np.diag(impedances[:3]).astype(complex)
    for (i,j),half in zip(PAIRS,impedances[3:6]):
        z[i,j]=z[j,i]=2*half-(z[i,i]+z[j,j])/2
    for part in [z.real,z.imag]:
        if np.linalg.eigvalsh(part).min()<=0:
            raise ArithmeticError("nonpositive copper impedance")
    # Seventh solution is an independent combination of the first six.
    error=abs(z.sum()/9-impedances[6])
    if error>1e-5*abs(impedances[6]):
        raise ArithmeticError("equal-drive check failed")
    return z,error


def divide(z,cap):
    branches=z+np.diag(cap)
    amps=np.linalg.solve(branches,np.ones(3))
    port=1/amps.sum()
    amps*=port
    copper=np.vdot(amps,z@amps)
    assert np.allclose(branches@amps,port) and abs(amps.sum()-1)<1e-9
    assert np.isclose(copper+np.dot(abs(amps)**2,cap),port)
    return amps,copper,port


def cases():
    # Brackets, not a fitted part model. Geometric terminal paths already included.
    for uf in (.3,.75,1.5):
        yield f'equal_{uf:g}',np.full(3,uf),5
    for i in range(3):
        uf=np.full(3,.3)
        uf[i]=1.5
        yield f'high_{i+1}',uf,5
    yield 'lower_esr',np.full(3,.75),1


def study(doc,choice,h,freqs):
    measurements={f:[] for f in freqs}
    for k,drive in enumerate(DRIVES):
        print(choice[0],h,k+1,'of',len(DRIVES),flush=True)
        for row in analyze(doc['nets'],choice,h,True,0.,18.,freqs,weights=drive):
            f=row['f_MHz']
            measurements[f].append(row['R_mOhm']+2j*np.pi*f*row['L_nH'])
    for f,values in measurements.items():
        z,error=reconstruct(values)
        w=2*np.pi*f
        for label,uf,esr in cases():
            # MHz x microfarad gives siemens. Use milliohm throughout.
            amps,copper,port=divide(z,esr-1000j/(w*uf))
            record=dict(loop=choice[0],h_mm=h,f_MHz=f,model=label,ESR_mOhm=esr,
                        copper_R_mOhm=copper.real,copper_L_nH=copper.imag/w,
                        port_R_mOhm=port.real,port_X_mOhm=port.imag,
                        prescribed_equal_nH=values[-1].imag/w,error_mOhm=error,
                        sha256=doc['sha256'])
            for i,ref in enumerate(choice[-1]):
                record[f'cap{i+1}']=f'C{ref}'
                record[f'C{i+1}_uF']=uf[i]
                record[f'I{i+1}_A']=abs(amps[i])
                record[f'I{i+1}_deg']=np.angle(amps[i],deg=True)
                for j in range(i+1):
                    record[f'R{i+1}{j+1}_mOhm']=z[i,j].real
                    record[f'L{i+1}{j+1}_nH']=z[i,j].imag/w
            yield record


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--loop',default='M2B')
    p.add_argument('--grid',default='.25,.20')
    args=p.parse_args()
    doc=json.load(gzip.open(args.geometry))
    choice,=[c for c in choices() if c[0]==args.loop and len(c[-1])==3]
    with args.output.open('w') as f:
        writer=None
        for h in map(float,args.grid.split(',')):
            for row in study(doc,choice,h,[.02,.2,1.,2.,5.,10.,20.]):
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                f.flush()


if __name__=='__main__':
    main()
