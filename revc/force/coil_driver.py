"""Quantization, bias and electrical overhead of a low-voltage linear drive."""
from dataclasses import dataclass,replace
import argparse
import numpy as np
from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .finger import FS,INPUT
from .linkage import TEST,FEATHER,FIRM,STRONG,FIXED,LEARN,command,trial,measure,total
from .reference import rounded

RAIL=5.
LSB=RAIL/4096.
IQ=.002+2*.005


@dataclass(frozen=True)
class Output:
    name:str
    drift:float=0.
    residual:float=0.
    ramp:bool=False
    jump:bool=False
    glitch:int=0
    error:float=0.
    cable:float=.14
    delay:int=1

    def install(self,rig,t):
        x,w,c,z,m=rig
        k=m["start"]
        # The error has bounded slope so the transfer stays monotone.
        w.update(voice_inl=self.error*LSB,voice_period=8.*LSB if self.error else 0.)
        w["voice_ohm"]+=self.cable
        w["voice_H"]+=1.e-6
        c.update(fine_lag=self.delay)
        b=x[:,list(INPUT).index("voice_fault")]
        b[:]=self.residual
        if self.ramp:b+=np.linspace(0.,self.drift,len(b))
        if self.jump:b[k:]+=self.drift
        if self.glitch:b[k:k+self.glitch]+=.20


CABLE=Output("cable")
DRIFT=Output("trimmed",.002,.0006,True,error=1.)
SLOW=replace(DRIFT,name="late",delay=2,error=-1.)
PLUS=replace(DRIFT,name="positive",residual=.035,drift=0.)
MINUS=replace(PLUS,name="negative",residual=-.035)
PICK=Output("zero changes",drift=.014,jump=True)
PULSE=Output("one frame",glitch=1)


def stage(i,t,e=DRIFT,seed=TEST,kind=None,extra=None,**kw):
    law=command(t)
    k=int(law.cap/LSB)
    q=replace(law,cap=k*LSB,codes=k)
    def adapt(rig,task):
        e.install(rig,task)
        if extra:extra(rig,task)
    a=kind or (FIXED if t.light else LEARN)
    return trial(i,t,a,seed,controller=q,extra=adapt,**kw)


def analyze(i,t,e=DRIFT,**kw):
    case=stage(i,t,e,**kw)
    s=measure(*case)
    r,y=case[2],case[3]
    x,w,c,z,m=r
    R=w["voice_ohm"]
    j,k=m["start"],m["end"]
    # Cauchy-Schwarz bounds time-mean rectified current by true RMS,
    # obtained from integrated resistive dissipation, including ripple.
    winding=(y.aux_heat[k-1]-y.aux_heat[j-1])*FS/(k-j)
    amp=np.sqrt(winding/R)
    driver=RAIL*(amp+IQ)
    D=.001*s["auxiliary_net_mW"]
    heat=driver-D
    need(abs(D)<=amp*(c["fine_bound"]*w["voice_gain"]+LSB*2+max(abs(x[:,list(INPUT).index("voice_fault")])))+1.e-6,
         "electrical power")
    return s|rounded(dict(law=e.name,current_rms_mA=1000.*amp,driver_mW=1000.*driver,
           cable_mW=amp*amp*e.cable*1000.,winding_mW=1000.*amp*amp*(R-e.cable),
           electronics_mW=1000.*heat,rise_C=46.5*heat,step_mV=LSB*1.e3,delay=c["fine_lag"],
           command_mV=max(abs(y.aux_volts))*1000.,at_peak_gf=max(y.peak[j:j+40])/GF,
           seen_peak_gf=max(y.estimated[j:j+40])/GF,surface_min_gf=min(y.least[j:j+40])/GF),8)


def main(record):
    data=[]
    table=[]
    for t in (FEATHER,FIRM,STRONG):
        for item in ((CABLE,DRIFT,SLOW,PLUS,MINUS,PICK,PULSE) if t.light else (CABLE,DRIFT,SLOW)):
            d=[analyze(i,t,item) for i in range(24 if item==DRIFT else 12)]
            s=total(d)
            p=dict(worst_supply_mW=max(i["driver_mW"] for i in d),
                 worst_cable_mW=max(i["cable_mW"] for i in d),
                 worst_heat_mW=max(i["electronics_mW"] for i in d),
                 hottest_C=max(i["rise_C"] for i in d),
                 initial_max_gf=max(i["at_peak_gf"] for i in d),
                 initial_min_gf=min(i["surface_min_gf"] for i in d))
            print(t.baseline,item.name,*(s[k] for k in ("matched","usable","rms50_gf",
                  "worst_gf","peak_gf","peak_A")),round(p["worst_supply_mW"],2),flush=True)
            need(s["balance_nJ"]<2.,"secondary supply")
            table.append(s|p)
            data+=d
    save(EVIDENCE/"coil_driver.csv",tab(table),record)
    save(EVIDENCE/"coil_driver_cases.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
