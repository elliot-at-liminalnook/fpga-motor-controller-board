"""Compare winding and reduction options at the SAME joint. Evidence is simulated."""
import argparse
import math
from dataclasses import dataclass,replace
from .held import HERE,EVIDENCE,need,canonical,digest
from .baseline import save,tab,rounded
from .commercial import PROF,PROFILES

# All provisional comparisons use peak amplitudes, SI units, 7 pole pairs.
# VDC is measured at drive input. No pack or wiring loss until explicitly added.
PACKS={s:(s*2.9,s*3.7,s*4.2) for s in (6,8,10,12)}
U=.90
SERIES=.0072
TARGETS={'P':.005,'arm':.025,'H':.05}
CORNERS={
    # R, flux K, L multipliers. These are stress trials, not material data.
    'nominal':(1.,1.,1.),
    'hot':(1.30,.90,1.),
    'high_flux':(1.00,1.10,1.15),
    'saturated':(1.30,.90,.55),
    'high_drop':(1.30,1.10,1.15),
}
WIND=(.75,1.,1.25,1.5,1.75,2.,2.5,3.)
GEARS=(.75,1.,1.25,1.5,2.)


@dataclass(frozen=True)
class Axis:
    job:str
    turns:float=1.
    reduction:float=1.
    corner:str='nominal'
    series:float=SERIES
    poles:int=7
    util:float=U
    extra_L:float=0.
    extra_R:float=0.
    mechanical_eff:float|None=None
    rotor_J:float=0.

    def __post_init__(self):
        p=PROF[self.job]
        r,k,l=CORNERS[self.corner]
        eta=p['eff'] if self.mechanical_eff is None else self.mechanical_eff
        need(0.<self.util<=1 and self.poles>=1 and self.turns>0 and self.reduction>0
             and self.series>=0 and self.extra_R>=0 and self.extra_L>=0
             and self.rotor_J>=0 and 0.<eta<=1,'Unphysical trial')
        g=self.reduction*p['gear']
        base=p['gear']
        # Hold the motor's reflected inertia at its original trial value when
        # comparing its winding alone. Additional gearing changes the reflection.
        for name,x in dict(
            base=p,R=p['R']*self.turns**2*r, K=p['kt']*self.turns*k,
            L=p['L']*self.turns**2*l+self.extra_L, G=g,
            inertia=p['inertia']+(g*g-base*base)*self.rotor_J,eta=eta,
            torque_per_A=p['kt']*self.turns*k*g*eta).items():
            object.__setattr__(self,name,x)
        need(self.inertia>0 and self.rotor_J*base**2<=p['inertia'],'Rotor exceeds reference inertia')

    @property
    def Rs(self):
        return self.R+self.series+self.extra_R

    def voltage(self,i,w,di=0.):
        """Machine and path. w is joint rad/s. di is the q current rate A/s."""
        wm=w*self.G
        vd=-wm*self.poles*self.L*i
        vq=self.Rs*i+2/3*self.K*wm+self.L*di
        return vd,vq

    def vbus(self,i,w,di=0.):
        return math.sqrt(3)/self.util*math.hypot(*self.voltage(i,w,di))

    def limit_speed(self,i,vbus):
        """Forward steady speed at positive motoring current, no flux weakening."""
        need(i>=0 and vbus>0,'Positive motoring')
        a,b=self.voltage(i,0.)
        c,d=self.voltage(i,1.)
        A=(c-a)**2+(d-b)**2
        B=2*((c-a)*a+(d-b)*b)
        C=a*a+b*b-(self.util*vbus)**2/3
        return 0. if C>=0 else -2*C/(B+math.sqrt(B*B-4*A*C))

    def line_back_emf(self,w):
        """Open-circuit line-line peak under a sinusoidal flux assumption."""
        return 2./math.sqrt(3)*self.K*abs(w)*self.G

    def amps(self,tau):
        """Positive motoring (output torque). Regeneration needs reverse gearbox loss."""
        return tau/self.torque_per_A

    def original(self,key):
        b=self.base
        return b['kt']*b['gear']*b['eff']*b[key]

    def accel_current(self,gravity=0.):
        # Rotor inertia is ahead of the gearbox. Only the external load and
        # its gravity cross the reduction. Apply its efficiency once.
        load=self.inertia-self.G**2*self.rotor_J
        return self.amps(gravity+self.base['accel']*load)+self.rotor_J*self.G*self.base['accel']/self.K

    def rise(self,vbus,i,w,n=128):
        """Lower bound on 0->i with saturated q voltage, fixed speed and d=0.

        Integrate L di / (sqrt(v^2 - vd^2) - vq). No PWM, gating or sample lag.
        """
        need(vbus>0 and i>=0 and w>=0 and n>0,'Motoring rise')
        if self.vbus(i,w)>=vbus:
            return math.inf
        v2=(self.util*vbus)**2/3
        h=i/n
        total=0.
        for j in range(n):
            vd,vq=self.voltage((j+.5)*h,w)
            total+=self.L*h/(math.sqrt(v2-vd*vd)-vq)
        return total

    def target(self,key):
        return self.amps(self.original(key))

    def power(self,i,w):
        # Balance before gear losses for fixed q current.
        return dict(shaft=self.K*i*w*self.G,winding=1.5*i*i*self.R,
                    path=1.5*i*i*self.series,extra=1.5*i*i*self.extra_R)


