"""Direct checks of the rail windows, brake thresholds and supply startup.

Static estimates with separate errors for the safe rail, reference,
feedback network and divider. All voltages mV except startup in V.
This is a corner screen, not a bound on switching or fault response.
"""
import argparse
import math
from dataclasses import dataclass
from itertools import product

import numpy as np
from scipy.optimize import brentq

from metal import FOLDER,Cache,table
from loads import model
from buck import number
from rail_budget import stages
from rail_result import states

@dataclass(frozen=True)
class Config:
    ref:str
    r:float
    cap:float
    driver:str
    feedback:float=453.
    over:float=3.92
    under:float=2.32
    comparator:str='TLV1704AIPWR'
    regulator:str='TLV62569PDDCR'

    @property
    def bias_uA(self):
        return {'TLV1704AIPWR':.020,'LM2901BIPWR':.050}[self.comparator]

    @property
    def start(self):
        # Use the most pessimistic value, inferred from 6.5 V minimum
        # turn-off plus 0.8 V minimum hysteresis for the 8 V device.
        return 3.8 if self.driver=='UCC27524DR' else 7.3

    @property
    def span(self):
        # Magnitude at full temperature, then the total change over
        # the cathode current range used in this circuit. Use both
        # intervals if the chosen bias exceeds 1 mA.
        delta,first,last={'LM4040C25QDBZR':(38.,1.,8.),
                          'LM4050AEM3-2.5/NOPB':(15.,1.2,8.)}[self.ref]
        return delta+first+(last if self.r<12. else 0.)


OLD=Config('LM4040C25QDBZR',6.8,100.,'UCC27524DR')
TIGHT=Config('LM4050AEM3-2.5/NOPB',15.,1.,'2EDN8534FXTMA1')
# Initial hot change per RT0603. Each endpoint is allowed an
# independent 100 C change at the stated absolute TCR.
RT=.001+100*25.e-6
RC=.01+100*100.e-6
SUP={'3V3':(.588,.612),'5V':(.784,.816),'SAFE12':(1.181,1.218),'DRV15':(1.181,1.218)}
WINDOW={'3V3':('V',2.32,3.92),'5V':('F',8.66,11.5),'DRV15':('D',44.2,56.2),
        'SAFE12':('S',30.1,45.3),'LINK':('L',76.6,226.)}


def actual():
    c=model()
    def val(k):
        return number(c.parts[k].value)
    def pn(k):
        return c.parts[k].mpn
    design=Config(pn('D1.REF'),round(.001*val('D1.ZB'),6),round(1.e9*val('D1.CZ'),5),pn('D1.DRV'),
                  .001*val('DC.FT'),.001*val('LIMIT.VH0'),.001*val('LIMIT.VL0'),pn('LIMIT.AMPS'),pn('DC.U3'))
    for key in ['LIMIT.LINK','LIMIT.DC','T.PAIR0','T.PAIR1','T.PAIR2']:
        assert pn(key)==design.comparator
    for bank in ['D1','D2','LIMIT']:
        assert pn(bank+'.REF')==design.ref
        assert abs(.001*val(bank+'.ZB')-design.r)<1.e-6
        assert abs(val(bank+'.CZ')*1.e9-design.cap)<1.e-5
    assert pn('D2.DRV')==design.driver
    assert val('DC.FB')==10200. and val('DC.FT')==56200.
    assert design.regulator=='TPS628303KRZER' and c.parts['DC.U3'].net(3)=='GND'
    for rail,(letter,lo,hi) in WINDOW.items():
        for state,expected in zip('LH',(lo,hi)):
            stem='LIMIT.'+letter+state
            assert val(stem+'R')==10000.
            if rail!='3V3':
                x=val(stem+'0')+(val(stem+'1') if rail=='LINK' else 0.)
                assert math.isclose(x,1000.*expected)
    for i,b in enumerate(('D1','D2')):
        for tag,goal in [('A',100.e3+i*5.e3),('B',105.e3),('C',10.e3),
                         ('HY',1210.e3),('PU',4.7e3),('FILTER',100.e-12)]:
            assert math.isclose(val(b+'.'+tag),goal)
    return design


def feedback(definition,rail,side):
    st=stages[rail]
    revised=rail=='3V3' and definition.regulator=='TPS628303KRZER'
    base=st.ratio if rail!='3V3' else definition.feedback/(10.2 if revised else 100.)
    ratio=base*(1+RT*side)/(1-RT*side)
    if revised:
        # TI SLVSG98B p6, .47 µH, effective C >=15 µF. Include PFM
        # error and either polarity of FB leakage at each endpoint.
        reference=.495 if side<0 else .510
        leak=side*70.e-9*definition.feedback*1000.*(1.+RT*side)
        return ratio,reference+leak/(1.+ratio)
    if rail=='5V':
        # TPS62933DRLR (SLUSEA4D, electrical characteristics p6).
        # A possible 150 nA at FB changes the top resistor's drop.
        # Express it as an equivalent reference shift, as for U902.
        assert model().parts[st.control].mpn=='TPS62933DRLR'
        upper=number(model().parts[st.top].value)*(1.+RT*side)
        return ratio,SUP[rail][int(side>0)]+side*150.e-9*upper/(1.+ratio)
    return ratio,SUP[rail][int(side>0)]


