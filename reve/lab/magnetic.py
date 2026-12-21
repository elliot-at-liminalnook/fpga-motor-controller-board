"""Can a simple calibration predict unseen field settings?

Purely numerical check of processed public fixtures. No controls, file
loading or output beyond our own derived dataset and comparison.
"""
import argparse
from math import sqrt, pi
from statistics import median

import numpy as np

from . import magnetic_data as refs
from .records import check, EVIDENCE, receipt, csv_text, compare

COMMON=(0,2,4,6)
TRAIN={'origin':COMMON,'line':COMMON,'curve':COMMON,'limited':(0,2,4),
       'short':(0,2),'table':COMMON}
HIDDEN=(1,3,5)


def fit(samples,degree=2,origin=False):
    """Projection with per-current intercepts removed before the solve.

    Centering speeds and voltages within each level is equivalent to
    optimizing a different voltage offset for each winding current.
    """
    d = np.asarray([s['id_A'] for s in samples],float)
    flux = np.asarray([s['origin_Wb' if origin else 'flux_Wb'] for s in samples])
    weight = np.sqrt([s['square' if origin else 'spread'] for s in samples])
    scale=max(abs(d))
    check(scale>0 and np.all(weight>0) and np.isfinite(flux).all(),'insufficient excitation')
    matrix=np.vander(d/scale,N=degree+1,increasing=True)
    beta,_,rank,_=np.linalg.lstsq(weight[:,None]*matrix,weight*flux,rcond=None)
    check(rank==degree+1,'rank deficient')
    return np.pad(beta/scale**np.arange(degree+1),(0,2-degree))


def published(levels):
    """Rebuild the cited rejection and fallback rule from sufficient statistics."""
    z=np.array([(x['flux_Wb']-levels[0]['flux_Wb'])/x['id_A'] for x in levels[1:]])
    mad=median(abs(z-median(z)))
    keep=abs(z-median(z))<=3*mad/.6745 if mad>1e-12 else np.ones(len(z),bool)
    picked=[levels[0]]+[x for x,b in zip(levels[1:],keep,strict=True) if b]
    u,b,c=fit(picked)
    fallback=bool(c>0)
    if fallback:
        b,c=median(z[keep]),0.
    return [float(u),float(b),float(c)],np.flatnonzero(~keep).tolist(),fallback


def predict(training,kind,query):
    """The only test input is the requested current level."""
    d=np.asarray(query,float)
    if kind=='table':
        xp=[x['id_A'] for x in reversed(training)]
        yp=[x['flux_Wb'] for x in reversed(training)]
        check(np.all(np.diff(xp)>0) and min(d)>=xp[0] and max(d)<=xp[-1],
              'table cannot extrapolate')
        return np.interp(d,xp,yp),min(np.diff(yp)/np.diff(xp))
    u,b,c=fit(training,1 if kind in ('line','short') else 2,kind=='origin')
    lo=min(min(x['id_A'] for x in training),min(d))
    return u+d*(b+c*d),min(b,b+2*c*lo)


def score(key,levels,kind):
    indices=TRAIN[kind]
    check(not set(indices).intersection(HIDDEN),'shared current level')
    training=[levels[i] for i in indices]
    target=[levels[i] for i in HIDDEN]
    prediction,slope=predict(training,kind,[l['id_A'] for l in target])
    for i,truth,value in zip(HIDDEN,target,prediction,strict=True):
        gap=float(value-truth['flux_Wb'])
        delta=float(value*truth['omega_span'])
        yield dict(motor=key,method=kind,training_points=sum(z['n'] for z in training),
              test_level=i,test_A=truth['id_A'],span_rad_s=truth['omega_span'],
              test_points=truth['n'],test_r2=truth['r2'],flux_mWb=1000*truth['flux_Wb'],
              predicted_mWb=float(value*1000),diff_percent=100*gap/truth['flux_Wb'],
              slope_gap_mV=1000*truth['omega_span']*gap,
              voltage_gap_mV=(delta-truth['delta_V'])*1000,
              prediction_positive=int(value>0),lowest_incremental_uH=float(slope*1e6),
              extrapolate=int(i>max(indices)))