def original_rows():
    rows=[]
    for job in TARGETS:
        p=PROF[job]
        for condition in CORNERS:
            a=Axis(job,corner=condition)
            for point in ('continuous','peak'):
                w=p['speed']
                i=a.target(point)
                pw=a.power(i,w)
                rows.append(rounded(dict(job=job,corner=condition,point=point,
                    joint_rad_s=w,trial_torque_Nm=a.original(point),
                    accel_only_Nm=p['inertia']*p['accel'],
                    accel_only_A=a.accel_current(),
                    actual_A_for_same_torque=i,trial_A=p[point],
                    torque_at_trial_A_Nm=a.torque_per_A*p[point],
                    min_DC_V=a.vbus(i,w),open_line_peak_V=a.line_back_emf(w),
                    current_margin_A=p[point]-i,**{key+'_W':x for key,x in pw.items()},
                    inverter_output_plus_path_W=sum(pw.values()),
                    electrical_Hz=w*a.G*a.poles/math.tau)))
    return rows


def screen(job,turns,gear,pack,rotor_fraction=0.):
    """Minimum across corners for the requested joint, never a device qualification."""
    p=PROF[job]
    wh=p['speed']
    low,nom,top=PACKS[pack]
    options={k:Axis(job,turns,gear,k,rotor_J=rotor_fraction*p['inertia']/p['gear']**2)
             for k in CORNERS}
    a=options['nominal']
    vmin={k:d.vbus(d.target('peak'),wh) for k,d in options.items()}
    lowest={k:d.limit_speed(d.target('peak'),low) for k,d in options.items()}
    vl=max(vmin,key=vmin.get)
    worst=options[vl]
    rise=worst.rise(low,worst.target('peak'),wh,256)
    # Scalar winding equivalence cannot establish closed-loop bandwidth.
    # Record a separate dynamic requirement: voltage to track the whole
    # 1 kHz sinusoidal q current amplitude at the zero-current crossing.
    step=TARGETS[job]*Axis(job).torque_per_A
    small_bus=max(d.vbus(0.,wh,math.tau*1000*d.amps(step)) for d in options.values())
    # Worst winding loss, worst demanded voltage and worst current can differ.
    hi=max(d.target('peak') for d in options.values())
    max_accel=max(d.accel_current() for d in options.values())
    small=TARGETS[job]*Axis(job).torque_per_A/a.torque_per_A
    cont,pk=a.target('continuous'),a.target('peak')
    pw=a.power(pk,wh)
    trial=(min(lowest.values())>=wh and hi<=p['peak']+1e-10
           and max_accel<=p['peak']+1e-10)
    return rounded(dict(job=job,turns_x=turns,gear_ratio=a.G,rotor_fraction=rotor_fraction,
        pack_cells=pack,low_V=low,mid_V=nom,top_V=top,
        joint_peak_Nm=a.original('peak'),joint_rad_s=wh,
        nominal_cont_A=cont,nominal_peak_A=pk,small_step_mA=small*1000,
        worst_cont_A=max(d.target('continuous') for d in options.values()),
        worst_peak_A=hi,worst_accel_only_A=max_accel,
        rotor_rpm=wh*a.G*60/math.tau,motor_electrical_Hz=wh*a.G*a.poles/math.tau,
        inertia_multiplier=a.inertia/p['inertia'],
        small_zero_cross_min_V=small_bus,open_line_peak_V=a.line_back_emf(wh),
        peak_winding_W=pw['winding'],peak_path_W=pw['path'],
        nominal_min_dc_V=vmin['nominal'],binding_V=vl,worst_min_dc_V=vmin[vl],
        slowest_full_torque_rad_s=min(lowest.values()),margin_V=low-vmin[vl],
        rise_in_V_corner_us=rise*1e6 if math.isfinite(rise) else '',
        ideal_bus_and_current='candidate' if trial else 'outside'))


