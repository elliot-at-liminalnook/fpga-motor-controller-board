"""Component-level metrology and recovery sensitivity. No hardware ratings set."""
from dataclasses import dataclass
import argparse
from itertools import product
from math import pi,sqrt
from pathlib import Path
import re
import subprocess as sp
import tempfile

import numpy as np

from .cohort import PLAN,PATH
from .sources import verify,CACHED
from .records import EVIDENCE, check, receipt, compare, csv_text

SHUNT={'P':.005,'H':.0005}
MAX_AMP={'P':5.,'H':60.}
SHUNT_PART={'P':'CSS4J-4026K-5L00F','H':'CSS4J-4026R-L500F'}
SHUNT_TCR={'P':75.,'H':100.} # ppm/K
SHUNT_LIMIT={'P':4.,'H':10.} # at 70 C terminal
FULL_ADC=3.3
FOLD=.66
INA_SPAN=2.3 # symmetric permitted swing around 2.5 at 5 V
SOURCE='readout'
# Source bytes required only for the extraction and --local.
SHEET=CACHED/'ina296.pdf'


@dataclass(frozen=True)
class Device:
    product:str
    shunt:float
    transfer:float         # volts per ampere
    span:float             # proposed positive accuracy range in amperes
    offset:float           # A before offset trim, max
    temp:float             # A/K
    gain:float             # absolute fractional bound at 25 C before shunt
    ppm:float              # additional gain drift
    density:float | None   # A per root Hz, typical
    code:float | None      # amperes per ideal ADC code
    bw:float               # typical Hz


def device(mech,kind):
    check(mech in SHUNT,mech)
    r=SHUNT[mech]
    if kind in ('fast','held','fine'):
        fine=kind=='fine'
        order=dict(fast='INA296A3IDDFR',held='INA241A3IDGKR',fine='INA296A5IDDFR')[kind]
        scale=r*(200 if fine else 50)
        return Device(order,r,scale,INA_SPAN/scale,(8 if fine else 10)*1.e-6/r,
                      1e-7/r,.00015 if fine else .0001,2. if fine else 1.,
                      (28 if fine else 39)*1e-9/r,FULL_ADC/(4096*FOLD*scale),1.1e6)
    if kind=='hall':
        small=mech=='P'
        scale=.150 if small else .025
        return Device('TMCS1133'+('B5' if small else 'A1')+'AQDVGR',0,scale,
                      (1.45 if small else 2.3)/scale,(.005 if small else .001)/scale,
                      (40 if small else 25)*1e-6/scale,.004,50.,130e-6,
                      FULL_ADC/(4096*(1 if small else FOLD)*scale),1.1e6)
    check(kind=='isolated','unknown option')
    # Recommended +/- 50 mV interval. +/- 64 mV is the clip threshold.
    return Device('AMC1306M05DWVR',r,r,.05/r,50.e-6/r,1e-6/r,.002,40.,None,None,800e3)


def metrology(mech,kind):
    d=device(mech,kind)
    target=PLAN['signed_phase_peak_A'][mech]
    span=d.span
    ip=MAX_AMP[mech]
    rotation=4/3 # worst balanced projection when each channel has a bounded bias
    shunt=bool(d.shunt)
    code=d.code
    ppm=d.ppm+(SHUNT_TCR[mech] if shunt else 0)
    return dict(job=mech,option=kind,order=d.product,shunt=SHUNT_PART[mech] if shunt else '',
        positive_A=span,requested_A=ip,in_range=ip<=span,
        transfer_mV_A=d.transfer*1000,offset_limit_mA=d.offset*1.e3,
        offset_drift_mA_K=d.temp*1.e3,max_delta_C_for_offset_alone=target['absolute_A']/(rotation*d.temp),
        raw_gain_pct=(d.gain+(.01 if shunt else 0))*100,
        drift_ppm_K=ppm,ADC_mA=code*1000 if code else '',
        allowed_code_per_phase=target['absolute_A']/rotation/code if code else '',
        mA_at_60C_after_25C_trim=rotation*d.temp*35*1.e3,
        White_mA_phase_100Hz=10*d.density*1000 if d.density else '',
        White_mA_phase_analog=sqrt(pi/2*d.bw)*d.density*1000 if d.density else '',
        shunt_or_conductor_W_at_request=(d.shunt or .0007)*ip*ip,
        shunt_W_at_terminal_70C=SHUNT_LIMIT[mech] if shunt else '')


