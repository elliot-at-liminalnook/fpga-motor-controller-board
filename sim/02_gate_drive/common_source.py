"""Split the extracted M2B loop between drain and shared source paths."""
import argparse
import csv
from pathlib import Path
import subprocess
import tempfile
import numpy as np
import dual as d
import charge_curve as charge
from extracted import read_cases


def deck(rl,bus,shared,step,method):
    _,r,l=rl
    assert 0<=2*shared<l
    # The total inductance is held fixed. No fitted package model.
    raw=d.NETLIST.format(name='source',ip=.55,in_=.1,vbus=bus,iload=60,vdrv=d.VGSH_TYP,
        ton=1e-8,toff=1e-8+24/36e6,lstray=(l-2*shared)*1e-9,cgs=d.M_CGS,cgd=d.M_CGD,
        cds=d.M_CDS,rg=d.RG_TYP,vth=d.VTH_TYP,kp=d.M_KP,dis=d.M_IS,istrong=d.ISTRONG,
        step=step*1e-9,tstop=1e-8+24/36e6+2.8e-6)
    raw=raw.replace('Lstr  bus  d1',f'Rcu bus x {r*1e-3}\nLstr  x  d1')
    raw=raw.replace('Rstr  bus  d1 1k','Rstr  bus  d1 1k\nRbleed1 gh ph 100k\nRbleed2 gl 0 100k')
    # Only move intrinsic nodes. Both driver returns remain at the external pins.
    connections={'M1':'M1 d1 ghi sh sh CHANNEL','M2':'M2 ph gli sl sl CHANNEL',
                 'D1':'D1 sh d1 BODY','D2':'D2 sl ph BODY',
                 'Cgs1':f'Cgs1 ghi sh {d.M_CGS}','Cgs2':f'Cgs2 gli sl {d.M_CGS}',
                 'Cgd1':charge.capacitor('Cgd1','d1','ghi',charge.RSS),
                 'Cgd2':charge.capacitor('Cgd2','ph','gli',charge.RSS),
                 'Cds1':charge.capacitor('Cds1','d1','sh',charge.OSS-charge.RSS),
                 'Cds2':charge.capacitor('Cds2','ph','sl',charge.OSS-charge.RSS)}
    lines=[]
    for line in raw.split('.save')[0].splitlines():
        lines.append(connections.pop(line.split()[0],line) if line.strip() else '')
    assert not connections
    for side,node in [('h','ph'),('l','0')]:
        elem=f'L{side} s{side} {node} {shared}n' if shared else f'V{side} s{side} {node} 0'
        lines.append(elem)
    if method.startswith('ramp'):
        # Bound current slew at both edges. Keep the commanded width
        # between midpoints and the original drive compliance.
        ramp="(.5*(tanh((time-{ton})/.5n)-tanh((time-{toff})/.5n)))"
        driver,=[s for s in lines if s.startswith('Bdrv ')]
        on,off=driver.split(' ? ')[1].split(' : ')
        lines[lines.index(driver)]=f'Bdrv ph gh I = {ramp}*({on})+(1-{ramp})*({off})'
        lines.append('.options itl4=200')
    if method.endswith('gear'):
        lines.append('.options method=gear maxord=2')
    vectors='v(d1) v(sh) v(ph) v(sl) v(ghi) v(gli) @m1[id] @m2[id] i(Lstr)'
    if shared:
        vectors+=' i(Lh) i(Ll)'
    lines.extend(['.save '+vectors,f'.tran {step}n {1e-8+24/36e6+2.8e-6} 0 {step}n',
                  '.control','run','set numdgt=16','set wr_singlescale','wrdata source.dat '+vectors,
                  '.endc','.end',''])
    return '\n'.join(lines)


