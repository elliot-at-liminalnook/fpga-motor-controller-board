"""Matched turn-on experiment. Charge-storage sensitivity, not a device model."""
from itertools import product
from collections import defaultdict
from math import isfinite
import numpy as np
import csv,sys,subprocess
from cases import check,ROOT
from commutation import deck,measure,CONFIGS
from source_study import preload,sink_path
from diode_storage import fit

def grid():
    return product((10,15),(30,-30,60,-60),(2,5),(.25,1.5),(0,30,48),
                   (('trap',.2),('trap',.1),('gear',.1)))

def reference(text,point):
    """Move the numerical reference only. The isolated charge computers keep
    their own zero and sense differences. No physical connections added."""
    check(point in ('ph','d1','diode'),'numerical reference')
    out=['* Relative to '+point,f'Vref {point} 0 0']
    changed=set()
    for line in text.splitlines():
        if line.startswith(('Vbus ','Iload ','Clocal ','Ltl ','Cslo ')):
            k,a,b,rest=line.split(' ',3)
            check(b=='0','external return')
            line=f'{k} {a} ret {rest}'
            changed.add(k)
        if line.startswith('.nodeset'):continue
        if line.startswith('wrdata'):
            for k in ('sl','z','tapl','plo'):
                line=line.replace(f'v({k})',f'v({k},ret)')
        out.append(line)
    check({'Vbus','Iload','Clocal','Ltl'}<=changed,'return topology')
    return '\n'.join(out)+'\n'

def storage_network(text,a,tau,m,settle,snub,lead,damped,point,idle_vth,idle_bias,bus):
    text=text.replace('D(Is=',f'D(TT={tau}n Is=')
    # Probe only the idle diode. Its channel current and the existing nonlinear
    # capacitors bypass the probe. Both diodes have the same transit time.
    label,src=('Dl','sl') if a>0 else ('Dh','sh')
    if idle_bias:
        # Idle-side sensitivity only. The low drive and the ideal clamp
        # terminate on the same negative supply relative to the source tap.
        check(idle_bias in (-2,-4),'off bias study')
        side=label[1]
        cmd=f'Vcmd{side} u{side} tap{side} '
        clamp=f'Rcl{side} cl{side} '
        check(text.count(cmd+'0\n')==1 and text.count(clamp+'tap'+side+' ')==1,
              'idle driver topology')
        text=text.replace(cmd+'0\n',cmd+str(idle_bias)+'\n')
        text=text.replace(clamp+'tap'+side+' ',clamp+'u'+side+' ')
    if idle_vth is not None:
        # Only the idle channel changes. Keep the driven FET and diode fixed.
        check(2<=idle_vth<=4,'idle sensitivity')
        new=f'.func idlelaw(t) {{max(t-{idle_vth},0)*max(t-{idle_vth},0)}}'
        channel='B'+label[1]+' '
        lines=text.splitlines()
        check(sum(x.startswith(channel) for x in lines)==1,'idle channel')
        text='\n'.join(x.replace('sat(','idlelaw(') if x.startswith(channel) else x
                         for x in lines)+'\n'
        text=text.replace('.func sat(',new+'\n.func sat(')
        check(text.count('idlelaw(')==3 and text.count('sat(')==3,'channel split')
    old=f'{label} {src} '
    check(text.count(old)==1,'diode mapping')
    text=text.replace(old,f'Vsense {src} diode 0\n{label} diode ')
    text=text.replace('v(z)\n','v(z) i(Vsense)\n')
    if damped:
        check(m=='trap','XMU applies only to trapezoidal integration')
        xmu='.475' if point else '.495'
        text=text.replace('.options method=trap ',f'.options method=trap xmu={xmu} ')
    if snub:
        # One series RLC path per device. Connect to the terminals outside
        # the modeled source inductance, including the freewheel device.
        lines=[]
        for tag,d,s in [('hi','d1','ph'),('lo','ph','0')]:
            lines.extend([f'Ls{tag} {d} n{tag} {lead}n',f'Rs{tag} n{tag} p{tag} 2',
                          f'Cs{tag} p{tag} {s} {snub}n'])
        text=text.replace('.options ','\n'.join(lines)+'\n.options ')
        text=text.replace('i(Vsense)\n','i(Vsense) i(Lshi) v(phi,ph) i(Lslo) v(plo)\n')
    if point=='hint':
        check(a in (-5,-15,-30,-60) and not settle,'loaded DC hint')
        text=reference(text,'d1')
        # Newton starting guesses only. Never constrain the transient.
        drop={-5:'.81',-15:'.84',-30:'.86',-60:'.88'}[a]
        rail=-bus+.0015*a
        text=text.replace('.options ',f'.nodeset v(ret)={rail:g} v(gh)={float(drop)+idle_bias:g} v(ph)={drop}\n.options ')
    elif point:text=reference(text,point)
    return text

