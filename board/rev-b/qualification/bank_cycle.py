"""Floating-bus regeneration with all 16 bulk caps and autonomous brake timing.

Units A, volts, µs, µF, µH, joules. Piecewise linear intervals use a matrix
exponential. Event timing alone is sampled. The two logic bits are not FPGA
commands. They represent the analog comparator states in the fitted circuit.
"""
from dataclasses import dataclass,replace
from functools import lru_cache
import numpy as np
from scipy.linalg import expm

from bank_ports import BRAKES,CAPS,OUT,load,model,actual
from buck import number

N=len(CAPS)
# State: each ideal capacitor voltage, two loop currents, two filter voltages
# relative to their local returns, constant regeneration current, constant 1.
M=N+6
E=np.eye(M)
UC=E[:N]
IL=E[N:N+2]
UF=E[N+2:N+4]
GEN=E[-2]
ONE=E[-1]


@dataclass(frozen=True)
class Scenario:
    label:str='base'
    load:float=.90
    loop_uH:float=2.
    switch:float=.010
    freewheel:float=.014
    comparator_us:float=1.
    gate_us:float=.30
    cap_uF:float=100.
    esr:float=.022
    corner:str=''
    corner_cap:float=120.
    corner_esr:float=.011
    swap:bool=False
    # Independent reference shifts are scenarios within a wider corner
    # envelope. Neither their correlation nor a lifetime limit is known.
    ref1:float=2.5
    ref2:float=2.5

    def caps(self):
        if self.corner and self.corner not in CAPS:
            raise ValueError(self.corner)
        values=np.array([self.corner_cap if k==self.corner else self.cap_uF for k in CAPS])
        esr=np.array([self.corner_esr if k==self.corner else self.esr for k in CAPS])
        if min(min(values),min(esr),self.load,self.loop_uH,self.switch,self.freewheel)<=0.:
            raise ValueError('Nonpositive element')
        return values,esr


@lru_cache(maxsize=12)
def sheet(h,rail):
    return load(OUT/'live',rail,h)


def mapping(ports,positive,gates,swap):
    injections=np.zeros((len(ports),M))
    # Returns follow different phases. Flow is reversed at the negative
    # terminals after the matrix multiplication.
    for i,k in enumerate(CAPS):
        injections[ports.index(k)]=-UC[i]
    for key in (('AW','BU') if positive!=swap else ('AV','BV')):
        injections[ports.index(key)]=GEN*.5
    for i,k in enumerate(BRAKES):
        if gates[i]:
            injections[ports.index(k)]=-IL[i]
    return injections


def currents(impedance,emf,total):
    """Solve bus datum and unequal current sharing without fixing the bus."""
    n=impedance.shape[0]
    if np.linalg.eigvalsh(impedance).min()<=0:
        raise ValueError('Passive loads required')
    tmp=np.linalg.solve(impedance,np.column_stack((np.ones(n),emf)))
    slope=tmp[:,0]
    offset=tmp[:,1:]
    datum=(total-offset.sum(axis=0))/slope.sum()
    current=offset+np.outer(slope,datum)
    np.testing.assert_allclose(current.sum(axis=0),total,atol=2.e-11)
    np.testing.assert_allclose(impedance@current,datum+emf,atol=2.e-11)
    return datum,current


def divider(s,index,high):
    """Equivalent conductances to local bus, return and hysteresis output."""
    bank=BRAKES[index]
    def value(k):
        return number(model().parts[bank+'.'+k].value)
    # 100 kΩ assumed input load. Sink approximated at 44 Ω, as in
    # fields/brake_spice.py. Supply assumed 12 V above local CMP return.
    pull=value('PU')
    r_out=1./(1./pull+1.e-5+(0. if high else 1./44.))
    call=r_out*12./pull
    g=np.array([1./(value('A')+value('B')),1./value('C'),1./(value('HY')+r_out)])
    cap=value('FILTER')*1.e6
    shunt=(s.ref1,s.ref2)[index]
    return g/g.sum(),cap/g.sum(),call,shunt