def run(rl,bus,shared,step,method,folder):
    contents=deck(rl,bus,shared,step,method)
    key=f'{bus}-{shared}-{method}-{step}'
    (folder/f'{key}.cir').write_text(contents)
    with tempfile.TemporaryDirectory() as td:
        Path(td,'source.cir').write_text(contents)
        p=subprocess.run(['ngspice','-b','source.cir'],cwd=td,text=True,capture_output=True,timeout=20)
        if p.returncode or 'aborted' in (p.stderr+p.stdout).lower():
            raise RuntimeError(p.stderr.strip()[-240:])
        matrix=np.loadtxt(Path(td,'source.dat')).T
    t,drain,sh,ph,sl,ghi,gli,hi,lo,istr,*leads=matrix
    assert np.isfinite(matrix).all() and t[-1]>3.47e-6 and np.all(np.diff(t)>0)
    # Integrate the three individual branch voltages. Compare flux vs
    # inductance times current change over the entire waveform at every sample.
    _,r,l=rl
    checks=[(l-2*shared,bus-drain-r*.001*istr,istr)]
    if shared:
        checks.extend([(shared,sh-ph,leads[0]),(shared,sl,leads[1])])
    error=0.
    for nh,volts,amps in checks:
        flux=np.cumsum((volts[1:]+volts[:-1])*.5*np.diff(t))*1e9
        expected=nh*(amps[1:]-amps[0])
        error=max(error,abs(flux-expected).max()/abs(expected).max())
    def loss(v,i):
        return np.trapezoid(np.maximum(v*i,0.),t)*1e6
    return dict(case=key,bus_V=bus,shared_nH=shared,drain_nH=l-2*shared,step_ns=step,method=method,
                high_V=(drain-sh).max(),low_V=(ph-sl).max(),phase_V=ph.max(),high_gate_V=(ghi-sh).max(),
                low_gate_V=(gli-sl).max(),min_low_gate_V=(gli-sl).min(),high_uJ=loss(drain-sh,hi),
                low_uJ=loss(ph-sl,lo),peak_A=istr.max(),flux_error=error)


def study(root,folder):
    folder.mkdir(exist_ok=True)
    sha,loops=read_cases([root/'full-set.csv'])
    key=max(loops,key=lambda k:loops[k][-1])
    assert key[0]=='M2B'
    rl=loops[key]
    with (root/'nonlinear/width.csv').open() as stream:
        base,=[r for r in csv.DictReader(stream) if (r['clocks'],r['current_A'],r['source_A'])==('24','60','0.55')]
    assert base['sha256']==sha
    with (folder/'results.csv').open('w') as stream:
        writer=None
        missing=[]
        for bus in [60.3,50.4]:
            for shared,finite in [(0,False)]+[(x,True) for x in [0,.5,1,2,4]]:
                methods=([('ramp',.2),('ramp-gear',.2),('ramp',.125)] if finite else
                         [('trap',.2),('trap',.15),('gear',.2)])
                for method,step in methods:
                    try:
                        a,b=[run(rl,bus,shared,h,method,folder) for h in (step,step/2)]
                    except (RuntimeError,subprocess.TimeoutExpired) as e:
                        print('aborted',bus,shared,method,step,str(e)[:220],flush=True)
                        continue
                    if not shared and bus==60.3 and not method.startswith('ramp'):
                        assert abs(b['low_V']-float(base['phase_peak_V']))<.2
                        assert abs(b['high_V']-float(base['peak_VDS_V']))<.2
                    peak=max(abs(a[k]-b[k]) for k in ('low_V','high_V','high_gate_V','low_gate_V','min_low_gate_V'))
                    energy=max(abs(a[k]-b[k]) for k in ('high_uJ','low_uJ'))
                    b.update(sha256=sha,loop=key[0],R_mOhm=rl[1],L_nH=rl[2],step_error_V=peak,
                             step_error_uJ=energy,coarse_flux_error=a['flux_error'])
                    passed=peak<=.2 and energy<=2 and max(a['flux_error'],b['flux_error'])<=.01
                    b['paired']=passed
                    if writer is None:
                        writer=csv.DictWriter(stream,fieldnames=b)
                        writer.writeheader()
                    writer.writerow(b)
                    stream.flush()
                    print(b['case'],round(b['high_V'],2),round(b['low_V'],2),round(b['low_gate_V'],2),
                          'errors',peak,energy,b['flux_error'],passed,flush=True)
                    if passed:
                        break
                else:
                    missing.append((bus,shared,finite))
        if missing:
            raise SystemExit(f'Unresolved {missing}')
    print('Numerical tests complete. Voltage HOLD remains.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('folder',type=Path)
    a=cli.parse_args()
    study(a.root,a.folder)
