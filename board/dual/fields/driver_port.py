"""M2B incremental power-path transfer into U22, referred to its exposed pad."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import numpy as np
from eddy import analyze
from loops import choices

# Columns: commutation, CVM1, CVM2, VM measurement, VDRAIN measurement.
# Every loop returns through C64. Retain all contacts as equipotential
# electrodes throughout, including those with zero external current.
PORTS=('M2B','C72','C73','VM','VDRAIN')
SINGLES=list(np.eye(5))
PAIRS=[(i,j) for i in range(5) for j in range(i)]
DRIVES=SINGLES+[(SINGLES[i]+SINGLES[j])/2 for i,j in PAIRS]+[np.ones(5)/5]


def network(a):
    b,c,d,vm,vd=a
    total=sum(a)
    vbus={'C64.1':total,'Q9.2':-b,'C72.1':-c,'C73.1':-d,'U22.5':-vm,'U22.6':-vd}
    phase={'Q9.3':b,'Q10.2':-b}
    gnd={'C64.2':-total,'Q10.3':b,'C72.2':c,'C73.2':d,'U22.49':vm+vd}
    leads=[('Q9.2','Q9.3',b),('Q10.2','Q10.3',b),('C64.2','C64.1',total),
           ('U22.5','U22.49',vm),('U22.6','U22.49',vd),
           ('C72.1','C72.2',c),('C73.1','C73.2',d)]
    circuits=[('VBUS',vbus),('M2_PH_B',phase),('GND',gnd)]
    for _,term in circuits:
        assert abs(sum(term.values()))<1e-10
        for pin,current in term.items():
            assert abs(current+sum(w*((s==pin)-(t==pin)) for s,t,w in leads))<1e-10
    return circuits,leads


def matrix(values):
    z=np.diag(values[:5]).astype(complex)
    for (i,j),half in zip(PAIRS,values[5:15]):
        z[i,j]=z[j,i]=2*half-(z[i,i]+z[j,j])/2
    for part in (z.real,z.imag):
        if np.linalg.eigvalsh(part).min()<=0:
            raise ArithmeticError('nonpositive energy or dissipation')
    error=abs(z.mean()-values[-1])
    if error>1e-5*abs(values[-1]):
        raise ArithmeticError('common drive inconsistency')
    return z,error


def response(z,supply,load):
    # With constant incremental bridge current, the currents in the
    # free bypasses enforce zero net voltage around each of those loops.
    y=z+supply*np.ones_like(z)
    a=np.zeros(5,complex)
    a[0]=1
    if load is not None:
        y[1,1]+=load[0]
        y[2,2]+=load[1]
        a[1:3]=np.linalg.solve(y[1:3,1:3],-y[1:3,0])
    drop=y@a
    power=np.vdot(a,z@a)+abs(a.sum())**2*supply
    if load is not None:
        power+=np.dot(abs(a[1:3])**2,load)
        assert np.allclose(drop[1:3],0,atol=1e-7)
    assert np.isclose(power,drop[0]) and power.real>0
    return drop,a


def cases(f):
    # Component sensitivities, not fitted ESR or package models.
    w=2*np.pi*f
    for label,local,ceramic,bulk,esr in [
        ('open',.75,0,0,0),('nominal',1.5,.10,100,25),
        ('derated',.75,.05,80,25),('low_esr',.75,.05,80,5)]:
        supply=5-1000j/(w*local)
        load=None if not ceramic else [5-1000j/(w*ceramic),esr-1000j/(w*bulk)]
        yield label,supply,load


def study(doc,h,margin):
    branch,=[c for c in choices() if c[0]=='M2B']
    assert branch[2:4]==(9,10) and branch[-1][1]==64
    freqs=[.2,1.,2.,5.,10.,20.]
    values={f:[] for f in freqs}
    values[0]=[]
    for i,drive in enumerate(DRIVES):
        print('pitch',h,'basis',i+1,flush=True)
        for r in analyze(doc['nets'],branch,h,False,margin,18.,freqs,network=network(drive)):
            f=r['f_MHz']
            values[f].append(r['R_mOhm']+2j*np.pi*f*r['L_nH'])
        values[0].append(r['DC_mOhm']+1j*r['DC_nH'])
    static,_=matrix(values[0])
    for f in freqs:
        w=2*np.pi*f
        z,error=matrix(values[f])
        for label,supply,load in cases(f):
            drop,a=response(z,supply,load)
            row=dict(sha256=doc['sha256'],h_mm=h,margin_mm=margin,f_MHz=f,loading=label,
                     solver_check_mOhm=error,C72_A=abs(a[1]),C73_A=abs(a[2]),C64_A=abs(a.sum()))
            for k in (0,3,4):
                # Normalize to sinusoidal slew 100 A/us, not a step or a peak rating.
                tag=PORTS[k]
                row[tag+'_mV_per_100A_us']=abs(drop[k])*100/w
                row[tag+'_R_mOhm']=drop[k].real
                row[tag+'_X_mOhm']=drop[k].imag
            for i in range(5):
                for j in range(i+1):
                    row[f'R{i}{j}_mOhm']=z[i,j].real
                    row[f'L{i}{j}_nH']=z[i,j].imag/w
                    row[f'DCR{i}{j}_mOhm']=static[i,j].real
                    row[f'DCL{i}{j}_nH']=static[i,j].imag
            yield row


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('geometry',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--grid',default='.2,.16')
    cli.add_argument('--margin',default=0.,type=float)
    args=cli.parse_args()
    data=json.load(gzip.open(args.geometry))
    with args.out.open('w') as f:
        writer=None
        for h in map(float,args.grid.split(',')):
            for row in study(data,h,args.margin):
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                f.flush()


if __name__=='__main__':
    main()
