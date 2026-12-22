"""A replaceable two-wheel installation. All component and fixture assumptions use SI."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Body:
    # Shared pitch body plus two wheels. J and m are per wheel.
    M:float=8.
    h:float=.28
    I:float=.28
    m:float=2.2
    r:float=.0855
    J:float=.008
    point:float=.42
    rolling:float=.011
    friction:float=.018
    viscous:float=.002
    grip:float=.65


@dataclass(frozen=True)
class Balance:
    # Chassis-level target. No motor controller depends on this module.
    name:str='balance'
    current_A:float=4.5
    N_m_A:float=.951
    R_ohm:float=.805
    L_H:float=.0017
    counts:int=3200
    distance_m:float=.50
    height_m:float=.06
    body:Body=Body()


WHEEL=Balance()
