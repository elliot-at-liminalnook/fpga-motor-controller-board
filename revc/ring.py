"""Two separate edge disturbances in a deliberately small switching-loop model.

Use ns, nH, nF, A, ohm and V. The source never represents a gate waveform.
"""
from dataclasses import dataclass,asdict
from itertools import product
import argparse
import math
import numpy as np
import scipy
from . import spice
from .held import HERE,EVIDENCE,ROOT,need,digest,canonical
from .baseline import save,tab,rounded

TI='224b060dadbc032e4479698f926970a274b9102c4ad35253044b1e675bd36d3f'
EPC='cab9d2f1f41cb4176fb0db80f41dbd71b886a1debceea050c9f871de5799bd61'
FET='dfd5f61b9406a5a7e9cb5816f0853f6c5cea632e47b782cd7c57c64638cafb58'


def infer(fast,slow,added):
    """MHz and nF to nH and nF. Same L, parallel ideal added capacitance."""
    need(fast>slow>0 and added>0,'Inconsistent frequency shift')
    a,b=(1000/(math.tau*fast))**2,(1000/(math.tau*slow))**2
    return (b-a)/added,added*a/(b-a)


def frequency(nH,nF):
    return 1000/(math.tau*math.sqrt(nH*nF))


@dataclass(frozen=True)
class Damper:
    nF:float=0.
    ohm:float=0.
    nH:float=0.

    def check(self):
        need(self==Damper() or min(self.nF,self.ohm,self.nH)>0,'Incomplete damping branch')


OPTIONS={
    'bare':Damper(),
    'small':Damper(.47,1.5,.35),
    'medium':Damper(1.,1.,.35),
    'large':Damper(2.2,1.,.35),
    'local':Damper(2.2,1.,.1),
    'remote':Damper(2.2,1.,1.),
}


@dataclass(frozen=True)
class Circuit:
    L:float=.8
    C:float=1.019
    R:float=.08
    snub:Damper=Damper()

    def model(self):
        """A for [loop amps, blocked volts, snubber amps, capacitor volts]."""
        self.snub.check()
        need(self.L>0 and self.C>0 and self.R>=0,'Loop constants')
        l,c,r=self.L,self.C,self.R
        A=np.array([[-r/l,-1/l],[1/c,0.]])
        if not self.snub.nF:
            return A
        s=self.snub
        mat=np.zeros((4,4))
        mat[:2,:2]=A
        mat[1,2]=-1/c
        mat[2,1:]=np.array([1.,-s.ohm,-1.])/s.nH
        mat[3,2]=1/s.nF
        return mat

    def response(self,T,t):
        """Return two independent responses. Both settle at one or zero.

        The first is a unit voltage ramp driving the loop. The second
        releases a 1 A terminal load from steady state at a fixed source.
        Equilibria change linearly during the ramp. Solve the corresponding
        state equations with an eigendecomposition on each side of T.
        """
        need(T>0 and len(t)>0 and np.min(t)>=0,'Edge timing')
        A=self.model()
        # Equilibrium change per unit V and per unit released A.
        delta=np.array([[0.,-1.],[1.,self.R],[0.,0.],[1.,self.R]])[:len(A)]
        initial=np.zeros_like(delta)
        initial[:,1]=-delta[:,1]
        poles,B=np.linalg.eig(A)
        need(np.max(poles.real)<1.e-8 and np.linalg.cond(B)<1.e4,'Transient modal basis')
        # xdot=A(x-x_equilibrium). On the ramp subtract the lag
        # A^-1(exp(A*t)-I)*delta/T, then evolve that offset freely.
        u=np.minimum(t,T)[:,None]
        late=np.maximum(t-T,0.)[:,None]
        tail=np.exp(late*poles)
        q=tail*np.expm1(u*poles)/poles
        modes=np.linalg.solve(B,delta)
        def state(idx):
            y=initial[idx]+(u*delta[idx]-q@(B[idx,:,None]*modes))/T
            need(np.max(abs(y.imag))<1.e-7,'Modal cancellation')
            return y.real
        return state(1),state(0),state(2) if self.snub.nF else None

    def stop(self,T):
        base=math.tau*math.sqrt((self.L+self.snub.nH)*(self.C+self.snub.nF))
        return T+6*base


