"""Power loss at a fixed posture. All quantities referred to the joint.
Hypothetical brake torque grows linearly after delay and free play.
"""
from itertools import product
from math import sqrt,isclose,radians,degrees
import csv,sys
from cases import H,check
from support import descent

J=H['inertia']
BRAKE=18
TRAVEL=radians(1)

def stop(load,speed,delay,rise,play):
    # Positive direction follows the unopposed load. Constant torque and
    # inertia, no powered support, friction or drag before brake contact.
    check(0<=load<BRAKE and min(speed,delay,rise,play)>=0,'motion inputs')
    if speed==load==0:return 0.,0.,delay
    a=load/J
    start=speed+a*delay
    contact=sqrt(start**2+2*a*play)
    free=delay*(speed+start)/2+play
    work=angle=duration=0.
    end=contact
    if rise:
        # During engagement, speed = contact + a*t - b*t^2/2.
        b=BRAKE/(J*rise)
        duration=min(rise,(a+sqrt(a*a+2*b*contact))/b)
        u=duration
        angle=contact*u+a*u*u/2-b*u**3/6
        work=J*b*(contact*u*u/2+a*u**3/3-b*u**4/8)
        end=max(0.,contact+a*u-b*u*u/2)
        if u<rise:check(end<1e-9,'ramp stop')
    tail=J*end/(BRAKE-load)
    work+=BRAKE*tail*end/2
    travel=free+angle+tail*end/2
    check(isclose(work,J*speed**2/2+load*travel,abs_tol=1e-10),'brake energy')
    check(isclose(BRAKE*((duration**2/(2*rise) if rise else 0)+tail),
                  J*contact+load*(duration+tail),abs_tol=1e-10),'brake impulse')
    return travel,work,delay+(2*play/(start+contact) if play else 0)+duration+tail

def screen(load,delay,rise,play):
    def trial(speed):return stop(load,speed,delay,rise,play)
    rest=trial(0)[0]
    if rest>TRAVEL:return None
    lo,hi=0.,H['speed']
    check(trial(hi)[0]>TRAVEL,'speed bracket')
    for _ in range(50):
        x=(lo+hi)/2
        if trial(x)[0]<=TRAVEL:lo=x
        else:hi=x
    check(isclose(trial(lo)[0],TRAVEL,abs_tol=1e-11),'speed boundary')
    return lo

def run():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('balance_Nm gravity_Nm net_Nm delay_ms rise_ms play_deg rest_deg at_1_deg at_12_deg work_12_J max_speed_rad_s'.split())
    for balance,gravity,delay,rise,play in product((0,4.5,6,9),(0,3,9),(.005,.020),(0,.010),(0,.25)):
        load=abs(gravity-balance)
        args=load,delay,rise,radians(play)
        results=[]
        for speed in (0,1,H['speed']):
            travel,work,t=stop(load,speed,*args[1:])
            base=descent(speed,load,delay,BRAKE,BRAKE,40,J)
            check(degrees(travel)+1e-9>=base['travel_deg'],'lost travel')
            if not rise and not play:
                for x,y in zip((degrees(travel),work,t*1000),
                               (base['travel_deg'],base['work_J'],base['stop_ms'])):
                    check(isclose(x,y,abs_tol=1e-9),'zero rise limit')
            results.append(degrees(travel))
        w.writerow([balance,gravity,gravity-balance,delay*1000,rise*1000,play,
                    *results,work,screen(*args)])
if __name__=='__main__':run()
