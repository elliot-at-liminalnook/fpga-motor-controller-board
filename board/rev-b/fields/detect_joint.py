"""Test whether loading by the detector changes switching or creates new spikes.

Two-way electrical coupling uses both gate-driver outputs, the transistor
drains, and the switching study's external circuit. Local lead inductance is
a scenario variable. Use the A-U network frozen at 10 MHz, first checking
sensitivity of the ordinary case against the full frequency response.
The driver's internal logic does not trip in response
to the pin in this normal-operation test. See DETECTOR.md for limits.
"""
from dataclasses import replace
import argparse
import numpy as np

from edge_deck import build, SIDES, winding
from winding_spice import run_spice
from drive_cases import first
from desat import write, ROOT, check_parts, reference, digest
from detect_fitted import actual


def branch(p,tag,c,lead):
    """Explicit floating reference. Current flags are positive into the drain diode."""
    dr,com=SIDES[tag]
    active=tag==p.first
    start,fall=(p.start,p.fall) if active else (p.stop+500.,p.stop+1000.)
    # Each card is either a model or a two-terminal element. Use a local
    # subcircuit so all components, diode models and sources remain distinct.
    cards=[f'.subckt guard{tag} dr com out des']
    # Do not put every pF of the detector wiring at the IC input.
    # A resistive-only star of three inductors is singular at high
    # frequency. The three junctions and the mounting tracks are at
    # different potentials. Keep total wiring charge unchanged.
    stray=min(c.wiring/3.,1.)
    if stray:
        cards.append(f'Cmount sense com {stray}p')
    for raw in replace(c,wiring=c.wiring-stray).cards(start,fall,p.bus if active else 0.):
        if raw.startswith('Vactive'):
            # Discontinuous slopes at 1,649.99 ns stalled transient integration
            # with the two floating switches. Keep the same half-amplitude
            # instants with a smooth, sub-ns transition.
            if active:
                cards.append(f'Bact active 0 v=.5*(tanh((time-{start+c.charge_start}n)/.42n)'
                             f'-tanh((time-{fall}n)/.42n))')
            else:
                cards.append('Vactive active 0 0')
            continue
        if raw.startswith('.model'):
            cards.append(raw)
            continue
        name,a,b,rest=raw.split(maxsplit=3)
        nodes={'0':'com','drain':'dr'}
        if lead:
            if name=='Dneg':
                b='n_r'
            elif name=='Dzener':
                b='z_r'
            elif name=='Cfar':
                # Split BAT and Z capacitances at their actual electrodes.
                assert c.remote=='NZ' and c.bat>0. and c.zener>0.
                cards.extend([f'Cn n_r com {c.bat}p',f'Cz z_r com {c.zener}p'])
                continue
            elif name=='Vtest':
                a='junction'
            elif name=='Csense':
                a='junction'
        rest=rest.replace('v(des)','v(des,com)')
        cards.append(f'{name} {nodes.get(a,a)} {nodes.get(b,b)} {rest}')
    if lead:
        # Separate loop inductances and small series resistance provide a
        # check on the zero-lead model. Fixed 1:2:1 length ratio.
        for name,port,k in [('n','n_r',1.),('z','z_r',2.),('j','junction',1.)]:
            cards.extend([f'L{name} sense u_{name} {k*lead}n',f'R{name} u_{name} {port} .08'])
    cards.extend([f'Raux out sense {c.assist}',f'.ends guard{tag}',
                  f'Vrx{tag} {dr} sense{tag} 0',
                  f'Xoc{tag} sense{tag} {com} pinON{tag} des{tag} guard{tag}'])
    return cards


def deck(p,case,lead=0.):
    if p.pin_clips or not p.phase or not case.assist:
        raise ValueError('Requires a phase driver with external charge path and implicit series resistor')
    raw,cols,cap,_=build(p)
    text,footer=raw.split('.options method=')
    for tag,(_,ret) in SIDES.items():
        # The primary model lumps the driver and external resistance for
        # turn-on. Break them out explicitly so the charge feed connects to
        # OUTH, not the gate terminal. Preserve every winding and other port.
        if not p.pin_pf:
            line,=[s for s in text.splitlines() if s.startswith('BoON'+tag+' ')]
            old=f'/{p.on+2.50*p.drive:.12g})'
            if line.count(old)!=1:
                raise ValueError('Unknown driver card')
            new=line.replace(old,f'/{2.50*p.drive:.12g})').replace('uON'+tag,'pinON'+tag)
            text=text.replace(line,new+f'\nRon{tag} pinON{tag} uON{tag} {p.on:.12g}')
        elif f'RoutON{tag} pinON{tag}' not in text:
            raise ValueError('No series resistor')
        text+='\n'.join(branch(p,tag,case,lead))+'\n'
        for name,node in [('des','des'+tag),('anode','xoc'+tag+'.sense'),('outh','pinON'+tag)]:
            cols[tag+name]=f'v({node},{ret})'.replace(',0)',')')
        cols[tag+'detector']='i(Vrx'+tag+')'
        cols[tag+'sense_i']='i(v.xoc'+tag+'.vtest)'
        cols[tag+'neg_i']='i(v.xoc'+tag+'.vsink)'
    footer=footer.split('wrdata wave.dat',1)[0]+'wrdata wave.dat '+' '.join(cols.values())+'\nquit\n.endc\n.end\n'
    return text+'.options method='+footer,cols,cap


