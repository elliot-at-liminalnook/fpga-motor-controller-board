"""Trip-capture sensitivity after detection, preserving a deliberately missed runt."""
from math import log
from itertools import product
import csv,sys
from cases import check
from manual_veto import observe

def vectors():
    return product(('held','during','coincident','bounce','startup_high','fresh','pulse2',
                    'pulse5','pulse12','runt'),('none','A_output','B_output'),(100,150,250))

def validate(case,r,state,delay):
    if case=='startup_high' or case=='runt':
        check(state==('missed' if case=='runt' else 'inhibited') and delay is None,'edge control')
        return
    # Event crosses half scale after 0.5 ns. The run latch discharges across
    # the parallel combination. A 2 ns plateau remains over threshold 3 ns.
    expected=.5+15*log(2)*r/(1000+r)
    check(abs(delay-expected)<.22,(case,r,delay,expected))
    check(state==('fresh_reset' if case=='fresh' else 'inhibited'),'inhibit or fresh clear')

def run(factor=1):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('case broken ohms outcome coarse_ns refined_ns'.split())
    for case,path,r in vectors():
        steps=(.1,.05) if case=='runt' else (.25,.125)
        (s,a),(u,b)=[observe(case,path,h,40,r,factor) for h in steps]
        w.writerow([case,path,r,s,a,b])
        check(s==u and ((a is None and b is None) or abs(a-b)<.3),'repeat')
        validate(case,r,s,b)

if __name__=='__main__':run(*map(int,sys.argv[1:]))
