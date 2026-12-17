"""Second commissioning study. A model can add a hold but cannot clear one."""
from __future__ import annotations
from dataclasses import replace
import argparse
import json
from functools import partial
import numpy as np
from scipy.special import expit
from . import assembly as A, diagnosis as D, repair as R, study as T

MODULES=R.MODULE.copy()
fields,labels=MODULES[D.DRIVE]
MODULES[D.DRIVE]=(fields,labels+' shorted')
METHODS=('same','reroute','prior','check','physics','learn','combined')
MODEL=T.EVIDENCE/'coach_weights.json'
TARGETS=(D.DRIVE,D.PAD,D.SEAT)


def witness(b,z,m,f,s,method,common=0.,bias_mm=0.):
    o=D.observe(b,z,m,f,s,'lever')
    if method in ('check','physics','learn','combined'):
        # Separately supplied 100 g, using a single fixed load path, tare and
        # on-load readouts. Bias shared by one shop, also test a common error.
        weight=.5*D.REFERENCE*(1.+common+.002*b.values(820,shared=True)+.0008*b.normal(821,renew=True))
        gain=m['beta']*(1.-2.*f['polarity'])
        o['check']=gain*weight+m['memory']+m['nonlin']*(weight/7.649)**2+.00028*b.normal(822,renew=True)
    if method in ('physics','learn','combined'):
        # View a moving side marker against the fixed backing. Simulated
        # second load reading, independent of the earlier spring estimate.
        # Same shop perspective error on height and stroke.
        place=1.+z['tool_error']
        height=m['face_height']
        gap=m['face_knee']
        k=104.01444*m['firmness']
        press=3*D.REFERENCE*(1.+z['jig']+z['tool_error'])
        d=gap+np.maximum(0.,press-k*gap)/(k+m['face_k'])
        o['height']=place*height+.000050*b.normal(823,renew=True)+bias_mm*.001
        o['loaded']=place*d+.000040*b.normal(824,renew=True)+bias_mm*.001
        # Second observation of low-speed coasting voltage. Same
        # substitution affects both, and some readout errors are common.
        o['coast']=m['kt']+.015*b.normal(825,renew=True)+.01*b.values(826,shared=True)
    return o


def envelope(o,s):
    # Convert current to equivalent lost current in the unloaded catalogue
    # drive. Only nominal motion conversion and observable test data here.
    coefficient=A.drives.motor(s.drive).kt/A.drives.motor(s.drive).mpr
    drive=.5*(o['ke']+o['coast'])
    est=o['break_A']*drive*o['flag']/.006
    tare={'remote':.26,'rack':.22}.get(s.route,0.)+.12
    friction=(est-tare/coefficient)/.078
    # Combined compression includes the initial soft motion. Formula
    # predicts allowable total compression at 5.884 N from nominal web
    # depth plus scaled 58% backing deflection at the 6.9 N screen.
    limit=.00025+.58*o['height']*3*D.REFERENCE/6.9
    return drive,friction,o['loaded']/np.maximum(.0005,limit)


def features(o,s):
    drive,friction,press=envelope(o,s)
    # Fixed transforms, no per-test-set centering, no latent descriptors.
    x=np.column_stack([np.ones_like(press),(drive-1.)*10.,np.abs(drive-1.)*10.,
         (friction-1.)*2.,np.abs(friction-1.)*2.,(o['resistance']-4.)*3.,
         abs(o['resistance']-4.)*3.,(press-.60)*5.,(o['height']-.003)*5000.,
         np.log(np.maximum(500.,o['compress'])/7185.)*4.,(o['loaded']-.0011)*4000.,
         np.log(np.maximum(o['seated'],10.)/167.)*2.,
         abs(np.log(np.maximum(o['seated'],10.)/167.))*2.,
         o['alignment']*10000.,o['visible_gap']*10000.,(o['end']-.0086)*10000.,
         (o['flag']-.006)*10000.,o['reversal']*5000.,o['strand']-1.])
    return np.clip(np.nan_to_num(x),-12.,12.)


def fit(x,y):
    # Penalized Bernoulli likelihood solved by Newton steps with line search.
    ridge=.35
    def loss(w):
        a=x@w
        return float(np.sum(np.logaddexp(0.,a)-a*y)+.5*ridge*(w@w))
    w=np.zeros(x.shape[1])
    for _ in range(45):
        p=expit(x@w)
        grad=x.T@(p-y)+ridge*w
        h=(x.T*(p*(1.-p)))@x+ridge*np.eye(len(w))
        step=np.linalg.solve(h,grad)
        if np.linalg.norm(step)<1.e-7: break
        before=loss(w)
        step_size=1.
        while step_size>1.e-6 and loss(w-step_size*step)>before: step_size*=.5
        w-=step*step_size
    return np.round(w,8).tolist()


def train():
    # Artificially enrich faults/spread. Scores are classifiers under this
    # mixture, not calibrated field probabilities.
    xs=[]; ys=[]
    for k,s in enumerate((A.SEAT,A.WIDE,A.RACK,A.REMOTE)):
        b=A.shop.Batch(41058273+100*k,300)
        w=A.World(errors=3.,variability=1.33)
        z=A.variables(b,w)
        m,f=A.construct(z,s,w)
        o=witness(b,z,m,f,s,'learn')
        ok=decide(o,s,'check').action==D.READY
        xs.append(features(o,s)[ok])
        ys.append(np.column_stack([~m['drive_ok']|f['weak'],~m['pad_ok'],~m['preload_ok']])[ok])
    X,Y=np.vstack(xs),np.vstack(ys)
    return dict(training=X.shape[0],bad=Y.sum(0).tolist(),codes=list(TARGETS),
                coefficients=[fit(X,y.astype(float)) for y in Y.T])


