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
import subprocess
import re
import numpy as np

from edge_deck import build, SIDES, winding, solve_deck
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


def junction_cards(raw,case):
    """Second hypothesis for an otherwise unlocated depletion capacitance.

    Give the diode junction its stated study capacitance *inside* the
    existing one-ohm model. Keep the original terminal model unchanged.
    Add 0.1 fF behind each body diode's series path in this hypothesis.
    Both circuit solvers must receive the same change.
    """
    if case.sense<=0 or raw.count('rs=1.0 tt=')!=2:
        raise ValueError('Unexpected sensing diode model')
    raw=raw.replace('rs=1.0 tt=',f'rs=1.0 cjo={case.sense}p m=0 tt=')
    raw,n=re.subn(r'(?m)^Csense (?:junction|sense) dr '+re.escape(str(case.sense))+r'p ic=[^\n]+\n','',raw)
    raw,m=re.subn(r'(?m)^\.model db([HL]) D\(is=',r'.model db\1 D(cjo=1e-16 m=0 is=',raw)
    if n!=2 or m!=2:
        raise ValueError('Expected two terminal capacitors and two body diodes')
    return raw


def deck(p,case,lead=0.,junction=False):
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
    raw=text+'.options method='+footer
    return (junction_cards(raw,case) if junction else raw),cols,cap


def run(p,c,lead,path,junction=False,atol=1.e-9,vtol=1.e-7):
    text,cols,cap=deck(p,c,lead,junction)
    if text.count('abstol=1e-9 vntol=1e-7')!=1:
        raise ValueError('Changed solver settings')
    text=text.replace('abstol=1e-9 vntol=1e-7',f'abstol={atol:g} vntol={vtol:g}')
    text=solve_deck(text,p,p.backend if p.backend!='auto' else 'sparse',p.step)
    raw=run_spice(text,path,timeout=55)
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
                       tag+'terminal_mA':-1000.*min(w[tag+'detector']),
                       tag+'terminal_min_mA':-1000.*max(w[tag+'detector']),
                       tag+'forward_nC':np.trapezoid(np.maximum(0.,-w[tag+'detector']),ns),
                       tag+'back_nC':np.trapezoid(np.maximum(0.,w[tag+'detector']),ns),
                       tag+'AUX_mA':1000.*max(abs(w[tag+'outh']-w[tag+'anode']))/c.assist})
    return {name:float(x) for name,x in result.items()}


def numerical(junction=False):
    """Log the numerical variant, including any changed iteration floors.

    Keep the original transient control as the first external test. Absolute
    convergence floors in current/voltage are internal to Newton iteration.
    No change to the output checks or the 1 mA current conservation gate.
    """
    direct=(.5,1.e-5,8.,'gear','sparse',1.e-9,1.e-7)
    medium=(.5,1.e-5,8.,'gear','sparse',1.e-7,1.e-7)
    damped=(.5,1.e-5,8.,'gear','sparse',3.e-6,1.e-6)
    trap=(.3,5.e-6,8.,'trap','sparse',1.e-9,1.e-7)
    choices=[medium,damped,direct] if junction else [direct,(.5,1.e-5,8.,'gear','klu',1.e-9,1.e-7),medium,damped]
    choices.extend([trap,(.25,5.e-6,1.,'gear','sparse',1.e-9,1.e-7),
                    (.4,1.e-5,4.,'gear','sparse',1.e-9,1.e-7),
                    (.35,1.e-5,8.,'gear','klu',1.e-7,1.e-7)])
    for step,tol,scale,method,backend,atol,vtol in choices:
        yield dict(step=step,reltol=tol,scale=scale,method=method,backend=backend),atol,vtol


def solve(p,c,lead,path,junction=False):
    """Retain failures. A changed capacitance location needs a separate case."""
    failures=[]
    for i,(settings,atol,vtol) in enumerate(numerical(junction)):
        test=replace(p,pin_pf=5.,**settings)
        scratch=path/f'{i:02d}-{test.method}-{test.backend}'
        try:
            result=run(test,c,lead,scratch,junction,atol,vtol)
        except (RuntimeError,ValueError,subprocess.TimeoutExpired) as e:
            if isinstance(e,subprocess.TimeoutExpired):
                cause='timeout'
                (scratch/'run.log').write_text('Timeout '+str(e)+'\n')
            elif 'timestep too small' in str(e).lower():
                cause='timestep'
            elif str(e).startswith('KCL '):
                cause='KCL'
            else:
                raise
            failures.append(cause)
            print('Retry',scratch,cause,flush=True)
            continue
        return dict(**result,step_ns=test.step,rel=test.reltol,scale=test.scale,
                    integrator=test.method,backend=test.backend,retries=i,
                    failed=' '.join(failures),selected=scratch.name,junction=junction,
                    abstol_A=atol,vntol_V=vtol)
    return None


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
                stats=solve(p,c,lead,path)
                if stats is None:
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
