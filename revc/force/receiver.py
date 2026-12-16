"""Pass real-scale shunt channel assumptions through the current controller."""
from dataclasses import dataclass
from contextlib import nullcontext
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF,clocked,OUT
from .clock_phase import MOTOR,ARM,FPGA,shaft
from .clock_calibrate import CENTERED
from .reference import rounded

SEED=4971393
AMP=1.e9/(2.*np.pi*1.1e6)
BACK=1.e9/(2.*np.pi*400.e3)
REAL=3.3/(4096*.15)
SIM=8./1638.4


@dataclass(frozen=True)
class Probe:
    name:str
    ohm:float
    density:float
    gain:float
    kg:float=None
    tcr:float=75.e-6

    def std(self,ns=AMP):
        return self.density*1.e-9/self.ohm/np.sqrt(4.*ns*1.e-9)

    def response(self,inductance=.5,match=1.,noise=1.,hold=1,extra=0.,
                 spread=0.,heat=0.,gain=0.,bias=0.,other=.5):
        need(abs(self.ohm*self.gain-.15)<1.e-8,"sensitivity")
        return dict(inline_adc=1.,dither=0.,feed=.025+self.ohm-.003,lag_us=0.,
             main_tau_ns=AMP,spare_tau_ns=BACK,
             main_lead_ns=inductance/self.ohm,spare_lead_ns=other/WATCH.ohm,
             main_pole_ns=inductance*match/self.ohm,spare_pole_ns=other*match/WATCH.ohm,
             main_hold=hold,main_noise_A=noise*self.std(),spare_noise_A=noise*WATCH.std(BACK),
             adc_sd=.5*noise,channel_gain=gain,channel_tau=spread,
             main_zero_A=(bias+.1*heat)*1.e-6/self.ohm,
             spare_zero_A=(bias+.25*heat)*1.e-6/WATCH.ohm,
             adc_gain=1.+heat*self.tcr,witness_gain=1.+heat*WATCH.tcr,common_A=extra)


STANDARD=Probe("3m",.003,39.,50.,tcr=75.e-6)
QUIET=Probe("15m",.015,62.,10.,kg=.0000389)
WATCH=Probe("watch",.003,40.,50.,tcr=75.e-6)


def controller(arm,cal=True):
    return dict(physical_adc=int(cal))|({} if arm else CENTERED)


def timing(arm,shift=0.):
    # Offset from the timer turning point, centre of a digital plate of
    # equal high/low time plus nominal driving latency and sensor pole.
    clk=ARM if arm else FPGA
    center=AMP+14.+(1. if arm else 3.5)*1.e9*FPGA+shift
    return round(center*1.e-9/clk)*clk*1.e6


def entry(arm):
    return nullcontext() if arm else clocked.rtl()


def mechanical_scale(p):
    for iq in (.0013,.5,1.4,3.,6.):
        yield rounded(dict(sensor=p.name,torque_current_A=iq,resistance_mohm=1000.*p.ohm,
             equivalent_N=iq*MOTOR,primary_mW=1500.*iq*iq*p.ohm,
             total_mW=1500.*iq*iq*(p.ohm+WATCH.ohm),peak_resistor_mW=1000.*p.ohm*iq*iq,
             signal_noise_mA=p.std()*1.e3,
             averaged_q_mA=np.sqrt(p.std()**2+REAL**2*(.25+1./12.))*1.e3/3.,
             code_mA=1000.*REAL,gram_force_per_code=MOTOR*REAL/GF),8)


def bench(i,arm,setting,amps,angle,seconds=.04,cal=True,shift=0.):
    delay=timing(arm,shift)
    w=setting|dict(seed=SEED+i*517)
    y=shaft(amps,angle,0.,delay,controller(arm,cal),w,seconds)
    err=y.q-amps
    sensor=y.q_adc-y.q
    return rounded(dict(axis="C" if arm else "RTL",i=i,target_A=amps,angle_deg=np.rad2deg(angle),
       delay_us=delay,duration_ms=seconds*1.e3,physical=int(cal),
       mean_mA=np.mean(y.q)*1000.,error_mA=1000.*np.mean(err),
       rms_mA=1000.*np.sqrt(np.mean(err**2)),ripple_mA=1000.*np.std(err),
       indicated_mA=1000.*np.mean(y.q_adc),signal_mA=1000.*np.mean(sensor),
       sensor_sd_mA=1000.*np.std(sensor),
       worst_mA=1000.*max(abs(err)),negative=int(amps*np.mean(y.q)<0.),
       closest_ns=min(y.edge_margin_ns),held=int(sum(y.frozen_inputs)),
       overload=int(sum(y.over_range)),peak_read_A=max(y.peak_sensor_A)),9)


def variants():
    yield "wrong_scale",dict(noise=0.),False
    yield "without_noise",dict(noise=0.),True
    yield "white",{},True
    yield "mismatch",dict(spread=.2,extra=.005,gain=.001,bias=1.),True
    yield "warm",dict(spread=.2,extra=.005,gain=.001,bias=1.,heat=40.),True
    yield "unmatched",dict(spread=.2,inductance=1.,match=0.),True
    yield "freeze",dict(hold=2),True


def examples(n=12):
    angles=np.random.default_rng(SEED).uniform(-np.pi,np.pi,n)
    for arm in (True,False):
        with entry(arm):
            for p in (STANDARD,QUIET):
                for key,d,cal in variants():
                    for amps in (.0013,1.4):
                        for i,theta in enumerate(angles):
                            yield dict(probe=p.name,mode=key,**bench(i,arm,p.response(**d),amps,theta,cal=cal))


def summary(data):
    for arm in ("C","RTL"):
        for p in (STANDARD,QUIET):
            for key,_,_ in variants():
                for a in (.0013,1.4):
                    runs=[v for v in data if (v["axis"],v["probe"],v["mode"],v["target_A"])==
                            (arm,p.name,key,a)]
                    def r(k):return np.array([v[k] for v in runs])
                    yield rounded(dict(axis=arm,probe=p.name,condition=key,target_A=a,n=len(runs),
                        bias_mA=np.median(r("error_mA")),med_abs_mA=np.median(abs(r("error_mA"))),
                        worst_mA=max(abs(r("error_mA"))),sensor_sd_mA=np.median(r("sensor_sd_mA")),
                        med_sd_mA=np.median(r("ripple_mA")),wrong=sum(r("negative")),
                        peak_read_A=max(r("peak_read_A")),over=sum(r("overload")),held=sum(r("held")),
                        min_ns=min(r("closest_ns"))),8)


def main(record):
    scale=[r for p in (STANDARD,QUIET) for r in mechanical_scale(p)]
    runs=list(examples())
    rows=list(summary(runs))
    print(tab(rows))
    save(EVIDENCE/"receiver_scale.csv",tab(scale),record)
    save(EVIDENCE/"receiver.csv",tab(rows),record)
    (OUT/"receiver_cases.csv").write_text(tab(runs))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
