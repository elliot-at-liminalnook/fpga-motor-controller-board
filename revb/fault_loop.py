"""Offline induced branch fault with explicit current sensing and driver delay."""
import sys,csv,subprocess
from itertools import product
from collections import defaultdict
import numpy as np
from commutation import deck,measure,CONFIGS
from cases import check
from veto import net

def coupled(config,gate,sign,ind,route,bus,method,step,scale=1,sink=None,detector=None,*,
            source_nh=0,kelvin=False,ramp_start=False,common=0,settle=3000):
    # Load is an imposed 60 A current. A previously unenergized branch closes
    # from the phase to the opposite rail. An ideal transformer ratio ramps
    # from zero to one over 1 ns. Both sides see the same instantaneous power.
    text=deck(config,sign*60,bus,gate,.4,step,method,scale=scale,source_nh=source_nh,kelvin=kelvin,common=common)
    if ramp_start:
        from source_study import preload
        text=preload(text,sign*60,step,settle)
    key,d,s=('h','ph','0') if sign>0 else ('l','d1','ph')
    pin='ph' if sign>0 else '0'
    if common:pin='tap'+key
    if source_nh and kelvin:pin='s'+key
    broken='B_output' if route=='mask' else 'A_output'
    latch=net('current',broken,step).split('.tran')[0].splitlines()
    lines=[x for x in latch if not x.startswith(('Vfault','*'))]
    if detector:
        # Only the surviving path is modified. Delay beyond its filter is
        # modeled with an additional transport delay on the shutoff command.
        limit,tau,extra=detector
        tag='A' if route=='mask' else 'B'
        i,=[i for i,x in enumerate(lines) if x.startswith('Cf'+tag+' ')]
        lines[i]=f'Cf{tag} f{tag} 0 {tau}p'
        i,=[i for i,x in enumerate(lines) if x.startswith('Bok'+tag+' ')]
        lines[i]=f'Bok{tag} ok{tag} 0 V=(abs(V(f{tag}))<{limit}) ? 1 : 0'
    else:extra=0
    lines.extend(['Vjoin join 0 PWL(0 0 1500n 0 1501n 1)',
                  f'Bbranch bx 0 V=V(join)*V({d},{s})',
                  f'Lload bx rx {ind}u','Rload rx 0 .01',
                  f'Breflect {d} {s} I=V(join)*I(Lload)',
                  f'Bcurrent current 0 V={sign}*(60+V(join)*I(Lload))',
                  'Rdisable dis pin 0.001' if route=='mask' else
                  f'Rdisable dis pin {50 if route=="active" else 2200}',
                  'Cpin pin 0 100p',
                  'Bpermission permit 0 V=(V(mask)>0.5 && V(pin)<0.7) ? 1 : 0',
                  f'Tprop permit 0 arrived 0 Z0=50 TD={45+extra}n','Rterm arrived 0 50',
                  'Rslew arrived slew 1k','Cslew slew 0 1.82p',
                  'Vrun run 0 PULSE(0 12 500n 4n 4n 5u 20u)',
                  f'Bcmd{key} u{key} {pin} V=V(run)*V(slew)'])
    if sink is not None:
        # Trial path in parallel during turn-off, smoothly enabled as the driver falls.
        # Total path varies between gate+2 and sink+0.55 ohms.
        conductance=1/(sink+.55)-1/(gate+2)
        lines.append(f'Bpull u{key} pad{key} I=V(u{key},pad{key})*{conductance}*(1-min(1,max(0,V(slew))))')
    original,=[x for x in text.splitlines() if x.startswith(f'Vcmd{key} ')]
    text=text.replace(original,'\n'.join(lines))
    if ramp_start:
        text=(text.replace(' 500n 4n',f' {settle+500}n 4n').replace(' 1500n 0 1501n',f' {settle+1500}n 0 {settle+1501}n')
              .replace('0.2u 1n',f'{settle/1000+.2}u 1n'))
    return text.replace('v(z)\n','v(z) i(Lload) v(bx) v(permit) v(slew) v(current)\n')

def one(config,gate,sign,ind,route,bus,method,step,scale=1,sink=None,detector=None,*,
            source_nh=0,kelvin=False,ramp_start=False,common=0,settle=3000):
    text=coupled(config,gate,sign,ind,route,bus,method,step,scale,sink,detector,
                 source_nh=source_nh,kelvin=kelvin,ramp_start=ramp_start,common=common,settle=settle)
    return analyze(text,config,sign,bus,ind,detector,ramp_start,settle,source_nh,common)

