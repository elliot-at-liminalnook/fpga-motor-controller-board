"""Elevated rail at both current signs, gate bias, drive and clamp tolerances."""
from commutation import simulate,CONFIGS
from itertools import product
import sys,csv,subprocess
from cases import check

def cases():
    # Driver resistance is a sensitivity bracket, not guaranteed maximum impedance.
    for config,gate,amps,(bias,pull),(clamp,ind) in product(
        CONFIGS[2:4],(10,15,22),(60,-60),((10,5),(12,2),(14,.55)),
        ((.4,1),(1.5,4))):
        for method,step in [('trap',.2),('trap',.1),('gear',.1)]:
            yield config,gate,amps,bias,pull,clamp,ind,method,step

def run(path):
    with open(path,'w') as f:
        keys='geometry gate amps bias pull clamp clamp_nH method step driven_V opposite_V off_V off_min_V idle_A gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge error'.split()
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for config,gate,amps,bias,pull,clamp,ind,method,step in cases():
            row=dict(zip(keys[:9],(config[0],gate,amps,bias,pull,clamp,ind,method,step),strict=True))
            try:
                row.update(simulate(config,amps,60.3,gate,clamp,step,method,bias,1,pull,ind))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                row['error']=type(exc).__name__
                print(row,str(exc)[:200],flush=True)
            w.writerow(row)
            f.flush()

def summarize(path):
    from collections import defaultdict
    from math import isfinite
    groups=defaultdict(list)
    with open(path) as f:
        for r,(config,*settings) in zip(csv.DictReader(f),cases(),strict=True):
            identity=tuple(r.values())[:9]
            check(identity==(config[0],*map(str,settings)),'case identity')
            groups[identity[:7]].append(r)
    results=[]
    for key,rows in groups.items():
        status='missing'
        passed=[r for r in rows if not r['error']]
        report=dict(case=key,complete=len(passed))
        if passed:
            def numbers(k):
                vals=[float(r[k]) for r in passed]
                check(all(map(isfinite,vals)),k)
                return vals
            def peak(k):return max(numbers(k))
            def spread(fields):return max(peak(k)-min(numbers(k)) for k in fields)
            dv=spread(('driven_V','opposite_V','off_V','off_min_V','gate_max_V','gate_min_V','gate_end_V'))
            de=spread(('heat_uJ','damp_uJ'))
            report.update(V=max(peak('driven_V'),peak('opposite_V')),off=peak('off_V'),
                          minimum=min(numbers('off_min_V')),heat=peak('heat_uJ'),damping=peak('damp_uJ'),
                          dv=dv,de=de,idle_A=peak('idle_A'))
            if len(passed)==3:
                status='consistent' if (dv<=.2 and de<=2 and max(peak('flux'),peak('charge'))<=.005
                    and max(map(abs,numbers('gate_end_V')))<.5) else 'disagreement'
        results.append(dict(report,status=status))
    check(len(results)==72,'group count')
    return results

if __name__=='__main__':
    if sys.argv[1]=='--compare':
        import json
        print(json.dumps(summarize(sys.argv[2]),indent=2,allow_nan=False))
    else:run(sys.argv[1])
