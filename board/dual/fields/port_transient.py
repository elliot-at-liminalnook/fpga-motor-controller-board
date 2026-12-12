"""Drive a passive five-port reduction with the short study's one-way current trace."""
import argparse
import csv
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from scipy.signal import lfilter
from driver_port import PORTS


def coefficients(R,L,cap,esr):
    # Times ns, capacitance nF, inductance nH, ohms. a[0] is prescribed,
    # a[1:3] end at the driver bypass caps. Positive q0 means supply sag.
    B=np.array([[1.,1.],[1.,0.],[0.,1.]])
    loss=R.copy()+esr[0]
    loss[1,1]+=esr[1]
    loss[2,2]+=esr[2]
    T=np.zeros((5,5))
    T[:2,:2]=L[1:3,1:3]
    T[2:,2:]=np.diag(cap)
    K=np.zeros_like(T)
    K[:2,:2]=-loss[1:3,1:3]
    K[:2,2:]=-B.T
    K[2:,:2]=B
    p=np.r_[-loss[1:3,0],1.,0.,0.]
    q=np.r_[-L[1:3,0],0.,0.,0.]
    return T,K,p,q,loss


def replay(R,L,cap,esr,u,dt):
    T,K,p,q,loss=coefficients(R,L,cap,esr)
    left=T-dt*K/2
    H=np.linalg.solve(left,T+dt*K/2)
    # Diagonalize the implicit trapezoid update to run all five scalar
    # recurrences with scipy. Check against the original coupled equations.
    poles,V=np.linalg.eig(H)
    # The isolated bank has one conserved charge mode at unity.
    assert np.count_nonzero(np.isclose(poles,1,atol=1e-10,rtol=0))==1
    assert max(abs(poles))<1+1e-10 and abs(u[0])<1e-5
    D=np.linalg.solve(V,np.linalg.solve(left,np.column_stack((dt/2*p+q,dt/2*p-q))))
    x=V@np.stack([lfilter(b,[1,-pole],u) for pole,b in zip(poles,D)])
    assert abs(x.imag).max()<1e-6
    x=x.real
    avg=(x[:,1:]+x[:,:-1])/2
    injected=(u[1:]+u[:-1])/2
    rate=np.diff(u)/dt
    deriv=np.diff(x,axis=1)/dt
    residual=T@deriv-K@avg-p[:,None]*injected-q[:,None]*rate
    assert np.max(abs(residual))<1e-5
    current=np.vstack((injected,avg[:2]))
    slope=np.vstack((rate,deriv[:2]))
    voltage=-(loss[:,:3]@current+L[:,:3]@slope+avg[2])
    assert np.allclose(voltage[1:3],avg[3:],atol=1e-5)
    return voltage,current


def arrays(row,dc):
    def sym(prefix,suffix):
        return np.array([[float(row[f'{prefix}{max(i,j)}{min(i,j)}_{suffix}'])
                          for j in range(5)] for i in range(5)])
    return sym(dc+'R','mOhm')*.001,sym(dc+'L','nH')


def injected(model,R,L):
    sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'sim/02_gate_drive'))
    import short
    import alternative_fet
    device,=[obj for label,rating,obj in alternative_fet.models() if label==model]
    # Generate internally rather than executing arbitrary external decks.
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)
        deck=short.deck((0,R,L),60.3,0,2e-6,1e-6,1.4e-6,.12,.1e-9,
                        short.sensing(),device=device)
        (path/'fault.cir').write_text(deck)
        subprocess.run(['ngspice','-b','fault.cir'],cwd=path,capture_output=True,check=True,timeout=90)
        t,u=np.loadtxt(path/'fault.dat',usecols=(0,7),unpack=True)
    assert t[-1]>15.99e-6 and np.all(np.diff(t)>0) and max(u)>150
    return t*1e9,u-u[0]


def study(rows,faults):
    for model in ('IPB027N10N5','IPB029N15NM6_typ','IPB029N15NM6_low_C_assumed'):
        ref,=[r for r in faults if r['model']==model and np.isclose(float(r['delay_us']),1.4)
              and float(r['sink_mA'])==120]
        t,source=injected(model,float(ref['R_mOhm']),float(ref['L_nH']))
        assert abs(max(source)-float(ref['peak_A']))<.01
        for row in rows:
            assert ref['sha256']==row['sha256']
            if row['loading']!='derated' or float(row['f_MHz']) not in (2,10):
                continue
            for dc in (('DC','') if float(row['f_MHz'])==2 else ('',)):
                R,L=arrays(row,dc)
                for dt in (.2,.1):
                    u=np.interp(np.arange(0,t[-1],dt),t,source)
                    v,a=replay(R,L,[750,50,80000],[.005,.005,.025],u,dt)
                    result=dict(sha256=row['sha256'],model=model,h_mm=row['h_mm'],step_ns=dt,
                        fit_MHz=0 if dc else float(row['f_MHz']),C72_A=abs(a[1]).max(),C73_A=abs(a[2]).max())
                    for k in (0,3,4):
                        prefix=PORTS[k]
                        result[prefix+'_max_V']=60.3+v[k].max()
                        result[prefix+'_min_V']=60.3+v[k].min()
                        for span in (10,100,1000):
                            n=round(span/dt)
                            slew=(v[k,n:]-v[k,:-n])*1000/span
                            result[prefix+f'_slew_{span}ns_V_us']=abs(slew).max()
                            result[prefix+f'_rise_{span}ns_V_us']=slew.max()
                            result[prefix+f'_fall_{span}ns_V_us']=slew.min()
                    yield result


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder',type=Path)
    args=cli.parse_args()
    def read(file):
        with (args.folder/file).open() as f:
            return list(csv.DictReader(f))
    rows=read('driver-port.csv')
    faults=read('150V/comparison.csv')
    with (args.folder/'driver-transient.csv').open('w') as f:
        writer=None
        for result in study(rows,faults):
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=list(result))
                writer.writeheader()
            writer.writerow(result)
            f.flush()
            print(result['model'],result['fit_MHz'],result['step_ns'],result['VM_max_V'],
                  result['VDRAIN_max_V'],result['VDRAIN_slew_100ns_V_us'],flush=True)
        assert writer is not None


if __name__=='__main__':
    main()
