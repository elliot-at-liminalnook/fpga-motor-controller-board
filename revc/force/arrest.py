"""Independent check of the downward distance needed to catch a sliding block."""
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from .pinch import Finger,path,simulate
from .catch import REFLEX,score
from .pickup import Example
from .transfer import G,FS,DT,first
from .reference import rounded


def descent(relative,latency,before,after,g=G):
    """Optimistic downward excursion for a fixed hand with a friction step.

    Initial downward speed, constant fraction of object weight carried
    through latency, then a new constant fraction until motion reverses.
    """
    need(relative>=0. and 0.<=before<1. and after>=0. and g>0. and latency>=0.,
         "descent initial state")
    if after<=1.: return None
    speed=relative+g*(1.-before)*latency
    extra=speed/(g*(after-1.))
    return latency+extra,.5*(relative+speed)*latency+.5*speed*extra


def analytic():
    # Isolated, fully sliding at start of comparison. Check against
    # velocity and position independently. K is per pad.
    mass=.21
    height=.07
    v=-.065
    start=.002
    old=.67
    mu=.60
    gamma=.86
    duration=.08
    for after in (.94,1.25,1.90):
        for delay in (.001,.006,.012):
            for stiffness in (50000.,250000.):
                unit=Finger(dict(magnet=0.),dict(drive=0.),
                     dict(stiffness=stiffness,kinetic=gamma,drag=0.))
                normal=np.empty(round(duration*FS))
                # Use integer indices to avoid a one-frame rounding ambiguity.
                k=round(start*FS)
                j=k+round(delay*FS)
                normal[:j]=old*mass*G/(2.*mu*gamma)
                normal[j:]=after*mass*G/(2.*mu*gamma)
                route=path(duration,mu_a=mu,mu_b=mu,load_a=normal,load_b=normal)
                state=simulate(unit,unit,route,
                    dict(isolated=1.,mass=mass,height=height,velocity=v)).block
                z=state.height
                initial=-state.speed[k-1]
                target=descent(initial,delay,old,after)
                arrival=first(state.speed[k:]>=0.)
                need(max(abs(state.shear_a[k-1:j]*2./(mass*G)-old))<1.e-10,
                     "comparison starts before gross motion")
                need(max(abs(state.balance_J))<1.e-9,"vertical energy")
                need((target is None)==(arrival is None),"wrong arrest classification")
                found=first(abs(2.*state.shear_a[j:]/(mass*G)-after)<1.e-8)
                need(found is not None,"no sliding at full grip")
                # An upward pressure step needs elastic extension first.
                # Re-start the exact formula there to check solver error.
                idx=j+found
                ideal=None
                error=None
                if target is not None:
                    inside=descent(-state.speed[idx-1],0.,old,after)
                    end=k+arrival
                    exact=state.height[idx-1]-inside[1]
                    observed=z[end-1]
                    error=(observed-exact)*1.e6
                    need(abs(error)<.1,"constant sliding accuracy")
                    ideal=target[1]*1.e3
                    elapsed=(end+1-k)*DT
                    measured=(z[k-1]-observed)*1.e3
                else:
                    elapsed=measured=None
                yield rounded(dict(delay_ms=delay*1.e3,before=old,after=after,
                    stiffness=stiffness,initial_mm_s=initial*1.e3,rigid_mm=ideal,observed_mm=measured,
                    stop_ms=elapsed*1.e3 if elapsed else None,full_delay_us=found*DT*1.e6,
                    constant_error_um=error),8)


def example_grid():
    e=Example()
    for speed in (0.,.12,.22,.30):
        for slew in (185.,600.,1600.):
            law=REFLEX|dict(sprint=speed,catch_rise=slew)
            r=score(e,law,"slick")
            yield dict(rate=speed,slew=slew,**r)


def main(record=False):
    for name,data in (("catch_distance",analytic()),("catch_rates",example_grid())):
        values=list(data)
        save(EVIDENCE/(name+".csv"),tab(values),record)
        print(name,len(values))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
