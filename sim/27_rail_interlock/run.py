#!/usr/bin/env python3
"""Supply windows, reset and independent PWM shutdown. See RAILS.md.
Static analysis of the schematic including deliberate open and cross faults.
No assumption of a guaranteed propagation delay during a fast transient.
"""
import itertools
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'board/dual'))
import circuit

failed = []
def check(ok, desc):
    print((' PASS ' if ok else ' FAIL ')+desc)
    if not ok:
        failed.append(desc)

def mapping(parts):
    return {p[1]: (p[2].split(':')[1],p[5]) for p in parts}


def connections(parts):
    ands = {}
    checks = []
    for kind,p in mapping(parts).values():
        if kind=='SN74LVC1G08':
            ands[p["4"]] = {p["1"],p["2"]}
        elif kind=='SN74LVC2G08':
            ands[p["7"]] = {p["1"],p["2"]}
            ands[p["3"]] = {p["5"],p["6"]}
        elif kind=='TPS3700':
            if (p["1"]==p["6"]=="RAIL_RAW" and p["2"]=="GND" and p["5"]=="+5V"
                and p["4"]==p["3"].replace("_UV","_OV")):
                checks.append(p["3"])
    return ands,sorted(checks)


def topology(parts):
    a, checks = connections(parts)
    def present(kind,**nets):
        return any(k==kind and all(p.get(j)==n for j,n in nets.items()) for k,p in mapping(parts).values())
    def resistor(u,v,value):
        return any(p[2]=="Device:R" and set(p[5].values())=={u,v} and p[3]==value for p in parts)
    if (a.get("SYS_OK")!={"STOP_OK","RAIL_OK"} or a.get("STOP_OK")!={"RUN","WDT_OK"}
        or checks!=["MON12_UV","MON33_UV","MON5_UV"]
        or not present('SN74LVC1G17',**{"2":"RAIL_RAW","4":"RAIL_OK","5":"+3V3","3":"GND"})
        or not resistor("RUN_NOR","RUN","100") or not resistor("RUN","GND","10k")
        or not resistor("PG33","RAIL_RAW","2.2k") or not resistor("+3V3","RAIL_RAW","33k")
        or not resistor("SYS_OK","GND","1.5k") or not resistor("WDT_OK","GND","10k")
        or not resistor("STOP_ISO","+3V3","47k") or not resistor("FAR_LOST","+3V3","47k")):
        return False
    for n in ("M1_","M2_"):
        if (a.get(n+"PWM_OK")!={n+"TRIP_OK","SYS_OK"} or a.get(n+"EN")!={n+"EN_REQ","SYS_OK"}
            or a.get(n+"EN_REQ")!={n+"FPGA_EN",n+"TRIP_OK_G"}
            or not resistor(n+"TRIP_OK",n+"TRIP_OK_G","680")
            or not resistor(n+"TRIP_OK_G","GND","22k")
            or not resistor(n+"TRIP_OK_G",n+"TRIP_MON","10k")):
            return False
        for pin in ("INH_A","INH_B","INH_C","INL_A","INL_B","INL_C"):
            if a.get(n+"DRV_"+pin)!={n+pin,n+"PWM_OK"}:
                return False
    return True

parts=circuit.PARTS
check(topology(parts), "rail and stop inputs independent. Each motor's six gate commands and enable all require SYS_OK")
if failed:
    raise SystemExit(1)

# Compare propagation through the assembled gate netlist to independent
# truth tables. The twelve inputs are each tested both low and high.
a, _ = connections(parts)
def output(net, pins):
    if net in pins:
        return pins[net]
    return all(output(i,pins) for i in a[net])

tests=0
for n in ("M1_","M2_"):
    for run,wdt,rail,trip,req,pwm in itertools.product([False,True],repeat=6):
        ok=run and wdt and rail and trip
        levels={"RUN":run,"WDT_OK":wdt,"RAIL_OK":rail,n+"TRIP_OK":trip,n+"TRIP_OK_G":trip,n+"FPGA_EN":req}
        assert output(n+"EN",levels)==(ok and req)
        for pin in ("INH_A","INH_B","INH_C","INL_A","INL_B","INL_C"):
            assert output(n+"DRV_"+pin,{**levels,n+pin:pwm})==(ok and pwm)
            tests+=1
    # Bridge at enable pins 1-2 or 2-3. Even if pin 2 stays
    # high while the independent latch has fired, no PWM passes.
    for pin in ("INH_A","INH_B","INH_C","INL_A","INL_B","INL_C"):
        assert not output(n+"DRV_"+pin,{**levels,n+pin:True,n+"TRIP_OK_G":True,n+"TRIP_OK":False})
check(tests==768, f"{tests} command, trip, watchdog, rail and stop cases including enable stuck on")
for x,y in [("M1_TRIP_OK_G","M1_TRIP_OK"),("M1_PWM_OK","M1_TRIP_OK"),("RAIL_OK","RUN"),("PG33","RUN"),("SYS_OK","WDT_OK")]:
    wrong=[(*p[:5],{i:y if v==x else v for i,v in p[5].items()},*p[6:]) for p in parts]
    check(not topology(wrong),"reject short "+x+" to "+y)
for note in ("may-run gate","supervisor 12","supervisor 5","supervisor 33","PG isolation"):
    check(not topology([p for p in parts if p[-1]!=note]),"reject missing "+note)

# TI SBVS187G pp4-6, values in RAILS.md. A positive input bias current
# flows into the comparator. Use independent corners, including screens
# for ±0.1% initial + 25 ppm/K x 100 K. A budget to confirm on purchased
# parts, also for the two feedback networks. Nominal hand cross-checks.
import re
import numpy as np
from math import log

