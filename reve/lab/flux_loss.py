"""Count inverter losses from the current actually present at each transition."""
from dataclasses import dataclass
import csv
import gzip
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from revc import stage

from . import heatmeter as m
from .heatmeter import EVIDENCE,check,T,DT,line
from .records import digest

FORECAST=EVIDENCE/'line.json'
GRID=EVIDENCE/'line-cases.csv.gz'
INPUTS=[*m.INPUTS,m.__file__,__file__,FORECAST,GRID]
STAGE={'G':stage.CHOICES['gan36'],'S':stage.CHOICES['small'],'I':stage.CHOICES['integrated']}
LEAD=.001
TRACE=.001
SENSE=.0012
WIRING=LEAD+TRACE+SENSE
U,V='upper','lower'
GROUP=('upper','lower','driver','gate_resistor','snub')
RATE=60000.


@dataclass
class Dissipation:
    high:np.ndarray
    low:np.ndarray
    drive:np.ndarray
    transition:np.ndarray
    conduction:np.ndarray
    branches:dict

    def check(self):
        total=self.high+self.low+self.drive
        check(np.isfinite(total).all() and np.max(abs(total-self.conduction-self.transition))<1.e-9,
              'bridge accounting')
        return self

    def panel(self,key):
        def group(x):return np.mean(x.sum(axis=1))
        values={key+'_W':group(self.conduction+self.transition),
            key+'_max_leg_W':np.max(np.mean(self.high+self.low+self.drive,axis=0)),
            key+'_max_chip_W':max(np.max(np.mean(x,axis=0)) for x in (self.low,self.high)),
            key+'_steady_W':group(self.conduction),key+'_extra_W':group(self.transition),
            key+'_driver_W':group(self.drive)}
        for k,x in self.branches.items():values[key+'_'+k+'_W']=group(x)
        return values


def measure(row,k):
    return float(row[k])


def grid():
    meta=json.loads(FORECAST.read_text())
    check(meta['outputs']['reve/evidence/'+GRID.name]==digest(GRID),'stale switching records')
    check(all(meta['results'][key]==0 for key in ('changed','warnings','discrepancies')),
          'unresolved switching replay')
    with gzip.open(GRID,'rt') as file:records=list(csv.DictReader(file))
    main=[r for r in records if r['solver']=='ngspice' and float(r['step_ps'])==50.
                and float(r['current']) in line.GRID]
    check(tuple(float(r['current']) for r in main)==line.GRID and
          all(not r['quality'] and not r['warnings'] and float(r['rail'])==42. and
              float(r['temp'])==125. for r in main),'unresolved edge quality')
    return main


class Map:
    KEYS=[k+'_'+p+'_'+('W' if k in ('lo','hi') else 'uJ') for k in ('lo','hi','rise','fall')
          for p in GROUP]+['upper_gate_nC','lower_gate_nC']

    def __init__(self,records=None,linear=False):
        r=grid() if records is None else records
        self.amps=np.array([float(a['current']) for a in r])
        self.bound=max(self.amps)
        self.linear=linear
        check(min(self.amps)==-self.bound and np.all(np.diff(self.amps)>0.),'current grid')
        self.values={name:np.array([measure(a,name) for a in r])for name in self.KEYS}
        self.curve={}
        for s in ('hi','lo','rise','fall','upper','lower'):
            keys=[k for k in self.KEYS if k.startswith(s+'_')]
            model=PchipInterpolator(self.amps,np.array([self.values[key] for key in keys]).T,
                                    extrapolate=False)
            self.curve[s]=keys,model

    def at(self,side,amps):
        check(np.max(abs(amps))<=self.bound,'no extrapolation')
        keys,model=self.curve[side]
        if self.linear:return {k:np.interp(amps,self.amps,self.values[k])for k in keys}
        return dict(zip(keys,np.moveaxis(model(amps),-1,0),strict=True))

    def calc(self,q,common=False):
        # The voltage state is defined by the unshifted ideal command,
        # consistent with subtraction of static power in the circuit.
        duty=(q['down_at']-q['up_at'])/T
        check(np.all(duty>0.) and np.all(duty<1.),'zero interval')
        check(np.max(q['max_A'])<=self.bound,'observed peak outside table')
        avg=q['mid_A']/T
        if common:rise=fall=on=off=avg
        else:
            rise,fall=q['rising'],q['falling']
            # Integrate i² separately for each state. A sign change near
            # zero could be poorly represented by one signed RMS value.
            on=np.copysign(np.sqrt(q['high_2']/(duty*T)),q['high_1'])
            off=np.copysign(np.sqrt(q['low_2']/((1.-duty)*T)),q['low_1'])
            # Recover the inclusive endpoint after cancellation in 1-duty.
            # Charge and the directly measured peaks still have strict limits.
            for state in (on,off):
                check(np.max(abs(state))<=self.bound+1.e-10,'RMS outside table')
                np.clip(state,-self.bound,self.bound,out=state)
        high=self.at('hi',on);low=self.at('lo',off)
        opening=self.at('rise',rise);closing=self.at('fall',fall)
        static=0.;up=0.;down=0.
        terms={}
        for k in GROUP:
            a=duty*high['hi_'+k+'_W']+(1.-duty)*low['lo_'+k+'_W']
            b=opening['rise_'+k+'_uJ']*(1.e-6/T)
            c=closing['fall_'+k+'_uJ']*(1.e-6/T)
            static=static+a
            up=up+b
            down=down+c
            terms[k]=a+b+c
        drive=terms['driver']+terms['gate_resistor']+terms['snub']+line.hm.IDLE
        return Dissipation(terms[U],terms[V],drive,up+down+line.hm.IDLE,
                           static,dict(up=up,down=down)).check()


