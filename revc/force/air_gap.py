"""Compare an ideal capacitive gap with strain under the same post tilt."""
import argparse
import csv
import numpy as np
from scipy.optimize import brentq

from . import GF,EVIDENCE
from ..baseline import save,tab
from ..held import need
from .reference import rounded


C=8.85419e-12*64.e-6*1.e6*1.e12 # pF µm for 8 × 8 mm with air
A=4000.                           # half width, µm
GAP=60.                           # unloaded, µm
NOISE_PF=.000272                  # published typical for different load
HALF_PF=.000192
STIFF=.596710                     # N/µm in the 2×2 model


def split(d,u):
    # Mean of reciprocal gaps on the two halves of a tilted electrode,
    # normalized to the capacitance of the entire flat plate.
    left=np.divide(np.log1p(u),u,out=np.ones_like(u,dtype=float),where=abs(u)>1.e-14)
    right=np.divide(-np.log1p(-u),u,out=np.ones_like(u,dtype=float),where=abs(u)>1.e-14)
    return (.5*C/d*left,.5*C/d*right)


def retrieve(a,b):
    # Infer inclination from *ratio* and then displacement from the sum.
    def ratio(u):
        x,y=split(1.,u)
        return y/x
    u=brentq(lambda u:ratio(u)-b/a,-.97,.97)
    return sum(split(1.,u))/(a+b)


def screen():
    with (EVIDENCE/"post.csv").open() as f:
        data={int(v["point"]):v for v in csv.DictReader(f) if v["mesh"]=="2x2" and v["linear"]=="0"}
    out=[]
    for idx in (-1,0,3,6,7,12,15,18,19):
        if idx<0:
            force=travel=centre=angle=0.
        else:
            v=data[idx]
            force=float(v["force_N"])
            travel=float(v["down_um"])
            centre=float(data[0 if idx<12 else 12]["down_um"])
            angle=2.*np.arctan(float(v["rotation_mrad"])*.0005)
        d=GAP-travel
        u=A*np.tan(angle)/d
        need(abs(u)<.94,"electrode intersection")
        a,b=split(d,u)
        value=C/(a+b)
        corrected=retrieve(a,b)
        need(abs(corrected-d)<1.e-9,"reconstructed spacing")
        slope=STIFF/GF
        x,y=split(d-.001,A*np.tan(angle)/(d-.001))
        sens=(x+y-a-b)/.001
        # A 1 aF symmetric perturbation estimates the two-channel gradient.
        dx=.5e6*(retrieve(a+1.e-6,b)-retrieve(a-1.e-6,b))
        dy=.5e6*(retrieve(a,b+1.e-6)-retrieve(a,b-1.e-6))
        out.append(rounded(dict(point=idx,force_N=force,travel_um=travel,
           radian=angle,minimum_um=d*(1.-u),pF=a+b,gain_fF_gf=sens*1.e3/slope,
           flat_error_gf=slope*(GAP-value-centre),corrected_gf=slope*(travel-centre),
           rms_gf=slope*NOISE_PF/sens,two_rms_gf=slope*HALF_PF*np.hypot(dx,dy),
           drift_5nm_gf=slope*.005),8))
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    rows=screen()
    for r in rows:print(*(r[k] for k in ("point","pF","flat_error_gf","corrected_gf","rms_gf","two_rms_gf")))
    save(EVIDENCE/"air_gap.csv",tab(rows),p.parse_args().record)
