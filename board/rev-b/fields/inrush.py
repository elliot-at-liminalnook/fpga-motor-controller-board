"""Charge, supply slew and gate-bias startup screens from actual capacitance.

These calculations identify stress and the need for sequencing evidence.
They do not emulate converter control loops or assign current ratings.
"""
from itertools import product
import math
from scipy.optimize import brentq
from guard_screen import startup,actual,OLD
from rail_budget import stages,high
from loads import model
from buck import number
from metal import LEGS,FOLDER,table


def capacitance(rail,low='GND'):
    """µF of nominal ceramic storage directly across these two nets."""
    parts={k:number(v.value)*1.e6 for k,v in model().parts.items()
           if v.ref[0]=='C' and not v.dnp and {v.net(1),v.net(2)}=={rail,low}}
    return sum(parts.values())


def drive():
    rows=[]
    for name,cap,volts,time in [
        ('DRV15',capacitance('DRV15'),stages['DRV15'].volts,[1750.,3500.,4750.]),
        ('SAFE12',capacitance('SAFE12'),stages['SAFE12'].volts,[1750.,3000.,4750.]),
        ('5V',capacitance('5V'),stages['5V'].volts,
         [33000.*fraction*ref/i for fraction,ref,i in [(.5,.784,6.5),(1.,.8,5.5),(1.1,.816,4.5)]]),
        ('3V3',capacitance('3V3'),stages['3V3'].volts,[t/.95 for t in (530.,880.,1300.)])]:
        for us,fraction in product(time,(.25,.50,1.,1.10)):
            current=cap*fraction*volts/us
            energy=cap*fraction*volts**2/2000
            assert math.isclose(current*volts*us*.5e-3,energy,abs_tol=1.e-10)
            rows.append([name,cap,fraction,volts,us,current,energy])
        typ=next(r for r in rows if r[0]==name and r[2]==1 and r[4]==time[1])
        print(name, 'total uF, typical ramp us, nominal and high charge A',
              [round(v,5) for v in (cap,time[1],typ[-2],max(r[-2] for r in rows if r[0]==name))])
    table(FOLDER/'inrush.csv','Rail Nominal_uF EffectiveFraction Voltage_V Ramp_us Charge_A Storage_mJ',rows)


def isolated():
    # UVLO of the secondary controller at FBVDD = 0.9 V. Reaching
    # that level within 28.4 ms is different from full regulation.
    # Take a second point at the nominal target over an assumed 25 ms.
    caps=[capacitance(k+'_FLOAT',k+'_SW') for k in LEGS]
    assert max(caps)-min(caps)<1.e-9
    rows=[]
    for v,us,i,preload in product([.9,2.5],[25000.,28400.],[.25,.5,1.,1.1],[0.,.0124,.0191]):
        target=high(0)['bias_V']*v/2.5
        current=caps[0]*i*target/us
        # Upper screening load. The full 5.3 mA disabled-output
        # quiescent current need not flow at very low voltage.
        budget=current+preload+.0053+target/61100.
        rows.append([v,target,caps[0],i,us,current,preload,budget,budget*target])
    table(FOLDER/'bias-start.csv','Feedback_V Output_V Nominal_uF EffectiveFraction Ramp_us Charge_A '
          'AssumedSensor_A Total_A Final_W',rows)
    for v,t in [(0.9,28400.),(2.5,25000.)]:
        print('Bias at',v,t,'max demand',max(r[-2:] for r in rows if r[0]==v and r[4]==t))


def lead(f,amps,cap):
    return startup(f,amps/cap,scale=1.13,link=50.4)[-2]


def return_slew():
    f=actual()
    c=capacitance('SAFE12')
    rows=[]
    for amps in (1.25,1.75,2.6):
        for effective in sorted({c*1.1,c,c*.5,c*.25,10.,5.,2.5,1.75}):
            slope=amps/effective
            gap=lead(f,amps,effective)
            rows.append([amps,effective,slope,12./slope,gap])
        # Extra time for response is a scenario, not a threshold guarantee.
        for pad in (0.,5.,10.):
            req=brentq(lambda cap:lead(f,amps,cap)-pad,.01,50.)
            print(amps,'A, reference lead us',pad,'requires uF',round(req,5))
    table(FOLDER/'safe-slew.csv','Assumed_A Effective_uF MaxSlope_V_us ShortestRamp_us Lead_us',rows)
    # The 12 µs artificial edge in brake_spice.py implies 1 A/µF.
    # It still produces a request on the board. Keep that fault visible.
    assert startup(f,1.,scale=1.13)[-1]>1.
    assert lead(f,1.75,10.)>10. and lead(f,1.75,1.75)<0.
    assert lead(OLD,1.75,10.)<0.


def hand():
    # Direct shunts, independent of the sweep. No 3.3 nF feedback capacitor.
    assert math.isclose(capacitance('SAFE12'),2*22+2*2.2+10*.1,abs_tol=1.e-9)
    assert math.isclose(capacitance('DRV15'),21*22+13*.1,abs_tol=1.e-9)
    assert math.isclose(capacitance('AU_FLOAT','AU_SW'),44.2,abs_tol=1.e-9)
    # 10 µF at 1.75 A takes 68.5714 µs to gain 12 V. At that
    # rate a 16.95 µs RC reaches 2.5 V near 27.98 µs. The driver
    # can enable by 7.3 V / 0.175 V per microsecond.
    assert math.isclose(lead(actual(),1.75,10.),7.3/.175-27.98355,abs_tol=.001)


if __name__=='__main__':
    hand()
    drive()
    isolated()
    return_slew()