def analyze(text,config,sign,bus,ind,detector,ramp_start,settle,source_nh,common,low=0):
    def observe(t,h,l,gh,gl,ih,il,branch,v,permit,slew,sensor):
        ns=t*1e9-(1500+settle if ramp_start else 1500)
        sel=ns>=0
        pre=(ns>-20)&(ns<0)
        check(pre.any() and np.max(abs(ih[pre]-60))<1 and np.min(permit[pre])>.99,'conduction')
        check(max(abs(branch[~sel]))<.01,'branch initially open')
        check(np.max(abs(sensor[ns>2]-sign*(60+branch[ns>2])))<.01,'sensor')
        flux=np.trapezoid(v-.01*branch,t)
        residual=abs(flux-(branch[-1]-branch[0])*ind*1e-6)/(max(branch)*ind*1e-6)
        check(residual<.005,'fault flux')
        at=np.flatnonzero(sel & (permit<.5))
        check(len(at)>0 and np.max(permit[at[0]:])<.5,'independent latch')
        edge=np.flatnonzero(sel & (slew<.5))
        check(len(edge)>0 and abs(ns[edge[0]]-ns[at[0]]-46.26-(detector[2] if detector else 0))<1,'line delay')
        end=np.flatnonzero(sel & (abs(ih)>=.1*abs(sensor)))
        check(len(end)>0 and end[-1]<len(t)-2 and abs(ih[-1])<.1,'transfer')
        # Independent comparison to ideal applied bus for initial 20 ns.
        ramp=(np.interp(25,ns,branch)-np.interp(5,ns,branch))*50
        check(abs(ramp*ind/bus-1)<.12,'initial ramp')
        return dict(veto_ns=ns[at[0]],stop_ns=ns[end[-1]+1],peak_A=max(abs(sensor)),
                    channel_A=max(ih[sel]),fault_V=max(max(h[sel]),max(l[sel])),
                    initial_A_us=ramp,branch_flux=residual,tail_A=branch[-1],
                    fault_uJ=np.trapezoid(np.maximum(ih[sel]*h[sel],0),t[sel])*1e6)
    return measure(text,config,sign*60,bus,12,observe,5,source_nh=source_nh,common=common,
                   idle_bias=low,drive_low=low)

def vectors():
    for c,gate,sign,L,route,bus in product(CONFIGS[2:4],(10,22),(1,-1),(.5,2,4),
                                            ('mask','active','passive'),(50.4,60.3)):
        for method,step in [('trap',.2),('trap',.1),('gear',.1)]:
            yield c,gate,sign,L,route,bus,method,step

def run(path):
    keys='geometry gate sign uH route bus method step driven_V opposite_V off_V off_min_V idle_A gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge veto_ns stop_ns peak_A channel_A fault_V initial_A_us branch_flux tail_A fault_uJ error'.split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for v in vectors():
            row=dict(zip(keys[:8],(v[0][0],*v[1:]),strict=True))
            try:row.update(one(*v))
            except (AssertionError,RuntimeError,ValueError,subprocess.TimeoutExpired) as exc:
                row['error']=type(exc).__name__
                print(row,str(exc)[:220],flush=True)
            w.writerow(row)
            f.flush()

def retry(path,target,scale="10",*,grid=vectors,asymmetric=False,threshold=None):
    # Repeat the entire affected group to preserve cross-formulation overlap.
    with open(path) as f:
        raw=csv.DictReader(f)
        rows=list(raw)
        fields=raw.fieldnames
    failed={tuple(r.values())[:6] for r in rows if r['error']}
    with open(target,'w') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
        w.writeheader()
        for row,v in zip(rows,grid(),strict=True):
            check(tuple(row.values())[:8]==(v[0][0],*map(str,v[1:])),'retry identity')
            if tuple(row.values())[:6] not in failed:continue
            new={k:row[k] for k in fields[:8]}
            try:
                if asymmetric:
                    config,sink,sign,L,route,bus,method,step=v
                    new.update(one(config,10,sign,L,route,bus,method,step,scale=int(scale),
                                   sink=sink,detector=threshold(route) if threshold else None))
                else:new.update(one(*v,scale=int(scale)))
            except (AssertionError,RuntimeError,ValueError,subprocess.TimeoutExpired) as exc:
                new['error']=type(exc).__name__
                print(new,str(exc)[:220],flush=True)
            w.writerow(new)

def compare(path,secondary=None,grid=vectors,count=144):
    groups=defaultdict(list)
    with open(path) as f:
        for r,v in zip(csv.DictReader(f),grid(),strict=True):
            metadata=tuple(r.values())[:8]
            check(metadata==(v[0][0],*map(str,v[1:])),'identity')
            groups[metadata[:6]].append(r)
    check(len(groups)==count,'case grid')
    repeats=secondary if isinstance(secondary,(tuple,list)) else ([secondary] if secondary else [])
    for repeat in repeats:
        with open(repeat) as f:
            expected={tuple(r.values())[:8] for rows in groups.values() if any(r['error'] for r in rows)
                      for r in rows}
            for row in csv.DictReader(f):
                meta=tuple(row.values())[:8]
                check(meta in expected,'unmatched retry')
                expected.remove(meta)
                groups[meta[:6]].append(row)
            check(not expected,'missing retry group')
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('geometry gate sign uH route bus status veto_ns stop_ns peak_A channel_A fault_V fault_uJ tail_A'.split())
    for key,rows in groups.items():
        rows=[r for r in rows if not r['error']]
        if len({(x['step'],x['method']) for x in rows})<3:
            w.writerow([*key,'missing',*['']*7])
            continue
        def numbers(k):
            v=[float(r[k]) for r in rows]
            check(all(np.isfinite(v)),k)
            return v
        def spread(fields):
            return max(max(numbers(k))-min(numbers(k)) for k in fields.split())
        good=(spread('fault_V driven_V opposite_V off_V off_min_V gate_max_V gate_min_V gate_end_V')<=.2
              and spread('heat_uJ damp_uJ fault_uJ')<=2 and spread('veto_ns stop_ns')<=1
              and spread('channel_A peak_A tail_A')<=.2
              and max(numbers('flux')+numbers('charge')+numbers('branch_flux'))<=.005
              and max(map(abs,numbers('gate_end_V')))<.5)
        w.writerow([*key,'consistent' if good else 'disagreement',
                    *(max(numbers(k)) for k in 'veto_ns stop_ns peak_A channel_A fault_V fault_uJ tail_A'.split())])

if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(*sys.argv[2:])
    elif sys.argv[1]=='--retry':retry(*sys.argv[2:])
    else:run(sys.argv[1])
