"""Replay the late active trip with the same storage, drive and damping as normal edges."""
from fault_loop import coupled,analyze,CONFIGS
from sense_budget import inputs
from diode_bridge import storage_network
from cases import check
from itertools import product
from collections import defaultdict
import csv,sys,subprocess,math

def trial(g,s,bus,k,m,h,point,scale):
    config=CONFIGS[3]
    detector=inputs('active')
    method='trap' if m=='trap475' else m
    text=coupled(config,g,s,.5,'active',bus,method,h,scale,g,detector,source_nh=2,common=k)
    check(text.count('V=V(run)*V(slew)')==1,'driver')
    text=text.replace('V=V(run)*V(slew)','V=-2+14/12*V(run)*V(slew)')
    # Only the power side moves. Keep the isolated sensing and delay lines referenced to zero.
    if s>0:
        check(text.count('Breflect ph 0 ')==1 and text.count('V(join)*V(ph,0)')==1,'branch return')
        text=text.replace('Breflect ph 0 ','Breflect ph ret ').replace('V(join)*V(ph,0)','V(join)*V(ph,ret)')
    ref='diode' if point=='anode' else 'ph' if s>0 else 'hint' if point=='hint' else 'd1'
    text=text.replace(".ic v(gh)",".nodeset v(gh)")
    text=storage_network(text,s*60,48,method,0,2.2,1,m=='trap475',ref,2.5,-2,bus)
    check('Cslo plo ret 2.2n' in text and 'v(z,ret) i(Lload)' in text,'measurement return')
    return analyze(text,config,s,bus,.5,detector,False,0,2,k,low=-2)

def grid():
    return product((10,15),(1,-1),(50.4,60.3),(.25,.5),
                   (('gear',.1),('gear',.05),('trap475',.05)))

def run(path,point,scale):
    check(point in ('anode','cathode','hint'),'reference')
    keys=('gate sign bus common method step driven_V opposite_V off_V off_min_V idle_A gate_end_V '
          'gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux veto_ns stop_ns '
          'peak_A channel_A fault_V initial_A_us branch_flux tail_A fault_uJ error').split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for g,s,b,k,(m,h) in grid():
            x=dict(zip(keys[:6],(g,s,b,k,m,h),strict=True))
            try:x.update(trial(g,s,b,k,m,h,point,scale))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                x['error']=type(exc).__name__
                print(x,str(exc)[:180],flush=True)
            w.writerow(x)
            f.flush()

def compare(*paths):
    groups=defaultdict(list)
    for path in paths:
        with open(path) as f:
            for r,(*settings,(m,h)) in zip(csv.DictReader(f),grid(),strict=True):
                meta=tuple(r.values())[:6]
                check(meta==tuple(map(str,(*settings,m,h))),'storage fault identity')
                if not r['error']:groups[meta[:4]].append(r)
                else:groups.setdefault(meta[:4],[])
    w=csv.writer(sys.stdout,lineterminator='\n')
    fields='fault_V peak_A channel_A idle_A stop_ns fault_uJ tail_A'.split()
    w.writerow(['gate','sign','bus','common','status','peak_V',*fields,'residual'])
    for key,rows in groups.items():
        if len({(r['step'],r['method']) for r in rows})!=3:
            w.writerow([*key,'missing',*['']*(len(fields)+2)])
            continue
        def values(k):
            v=[float(r[k]) for r in rows]
            check(all(map(math.isfinite,v)),k)
            return v
        def spread(fields):
            return max(max(values(k))-min(values(k)) for k in fields.split())
        err=max(values('flux')+values('charge')+values('source_flux')+values('branch_flux'))
        ok=(spread('driven_V opposite_V fault_V off_V off_min_V gate_max_V gate_min_V gate_end_V bounce_V')<=.2
            and spread('heat_uJ damp_uJ fault_uJ')<=2 and spread('veto_ns stop_ns')<=1
            and spread('channel_A peak_A tail_A idle_A')<=.2 and err<=.005
            and max(abs(v+2) for v in values('gate_end_V'))<.5)
        w.writerow([*key,'consistent' if ok else 'disagreement',max(values('driven_V')+values('opposite_V')),
                    *(max(values(k)) for k in fields),err])

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(*sys.argv[2:])
    else:run(sys.argv[1],sys.argv[2],int(sys.argv[3]))
