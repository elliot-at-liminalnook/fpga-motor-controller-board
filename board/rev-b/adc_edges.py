"""Lossless line with source resistance, one-way delay and capacitive receiver.

This sensitivity screen uses assumed driver ranges. It is not a bus model,
silicon timing limit or overshoot qualification. Voltages are in V, resistance
in ohms, times in ns and capacitance in pF.
"""
import argparse
import csv
import math
import subprocess
import numpy as np
from design import OUT,table

VDD=3.3


def response(z,tau,load,rs,rise,*,stop=20.,sub=100):
    """Solve the line boundary equations. The echo takes 2*sub time steps."""
    z,tau,load,rs,rise=np.broadcast_arrays(z,tau,load,rs,rise)
    assert np.all(tau>0) and np.all(z>0) and np.all(rise>0) and np.all(load>0)
    dt=tau/sub
    count=int(math.ceil(stop/dt.min()))+1
    # τ=ZC for the receiving capacitor. Between sample times take the
    # incident wave as piecewise linear. Use finite input edge time.
    u=dt/(z*load*.001)
    decay=np.exp(-u)
    right=1+np.expm1(-u)/u
    left=1-decay-right
    gamma=(rs-z)/(rs+z)
    source=VDD*z/(rs+z)
    v=np.zeros((count,len(z)))
    incoming=np.zeros_like(v)
    for j in range(sub,count):
        a=source*np.minimum(1.,(j-sub)*dt/rise)
        if j>=2*sub:
            a+=gamma*(v[j-2*sub]-incoming[j-2*sub])
        incoming[j]=a
        v[j]=v[j-1]*decay+2*(left*incoming[j-1]+right*a)
    return dt,v


def hand():
    # A matched source absorbs the entire reflected wave. With a ramp
    # input the far end has the closed-form single RC response after τ.
    z=50.
    delay=1.2
    rise=.60
    tc=50*8.e-3
    dt,v=response(np.array([z]),delay,8.,z,rise,stop=9.,sub=80)
    t=np.arange(len(v))*dt[0]-delay
    def ramp(x):
        a=np.maximum(0,x)
        return (a-tc*(1-np.exp(-a/tc)))/rise
    exact=VDD*(ramp(t)-ramp(t-rise))
    err=float(np.max(np.abs(exact-v[:,0])))
    assert err<1e-10,err
    # A weakly capacitively loaded open end initially doubles the
    # incident step. Pick the plateau before the first echo returns.
    dt,v=response(np.array([50.]),1.,.5,30.,.2,stop=3.,sub=200)
    first=VDD*2*50/(50+30)
    assert abs(v[400,0]-first)<1e-8
    return err


def wave_stats(chunk,sub):
    resist,rdriver,load,rise,z,td=np.array(chunk,float).T
    dt,v=response(z,td,load,resist+rdriver,rise,sub=sub)
    peak=v.max(axis=0)
    # Use 0.3 and 0.7 of the rail as the logic screen. The high-level
    # threshold must stay crossed. Falling is the mirror in this model.
    high=v>=.7*VDD
    first=high.argmax(axis=0)
    n=len(high)
    assert np.all(high[-1])
    stable=n-high[::-1].argmin(axis=0)
    assert np.all(stable>=first)
    threshold_crossings=(high[1:]!=high[:-1]).sum(axis=0)
    return np.column_stack([peak,first*dt,stable*dt,threshold_crossings])


