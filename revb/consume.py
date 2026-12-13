"""Compare consuming each manual authorization against the stored-ready restart."""
import csv,sys,math
from itertools import product
from cases import check
from hold_budget import predicted
from trip_hold import simulate

def trials():
    return product(('none','A_output','B_output'),('rise','early','late','arming','startup','fresh'),
                   (.4,.6,1.12,2.6))

def run():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('path place width_ns coarse coarse_ns fine fine_ns'.split())
    for p,event,width in trials():
        if event=='fresh' and width<1:continue
        a,b=(simulate(p,event,width,.55,51,h,True,True,True) for h in (.04,.02))
        w.writerow([p,event,width,*a,*b])
        sys.stdout.flush()

def verify(rows):
    selected=(x for x in trials() if x[1]!='fresh' or x[2]>=1)
    for row,(p,event,width) in zip(rows,selected,strict=True):
        check((row['path'],row['place'],float(row['width_ns']))==(p,event,width),'spent identity')
        duration,_=predicted(500,width)
        # During initial startup the run capacitor is still charging.
        q=-math.expm1(-17.55/15) if event=='arming' else 1.
        caught=q*math.exp(-duration*11/15)<.5
        expected=('inhibited' if event=='startup' else 'fresh_reset' if event=='fresh'
                  else 'inhibited' if caught else 'missed')
        check(row['coarse']==row['fine']==expected and
              all(abs(float(row[k])-duration)<.18 for k in ('coarse_ns','fine_ns')),'spent permit')

def entry_cases():
    return product((100,250,500),(.4,.6,1.12,2.6),(0,1,5,9,11,12))

def entry_prediction(r,width,offset):
    duration,_=predicted(r,width)
    # Ready initially charged from startup, then decays throughout the manual
    # high and sees the strong drain once q has crossed its internal threshold.
    q=-math.expm1(-offset/15)*math.exp(-duration*11/15)
    high=max(0.,offset-15*math.log(2))
    ready=-math.expm1(-200.5/51)*math.exp(-(offset+20*high+21*duration)/51)
    allowed=q>.5 or 51*math.log(2*ready)>15*math.log(2*(1-q))
    return 'enabled' if allowed else 'inhibited'

def entry(steps=(.04,.02)):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('charge_ohm width_ns offset_ns expected coarse coarse_ns fine fine_ns'.split())
    for r,width,t in entry_cases():
        a,b=(simulate('none','arming',width,r*.0011,51,h,True,True,True,t) for h in steps)
        w.writerow([r,width,t,entry_prediction(r,width,t),*a,*b])
        sys.stdout.flush()

def verify_entry(rows):
    for row,x in zip(rows,entry_cases(),strict=True):
        check(tuple(row.values())[:3]==tuple(map(str,x)),'first clear identity')
        duration,_=predicted(*x[:2])
        check(row['coarse']==row['fine']==row['expected']==entry_prediction(*x)
              and all(abs(float(row[k])-duration)<.18 for k in ('coarse_ns','fine_ns')),
              'first clear response')

if __name__=="__main__":
    if sys.argv[1:]==["--entry"]:entry()
    elif sys.argv[1:]==["--fine"]:entry((.01,.005))
    else:run()