def run(p,c,lead,path):
    text,cols,cap=deck(p,c,lead)
    raw=run_spice(text,path)
    return evaluate(p,c,cols,cap,raw.T)


def evaluate(p,c,cols,cap,raw):
    w=dict(zip(['t',*cols],raw,strict=True))
    ns=w['t']*1.e9
    assert abs(ns[-1]-p.stop)<1.e-5
    settled=ns<p.start*.70
    if (not settled.any() or max(abs(w['dc'][settled]-p.bus))>.001 or
        max(abs(w[p.other+'diode'][settled]-abs(p.amp)))>.002):
        raise ValueError('Invalid freewheel state')
    h=w['Hfet']+w['Hdetector']
    l=w['Lfet']+w['Ldetector']
    names=winding(p)['names']
    feed=sum(w['i'+k] for k in names[:len(cap)] if not k.startswith('SN'))
    phase=h+w['iSNL']-p.amp-l-w['iSNH']
    bus=w['feed']+feed+w['iSNH']-h-max(-p.amp,0.)
    error=max(max(abs(phase)),max(abs(bus)))
    if error>=.001:
        raise ValueError(f'KCL {error} A')
    a=p.first
    b=p.other
    active=(ns>=p.start)&(ns<=p.fall)
    above=active&(w[a+'des']>=c.threshold)
    trans=np.diff(np.r_[0,above.astype(int),0])
    left,right=np.flatnonzero(trans>0),np.flatnonzero(trans<0)-1
    duration=max(ns[right]-ns[left],default=0.)
    result=dict(peak_V=max(max(w[t+'v']) for t in 'HL'),peakIdle_A=max(w[b+'channel']),
                channel_uJ=np.trapezoid(w[a+'v']*w[a+'channel'],ns)*.001,
                active_V=max(w[a+'des'][active]),above_ns=duration,KCL_mA=error*1000.)
    for tag in 'HL':
        result.update({tag+'min_V':min(w[tag+'des']),tag+'max_V':max(w[tag+'des']),
                       tag+'outh_min_V':min(w[tag+'outh']),tag+'outh_max_V':max(w[tag+'outh']),
                       tag+'anode_V':max(w[tag+'anode']),tag+'reverse_V':max(w[tag+'v']-w[tag+'anode']),
                       tag+'DS_mA':1000.*max(w[tag+'sense_i']),tag+'NEG_mA':1000.*max(w[tag+'neg_i']),
                       tag+'AUX_mA':1000.*max(abs(w[tag+'outh']-w[tag+'anode']))/c.assist})
    return {name:float(x) for name,x in result.items()}


def study(short=False):
    base=check_parts()
    sha=digest()
    dest=ROOT/'joint'
    rows=[]
    runs=[('normal','study'),('loose','cold'),('loose','late'),('weak','leak'),('sharp','coupling')]
    missing=[]
    for suffix in ('','_full'):
        for prefix,tag,key in [(a,b,c) for a in ('p','n') for b,c in runs if not suffix or b=='normal']:
            name=prefix+'_'+tag+suffix
            p=dict(first())[name]
            ref=reference(name,p)
            u=max(max(ref[t+'v']) for t in 'HL')
            v=np.trapezoid(ref[p.first+'v']*ref[p.first+'channel'],ref['t'])*.001
            c=actual(key,base)
            for lead in ((0.,) if suffix else (0.,4.,12.)):
                path=dest/name/key/str(lead)
                # Change only numerical representation of the same FET
                # charge curves and the time integration, never the parts.
                for step,tol,scale,method in [(.5,1.e-5,8.,'gear'),(.25,5.e-6,1.,'gear'),
                                             (.4,1.e-5,4.,'gear'),(.3,5.e-6,8.,'trap')]:
                    test=replace(p,step=step,reltol=tol,scale=scale,method=method,pin_pf=5.)
                    scratch=path/f'{method}-{scale}-{step}'
                    try:
                        stats=run(test,c,lead,scratch)
                        stats.update(step_ns=step,rel=tol,scale=scale,integrator=method)
                        break
                    except (RuntimeError,ValueError) as e:
                        if 'timestep too small' not in str(e).lower() and 'KCL' not in str(e):
                            raise
                        print('Retry',name,key,lead,method,scale,step,flush=True)
                else:
                    missing.append((name,key,lead))
                    print('UNRESOLVED',name,key,lead,flush=True)
                    continue
                stats.update(uncoupled_peak_V=u,uncoupled_uJ=v,shift_V=stats['peak_V']-u,
                             shift_pct=100.*(stats['channel_uJ']/v-1))
                rows.append(dict(pcb=sha,pulse=name,case=key,lead_nH=lead,**stats))
                print(name,key,lead,'nH, V, ΔV, Δ%, pin min V, max V, KCL mA',
                      np.round([stats['peak_V'],stats['shift_V'],stats['shift_pct'],
                                min(stats[t+'min_V'] for t in 'HL'),max(stats[t+'max_V'] for t in 'HL'),
                                stats['KCL_mA']],5),flush=True)
                write(dest/('trial.csv' if short else 'coupled.csv'),rows)
                if short and lead:
                    return
    if missing or len(rows)!=32:
        raise RuntimeError(f'Only {len(rows)} of 32 solved, missing {missing}')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--trial',action='store_true')
    study(parser.parse_args().trial)