def decide(o,s,method,model=None):
    T.require(method in METHODS,'commissioning method')
    d=D.decide(o,'lever',s.guide)
    a=d.action
    if method=='same': return d
    # Diagnose motor module separately from plug/signal faults.
    a[(a==D.WIRE)&o['present']&(o['resistance']<1.6)]=D.DRIVE
    if method=='reroute': return d
    if method=='prior':
        a[(a==D.READY)&(abs(o['span']/D.REFERENCE-1.)>.022)]=D.STOP
        return d
    # The mass check must veto a new calibration, including an incorrect
    # common span. Replacing a motor cannot clear a failed reference.
    d.seconds[a==D.READY]+=12.
    a[(a==D.READY)&(abs(2.*o['check']*d.scale/D.REFERENCE-1.)>.012)]=D.STOP
    if method=='check': return d
    d.seconds[a==D.READY]+=9.
    if method in ('physics','combined'):
        drive,friction,press=envelope(o,s)
        a[(a==D.READY)&((drive<.715)|(friction>2.27))]=D.DRIVE
        a[(a==D.READY)&(press>1.)]=D.PAD
    if method in ('learn','combined'):
        T.require(model is not None and list(TARGETS)==model['codes'],'trained model')
        logits=features(o,s)@np.array(model['coefficients']).T
        codes=np.array(TARGETS)[logits.argmax(1)]
        # Equal miss and unnecessary rework penalty for this experiment.
        vote=(a==D.READY)&(logits.max(1)>0.)
        a[vote]=codes[vote]
    return d


def score(m,f,d,w):
    x=D.accepted(m,f,d,w)
    usable=x['usable']&~x['hazardous']
    ready=x['ready']
    x.update(usable=usable,good=usable&ready,miss=~usable&ready,false_hold=usable&~ready)
    return x


def evaluate(b,z,m,f,s,w,method,*,model=None,common=0.,bias_mm=0.):
    if method=='depth':
        from . import depth
        return depth.evaluate(b,z,m,f,s,w,common,bias_mm)
    o=witness(b,z,m,f,s,method,common,bias_mm)
    d=decide(o,s,method,model)
    return d,score(m,f,d,w)


def run(b,s,w,method='physics',*,model=None,common=0.,bias_mm=0.,**kw):
    return R.series(b,s,w,method,assessor=partial(evaluate,model=model,common=common,bias_mm=bias_mm),
                    modules=MODULES if method!='same' else R.MODULE,**kw)


def compare(b,s,w,method,model,**kw):
    values,(_,m,f),_=run(b,s,w,method,model=model,**kw)
    tbl=R.table(values,b)
    miss=values['initial']['miss']
    bad=~values['initial']['usable']
    tbl['miss_by_cause']={k:int((miss&~m[k]).sum()) for k in A.CHECKS}
    tbl['correct_diagnosis']={k:[int(((values['action']==code)&bad&f[k]).sum()),
                                 int((bad&f[k]).sum())]
              for code,(_,labels) in MODULES.items() for k in labels.split()}
    tbl['all_clear_but_bad']=int((values['final']['ready'].reshape(-1,b.width).all(1)
                                    &~values['final']['good'].reshape(-1,b.width).all(1)).sum())
    return tbl


def campaign(model):
    b=A.shop.Batch(67785509,1000)
    out={}
    for label,w,kw in [
            ('baseline',A.World(),{}),('varied',A.World(variability=1.35),{}),
            ('substitute',A.World(span_band=.125),{}),
            ('heavy',A.World(bad_jig=.04),{}),
            ('another',A.World(bad_jig=.04),dict(common=.04)),
            ('shift',A.World(errors=3.,wear=.8,gear_sd=.38),{}),
            ('optical',A.World(),dict(bias_mm=.18)),
            ('low_adherence',A.World(),dict(compliance=.65))]:
        for method in METHODS:
            if label in ('another','optical','low_adherence') and method not in ('check','physics','learn','combined'):
                continue
            tbl=compare(b,A.WIDE,w,method,model,**kw)
            out[f'{label}.{method}']=tbl
            x,y=tbl['initial'],tbl['final']
            print(label,method,x['good'],x['miss'],x['false_hold'],y['good'],y['miss'],y['unsafe'],
                  y['system48'],flush=True)
    for s in (A.RACK,A.REMOTE,A.SEAT):
        for method in ('same','physics','learn','combined'):
            out[f'{s.name}.{method}']=compare(b,s,A.World(),method,model)
    # Force all starts to have one substitution or two sign errors.
    smaller=replace(b,robots=100,start=b.robots)
    faults={}
    for key in ('weak','shorted','pad','snag','reverse+backwards','swapped','stuck_side'):
        faults[key]={}
        for method in ('same','physics','learn','combined'):
            faults[key][method]=compare(smaller,A.WIDE,A.World(),method,model,force=key.split('+'))
    return dict(observations=b.size,forced=smaller.size,populations=out,injections=faults)


def weights():
    return json.loads(MODEL.read_text())


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    opt=ap.parse_args()
    model=train()
    T.check_or_save(MODEL,T.pack(model),opt.record)
    T.check_or_save(T.EVIDENCE/'coach.json',T.pack(campaign(model)),opt.record)
