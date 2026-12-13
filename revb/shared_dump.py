"""Staggered or correlated H stops. Offline sizing screen, no component ratings."""
from math import ceil,isclose,sqrt
from itertools import product
import csv,sys
from cases import H,kt,check

R_HIGH=6*1.10
R_LOW=6*.90
CAP=.00173*.80
P_MIN=52**2/R_HIGH
P_ON=54**2/R_HIGH

def pulse(load,losses,a):
    # Positive generation only. No cancellation against later motoring power.
    effort=kt(H)*a
    speed=H['speed']
    decel=(effort-load)/H['inertia']
    check(decel>0,'unsupported load')
    coeff=2*effort*(.9 if losses else 1.)
    loss=(2+2*(1.5*(H['R']+H['fet']+H['shunt'])*a*a+.05*a)) if losses else 0
    peak=coeff*speed-loss
    width=peak/(coeff*decel)
    check(0<width<=speed/decel+1e-12,'pulse bounds')
    angle=width*(speed-.5*decel*width)
    work=2*(.5*H['inertia']*(speed**2-(speed-decel*width)**2)+load*angle)
    check(isclose(.5*peak*width,(.9 if losses else 1)*work-loss*width,rel_tol=1e-12),
          'mechanical and electrical balance')
    return peak,width

def combine(n,spacing,peak,width):
    # A sum of these pulses falls between consecutive starts. Check every jump.
    starts=[i*spacing for i in range(n)]
    maximum=max(sum(peak*max(0,1-(t-u)/width) for u in starts if u<=t) for t in starts)
    # Independently integrate the total between slope changes.
    times=sorted(set(starts+[x+width for x in starts]))
    area=0.
    for lo,hi in zip(times,times[1:]):
        mid=(lo+hi)*.5
        live=[u for u in starts if u<=mid<u+width]
        area+=(hi-lo)*sum(peak*(1-(mid-u)/width) for u in live)
    check(isclose(area,n*peak*width/2,rel_tol=1e-10),'pulse overlap')
    return maximum,area

def screen(n,spacing,load,losses,amps):
    peak,width=pulse(load,losses,amps)
    stop=H['inertia']*H['speed']/(kt(H)*amps-load)
    travel=H['speed']*stop/2
    maximum,area=combine(n,spacing,peak,width)
    # Assume parallel 6 ohm paths, each with +10% worst resistance. At least
    # this much absorption per enabled path throughout the 52..54 V band.
    need=ceil(maximum/P_MIN)
    check((need-1)*P_MIN<maximum<=need*P_MIN,'surviving capacity')
    # Overshoot after a 54 V crossing. The connected case assumes all capacitors
    # are available. The island case has no credit for external capacitance.
    def latency(p,c):
        return .5*c*(58**2-54**2)/p
    def delayed(p,c,dt):
        v=sqrt(54**2+2*dt*p/c)
        check(isclose(.5*c*(v*v-54**2),p*dt,rel_tol=1e-10),'link step')
        return v
    # To keep voltage from increasing after engagement, the lower turn-off
    # point need not be reached during the pulse. At 54 V or above, on-state
    # power rises monotonically with voltage. Check the worst plateau.
    hold=ceil(maximum/P_ON)
    check((hold-1)*P_ON<maximum<=hold*P_ON and hold<=need,'trip-point capacity')
    check(sqrt(maximum*R_HIGH/hold)<=54,'equilibrium')
    installed=hold+1
    return dict(nodes=n,gap_ms=spacing*1e3,load_Nm=load,model='winding' if losses else 'gross',
                amps=amps,stop_s=stop,travel_rad=travel,per_node_W=peak,width_ms=width*1e3,group_W=maximum,group_J=area,
                average_5s_W=area/5,paths=installed,band_paths=need+1,local_cost_fraction=1-installed/n,
                group_delay_us=latency(maximum,n*CAP)*1e6,
                island_delay_us=latency(peak,CAP)*1e6,
                group_at_100us_V=delayed(maximum,n*CAP,.0001),
                island_at_100us_V=delayed(peak,CAP,.0001))

def run():
    # Compare a stationary faulted-on path with a stop pulse.
    stuck_W=50.4**2/R_LOW
    p,t=pulse(9,True,30)
    resistance=H['R']+H['fet']+H['shunt']
    optimum=(1.8*kt(H)*H['speed']-.1)/(6*resistance)
    check(30<optimum<60 and pulse(9,True,optimum)[0]>pulse(9,True,60)[0],'peak generation')
    check(stuck_W*.1>p*t/2,'stuck dissipation')
    for n in (1,12,24):
        check(combine(n,0,p,t)[0]==n*p or isclose(combine(n,0,p,t)[0],n*p),'aligned')
        check(combine(n,t*2,p,t)[0]==p,'separate')
    w=None
    base=product((1,6,12,24),(0,.01,.05),(3,9),(True,False),(30,))
    extra=product((24,),(0,),(9,),(True,False),(18,24,optimum,60))
    for args in (*base,*extra):
        row=screen(*args)
        if w is None:
            w=csv.DictWriter(sys.stdout,fieldnames=row,lineterminator='\n')
            w.writeheader()
        w.writerow(row)

if __name__=='__main__':run()
