"""Normalized independent extension of a detected trip. No change to the direct path."""
from itertools import product
from math import expm1,log,exp
import csv,sys
import numpy as np
from cases import check
from manual_veto import fixture
from commutation import transient

def grid():
    # Retain a slow charge path and a missed pulse as negative controls.
    for path in ('none','A_output','B_output'):
        for place in ('rise','early','late','arming','fresh','startup'):
            for tau in (0,.5,2):
                yield path,place,1.12,tau,40
        for width,tau,cap in product((.4,.6,1.12,2.6),(.5,1), (47,)):
            yield path,'rise',width,tau,cap

def duration(width,tau):
    # Normalized time constants in ns. A reservoir charges to 1-exp(-w/tau)
    # and decays to the threshold after the detected event has ended.
    peak=-expm1(-width/tau) if tau else 0
    return width+(50*log(peak/.5) if peak>.5 else 0)

def outcome(place,width,tau,cap):
    if place=='startup':return 'inhibited'
    total=duration(width,tau)
    if total<15/11*log(2):return 'missed'
    if place=='fresh':return 'fresh_reset'
    # At entry to the fault, the manual line has been high for roughly
    # 14.55 ns in the arming case. It rose 1 ns early in the early case.
    # Before the second edge, ready has recharged since the first pulse.
    ready=1-exp(-200.5/cap)
    run=1
    if place=='arming':
        ready*=exp(-14.55/cap)
        run=1-exp(-14.55/15)
    else:
        ready*=exp(-101/cap)
        ready=1-(1-ready)*exp(-(298.55-(place=='early'))/cap)
        if place=='early':ready*=exp(-1/cap)
    run*=exp(-total*11/15)
    ready*=exp(-total*21/cap)
    if ready>.5 and cap*log(2*ready)>15*log(2*(1-run)):return 'restarted'
    return 'inhibited'

def consume(deck):
    """Consume the ready state on run, before releasing either output."""
    out=[]
    for line in deck.splitlines():
        for p in 'AB':
            if line.startswith(f'Bprep{p} '):
                line=line.replace('V(clear)<0.5)',f'V(clear)<0.5 && V(q{p})<0.5)')
            if line.startswith(f'Bdrain{p} '):
                line=line.replace('0.5) ?',f'0.5 || V(q{p})>0.5) ?')
            if line.startswith(('Bmask ','Bdisable ')):
                line=line.replace(f'V(q{p})>0.5)',f'V(q{p})>0.5 && V(ready{p})<0.25)')
        out.append(line)
    text='\n'.join(out)+'\n'
    check(text.count('&& V(q')==2 and text.count('|| V(q')==4
          and 1<=text.count('<0.25)')<=2,'consumption interlock')
    return text