def capture(path):
    """TI Fig. 6-33. Return derived scalar checks only, no redistributed graph."""
    # Match paths by chart transform and the unique long lines, then verify
    # axes & steps in chart units. Rendering changes must trigger inspection.
    with tempfile.TemporaryDirectory() as temp:
        out=Path(temp)/'plot.svg'
        sp.run(['pdftocairo','-f','13','-l','13','-svg',path,out],check=True)
        group=[line for line in out.read_text().splitlines() if '<path' in line
               and '76.458, 472.326' in line]
    lines=[l for l in group if len(l)>2000]
    check(len(lines)==2 and '100%, 0%, 0%' in lines[1],'Fig.6-33 changed')
    def points(line):
        return np.array([[float(v) for v in u] for u in
                         re.findall(r'[ML] ([.0-9]+) ([.0-9]+)',line)])
    grids=[points(l) for l in group if len(l)<300]
    vertical=np.array([x[0,0] for x in grids if abs(np.ptp(x[:,1]))>4000])
    horizontal=np.array([x[0,1] for x in grids if abs(np.ptp(x[:,0]))>5000])
    check(len(vertical)==10 and len(horizontal)==13 and
        np.allclose(np.diff(vertical),530,atol=1) and
        np.allclose(np.diff(horizontal),293.3,atol=1),'division spacing')
    x=np.arange(520,6100,.25)
    def chart(line):
        xy=points(line)
        check(np.min(np.diff(xy[:,0]))>-.001,'not a function')
        return np.interp(x, np.maximum.accumulate(xy[:,0]),xy[:,1])
    black,red=map(chart,lines)
    steps=x[np.flatnonzero(np.diff(black>2400))]
    check(len(steps)==2 and abs(np.diff(steps)[0]/265-10)<.02,'expected 10 us pulse')
    t=(x-steps[0])/265
    y=red*.2/293.3
    def mean(a,b):
        return float(y[(t>=a)&(t<b)].mean())
    base=mean(-1,-.4)
    high=mean(3,8)
    down=mean(14,18)
    def edge(time,lo,hi):
        sel=(t>=time-.1)&(t<time+1.5)
        z=y[sel]-np.where(t[sel]<time,lo,hi)
        return dict(peak_V_relative_low=float(y[sel].min()-base),
                    peak_time_us=float(t[sel][np.argmin(y[sel])]-time),
                    deviation_Vus=float(np.trapezoid(z,t[sel])))
    return dict(high_minus_low_V=high-base,after_minus_low_V=down-base,
                rising=edge(0,base,high),falling=edge(10,high,down),
                pulse_step_V=float((np.median(black[(t>2)&(t<8)])-
                                     np.median(black[t<-.3]))*10/293.3))


def stress(graph):
    # A sustained output step proportional to commanded duty is
    # indistinguishable from the projected phase voltage times k.
    rows=[]
    for job,model,speed,K in [('H','M83',96,.083),('H','M83',192,.083),
                              ('H','H',96,.08),('P','P',20,.02)]:
        scale=device(job,'fast').transfer
        back=speed*K/1.5
        for proportion in (0.,.1,.5,1.):
            gain=proportion*graph['high_minus_low_V']/graph['pulse_step_V']/scale
            rows.append(dict(motor=model,shaft_rad_s=speed,relative_level=proportion,
                             assumption_A_V=gain,bias_mA=1000*gain*back,
                             target_mA=1000*PLAN['signed_phase_peak_A'][job]['absolute_A']))
    return rows


def run(record=False):
    info=verify(SOURCE)
    check(info['sources']['ina296']['sha256']==sp.check_output(['sha256sum',SHEET],
          text=True).split()[0],'changed chart source')
    graph=capture(SHEET)
    print(graph)
    check(112<graph['pulse_step_V']<118 and -.025<graph['high_minus_low_V']<-.010 and
          -.185<graph['rising']['peak_V_relative_low']<-.171,'recheck transient')
    data=[metrology(*p) for p in product(['P','H'],['fast','held','fine','hall','isolated'])]
    outputs=[]
    for name,rows in [('instrument',data),('amplifier-stress',stress(graph))]:
        path=EVIDENCE/(name+'.csv')
        compare(path,csv_text([{k:round(v,9) if type(v) is float else v
                               for k,v in r.items()} for r in rows]),record)
        outputs.append(path)
    receipt('instrument',[__file__,PATH,EVIDENCE/(SOURCE+'-sources.json')],
            dict(graph=graph,converter=sp.check_output(['pdftocairo','-v'],text=True,
                 stderr=sp.STDOUT).splitlines()[0]),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(ap.parse_args().record)