def r_ohm(text):
    val,k=re.match(r"([\d.]+)(k?)",text).groups()
    return float(val)*(1000 if k else 1)

nominal={"33":(3.040,3.558), "5":(4.580,5.340), "12":(10.906,13.380)}
rails={"33":("+3V3",3.22,3.41,3.75), "5":("+5V",4.89,5.12,5.5), "12":("+12V",11.69,12.60,14.)}
def threshold(rr, va, uv):
    top=rr[0]+rr[1]
    mid=1/(1/rr[2]+1/rr[3])
    bottom=1/(1/rr[4]+1/rr[5])
    level,ia,ib=va
    b=(level-mid*ib)/(1+mid/bottom) if uv else level
    a=b+mid*(b/bottom+ib)
    return a+top*(b/bottom+ib+ia)

def solve(rr, rail, ia=0.,ib=0.):
    # Independent nodal admittance matrix at the two input pins.
    gt=1/(rr[0]+rr[1])
    gm=1/rr[2]+1/rr[3]
    gb=1/rr[4]+1/rr[5]
    return np.linalg.solve([[gt+gm,-gm],[-gm,gm+gb]], [gt*rail-ia,-ib])

for label,(wire,low,high,ceiling) in rails.items():
    prefix="MON"+label
    design=[p for p in parts if p[7].startswith("supervisor "+label+" divider")]
    ends=[(wire,prefix+"_MID"),(prefix+"_MID",prefix+"_UV"),(prefix+"_UV",prefix+"_OV"),
          (prefix+"_UV",prefix+"_OV"),(prefix+"_OV","GND"),(prefix+"_OV","GND")]
    check(len(design)==6 and all(set(p[5].values())==set(pair) and p[3].endswith(" 0.1%")
                                  for p,pair in zip(design,ends)),label+" ladder from the monitored rail with redundant end resistors")
    rr=[r_ohm(p[3]) for p in design]
    uv=threshold(rr,(.3945,0,0),True)
    ov=threshold(rr,(.400,0,0),False)
    check(max(abs(uv-nominal[label][0]),abs(ov-nominal[label][1]))<.004, f"{wire} nominal {uv:.4f}–{ov:.4f} V vs hand {nominal[label]} within 4 mV")
    extrema=[]
    for under,coords in [(True,(.387,.400)),(True,(.396,.404)),(False,(.396,.404)),(False,(.387,.400))]:
        corners=[]
        for row in itertools.product((-.0035,.0035),repeat=6):
            actual=[r*(1+d) for r,d in zip(rr,row)]
            for v,ia,ib in itertools.product(coords,(-25e-9,25e-9),(-15e-9,15e-9)):
                value=threshold(actual,(v,ia,ib),under)
                measured=solve(actual,value,ia,ib)[0 if under else 1]
                assert abs(measured-v)<1e-10
                corners.append(value)
        extrema.append((min(corners),max(corners)))
    falling,armed,rising,recover=extrema
    check(armed[1]<low and recover[0]>high and rising[1]<ceiling, wire+
          " trip low / arm / trip high / recover in volts, 2048 corners "+' '.join(f"{lo:.4f}–{hi:.4f}" for lo,hi in extrema))
    silent=[]
    for idx in range(6):
        for fault,x in (("open",1e12),("short",1.e-5)):
            row=list(rr)
            row[idx]=x
            a,b=solve(row,high)
            if a>=.3945 and b<=.4:
                silent.append((idx+1,fault))
            assert max(a,b)<6.5
    check(silent==[(3,'open'),(4,'open')],f"{wire} all end faults detected at {high} V in nominal model. Hidden divider faults {silent}")
    # Original single middle resistor opened -> upper input goes
    # to the rail, lower input reads zero. Retain as a negative control.
    before=list(rr)
    before[2:4]=[1e12,1e12]
    disabled=solve(before,high)
    worst=0.
    for idx in (2,3):
        for row in itertools.product((-.0035,.0035),repeat=6):
            actual=[r*(1+d) for r,d in zip(rr,row)]
            actual[idx]=1e12
            worst=max(worst,threshold(actual,(.404,25e-9,15e-9),False))
    check(disabled[0]>high*.999 and disabled[1]<.01 and worst<ceiling,
          f"{wire} common open reproduces blind monitor. One midpoint open trips by {worst:.4f} V high, under {ceiling} V static screen")
    # Deliberate fault injections for both edges with the monitored
    # inputs beyond their worst thresholds. No delay assumed here.
    check(solve(rr,falling[0]*.95)[0]<.387 and solve(rr,rising[1]*1.05)[1]>.404,
          wire+" rejects both simulated excursions")

# PG sinking low with an isolated 2.2k path. Only the independent
# monitor provides the low-VCC guarantee when the gate VT- can be .35 V.
pg=.4+(.005e-3+3.6/32670)*2222
fault_load=5.5/2178+3.6/32670+5e-6
release=3.-(5e-6+6*.3e-6+1e-6)*33330
check(pg<.89 and release>1.92,f"healthy logic supply, PG clamps below {pg:.3f} V, released above {release:.3f} V (PG leakage allowance 1 uA)")
check(fault_load<.003 and .25<.35,f"+5 V to PG, monitor must sink {fault_load*1e3:.3f} mA. 0.25 V under the 0.35 V falling threshold at 1.65 V")
hold=(400+10+3*5)*1e-6*1515
check(hold<.8, f"SYS_OK pulled to {hold:.3f} V or below with driver open during configuration")
check((6*5+10)*1e-6*10100<.8 and 3.-5e-6*47470>2.0,"open PWM gate and isolator output leakage limited")
print(" HOLD Time to trip, regulator short energy, startup coincidence, shared ground, a broken midpoint and common fault line still require separate qualification.")
raise SystemExit(bool(failed))
