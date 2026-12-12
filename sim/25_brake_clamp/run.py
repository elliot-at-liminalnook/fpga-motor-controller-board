#!/usr/bin/env python3
"""DC link and two independent resistor branches. See BRAKING.md and the
source log. Fail for missing parts, altered polarity or inadequate margins."""
from pathlib import Path
import csv
import argparse
import itertools
import math
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / 'board/dual'))
import circuit

cli=argparse.ArgumentParser()
cli.add_argument("--table",type=Path,help="write the full input and output matrix")
args_cli=cli.parse_args()
bad = []
def check(ok, message):
    if not ok: bad.append(message)
    print((' PASS ' if ok else ' FAIL ') + message)

parts = [p for p in circuit.PARTS if p[0]=='brake']
def match(value, pins, footprint=None):
    return sum(p[3]==value and p[5]==pins and (footprint is None or p[4]==footprint) for p in parts)
check(match('UCC27524DR',dict(zip('12345678',
    ['DUMP_EN','DUMP_A','GND','DUMP_B','DUMP_DRV_B','+12V','DUMP_DRV_A','DUMP_EN'])))==1, 'non-inverting driver and common enable divider')
check(match('LM2903BIDR',dict(zip('12345678',
    ['DUMP_A','DUMP_REF','DUMP_IN_A','GND','DUMP_IN_B','DUMP_REF','DUMP_B','+12V'])))==1, 'both comparator channels including input polarity')
check(match('LM4040C25QDBZR',{'1':'DUMP_REF','2':'GND','3':'GND'})==1, '2.5 V shunt reference including package pin 3')
def link(value,a,b):
    return match(value,{'1':a,'2':b}) + match(value,{'1':b,'2':a})
check(link('12k','+12V','DUMP_REF')==1 and link('10k','+12V','DUMP_EN')==1 and link('3.3k','DUMP_EN','GND')==1, 'reference and enable bias')
for branch in 'AB':
    sw,gate,out,sense,mid,drv = ['DUMP_'+s+branch for s in ('SW_','G_','','IN_','MID_','DRV_')]
    check(match('IPB027N10N5',{'1':gate,'2':sw,'3':'GND'})==1 and
          match('IPB027N10N5',{'1':sw,'2':'VBUS','3':sw})==1,
          f'{branch} low-side switch and recirculation diode')
    check(all(match(f'BRAKE {branch} {p}',{'1':n},circuit.FP['battery'])==1 for p,n in [('+','VBUS'),('-',sw)]),
          f'{branch} resistor to bus and drain only, M5 terminals')
    check(all(link(*row)==1 for row in [('105k 0.1%','VBUS',mid),('105k 0.1%',mid,sense),('10k 0.1%',sense,'GND'),
          ('1.21M',sense,out),('100p 50V C0G',sense,'GND'),('4.7k','+12V',out),('39',drv,gate),('10k',gate,'GND')]),
          f'{branch} divider, feedback, driver and gate resistors')
if bad:
    sys.exit('Cannot claim a brake simulation for this schematic.')

check(circuit.BRAKE==dict(external_ohm=.9,tolerance=.05,lead_H=1.e-6,delay_s=5.e-6),
      'external resistor, loop inductance and control path allowance')
# 0.1% dividers, 1% feedback, 39 mV reference error, 4 mV offset,
# 50 nA through ~9.5 k equivalent (<0.5 mV). Allow 5 mV ground error.
def threshold(top,bottom,feedback,sense,output):
    return sense*(1 + top/bottom + top/feedback) - output*top/feedback
on,off,hys=[],[],[]
for a,b,c,d,e,f,g in itertools.product((-1,1),repeat=7):
    args=(210e3*(1+.001*a),10e3*(1+.001*b),1.21e6*(1+.01*c),2.5+.039*d+.0095*e)
    high=threshold(*args,.275+.275*f)
    low=threshold(*args,11.7+.99*g)
    on.append(high); off.append(low); hys.append(high-low)
