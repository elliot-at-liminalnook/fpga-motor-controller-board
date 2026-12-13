"""Off-channel threshold and local gate clamp sensitivity at 60 A."""
from collections import defaultdict
from itertools import product
import csv,sys,subprocess
from cases import check
from diode_bridge import one
from snubber import report

HEADER='gate amps threshold_V clamp_nH'

def grid():
    return product((10,15),(60,-60),(3.5,3.,2.5),(1,.25),
                   (('gear',.1),('gear',.05),('trap475',.05)))

def run(path,point,scale):
    check(point in ('anode','cathode'),'numerical reference')
    keys=(HEADER+' method step driven_V opposite_V off_V off_min_V idle_A gate_end_V '
          'gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux recovery_nC '
          'reverse_A channel_A diode_uJ rc_uJ rc_A rc_V rc_error idle_uJ error').split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for g,a,v,l,(m,h) in grid():
            r=dict(zip(keys[:6],(g,a,v,l,m,h),strict=True))
            try:
                r.update(one(g,a,2,.25,48,'trap' if m=='trap475' else m,h,scale,0,
                         damped=m=='trap475',snub=2.2,idle_vth=v,clamp_nh=l,
                         point='diode' if point=='anode' else ('ph' if a>0 else 'd1')))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                r['error']=type(exc).__name__
                print(r,str(exc)[:150],flush=True)
            w.writerow(r)
            f.flush()

def compare(*paths):
    groups=defaultdict(list)
    for path in paths:
        with open(path) as f:
            for r,(*settings,(m,h)) in zip(csv.DictReader(f),grid(),strict=True):
                key=tuple(r.values())[:6]
                check(key==tuple(map(str,(*settings,m,h))),'idle identity')
                groups[key[:4]].append(r)
    report(groups,HEADER,' idle_uJ')

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(*sys.argv[2:])
    else:run(sys.argv[1],sys.argv[2],int(sys.argv[3]))