def simple(q,stage_code,volts,ramp,worst=False,recovery=1.,fall=1.):
    # Screening assumptions. This is not a package temperature model.
    choice=STAGE[stage_code]
    R=choice.hot(worst)
    high=q['high_2']*R/T
    low=q['low_2']*R/T
    # End of a free interval. Resistive turn-on work is the integral of
    # (target minus terminal voltage) times (load plus dQ/dt). A forced
    # ramp may be inconsistent with the unconstrained current if assisted
    # motion is fast. Record and omit any negative turn-on estimate.
    load_hi=(q['C_on_J']+q['overlap_hi'])/T
    load_lo=(q['C_off_J']+q['overlap_lo'])/T
    credit=-np.minimum(load_hi,0.)-np.minimum(load_lo,0.)
    heat_hi=np.maximum(load_hi,0.)
    heat_lo=np.maximum(load_lo,0.)
    charge=(q['C_on_J']+q['C_off_J'])/T
    opening=.5*volts*ramp*fall/T
    fall_hi=opening*np.maximum(q['falling'],0.)
    fall_lo=opening*np.maximum(-q['rising'],0.)
    # Diode or reverse-channel clamp from the biased floating-capacitor
    # solve. Allocate to the rail whose clamp conducted.
    up_hi=q['lo_V']>volts
    down_hi=q['hi_V']>volts
    norm=q['clamped_C']
    counted=(up_hi*q['up_charge']+down_hi*q['down_charge'])
    upper_share=np.divide(counted,norm,out=np.zeros_like(norm),where=norm>0.)
    reverse=q['reverse_J']/T
    fixed=volts*choice.sw['Qrr_nC']*1.e-9*recovery/T
    recovery_hi=fixed*((q['up_charge']>0.) & (q['lo_V']<0.))
    recovery_lo=fixed*((q['down_charge']>0.) & (q['hi_V']>volts))
    # Reverse recovery here charged to the incoming switch. Allocation
    # between the two devices is a thermal sensitivity.
    mid=heat_hi+heat_lo+fall_hi+fall_lo
    aux=np.full_like(high,stage.drive(choice,volts,RATE)[0]/3)
    extra=mid+reverse+recovery_hi+recovery_lo+aux
    return Dissipation(high+heat_hi+fall_hi+reverse*upper_share+recovery_hi,
                       low+heat_lo+fall_lo+reverse*(1.-upper_share)+recovery_lo,
                       aux,extra,high+low,
                       dict(cap=charge,overlap=mid-charge,reverse=reverse,correction=credit,
                            recovery=recovery_hi+recovery_lo)).check()


def cut(samples,start,end):
    return {k:data[3*start:3*end]for k,data in samples.items()}


def summary(q,z,profile,curves):
    p=profile
    ref=simple(q,z.stage,z.bus,p.ramp)
    trace=ref.panel('base')
    rms2=q['mid_A2'].sum(axis=1)/T
    rates=abs(q['rising']-q['falling'])
    trace.update(uncertain_W=simple(q,z.stage,z.bus,p.ramp,recovery=0.,fall=0.).panel('low')['low_W'],
        stress_W=simple(q,z.stage,z.bus,p.ramp,True,2.,2.).panel('high')['high_W'],
        base_R=STAGE[z.stage].hot(),line_drop_W=LEAD*np.mean(rms2),
        trace_W=TRACE*np.mean(rms2),sense_W=SENSE*np.mean(rms2),
        over_60=int(np.count_nonzero(q['max_A']>60.)),
        phase_absolute_A=float(np.max(q['max_A'])),ripple_A=np.max(rates),
        nominal_gap_ns=p.gap*1.e9,edge_ns=p.ramp*1.e9,
        mismatch=np.count_nonzero(q['rising']*q['falling']<0.),
        min_lower_us=np.min(q['up_at']+T-q['low_start'])*1.e6,
        shortest_lower_us=np.min(q['up_at'][1:]+T-q['low_start'][:-1])*1.e6,
        shortest_upper_us=np.min(q['down_at']-q['high_start'])*1.e6)
    if curves is not None:
        check(z.stage=='G' and z.bus==42.,'EPC table domain')
        normal,alternate=curves
        full=normal.calc(q)
        trace.update(full.panel('circuit'))
        trace.update(normal.calc(q,True).panel('shared'))
        trace.update(alternate.calc(q).panel('linear'))
    return trace