def shifted(op,definition,rail,side):
    stage=stages[rail]
    v,a=feedback(definition,rail,side)
    g=op.gnd(stage.control,stage.ctl_pin)
    b=op.gnd(stage.low,2)
    return a*1000*(1+v)+v*(g-b)+g-stage.absolute(g,b)


def window(definition,rail,edge,sign,op=None):
    """Threshold translated to the regulated output. sign gives the
    direction of the *threshold* change. For a supply-margin check, let
    the supply voltage vary in the opposite direction.
    """
    letter,low,high=WINDOW[rail]
    if rail=='3V3':
        low,high=definition.under,definition.over
    top=low if edge=='L' else high
    ref=2500.+sign*(definition.span+5.5)
    bottom=0.
    wire=0.
    if op:
        ref+=op.gnd('LIMIT.REF',2)
        bottom=op.gnd('LIMIT.'+letter+edge+'R',2)
        if rail=='LINK':
            wire=op.get(rail,'LIMIT.L'+edge+'0')-48000.
        else:
            st=stages[rail]
            probe='LIMIT.'+letter+edge+'0'
            wire=op.get(rail,probe)-op.get(rail,st.top)
    rt=top*(1+sign*RT)
    rb=10.*(1-sign*RT)
    # Bound the input disturbance in either direction, µA × kΩ = mV.
    return ref+rt*((ref-bottom)/rb+sign*definition.bias_uA)-wire


def socket_windows(db,config):
    """Absolute rail at each socket feed in regulation and at a rising fault.

    Sweep the local feedback and return contacts together. A high trip
    removes motor drive. It does not remove the IO rail.
    """
    rows=[]
    for op in db:
        st=stages['3V3']
        ref=op.get('3V3',st.top)
        lo=shifted(op,config,'3V3',-1)
        hi=shifted(op,config,'3V3',+1)
        end=window(config,'3V3','H',+1,op)-ref
        for key,n,g in [('J2',2,1),('J2',4,1),('J1',24,27),('J1',26,27),('J1',29,28),('J1',31,28)]:
            v=op.get('3V3','SOM.'+key,n)-op.gnd('SOM.'+key,g)
            rows.append([op.case,op.name,key,n,g,v+lo,v,v+hi,v+end])
    return rows


def idle_margin(definition):
    # Exact zero-gradient collision can occur independent of the
    # motor current and without a board model.
    v,r=feedback(definition,'3V3',1)
    return window(definition,'3V3','H',-1)-(1+v)*1000*r


def window_set(db,definition):
    rows=[]
    for rail in WINDOW:
        thresholds={}
        for edge in 'LH':
            for k in (-1,1):
                thresholds[edge,k]=np.array([window(definition,rail,edge,k,op) for op in db])
        low=thresholds['L',1]
        high=thresholds['H',-1]
        if rail=='LINK':
            smin,smax=24000.,50400.
        else:
            st=stages[rail]
            v=np.array([op.get(rail,st.top) for op in db])
            smin=v+np.array([shifted(op,definition,rail,-1) for op in db])
            smax=v+np.array([shifted(op,definition,rail,+1) for op in db])
        rows.append([rail,np.min(thresholds['L',-1]),np.max(low),np.min(smin),np.max(smax),
                     np.min(high),np.max(thresholds['H',1]),np.min(smin-low),np.min(high-smax)])
    return rows


def brake(definition,op,bank,edge,sgn):
    # At the rising trip point the output may be anywhere from its
    # local return to 550 mV above it. The maximal threshold occurs
    # with zero saturation drop and a smaller hysteresis resistor.
    rt=(205. if bank=='D1' else 210.)*(1.+sgn*RT)
    rb=10.*(1.-sgn*RT)
    th=op.gnd(bank+'.REF',2)+2500.+sgn*(definition.span+4.)
    low=op.gnd(bank+'.C',2)
    neg=op.gnd(bank+'.CMP',4)
    wire=op.get('LINK',bank+'.A')-48000.
    # Treat the 50 nA sourcing bias as a symmetric perturbation.
    def match(s,r):
        return th+rt*((th-low)/rb+(th-s)/r+.05*sgn)-wire
    if edge=='rise':
        return match(neg+(0 if sgn>0 else 550.),1210.*(1.-sgn*RC))
    feed=op.get('SAFE12',bank+'.CMP',8)+shifted(op,definition,'SAFE12',-sgn)
    # Span open circuit through a 50 kΩ input pulldown. Only typical
    # pull figures are published, so this variation is a study.
    target=[]
    for direction,load in product((-1,1),(50.,100.,250.,1.e12)):
        pull=4.7*(1+direction*RC)
        r=1210.*(1.+sgn*RC)+load*pull/(load+pull)
        target.append(match((neg*pull+feed*load)/(load+pull),r))
    return max(target) if sgn>0 else min(target)


def brake_set(db,definition):
    return [[bank,edge,min(brake(definition,op,bank,edge,-1) for op in db),
             max(brake(definition,op,bank,edge,1) for op in db)]
            for bank in ('D1','D2') for edge in ('rise','fall')]


