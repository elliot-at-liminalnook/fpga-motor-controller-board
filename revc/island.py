"""An isolated drive can still charge its own DC rail with all switches disabled."""
from dataclasses import dataclass,replace,asdict
from math import sqrt,inf,isfinite
import argparse
from .actuator import PROF,PROFILES,PACKS,Axis
from .baseline import save,tab,rounded
from .held import HERE,EVIDENCE,need,digest,canonical

# Study thresholds only. Pack max, proposed shunt start, upper end of independent
# trip after measurement uncertainty, local bus budget before switching transients.
RAIL={8:(33.6,35.,38.,46.),10:(42.,44.,47.,55.),12:(50.4,52.,55.,63.)}
# Per winding L in microhenries, assumed absolute phase bound, extra lead
# inductance, comparison capacitance in effective uF, resistance in milliohms.
JOBS={'H':(72.,1.,470.,10.),'arm':(36.,1.,470.,10.),'P':(6.,1.,100.,30.)}


def final_voltage(start,emf,c,field):
    """No external feed, no current sink. All magnetic energy may reach C."""
    need(start>0. and c>0 and field>=0 and emf>=0,'Voltage envelope')
    return emf+sqrt((start-emf)**2+2.*field/c)


def envelope(trip,emf,C,I,J,delay,esr):
    """Conservative current/charge and energy screen, limited speed."""
    need(min(I,J,delay,esr)>=0 and C>0 and trip>0,'Limit inputs')
    du=I*delay/C
    start=trip+du
    # Require the minimum reachable voltage above the largest line emf
    # throughout the propagation time. Otherwise the coil-current bound
    # after shutdown is invalid. Voltage rise before turnoff still matters.
    if trip-du<=emf:
        return inf
    return final_voltage(start,emf,C,J)+2./sqrt(3.)*I*esr


def required(trip,emf,budget,I,J,delay,esr):
    """Infimum storage for this screening test, not a selected capacitor."""
    if emf>=trip or budget<=trip+2./sqrt(3.)*I*esr:
        return inf
    lo,hi=0.,1.
    if envelope(trip,emf,hi,I,J,delay,esr)>budget:
        return inf
    for _ in range(56):
        mid=.5*(lo+hi)
        if envelope(trip,emf,mid,I,J,delay,esr)>budget:
            lo=mid
        else:
            hi=mid
    return hi


@dataclass(frozen=True)
class Island:
    job:str='H'
    gear:int=12
    cells:int=8
    latency_us:float=5.
    ratio:float=1.
    K_scale:float=1.1
    L_scale:float=1.15
    turns:float=1.
    added_uH:float=0.
    override_A:float=0.
    override_uF:float=0.
    override_esr_mohm:float|None=None

    def __post_init__(self):
        need(self.job in JOBS and self.cells in RAIL and self.gear>0 and
             min(self.K_scale,self.L_scale,self.turns)>0 and
             min(self.latency_us,self.ratio,self.added_uH,self.override_A,self.override_uF)>=0 and
             (self.override_esr_mohm is None or self.override_esr_mohm>=0),'Trial inputs')
        amps,wire,cap,r=JOBS[self.job]
        full,shunt,trip,budget=RAIL[self.cells]
        a=Axis(self.job,turns=self.turns,reduction=self.gear/PROF[self.job]['gear'])
        L=a.L*self.L_scale+1.e-6*(wire+self.added_uH)
        i=self.override_A or amps
        w=a.base['speed']*self.ratio
        for name,x in dict(axis=a,full=full,shunt=shunt,trip=trip,budget=budget,w=w,
                L=L,K=a.K*self.K_scale,i=i,c=(self.override_uF or cap)*1.e-6,
                esr=.001*(r if self.override_esr_mohm is None else self.override_esr_mohm),
                emf=a.line_back_emf(w)*self.K_scale,J=L*i*i,dt=self.latency_us*1.e-6).items():
            object.__setattr__(self,name,x)

    def estimate(self):
        v=envelope(self.trip,self.emf,self.c,self.i,self.J,self.dt,self.esr)
        cap=required(self.trip,self.emf,self.budget,self.i,self.J,self.dt,self.esr)
        wait=(self.trip-self.full)*self.c/self.i
        di=self.i*self.dt/self.c
        return rounded(dict(**asdict(self),full_V=self.full,shared_V=self.shunt,trip_late_V=self.trip,
            limit_trial_V=self.budget,joint_rad_s=self.w,peak_line_V=self.emf,K=self.K,
            speed_at_pack_min_rad_s=PACKS[self.cells][0]*sqrt(3.)/(2*self.K*self.gear),
            speed_at_full_rad_s=self.full*sqrt(3.)/(2*self.K*self.gear),
            phase_L_uH=self.L*1.e6,phase_ceiling_A=self.i,field_mJ=self.J*1.e3,
            effective_uF=self.c*1.e6,esr_mohm=self.esr*1.e3,min_full_to_trip_us=wait*1.e6,
            latency_delta_V=di,terminal_bound_V=v if isfinite(v) else '',
            needed_effective_uF=cap*1.e6 if isfinite(cap) else '',
            screen='speed or shutdown unsupported' if not isfinite(v) else
                ('above budget' if v>self.budget else 'inside ideal screen')))


def cases():
    for job,gear in [('H',8),('H',12),('arm',8),('P',10)]:
        for cells in RAIL:
            for speed in (1.,2.,3.,4.):
                for delay in (0.,2.,5.,20.,50.,500.):
                    c=Island(job,gear,cells,delay,speed)
                    yield 'reference',c
                    yield 'half storage',replace(c,override_uF=.5e6*c.c)
                    yield 'double impedance',replace(c,override_esr_mohm=2000.*c.esr)
                    if job=='H':
                        yield 'added phase L',replace(c,added_uH=20.)
                        yield 'two turns per original',replace(c,turns=2.,override_A=c.i/2.)
                        if gear==12:
                            yield 'lower torque limit',replace(c,override_A=48.)


def verify(record=False):
    rows=[dict(trial=name,**x.estimate()) for name,x in cases()]
    save(EVIDENCE/'island.csv',tab(rows),record)
    note=dict(inputs={p.name:digest(p) for p in [HERE/'island.py',HERE/'actuator.py',PROFILES]},
              scope='Necessary context is a passive isolated three-wire bridge after bounded gate veto. '
                    'Sufficient voltage screen only. Local bus, no stray switching spikes.')
    save(EVIDENCE/'island.json',canonical(note),record)
    print(len(rows),'isolation conditions,',
          sum(r['screen']=='above budget' for r in rows),'above budget,',
          sum(not r['terminal_bound_V'] for r in rows),'outside applicable conditions')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