def variations():
    for job in TARGETS:
        for turns in WIND:
            for gear in GEARS:
                for fraction in (0.,.10,.35):
                    for pack in PACKS:
                        yield screen(job,turns,gear,pack,fraction)


def hand_checks():
    a=Axis('H')
    need(abs(a.original('continuous')-17.28)<1e-10 and
         abs(a.accel_current()-20/.576)<1e-10,'Output torque')
    need(abs(a.line_back_emf(12.)-5.12*math.sqrt(3))<1e-10,
         '3 phase peak peak-angle balance')
    d,q=a.voltage(60.,12.)
    need(abs(d+.64512)<1e-9 and abs(q-7.892)<1e-9,'Voltage')
    need(abs(a.vbus(60.,12.)-15.24)<.002,'Baseline')
    b=replace(a,turns=1.5)
    need(abs(b.power(40,12.)['winding']-210.6)<1e-10 and
         abs(b.power(40,12.)['path']-17.28)<1e-10,'Winding scaling')
    # Independent locked RL rise t = -L/R log(1-RI/V)
    exact=-a.L/a.Rs*math.log1p(-a.Rs*60*math.sqrt(3)/(24*a.util))
    need(abs(a.rise(24.,60.,0.)-exact)<1.e-9,'RL rise')
    for k in CORNERS:
        for job in TARGETS:
            m=Axis(job,corner=k)
            for i in (0.,m.target('continuous'),m.target('peak')):
                v=m.vbus(i,m.base['speed'])
                need(abs(m.limit_speed(i,v)-m.base['speed'])<1e-8,'Speed inversion')
                need(abs(sum(m.power(i,m.base['speed']).values())-
                    1.5*i*m.voltage(i,m.base['speed'])[1])<1e-9,'Power balance')


def verify(record=False):
    hand_checks()
    motors=original_rows()
    variants=list(variations())
    save(EVIDENCE/'joint.csv',tab(motors),record)
    save(EVIDENCE/'drivetrain.csv',tab(variants),record)
    info=dict(corners=CORNERS,sets=len(variants),
              scope='Steady joint comparison, ideal windings and gearing. No switch or mechanical rating.',
              inputs={p.name:digest(p) for p in [HERE/'actuator.py',PROFILES]})
    save(EVIDENCE/'joint.json',canonical(info),record)
    print(len(motors),'joint targets and',len(variants),'winding, gear and supply trials')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
