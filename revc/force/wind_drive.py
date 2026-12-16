"""Change physical force curves and inductance in the moving contact bench."""
from dataclasses import replace
from pathlib import Path
import argparse
import numpy as np
from . import OUT,GF,EVIDENCE
from ..held import need,digest,Mismatch,canonical
from ..baseline import tab,save
from . import feather as f,resolution as z,winding_check as check
from .reference import rounded

b,s,r=f.b,f.s,f.r
q=check.q
SEED=773624
PITCH=np.linspace(-.005,.005,101)
REFERENCE=np.linspace(-.003,.003,25)


def varied(i,seed,model,w,temperature=None,same_mass=False):
    # Keep the old housing and arm motion fixed. A new preload maintains
    # the same weight plus spring load at the unloaded zero.
    u=np.random.default_rng([i,seed,38]).uniform
    T=u(20.,60.) if temperature is None else temperature
    wt=replace(w.wire,pitch=w.wire.pitch+u(-.000006,.000010),
            resistance=w.wire.resistance*u(.980,w.wire.heaviest/w.wire.resistance))
    actual=replace(w,radial=w.radial+u(-.00008,.00008),
         space=w.space+u(-.00014,.00014),centre=w.centre+u(-.00016,.00016),wire=wt)
    if isinstance(actual,check.pair.Double):
        actual=replace(actual,space=max(actual.space,wt.pitch*actual.middle+.0001),
                      spacer=w.spacer+u(-.00006,.00006))
    mag=replace(w.magnet,diameter=w.magnet.diameter+u(-.0001,.0001),
                 length=w.magnet.length+u(-.0001,.0001),remanence=u(1.42,1.48)).at(T)
    base=float(w.field(0.))
    field=actual.field(PITCH,mag)
    L=q.inductance(w)
    # Estimate a light former and moving lead. Preserve the calibrated
    # nominal total return force, including the weight difference.
    mass=actual.length*actual.wire.mass()+u(.0006,.0016)
    diff=0. if same_mass else mass-.009
    t=model.t
    R=actual.electrical(T)
    h=replace(t.head,BL=field[50],ohm=R,inductance=L*u(.90,1.10),carrier=t.head.carrier+diff)
    # Only nominal electrical values are available to this controller.
    c=replace(t.regulator,force_constant=base,resistance=w.electrical(),lag=L)
    result=replace(model,t=replace(t,regulator=c,head=h),curve=tuple(field))
    data=rounded(dict(code=w.magnet.code,degC=T,travel_mm=actual.centre*1000.,
            true_R=R,nominal_R=c.resistance,true_K=h.BL,nominal_K=base,
            true_uH=h.inductance*1.e6,nominal_uH=L*1.e6,preload_change_N=-diff*f.G,
            moving_g=mass*1.e3,remanence=mag.remanence,pitch_um=wt.pitch*1.e6))
    return result,data


def fit(model):
    t=model.t
    q=replace(model,t=replace(t,head=replace(t.head,level=.012),
               regulator=replace(t.regulator,clear=-.00125,suspension=120.),trim=.318),
               reader="bridge",law=f.Law(0.))
    first,end=1250,3225
    y,trace=f.use(q,np.repeat([0.,-1.],[first,end-first]))
    checks,_=r.inventory(q.t.head,q.pad,y)
    guide=dict(log=trace,audit=checks)
    try:
        gate=b.quiet(y,first,end)
        guide["gate"]=gate
        request=y["request"]
        if model.template:
            request=request*np.interp(y["position"],REFERENCE,model.template)
        trim,k=b.measurements(y["position"],request,first,end,t.regulator.force_constant)
    except Mismatch as e:
        guide["blocked"]=str(e)
        return None,guide
    need(y["touch"][-1]<0 and not max(y["limit"]),"calibration contact")
    return replace(model,t=replace(t,trim=trim,regulator=replace(t.regulator,suspension=k))),guide


def cases(n,seed,labels):
    items=dict(check.ordered())
    for i in range(n):
        a,history=f.upright(i,seed,travel=.00115,dwell=False)
        t=replace(a.t,head=replace(a.t.head,level=f.fs.q.p.sample(i,seed).level))
        original=replace(a,t=t,law=f.Law(0.))
        for name in labels:
            if name=="LVCM":
                w=original
                data=dict(code=name)
            else:
                tag=name.split("-")[0]
                style=items[tag]
                w,data=varied(i,seed,original,style,same_mass=name.endswith("-mass"))
                if name.endswith("-map"):
                    template=style.field(REFERENCE)/style.field(0.)
                    w=replace(w,template=tuple(template))
            fitted,fitlog=fit(w)
            yield name,i,w,fitted,history|dict(motor=data,calibration=fitlog)


