"""Can early shear signals predict grip capacity before the pad slips?

Fit on five filename prefixes. Hold out each subsequent prefix in full.
The target is the authors' reported static ratio. It is related to the
same force records and is not an independent camera event.
"""
import argparse
import numpy as np
from scipy.stats import rankdata

from ..held import need
from ..baseline import tab,save
from . import EVIDENCE,OUT
from .reference import rounded
from .skin import DIST,SHAPE,DEV,SELECT,load

SLIDERS=np.array([.02,.08,.24,.50,.75,1.])
TRAVEL=np.array([.25,.5,1.,1.5,2.,2.5,3.,3.5,4.,5.,6.])
LENGTHS=np.geomspace(1.25,9.,67)


def array(rows,name):
    return np.array([r[name] for r in rows])


def elements(fraction,thresholds=SLIDERS):
    # Each tangential spring contributes up to its own fraction of the
    # sliding force. Divide by extension at slip to recover stiffness.
    return np.clip(np.asarray(fraction)[...,None]/thresholds,0.,1.)


def coefficients(shapes):
    # Solve the convex least-squares problem exactly on each face of
    # the unit simplex, including all single-spring models.
    n=len(SLIDERS)
    mean=np.mean(shapes,axis=0)
    need(mean.shape==SHAPE.shape,"bad shear curves")
    basis=elements(SHAPE)
    best=np.inf
    result=None
    for mask in range(1,1<<n):
        current=((mask>>np.arange(n))&1)>0
        x=basis[:,current]
        m=x.shape[1]
        a=np.block([[x.T@x,np.ones((m,1))],[np.ones((1,m)),np.zeros((1,1))]])
        y=np.r_[mean@x,1.]
        w=np.linalg.solve(a,y)[:-1]
        if min(w)<0.: continue
        loss=np.mean((mean-x@w)**2)
        if loss<best:
            result=np.zeros(n)
            result[current]=w
            best=loss
    need(result is not None and abs(sum(result)-1.)<1.e-10,"infeasible shear fit")
    return result


def quality(train,test):
    w=coefficients(array(train,"shape"))
    forms={"linear":SHAPE,"elastic_sphere":1.-(1.-SHAPE)**1.5,"distributed":elements(SHAPE)@w}
    result=[]
    for name,law in forms.items():
        for label,group in (("fit",train),("test",test),
                            ("test-interior",[a for a in test if not a["censored"]])):
            y=array(group,"shape")
            rms=np.sqrt(np.mean((y-law)**2,axis=1))
            result.append(rounded(dict(model=name,fold=label,n=len(y),median_error=np.median(rms),
                     p90_error=np.percentile(rms,90.),bias_half=np.mean(law[50]-y[:,50]),
                     mean_error=np.mean(rms),worst_error=np.max(rms)),7))
    return w,result


def slope(x,y):
    x=x-np.mean(x)
    return y@x/(x@x)