print(f' Thresholds over 128 corners including 5 mV assumed noise: rising {min(on):.2f}–{max(on):.2f} V, falling {min(off):.2f}–{max(off):.2f} V')
check(min(off)>50.4 and max(on)<58.2 and min(hys)>1.65,
      'above pack and below earliest static trip even with tolerances')
check(abs(threshold(210,10,1210,2.5,.11)-55.415)<.002 and
      abs(threshold(210,10,1210,2.5,11.55)-53.429)<.002, 'nominal 55.415 V on, 53.429 V off within 2 mV')
check(.08<(11.4-2.539)/12.12 and (12.69-2.461)/11.88<1 and 12.69/4.653<4,
      'reference current within 0.08–1 mA, output sinks less than 4 mA')
check(11.4*3.267/(10.1+3.267)>2.3 and .55<.8 and 11.4*80/(80+4.747)>10.71,
      'assumed 80 kΩ minimum input pull-down. Verify output swing, drive and startup')
peak_r=64.4/.855
check(peak_r<85 and abs(55**2/.9-3361.111)<1, 'per branch 55² / 0.9 = 3361 W. 64.4 V / 0.855 Ω < 76 A. Hot terminal limits open.')

# Run one compiled simulation for all scenarios. Same oscillator and 7-pole-pair
# reference as sim/21_faults. No TVS. 1 mF-class bulk alone in the model.
cases={}
def add(name, **kw):
    data=dict(speed=19040,seconds=.01,step=1e-7,flux=1.,charge=0.,initial=0.,cap=1.4e-3,esr=.022/14,
              upper=55.415,lower=53.429,r=.9,l=1e-6,delay=5e-6,angle=0.,offset=0.,good=2,driven=1)
    # Keep the two hysteresis windows, losses and line dynamics independent.
    first = tuple(data)
    other = ("upper","lower","r","l","delay")
    assert set(kw) <= set(first) | {k+"B" for k in other}
    data.update((k,kw[k]) for k in first if k in kw)
    for k in other:
        data[k+"B"] = kw.get(k+"B",data[k])
    assert name not in cases
    cases[name]=data
add('open all',good=0)
add('two branches')
add('one branch',good=1)
add('forced load',speed=21980)
add('long coast',initial=60,seconds=.95,driven=0)
add('plateau',initial=60,seconds=1.25,driven=0)
add('coasting',initial=60,seconds=.13,driven=0)
add('coast fine',initial=60,seconds=.13,driven=0,step=5e-8)
add('60 A both',charge=2*36.5)
add('110 A stress',charge=110)
add('one lost',charge=73,good=1)
add('both lost',charge=73,good=0)
add('nominal limit',speed=15660,good=0)
add('no chopper fault',speed=15660,good=0,flux=1.06,initial=60)
# 50% extra ESR, 5 us assumed propagation delay, power path R and C bounds.
for speed,good,c,r,field,angle,offset in itertools.product([15660,19040],[0,1,2],[.8,1.2],[.855,.945],[1,1.06],[0.,math.pi/6],[0.,math.pi/6]):
    add(f'corner{len(cases)}',speed=speed,good=good,cap=.0014*c,esr=.00275,r=r,flux=field,
        angle=angle,offset=offset,initial=60,upper=max(on),lower=max(off),seconds=.004)
# Compare old delay and adverse delays with the same motor and cap corners.
for delay,good,angle,offset in itertools.product([3e-6,6e-6,8e-6],[1,2],[0.,math.pi/6],[0.,math.pi/6]):
    add(f'corner{len(cases)}',speed=19040,good=good,cap=.00112,esr=.00275,r=.945,flux=1.06,
        angle=angle,offset=offset,initial=60,upper=max(on),lower=max(off),seconds=.004,delay=delay)
