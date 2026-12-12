#!/usr/bin/env python3
"""Rev A battery path. Numerical corner checks, independent by-hand bounds.
The external pack, BMS, contacts, partial shorts and arc are qualification items.
No inference of a DC clearing time from an AC curve or a single I²t point.
"""
import itertools
import math
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'board/dual'))
import circuit

failed = []
def check(condition, message):
    if not condition:
        failed.append(message)
    print(' PASS ' if condition else ' FAIL ', message)


# Independent fixture. See board/datasheet-log.md, Rev A system entry.
limits = circuit.ENTRY
spec = dict(fuse_A=80, fuse_V=1000, fuse_breaks_A=100000, fuse_melt_A2s=2600,
            fuse_clear_ref_A2s=9500, lead_mm2=16, terminal_20C_A=85,
            battery_min_ohm=.005, battery_ohm=.050, battery_V=50.4,
            battery_min_V=36, precharge_ohm=4.7, bus_peak_A=70, bus_cont_A=40)
check(all(limits.get(k) == v for k,v in spec.items()), 'Rev A pack, lead, terminal and external fuse contract')
check(limits.get('fuse_part') == '10NH1GBAT80B' and not any(p[2] == 'Device:Fuse' for p in circuit.PARTS),
      'single battery-side fuse, no uncoordinated 1 kA fuse on the board')
leads = [(p[3],p[4],p[5]) for p in circuit.PARTS if p[7].startswith('battery lead,')]
check(len(leads)==2 and all('74650195' in fp for _,fp,_ in leads) and
      {v: pins for v,_,pins in leads} == {'BATTERY +':{'1':'VBUS'},'BATTERY -':{'1':'GND'}},
      'both input terminals and polarities match the harness')
check(limits.get('fuse_breaks_A',0) > 50.4/.005, 'battery-side breaking rating above 10,080 A prospective at pack terminals')
if failed:
    sys.exit('Input specification failed. Do not use a calculation for a different board.')

# Cathode of the TVS on the positive bus. Read every bulk value from source.
caps = [p for p in circuit.PARTS if p[2] == 'Device:C_Polarized' and set(p[5].values()) == {'VBUS','GND'}]
cap = sum(float(p[3].split('u')[0])*1e-6 for p in caps)
check(len(caps)==14 and abs(cap-1.4e-3)<1e-10, '14 x 100 µF nominal')
ceramics=[p for p in circuit.PARTS if p[2]=="Device:C" and set(p[5].values())=={"VBUS","GND"}]
max_c=1.2*(cap+sum(float(p[3].split()[0][:-1])*{"n":1e-9,"u":1e-6}[p[3].split()[0][-1]] for p in ceramics))
check(max_c<.00173, "all counted with 20% upward allowance stay under 1.73 mF")
# The fuse rated-loss equivalent R is a sensitivity point, not a cold-resistance datum.
rwire = 1.72e-8 * 1 / (16e-6)     # 1 m loop, stated resistivity model
rfuse = 15/80**2                    # at rating (Mersen, table p2)
rcontact = .0005                    # total allowance for both terminals, test requirement
check(abs(rwire-.001075)<1e-7 and abs(rfuse-.002344)<1e-6, '16 mm² x 1 m loop 1.075 mΩ, 15 W / 80² = 2.344 mΩ')
check(abs(limits['fuse_model_ohm'] - rfuse)<1e-9, 'loss equivalent matches the drawing model')

# Step response of series L, R into C with a bounded constant auxiliary load.
# Solve C*L*v''+C*R*v'+v = Vs-R*Iaux. i(0)=Iaux (start with 0 load for
# the inrush check). Sample the exact solution at logarithmically spaced times.
def charge(t, vs, r, l, c, initial, aux=0):
    vf = vs - r*aux
    a = -r/(2*l)
    d = complex(a*a-1/(l*c))**.5
    b = 1/(l*c)/(a-d)             # the slow root, stable for high R
    z = a-d
    exp1, exp2 = np.exp(b*t), np.exp(z*t)
    v = vf + (initial-vf)*((b*exp2-z*exp1)/(b-z)).real
    i = aux + c*(initial-vf)*((b*z)*(exp2-exp1)/(b-z)).real
    return v,i

t = np.r_[0.,np.geomspace(1e-10,.1,10000)]
worst = dict(inrush=0., error=0., joules=0., close=0., slope=0., post=0., direct=0., direct_slope=0.)
def record(**kw):
    for k,v in kw.items():
        worst[k]=max(worst[k],float(v))