def causal(rows,n):
    # A feature matrix, with no data outside this prefix. Ratio is
    # |tangential load|/normal load. Net removes the prior shear bias
    # along the known motion axis. The denominator is measured.
    k=max(3,n//2)
    x=DIST[:n]
    net=array(rows,"net")[:,:n]
    u=array(rows,"ratio")[:,:n]
    along=array(rows,"along")[:,:n]
    other=array(rows,"other")[:,:n]
    a=slope(x[:k],net[:,:k])
    b=slope(x[-k:],net[:,-k:])
    return np.column_stack((np.mean(u[:,-2:],axis=1),net[:,-1],a,b,
           b/np.maximum(a,.05),other[:,-2:].mean(1),net[:,-1]-along[:,-1]))


def extrapolate(rows,n,w):
    """Fit variable total travel and force amplitude to this prefix only."""
    x=DIST[:n]
    model=elements(np.maximum(x-.055,.001)[None,:]/LENGTHS[:,None])@w
    net=array(rows,"net")[:,:n]
    b=net@model.T
    norm=np.sum(model*model,1)
    gain=np.clip(b/norm[None,:],.05,2.)
    index=np.argmin(gain*(gain*norm-2.*b),axis=1)
    total=gain[np.arange(len(gain)),index]
    bias=array(rows,"along")[:,n-1]-net[:,-1]
    return np.hypot(bias+total,array(rows,"other")[:,n-1])


def ridge(train,labels,test,penalty=.15):
    # Shrink toward the training mean. Treat a whole trace as one
    # response, not hundreds of independent observations.
    avg,std=train.mean(0),np.maximum(train.std(0),.001)
    a=(train-avg)/std
    m=len(labels)
    mean=np.mean(labels)
    coef=np.linalg.solve(a.T@a+np.eye(a.shape[1])*m*penalty,a.T@(labels-mean))
    return np.clip(mean+(test-avg)/std@coef,.12,2.)


def predict(train,test,n,w):
    at=causal(test,n)
    y=array(train,"mu")
    base=causal(train,n)
    net_only=[1,2,3,4]
    return dict(median=np.full(len(test),np.median(y)),
                preload=ridge(array(train,"zero"),y,array(test,"zero")),
                instant=at[:,0],spring=extrapolate(test,n,w),
                changes=ridge(base[:,net_only],y,at[:,net_only]),history=ridge(base,y,at))


def order_accuracy(values,positive):
    """Fraction of different-surface pairs put in correct order. Ties count half."""
    n=sum(positive)
    need(0<n<len(positive),"both conditions required")
    return (sum(rankdata(values)[positive])-n*(n+1)/2.)/(n*(len(positive)-n))


def calibrate(train):
    """Worst overestimate in leave-one-recording-out development trials.

    Refit even the slider model inside each split. The test data do not
    pick the margin. There is no exchangeability or coverage guarantee.
    """
    ratios={}
    groups=array(train,"run")
    for group in np.unique(groups):
        learn=[r for r in train if r["run"]!=group]
        hold=[r for r in train if r["run"]==group]
        w=coefficients(array(learn,"shape"))
        for dist in TRAVEL:
            for method,p in predict(learn,hold,int(round(dist/.05)),w).items():
                key=(dist,method)
                ratios[key]=max(ratios.get(key,0.),max(p/array(hold,"mu")))
    return ratios


def evaluate(train,test):
    w,curves=quality(train,test)
    limits=calibrate(train)
    costs=[]
    rows=[]
    by_trial=[]
    seen=array(test,"run")
    strong=array(test,"material")=="glass"
    expect=array(test,"mu")
    for dist in TRAVEL:
        n=int(round(dist/.05))
        clocks=array(test,"lead")[:,n-1]
        early=clocks>=100.
        for method,p in predict(train,test,n,w).items():
            ordered=[]
            matched=[]
            directions=array(test,"direction")
            for j in np.unique(seen):
                use=seen==j
                ordered.append(order_accuracy(p[use],strong[use]))
                for direction in np.unique(directions[use]):
                    subset=use&(directions==direction)
                    if 0<sum(strong[subset])<sum(subset):
                        matched.append(order_accuracy(p[subset],strong[subset]))
            # Amount of grip if a predicted friction is used with a
            # 25% multiplicative reserve. Values below one would slip.
            scale=1.25*expect/p
            err=abs(p/expect-1.)
            rows.append(rounded(dict(model=method,mm=dist,n=len(test),
                    median_lead_ms=np.median(clocks),late=int(sum(clocks<=0)),
                    early100=int(sum(early)),order_all=order_accuracy(p,strong),
                    mean_order=np.mean(ordered),worst_order=min(ordered),
                    by_direction=np.mean(matched),n_direction=len(matched),
                    median_relative=np.median(err),p90_relative=np.percentile(err,90.),
                    early_relative=np.median(err[early]) if any(early) else None,
                    insufficient=int(sum(scale<1.)),insufficient_early=int(sum((scale<1.)&early)),
                    excess_double=int(sum(scale>2.)),worst_ratio=min(scale)),7))
            # Post hoc comparison with one-sided calibration. The 10%
            # increment is a sensitivity point, not an engineering margin.
            worst=limits[dist,method]
            for extra in (1.,1.1):
                factor=max(1.,extra*worst)
                ratio=factor*expect/p
                costs.append(rounded(dict(model=method,mm=dist,n=len(test),
                        leave_out=worst,extra=extra,factor=factor,late=int(sum(clocks<=0)),
                        insufficient=int(sum(ratio<1.)),excess_double=int(sum(ratio>2.)),
                        median_multiple=np.median(ratio),minimum_multiple=min(ratio),
                        combined=int(sum((ratio<1.)|(clocks<=0.)))),7))
            for r,x,dt in zip(test,p,clocks,strict=True):
                by_trial.append(rounded(dict(group=r["run"],case=r["case"],mm=dist,
                               model=method,reported=r["mu"],estimate=x,lead_ms=int(dt)),8))
    weights=[rounded(dict(travel=x,fraction=y),9) for x,y in zip(SLIDERS,w,strict=True)]
    return [("shear_weights",weights),("shear_shape",curves),("shear_prediction",rows),
            ("shear_allowance",costs)],by_trial


def main(record=False,fetch=False):
    observations=load(fetch)
    train=[r for r in observations if r["run"] in SELECT[:DEV]]
    test=[r for r in observations if r["run"] in SELECT[DEV:]]
    need(set(array(test,"run"))==set(SELECT[DEV:]),"test subjects")
    tables,detail=evaluate(train,test)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"traction-all.csv").write_text(tab(detail))
    for name,rows in tables:
        save(EVIDENCE/(name+".csv"),tab(rows),record)
        print(tab([r for r in rows if r.get("model","history")=="history"]) if
              name in ("shear_allowance","shear_prediction") else tab(rows))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--fetch",action="store_true")
    main(**vars(ap.parse_args()))
