"""SPICE equivalent of all connected winding ports plus induced foil modes."""
import re
from pathlib import Path
import subprocess

import numpy as np

from induction import read_result,delta,effective,ROOT,table


def compact(d,anchors=(.4,4.,45.)):
    """Keep the exact induced currents at the real and imaginary test vectors.

    Both R and L undergo the same real congruence. Diagonalize the
    projected L in this orthonormal basis to keep unity mode resistance.
    """
    info=d['eddy']
    x=np.array(info['mutual'])
    t=np.array(info['time_us'])
    images=[x/(1+2j*np.pi*f*t[:,None]) for f in anchors]
    u=np.column_stack([part(a) for a in images for part in (np.real,np.imag)])
    q=np.linalg.qr(u,mode='reduced')[0]
    times,b=np.linalg.eigh(q.T@(q*t[:,None]))
    assert times.min()>0.
    y=b.T@(q.T@x)
    block=dict(d,eddy=dict(time_us=times,mutual=y,anchors=anchors))
    np.testing.assert_allclose(delta(block,anchors),delta(d,anchors),rtol=2.e-8,atol=1.e-7)
    return block


def impedance(data,grid):
    z=data['R_mOhm']+2j*np.pi*grid[:,None,None]*data['L_nH']
    if 'eddy' in data:
        z+=delta(data,grid)
    return z


def fit(d,anchors=(.4,4.,45.)):
    grid=np.geomspace(.25,80.,251)
    block=compact(d,anchors)
    reference=impedance(d,grid)
    error=impedance(block,grid)-reference
    result=[]
    for diff,base in [(error.real,reference.real),(error.imag,reference.imag)]:
        norm=np.sqrt(base.diagonal(axis1=1,axis2=2))
        relative=abs(diff)/(norm[:,None,:]*norm[:,:,None])
        result.extend([100.*relative.max(),100.*relative.diagonal(axis1=1,axis2=2).max()])
    result.extend([abs(error.real).max(),(abs(error.imag)/(2*np.pi*grid[:,None,None])).max()])
    return block,result


def copper(d,ends):
    """Each pair in ends lists start and end node in the extracted direction."""
    r,l=d['R_mOhm'],d['L_nH']
    n=len(r)
    assert list(ends)==d['names']
    assert np.linalg.eigvalsh(r).min()>0. and np.linalg.eigvalsh(l).min()>0.
    assert np.allclose(r,r.T,atol=1.e-7) and np.allclose(l,l.T,atol=1.e-7)
    out=['* Positive port current runs through Lw<i> from first node to second.']
    for i,(name,(a,b)) in enumerate(ends.items()):
        out.extend([f'* {i} {name}',f'Vw{i} {a} ws{i} 0',f'Rw{i} ws{i} wr{i} {r[i,i]*.001:.13g}'])
        prev=f'wr{i}'
        for k in range(n):
            if k==i or abs(r[i,k])<1.e-10:
                continue
            dst=f'wx{i}_{k}'
            out.append(f'Hw{i}_{k} {prev} {dst} Vw{k} {r[i,k]*.001:.13g}')
            prev=dst
        out.append(f'Lw{i} {prev} {b} {l[i,i]*1.e-9:.13g}')
        for k in range(i):
            coupling=l[i,k]/np.sqrt(l[i,i]*l[k,k])
            if abs(coupling)>1.e-13:
                out.append(f'Kw{i}_{k} Lw{i} Lw{k} {coupling:.14g}')
    if 'eddy' in d:
        times=np.array(d['eddy']['time_us'])
        m=np.array(d['eddy']['mutual'])
        assert np.linalg.eigvalsh(l-m.T@(m/times[:,None])).min()>0.
        # The physical modes have 1 mΩ series resistance. Multiply their
        # impedance by 1000 for conditioning. All K coefficients are unchanged.
        for j,(t,x) in enumerate(zip(times,m)):
            out.extend([f'Re{j} we{j} 0 1',f'Le{j} 0 we{j} {t*1.e-6:.14g}'])
            for k,coef in enumerate(x/np.sqrt(t*l.diagonal())):
                if abs(coef)>1.e-13:
                    out.append(f'Ke{j}_{k} Le{j} Lw{k} {coef:.14g}')
    return out


