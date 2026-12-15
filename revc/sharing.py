"""Test unequal capacitor currents and the limits of sharing a DC link."""
import argparse
from dataclasses import dataclass
from itertools import product
import math

import numpy as np
from . import link_filter as lf, bus_pulses as bp, reservoir as r, gate_result
from .held import HERE, EVIDENCE, digest, need, data_hash, canonical
from .baseline import rounded, save, tab


@dataclass(frozen=True)
class Skew:
    near_nH:float=5.
    rest_nH:float=5.
    low_R:float=1.
    ratio_C:float=1.

    def __post_init__(self):
        need(min(self.near_nH,self.rest_nH,self.low_R,self.ratio_C)>0.,'Passive components')


MODES = {'matched':Skew(), 'tolerance':Skew(ratio_C=1.5),
         'lower resistance':Skew(low_R=.8), 'half resistance':Skew(low_R=.5),
         'extra lead':Skew(rest_nH=10.), 'one close':Skew(rest_nH=20.),
         'combined':Skew(5.,10.,.8,1.5)}
WIRES = {'very short':(10.,1.),'short':(50.,5.),'branch':(500.,5.),'long':(1500.,20.)}


def equivalent(f, density, part):
    """Refer a 60 kHz harmonic grid to 100 kHz. See SHARING.md for limits."""
    need(np.min(f)>=60000. and len(f)==len(density),'Carrier range')
    return float(np.sum(density/np.where(f<100000.,part.multiplier,1.)**2))


def band(level, tail, limit):
    return 'over' if level>limit**2 else 'inside' if level+tail<=limit**2 else 'unresolved'


def beyond(x, inductive):
    """Bounds on -Im(Y) times w (lower) and |Y| times w (upper), scaled by 1/w0.

    inductive = w0 L, x = R + j(w0 L - 1/w0 C) at start of omitted band.
    X rises and R/X falls. |Y| w is at most w/X at w0; -Im Y times w
    always exceeds 1/(L(1+(R/X0)^2)).
    """
    need(x.real>=0 and 0.<x.imag<=inductive,'Tail below resonance')
    return (1./inductive/(1.+(x.real/x.imag)**2),1./x.imag)


def split_tail(z, inductors, count, tail):
    if not tail:return (0.,0.),(0.,0.),(0.,0.)
    a,b,s = [beyond(x,i) for x,i in zip(z,inductors,strict=True)]
    total=[a[j]+(count-1)*b[j]+s[j] for j in range(2)]
    def bounds(u):
        return tail*(u[0]/total[1])**2,tail*min(1.,u[1]/total[0])**2
    return bounds(a),bounds(b),bounds([a[j]+(count-1)*b[j] for j in range(2)])


def paths(part, count, geometry, wire, f, energy, tail):
    """One different can and N-1 identical peers, with independent branch inductance."""
    need(count>=2 and type(count) is int and len(f)==len(energy)
         and np.min(f)>0. and np.min(energy)>=0. and tail>=0.,'Spectrum')
    l, rs = wire
    need(min(l,rs)>0.,'Passive cable')
    jw=2j*math.pi*f
    feed=rs*.001+jw*l*1.e-9
    first=part.mohms*.001*geometry.low_R+jw*geometry.near_nH*1.e-9+1./(
             jw*part.uF*part.factor*geometry.ratio_C*1.e-6)
    peer=part.mohms*.001+jw*geometry.rest_nH*1.e-9+1./(jw*part.uF*part.factor*1.e-6)
    # For a complete analytic spectrum, above the mesh all admittances
    # are in the same quadrant. No one branch can get more than the tail.
    need(tail==0. or min(first[-1].imag,peer[-1].imag,feed[-1].imag)>0.,'Unbounded tail')
    ca,cb,cc=split_tail([first[-1],peer[-1],feed[-1]],
        jw[-1].imag*1.e-9*np.array([geometry.near_nH,geometry.rest_nH,l]),count,tail)
    z=1./(1./feed+1./first+(count-1)/peer)
    a,b,s=z/first,z/peer,z/feed
    need(np.max(abs(a+(count-1)*b+s-1.))<1.e-10,'Current split')
    def amps_sq(h):return float(np.dot(abs(h)**2,energy))
    individual,normal,wire_sq=map(amps_sq,(a,b,s))
    bank=amps_sq(a+(count-1)*b)
    def extrema(p,q):
        return (max(p+ca[0],q+cb[0]),max(p+ca[1],q+cb[1]))
    hot,limit=extrema(individual,normal)
    heat=individual*first.real[0]+(count-1)*normal*peer.real[0]
    need(abs(np.dot(z.real,energy)-(heat+wire_sq*feed.real[0]))<1.e-9,'Passive energy')
    budget=part.current
    score={}
    if np.min(f)>=60000.:
        def referred(h):return equivalent(f,abs(h)**2*energy,part)
        peak,top=extrema(referred(a),referred(b))
        total=referred(a+(count-1)*b)
        score=dict(rated_A=part.rating,weighted_hot_A=math.sqrt(peak),
            weighted_upper_A=math.sqrt(top),weighted_bank_A=math.sqrt(total),
            raw_state=band(hot,limit-hot,part.rating),
            weighted_state=band(peak,top-peak,part.rating),
            weighted_hidden=int(peak>part.rating**2 and total+cc[1]<=(part.rating*count)**2))
    return dict(bank_A=math.sqrt(bank),total_limit_A=budget*count,**score,
        first_A=math.sqrt(individual+ca[0]),peer_A=math.sqrt(normal+cb[0]),unit_limit_A=budget,
        hot_A=math.sqrt(hot),hot_bound_A=math.sqrt(limit),bank_bound_A=math.sqrt(bank+cc[1]),
        imbalance=count*math.sqrt(hot/bank) if bank>0 else 0.,feed_A=math.sqrt(wire_sq),
        bank_heat_W=float(heat),unit_heat_W=float(max(individual*first.real[0],normal*peer.real[0])),
        state=band(hot,limit-hot,budget),
        hidden=int(hot>budget**2 and bank+cc[1]<=(count*budget)**2))