def network(s,h,gate):
    """Map the passive power ports for a fixed combination of closed switches."""
    cap,esr=s.caps()
    p,rp=sheet(h,'LINK')
    n,rn=sheet(h,'GND')
    ip=mapping(p,True,gate,s.swap)
    ig=mapping(n,False,gate,s.swap)
    # Column vectors give voltage perturbations for each capacitor amp.
    pc=rp[:,[p.index(k) for k in CAPS]]
    nc=rn[:,[n.index(k) for k in CAPS]]
    fixed_p=ip.copy()
    fixed_n=ig.copy()
    fixed_p[:,:N]=0.
    fixed_n[:,:N]=0.
    rc=pc[[p.index(k) for k in CAPS]]+nc[[n.index(k) for k in CAPS]]
    emf=pc.T@fixed_p+nc.T@fixed_n-UC
    datum,ic=currents(np.diag(esr)+rc,emf,fixed_p.sum(axis=0))

    current_p=fixed_p+ip[:,:N]@ic
    current_n=fixed_n+ig[:,:N]@ic
    np.testing.assert_allclose(current_p.sum(axis=0),0.,atol=2.e-11)
    np.testing.assert_allclose(current_n.sum(axis=0),0.,atol=2.e-11)
    vp=dict(zip(p,datum+rp@current_p,strict=True))
    vg=dict(zip(n,-rn@current_n,strict=True))
    actual=np.array([vp[k]-vg[k] for k in CAPS])
    np.testing.assert_allclose(actual,UC+esr[:,None]*ic,atol=2.e-11)
    A=np.zeros_like(E)
    A[:N]=ic/cap[:,None]
    brake_v=[]
    for i,k in enumerate(BRAKES):
        across=vp[k]-vg[k]
        brake_v.append(across)
        # When released, the cable current circulates locally through the
        # high-side body diode. Ignore its short return trace and knee.
        state=gate[i]
        R=s.load+(s.switch if state else s.freewheel)
        A[N+i]=(across*float(state)-R*IL[i])/s.loop_uH
    rail=(current_p.T@rp@current_p+current_n.T@rn@current_n)
    dissip=rail+ic.T@(esr[:,None]*ic)+IL.T@np.diag(
        [s.load+(s.switch if b else s.freewheel) for b in gate])@IL
    supply=(sum(vp[k] for k in (('AW','BU') if not s.swap else ('AV','BV')))-
            sum(vg[k] for k in (('AV','BV') if not s.swap else ('AW','BU'))))*.5
    storage=UC.T@(cap[:,None]*A[:N])+IL.T@(s.loop_uH*A[N:N+2])
    balance=np.outer(GEN,supply)-dissip-storage
    # Equality for all states, not just one test vector.
    if abs(balance+balance.T).max()>1.e-9:
        raise ValueError('Regenerative power balance failed')
    return dict(A=A,vp=vp,vg=vg,cap_i=ic,cap_v=actual,datum=datum,rail=rail,
                brake_v=np.array(brake_v),supply=supply,dissip=dissip)


def state(s,net,logic,dt):
    vp,vg=net['vp'],net['vg']
    A=net['A'].copy()
    detectors=[]
    for i,k in enumerate(BRAKES):
        weights,tau,call,shunt=divider(s,i,logic[i])
        # The filter capacitor stores voltage relative to its own pad.
        target=weights@np.array([vp[k+'.A'],vg[k+'.C'],vg[k+'.CMP']+call*ONE])
        A[N+2+i]=(target-vg[k+'.FILTER']-UF[i])/tau
        detectors.append(UF[i]+vg[k+'.FILTER']-vg[k+'.REF']-shunt*ONE)
    return expm(A*dt),np.array(detectors),A


def bits(code):
    return bool(code&1),bool(code&2)


@lru_cache(maxsize=12)
def interval(s,h,dt):
    actual()
    s.caps()
    power=[network(s,h,bits(k)) for k in range(4)]
    modes=[state(s,power[i//4],bits(i%4),dt) for i in range(16)]
    return power,modes


def initial(s):
    x=np.zeros(M)
    x[:N]=50.4
    x[-1]=1.
    for i in (0,1):
        weights,tau,call,shunt=divider(s,i,False)
        x[N+2+i]=weights@np.array([50.4,0.,call])
        assert x[N+2+i]<shunt
    return x


def evolve(s,h,dt,amps,duration):
    """The comparator must persist for its delay before it changes state.

    The switch receives the new state after a separate transport delay.
    These are timing hypotheses, not device guarantees.
    """
    power,modes=interval(s,h,dt)
    delay=int(round(s.comparator_us/dt))
    wait=int(round(s.gate_us/dt))
    if min(delay,wait)<1 or abs(wait*dt-s.gate_us)>1.e-8 or abs(delay*dt-s.comparator_us)>1.e-8:
        raise ValueError('Resolve both delay times')
    count=round(duration/dt)
    data=np.empty((count,M))
    logic=np.zeros(count,dtype=np.int8)
    drive=np.zeros(count,dtype=np.int8)
    x=initial(s)
    x[-2]=amps
    control=0
    duty=0
    clock1=clock2=0
    for t in range(count):
        if t>=wait:
            duty=int(logic[t-wait])
        drive[t]=duty
        data[t]=x
        step,sense,A=modes[4*duty+control]
        a,b=sense@x
        clock1=clock1+1 if (a>=0)!=bool(control&1) else 0
        clock2=clock2+1 if (b>=0)!=bool(control&2) else 0
        # The decision after this interval uses the level at its start.
        logic[t]=control
        if clock1>=delay:
            control^=1
            clock1=0
        if clock2>=delay:
            control^=2
            clock2=0
        x=step@x
    if not np.all(np.isfinite(data)) or abs(data[:,-2]-amps).max()>1.e-8 or data[:,N:N+2].min()<-1.e-7:
        raise ValueError('Invalid supply current or reverse brake conduction')
    return power,data,logic,drive
