"""Off-channel threshold and local gate clamp sensitivity and light-load energy."""
from collections import defaultdict
from itertools import product
import csv,sys,subprocess
from cases import check
from diode_bridge import one
from snubber import report

HEADER='gate amps threshold_V clamp_nH'

def grid(mode='threshold'):
    check(mode in ('light','tap','threshold','bias','dual'),'trial')
    if mode=='dual':
        return product((10,15),(60,-60),(50.4,60.3),(.25,.5),
                       (('gear',.1),('gear',.05),('trap475',.05)))
    if mode=='bias':
        return product((10,15),(60,-60),(0,-2),(.25,.5,1.),
                       (('gear',.1),('gear',.05),('trap475',.05)))
    if mode=='light':
        return product((10,15),(5,-5,15,-15),(3.5,),(1,),
                       (('gear',.1),('gear',.05),('trap475',.05)))
    if mode=='tap':
        return product((10,15),(60,-60),(3.,),(.5,1.,1.5),
                       (('gear',.1),('gear',.05),('trap475',.05)))
    return product((10,15),(60,-60),(3.5,3.,2.5),(1,.25),
                   (('gear',.1),('gear',.05),('trap475',.05)))

def cases(mode,retry):
    if not retry:return grid(mode)
    check(mode=='dual','dual retry')
    missing={(10,-60,50.4,.25),(10,-60,60.3,.5)}
    return (x for x in grid(mode) if x[:4] in missing)

def run(path,point,scale,mode='threshold',*,retry=False):
    taps=mode in ('tap','bias','dual')
    check(point in ('anode','cathode','hint'),'numerical reference')
    header=HEADER.replace('clamp_nH','common_nH') if taps else HEADER
    if mode=='dual':header=header.replace('threshold_V','bus_V')
    if mode=='bias':header=header.replace('threshold_V','idle_bias_V')
    keys=(header+' method step driven_V opposite_V off_V off_min_V idle_A gate_end_V '
          'gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux recovery_nC '
          'reverse_A channel_A diode_uJ rc_uJ rc_A rc_V rc_error idle_uJ error').split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for g,a,v,l,(m,h) in cases(mode,retry):
            r=dict(zip(keys[:6],(g,a,v,l,m,h),strict=True))
            try:
                r.update(one(g,a,2,l if taps else .25,48,'trap' if m=='trap475' else m,h,scale,0,
                         damped=m=='trap475',snub=2.2,idle_vth=2.5 if mode in ('bias','dual') else v,
                         idle_bias=-2 if mode=='dual' else v if mode=='bias' else 0,
                         drive_low=-2 if mode=='dual' else 0,bus=v if mode=='dual' else 50.4,
                         clamp_nh=1 if taps else l,
                         point='diode' if point=='anode' else ('ph' if a>0 else
                         'hint' if mode=='light' or point=='hint' else 'd1')))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                r['error']=type(exc).__name__
                print(r,str(exc)[:150],flush=True)
            w.writerow(r)
            f.flush()

def compare(*paths,mode='threshold',retries=()):
    taps=mode in ('tap','bias','dual')
    groups=defaultdict(list)
    header=HEADER.replace('clamp_nH','common_nH') if taps else HEADER
    if mode=='dual':header=header.replace('threshold_V','bus_V')
    if mode=='bias':header=header.replace('threshold_V','idle_bias_V')
    for path in (*paths,*retries):
        with open(path) as f:
            for r,(*settings,(m,h)) in zip(csv.DictReader(f),cases(mode,path in retries),strict=True):
                check(tuple(r)[:4]==tuple(header.split()),'idle study')
                key=tuple(r.values())[:6]
                check(key==tuple(map(str,(*settings,m,h))),'idle identity')
                groups[key[:4]].append(r)
    report(groups,header,' idle_uJ',drive_low=-2 if mode=='dual' else 0)

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(*sys.argv[2:])
    elif sys.argv[1]=='--tap-summary':compare(*sys.argv[2:],mode='tap')
    elif sys.argv[1]=='--taps':run(sys.argv[2],sys.argv[3],int(sys.argv[4]),'tap')
    elif sys.argv[1]=='--light-summary':compare(*sys.argv[2:],mode='light')
    elif sys.argv[1]=='--light':run(sys.argv[2],sys.argv[3],int(sys.argv[4]),'light')
    elif sys.argv[1]=='--bias-summary':compare(*sys.argv[2:],mode='bias')
    elif sys.argv[1]=='--bias':run(sys.argv[2],sys.argv[3],int(sys.argv[4]),'bias')
    elif sys.argv[1]=='--dual-summary':compare(*sys.argv[2:],mode='dual')
    elif sys.argv[1]=='--dual':run(sys.argv[2],sys.argv[3],int(sys.argv[4]),'dual')
    else:run(sys.argv[1],sys.argv[2],int(sys.argv[3]))
