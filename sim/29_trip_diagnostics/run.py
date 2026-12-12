#!/usr/bin/env python3
"""Divider faults and diagnostic margins. See board/dual/TRIP.md.
Open/short a single element at a time. No common cause or thermal claim.
"""
from pathlib import Path
from itertools import product
import sys
import numpy as np
import subprocess
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'board/dual'))
import circuit

def numeric(s):
    v=s.split()[0]
    return float(v.rstrip('kn'))*{'k':1e3,'n':1e-9}.get(v[-1],1)

for motor in circuit.CHANNELS:
    m=f"M{motor}_"
    trip=[p for p in circuit.PARTS if p[0]==f"trip{motor}"]
    def part(note):
        return next(p for p in trip if p[7]==note)
    def component(note,a,b):
        p=part(note)
        assert set(p[5].values())=={a,b},p
        return numeric(p[3])
    adc1,adc2=[p[5] for p in circuit.PARTS if p[0]==f"sense{motor}" and p[2].endswith(":ADS7038")]
    assert (adc1["6"],adc2["6"],adc2["3"])==(m+"OV_TEST",m+"HI_TEST",m+"TRIP_MON")
    comp=part(f"trip comparators 2 and over-voltage, motor {motor}")[5]
    assert [comp[str(i)] for i in (8,9,10,11,13,14)]==[m+s for s in ("OV_SENSE","OV_TRIP_REF","OC_LO_REF","OV_SENSE","OC_N","OC_N")]
    assert component("bias latch preset",m+"OC_N_CLEAN","GND")==47000
    assert component("bias first inverter output",m+"OC","+3V3")==47000
    link=component("isolate enable input",m+"TRIP_OK",m+"TRIP_OK_G")
    pull=component("default enable veto",m+"TRIP_OK_G","GND")
    tap=component("enable readback",m+"TRIP_OK_G",m+"TRIP_MON")
    cap=component("enable readback reservoir",m+"TRIP_MON","GND")
    assert 3.6/(link*.99)<.006 and .4+link*1.01*(3.6/(tap*.99)+5e-6)<.8
    assert 20.1e-6*(pull+link)*1.01<.8
    tau=(tap+link*pull/(link+pull))*cap
    gate_min=(2.4/(link*1.01)-5.1e-6)/(1/(link*1.01)+1/(pull*.99))
    assert gate_min>2 and (gate_min-0.0011)/3.39*4096-20>2500 and .4011/3.246*4096+20<650
    assert 7*tau*1.25<.001
    print(f"PASS {m}enable veto, bridged input current <= {3600/(link*.99):.2f} mA, healthy >= {gate_min:.3f} V, readback RC {tau*1e6:.1f} us")
    # Compute the maximum excursion of the divider after one component fails.
    circuit.ov_arms(m+"OV_SENSE")
    up=[numeric(part(f"over-voltage divider, upper {i}")[3]) for i in range(1,4)]
    lo=[numeric(part(f"over-voltage divider, lower {i}")[3]) for i in range(1,5)]
    def faults(error):
        ratios=[]
        for r in product((1-error,1+error),repeat=7):
            a,b=np.array(up)*r[:3],np.array(lo)*r[3:]
            # Open upper or short lower goes to zero and asserts UV.
            for i in range(7):
                upper=sum(a)-(a[i] if i<3 else 0)
                g=sum(1/b)-(1/b[i-3] if i>=3 else 0)
                ratios.append(1/(1+upper*g))
        return ratios
    ratios=faults(.001)
    peak=93.6*max(ratios)
    drift=faults(.0035)
    assert len(drift)==896 and peak<93.6*max(drift)<5.6
    print(f"PASS {m}100 K drift screen, peak {93.6*max(drift):.4f} V, 5.6 V reached at {5.6/max(drift):.3f} V bus")
    assert peak<5.6 and abs(peak-93.6*3300/(53000+3300))<.012
    assert 93.6*3300/(41200+3300)>6  # old top short, and a single old low open would put the full bus on the pin
    print(f"PASS {m}{len(ratios)} rising single fault corners, <= {peak:.3f} V at 93.6 V. Old circuit exceeds 6 V")
    top=component("trip thresholds, top","+3V3",m+"OC_HI_REF")
    middle=component("trip thresholds, middle",m+"OC_HI_REF",m+"OC_LO_REF")
    bottom=component("trip thresholds, bottom",m+"OC_LO_REF","GND")
    h=component("current reference test",m+"HI_TEST",m+"OC_HI_REF")
    v=component("voltage reference test",m+"OV_TEST",m+"OV_TRIP_REF")
    vu=component("over-voltage trip level, upper","+3V3",m+"OV_TRIP_REF")
    vl=component("over-voltage trip level, lower",m+"OV_TRIP_REF","GND")
    ch=component("trip threshold filter, high",m+"OC_HI_REF","GND")
    cl=component("trip threshold filter, low",m+"OC_LO_REF","GND")
    cv=component("over-voltage trip level filter",m+"OV_TRIP_REF","GND")
    assert (h,v)==(2200,2200)
    UV=[]
    for x,y,z in product((.9835,1.0165),repeat=3):
        a,b,c=x*top,y*middle,z*bottom
        hi=4096*(b+c)/(a+b+c)
        assert 2960<hi-20 and hi+20<3115
        for rail,offset,t in product((3.246,3.390),(-.003,.003),(-.001,.001)):
            UV.append((rail*c/(a+b+c)+offset)*(1+sum(up)*(1+t)*sum(1/np.array(lo))/(1-t)))
    assert min(UV)>20 and max(UV)<24
    print(f"PASS {m}UV {min(UV):.2f} to {max(UV):.2f} V. A zero sense node trips, 24 V is above the modeled range")
    # At 100 K excursion assume 25 ppm/K for precision parts and
    # 100 ppm/K for ordinary 1% parts. Include 3 mV offset at each end.
    low,high=[],[]
    for rail,offset,t,d,e in product((3.246,3.390),(-.003,.003),(-.0035,.0035),(-.0035,.0035),(-.02,.02)):
        factor=1+sum(up)*(1+t)*sum(1/np.array(lo))/(1-t)
        fl=(1+e)*bottom/((1-e)*(top+middle)+(1+e)*bottom)
        fh=(1+d)*vl/((1+d)*vl+(1-d)*vu)
        low.append((rail*fl+offset)*factor)
        high.append((rail*fh+offset)*factor)
        assert 2820<4096*fh-20 and 4096*fh+20<2940
        assert 2960<4096*(1-fl)-20 and 4096*(1-fl)+20<3115 and top==bottom
    assert 20<min(low)<max(low)<24 and 58.2<min(high)<max(high)<63.9
    print(f"PASS {m}100 K static UV {min(low):.3f} to {max(low):.3f} V, OV {min(high):.3f} to {max(high):.3f} V")
    # Disarmed test. Check time-domain response independently in ngspice.
    # Capacitors at +20%, external test sink at a deliberately poor 1.0 V.
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"pulse.cir"
        f.write_text(f"""Disarmed paired test
Vrail rail 0 3.3
Vbad bad 0 1
Vctrl ctrl 0 PULSE(0 1 0.1m 1n 1n 2m 20m)
.model sink sw(ron=1 roff=1e12 vt=0.5 vh=0)
Shi hiout bad ctrl 0 sink
Sov ovout bad ctrl 0 sink
R1 rail hi {top}
R2 hi lo {middle}
R3 lo 0 {bottom}
R4 hi hiout {h}
R5 rail ov {vu}
R6 ov 0 {vl}
R7 ov ovout {v}
C1 hi 0 {ch*1.2}
C2 lo 0 {cl*1.2}
C3 ov 0 {cv*1.2}
.control
tran 1u 15m
wrdata data v(hi) v(lo) v(ov)
quit
.endc
.end
""")
        subprocess.run(["ngspice","-b",str(f)],cwd=td,check=True,capture_output=True)
        t,hi,_,low,_,ov=np.loadtxt(Path(td)/"data").T
        dhi=(3.3/top+1/(h+1))/(1/top+1/(middle+bottom)+1/(h+1))
        dov=(3.3/vu+1/(v+1))/(1/vu+1/vl+1/(v+1))
        i=np.searchsorted(t,.00209)
        assert hi[i]<1.50 and abs(hi[i]-dhi)<.007 and abs(ov[i]-dov)<.002
        assert max(abs(x[-1]-x[0]) for x in (hi,low,ov))<.001
        print(f"PASS {m}2 ms injection HI {hi[i]:.4f} V vs {dhi:.4f} V static, OV {ov[i]:.4f} vs {dov:.4f} V. Recovery <1 mV after 12.9 ms")
print("HOLD Characterize ADC accuracy, dynamic loading, switching noise and fault delays on the bench. Shared injection cannot prove individual comparators.")