def simulate(path,place,width,tau,cap,step,refine=False,corner=False,spent=False,entry=None,*,extra_pf=1,receiver=None):
    deck=fixture('pulse2',path,step,cap,100,1)
    if spent:deck=consume(deck)
    fault=(218 if spent else 215) if place=='arming' else 600
    if entry is not None:
        check(spent and place=='arming' and 0<=entry<13,'first clear overlap')
        fault=200.45+entry
    offset={'early':-1,'late':.25}.get(place,0)
    edge=fault+offset
    clear='0 0 200n 0 201n 1 301n 1 302n 0'
    command=clear+f' {edge}n 0 {edge+.1}n 1'
    if place=='arming':command=clear
    if place=='startup':command='0 1'
    if place=='fresh':command=clear+' 800n 0 801n 1'
    deck=deck.replace(clear+')',command+')')
    deck=deck.replace('1u 1n 1n 2n 20u',f'{fault}n .1n .1n {width-.1}n 20u')
    end=900 if place=='fresh' else fault+120
    deck=deck.replace('4u 0 ',f'{end}n 0 ')
    check(f'{command})' in deck and f'{fault}n .1n' in deck,'stimulus')
    if corner:
        check(refine and tau and (place=='rise' or spent) and cap==51,'memory loading comparison')
        # Replay the same event on the memory path with 0.2 ns less width.
        # It starts later and ends at the direct path's trailing edge.
        deck=deck.replace('.tran ',f'Vlate late 0 PULSE(0 1 {fault+.2}n .1n .1n {width-.3}n 20u)\n.tran ')
    if receiver is not None:
        # Preserve the requested direct threshold crossing as the fault time.
        # Delay ONLY the leading edge of the extension input by 0.2 ns.
        edge_ns,half_ns,threshold=receiver
        check(corner and half_ns>=edge_ns and width>.2,'receiver timing')
        start=fault+.05-edge_ns*threshold
        check(abs(width-(half_ns+edge_ns*(1-2*threshold)))<1e-10,'receiver width')
        for name,delay in [('event',0),('late',.2)]:
            # Delay entire memory input by 0.2 ns, truncate its trailing
            # transition at the direct crossing using an independent gate.
            source=f'V{name} {name} 0 '
            lines=deck.splitlines()
            found=[s for s in lines if s.startswith(source)]
            check(len(found)==1,'receiver stimulus')
            deck=deck.replace(found[0],source+f'PULSE(0 1 {start+delay}n {edge_ns}n {edge_ns}n {half_ns-edge_ns}n 20u)')
        deck=deck.replace('V(event)<0.5',f'V(event)<{threshold}')
    if refine:
        # Force integration breakpoints just either side of both detector
        # crossings. The timing source has no connection to the latch.
        knots=' '.join(f'{x+delta:.5f}n {value}' for x in
                       ((fault+.05,fault+.25,fault+.05+width) if corner else (fault+.05,fault+.05+width))
                       for delta,value in ((-.0001,0),(.0001,1),(.0002,0)))
        deck=deck.replace('.tran ',f'.options reltol=1e-5\nVmark mark 0 PWL(0 0 {knots})\n.tran ')
    if tau:
        for p in 'AB':
            original=f'Bok{p} ok{p} 0 '
            check(deck.count(original)==1,'detector')
            # Keep raw trip assertion direct. Only its release can be delayed.
            deck=deck.replace(original,f'Bok{p} raw{p} 0 ')
            extra=(f'Cmem{p} mem{p} 0 1p IC=0\n'
                   f'Bmem{p} mem{p} 0 I=(V(raw{p})>0.5) ? V(mem{p})/50000 : (V(mem{p})-1)/{1000*tau}\n'
                   f'Bext{p} ok{p} 0 V=(V(raw{p})>0.5 && V(mem{p})<0.5) ? 1 : 0\n')
            if corner:
                extra=(extra.replace(' 1p IC=0',f' {1.1+extra_pf}p IC=0').replace('/50000','/45000')
                       .replace(f'I=(V(raw{p})>0.5)','I=(V(late)<0.5)')
                       .replace(f'V(mem{p})<0.5',f'V(mem{p})<0.6'))
            if receiver is not None:
                extra=extra.replace('V(late)<0.5',f'V(late)<{threshold} || V(event)<{threshold}')
            deck=deck.replace('.tran ',extra+'.tran ')
    deck=deck.replace('wrdata out','wrdata data').replace('v(current)\n','v(okA) v(okB)\n')
    t,mask,dis,qa,qb,a,b=transient(deck).T
    t*=1e9
    check(t[-1]>end-.01 and np.all(np.diff(t)>0) and np.all(a==b),'trace')
    bad=np.flatnonzero(a<.5)
    elapsed=t[bad[-1]+1]-t[bad[0]]
    on=(mask>.5)&(dis<.5)
    if entry is not None:
        check(not any(on[t<fault]),'not yet released')
        return ('enabled' if any(on[t>=fault]) else 'inhibited'),elapsed
    if place=='startup':
        check(not any(on),'held at boot')
        return 'inhibited',elapsed
    check(all(on[(t>fault-2)&(t<fault)]) and any(t<fault),'prior permission')
    off=np.flatnonzero((t>=fault)&~on)
    if not len(off):return 'missed',elapsed
    later=t[off[0]:][on[off[0]:]]
    if place=='fresh':
        check(len(later)>0 and (813<later[0]<815 if spent else 810<later[0]<812)
              and all(on[t>=815]),'fresh clear')
        return 'fresh_reset',elapsed
    return ('restarted' if len(later) else 'inhibited'),elapsed

def run(refine=False):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('path place width_ns rise_ns ready_pF analytic_ns coarse_ns fine_ns predicted coarse fine'.split())
    for x in grid():
        _,place,width,tau,cap=x
        (m,a),(n,b)=[simulate(*x,h,refine) for h in (.04,.02)]
        w.writerow([*x,duration(width,tau),a,b,outcome(place,width,tau,cap),m,n])
        sys.stdout.flush()

def verify(rows):
    for r,x in zip(rows,grid(),strict=True):
        _,place,width,tau,cap=x
        check(tuple(r.values())[:5]==tuple(map(str,x)),'extension identity')
        d=duration(width,tau)
        check(float(r['analytic_ns'])==d and all(abs(float(r[k])-d)<.18 for k in
              ('coarse_ns','fine_ns')),'hold time')
        check(r['predicted']==r['coarse']==r['fine']==outcome(place,width,tau,cap),'inhibit state')

if __name__=='__main__':run(sys.argv[1:]==['--refine'])
