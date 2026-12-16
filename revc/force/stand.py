"""Exercise the installed sensor model with independent reference loads.

The stand disconnects motor, controller and object. No true signal or
material state enters ForceFit. Calibration uses separate known loads.
The unmodeled reference fixture and calibration costs require review.
"""
from dataclasses import dataclass
from functools import lru_cache
import ctypes as ct

import numpy as np

from ..held import need
from . import GF
from .finger import ARRAY,FS,WORLD,LOOP,parameters,library
from .scales import CELLS

FEATURES=("a0","a1","a2","a3","b0","b1","b2","d0","d1","d2","d3","r0","r1","r2","r3")
COLUMNS=("raw","calibrated","sample","overload","memory","creep","curvature","thermal",*FEATURES)
FIT=["cal_"+k for k in FEATURES]


@lru_cache(maxsize=1)
def stand():
    simulator,_=library()
    fn=ct.CDLL(simulator.library_path).measure
    fn.restype=ct.c_int
    fn.argtypes=[ct.c_int,ARRAY,ct.c_int,ARRAY,ct.c_int,ct.c_int,ARRAY,ct.c_int,
                 ARRAY,ct.c_char_p,ct.c_uint]
    return fn


def measure(w,c,f,temperature=0.,disturbance=0.,thermometer=0.):
    """Read the indication available at the start of each control frame."""
    x=np.require(np.column_stack(np.broadcast_arrays(f,temperature,disturbance,thermometer)),
                 dtype=float,requirements=["A","C"])
    n=len(x)
    need(0<n<=2_000_000 and x.shape==(n,4),"measurement input shape")
    y=np.empty((n,len(COLUMNS)),float)
    reason=ct.create_string_buffer(256)
    code=stand()(len(WORLD),parameters(WORLD,w),len(LOOP),parameters(LOOP,c),
                n,x.shape[1],x,y.shape[1],y,reason,len(reason))
    need(code==0,reason.value.decode())
    return y.view([(k,"f8") for k in COLUMNS]).reshape(-1).view(np.recarray)


def features(y):
    return y.view(np.float64).reshape(-1,len(COLUMNS))[:,8:]


@dataclass(frozen=True)
class Spec:
    """Stated scales in SI, or explicit assumptions where unavailable.

    zero, curve, turn, repeat and time-dependent scale in N at the sensor
    range. temp0 and temp1 in N/K at zero and span respectively. Transfer
    is the fraction of contact load routed through the element.
    """
    name: str
    mechanical: float
    voltage: float
    tolerance: float
    zero: float
    curve: float
    turn: float
    repeat: float
    temp0: float
    temp1: float
    slow: float
    transfer: float=1.

    @property
    def span(self): return self.mechanical/self.transfer

    @property
    def nominal(self):
        return dict(range_N=self.span,signal_uV=self.voltage,noise_uV=.37,gain=1.,zero=0.,start_us=564.)

    def device(self,seed):
        """A smooth correlated scenario, not a fitted distribution or a guarantee.

        Use weighted fractions of the stated values, not a sum of maxima.
        Preserve one unit and its direction of error across calibration,
        verification and operation. Vary the fast part of load history
        independently of the span of the longer drift.
        """
        rng=np.random.default_rng(seed+334)
        def sign(): return rng.uniform(-1.,1.)
        def positive(): return rng.uniform()
        def uniform(a,b): return rng.uniform(a,b)
        r=self.transfer
        # Nominal bridge voltage and 0.37 μV RMS electronics. ADC
        # initial offset and span deviations stay within the listed limits.
        gain=(1.+self.tolerance*sign())*(1.+.0007*sign())
        zero=self.zero/r*sign()+self.span/self.voltage*2.*sign()
        # FRC4125 temperature coefficients and the two miniature cells'
        # short-cycle creep magnitudes are scenario inputs.
        ua=.13*positive()+.02
        temp_error=sign()*self.temp0/r
        thermal_adc=self.span/self.voltage*.010*sign()
        return self.nominal|dict(gain=gain,zero=zero,
           gauge_curve=self.curve/r*sign(),gauge_shape=.48*sign(),
           gauge_turn=self.turn/r*sign(),gauge_minor=uniform(.12,.66),
           gauge_radius=uniform(.023,.17),
           gauge_fast=self.slow/r*ua*sign(),
           gauge_slow=self.slow/r*uniform(.08,.65)*sign(),
           gauge_t1=.015*30.**positive(),gauge_t2=.65*17.**positive(),
           gauge_return=.45*5.**positive(),gauge_zT=temp_error+thermal_adc,
           gauge_zT2=.0045*abs(temp_error)*sign(),
           gauge_gT=self.temp1/self.mechanical*sign()+.5e-6*sign(),
           converter_curve=.15625*sign(),converter_wave=uniform(5.,27.),
           converter_phase=uniform(-np.pi,np.pi),seed=seed)


def beam(j,zero,creep,temperature=None,transfer=1.):
    cell=CELLS[j]
    return Spec(cell.name,cell.span*GF,5000.*cell.sens,cell.sens_minus/cell.sens,zero*GF,
        cell.nonlinearity*GF,cell.hysteresis*GF,cell.repeat*GF,
        (cell.temp_zero if temperature is None else temperature)*GF,
        (cell.temp_span if temperature is None else temperature)*GF,creep*GF,transfer)


BUDGET={
    "small":beam(1,11.7,1.6),
    "lever":beam(1,11.7,1.6,transfer=.50),
    "large":beam(2,75.,5.),
    "long":beam(3,150.,1.2,temperature=.09),
    # IFFSMLC is an example for tension only. Assume ±5% sensitivity
    # scatter and 600 ppm of full scale as a clock-dependent stress.
    "mini":Spec("IFFSMLC_20",20.,10000.,.05,.6,.004,.004,.004,.0018,.0018,.012),
    # A&D's 20 N version has a different output from the 10 N part.
    "tiny":Spec("LCS30N020",20.,2500.,.2,2.,.040,.040,.020,.010,.020,.012),
}


def check_range(spec,f):
    a=np.asarray(f)
    need(a.size and np.isfinite(a).all() and np.max(abs(a))<=spec.span,"outside calibration span")
