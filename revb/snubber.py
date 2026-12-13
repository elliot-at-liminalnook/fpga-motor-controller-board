"""Compare switch-terminal damping with matched diode recovery assumptions."""
from collections import defaultdict
import csv,sys,subprocess
from itertools import product
from math import isfinite
from cases import check
from diode_bridge import one

def grid(point=None):
    # Worst fitted transit time. Mount geometry. The return tap and total
    # source inductance are identical across all resistor and capacitor pairs.
    return product((10,15),(30,60,-30,-60),(0,2.2,4.7),
                   (('gear',.1),('gear',.05),('trap475' if point else 'trap495',.05)))

# Predeclared incomplete groups in relative5.csv. Do not repeat only the
# missing solver within a group. Preserve all overlap for comparison.
RETRY={(10,-30,2.2),(10,-30,4.7),(15,60,0),(15,-30,4.7)}

def run(path,scale=1,settle=3000,point=None,subset=False):
    check(point in (None,'anode','cathode','hint'),'reference')
    keys=('gate amps nF method step driven_V opposite_V off_V off_min_V idle_A gate_end_V '
          'gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux recovery_nC '
          'reverse_A channel_A diode_uJ rc_uJ rc_A rc_V rc_error error').split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for g,a,c,(m,h) in grid(point):
            r=dict(zip(keys[:5],(g,a,c,m,h),strict=True))
            if subset and ((g,a,c) not in RETRY or (point=='hint' and a!=-30)):
                w.writerow(dict(r,error='not_selected'))
                continue
            try:
                r.update(rc_uJ=0,rc_A=0,rc_V=0,rc_error=0)
                r.update(one(g,a,2,.25,48,'trap' if m.startswith('trap') else m,h,scale,settle,
                             damped=m.startswith('trap'),snub=c,
                             point=('ph' if a>0 else 'd1') if point=='cathode'
                             else 'diode' if point=='anode' else point))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                r['error']=type(exc).__name__
                print(r,str(exc)[:200],flush=True)
            w.writerow(r)
            f.flush()

def compare(*paths,relative=False):
    groups=defaultdict(list)
    for path in paths:
        with open(path) as f:
            for r,(g,a,c,(m,h)) in zip(csv.DictReader(f),grid(relative),strict=True):
                key=tuple(r.values())[:5]
                check(key==tuple(map(str,(g,a,c,m,h))),'snubber identity')
                if r['error']=='not_selected':
                    check(relative and ((g,a,c) not in RETRY or a==60),'skipped retry group')
                groups[key[:3]].append(r)
    report(groups,'gate amps nF')

def report(groups,header,extra='',drive_low=0):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow((header+' status peak_V off_V idle_A heat_uJ damp_uJ rc_uJ rc_A rc_V recovery_nC reverse_A channel_A diode_uJ'+extra+' dv de di dq residual').split())
    for key,rows in groups.items():
        rows=[r for r in rows if not r['error']]
        if len({(r['method'],r['step']) for r in rows})!=3:
            w.writerow([*key,'missing',*['']*(17+len(extra.split()))])
            continue
        def values(field):
            v=[float(r[field]) for r in rows]
            check(all(map(isfinite,v)),field)
            return v
        def spread(fields):
            return max(max(values(k))-min(values(k)) for k in fields.split())
        dv=spread('driven_V opposite_V off_V off_min_V gate_max_V gate_min_V gate_end_V bounce_V rc_V')
        de=spread('heat_uJ damp_uJ diode_uJ rc_uJ'+extra)
        di=spread('idle_A channel_A reverse_A rc_A')
        dq=spread('recovery_nC')
        residual=max(values('flux')+values('charge')+values('source_flux')+values('rc_error'))
        good=(dv<=.2 and de<=2 and di<=.2 and dq<=max(1,.01*max(values('recovery_nC')))
              and residual<=.005 and max(abs(v-drive_low) for v in values('gate_end_V'))<.5)
        w.writerow([*key,'consistent' if good else 'disagreement',
                    max(values('driven_V')+values('opposite_V')),
                    *(max(values(k)) for k in
                      ('off_V idle_A heat_uJ damp_uJ rc_uJ rc_A rc_V recovery_nC reverse_A channel_A diode_uJ'+extra).split()),
                    dv,de,di,dq,residual])

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(*sys.argv[2:])
    elif sys.argv[1]=='--relative':compare(*sys.argv[2:],relative=True)
    elif sys.argv[1]=='--fill':run(sys.argv[3],int(sys.argv[4]),0,sys.argv[2],True)
    elif sys.argv[1] in ('anode','cathode'):run(sys.argv[2],int(sys.argv[3]),0,sys.argv[1])
    else:run(sys.argv[1],*map(int,sys.argv[2:]))