def one(g,a,n,k,tau,m,h,scale=1,settle=3000,*,snub=0,lead=1,damped=False,point=None,
        idle_vth=None,clamp_nh=1,idle_bias=0,drive_low=0,bus=50.4):
    c=CONFIGS[3]
    text=deck(c,a,bus,g,.4,h,m,scale=scale,source_nh=n,common=k,clamp_nH=clamp_nh)
    text=sink_path(text,g,a)
    if drive_low:
        check(drive_low==idle_bias==-2 and not settle and text.count('PULSE(0 12 ')==1,
              'symmetric gate supplies')
        text=text.replace('PULSE(0 12 ',f'PULSE({drive_low} 12 ')
    # Alternate loaded DC start avoids an artificial current-source ramp.
    # The gate voltage hint is not a constraint on the operating point.
    text=preload(text,a,h,settle) if settle else text.replace('.ic v(gh)','.nodeset v(gh)')
    text=storage_network(text,a,tau,m,settle,snub,lead,damped,point,idle_vth,idle_bias,bus)
    def probe(t,driven,idle,gh,gl,ih,il,d,*extra):
        ns=t*1e9-settle
        check(abs(d[0]-abs(a))<.1,'freewheel')
        # Stop before the commanded turn-off. Integrate every reverse excursion.
        sel=ns<670
        q=np.trapezoid(np.maximum(-d[sel],0),ns[sel])
        at=np.flatnonzero(sel & (d<0))
        if tau:check(len(at)>0 and q>0,'storage')
        r=dict(recovery_nC=q,reverse_A=max(-d[sel]),channel_A=max(ih[sel]),
                    diode_uJ=np.trapezoid(-d*idle,t)*1e6)
        if idle_vth is not None:
            r.update(idle_uJ=np.trapezoid(np.maximum(idle*il,0),t)*1e6)
        if snub:
            top,vt,bot,vb=extra
            def charge(i,v):
                integrated=np.cumsum(.5*(i[1:]+i[:-1])*np.diff(t))
                expected=snub*1e-9*(v[1:]-v[0])
                return max(abs(integrated-expected))/max(abs(expected))
            r.update(rc_uJ=2e6*np.trapezoid(top**2+bot**2,t),
                     rc_A=max(max(abs(top)),max(abs(bot))),
                     rc_V=max(max(abs(vt)),max(abs(vb))),
                     rc_error=max(charge(top,vt),charge(bot,vb)))
        return r
    return measure(text,c,a,bus,12,probe,5 if snub else 1,source_nh=n,common=k,idle_bias=idle_bias,drive_low=drive_low)

def run(path,scale=1,settle=3000):
    check(abs(fit(.5,220)-30)<.5 and abs(fit(1,820)-48)<.5,'bracket')
    keys=('gate amps nH common TT_ns method step driven_V opposite_V off_V off_min_V idle_A '
          'gate_end_V gate_max_V gate_min_V heat_uJ damp_uJ flux charge bounce_V source_flux '
          'recovery_nC reverse_A channel_A diode_uJ error').split()
    with open(path,'w') as f:
        w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n')
        w.writeheader()
        for *settings,(m,h) in grid():
            r=dict(zip(keys[:7],(*settings,m,h),strict=True))
            try:r.update(one(*settings,m,h,scale,settle))
            except (RuntimeError,AssertionError,ValueError,subprocess.TimeoutExpired) as exc:
                r['error']=type(exc).__name__
                print(r,str(exc)[:180],flush=True)
            w.writerow(r)
            f.flush()

def compare(*paths):
    groups=defaultdict(list)
    with (ROOT/'evidence'/'normal.csv').open() as f:
        refs=[r for r in csv.DictReader(f) if r['return'] in ('.25','0.25','1.5') and not r['error']]
    check(len(refs)==96,'ordinary baseline')
    for path in paths:
        with open(path) as f:
            for r,(*settings,(m,h)) in zip(csv.DictReader(f),grid(),strict=True):
                meta=tuple(r.values())[:7]
                check(meta==tuple(map(str,(*settings,m,h))),'identity')
                groups[meta[:5]].append(r)
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('gate amps nH common TT_ns status peak_V off_V idle_A heat_uJ damp_uJ recovery_nC reverse_A channel_A diode_uJ dv de di dq residual'.split())
    for key,rows in groups.items():
        rows=[r for r in rows if not r['error']]
        if len({(r['method'],r['step']) for r in rows})<3:
            w.writerow([*key,'missing',*['']*14])
            continue
        if key[4]=='0':
            matched=[x for x in refs if (x['gate'],x['amps'],x['nH'],x['return'])==key[:4]]
            check(len(matched)==3 and {(x['method'],x['step']) for x in matched}
                  =={('trap','0.2'),('trap','0.1'),('gear','0.1')},'baseline methods')
            rows.extend(matched)
        def values(k):
            a=[float(x[k]) for x in rows if k in x]
            check(all(map(isfinite,a)),k)
            return a
        def spread(fields):
            return max(max(values(k))-min(values(k)) for k in fields.split())
        dv=spread('driven_V opposite_V off_V off_min_V gate_max_V gate_min_V gate_end_V bounce_V')
        de=spread('heat_uJ damp_uJ diode_uJ')
        di=spread('idle_A channel_A reverse_A')
        dq=spread('recovery_nC')
        residual=max(values('flux')+values('charge')+values('source_flux'))
        good=(dv<=.2 and de<=2 and di<=.2 and dq<=max(1,.01*max(values('recovery_nC')))
              and residual<=.005 and max(map(abs,values('gate_end_V')))<.5)
        w.writerow([*key,'consistent' if good else 'disagreement',
                    max(values('driven_V')+values('opposite_V')),
                    *(max(values(k)) for k in 'off_V idle_A heat_uJ damp_uJ recovery_nC reverse_A channel_A diode_uJ'.split()),
                    dv,de,di,dq,residual])
if __name__=='__main__':
    if sys.argv[1]=='--compare':compare(*sys.argv[2:])
    else:run(sys.argv[1],*map(int,sys.argv[2:]))
