"""Compare asymmetric turn-off impedance on the fast 0.5 uH branch fault."""
import csv,subprocess,sys
from itertools import product
from fault_loop import one,CONFIGS,compare

def grid():
    for c,gate,sign,route,bus in product(CONFIGS[2:4],(2.2,4.7,10),(1,-1),('mask','active'),(50.4,60.3)):
        for m,h in [('trap',.2),('trap',.1),('gear',.1)]:
            yield c,gate,sign,.5,route,bus,m,h

def run(path):
    keys='geometry gate sign uH route bus method step driven_V opposite_V off_V off_min_V idle_A gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge veto_ns stop_ns peak_A channel_A fault_V initial_A_us branch_flux tail_A fault_uJ error'.split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for c,gate,sign,_,route,bus,m,h in grid():
            x=dict(zip(keys[:8],(c[0],gate,sign,.5,route,bus,m,h),strict=True))
            try:x.update(one(c,10,sign,.5,route,bus,m,h,sink=gate))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as e:
                x['error']=type(e).__name__
                print(x,str(e)[:200],flush=True)
            w.writerow(x)
            f.flush()

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(sys.argv[2],grid=grid,count=48)
    else:run(sys.argv[1])
