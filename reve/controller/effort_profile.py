"""Host-side conversion of signed ideal joint efforts to compatible requests.

No torque sensor is implied. Support, speed, deadlines, supply, temperature
and externally authorized limits remain separate. This module cannot arm.
"""
from dataclasses import dataclass
import math
from .grants import room_mA


@dataclass(frozen=True)
class Joint:
    ratio:float
    estimate:float  # motor N m per A, identified in the stated current convention
    mode:int
    grant_mA:int

    def request(self,ideal):
        if not all(type(x) in (int,float)and math.isfinite(x)
                   for x in (self.ratio,self.estimate,ideal)):
            raise ValueError('Check that the reduction, motor scale and requested effort are numbers.')
        if not (.01<=self.ratio<=10000. and .00001<=self.estimate<=100.):
            raise ValueError('Check motor turns per output turn and motor torque per ampere.')
        ceiling=room_mA(self.grant_mA,self.mode)
        # Check before rounding, including a command just past full scale.
        demand=ideal*1000./(self.ratio*self.estimate)
        if not math.isfinite(demand)or abs(demand)>ceiling:
            raise ValueError('This effort requires more current than this profile permits.')
        return round(demand)