def peaks(c,T,dt=.03):
    t=np.arange(0.,c.stop(T)+.5*dt,dt)
    volts,amps,snub=c.response(T,t)
    return dict(overshoot=float(volts[:,0].max()-1),
                release_ohm=float(volts[:,1].max()),
                switch_A_per_V=float(amps[:,0].max()),
                ring_MHz=frequency(c.L,c.C),
                snub_A_per_V=float(abs(snub[:,0]).max()) if snub is not None else 0.)


def netlist(c,T,V,I):
    """Mirror exactly one of the two disturbances with operating-point start."""
    need((V>0) != (I>0) and min(V,I)==0,'Separate edge disturbances')
    plateau=V if V else 60.
    pulse=lambda low,high:f'PWL(0 {low} 1n {low} {1+T:.12g}n {high})'
    lines=[f'Vdrive src 0 {pulse(0,V) if V else plateau}',
           f'Rloop src rail {c.R}',f'Lloop rail sw {c.L}n',
           f'Cblock sw 0 {c.C}n',f'Iload sw 0 {pulse(I,0) if I else 0}']
    if c.snub.nF:
        s=c.snub
        lines.extend([f'Llead sw rs {s.nH}n',f'Rsnub rs cs {s.ohm}',f'Csnub cs 0 {s.nF}n'])
    return '\n'.join(lines)


def compare(c,T,V,I,step,other):
    out=['V(sw)','I(Lloop)']
    raw,audit=spice.solve('controlled edge',netlist(c,T,V,I),out,(1.+c.stop(T))*1.e-9,
                          step*1.e-9,other,initial=False,reltol=1e-7)
    t,v,i=np.asarray(raw).T
    theory,current,_=c.response(T,np.maximum(t*1.e9-1.,0.))
    expected=theory@np.array([V,I])+(0 if V else 60.)
    amps=current@np.array([V,I])
    dv=float(np.max(abs(v-expected)))
    di=float(np.max(abs(i-amps)))
    need(dv<.05 and di<.1,'Solver disagrees '+str((dv,di)))
    return rounded(dict(**asdict(c.snub),loop_nH=c.L,block_nF=c.C,loop_R=c.R,T_ns=T,
       slew_V=V,release_A=I,step_ns=step,peak_V=float(max(v)),
       max_error_V=dv,max_error_A=di,**audit))


def limits(c,T):
    # Within this model superposition bounds coincident peaks even if their
    # relative timing is unknown. Do not assume both events always occur.
    p=peaks(c,T)
    s=p['overshoot']
    r=p['release_ohm']
    return dict(**p,edge60_V=60*(1+s),release60_V=60*(1+r),
                together60_V=60*(1+s+r),together72_V=60*(1+s)+72*r,
                maxbus_for60_V=(100-60*r)/(1+s))


def varied(loop,T,snub):
    # Four edge values each side plus the nominal, on three different
    # loop and capacitor values. Include a low-loss and higher-loss path.
    for l,c,R,f in product((.8,1.,1.2),(.65,1.,1.35),(.04,.16),
                           (.7,.775,.85,.925,1.,1.075,1.15,1.225,1.3)):
        yield Circuit(loop*l,1.019*c,R,snub),T*f