def calibrate(key,fixture):
    levels=fixture['levels']
    z,rejected,fallback=published(levels)
    end=levels[-1]['id_A']
    t=fixture['published_fit']
    flux,lo,scale=z
    err=abs(flux-t['lambda_m'])
    de=max(abs((lo-t['B'])+(scale-t['C'])*x) for x in [0,end])
    pairs=fixture['pairs']
    zero=levels[0]['flux_Wb']
    return dict(motor=key,origin_mWb=levels[0]['origin_Wb']*1e3,
                origin_error_pct=100*(levels[0]['origin_Wb']/zero-1),
                slope0_mWb=1000*zero,offset0_mV=1000*levels[0]['offset_V'],
                flux_mWb=1e3*flux,Kt_eff_Nm_A=1.5*flux*pairs,
                Kv_equiv_rpm_V=60/(2*pi*pairs*sqrt(3)*flux),
                setup_uH=None if fixture['setup_Ld_H'] is None else fixture['setup_Ld_H']*1e6,
                Ld0_uH=lo*1e6,Id_end_A=end,Ld_end_uH=1e6*(lo+scale*end),
                incremental_end_uH=1e6*(lo+2*scale*end),
                max_ld_error_nH=1e9*de,flux_error_nWb=1e9*err,
                rejected_levels=' '.join(str(i+1) for i in rejected),
                fallback=int(fallback),matched=int(err<=1e-9 and de<=1e-9))


def challenge():
    w=[110.,190.,215.,255.,305.]
    slopes=[]
    for bias,scale in [(0,1),(.160,1),(.160,1.08)]:
        l=refs.level(w,[bias+x*.0025*scale for x in w],0.)
        slopes.append([round(l[k]*1e3,9) for k in ('origin_Wb','flux_Wb')])
    check(abs(slopes[0][1]-slopes[1][1])<1e-8 and abs(slopes[2][1]-2.7)<1e-8,
          'measurement ambiguity')
    return slopes


def summary(rows):
    method={}
    for kind in TRAIN:
        group=[r for r in rows if r['method']==kind]
        errors=[abs(r['diff_percent']) for r in group]
        worst=max(group,key=lambda x:abs(x['diff_percent']))
        method[kind]=dict(samples=len(errors),median=round(median(errors),5),
                over_five=sum(x>5 for x in errors),worst=round(max(errors),5),
                worst_motor=worst['motor'],worst_level=worst['test_level'],
                nonpositive_models=len({x['motor'] for x in group
                       if x['lowest_incremental_uH']<=0 or x['prediction_positive']==0}),
                worst_actual_mV=round(max(abs(x['voltage_gap_mV']) for x in group),5))
    return method


def small(row):
    return {k:round(v,9) if type(v) is float else v for k,v in row.items()}


def run(record=False):
    upstream=refs.verify()
    tests=upstream['fixtures']
    cross=[calibrate(k,t) for k,t in tests.items()]
    rows=[r for k,t in tests.items() for m in TRAIN for r in score(k,t['levels'],m)]
    check(len(cross)==7 and len(rows)==126,'model comparison size')
    stats=summary(rows)
    print('Published fit comparisons',sum(s['matched'] for s in cross),'of seven')
    for name,entry in stats.items():
        print(name,entry)
    output=[]
    for name,table in [('comparison',cross),('hidden',rows)]:
        out=EVIDENCE/('magnetic-'+name+'.csv')
        compare(out,csv_text([small(r) for r in table]),record)
        output.append(out)
    receipt('magnetic', [__file__,refs.__file__,refs.FILE,'docs/rev-e/MAGNETICS-TEST.md'],
            dict(methods=stats,synthetic_origin_and_slope_mWb=challenge(),
                 published_match=sum(r['matched'] for r in cross)),record,output)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(ap.parse_args().record)
