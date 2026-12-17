"""Dimensionally consistent motor-to-contact mappings for simulation."""
from __future__ import annotations
from dataclasses import dataclass, replace
from math import pi, sqrt
from revc.force.affordable import motors, prototype
from revc.force.affordable.team.final import drives as library
from .study import require

# Published 6 V HPCB catalogue entries, each with 150 mA unloaded current.
# Part, actual reduction, no-load rpm, torque (kgf cm), speed and current at
# the manufacturer's maximum efficiency point. See docs/rev-d/DRIVES.md.
GEARS = {
    10:(3071,9.96,3300,.042,2300,.51),
    30:(3072,29.86,1100,.10,840,.43),
    50:(3073,51.45,650,.16,490,.42),
    75:(3074,75.81,430,.25,330,.43),
    100:(3075,100.37,330,.33,260,.44),
    298:(3079,297.92,110,.74,85,.42),
}
RPM=2*pi/60


@dataclass(frozen=True)
class Path:
    gear: int
    drum_mm: float
    sector_mm: float=35.
    lever_mm: float=35.
    second: float=1.
    line_efficiency: float=.97
    name: str=''

    @property
    def radius(self):
        # Tangent tendon path over a circular sector. A straight rack uses
        # equal lever and sector. Direct output has the bare lever radius.
        return .001*self.drum_mm*self.lever_mm/self.sector_mm

    def model(self):
        require(self.radius>0 and self.second>=1 and 0<self.line_efficiency<=1,'geometry')
        _,n,rpm,t,run,current=GEARS[self.gear]
        kt=(6.-4.*.15)/(rpm*RPM*n)
        # Frozen friction split for full-speed motion. Deduct speed-dependent
        # unloaded current before estimating the remaining load multiplier.
        i0=.15*(.52*.79+(1.-.52*.79)*run/rpm)
        eff=t*.0980665/((current-i0)*kt*n)
        require(.15<eff<1.,'check running point')
        return motors.Drive(self.name,6.,4.,.00025,kt,5.e-9,n*self.second,
              eff*self.line_efficiency,self.radius,rpm*RPM/self.second,.15,.375,.75,
              2*pi/(16384*n*self.second),9.5+8*(self.second>1.))


# Alternatives are evaluated on common contact travel. The explicit 35 mm
# sector with a 35 mm lever is a 1:1 cable take-up, not a gear multiplier.
PATHS={
    'direct35': Path(100,35.,line_efficiency=1.),
    'sector35': Path(10,35.,second=10.,line_efficiency=.95),
    'compound': Path(10,7.82,second=10.,line_efficiency=.95*.97),
    'compact': Path(30,2.35),
    'drum50': Path(50,4.),
    'drum75': Path(75,5.9),
    'drum100': Path(100,7.82),
    'drum100s': Path(100,6.2),
    'rack': Path(100,7.82,line_efficiency=.92),
    'long': Path(298,21.),
    'remote': Path(100,3.91,17.5,line_efficiency=.91),
}


def motor(key):
    if key in PATHS:
        return replace(PATHS[key],name=key).model()
    return library.catalogue()[{'C':'n20_10x10','directAC':'gm28',
                                'budget':'micro','wormlike':'pololu1000'}[key]][0]


def overview(key):
    d=motor(key)
    # Steady motion screen. The C simulation also includes static friction,
    # electrical quantization, compliance, the guide and drive heating.
    return dict(motor=key,travel_um_rad=d.mpr*1.e6,ideal_N_A=d.kt/d.mpr,
       moving_loss_A=d.loss,load_eff=d.efficiency,reflected_kg=d.inertia,
       moving_N=d.npa*(d.transient-d.loss),ideal_peak_N=d.transient*d.kt/d.mpr,
       at45_A=d.loss+4.5/d.npa,free_mm_s=1000*d.radius*d.free,
       motor_travel_rad_for8=.008/d.mpr,angle_step_um=d.radius*d.resolution*1e6)


def drive(case,key):
    d=motor(key)
    # Conservative provisional one degree gearbox lost motion on a single
    # stage. Remote and compound paths add a further cable seating error.
    slack=.000008 if d.pairs else pi/180*d.mpr*GEARS[PATHS[key].gear][1] if key in PATHS else .00013
    if key=='C':
        slack=.000013
    if key in ('remote','compound'):
        slack+=.000030
    if key=='wormlike': slack=.00044
    q=library.configure(case,d,slack)
    if key in ('budget','wormlike'):
        # Requires a retrofitted shaft sensor. No stock encoder inference.
        q=q.modify(rig=dict(resolution=2*pi/(4096*d.ratio)))
    return prototype.respond(q)