def comparisons():
    banks=gate_result.read('reservoir')
    for voltage in (22.04,23.2,33.6):
        p=bp.job('H',8,voltage,'continuous',1)
        spectrum=lf.Spectrum(p,n=720,last=2048)
        for key in ('FS','ZS','ZL'):
            part=r.CANS[key]
            spec,=[row for row in banks if row['family']==key and row['condition']=='initial' and
                   row['motor']=='H' and row['gear']==row['cells']==8.]
            for wire,skew in product(WIRES,MODES):
                first=int(spec['installed'])
                cases=[]
                for count in range(first,17):
                    x=paths(part,count,MODES[skew],WIRES[wire],spectrum.f,spectrum.density,spectrum.tail)
                    cases.append(x)
                fit=next((n for n,x in enumerate(cases,first) if x['state']=='inside'),'')
                yield rounded(dict(volts=voltage,family=key,wire=wire,case=skew,count=first,
                    least_checked_count=fit,
                    weighted_count=next((n for n,x in enumerate(cases,first)
                                         if x['weighted_state']=='inside'),''),**cases[0]))


def emulated():
    data=gate_result.read('supply-bin')
    for label in sorted({x['run'] for x in data}):
        wave=[x for x in data if x['run']==label]
        need([x['bin'] for x in wave]==list(range(1800)),'Trace length')
        bus=np.array([x['bus_A'] for x in wave])
        # Discrete periodic continuation of one frame. No claim about
        # spectral leakage across frames or content above the bin rate.
        energy=2.*abs(np.fft.rfft(bus)[1:]/len(bus))**2
        energy[-1]*=.5
        need(abs(energy.sum()-bus.var())<1.e-8,'Discrete energy')
        f=np.arange(1,len(energy)+1)*20000.
        for name in MODES:
            u=paths(r.CANS['ZS'],5,MODES[name],WIRES['branch'],f,energy,0.)
            # A single 50 us snapshot cannot be scored as continuous use.
            yield rounded(dict(run=label,case=name,bin_rms_A=float(np.std(bus)),
                near_A=u['first_A'],other_A=u['peer_A'],ratio=u['imbalance'],bank_W=u['bank_heat_W']))


def carriers():
    # The second motor has the same speed and current. Compare two ways
    # the joint positions could be related, then sweep every relative angle.
    for speed,amps in ((12.,30.),(0.,30.),(-12.,30.),(12.,60.)):
        for v in (23.2,33.6):
            spec=lf.Spectrum(bp.Operating('H',8,v,amps,speed),n=360,last=512)
            # Circular correlation averages over a full electrical turn.
            # This is a position ensemble only for the stationary trial.
            angle=np.fft.fft(spec.coef,axis=0)
            corr=np.fft.ifft(angle*angle.conj(),axis=0).real/spec.count
            for shift in (0.,1./6.,.25,1./3.,.5):
                scale=np.cos(2.*math.pi*shift*np.arange(1,len(spec.f)+1))
                # Preserve the exact variance of each pulse. The only
                # truncation is the cross term, bounded by 2*tail.
                bound=2.*spec.tail
                values=2.*spec.energy+4.*(corr@scale)
                need(np.min(values)>=-bound-1.e-9,'Covariance')
                def high(s):return math.sqrt(max(0.,float(s)+bound))
                def low(s):return math.sqrt(max(0.,float(s)-bound))
                yield rounded(dict(volts=v,speed=speed,current=amps,carrier_degrees=shift*360.,
                    one_A=math.sqrt(spec.energy),aligned_low_A=low(values[0]),
                    aligned_high_A=high(values[0]),independent_low_A=low(values.mean()),
                    independent_high_A=high(values.mean()),worst_low_A=low(values.max()),
                    worst_high_A=high(values.max()),largest_at_deg=int(np.argmax(values))))


def verify(record=False):
    tests=list(comparisons())
    waves=list(emulated())
    offsets=list(carriers())
    need(len(tests)==252 and len(waves)==35 and len(offsets)==40,'Missing scenarios')
    for key,table in [('sharing',tests),('sharing-pulse',waves),('sharing-carrier',offsets)]:
        save(EVIDENCE/(key+'.csv'),tab(table),record)
    doc=dict(methods={f:digest(HERE/f) for f in ('sharing.py','link_filter.py','bus_pulses.py','reservoir.py',
        'reference/capacitors.csv','evidence/reservoir.csv','evidence/supply-bin.csv')},numpy=np.__version__,
        tables=[data_hash(tab(t).encode()) for t in (tests,waves,offsets)])
    save(EVIDENCE/'sharing.json',canonical(doc),record)
    print(len(tests),'trials',sum(x['hidden'] for x in tests),'individual overloads hidden by total',
          sum(x['state']=='unresolved' for x in tests),'ambiguous',sum(x['weighted_hidden'] for x in tests),'after weighting')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
