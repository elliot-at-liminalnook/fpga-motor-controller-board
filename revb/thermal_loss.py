"""Couple ordinary switching records to the thermal screen under stated recurrence assumptions."""
import csv,sys
from itertools import product
from math import sqrt,isclose
from cases import check,H,kt,ROOT
from thermal_policy import Model,schedule

def slopes():
    with (ROOT/'evidence'/'normal-summary.csv').open() as f:rows=list(csv.DictReader(f))
    check(len(rows)==64 and all(x['status']=='consistent' for x in rows),'ordinary coverage')
    for gate in ('10','15'):
        # Maximum phase sum of absolute sines is 2 times amplitude.
        # Price one recorded event per phase per PWM cycle. Include the
        # short conduction interval again, and assume damping heats the plate.
        a=[r for r in rows if r['gate']==gate]
        check(len(a)==32,'gate coverage')
        yield gate,max(2*.02*(float(r['heat_uJ'])+float(r['damp_uJ']))/
                       abs(int(r['amps'])) for r in a)

def steady(m,current):
    plate,local,_=m.target((current,current))
    return plate+local

def sensitivity(m):
    f=9/kt(H)
    floor=m.target((f,f))
    hot=m.target((60,60))
    start=(m.ambient,0.,0.)
    def allowed(dt):
        nxt,_=m.forecast(start,(60,60),dt)
        return m.hold_peak(nxt,floor)<=110
    if not allowed(0):return 'no_floor',None
    if steady(m,60)<=110:return 'steady',None
    lo,hi=0.,100*m.plate_s
    check(not allowed(hi),'crossing bracket')
    for _ in range(60):
        mid=(lo+hi)/2
        if allowed(mid):lo=mid
        else:hi=mid
    check(allowed(lo) and not allowed(hi) and hot[1]>floor[1],'thermal crossing')
    return 'limited',lo

def invalid():
    base=[Model(2,1,2,.1),(45,0,0),(60,60),(15,15),.005,True]
    for i in range(len(base)):
        x=base.copy()
        x[i]=None
        check(schedule(*x) is None,'missing thermal input')
    for i in (1,2,3):
        for bad in (None,True,'0',1<<1024,float('nan'),float('inf')):
            x=base.copy()
            x[i]=(*base[i][:-1],bad)
            check(schedule(*x) is None,'invalid thermal input')
    check(schedule(*base)==(60,60),'initial boost')
    request=[30.,30.]
    answer=schedule(base[0],base[1],request,*base[3:])
    request[1]=999
    check(answer==(30.,30.),'granted thermal ceiling must not alias the request')

def run():
    invalid()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('gate cooling resistance_factor switching_W_A hold_C rated_C projected_60A_240ms_C status cold_burst_s required_K_W rated_crossing_A'.split())
    for (gate,c),sink,r in product([('original',.05),*slopes()],(1,2,5),(1,1.4)):
        m=Model(sink,r,2,.1,switching_W_A=c)
        state,_=m.forecast((45.,0.,0.),(60,60),.24)
        peak=m.hold_peak(state,m.target((9/kt(H),)*2))
        status,limit=sensitivity(m)
        check((peak<=110)==(status=='steady' or (limit is not None and limit>=.24)),'threshold')
        # Solve the steady quadratic independently for the 110 C intercept.
        fet=H['fet']*r
        a=3*(sink*(fet+H['shunt'])+fet)
        b=2*sink*c
        headroom=110-m.ambient-2*sink
        current=2*headroom/(b+sqrt(b*b+4*a*headroom))
        required=(110-m.ambient-3*fet*30**2)/(2+3*30**2*(fet+H['shunt'])+2*c*30)
        check(isclose(steady(m,current),110) and
              isclose(steady(Model(required,r,2,.1,switching_W_A=c),30),110),'steady inverse')
        w.writerow([gate,sink,r,c,steady(m,9/kt(H)),steady(m,30),peak,status,limit,required,current])

if __name__=='__main__':run()
