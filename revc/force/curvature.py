"""Static limit of learning direction from a short width measurement."""
import argparse
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,GF
from .reference import rounded


def profile(y,angle,k):
    """Change in closing travel per finger on a circular section, mm."""
    v=np.sin(angle)+k*y
    need(np.max(abs(v))<1.,"circle misses trace")
    # Stable at zero curvature. Positive k means concave toward the pad.
    return -y*(2.*np.sin(angle)+k*y)/(np.cos(angle)+np.sqrt(1.-v*v))


def normal(offset,angle,k):
    return np.arcsin(np.sin(angle)+k*offset)


def tangent(dx,z):
    # Interpolate the derivative of the quadratic through three half
    # closure measurements, at heights -x, 0 and +x. The caller supplies true x only
    # to generate the observations. The solver uses nominal travel.
    left,mid,right,nominal=dx
    first=.5*(right-left)/nominal
    second=(right-2.*mid+left)/nominal**2
    return np.arctan(-first-second*z)


def error(known,actual,grams=230.,target=4.):
    shear=.5*grams*GF
    closing=(target-shear*np.sin(known))/np.cos(known)
    return (closing*np.cos(actual)+shear*np.sin(actual)-target)/GF


def compare(k,trial,n=8192,seed=933028):
    step=3.
    offset=.23
    actual=normal(offset,0.,k)
    up=profile(step,0.,k)
    down=profile(-step,0.,k)
    samples=(down,0.,up,step)
    prior=np.arctan(-up/step)
    centre=tangent(samples,0.)
    adjusted=tangent(samples,offset)
    rng=np.random.default_rng(seed)
    angle=np.deg2rad(rng.uniform(-1.5,1.5,n))
    z=rng.uniform(.12,.36,n)
    travel=step*rng.uniform(.99,1.01,n)
    # Each observation is half the closure. Stress directions
    # independently. These are declared hypotheses, not sensor ratings.
    observations=[profile(h,angle,k)+rng.normal(0.,trial*1.e-3,n)
                  for h in (-travel,0.,travel)]+[step]
    dy=z+rng.uniform(-.03,.03,n)
    truth=normal(z,angle,k)
    def q(y): return np.percentile(abs(error(y,truth)),95.)
    one=np.arctan((observations[1]-observations[2])/step)
    return rounded(dict(seed=seed,n=n,radius_mm=1./k if k else 0.,sigma_um=trial,
        start_deg=0.,new_deg=np.rad2deg(actual),secant_deg=np.rad2deg(prior),
        one_gf=error(prior,actual),mid_gf=error(centre,actual),
        corrected_gf=error(adjusted,actual),uncertain_gf=q(one),mid95_gf=q(tangent(observations,0.)),
        fitted95_gf=q(tangent(observations,dy))),9)


def main(record):
    rows=[compare(1./radius if radius else 0.,noise) for noise in (1.,4.)
          for radius in (-20.,-30.,-50.,-100.,-200.,-500.,0.,500.,200.,100.,50.,30.,20.)]
    save(EVIDENCE/"curvature.csv",tab(rows),record)
    for r in rows:
        if r["radius_mm"] in (-30.,-100.,-500.,0.,30.):
            print(*(round(r[k],5) for k in ("sigma_um","radius_mm","one_gf","mid_gf",
              "corrected_gf","uncertain_gf","mid95_gf","fitted95_gf")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
