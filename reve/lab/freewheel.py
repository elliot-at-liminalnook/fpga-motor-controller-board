"""Independent cable current path once local storage is separated."""
from dataclasses import dataclass
from math import isfinite,log1p,copysign


@dataclass(frozen=True)
class Limit:
    """Positive overvoltage and negative rectifier hypotheses at the cable end."""
    positive:float=58.8
    slope:float=.101
    negative:float=1.
    rise:float=.005

    @staticmethod
    def suppressor(temperature=25.,short=True):
        # ST SM30T56AY Table 2, upper estimate at 8/20 or 10/1000 us,
        # reverse avalanche only. A different path handles forward current.
        if not -55.<=temperature<=175.:raise ValueError('temperature')
        k=1.+.00103*(temperature-25.)
        return Limit(58.8*k,(.101 if short else .468)*k)


def tail(I,V,R,L,part=Limit()):
    """Lead current towards the drive is positive. Line remains driven to V.

    After drive isolation the lead freewheels into a ground-referred clamp.
    No device or timing claim. Results are for a constant source, ideal
    instantaneous commutation and no lead or package inductance at the clamp.
    """
    if not (0<=V<part.positive and R>=0. and L>0. and part.negative>0. and
             part.rise>=0. and part.slope>=0. and all(isfinite(x)for x in
             (I,V,R,L,part.positive,part.negative,part.rise,part.slope))):
        raise ValueError('the supply must be below the clamp knee')
    pos=I>=0.
    sign=copysign(1.,I)
    stop=part.positive if pos else part.negative
    r=part.slope if pos else part.rise
    a=stop-sign*V
    b=R+r
    y=abs(I)
    # Integrate y^n/(a+b*y) from zero to the opening magnitude. Use a
    # convergent series when recursive moment subtraction loses precision.
    x=b*y/a
    if x<.01:
        def integrate(n):
            return L*y**(n+1)/a*sum((-x)**i/(n+i+1) for i in range(12))
        time,charge,square=map(integrate,range(3))
    else:
        time=L*log1p(x)/b
        charge=(L*y-a*time)/b
        square=(.5*L*y*y-a*charge)/b
    storage=.5*L*y*y
    wire=R*square
    loss=stop*charge+r*square
    src=sign*V*charge
    if min(time,charge,square)<0. or abs(storage+src-loss-wire)>1.e-10*(1.+storage):
        raise ValueError('cable energy')
    return dict(duration=time,Q=sign*charge,I2t=square,initial=storage,wire=wire,sink=loss,
                source=src,before=sign*(stop+r*y) if y else V,
                slope=-(sign*(stop+b*y)-V)/L if y else 0.)