for vs,rpack,l,c,rp in itertools.product([36.,50.4],[.005,.05],[.1e-6,1e-6],[.8*cap,.00173],[4.7*.95,4.7*1.05]):
    r = rpack+rwire+rcontact+rfuse
    direct, surge = charge(t,vs,r,l,c,0.)
    v,i = charge(t,vs,r+rp,l,c,0.)
    i2t = np.trapezoid(i*i,t)
    hand = .5*c*vs**2/(r+rp)
    # 0.5 V is the maximum permitted measured difference at closure.
    # Evaluate even earlier closure at the threshold, including a residual load.
    vb,ib = charge(t,vs,r,l,c,vs-.5,.075)
    record(direct=direct.max(), direct_slope=surge.max()/c*1e-6,
           inrush=i.max(),error=abs(i2t/hand-1),joules=i2t*rp,close=ib.max(),
           slope=max(i.max(),ib.max())/c*1e-6,post=vb.max())
    assert abs(v[-1]-vs)<.01
print(' 32 corners, 36–50.4 V, 5–50 mΩ, .1–1 µH, bulk -20% to 1.73 mF incl. ceramics, ±5% precharge')
check(worst['error']<.001, f'∫i² dt against C V²/(2 R), worst error {worst["error"]:.4%} < 0.1%')
check(worst['inrush']<=50.4/4.465 and worst['joules']<=2.198,
      f'precharge {worst["inrush"]:.2f} A ≤ 11.29 A and {worst["joules"]:.3f} J ≤ ½ × 1.73 mF × 50.4²')
check(worst['close']<=.5/(.005+rwire+rcontact+rfuse)+.075 and worst['post']<51 and worst['slope']<2,
      f'at 0.5 V difference {worst["close"]:.2f} A, {worst["post"]:.2f} V, {worst["slope"]:.3f} V/µs')
check(worst['direct']>60.3 or worst['direct_slope']>2, f'unsafe control, direct plug-in without TVS {worst["direct"]:.1f} V, {worst["direct_slope"]:.2f} V/µs')
# A healthy unloaded bus completes by 60 ms. A short must time out without main closure.
rmax = 4.935+.05+rwire+rcontact+rfuse
err = 50.4*math.exp(-.06/(rmax*.00173)) + .075*rmax
fault_j = 50.4**2/4.465*.1
check(err < .5 and .15*rmax>.5, f'60 ms hand bound {err:.3f} V at 75 mA. Reject 150 mA if voltage fails to converge.')
check(56 < fault_j < 57, f'short during precharge at 100 ms timeout requires {fault_j:.1f} J and 569 W pulse capability')
# Discharge is a separate path. Evaluate charged bus itself as a source.
check(abs(.5*.00173*50.4**2-2.197)<.002, 'a local short can receive 2.20 J even with the pack already disconnected')

# The fuse maker gives an integral at 1000 V, L/R=2 ms. Report the time
# needed to accumulate the same integral IF a prospective RL short persists.
# This is NOT the clearing time. Actual current limiting, pack collapse, arc
# and temperature are absent. Analytical integral checked against quadrature.
def i2t_rl(amps,tau,seconds):
    return amps**2*(seconds-1.5*tau+2*tau*math.exp(-seconds/tau)-.5*tau*math.exp(-2*seconds/tau))

def crossing(amps,tau,j):
    lo,hi=0.,1.
    for _ in range(54):
        mid=(lo+hi)/2
        if i2t_rl(amps,tau,mid)<j: lo=mid
        else: hi=mid
    return hi

for volts,rs in [(36,.05),(50.4,.05),(50.4,.005)]:
    r=rs+rwire+rcontact+rfuse
    amps,tau=volts/r,1e-6/r
    times = [crossing(amps,tau,f) for f in (2600,9500)]
    u=np.linspace(0,times[-1],10001)
    q=np.trapezoid((amps*(1-np.exp(-u/tau)))**2,u)
    check(abs(q/9500-1)<.001 and tau<.003 and amps<limits['fuse_breaks_A'],
          f'RL short {volts:g} V, {rs*1000:g} mΩ pack, {amps:.0f} A, L/R {tau*1e6:.0f} µs. Time to reference integrals {times[0]*1e3:.3f}/{times[1]*1e3:.3f} ms, integral within 0.1%')
# Sensitivity only. No assumption of energy sharing with switches or lugs.
for current,seconds in [(40,60),(70,3),(-40,3),(100,3),(160,1)]:
    joules=current**2*seconds*rwire
    print(f' {current:+d} A, {seconds}s, loop loss {joules:.1f} J, fuse loss estimate {current**2*rfuse:.1f} W')
check(40 < 56 < 70 < min(80,85,100) and 95>85,
      '40 A continuous and 70 A short system targets. Legacy 95 A operating point exceeds the terminal rating')
check(abs((40**2*rwire)-1.72)<.01, '40² x 1.075 mΩ = 1.72 W in the cable alone')
print(' OPEN Actual pack fault current, fuse clearing at pack voltage, overload disconnect, hot ratings, BMS charge limit, precharge control and cable temperature require verification.')
print(' OPEN FPGA and BMS must enforce a joint budget including losses and auxiliary current. This model cannot prove that limit.')
sys.exit(bool(failed))