for ohms in [.9, .91, 1., 1.2]:
    for c,angle,offset in itertools.product([.8,1.2],[0.,math.pi/6],[0.,math.pi/6]):
        add(f'trial{len(cases)}',speed=19040,good=1,cap=.0014*c,esr=.00275,r=ohms*1.05,flux=1.06,
            angle=angle,offset=offset,initial=60,upper=max(on),lower=max(off),seconds=.004)
for current,good,cap,r,delay in itertools.product([73.,110.],[0,1,2],[.8,1.2],[.855,.945],[3e-6,5e-6,6e-6,8e-6]):
    add(f'active{len(cases)}',charge=current,good=good,cap=.0014*cap,esr=.00275,r=r,
        upper=max(on),lower=max(off),seconds=.004,delay=delay)
for induct,source in itertools.product([.1,1,5,20,100],[0.,110.]):
    add(f'line{len(cases)}',l=induct*1e-6,charge=source,upper=max(on),lower=max(off),
        cap=1.12e-3,esr=.00275,r=.945,initial=60,flux=1.06,delay=6e-6)
# TE +/-5% and +/-400 ppm/K over an assumed 100 K. Static opens
# precede braking. No model for arcing, shared returns or part self-heating.
cold=.9*.95*.96
hot=.9*1.05*1.04
banks={"low pair":(cold,cold),"high pair":(hot,hot),"mismatch":(cold,hot),
       "A element open":(hot*2,hot),"B element open":(hot*1.5,hot),
       "A open plus channel lost":(hot*2,None),"B open plus channel lost":(hot*1.5,None),
       "sole high":(hot,None)}
groups={}
for bank,(ra,rb) in banks.items():
    for speed,charge,wire,skew in itertools.product((15660,19040),(0,73,110),(1,5,20),(-1,0,1)):
        if charge and speed!=15660: continue
        key=f"bank {len(groups)}"
        groups[key]=bank
        def window(early):
            return (min(on),min(off),3e-6) if early else (max(on),max(off),8e-6)
        ua,da,ta=window(skew<0)
        ub,db,tb=window(skew>0)
        add(key,speed=speed,charge=charge,flux=1.06,initial=60,cap=.00112,esr=.00275,
            r=ra,rB=rb or hot,good=1 if rb is None else 2,l=wire*1e-6,lB=1e-6,
            upper=ua,lower=da,delay=ta,upperB=ub,lowerB=db,delayB=tb,seconds=.004)
for tag,step in (("coarse",100e-9),("fine",50e-9)):
    add("mismatch "+tag,speed=19040,flux=1.06,cap=.00112,esr=.00275,
        r=cold,rB=hot,l=5e-6,lB=1e-6,upper=min(on),lower=min(off),upperB=max(on),
        lowerB=max(off),delay=3e-6,delayB=8e-6,initial=60,step=step,seconds=.004)
add("swapped",speed=19040,flux=1.06,cap=.00112,esr=.00275,
    r=hot,rB=cold,l=1e-6,lB=5e-6,upper=max(on),lower=max(off),upperB=min(on),
    lowerB=min(off),delay=8e-6,delayB=3e-6,initial=60,step=100e-9,seconds=.004)
with tempfile.TemporaryDirectory() as td:
    exe = str(Path(td)/'clamp')
    subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(here/'clamp.cpp'),'-o',exe],check=True)
    data=''.join(' '.join(map(str,row.values()))+'\n' for row in cases.values())
    rows=subprocess.run([exe],input=data,capture_output=True,text=True,check=True).stdout.splitlines()
keys='peak low final speed dc winding branch ea eb switch diode hz error drive trip branchB switchB diodeB hzB'.split()
result={name:dict(zip(keys,map(float,row.split()),strict=True)) for name,row in zip(cases,rows,strict=True)}
print(f' {len(cases)} simulations. Peak V, peak A from both bridges, A each resistor max, J in A/B, Hz and trip')
for name,x in result.items():
    if not name.startswith(('corner','active','trial','line','bank ')):
        print(f" {name:18s} {x['peak']:5.2f} {x['dc']:6.2f} {x['branch']:6.2f} {x['ea']:7.3f}/{x['eb']:7.3f} {x['hz']:6.0f} {int(x['trip'])}")
