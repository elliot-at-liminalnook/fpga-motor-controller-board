"""What voltage threshold can erase the apparent trip-width margin?"""
import csv,sys,math
from itertools import product
from cases import check
from hold_budget import bounds
from trip_hold import simulate

# Illustration from TLV3603 typical conditions, not guaranteed device limits.
EDGE=.75/.8
HALF=1.25*.9

def grid():
    return product((75,100,250,500),(1,2,5),(.5,.6,.7),('entry','active'))

def estimate(r,pf,v,place):
    width=HALF-2*(v-.5)*EDGE
    required=bounds(r,pf,width,.2)[4]
    max_v=.5+(HALF-required)/(2*EDGE)
    check((width>=required)==(v<=max_v),'receiver inverse')
    charge=-math.expm1(-(width-.2)/(1.1*r*(1.1+pf)*.001))
    duration=width+max(0.,45*(1.1+pf)*math.log(charge/.6))
    if place=='entry':
        # A simultaneous trip drains the charged authorization as the run
        # latch starts empty. Compare remaining ready time to run rise time.
        left=-math.expm1(-200.5/51)*math.exp(-duration*21/51)
        missed=51*math.log(2*left)>15*math.log(2)
        failure='enabled'
    else:
        missed=math.exp(-duration*11/15)>.5
        failure='missed'
    return width,required,max_v,duration,failure if missed else 'inhibited'

def run():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('ohm stray_pF threshold place width_ns required_ns max_threshold hold_ns expected coarse coarse_ns fine fine_ns'.split())
    for x in grid():
        r,pf,v,place=x
        y=estimate(*x)
        entry=place=='entry'
        row=[*x,*y]
        for step in (.02,.01):
            row.extend(simulate('none','arming' if entry else 'rise',y[0],.0011*r,51,step,
                                True,True,True,0 if entry else None,
                                extra_pf=pf,receiver=(EDGE,HALF,v)))
        w.writerow(row)
        sys.stdout.flush()

def verify(rows):
    for row,x in zip(rows,grid(),strict=True):
        check(tuple(row.values())[:9]==tuple(map(str,(*x,*estimate(*x)))),'receiver identity')
        check(row['coarse']==row['fine']==row['expected'],'receiver outcome')
        check(all(abs(float(row[k])-float(row['hold_ns']))<.18
                  for k in ('coarse_ns','fine_ns')),'receiver time')
        if float(row['width_ns'])>=float(row['required_ns']):
            check(row['fine']=='inhibited','receiver bound')



def tradeoff():
    # Independent inverse for a desired time to keep the direct veto asserted.
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('half_ns threshold stray_pF target_ns max_charge_ohm peak_mA'.split())
    for half,v,pf,need in product((1.,HALF,1.5),(.5,.6,.7),(1,2,5),(2.7,7.9)):
        width=half-2*(v-.5)*EDGE
        amplitude=.6*math.exp((need-width)/(45*(.9+pf)))
        max_r=-(width-.2)/(1.1*(1.1+pf)*.001*math.log1p(-amplitude))
        def duration(r):
            return bounds(r,pf,width,.2)[-2]
        check(abs(duration(max_r)-need)<1.e-9 and duration(max_r*.99)>need>
              duration(max_r*1.01),'receiver charge limit')
        w.writerow([half,v,pf,need,max_r,3300/(.9*max_r)])



def guard_cases():
    return product(('none','A_output','B_output'),(0,1,5,9,11,12,'early','rise','late','fresh','startup'))

def guard():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('path offset_or_event coarse coarse_ns fine fine_ns'.split())
    for path,event in guard_cases():
        entry=isinstance(event,int)
        row=[path,event]
        for step in (.02,.01):
            row.extend(simulate(path,'arming' if entry else event,.625,.11,51,step,
                                True,True,True,event if entry else None,extra_pf=2,
                                receiver=(EDGE,1.,.7)))
        w.writerow(row)
        sys.stdout.flush()

def verify_guard(rows):
    hold=bounds(100,2,.625,.2)[-2]
    check(hold>7.9,'overlap target')
    actual=.625+45*3.1*math.log(-math.expm1(-.425/.341)/.6)
    check(actual>=hold,'conservative envelope')
    for row,(path,event) in zip(rows,guard_cases(),strict=True):
        check((row['path'],row['offset_or_event'])==(path,str(event)),'guard identity')
        check(row['coarse']==row['fine']==('fresh_reset' if event=='fresh' else 'inhibited'),
              'guard latch')
        check(all(abs(float(row[k])-actual)<.18 for k in ('coarse_ns','fine_ns')),'guard timing')

if __name__=="__main__":
    if sys.argv[1:]==['--guard']:guard()
    elif sys.argv[1:]==['--tradeoff']:tradeoff()
    else:
        check(len(sys.argv)==1,'unknown receiver trial')
        run()
