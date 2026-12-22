"""Proposal for a centered unipolar brushed PWM limit. No motion authority."""
from dataclasses import dataclass
from math import exp, log, sqrt, floor, isfinite


class Unsupported(ValueError):
    """The declared drive does not have a plausible duty limit."""


@dataclass(frozen=True)
class Boundary:
    voltage:float
    peak:float
    resistance:float
    inductance:float
    frequency:float
    back_emf:float
    extra_seconds:float=0.

    def ceiling(self):
        fields=(self.voltage,self.peak,self.resistance,self.inductance,self.frequency)
        if not all(isfinite(x) and x>0. for x in fields) or \
           not isfinite(self.back_emf) or not isfinite(self.extra_seconds) or \
           self.back_emf<0. or self.extra_seconds<0.:
            raise Unsupported('Check supply, winding, motion and timing bounds.')
        z=self.resistance/(self.inductance*self.frequency)
        if not 1.e-4<=z<=100.:
            raise Unsupported('Winding time constant outside numerical study.')
        margin=(self.resistance*self.peak-self.back_emf)/self.voltage
        if not margin>0.:
            raise Unsupported('Generated voltage may sustain excessive current even at zero duty.')
        if margin>=1.:return 1.
        b=margin*exp(-.5*z)
        y=.5*(b+sqrt(b*b+4.*(1.-margin)))
        width=-2.*log(y)/z-self.extra_seconds*self.frequency
        if not width>0.:
            raise Unsupported('No qualified nonzero pulse after timing allowance.')
        return min(1.,width)

    def ticks(self,count):
        if type(count)!=int or not 16<=count<=2**24:
            raise Unsupported('Verify digital pulse resolution.')
        top=floor(self.ceiling()*count)
        if top<1:raise Unsupported('Carrier resolution leaves no usable pulse.')
        return top
