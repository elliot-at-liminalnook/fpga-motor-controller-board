"""Translate candidate encoder checks into timing and position uncertainty."""
import argparse
import math
import re
from . import ranges
from .baseline import rounded,tab,save
from .held import EVIDENCE,HERE,digest,data_hash,canonical,need

FRAME=50.e-6
UNITS=65536./math.tau
POLES=7


def residual(bits,velocity,jitter_us,skew_us,radians,accel=600.):
    params=ranges.Rig('H').params()
    n=POLES*params['gear']*UNITS
    need(bits in (16,18) and min(velocity,jitter_us,skew_us,radians,accel)>=0,'Invalid uncertainty')
    # A mechanical quantizer precedes the integer electrical phase.
    # At sixteen bits the conversion is an exact multiply by seven.
    quant=POLES*32768./(1<<bits)+(.5 if bits>16 else 0.)
    movement=velocity*n*FRAME
    change=accel*n*FRAME*FRAME
    single=quant+velocity*n*jitter_us*1.e-6
    upper_slope=movement+2.*single
    upper_curve=change+4.*single
    # The primary residual angle may vary each frame within the bound
    # used above. Calibration error below is between the sensors and is
    # treated as static. No bound on varying phase distortion is assumed.
    reference=112./2.+radians*POLES*UNITS+velocity*n*skew_us*1.e-6+single
    return rounded(dict(bits=bits,rad_s=velocity,rad_s2=accel,primary_jitter_us=jitter_us,
         skew_us=skew_us,bias_mrad=radians*1.e3,phase_quant=quant,speed_counts=movement,
         accel_counts=change,rate_bound=upper_slope,change_bound=upper_curve,
         disagreement_bound=reference,rate_margin=1536.-upper_slope,change_margin=64.-upper_curve,
         mismatch_margin=256.-reference,
         inside=int(upper_slope<=1536 and upper_curve<=64 and reference<=256)))


def detail(bits):
    # One pitch error at one endpoint of a four-frame displacement.
    p=ranges.Rig('H').params()
    pitch=math.tau/(1<<bits)
    speed=pitch/(4.*FRAME)
    v=speed*p['Kt']/1.5
    r=sum(p[k] for k in ('R','wire','shunt','Ron'))
    l=p['L_uH']*1.e-6
    amp=-math.expm1(-FRAME*r/l)*v/r
    need(0.<amp<=v*FRAME/l,'First-order response')
    # Independent recurrence with 1024 steps checks the exact RL solution.
    x=0.
    for _ in range(1024):x+=(v-r*x)*FRAME/1024./l
    need(abs(x/amp-1.)<.0001,'One-period impulse comparison')
    return rounded(dict(bits=bits,motor_pitch_urad=1.e6*pitch,electrical_counts=65536.*POLES/(1<<bits),
        estimated_motor_rad_s=speed,correction_mV=1000.*v,one_period_mA=amp*1.e3,
        euler_mA=x*1.e3,upper_mA=1.e3*v*FRAME/l))


def compare():
    for b in (16,18):
        for w in (0.,.4,3.,6.,12.,24.,50.):
            for jitter in (0.,.3,.5,1.,2.,5.):
                for skew,bias in ((0.,0.),(1.,.0015),(1.,math.radians(.1)),(5.,.003),(25.,.0015),(50.,0.)):
                    yield residual(b,w,jitter,skew,bias)


def verify(record=False):
    path=HERE/'m4/angle_guard.h'
    head=path.read_text()
    limits={name:int(x) for name,x in re.findall(r'(ANGLE_[A-Z]+)=(\d+)',head)}
    need([limits['ANGLE_'+k] for k in ('SPEED','CHANGE','DISAGREE')]==[1536,64,256],'Stale guard levels')
    table=list(compare())
    impulses=[detail(bits) for bits in (12,14,16,18)]
    need(len(table)==504,'Incomplete encoder bounds')
    meta=dict(guard=digest(path),script=digest(HERE/'angle_limits.py'),model=digest(HERE/'ranges.py'),
       parameters=ranges.Rig('H').params(),frame_s=FRAME,impulse=data_hash(tab(impulses).encode()),
       limits=data_hash(tab(table).encode()))
    save(EVIDENCE/'angle-bounds.csv',tab(table),record)
    save(EVIDENCE/'angle-pitch.csv',tab(impulses),record)
    save(EVIDENCE/'angle-bounds.json',canonical(meta),record)
    print(tab(impulses))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
