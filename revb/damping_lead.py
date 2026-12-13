"""Stress the 15 ohm candidate with additional damping loop inductance."""
from collections import defaultdict
from itertools import product
import csv,subprocess,sys
from cases import check
from diode_bridge import one
from snubber import report

HEADER='amps bus_V nF lead_nH'
FIELDS=(HEADER+' method step driven_V opposite_V off_V off_min_V idle_A gate_end_V '
        'gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux recovery_nC '
        'reverse_A channel_A diode_uJ rc_uJ rc_A rc_V rc_error idle_uJ error').split()

def grid():
    return product((60,-60),(50.4,60.3),(2.2,4.7),(1,3,5),
                   (('gear',.1),('gear',.05),('trap475',.05)))

def attempts(retry):
    if not retry:return grid()
    return (x for x in grid() if x[0]==-60 and
            ((x[1]==60.3 and x[2:4]!=(2.2,1)) or x[1:4]==(50.4,4.7,1)))

def run(path,scale,retry=False):
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n')
        w.writeheader()
        for a,v,c,l,(m,h) in attempts(retry):
            r=dict(zip(FIELDS[:6],(a,v,c,l,m,h),strict=True))
            try:
                r.update(one(15,a,2,.25,48,'trap' if m=='trap475' else m,h,scale,0,
                             damped=m=='trap475',snub=c,lead=l,idle_vth=2.5,idle_bias=-2,
                             drive_low=-2,bus=v,clamp_nh=1,point='d1' if retry else 'diode'))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                r['error']=type(exc).__name__
                print(r,str(exc)[:180],flush=True)
            w.writerow(r)
            f.flush()

def compare(*paths):
    groups=defaultdict(list)
    for j,path in enumerate(paths):
        with open(path) as f:
            for r,(*settings,(m,h)) in zip(csv.DictReader(f),attempts(j>0),strict=True):
                check(list(r)==FIELDS and tuple(r.values())[:6]==tuple(map(str,(*settings,m,h))),
                      'damping lead trial')
                groups[tuple(r.values())[:4]].append(r)
    report(groups,HEADER,' idle_uJ',drive_low=-2)

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(*sys.argv[2:])
    elif sys.argv[1]=='--retry':run(sys.argv[2],float(sys.argv[3]),True)
    else:run(sys.argv[1],float(sys.argv[2]))