def play(model,step,n=48):
    y,trace=f.use(model,z.step(step,80),steps=n)
    audit,_=r.inventory(model.t.head,model.pad,y)
    score=z.stable(y,model.t,model.reader,1600)
    trace["integrals"]=audit
    return score,y,trace


def observe(key,i,m,meta):
    T=slice(z.EDGE-400,z.EDGE)
    data=dict(device=i,name=key,carrier_g=m.t.head.carrier*1000.,
        surface="smooth" if m.t.head.onset else "abrupt",
        degC=meta["motor"].get("degC"),k_N_A=m.t.head.BL,r_ohm=m.t.head.ohm,
        l_mH=m.t.head.inductance*1000.,preload_N=m.t.head.bias,
        gap_mm=m.t.head.level*1000.,calibrated=1)
    y0,x,report=play(m,0.)
    results=[]
    signals=[report]
    cal=meta["calibration"]["gate"]
    data.update(trim_N=m.t.trim,slope_N_m=m.t.regulator.suspension,
       raw_accepted=cal["raw_accepted"],current_mA=np.mean(x["current"][T])*1000.,
       heat_mW=1000.*(x["copper"][z.EDGE-1]-x["copper"][z.EDGE-401])/.020,
       linear_mW=m.t.regulator.bus*np.mean(abs(x["current"][T]))*1000.,
       volts_rms=np.sqrt(np.mean(x["voltage"][T]**2)))
    for value in (.025,.10):
        for sign in (1.,-1.):
            delta=sign*value
            r1,y,run=play(m,delta)
            q=z.compare(y,x,1600,delta)
            ok=r1["admissible"] and y0["admissible"] and q["observed"] and q["caused"]
            signals.append(run)
            results.append(rounded(data|r1|q|dict(amount=value,step_gf=delta,
                         initial_valid=y0["admissible"],full=int(ok))))
            if i<3 and delta==.025:
                np.savez_compressed(OUT/"wind_drive"/f"{i}-{key}.npz",**y,reference=x["force"])
    return results,signals


def summarize(rows,rejected):
    for name in dict.fromkeys(x["name"] for x in rows+rejected):
        for interface in ("smooth","abrupt"):
            member=lambda x:x["name"]==name and x["surface"]==interface
            blocked=sum(map(member,rejected))
            for size in (.025,.10):
                h=[x for x in rows if member(x) and x["amount"]==size]
                group=[h[j:j+2] for j in range(0,len(h),2)]
                need(all(len(g)==2 and g[0]["device"]==g[1]["device"] and
                    g[0]["step_gf"]==-g[1]["step_gf"] for g in group),"incomplete assembly")
                line=dict(name=name,surface=interface,amount=size,total=len(group)+blocked,
                       calibrated=len(group),free_rejections=blocked,
                       raw=sum(g[0]["raw_accepted"] for g in group),
                       full=sum(all(x["full"] for x in g) for g in group),
                       veto=sum(any(x["trip"]>=0 for x in g) for g in group))
                for k in ("peak_gf","observed_error_gf","hold_error_gf","ripple_gf",
                          "current_mA","heat_mW","linear_mW","carrier_g"):
                    d=[max(x[k] for x in g) for g in group]
                    for quant in (50,95,100):line[k+"_"+str(quant)]=np.percentile(d,quant) if d else None
                yield rounded(line)


def study(name,record,n,seed,selected):
    logs=[]
    rows=[]
    rejected=[]
    (OUT/"wind_drive").mkdir(exist_ok=True,parents=True)
    for k,(label,i,w,m,h) in enumerate(cases(n,seed,selected)):
        signals=None
        if m is None:
            rejected.append(dict(device=i,name=label,surface="smooth" if w.t.head.onset else "abrupt",
                           reason=h["calibration"]["blocked"]))
        else:
            batch,signals=observe(label,i,m,h)
            rows.extend(batch)
        logs.append(dict(index=k,device=i,name=label,input=h,signals=signals))
        if k%10==0:print(k,label,i,len(rows),len(rejected),flush=True)
    meta=dict(inputs=f.sources(),source=digest(Path(__file__)),measure=digest(Path(z.__file__)),
         fields=digest(Path(q.__file__)),magnets=digest(Path(check.pair.__file__)),
         catalog=digest(EVIDENCE/"windings.csv"),scan=digest(Path(check.scan.__file__)),
         generator=digest(Path(check.__file__)),seed=seed,skipped=rejected,logs=logs)
    save(EVIDENCE/(name+".csv"),tab(rows),record)
    save(EVIDENCE/(name+"_summary.csv"),tab(list(summarize(rows,rejected))),record)
    save(EVIDENCE/(name+".json"),canonical(meta),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    labels=("LVCM","D55_1325","D55_1500","D66_1500","D63_1500","D66_1500-mass",
            "D63_1500-map","D66_1500-map")
    study("wind_drive",cmd.parse_args().record,36,SEED,labels)
