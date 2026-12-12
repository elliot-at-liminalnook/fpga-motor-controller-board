#!/usr/bin/env python3
"""Turn-off of the two Rev A brake switches. See board/dual/BRAKING.md."""
import argparse
import csv
import hashlib
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'02_gate_drive'))
import dual as d


def edge(volt,amps,r,l,gate,output=.6,dt=.05,save=None):
    # TI UCC27524 p7, pulldown ROL 0.6 typ, 1.1 max at 50 mA.
    # Static Thevenin approximation. The high-side device has its gate
    # shorted to source. Its body diode commutates the lead current.
    text=f"""* brake turnoff {volt} V {amps} A
Vbus b 0 {volt}
Rloop b a {r}m
Lloop a drain {l}n
Ilead 0 sw {amps}
Dreturn sw drain body
Creturn sw drain {d.HI_CDS}
Dbody 0 sw body
Mlow sw gate 0 0 channel
Cgs gate 0 {d.M_CGS}
Cgd gate sw {d.HI_CGD}
Cds sw 0 {d.HI_CDS}
Rg gate pad {d.RG_TYP}
Roff pad 0 10k
Rgate pad pin {gate}
Rout pin source {output}
Vdrive source 0 pulse(12 0 5n 1n 1n 5u 10u)
.model channel NMOS(level=1 Vto={d.VTH_TYP} Kp={d.M_KP})
.model body D(Is={d.M_IS})
.options abstol=1n
.tran {dt}n 1800n 0 {dt}n
.control
run
wrdata edge.dat v(sw) v(gate) i(Lloop) v(pad,pin)
.endc
.end
"""
    if save:
        save.write_text(text)
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp)/'edge.cir').write_text(text)
        subprocess.run(['ngspice','-b','edge.cir'],cwd=tmp,capture_output=True,check=True,timeout=30)
        data=np.loadtxt(Path(tmp)/'edge.dat')
    t,v,g,i,drop=data[:,[0,1,3,5,7]].T
    assert t[-1]>=1.799e-6 and np.all(np.isfinite(data))
    # Initial near-zero on voltage. After commutation the full current
    # must flow back into the bus. Fall to 6 V independently via RC.
    t6=(t[np.nonzero(g<6)[0][0]]-5.5e-9)*1e9
    rc=(d.RG_TYP+gate+output)*d.CISS*math.log(2)*1e9
    peaks=find_peaks(v,prominence=.2)[0]
    peaks=peaks[peaks>=v.argmax()]
    ring=1e-6/np.median(np.diff(t[peaks[-6:]])) if len(peaks)>=3 else None
    lc=1e-6/(2*math.pi*math.sqrt(l*1e-9*d.COSS))
    assert abs(t6/rc-1)<.04 and abs(i[t>1.3e-6].mean()+amps)<.02*amps,(gate,t6,rc,i[t>1.3e-6].mean(),amps)
    if ring is not None:
        assert abs(ring/lc-1)<.2
    return dict(bus_V=volt,I_A=amps,gate_ohm=gate,driver_ohm=output,dt_ns=dt,
                peak_V=v.max(),RC_ns=rc,half_ns=t6,ring_MHz=ring,LC_MHz=lc,
                pulse_uJ=np.trapezoid(drop**2/gate,t)*1e6,peak_W=max(drop**2)/gate)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('loops',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--whole',type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    digest=hashlib.sha256((d.ROOT/'board/dual/kicad/dual.kicad_pcb').read_bytes()).hexdigest()
    with args.loops.open() as f:
        cases=[x for x in csv.DictReader(f) if x['loop'].startswith('brake')]
    if args.whole:
        with args.whole.open() as f:
            extra=[x for x in csv.DictReader(f) if x['loop'].startswith('brake')]
        assert {x['loop'] for x in extra}=={'brakeA','brakeB'}
        assert all(float(x['margin_mm'])==0 for x in extra)
        cases.extend(extra)
    assert {x['loop'] for x in cases}=={'brakeA','brakeB'}
    assert all(x['sha256']==digest for x in cases)
    actual={float(p[3]) for p in d.circuit.PARTS if p[7].startswith('brake ') and p[7].endswith('gate series')}
    assert len(actual)==1
    rows=[]
    for branch in ('brakeA','brakeB'):
        br=[x for x in cases if x['loop']==branch]
        best=min((x for x in br if float(x['height_mm'])==1 and float(x['margin_mm'])==12),
                 key=lambda x:float(x['h_mm']))
        worst=max(br,key=lambda x:float(x['L_nH']))
        for mode,x in [('nominal',best),('high_L',worst)]:
            r,l=float(x['R_mOhm']),float(x['L_nH'])
            for gate in sorted(actual | {4.7,10.,15.,22.,27.,33.,39.,47.}):
                for volt,amps in [(54.77,60.),(60.3,71.)]:
                    row=edge(volt,amps,r,l,gate)
                    rows.append(dict(branch=branch,case=mode,R_mOhm=r,L_nH=l,**row,sha256=digest))
                    if branch=='brakeA' and mode=='high_L' and amps==71:
                        refined=edge(volt,amps,r,l,gate,dt=.025,save=args.out/f'brake_{gate:g}.cir')
                        assert abs(row['peak_V']-refined['peak_V'])<.1
                        print(gate,'ohm,',round(row['peak_V'],2),'V, dt/2',round(refined['peak_V'],2))
        # Fast side of the turn-off screen. Reserve 12% of the
        # external resistance for tolerance and drift. 0.15 ohm is
        # a sensitivity point, not a guaranteed pulsed ROL bound.
        for gate in actual:
            x=worst
            r,l=float(x['R_mOhm']),float(x['L_nH'])
            # Include -5% initial tolerance and another -4% for a
            # 100 K change with the TE series. See EXTERNAL.md.
            for current in (76.,79.):
                row=edge(64.4,current,r,l,gate*.88,output=.15)
                rows.append(dict(branch=branch,case='stress',R_mOhm=r,L_nH=l,**row,sha256=digest))
                print(branch,'64.4 V at',current,'A, low gate R',round(row['peak_V'],2),'V')
    assert max(x['peak_V'] for x in rows if x['gate_ohm']==4.7)>d.V_RATED
    with (args.out/'brake-edge.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    if any((x['gate_ohm'] in actual or x['case']=='stress') and x['peak_V']>=d.V_RATED for x in rows):
        print('HOLD brake switch voltage at fitted resistance')
        return 1
    print('Screen passed. Verify switching losses, pulse rating, delay and transients.')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
