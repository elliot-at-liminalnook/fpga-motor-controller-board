"""Compare threshold uncertainty with retained short and ordinary switching evidence."""
import csv,sys,subprocess
from itertools import product
from cases import H,check
from fault_loop import CONFIGS,one,compare

def interval(nominal,gain,offset_mV,error):
    amperes=(5/gain+offset_mV)*.001/H['shunt']
    return (nominal-amperes)/(1+error),(nominal+amperes)/(1-error)

def inputs(route):
    nominal=66 if route=='mask' else 69
    direct=interval(nominal,1,0,0)
    lo,hi=interval(nominal,10,.25,.02)
    check(direct[0]<H['peak']<lo<nominal<hi,'threshold tolerance')
    return hi,25 if route=='mask' else 40,10

def grid():
    for config,sink,sign,L,route in product(CONFIGS[2:4],(4.7,10),(1,-1),(.5,2,4),('mask','active')):
        for m,h in [('trap',.2),('trap',.1),('gear',.1)]:
            yield config,sink,sign,L,route,60.3,m,h

def run(path):
    keys='geometry gate sign uH route bus method step driven_V opposite_V off_V off_min_V idle_A gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge veto_ns stop_ns peak_A channel_A fault_V initial_A_us branch_flux tail_A fault_uJ error'.split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for c,sink,sign,L,route,bus,m,h in grid():
            x=dict(zip(keys[:8],(c[0],sink,sign,L,route,bus,m,h),strict=True))
            try:x.update(one(c,10,sign,L,route,bus,m,h,sink=sink,detector=inputs(route)))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                x['error']=type(exc).__name__
                print(x,str(exc)[:200],flush=True)
            w.writerow(x)
            f.flush()

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(sys.argv[2],grid=grid,count=48)
    else:run(sys.argv[1])
