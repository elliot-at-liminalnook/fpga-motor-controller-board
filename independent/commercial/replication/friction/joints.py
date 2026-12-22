"""Scale measured friction and measured fit quality to the three project joints. Estimate, not measurement.
Run after fit.py: ../../bin/light python3 -I joints.py"""
import json,os
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); J=lambda n:json.load(open(os.path.join(H,n)))
# revb/profiles.json at e77d0b55: kt, gear, eff; load current is load/(kt*gear*eff)
P=dict(finger=(.02,10,.7,.14),arm=(.05,8,.8,1.6),leg=(.08,8,.9,8.64))
loss=lambda T,eff:T*(1/eff-1)                     # friction torque at output while driving load T
KATZ=lambda T:.09+.04*T                           # N.m, Mini Cheetah 6:1, SECONDARY source
F=dict(finger=(loss(.14,.86),loss(.14,.7),loss(.14,.6)),   # PACT tendon MCP | profile | COMPAct worst
       arm=(KATZ(1.6),loss(1.6,.8),loss(1.6,.6)),          # Katz | profile (=COMPAct best) | COMPAct worst
       leg=(KATZ(8.64),loss(8.64,.9),loss(8.64,.8)))       # Katz | profile (Cheetah 3 +-10% agrees) | COMPAct best
R=[]
for f in ('fit_servo.json','fit_servo_slow.json','fit_ergocub.json'):
    for k,v in J(f).items():
        if 'before_ideal_constant' in v: R.append(min(v[a]['rms'] for a in v if a.startswith('after'))/v['before_ideal_constant']['rms'])
r=(36.3/297.8,float(np.median(R)),max(R))         # best: harmonic drive, steady speed, in-sample (published)
print('after/before ratios',np.round(R,2),'-> best/median/worst',np.round(r,2))
out=dict(ratio=r,ratios=R,joints={})
for n,(kt,N,eff,T) in P.items():
    g=kt*N*eff; I=T/g; b=F[n]; a=(b[0]*r[0],b[1]*r[1],b[2]*r[2]); row=dict(load_Nm=T,current_A=I,Nm_per_A=g,before=b,after=a,mA={})
    print(f'\n{n}: load {T} N.m at {I:.1f} A, {g:.3f} N.m/A; before low/central/high',np.round(b,4),'=%',np.round(100*np.array(b)/T,1),'| after',np.round(a,4),'=%',np.round(100*np.array(a)/T,2))
    for m in (2,20,200):
        e=g*m/1e3; rise=[100*(np.hypot(x,e)/x-1) for x in a]
        w=dict(torque=e,pct_load=100*e/T,rise_pct=rise,residual_equal_pct=100*e/T,residual_10pct_rise_pct=100*e/T/np.sqrt(1.1**2-1),
               raw_friction_equal_pct=100*e/T/r[1],raw_friction_10pct_rise_pct=100*e/T/np.sqrt(1.1**2-1)/r[1]); row['mA'][m]=w
        print(f'  {m:3d} mA = {1e3*e:7.2f} mN.m = {w["pct_load"]:.3f}% load; raises total error (best/central/worst residual)',np.round(rise,3),
              f'%; equals the residual at {w["residual_equal_pct"]:.3f}% of load, adds 10% below {w["residual_10pct_rise_pct"]:.3f}% (raw friction {w["raw_friction_10pct_rise_pct"]:.3f}%)')
    out['joints'][n]=row
# hand checks: 1 A * .02*10*.7 = .14 ; 5*.05*8*.8=1.6 ; 15*.08*8*.9=8.64 ; friction = ideal - load = .20-.14, 2.0-1.6, 9.6-8.64
assert all(abs(out['joints'][n]['current_A']-x)<1e-9 for n,x in dict(finger=1,arm=5,leg=15).items())
assert np.allclose([F[n][1] for n in P],[.06,.4,.96])
json.dump(out,open(os.path.join(H,'joints.json'),'w'),indent=1)
