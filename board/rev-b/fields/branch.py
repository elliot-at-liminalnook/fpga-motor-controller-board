"""Signed branch protection and two signal-path faults.

Inputs mV, µA, kΩ and pF. Time results in µs. The two outputs pull
CURRENT_OK low on either side of the window. This is a slow supervisory
trip and has no authority over the faster phase or gate trips.
"""
from dataclasses import dataclass
import math
from metal import FOLDER,Cache,table
from loads import model
from buck import number
from rail_budget import stages


@dataclass(frozen=True)
class Filter:
    series:float
    shunt:float
    cap:float
    comparator:str
    top:float=10.

    @property
    def low(self):
        return {'TLV1704AIPWR':900.,'LM2901BIPWR':550.,'TLV1824PWR':250.}[self.comparator]

    def open_us(self,start,level,bias=0.,extra=0.,g=0.):
        """Output or series connection lifts. Positive bias charges the filter."""
        if start<=level:
            return 0.
        if math.isinf(self.shunt):
            if bias>=0.:
                return math.inf
            return (self.cap+extra)*.001*(level-start)/bias
        end=g+bias*self.shunt
        if end>=level:
            return math.inf
        return .001*self.shunt*(self.cap+extra)*math.log((start-end)/(level-end))

    def required(self,level,bias=0.,g=0.):
        """Amplifier voltage for specified comparator input."""
        return level+self.series*((level-g)/self.shunt-bias)


ORIGINAL=Filter(1.,math.inf,100.,'TLV1704AIPWR')


def fitted():
    p=model().parts
    def part(tag):
        return p['LIMIT.'+tag]
    def val(tag):
        return number(part(tag).value)
    assert part('IS').net(1)=='BR_I' and part('IS').net(2)=='IMON'
    assert [part('IF').net(k) for k in (1,2)]==['IMON','GND']
    resistors=[key for key,pin,terminal in model().nets()['IMON']
               if key.ref.startswith('R') and key.net(3-int(pin))=='GND' and not key.dnp]
    assert len(resistors)<=1
    pull=math.inf
    if resistors:
        assert resistors[0].key=='LIMIT.FAIL' and resistors[0].net(2)=='GND'
        pull=.001*val('FAIL')
    for n,net in enumerate(('CURRENT_OK','CURRENT_OK','SAFE12','ILO','IMON','IMON','IHI'),1):
        assert part('AMPS').net(n)==net
    assert part('AMPS').net(12)=='GND'
    assert [val(k) for k in ('MID','LOW')]==[20500.,10000.]
    return Filter(val('IS')*.001,pull,val('IF')*1.e12,part('AMPS').mpn,val('UP')/1000.)


def hcs_min(vcc):
    """Screen only. Linear interpolation of the 2 V and 4.5 V data."""
    assert 2000.<=vcc<=4500.
    return 550.+(1210.-550.)*(vcc-2000.)/2500.


def before():
    for label,choice in [('original',ORIGINAL),('board',fitted())]:
        supply=3288. if label=='original' else 1000.*stages['3V3'].volts
        t=choice.open_us(supply*.5,supply*10/(30.5+choice.top))
        print(label,choice,'zero-leakage disconnect µs',t,
              f'flat {supply/1000:g} V low margin mV',hcs_min(supply)-choice.low)


if __name__=='__main__':
    before()
