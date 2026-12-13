"""Late active shutdown, elevated link, reverse and forward branch, added source paths."""
import csv,sys,subprocess
from itertools import product
from collections import defaultdict
from math import isfinite
from fault_loop import one,CONFIGS
from sense_budget import inputs
from cases import check,ROOT

def grid():
    for gate,sign,nh in product((2.2,4.7,10),(1,-1),(0,.5,2,5)):
        for k in (('shared','kelvin') if nh else ('reference',)):
            for m,h in [('trap',.2),('trap',.1),('gear',.1)]:
                yield gate,sign,nh,k,m,h

def partial():
    # Compare a tap on the power path with both inductors modeled explicitly.
    for gate,sign,nh,shared in product((4.7,10,15),(1,-1),(2,5),(.25,.5,1,1.5)):
        for m,h in [('trap',.2),('trap',.1),('gear',.1)]:
            yield gate,sign,nh,shared,m,h

def run(path,scale=1,split=False,settle=3000):
    keys=('sink sign nH return method step driven_V opposite_V off_V off_min_V idle_A gate_end_V '
          'gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux veto_ns stop_ns '
          'peak_A channel_A fault_V initial_A_us branch_flux tail_A fault_uJ error').split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for g,s,n,k,m,h in (partial() if split else grid()):
            x=dict(zip(keys[:6],(g,s,n,k,m,h),strict=True))
            try:
                x.update(one(CONFIGS[3],max(10,g),s,.5,'active',60.3,m,h,scale=scale,sink=g,
                             detector=inputs('active'),source_nh=n,kelvin=k=='kelvin',ramp_start=True,common=k if split else 0,settle=settle))
                if not n:x.update(bounce_V=0,source_flux=0)
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                x['error']=type(exc).__name__
                print(x,str(exc)[:200],flush=True)
            w.writerow(x)
            f.flush()

def compare(*paths,split=False):
    groups=defaultdict(list)
    with (ROOT/'evidence'/'sense.csv').open() as f:
        original=[r for r in csv.DictReader(f) if r['geometry']=='mount' and r['route']=='active'
                  and r['uH']=='0.5']
    check(len(original)==12,'original nominal cases')
    for path in paths:
        with open(path) as f:
            for r,case in zip(csv.DictReader(f),partial() if split else grid(),strict=True):
                meta=tuple(r.values())[:6]
                check(meta==tuple(map(str,case)),'fault case identity')
                groups[meta[:4]].append(r)
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('sink sign nH return status fault_V off_V off_min_V peak_A channel_A idle_A stop_ns fault_uJ bounce_V residual'.split())
    for key,rows in groups.items():
        rows=[r for r in rows if not r['error']]
        if len({(r['step'],r['method']) for r in rows})<3:
            w.writerow([*key,'missing',*['']*10])
            continue
        refs=[r for r in original if key[2]=='0' and (r['gate'],r['sign'])==key[:2]]
        def values(k):
            data=[float(r[k]) for r in rows+refs if k in r]
            check(all(map(isfinite,data)),k)
            return data
        def spread(fields):
            return max(max(values(k))-min(values(k)) for k in fields.split())
        err=max(values('flux')+values('charge')+values('source_flux')+values('branch_flux'))
        ok=(spread('driven_V opposite_V fault_V off_V off_min_V gate_max_V gate_min_V gate_end_V bounce_V')<=.2
            and spread('heat_uJ damp_uJ fault_uJ')<=2 and spread('veto_ns stop_ns')<=1
            and spread('channel_A peak_A tail_A idle_A')<=.2 and err<=.005
            and max(map(abs,values('gate_end_V')))<.5)
        w.writerow([*key,'consistent' if ok else 'disagreement',max(values('fault_V')),
                    max(values('off_V')),min(values('off_min_V')),
                    *(max(values(k)) for k in 'peak_A channel_A idle_A stop_ns fault_uJ bounce_V'.split()),err])
if __name__=='__main__':
    if sys.argv[1]=='--long':run(sys.argv[2],settle=4000,split='--split' in sys.argv)
    elif sys.argv[1]=='--split':run(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1,True)
    elif sys.argv[1]=='--split-compare':compare(*sys.argv[2:],split=True)
    elif sys.argv[1]=='--compare':compare(*sys.argv[2:])
    else:run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1)
