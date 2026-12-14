"""Assess each wired overtemperature input and a faulty telemetry output.

Voltages are mV, resistances kΩ, currents µA. No inferred junction
temperature. A higher local temperature lowers the sensor resistance.
"""
from itertools import product
from pathlib import Path
import argparse
import math
import numpy as np

from metal import FOLDER,Cache,LEGS,table
from loads import model
from buck import number
from rail_result import states
from guard_screen import actual,shifted,RT
from rail_budget import stages

LOGIC_MV=1000.*stages['3V3'].volts

# TDK B57330V2103F260 R/T 8509, table page 6, normalized R/R25.
TEMP=np.arange(-55.,126.,5.)
RATIO=np.array([44.605,33.281,25.044,19.003,14.536,11.206,8.7041,6.8104,5.3665,4.2576,3.4001,2.7326,
                2.2096,1.7973,1.4703,1.2093,1.,.83113,.69418,.58255,.49112,.41587,.35365,.30197,
                .25888,.22278,.19243,.16681,.1451,.12663,.11088,.097381,.085788,.075795,.067155,
                .059663,.053146])


def ntc(t):
    assert -55.<=t<=125.
    return 10.*np.exp(np.interp(t,TEMP,np.log(RATIO)))


def node(v,g,r,top=10.,*,drive=0.,series=math.inf,injected=0.):
    if series==0.:
        return drive
    if r==0.:
        return g
    return (v/top+g/r+drive/series+injected)/(1./top+1./r+1./series)


def installed(ch):
    c=model()
    p=c.parts
    name=ch+'_TEMP'
    a=ch[0]
    place='SENS'+a+'.'
    index='UVW'.index(ch[1])
    pin=(15,16,1)[index]
    src=p[place+'ADC'].net(pin)
    assert p[ch+'.TEMP'].net(1)==name
    assert p[ch+'.TEMP'].mpn=='B57330V2103F260'
    if src==name:
        return 0.,0.
    rs=p[place+'RT'+str(index)]
    cap=p[place+'CT'+str(index)]
    guard=p[place+'LIM'+str(index)]
    assert guard.net(2)==src and guard.value=='470R'
    assert rs.net(1)==name and rs.net(2)==guard.net(1) and cap.net(1)==guard.net(1) and cap.net(2)=='GND'
    assert not rs.dnp and not cap.dnp
    return number(rs.value)/1000.,number(cap.value)*1.e9


def example():
    v=LOGIC_MV
    low=v*9.76/(100.+9.76)
    high=v*100./102.49
    r=ntc(110.)
    print('At 110 °C original threshold mV',low,high,'sensor kΩ',r,'unloaded mV',node(v,0.,r))
    # Model a driven pin at 0.8*AVDD with a finite 2 mA source.
    # A 329 Ω output limited to 2 mA illustrates that DC point.
    # More severe direct force to a rail is used for the isolation sweep.
    for name,series in [('direct',0.),('fitted',installed('AU')[0]),('590k',590.),('1M21',1210.)]:
        val=node(v,0.,r,drive=v,series=.329+series)
        if (v-val)/(.329+series)>2000.:
            val=node(v,0.,r,injected=2000.)
            current=2.
        else:
            current=(v-val)/(.329+series)*.001
        print(name,'mV at trip input',val,'pin mA',current,'OK is',low<val<high)



def threshold(op,high,side,upper=None):
    stem='T.BAD' if high else 'T.HOT'
    v=op.get('3V3',stem+'UP')
    g=op.gnd(stem+'DN',2)
    top=number(model().parts[stem+'UP'].value)*.001
    rt=(upper if high and upper is not None else top)*(1.-side*RT)
    rb=number(model().parts[stem+'DN'].value)*.001*(1.+side*RT)
    # Six 50 nA inputs on each common reference. Allow either direction.
    return node(v,g,rb,rt,injected=side*6*.05)+5.5*side


def solve(op,ch,r,side,upper=None):
    """Hot trip extremum. +1 means late. The same NTC and divider
    errors apply in the -40 °C cold test except for the beta sign.
    """
    v=op.get('3V3','T.P'+ch)
    g=op.gnd(ch+'.TEMP',2)
    adc='SENS'+ch[0]+'.ADC'
    source=op.get('3V3',adc,7)
    zero=op.gnd(adc,9)
    rt=10.*(1.-RT*side)
    low=threshold(op,False,-side)
    high=threshold(op,True,-side,upper)
    inject=.05*2.*side
    driven=source if side>0 else zero
    # One percent initial, another one percent sensitivity to reflow/aging,
    # and a beta error of one percent applied to log(R/R25).
    initial=10.*(1.+.01*side)**2
    rh=initial*RATIO**(1.-.01*side)
    current=(v-low)/rt+(driven-low)/r+inject
    assert current>0. and low>g,(low,g)
    tr=(low-g)/current
    # Never clip a late trip to 125 C.
    x=float(np.interp(math.log(tr),np.log(rh[::-1]),TEMP[::-1],left=math.inf,right=-math.inf))
    short=low-g
    cold=node(v,g,initial*(ntc(-40.)/10.)**(1.+.01*side),rt,
              drive=driven,series=r,injected=inject)
    opened=node(v,g,math.inf,rt,drive=driven,series=r,injected=inject)
    return x,short,opened-high,high-cold,low,high,g