a,b=result['coasting'],result['coast fine']
print(f" Coasting: {a['speed']:.0f} rpm after 130 ms, one switch {a['switch']:.3f} J conduction, its diode {a['diode']:.3f} J. Balance error {a['error']:.3f} J.")
check(abs(a['peak']-b['peak'])<.1 and abs(a['ea']/b['ea']-1)<.01 and abs(a['error'])<1,
      'halving 100 ns step changes peak <0.1 V, branch energy <1%, total energy mismatch <1 J')
start=2*.5*.0001*(19040*math.pi/30)**2
# A passive chopper ceases to brake when the diodes can no longer recharge
# the bus to its upper threshold. Test the residual speed and retained energy.
plateau=(55.415+1.4)/(8.27/270/1.5*math.sqrt(3)*math.pi/30)
print(" 950 ms and 1250 ms speeds:", result["long coast"]["speed"], result["plateau"]["speed"])
release=start*(1-(a["speed"]/19040)**2)
check(abs(start-397.56)<.1 and .85*release<a['ea']+a['eb']<release and
      abs(a['speed']/plateau-1)<.04 and abs(result['plateau']['speed']-result['long coast']['speed'])<5,
      f'initial {start:.2f} J. Coast approaches open-bridge estimate {plateau:.0f} rpm within 4%, <5 rpm change over the last 300 ms. Passive braking ends while still turning')
for speed,name in [(15660,'nominal limit'),(19040,'open all')]:
    line=(8.27/270/1.5)*speed*math.pi/30*math.sqrt(3)-1.4
    check(abs(result[name]['peak']-line)<.5,f'open diode bridge at {speed} rpm vs line peak minus two diode drops {line:.2f} V ±0.5 V')
hand=(1.654*(8.27/270/1.5)*19040*math.pi/30-1.4-54.4)/(3*7*19040*math.pi/30*16e-6/math.pi+2*.0422)
watts=result['two branches']['ea']/.01
check(abs(watts/(hand*54.4)-1)<.3,f'one branch, {watts:.0f} W vs continuous rectifier estimate {hand*54.4:.0f} W ±30%')
for speed in [15660,19040]:
    for good in [0,1,2]:
        sub=[x for name,x in result.items() if name.startswith('corner') and cases[name]['speed']==speed and cases[name]['good']==good]
        peak=max(x['peak'] for x in sub)
        print(f" {speed} rpm, {good} working. Worst {peak:.2f} V, winding {max(x['winding'] for x in sub):.1f} A, branch {max(x['branch'] for x in sub):.1f} A.")
        if speed==15660 or good>=1:
            check(peak<64.4,'under earliest TVS conduction at the candidate speed or with at least one branch')
        elif good==0:
            check(peak>64.4,'control case reproduces unacceptable high-speed voltage with both branches open')
for ohms in [.9,.91,1.,1.2]:
    sub=[x for name,x in result.items() if name.startswith('trial') and cases[name]['r']==ohms*1.05]
    print(f" Single branch comparison {ohms} ohm +5%, 19040 rpm, max {max(x['peak'] for x in sub):.2f} V.")
for name,row in cases.items():
    if name.startswith("line"):
        x=result[name]
        print(f" L {row['l']*1e6:.1f} µH drive {row['charge']:.0f} A. Peak {x['peak']:.2f} V, freewheel {x['diode']:.3f} J, trip {int(x['trip'])}.")