def unregulated(t,slope,tau):
    """Unclamped capacitor, t in µs, slope V/µs, tau in µs."""
    return slope*(t+tau*math.expm1(-t/tau))


def startup(definition,slope,*,scale=1.,link=50.4,bank=1):
    """Rising safe supply while the local bus stays high.

    The comparison is against the ON state, with a high driver input.
    Use an ideal active clamp and add a separate settling requirement.
    """
    tau=definition.r*definition.cap*scale
    top=205. if bank==1 else 210.
    # Feedback biases the output toward staying on. Take high as the
    # full supply voltage, conservatively ignoring the pull resistors.
    duration=12./slope
    last=unregulated(duration,slope,tau)
    def raw(t):
        if t<=duration:
            return unregulated(t,slope,tau)
        return 12.+(last-12.)*math.exp(-(t-duration)/tau)
    def test(t):
        div=(link/top+min(12.,slope*t)/1210.)/(1/top+1/10.+1/1210.)
        return min(2.5,raw(t))-div
    stop=duration+tau
    cutoff=(brentq(test,0.,stop,xtol=1.e-11) if test(stop)>0. else math.inf)
    ready=brentq(lambda t:raw(t)-2.5,0.,stop)
    on=definition.start/slope
    v=unregulated(on,slope,tau)
    power=max(0.,cutoff-max(on,4.5/slope))
    return min(2.5,v),ready,on,cutoff,on-ready,power


def hand():
    # Independent values from a single RC ramp and Ohm's law.
    assert abs(unregulated(1.,1.,1.)-math.exp(-1))<1.e-12
    # At t=680 µs, a 6.8 kΩ / 100 nF filter on a 6 V/ms ramp
    # has reached only 4.08/e V, below the 2.5 V threshold.
    assert abs(unregulated(680.,.006,680.)-4.08/math.e)<1.e-12
    assert abs(startup(OLD,.006)[0]-unregulated(3.8/.006,.006,680.))<1.e-12
    assert startup(OLD,.006)[-1]>100.
    # Independent supply at its largest allowed feedback voltage.
    assert abs((1+4.53*1.0035/.9965)*612.-3403.8346814)<1.e-6
    assert idle_margin(OLD)<-3.


def run(db,strict):
    actual_config=actual()
    hand()
    windows=[]
    brakes=[]
    ramps=[]
    for name,config in [('original',OLD),('reference_only',TIGHT),('board',actual_config)]:
        w=window_set(db,config)
        socket=socket_windows(db,config)
        highest=max(row[-2] for row in socket)
        fault=max(row[-1] for row in socket)
        print(name,'IO supply low, high, high trip (mV)',round(min(row[-4] for row in socket),2),
              round(highest,2),round(fault,2))
        if name=='board':
            table(FOLDER/'io-window.csv','Load Case Header Supply Ground Min_mV Study_mV Max_mV TripHigh_mV',socket)
            if strict:
                assert highest<3465. and fault<3750.
        b=brake_set(db,config)
        print(name,'Window mV')
        for line in w:
            print(line[0],np.round(line[1:],2))
        for line in b:
            print(name,*line[:2],np.round(line[2:],1))
        windows.extend([[name,*r] for r in w])
        brakes.extend([[name,*r] for r in b])
        for slope,k,link,bank in product([12./4750.,.004,.006,12.5/1750.,.02,.05,.10,.175,.35],
                                         (.5,1.,1.13),(24.,36.,48.,50.4),(1,2)):
            item=startup(config,slope,scale=k,link=link,bank=bank)
            ramps.append([name,link,bank,slope,k,*item])
        subset=[r for r in ramps if r[0]==name and r[3]<=.175]
        print(name,'shortest wait after reference us, greatest false request us',
              min(r[-2] for r in subset),max(r[-1] for r in subset))
        if strict and name=='board':
            assert min(min(row[-2:]) for row in w)>0.,'regulated supply outside monitor window'
            assert min(r[-2] for r in subset)>0. and max(r[-1] for r in subset)==0.,'driver starts too early'
            assert min(row[2] for row in b if row[1]=='fall')>50400.
            assert max(row[3] for row in b if row[1]=='rise')<w[-1][5]
    table(FOLDER/'monitor-window.csv','Option Net LowMin_mV LowMax_mV SourceMin_mV SourceMax_mV '
          'HighMin_mV HighMax_mV LowMargin_mV HighMargin_mV',windows)
    table(FOLDER/'brake-range.csv','Option Bank Edge Min_mV Max_mV',brakes)
    table(FOLDER/'brake-ramp.csv','Option Link_V Bank Slope_V_per_us RelativeRC RefAtEnable_V Ready_us '
          'EarliestEnable_us RequestEnds_us Lead_us ValidSupplyRequest_us',ramps)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--strict',action='store_true')
    p.add_argument('--h',type=float,default=.05)
    a=p.parse_args()
    run(list(states(FOLDER/'dc'/f'{a.h:g}'/'rails',Cache().header['sha256'])),a.strict)