def run_spice(text,directory,*,timeout=90):
    folder=Path(directory)
    folder.mkdir(parents=True,exist_ok=True)
    result=folder/'wave.dat'
    result.unlink(missing_ok=True)
    (folder/'input.cir').write_text(text)
    p=subprocess.run(['ngspice','-n','-b','input.cir'],cwd=folder,text=True,stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT,timeout=timeout)
    (folder/'run.log').write_text(p.stdout)
    if p.returncode or not result.exists() or re.search(r'\b(?:aborted|error|fatal|timestep too small|singular matrix)\b',p.stdout,re.I):
        raise RuntimeError(str(folder)+' '+p.stdout[:500]+' ... '+p.stdout[-450:])
    data=np.loadtxt(result,ndmin=2)
    assert np.all(np.isfinite(data)) and len(data)>1 and np.diff(data[:,0]).min()>0.
    return data


def network_test(d,vec,folder):
    p=[f'p{i}' for i in range(len(vec))]
    ends=dict(zip(d['names'],[(a,'0') for a in p]))
    test=['Open-circuit transfer impedance, injected from ground',*copper(d,ends)]
    for i,(a,u) in enumerate(zip(p,vec)):
        test.append(f'Itest{i} 0 {a} dc 0 ac {abs(u):.14g} {np.angle(u,deg=True):.14g}')
    test.extend(['.options reltol=1e-8 abstol=1e-13 vntol=1e-10',
                 '.ac dec 16 250k 80meg','.control','set noaskquit','set wr_singlescale',
                 'set numdgt=15','run','wrdata wave.dat '+' '.join('v('+a+')' for a in p),
                 'quit','.endc','.end',''])
    data=run_spice('\n'.join(test),folder)
    f=data[:,0]/1.e6
    assert f[0]<=.251 and f[-1]>=70. and data.shape[1]==1+2*len(p)
    measured=1000*(data[:,1::2]+1j*data[:,2::2])
    expect=impedance(d,f)@vec
    error=abs(measured-expect)
    np.testing.assert_allclose(measured,expect,rtol=1.e-7,atol=1.e-7)
    return error.max()


def test(tag,leg,all_ports=False):
    ref=read_result(ROOT/tag,leg)
    result=[]
    d,metrics=fit(ref)
    assert metrics[0]<1. and metrics[2]<.1,metrics
    n=len(d['names'])
    w=np.exp(1j*np.arange(n)*.9)
    for mode,model in [('coupled',d),('fixed',effective(ref,10.))]:
        path=ROOT/'equivalent'/tag/leg/mode
        worst=network_test(model,w,path/'mixed')
        if all_ports:
            for j,row in enumerate(np.eye(n)):
                worst=max(worst,network_test(model,row,path/f'port{j}'))
        result.append([d['PCB'],leg,tag,mode,len(d['eddy']['time_us']) if mode=='coupled' else 0,
                       n+1 if all_ports else 1,worst,*(metrics if mode=='coupled' else ['']*6)])
        print(leg,tag,mode,'max AC error mΩ',worst,'R% L% mΩ nH',np.round(metrics,6),flush=True)
    return result


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--tags',nargs='+',default=['eddy','eddy_medium','eddy_fine','eddy_tall','eddy_low'])
    p.add_argument('--all-ports',action='store_true')
    opts=p.parse_args()
    cases=[]
    for name in opts.tags:
        for leg in ('AU','D1'):
            cases.extend(test(name,leg,opts.all_ports))
    if 'eddy_fine' in opts.tags:
        cases.extend(test('eddy_extra','D1',opts.all_ports))
    table(ROOT/'equivalent.csv','PCB Leg Model Case Modes Drives MaxAC_mOhm MaxR_pct DiagR_pct MaxL_pct DiagL_pct Max_mOhm Max_nH',cases)
