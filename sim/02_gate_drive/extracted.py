#!/usr/bin/env python3
"""Bridge commutation screen. Exit 1 on a rating violation, 2 on bad input."""
import argparse
import csv
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

import dual as d


def read_cases(tables):
    digest=hashlib.sha256((d.ROOT/'board/dual/kicad/dual.kicad_pcb').read_bytes()).hexdigest()
    cases={}
    for file in tables:
        with file.open() as f:
            for r in csv.DictReader(f):
                if digest!=r['sha256']:
                    raise ValueError('stale extraction '+str(file))
                if r['loop'].startswith('brake'):
                    continue  # different driver, see brake study
                name=(r['loop'], int(r['split']), float(r['margin_mm']),
                      float(r['height_mm']), float(r['equivalent_radius_mm']))
                assert float(r['closure_A_mm']) < 2e-5
                assert float(r['solver_residual']) < 1e-7
                pitch=float(r['h_mm'])
                if name not in cases or pitch<cases[name][0]:
                    cases[name]=pitch,float(r['R_mOhm']),float(r['L_nH'])
    if {k[0] for k in cases} != {'M'+m+p for m in '12' for p in 'ABC'}:
        raise ValueError('expected six bridges')
    return digest,cases


def pulse(label,rl,gate,volts,amps,step=1.,save=None):
    h,r,l=rl
    source=d.IDRIVEP[d.DRIVER_WORDS[1]>>4&15]/1000
    result=d.simulate('commutation',source,gate/1000,volts,amps,True,l*1e-9,r*1e-3,step,save)
    # Only turn-off tested. Gate starts charged, so the source-current
    # parameter has no effect except on the default time step.
    v=result['vds']
    t=result['t']
    hand_mhz=1e-6/(2*math.pi*math.sqrt(l*1e-9*(d.HI_CDS+d.HI_CGD)))
    peaks=find_peaks(v,prominence=.3)[0]
    rings=t[peaks[peaks>=v.argmax()]]
    mhz=1e-6/np.median(np.diff(rings[-5:])) if len(rings)>=3 else None
    row=dict(case=label,h_mm=h,R_mOhm=r,L_nH=l,sink_mA=gate,bus_V=volts,current_A=amps,
             step_scale=step,peak_V=v.max(),room_V=d.V_RATED-v.max(),
             LC_MHz=hand_mhz,ring_MHz=mhz)
    return row,((t-result['toff'])*1e9,v)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('tables',type=Path,nargs='+')
    parser.add_argument('--eddy',type=Path,nargs='+',default=[])
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    digest,cases=read_cases(args.tables)
    configured=d.IDRIVEN[d.DRIVER_WORDS[1]&15]
    assert configured==d.IDRIVEN[d.DRIVER_WORDS[2]&15]
    baseline=(0,0,10.)
    table={'baseline':baseline}
    for (loop,split,margin,height,radius),rl in cases.items():
        table[f'{loop}_s{split}_crop{margin:g}_z{height:g}_a{radius:g}']=rl
    worst=max(table,key=lambda k:table[k][2])
    rows=[]
    fig,axes=d.plt.subplots(2,1,figsize=(9,6),constrained_layout=True)
    ref='M1B_s0_crop12_z1_a0.6'
    for label,rl in table.items():
        row,_=pulse(label,rl,configured,d.V_TRIP,80)
        rows.append(row)
        print(label,round(row['peak_V'],2),'V at trip')
    checks=[]
    for label in dict.fromkeys(['baseline',ref,worst]):
        rl=table[label]
        for gate in (300,200,100):
            for volts in (d.V_FULL,d.V_TRIP):
                for amps in (30,60,80):
                    row,wave=pulse(label,rl,gate,volts,amps)
                    if (gate,volts,amps)!=(configured,d.V_TRIP,80):
                        rows.append(row)
                    if volts!=d.V_TRIP or amps!=60:
                        continue
                    refined,_=pulse(label,rl,gate,volts,amps,.5,
                                    args.out/f'{label}_{gate}mA.cir')
                    rows.append(refined)
                    checks.append(abs(row['peak_V']-refined['peak_V'])<.1)
                    print(label,gate,'mA 60 A',round(row['peak_V'],2),'V, dt/2',
                          round(refined['peak_V'],2),'V, ring',row['ring_MHz'],'MHz')
                    if gate==300:
                        axes[0].plot(*wave,label=f'{label} ({rl[2]:.1f} nH)')
                        checks.append(row['ring_MHz'] is not None and
                                      abs(row['ring_MHz']/row['LC_MHz']-1)<.2)
                    if label==worst:
                        axes[1].plot(*wave,label=f'{gate} mA')
    # The closed-loop short to pack negative reached about 150 A
    # before shutdown. Sweep that fault, and a deliberately assumed
    # +/-20 percent drive sensitivity. The vendor gives typical values.
    # Each projected AC pair is a separate equivalent circuit; none
    # represents the whole transient spectrum.
    corners={k:table[k] for k in ('baseline',ref,worst)}
    for path in args.eddy:
        with path.open() as f:
            for row in csv.DictReader(f):
                assert row['sha256']==digest and float(row['residual'])<1e-6
                name=f"{path.stem}_{row['loop']}_{row['f_MHz']}MHz"
                pitch=float(row['h_mm'])
                if name not in corners or pitch<corners[name][0]:
                    corners[name]=pitch,float(row['R_mOhm']),float(row['L_nH'])
    for name,rl in corners.items():
        for drive in (.8,1.,1.2):
            gate=round(configured*drive)
            for current in (60,80,150):
                for voltage in (d.V_FULL,d.V_TRIP):
                    if name in table and drive==1 and current<=80:
                        continue
                    row,_=pulse(name,rl,gate,voltage,current)
                    rows.append(row)
                    if current==150 and voltage==d.V_TRIP and drive==1:
                        verify,_=pulse(name,rl,gate,voltage,current,.5,args.out/f'{name}_short.cir')
                        rows.append(verify)
                        checks.append(abs(row['peak_V']-verify['peak_V'])<.1)
                        print(name,'150 A short at trip',round(row['peak_V'],2),'V')
    for ax,title in zip(axes,['Layout sensitivity at 300 mA',f'Turn-off current at {worst}']):
        ax.axhline(d.V_RATED,ls='--',c='firebrick',lw=1)
        ax.set(xlim=(0,850),ylabel='Drain to source (V)',title=title)
        ax.legend(fontsize=8,loc='lower right')
    axes[1].set_xlabel('Time after turn-off command (ns)')
    fig.suptitle(f'{digest[:12]}   •   60 A at {d.V_TRIP:g} V   •   avalanche omitted')
    fig.savefig(args.out/'commutation.png',dpi=160)
    with (args.out/'commutation.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=[*rows[0],'sha256'])
        writer.writeheader()
        writer.writerows(dict(row,sha256=digest) for row in rows)
    if not all(checks):
        raise ArithmeticError(f'check peak tolerance 0.1 V and LC frequency tolerance 20%: {checks}')
    for g in (300,200,100):
        print(g,'mA, highest sampled peak',max(x['peak_V'] for x in rows if x['sink_mA']==g))
    for current in (60,80,150):
        for drive in (.8,1.,1.2):
            gate=round(configured*drive)
            sample=[row for row in rows if row['sink_mA']==gate and row['current_A']==current]
            peak=max(sample,key=lambda row:row['peak_V'])
            print(current,'A',gate,'mA',peak['case'],round(peak['peak_V'],2),'V highest')
    over=[x for x in rows if x['sink_mA'] in (configured,round(configured*.8),round(configured*1.2)) and x['room_V']<=0]
    if over:
        print('HOLD',len(over),'cases exceed the rating including short and sensitivity cases')
        return 1
    print('Screen passed at configured gate sink. Verify on hardware before release.')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
