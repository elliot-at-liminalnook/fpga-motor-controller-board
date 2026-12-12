#!/usr/bin/env python3
"""Disarmed winding bias with a stationary connected motor. No switching.
INA240 SBOS662C p5 and p8 fig 7-14, V_S=5 V and 25 C. Digitized typical
curve only, no specified maximum at 3.3 V. IDSS sensitivity from
IPB027N10N5 p4, no leakage guarantee at actual VDS. See TRIP.md.
"""
from pathlib import Path
import sys
import tempfile
import subprocess
import itertools
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'board/dual'))
import circuit

def component(a,b):
    vals=[p[3] for p in circuit.PARTS if p[2]=="Device:R" and set(p[5].values())=={a,b}]
    assert len(vals)==1 and vals[0].endswith("k"), (a,b,vals)
    return float(vals[0][:-1])*1e3

for n in (1,2):
    m=f"M{n}_"
    high=component("VBUS",m+"BIAS_MID")
    low=component(m+"BIAS_MID",m+"PH_A")
    assert high==low==47000
    for k in "ABC":
        u=component(m+"MOT_"+k,m+"SENS_MID_"+k)+component(m+"SENS_MID_"+k,m+"SENS_"+k)
        d=component(m+"SENS_"+k,"GND")
        assert (u,d)==(82400,3300)
        assert any(p[2].endswith("Shunt_Kelvin") and {m+"MOT_"+k,m+"PH_"+k}<=set(p[5].values()) for p in circuit.PARTS)
pull=high+low
assert .5*60.3*1.01<75 and (60.3*.505)**2/(high*.99)<.05
print("PASS both phase A shunts biased, <20 mW per resistor at 60.3 V, one partner shorted would exceed the half-power budget")
# By hand the unloaded stationary winding is a 28.567k low side.
# For the loaded case bisect the monotone sum of currents, then
# compare to an independent nodal solve with finite winding resistance.
points=[(-4,-12),(0,-5),(2,1),(3,10),(5,17),(6,71),(12,90),(50,160),(80,220)]
pwl=','.join(f"{x},{y}u" for x,y in points)
def hand(bus,ib,leak,sh,short,highside,attached=True,r=pull):
    a,b=-4.,80.
    count=3 if attached else 1
    for _ in range(55):
        v=(a+b)/2
        i=(bus-v)/r+count*(leak-sh-2*ib*np.interp(v,*zip(*points)))*1e-6-count*v/(u+d)
        if short: i+=((bus if highside else 0)-v)/short
        if i>0: a=v
        else: b=v
    return (a+b)/2

cases=[]
for bus in (24.,36.,50.4,60.3):
    for ib in (0.,1.,2.,4.):
        cases.append((bus,ib,0,0,0,False))
    for upper,leak,sh in itertools.product([False,True],[-100,100],[-10,10]):
        cases.append((bus,2,leak,sh,.001,upper))
    assert abs(hand(bus,0,0,0,0,False)-bus*85700/(85700+3*94000))<1e-6
    assert abs(hand(bus,0,0,0,0,False,False)-bus*85700/179700)<1e-6
    assert all(.03*bus<hand(bus,x,0,0,0,False)<.70*bus for x in (0,1,2))
    print(f" {bus:4.1f} V, connected phase at 0/1/2/4 x typical IB: "+
          " ".join(f"{hand(bus,x,0,0,0,False):.2f}" for x in (0,1,2,4))+
          f" V. Unplugged A at 1x: {hand(bus,1,0,0,0,False,False):.2f} V")
with tempfile.TemporaryDirectory() as td:
    lines=["Bias at rest"]
    for j,(bus,ib,leak,sh,short,upper) in enumerate(cases):
        lines.extend([f"V{j} b{j} 0 {bus}",f"R{j}a b{j} m{j} {high}",f"R{j}b m{j} a{j} {low}"])
        for ph in 'acd':
            k=ph+str(j)
            lines.extend([f"Rw{k} {k} star{j} .030",f"Ru{k} {k} s{k} {u}",f"Rd{k} s{k} 0 {d}",
                          f"Bi{k} {k} 0 i={ib*2}*pwl(v({k}),{pwl})", f"Il{k} 0 {k} {leak-sh}u"])
        if short:
            lines.append(f"Rf{j} c{j} "+(f"b{j}" if upper else "0")+f" {short}")
    lines+=[".control","op","wrdata levels "+" ".join(f"v({ph}{i})" for i in range(len(cases)) for ph in "acd"),"quit",".endc",".end"]
    Path(td,'test.cir').write_text('\n'.join(lines)+'\n')
    run=subprocess.run(["ngspice","-b","test.cir"],cwd=td,capture_output=True,text=True)
    if not Path(td,'levels').exists():sys.exit(run.stderr[:750])
    levels=np.loadtxt(Path(td,'levels'))[1::2].reshape(-1,3)
errors=[]
for trial,v in zip(cases,levels):
    errors.append(max(abs(v-hand(*trial))))
    if trial[4]:
        assert min(v)>.70*trial[0] if trial[5] else max(v)<.03*trial[0]
assert max(errors)<.001,max(errors)
print(f"PASS {len(cases)} ngspice cases including hard faults, against hand values to {1e3*max(errors):.3f} mV (1 mV limit)")
# A weak pull, large input current or leakage can change the decision.
assert hand(36,4,0,75,0,False,r=200000)<.03*36
assert hand(36,1,100,0,2000,False)>.03*36
print("PASS reject 200k at 4x bias with 75 uA extra drain per phase. HOLD a 2k fault can pass with high-side leakage. Confirm phase levels with each actual motor and driver.")
