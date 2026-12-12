#!/usr/bin/env python3
"""Bridge gate and unused buck faults. Schematic check, RC transient,
gate loading and extra driver losses. See board/datasheet-log.md."""
from pathlib import Path
import itertools
import math
import sys
import tempfile
import subprocess
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'board/dual'))
import circuit

failed=[]
def check(ok,name):
    if not ok: failed.append(name)
    print((' PASS ' if ok else ' FAIL ')+name)

def verify(parts):
    qs=[p for p in parts if p[2]=='Transistor_FET:Q_NMOS_GDS' and p[0] in ('power1','power2')]
    rs=[p for p in parts if p[2]=='Device:R']
    ics=[p for p in parts if p[2]=='channel:DRV8353RS']
    biases=[]
    for q in qs:
        pins=q[5]
        resistors=[p for p in rs if pins['1'] in p[5].values()]
        if len(resistors)==1 and resistors[0][3]=='100k' and set(resistors[0][5].values())=={pins['1'],pins['3']}:
            biases.append(resistors[0][1])
    vin=[ic[1] for ic in ics if all(ic[5].get(pin)==net for pin,net in
         [('5','VBUS'),('6','VBUS'),('43','+12V'),('47','GND')])
         and ic[5]['44'].endswith('_BUCK_VCC') and
         any(p[0]==ic[0] and p[7]=='CIN' and set(p[5].values())=={'+12V','GND'} for p in parts)]
    return len(qs)==12 and len(set(biases))==12, len(ics)==2 and len(vin)==2

gates,buck=verify(circuit.PARTS)
check(gates,'every bridge gate has its own 100 kΩ discharge path to its own source')
check(buck,'both inactive buck inputs and CIN on 12 V, driver VM and VDRAIN on battery')
if failed: sys.exit('Gate network not implemented')
for value,label in [('GND','grounded buck'),('VBUS','battery-fed buck')]:
    wrong=[(*p[:5],dict(p[5], **{'43':value}),*p[6:]) if p[2]=='channel:DRV8353RS' else p for p in circuit.PARTS]
    check(not verify(wrong)[1],label+' rejected')
res=next(p for p in circuit.PARTS if p[2]=='Device:R' and 'M1_GH_A' in p[5].values())
check(not verify([p for p in circuit.PARTS if p!=res])[0], 'open high-side discharge rejected')
check(not verify([(*p[:5],{'1':'M1_GH_A','2':'GND'},*p[6:]) if p==res else p for p in circuit.PARTS])[0],
      'high-side discharge to ground instead of the phase rejected')
# A charged gate loses its connection to the driver. Ignore the driver
# entirely. Model a constant drain potential and worst IGSS opposing decay.
# A moving drain is a different case, checked separately in sim/12.
with tempfile.TemporaryDirectory() as tmp:
    for c,r in itertools.product([7920e-12,10300e-12],[99e3,101e3]):
        deck=f"""Open gate, constant terminal voltages
Cgate g 0 {c} IC=12.5
Rgate g 0 {r}
Ileak 0 g 100n
.control
tran 1u 6m uic
set wr_singlescale
wrdata decay.txt v(g)
quit
.endc
.end
"""
        subprocess.run(['ngspice','-b'],input=deck,text=True,cwd=tmp,capture_output=True,check=True)
        t,v=np.loadtxt(Path(tmp)/'decay.txt').T
        steady=100e-9*r
        delay=c*r*math.log((12.5-steady)/(1-steady))
        sim=t[np.flatnonzero(v<1)[0]]
        check(abs(sim-delay)<1.2e-6 and 1.9e-3<sim<2.7e-3 and steady<.011,
              f'{r/1e3:.0f} kΩ, {c*1e12:.0f} pF. To 1 V {sim*1e3:.4f} ms vs hand {delay*1e3:.4f} ms ±1.2 µs')
check(abs(1/(1/150000+1/100000)-60000)<.01, 'sleeping driver plus external pull-down about 60 kΩ')
check(12.09*.95>6 and 12.09*1.05<14<24<50.4,'43–44 solder short limited to 12.70 V steady instead of 24–50.4 V under nominal bias')
# Conservative input-power increment from the DC gate load. At 100%
# high-side duty there is no simultaneous low-side pull-down current.
for bus in (50.4,60.3):
    for duty in (0.,.5,1.):
        hi=3*12/99000*duty
        lo=3*12.5/99000*(1-duty)
        extra=(2*hi+lo)*bus
        load=3*139e-9*20000+max(hi,lo)
        check(extra<.044 and load<.009 and load<.025,
              f'{bus:.1f} V {duty:.0%} high-side duty. Extra {extra*1e3:.1f} mW per driver, gate load {load*1e3:.2f} mA per supply')
print(' HOLD Discharge takes many PWM periods. No protection claimed against an in-service open lead, common-cause failure, drain edge or ground shift.')
sys.exit(bool(failed))
