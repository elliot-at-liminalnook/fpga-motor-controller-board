"""Fit the scale of an independently restrained, instrumented output.

The supplied load is effective weight in local air. Keep distinct readings
for a bare sensor, a fixed bar with nothing added and each signed location.
No gain returned here authorizes motion, extrapolation or any protection.
"""
from dataclasses import dataclass
import numpy as np
from .identify import require


# Zero means bar installed without the mass.
LEVELS=(0.,.5,1.,0.,-.5,-1.,0.,1.,.5,0.,-1.,-.5,0.)
WINDOW=720


@dataclass(frozen=True)
class Reference:
    weight_N:float
    span_mm:float
    force_uncertainty:float
    position_mm:float          # error of measured full separation incl attachments
    projection:float          # relative error, incl alignment and bending
    expected_bias:float
    change:float
    anchored:bool
    force_checked:bool


@dataclass(frozen=True)
class Readback:
    empty_before:np.ndarray
    mounted:np.ndarray
    empty_after:np.ndarray
    pose:tuple
    fresh:bool
    clear:bool


@dataclass(frozen=True)
class Linear:
    zero:float
    slope:float
    single:float
    reference:float
    displacement_mm:float
    observed_difference:float
    zero_change:float
    estimated_noise:float
    allowance:float
    issues:tuple

    def apply(self,value):
        return (value-self.zero)/self.slope


def fit(station:Reference,read:Readback):
    require(station.anchored is True and station.force_checked is True and
            read.fresh is True and read.clear is True,
            'Verify restraint, weight, sensor clock and stops before fitting the reference.')
    require(.1<=station.weight_N<=200. and 10.<=station.span_mm<=2000. and
            .01<=station.expected_bias<=50. and 0.<station.change<=.5*station.expected_bias,
            'Check reference units and the intended joint effort.')
    require(0.<station.force_uncertainty<=.1 and 0.<station.position_mm<=5.
            and 0.<station.projection<=.1,'Record a separate allowance for each fixture error.')
    a=np.asarray(read.mounted,float)
    z0,z1=(np.asarray(y,float) for y in (read.empty_before,read.empty_after))
    require(tuple(read.pose)==LEVELS and a.shape==(len(LEVELS),WINDOW)
            and z0.shape==z1.shape==(WINDOW,),'Missing reference position or incomplete load history.')
    all_values=np.vstack((z0,a,z1))
    require(np.isfinite(all_values).all() and abs(all_values).max()<1.e4,
            'Recheck sensor units and replace invalid readings.')
    spread=np.std(all_values,axis=1,ddof=1)
    require(min(spread)>0.,'Check for a stuck or quantized signal at every position.')
    # Reject grossly nonstationary holds. This does not prove independence.
    trend=abs(all_values[:,:WINDOW//2].mean(axis=1)-all_values[:,WINDOW//2:].mean(axis=1))
    require(np.all(trend<=spread*.5),'Let the fixture settle and check for drift during each hold.')
    mu=np.mean(a,axis=1)
    p=np.array(LEVELS)
    near=station.weight_N*station.span_mm*.0005
    def at(x):return float(np.mean(mu[p==x]))
    full=(at(1.)-at(-1.))/(2.*near)
    single=(at(1.)-at(0.))/near
    half=(at(.5)-at(-.5))/near
    require(.94<=full<=1.06 and .90<=half<=1.10,'Check polarity, reference size and sensor range.')
    offset=.5*(at(1.)+at(-1.))-at(0.)
    center=offset/full/station.weight_N*1000.
    drift=max(float(np.ptp(mu[p==0.])),abs(float(z0.mean()-z1.mean())))
    sigma=float(max(spread)/np.sqrt(WINDOW))
    difference=max(abs(full-half),max(np.ptp(mu[p==x]) for x in (-1.,1.))/near)
    # A model-based screen, not a certified budget. Distinct endpoints,
    # random settled readings and transfer of linear scale are assumptions.
    allowance=(station.force_uncertainty+station.position_mm/station.span_mm+station.projection
            +(drift+3.*sigma)/station.expected_bias+(difference+3.*sigma/near)/full)
    problems=[]
    if near<station.expected_bias+station.change:
        problems.append('The loaded example does not reach the requested reaction.')
    if abs(center)>5.:problems.append('Check the attachment center and load path.')
    if allowance>station.change/station.expected_bias*.5/np.sqrt(2.):
        problems.append('The error allowance consumes the entire proposed small-change budget.')
    return Linear(float((z0.mean()+z1.mean())/2),full,single,near,center,float(difference),
                  drift,sigma,float(allowance),tuple(problems))
