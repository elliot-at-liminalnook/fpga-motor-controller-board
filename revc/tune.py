"""Provisional PI selections for a known electrical operating point."""
from dataclasses import replace
import math
from .variants import unique,scratch,generate
from .held import need
from .frequency import EXTRA


def coefficients(volts,r_motor,L_uH=16.,strength=.31,extra=EXTRA):
    # Cancel the measured R-L pole using a backward-Euler PI.
    # Quantized duty scale follows the actual centered modulator.
    need(0<strength<1 and L_uH>0 and r_motor+extra>0 and volts>0,'Unusable operating point')
    R=r_motor+extra
    ratio=math.expm1(R*50./L_uH)
    units=volts*519./(900.*80.)
    kp=round((strength*R/ratio)*4096./units)
    ki=round(strength*R*32768./units)
    need(0<kp<=32767 and 0<ki<=32767,'Unrepresentable gains')
    return kp,ki


def fixture(spec):
    # Explicit simulation-only gain inputs. Constant within each test.
    files=list(generate(spec))
    declaration='input wire signed [15:0] trial_kp,trial_ki,'
    connection='.trial_kp(trial_kp),.trial_ki(trial_ki),'
    for i,p in enumerate(files):
        if p.name not in ('machine.sv','node.sv','pair.sv'):
            continue
        s=p.read_text()
        anchor='input wire clk' if p.name!='pair.sv' or spec.sample==900 else 'input wire tick, clk'
        s=unique(s,anchor,declaration+'\n    '+anchor)
        if p.name=='pair.sv':
            s=unique(s,".kp(HEAVY ? 16'd1285 : 16'd15229)",".kp(trial_kp)")
            s=unique(s,".ki(HEAVY ? 16'd1333 : 16'd2392)",".ki(trial_ki)")
        else:
            anchor=')) node(' if p.name=='machine.sv' else ')) controller('
            s=unique(s,anchor,anchor+connection)
        files[i]=scratch(p,s)
    return tuple(files)
