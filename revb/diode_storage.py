"""Body diode storage sensitivity. Table 7 comparison before bridge use."""
import csv,sys
from math import exp,sqrt
from itertools import product
import numpy as np
from commutation import transient,models
from cases import check

# Infineon IPB029N15NM6, rev. 2 p5. Isolated test, 50 A at 75 V reverse.
# Charge nC, duration ns. A/ns here is kA/us.
SPEC={.5:(220,44),1.:(410,40)}

def crossing(slope,tau):
    # q' + q/tau = 50 - slope*t, q(0)=50*tau. t since ramp began.
    # At t=50/slope+x, the charge reaches zero at the fixed point below.
    x=tau
    for _ in range(30):
        x=tau*(1-exp(-(50/slope+x)/tau))
    return x

def fit(slope,q):
    t=sqrt(2*q/slope)
    lo,hi=0,200
    for _ in range(60):
        mid=(lo+hi)/2
        if crossing(slope,mid)<t:lo=mid
        else:hi=mid
    check(abs(crossing(slope,hi)-t)<1e-9,'transit estimate')
    return hi

def isolated(slope,tau,step):
    # A controlled current ramp commutates to a separate reverse clamp.
    _,_,m=list(models())[1]
    text=f'''* Isolated storage, excludes nonlinear output capacitor
Icmd 0 pin PWL(0 50 100n 50 {100+100/slope}n -50)
Vread pin d 0
Dbody d 0 dt
Vreverse r 0 -75
Bclamp r pin I=max(V(r,pin),0)*100
Cd pin 0 1p
.model dt D(Is={m.M_IS} TT={tau}n)
.options method=gear maxord=2 itl4=200 abstol=1n
.tran {step}n 400n 0 {step}n
.control
run
set numdgt=14
set wr_singlescale
wrdata data v(pin) i(Vread)
.endc
.end
'''
    t,v,i=transient(text).T
    check(np.isfinite([t,v,i]).all() and t[-1]>=399.9e-9 and np.all(np.diff(t)>0),'transient')
    check(abs(i[0]-50)<.01 and abs(v[-1]+75.5)<.01 and abs(i[-1])<.01,'endpoints')
    q=np.trapezoid(np.maximum(-i,0),t)*1e9
    x=t[np.flatnonzero(v<0)[0]]*1e9-(100+50/slope)
    return q,x,-min(i)

def run():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('slope_A_ns target_nC table_ns tau_ns analytic_ns simulated_nC zero_V_ns reverse_A delta_nC'.split())
    for slope,factor in product(SPEC,(1,2)):
        nominal,t=SPEC[slope]
        target=nominal*factor
        tau=fit(slope,target)
        coarse,fine=(isolated(slope,tau,h) for h in (.2,.1))
        q,x,i=fine
        w.writerow([slope,target,t*factor,tau,crossing(slope,tau),q,x,i,abs(q-coarse[0])])
        check(abs(q-target)<.01*target and abs(q-coarse[0])<.005*target,'isolated charge')
if __name__=='__main__':run()