for good in (0,1,2):
    sub=[x for name,x in result.items() if name.startswith('active') and cases[name]['good']==good]
    check(max(x['peak'] for x in sub)<60.3,
          f"active, {good} working, early-trip model. Worst {max(x['peak'] for x in sub):.2f} V and {sum(x['trip'] for x in sub):.0f} trips of {len(sub)}")
check(not result['60 A both']['trip'] and result['one lost']['trip'] and result['both lost']['trip'],
      '73 A injection fits both branches, a lost branch demands independent trip')
# Qsw screening allowance per edge from lesson 23. Use 3 and 5 V as
# assumed plateau extremes and bound the drive impedance as a resistor.
# UCC27524 p7 and section 7.3.4. Dynamic impedance needs measurement.
t_on=47e-9*(39*1.12+8.5+1.8)/(11.4-5.)
t_off=47e-9*(39*1.12+1.1+1.8)/3.
print(f' Edge overlap allowances on {t_on*1e6:.3f} us, off {t_off*1e6:.3f} us')
for name in ['two branches','coasting','60 A both','110 A stress']:
    x=result[name]
    # Charge both edges at the peak current, even though the lead
    # should start with lower current after time spent freewheeling.
    power=.5*x['peak']*x['branch']*(t_on+t_off)*x['hz']
    print(f" {name} per switch overlap screen {power:.2f} W, {power*cases[name]['seconds']:.3f} J extra")
check(max(x['hz'] for x in result.values())<25000,'driver switching frequency below 25 kHz budget in these cases')
check(max(x['branch'] for x in result.values())<85,'terminal current below room temperature limit')
if args_cli.table:
    with args_cli.table.open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["case","bank",*next(iter(cases.values())),"peak","low","final","end_rpm",*keys[4:]])
        for name,case in cases.items():
            writer.writerow([name,groups.get(name,""),*case.values(),*result[name].values()])
a,b=result["mismatch coarse"],result["mismatch fine"]
other=result["swapped"]
check(all(abs(a[k]-other[j])<.0001 for k,j in (("ea","eb"),("eb","ea"),("peak","peak"),
      ("branch","branchB"),("diode","diodeB"))), "branch exchange preserves bus and exchanges currents and energies")
check(abs(a["peak"]-b["peak"])<.1 and abs(a["ea"]-b["ea"])<.01*max(.1,b["ea"])
      and abs(a["eb"]-b["eb"])<.01*max(.1,b["eb"]),
      "unequal banks, half step changes peak <0.1 V and energy <1% (1 mJ floor)")
print(f" Resistance range {cold:.4f} to {hot:.4f} ohm excluding wiring. Independent branch corners.")
for bank in banks:
    for speed in (15660,19040):
        selected=[(cases[k],result[k]) for k,v in groups.items() if v==bank and cases[k]["speed"]==speed]
        peak=max(x["peak"] for row,x in selected)
        nominal=max(x["peak"] for row,x in selected if row["l"]<=1e-6)
        amp=max(max(x["branch"],x["branchB"]) for _,x in selected)
        power=max(max(x["ea"],x["eb"])/row["seconds"] for row,x in selected)
        err=max(abs(x["error"]) for _,x in selected)
        check(err<.5 and (speed>15660 or nominal<64.4),
              f"{bank}, {speed} rpm, 1 µH {nominal:.2f} V, through 20 µH {peak:.2f} V, "
              f"{amp:.1f} A max, hottest bank {power:.0f} W over 4 ms, balance {err:.4f} J")
        if peak>=64.4:
            print(" HOLD above earliest TVS conduction",bank,speed)
# A permanently shorted switch on a full pack will not reliably open F1.
short=50.4/cold
check(short<80 and short*50.4>2600,
      f'short control case {short:.1f} A, {short*50.4:.0f} W in a single resistor. Fuse alone cannot clear this.')
print(' HOLD Shorted switch, loss of bias, external drive, resistor pulse data, ground offsets, parasitics, full-pack charge blocking and mechanical stop require independent controls and tests.')
sys.exit(bool(bad))