def read(d):
    with (d/'modulator-lines.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==36
    return rows


def cases(d):
    cases=[]
    keys=[]
    for row in read(d):
        phase=row['Phase']
        kind=row['Line']
        z=float(row['Z_ohm'])
        delay=float(row['Flight_ns'])
        if kind=='clock':
            # 244 buffer output into modulator. Include source, package
            # and contact uncertainty with the upper load case.
            drives=[5.,8.,18.,34.]
            loads=[4.,8.]
            series=(33.,39.,40.2,41.2,42.2,43.,47.)
        else:
            # 4 mA at 0.4 V bounds the static voltage drop only. No
            # current clamp, pad capacitance or track loss in this model.
            drives=[8.,22.,35.,61.,100.]
            loads=[5.,12.]
            series=(22.,27.,33.,36.,39.)
        for r in series:
            for drive in drives:
                domain='outer' if kind=='data' and drive in (8.,100.) else 'estimate'
                for load in loads:
                    for rise in (.4,2.):
                        for factor in (.99,1.01):
                            cases.append([r*factor,drive,load,rise,z,delay])
                            keys.append([phase,kind,row['Case'],r,domain])
    return keys,cases


def spice_spot(d,candidates):
    """Compare the boundary equations with ngspice's T transmission-line primitive."""
    work=d/'edge-spot'
    work.mkdir(parents=True,exist_ok=True)
    lines=['RevB-H independent lossless-line check, V, SI']
    nodes=[]
    for i,(r,driver,cl,rise,z,t) in enumerate(candidates):
        nodes.append(f'v(rx{i})')
        lines += [
            f'Vin{i} v{i} 0 PULSE(0 {VDD} 2n {rise}n {rise}n 50n 100n)',
            f'Rs{i} v{i} tx{i} {r+driver}',
            f'Tlink{i} tx{i} 0 rx{i} 0 Z0={z} TD={t}n',
            f'Cinput{i} rx{i} 0 {cl}p']
    lines+=['.options method=gear maxord=2 reltol=1e-6 trtol=1',
            '.tran 0.002n 22n 0n 0.002n','.control','set wr_singlescale','run',
            'wrdata sample.dat '+' '.join(nodes),'quit','.endc','.end']
    (work/'check.cir').write_text('\n'.join(lines)+'\n')
    (work/'sample.dat').unlink(missing_ok=True)
    with (work/'run.log').open('w') as f:
        subprocess.run(['ngspice','-n','-b','check.cir'],stdout=f,stderr=subprocess.STDOUT,
                       cwd=work,check=True,timeout=60)
    p=np.loadtxt(work/'sample.dat')
    assert p[-1,0]>21.999e-9
    err=[]
    for i,(r,driver,cl,rise,z,t) in enumerate(candidates):
        dt,v=response(np.array([z]),t,cl,driver+r,rise,sub=288)
        x=np.arange(len(v))*dt[0]
        keep=x<=19.999
        ref=np.interp(x[keep],p[:,0]*1e9-2,p[:,i+1])
        err.append(np.max(np.abs(v[keep,0]-ref)))
    print('ngspice worst pointwise difference V',max(err))
    assert max(err)<.005,err


def run(d):
    print('Matched ramp analytic error V',hand(),flush=True)
    keys,allcases=cases(d)
    spice_spot(d,[allcases[i] for i in (0,31,711,len(allcases)-1)])
    outputs=[]
    # Narrow delay ranges keep the history buffer small. Check each
    # time step against the same circuit with twice the resolution.
    groups=sorted(range(len(allcases)),key=lambda i:allcases[i][-1])
    maxdiff=np.zeros(3)
    for off in range(0,len(groups),144):
        ix=groups[off:off+144]
        chunk=[allcases[i] for i in ix]
        a=wave_stats(chunk,72)
        b=wave_stats(chunk,144)
        maxdiff=np.maximum(maxdiff,np.abs(a[:,:3]-b[:,:3]).max(axis=0))
        outputs.extend([*keys[i],*allcases[i],*(round(x,6) for x in row[:3]),int(row[3])]
                       for i,row in zip(ix,b))
    print('Time refinement max absolute difference, V ns ns',maxdiff)
    table(d/'edge-study.csv','Phase Path Case Nominal_ohm Domain Actual_ohm Drive_ohm Load_pF Rise_ns Z_ohm Transit_ns Peak_V First_ns Stable_ns ThresholdCrossings',
          sorted(outputs))
    for path in ['clock','data']:
        for r in sorted({row[3] for row in outputs if row[1]==path}):
            window=[row for row in outputs if row[1]==path and row[3]==r and row[4]=='estimate']
            print(path,r,len(window),'peak V',max(x[-4] for x in window),
                  'latest stable ns',max(x[-2] for x in window),'multiple crossings',sum(x[-1]>1 for x in window))
    assert maxdiff[0]<.003 and maxdiff[1]<.03 and maxdiff[2]<.03,maxdiff
    clock=[row for row in outputs if row[1]=='clock' and row[3]==40.2]
    data=[row for row in outputs if row[1]=='data' and row[3]==33. and row[4]=='estimate']
    assert len(clock)==576 and len(data)==432
    assert max(x[-4] for x in clock)<3.75 and max(x[-1] for x in clock)==1
    assert max(x[-4] for x in data)<3.45 and max(x[-2] for x in data)<7.
    assert max(x[-4] for x in outputs if x[1]=='clock' and x[3]==33.)>3.8


if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('name',nargs='?',default='physical')
    args=q.parse_args()
    run(OUT/args.name)