def screen(key,L,T):
    s=OPTIONS[key]
    base=limits(Circuit(L=L,snub=s),T)
    best=-math.inf
    bus_at_limit=math.inf
    peak_s=peak_i=fail_ind=fail_both=peak_charge=peak_shunt=0
    params=None
    n=0
    for c,dt in varied(L,T,s):
        p=limits(c,dt)
        n+=1
        peak_s=max(peak_s,p['edge60_V'])
        peak_i=max(peak_i,p['release60_V'])
        peak_charge=max(peak_charge,p['switch_A_per_V']*60)
        peak_shunt=max(peak_shunt,p['snub_A_per_V']*60)
        bus_at_limit=min(bus_at_limit,p['maxbus_for60_V'])
        fail_ind+=max(p['edge60_V'],p['release60_V'])>=100
        fail_both+=p['together60_V']>=100
        if p['together60_V']>best:
            best=p['together60_V']
            params=(c,dt)
    c,dt=params
    fine=peaks(c,dt,.005)
    fine_sum=60*(1+fine['overshoot']+fine['release_ohm'])
    need(abs(fine_sum-best)<.11,'Refine fast-energy events')
    return rounded(dict(option=key,nominal_nH=L,edge_ns=T,
        voltage_only_V=base['edge60_V'],release_only_V=base['release60_V'],
        sum_bound_V=base['together60_V'],cases=n,isolated_over=fail_ind,envelope_over=fail_both,
        worst_edge_V=peak_s,worst_release_V=peak_i,max_sum_bound_V=fine_sum,
        max_bus_60A_V=bus_at_limit,
        worst_L_nH=c.L,worst_C_nF=c.C,worst_R=c.R,worst_time_ns=dt,
        worst_cap_drive_A=peak_charge,worst_snubber_A=peak_shunt,
        RC_loss_scale_W=6*40000*s.nF*1e-9*60**2,
        refine_delta_V=fine_sum-best))


def calibrate():
    L,C=infer(151.5,62.5,2.2)
    need(abs(frequency(L,C)-151.5)<1.e-8 and abs(frequency(L,C+2.2)-62.5)<1.e-8,
         'Lossless resonances')
    actual=frequency(1.45,.761+2.2)
    need(abs(actual-62.5)>10.,'Investigate source mismatch')
    return rounded(dict(shift_nH=L,shift_nF=C,printed_before_MHz=frequency(1.45,.761),
                        printed_after_MHz=actual,half_impedance_ohm=.5*math.sqrt(1.45/.761),
                        epc_5ns_nH=1./(math.tau/5.)**2,epc_6ns_nH=1./(math.tau/6.)**2))


def validate():
    obj=[]
    samples=[
        (Circuit(.4,.66235,.04),1.4),
        (Circuit(1.6,1.019,.08),5.),
        (Circuit(.8,1.019,.08,OPTIONS['large']),5.),
        (Circuit(3.2,1.37565,.16,OPTIONS['remote']),10.),
        (Circuit(.8,.66235,.04,OPTIONS['local']),7.),
    ]
    for c,T in samples:
        for V,I in [(60.,0.),(0.,60.)]:
            peaks_V=[]
            for step in (.015,.0075):
                for xyce in (False,True):
                    r=compare(c,T,V,I,step,xyce)
                    obj.append(r)
                    peaks_V.append(r['peak_V'])
            need(max(peaks_V)-min(peaks_V)<.05,'Solver peak disagreement')
    return obj


def verify(record=False,local=False):
    docs={'ti_slua831a.pdf':TI,'epc9194.pdf':EPC,'epc2361.pdf':FET}
    if local:
        for doc,sha in docs.items():
            need(digest(ROOT/'docs/datasheets/revc'/doc)==sha,'Source revision '+doc)
    tests=validate()
    print(len(tests),'edge transients, worst voltage difference',max(q['max_error_V'] for q in tests),flush=True)
    cases=[]
    for k in OPTIONS:
        for L,T in product([.4,.8,1.6,3.2],[2.,5.,8.,10.,15.,20.]):
            cases.append(screen(k,L,T))
        print(k,len(cases),'groups reviewed',flush=True)
    audit=dict(sources=docs,inference=calibrate(),tools=spice.validate()[0],
               inputs={p.name:digest(p) for p in [HERE/'spice.py',HERE/'ring.py']},
               numpy=np.__version__,scipy=scipy.__version__,runs=tests)
    save(EVIDENCE/'ring.json',canonical(audit),record)
    save(EVIDENCE/'ring.csv',tab(cases),record)
    print(sum(r['cases'] for r in cases),'edge pairs. Voltage and heat limits remain open.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--local',action='store_true')
    args=parser.parse_args()
    verify(args.record,args.local)