def run(h,require=False):
    config=actual()
    sha=Cache().header['sha256']
    folder=FOLDER/'dc'/f'{h:g}'/'rails'
    out=[]
    chosen=set(installed(ch) for ch in LEGS)
    assert len(chosen)==1
    sr,cf=next(iter(chosen))
    if require:
        assert sr and cf
    choices={'normal':math.inf,'100k':98.,'332k':332.*(1.-RT),'590k':590.*(1.-RT),'1M21':1210.*.98}
    choices['old590k']=choices['590k']
    choices['old332k']=choices['332k']
    if sr:
        tol=RT if model().parts['SENSA.RT0'].mpn.startswith('RT0603') else .02
        choices['fitted']=sr*(1.-tol)
    for op in states(folder,sha,reverse=True):
        for edge in (-1,0,1):
            delta=shifted(op,config,'3V3',edge) if edge else 0.
            op.shift('3V3',delta)
            for ch in LEGS:
                for key,r in choices.items():
                    old=2.49 if key.startswith('old') else None
                    early,late=(solve(op,ch,r,s,old) for s in (-1,1))
                    # Short detection worst at smallest lower threshold.
                    # Open worst at largest upper threshold and lowest pin drive.
                    row=[sha,h,op.case,op.name,edge,ch,key,r,early[0],late[0],
                         late[1],early[2],late[3],late[4],early[5],late[6]]
                    out.append(row)
            op.shift('3V3',-delta)
    table(folder/'thermal-input.csv','PCB Mesh Load Case Supply Leg Option Min_kOhm '
          'Early_C Late_C Short_mV Open_mV Cold_mV MinLow_mV MaxHigh_mV Return_mV',out)
    extrema=[]
    for key in choices:
        rows=[r for r in out if r[6]==key]
        assert len(rows)==114*6
        values=np.array([r[8:] for r in rows])
        worst=max(rows,key=lambda r:r[9])
        block=np.r_[min(values[:,0]),max(values[:,1]),values[:,2:5].min(axis=0)]
        extrema.append(block)
        print(key,'trip °C and short, open, cold margins mV',np.round(block,3),
              'latest at',worst[2:6])
        if key in ('100k','old332k'):
            assert block[3]<0.
        if key in ('normal','fitted') and require:
            assert min(block[2:])>0.,'masked sensor fault or early cold limit'
            assert np.isfinite(block[:2]).all(),'trip outside calibrated sensor range'
    return np.array(extrema)


def indicated(v,supply=LOGIC_MV):
    if not 0.<v<supply:
        return math.nan
    q=v/(supply-v)
    return float(np.interp(math.log(q),np.log(RATIO[::-1]),TEMP[::-1],
                           left=math.nan,right=math.nan))


def acquisition():
    """Charge errors at the converter. A held rail, even at startup,
    bounds the steady load on the independent comparator.
    """
    from meter_study import sample
    r,c=installed('AU')
    assert r==590. and math.isclose(c,100.,rel_tol=1.e-12)
    assert math.isclose(indicated(1627.450980392157),25.)
    rmax=(r+10.)*(1.+RT)*1000.
    def disturbance(source,cap,period):
        return max(sample(source,cap*f*1.e-9,1.e-6,period,prior=3.465,Rs=150.+470.*k)[0]
                   for f in np.linspace(.5,1.10,31) for k in (.98,1.02))*1000.
    slow=rmax*c*1.10e-6
    print('Longest electrical tau ms and settle within 1% ms',slow,slow*math.log(100.))
    rows=[]
    for cx in (10.,47.,100.,220.):
        tau=rmax*cx*1.10e-6
        for period in (50.e-6,.05,.10):
            rows.append([cx,period*1000.,disturbance(rmax,cx,period),tau,tau*math.log(100.)])
    table(FOLDER/'temperature-candidates.csv','Cap_nF Scan_ms Kick_mV Tau_ms Settle1pct_ms',rows)
    # Worst-case rail-to-rail mismatch between successive conversions.
    # Repetitive 20 kHz on one slow channel is a negative control.
    rows=[]
    for t in (-40.,25.,100.):
        reading=node(LOGIC_MV,0.,ntc(t))
        assert math.isclose(indicated(reading),t,abs_tol=1.e-8)
        source=(r*(1.+RT)+1./(1./ntc(t)+1./(10.*(1.+RT))))*1.e3
        for period in (50.e-6,.05,.10):
            kick=disturbance(source,c,period)
            # Hand check using charge sharing with 50% capacitance
            # and exponential recovery between successive acquisitions.
            cf=c*.5e-9
            share=12.e-12/(cf+12.e-12)
            expected=3465.*share/(1.-(1-share)*math.exp(-period/(source*cf)))
            assert abs(kick/expected-1.)<.001,(kick,expected)
            if period>=.05:
                assert kick<1.1
            else:
                assert kick>300.
            for na in (0.,1.,10.,100.):
                leak=(source+470.*1.02)*na*1.e-6
                warm,cool=[indicated(reading+d*(kick+leak)) for d in (-1,1)]
                rows.append([t,period*1000.,na,reading,kick,leak,cool,warm])
                if (na==0.) or (period==.10 and t==100.):
                    print('NTC °C, period ms, leak nA, nominal mV, kick mV, leak mV, indicated °C',
                          np.round(rows[-1],4))
    table(FOLDER/'temperature-sampling.csv','Actual_C Scan_ms Leakage_nA Input_mV Kick_mV Shift_mV Cold_C Hot_C',rows)


if __name__=='__main__':
    example()
    acquisition()
    p=argparse.ArgumentParser()
    p.add_argument('--h',nargs='+',type=float,default=[.07,.05])
    p.add_argument('--strict',action='store_true')
    a=p.parse_args()
    old=None
    for h in a.h:
        data=run(h,a.strict)
        if old is not None:
            delta=np.max(abs(data-old),axis=0)
            print('Largest change °C, mV',delta)
            assert max(delta[:2])<.08 and max(delta[2:])<.5
        old=data
