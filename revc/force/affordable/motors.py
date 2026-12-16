"""Physical priors and screens. Simulated current limits are study bounds.

One radian at the output moves the contact through 'radius' metres.
Brushless currents are peak phase amplitudes. DC currents are armature
amperes. See docs/rev-c/force/affordable/DRIVES.md for sources and caveats.
"""
import argparse
from dataclasses import dataclass
from math import pi,sqrt
from . import EVIDENCE
from ..reference import rounded
from ...baseline import save,tab

KGCM=.0980665
RPM=2*pi/60


@dataclass(frozen=True)
class Drive:
    name:str
    bus:float
    R:float
    L:float
    kt:float
    J:float
    ratio:float
    efficiency:float
    radius:float
    free:float
    loss:float
    sustained:float
    transient:float
    resolution:float
    mass_g:float
    pairs:int=0

    @property
    def ke(self):
        return self.kt*(2./3. if self.pairs else 1.)

    @property
    def mpr(self):
        return self.radius/self.ratio

    @property
    def inertia(self):
        return self.J/self.mpr**2

    @property
    def npa(self):
        return self.kt*self.efficiency/self.mpr

    @property
    def limit(self):
        return self.bus/(sqrt(3.) if self.pairs else 1.)

    def shaft(self,current):
        return (current-self.loss)*self.npa*self.radius

    def voltage(self,current,speed):
        return self.R*current+self.ke*speed/self.mpr

    def dissipation(self,current):
        return self.R*current**2*(1.5 if self.pairs else 1.)

    def screen(self,f=4.5):
        i=self.loss+f/self.npa
        w=max(0.,(self.limit-i*self.R)*self.mpr/self.ke)
        return rounded(dict(name=self.name,volts=self.bus,phase_or_dc_ohm=self.R,
             phase_or_dc_mH=1000*self.L,kt_Nm_A=self.kt,ratio=self.ratio,
             eff=self.efficiency,mass_g=self.mass_g,rotor_J=self.J,
             mm_per_output_rad=self.radius*1000,referred_kg=self.inertia,
             um_per_count=self.radius*self.resolution*1e6,force_N_per_A=self.npa,
             loss_A=self.loss,working_A=self.sustained,peak_A=self.transient,
             working_N=self.shaft(self.sustained)/self.radius,
             peak_N=self.shaft(self.transient)/self.radius,
             working_heat_W=self.dissipation(self.sustained),
             full_speed_unloaded_mm_s=1000*self.free*self.radius,
             demand_N=f,current_A=i,copper_W=self.dissipation(i),
             available_mm_s=1000*w if i<=self.transient else 0.,
             static_heat_screen=int(i<=self.sustained)))


def dc(name,v,n,rpm,i0,R,eta,radius,limit,peak,counts_per_output,mass,J,L):
    f=rpm*RPM
    k=(v-i0*R)/(f*n)
    return Drive(name,v,R,L,k,J,n,eta,radius,f,i0,limit,peak,2*pi/counts_per_output,mass)


def pololu():
    # Pololu data, rev 6.2 page 61. Solve both fitted lines, not rounded
    # web-page extrapolations. Applied to motion in the drive direction.
    k=220./12.
    res=12./(.066+.036*k)
    gain=(12.-.066*res)/(220.*RPM)
    eta=.00980665/(.036*gain)
    return dc("hpcb",12.,150.58,220.,.066,res,eta,.005,.18,.35,12*150.58,11.,5.e-9,.00025)


def cheap():
    # The listed rated torque and current conflict. Stress an assumed
    # 0.5 A stall extrapolation instead. This is not a FIT0483 rating.
    return dc("micro",6.,100.,155.,.060,12.,.60,.0036,.125,.25,1400.,18.,5.e-9,.00016)


def large():
    return dc("dc25",6.,74.83,100.,.13,2.,.44,.011,.50,1.0,823.1,96.,35.e-9,.00028)


def drives():
    return {
      "micro":cheap(),
      "hpcb":pololu(),
      "dc25":large(),
      "gm28":Drive("gm28",10.,4.50,.00145,.043,3.0e-6,1.,.96,.0038,
                   1686.*RPM,.025,.60,.90,2*pi/16384.,51.,7),
      "gm35":Drive("gm35",12.,2.80,.00110,.064,6.e-6,1.,.96,.005,
                   1700.*RPM,.035,.75,1.2,2*pi/16384.,72.,11),
      "roller":Drive("roller",12.,4.,.0012,.04135,5.5e-6,1.,.96,.0034,
                   2200.*RPM,.025,.50,1.,2*pi/16384.,84.6,7),
      "gl30":Drive("gl30",12.,.765,.000165,.032909,2.42e-6,8.,1.,.035,
                   3000.*RPM/8.,0.,1.5,2.5,2*pi/(65536.*8.),41.,7)}


def energy():
    # A passive transmission cannot produce more shaft power than the
    # ideal motor's converted power. Positive R only decreases this bound.
    for motor,V,w0,I0,rpm,I,t in [
        ("micro",6.,155.,.06,90.,.17,.7),
        ("dc25",6.,100.,.13,80.,.50,1.),
        ("hpcb",12.,220.,.08,170.,.22,.42)]:
        mech=t*KGCM*rpm*RPM
        upper=V*I*rpm/w0
        R=V*(1-rpm/w0)/(I-I0*rpm/w0)
        yield rounded(dict(name=motor,mechanical_W=mech,electric_W=V*I,
            conversion_ceiling_W=upper,effective_R_ohm=R,
            exceeds_without_R=int(mech>upper),exceeds_with_R=int(mech>I*(V-I*R)),
            min_current_no_loss_A=mech/(V*rpm/w0),
            inferred_conversion_W=I*(V-I*R)))


def run(record=False):
    save(EVIDENCE/"motor_bounds.csv",tab(list(energy())),record)
    save(EVIDENCE/"drives.csv",tab([m.screen(f) for m in drives().values()
                              for f in (1.,4.5,6.,7.5)]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
