"""Offline sensitivity of the two-axis holding reserve to damping and switching heat."""
from dataclasses import dataclass
from itertools import product
import csv,sys
from cases import check
from thermal_policy import Model,profile
from snubber_heat import phase_curve

@dataclass(frozen=True)
class Switched(Model):
    plate_idle_W:float=0
    channel_idle_W:float=0

    def __post_init__(self):
        super().__post_init__()
        from control import valid_sample
        if not (valid_sample(self.plate_idle_W) and valid_sample(self.channel_idle_W)
                and 0<=self.channel_idle_W<=self.plate_idle_W):
            raise ValueError('invalid idle switching envelope')

    def target(self,current):
        plate,a,b=super().target(current)
        return (plate+6*self.plate_idle_W*self.cooling,
                a+3*self.channel_idle_W,b+3*self.channel_idle_W)

def model(gate,cooling):
    # At and below 5 A, charge the full 5 A observation on all three phases.
    # Above 5 A the piecewise-linear interpolation lies below a line
    # anchored at 0 A with that intercept and covering every observed point.
    def bound(y):
        points=list(zip((5,15,30,60),map(float,y[1:]),strict=True))
        base=points[0][1]
        slope=max((w-base)/i for i,w in points)
        check(slope>=0 and all(base+i*slope>=w-1e-12 for i,w in points),'switching envelope')
        return base,slope
    local,total=map(bound,phase_curve(gate))
    # Sum of three absolute phase currents <= 2 * amplitude.
    return Switched(cooling,1.4,2,.1,switching_W_A=2*total[1],local_switch_W_A=local[1],
                    plate_idle_W=total[0],channel_idle_W=local[0])

def run():
    keys=('gate sink peer policy status peak_C first_s exit_s full_s mean_A min_A below30_s winding_J '
          'step_C step_A').split()
    w=csv.DictWriter(sys.stdout,keys,lineterminator='\n')
    w.writeheader()
    for gate,cooling,peer,policy in product(('10','15'),(1,2),('shared','holding'),('open_loop','reserve')):
        m=model(gate,cooling)
        row=dict(zip(keys[:4],(gate,cooling,peer,policy),strict=True))
        a,b=(profile(m,45,peer,policy,h) for h in (.005,.0025))
        check(a['status']==b['status'],'refinement status')
        row.update(b)
        row['step_C']=abs(a['peak_C']-b['peak_C'])
        if 'mean_A' in a:row['step_A']=abs(a['mean_A']-b['mean_A'])
        check(row['step_C']<.01 and row.get('step_A',0)<.05,'reserve refinement')
        w.writerow(row)

if __name__=='__main__':run()
