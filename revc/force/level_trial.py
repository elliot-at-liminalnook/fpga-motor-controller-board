"""Independent balance and fingerprints for differential carriage trials."""
import argparse
from dataclasses import replace,asdict
import json
from pathlib import Path
import numpy as np
from . import leveling as a,free_lift as f,EVIDENCE,OUT,GF,grip_modes
from .finger import DT,FS
from .reference import rounded
from ..held import need,data_hash,digest,canonical
from ..baseline import save,tab

P=a.Option()


def prior(row):
    # Use the first visit's reading, repeat the specified rotation and
    # keep the placement uncertainty. Never subtract the true stage error.
    estimate=float(row["lateral_deg"])
    if row["strategy"]=="tracked":estimate-=f.base.adjustment(estimate,0.)
    return estimate


def peak(y):
    return np.max(np.abs(y))


def optic(v,y,r,d):
    p=v.spec
    ind=np.arange(0,len(d),p["sample"])
    ind=ind[(ind<p["pause"])&(ind+p["lag"]<len(d))]
    # Reconstruct two spatial observations at acquisition time.
    # They can be read only after the stated communication delay.
    pitch=p["pitch"]
    gap=.5*p["distance"]*np.sin(f.before(r.theta)[ind]+p["zero"])
    gap-=p["ride"]*f.before(d.travel)[ind]
    z=f.before(y.block.height-y.block.lift)[ind]
    times=np.arange(len(d))
    delivery=np.searchsorted(ind+p["lag"],times,side="right")-1
    valid=delivery>=0
    need(np.array_equal(valid,d.valid) and
         np.array_equal(times[valid]-ind[delivery[valid]],d.age[valid]) and
         np.all(d.age[~valid]==-1.),"stale or premature angle")
    for sign,key,n,values in ((-1,"gain_a",0,d.reading_a),(1,"gain_b",1,d.reading_b)):
        expected=pitch*np.rint((p[key]*(z+sign*gap)+v.noise[ind,n])/pitch)
        frozen=np.searchsorted(ind,p["freeze"])
        if frozen<len(ind):expected[frozen:]=expected[frozen-1]
        need(np.all(values[~valid]==0.) and np.array_equal(expected[delivery[valid]],values[valid]),
            "camera saw a future or incorrect height")
    stage=np.zeros(len(d))
    stage[valid]=d.index[ind[delivery[valid]]]
    theta=p["estimate"]+np.arcsin(np.clip((d.reading_b-d.reading_a+
                        2.*p["ride"]*stage)/p["span"],-.5,.5))
    need(peak(theta-d.seen)<1.e-12,"angle reconstruction")
    # Check every travel step against the bounded integral on a new time base.
    speed=np.clip(.030*p["rate"]*(d.ideal-d.seen),-.0055,.0055)
    goal=f.before(d.ref)
    active=(times>=p["start"]) & bool(p["enabled"]) & (d.cut<0) & (times<p["active_end"])
    if p["smooth"]:
        gain=DT/(p["smooth"]+DT)
        samples=np.zeros(len(speed))
        for j in np.flatnonzero(active):
            samples[j]=gain*speed[j]+(1.-gain)*samples[j-1]
        speed=samples
    need(peak(np.clip(goal+DT*speed*active,-.001,.001)-d.ref)<1.e-13,"travel request")


def veto(v,scene,y,d):
    """Rebuild the stop decision from the logged source words."""
    p=v.spec
    see=d.valid.astype(bool)
    ix=np.arange(len(d))
    force_a=y.block.side_a*scene.sensors.get("orient_a",1.)
    force_b=y.block.side_b*scene.sensors.get("orient_b",1.)
    available=(y.block.side_age>=0.) & (y.block.side_age<=scene.rule.get("norm_age",.008))
    need(np.array_equal(d.available,available),"shear timeout")
    cursor=p["head"]*np.rint((p["stage_scale"]*f.before(d.travel)+v.noise[:,2])/p["head"])
    amps=.0005*np.rint((p["current_gain"]*f.before(d.current)+v.noise[:,3])/.0005)
    need(np.array_equal(cursor,d.index) and np.array_equal(amps,d.amp_read),"independent slide input")
    active=(ix>=p["start"])&bool(p["enabled"])
    before=f.before(d.velocity)
    speed=(cursor-f.before(cursor))*FS
    estimate=before+DT/(p["lead"]+DT)*(speed-before)
    need(peak(estimate*active-d.velocity)<1.e-12,"slide rate observation")
    flags=(~available,~see|(d.age>3*p["sample"]),abs(cursor)>.00112,abs(amps)>.62,
           abs(estimate)>.035,abs(d.seen)>.06,(force_a+force_b)<.90,abs(force_a-force_b)>1.)
    mask=sum(flag.astype(int)<<i for i,flag in enumerate(flags))
    first=np.flatnonzero(active&(mask>0))
    if len(first):
        j=first[0]
        need(np.all(d.cut[:j]==-1) and not np.any(d.reason[:j]) and np.all(d.cut[j:]==j)
             and np.all(d.reason[j:]==mask[j]) and not np.any(d.voltage[j:]),"missed or wrong reason")
    else:need(not np.any(d.reason) and np.all(d.cut==-1),"false stop")
    vol=.001*np.rint(np.clip(p["nominal_R"]*d.command+3.*(d.command-amps),-4.5,4.5)*1000.)
    vol[(~active)|(d.cut>=0)]=0.
    sent=np.r_[np.zeros(p["turnaround"]),vol][:len(d)]
    delivered=(p["sign"]*sent*p["output_gain"]+p["static_drop"])*(
                 active & (d.cut<0.) & (ix<p["fail_at"]))
    need(peak(sent-d.feed)<1.e-12 and peak(delivered-d.voltage)<1.e-12,"drive timing")


def friction(v,d,dx):
    """Check sticking, spring storage and dissipation from successive positions."""
    F=v.spec["rub"]
    if not F:
        need(not np.any(d.friction) and not np.any(d.stick_J) and not np.any(d.slide_J),
             "drag on a flexure")
        return np.zeros_like(dx)
    k=F/.000015
    old=f.before(d.friction)
    elastic=.5*d.friction**2/k
    slip=dx-(d.friction-old)/k
    heat=F*np.abs(slip)
    need(peak(d.friction-np.clip(old+k*dx,-F,F))<1.e-10 and
         peak(elastic-d.stick_J)<1.e-13 and peak(np.cumsum(heat)-d.slide_J)<1.e-11 and
         not np.any((abs(slip)>1.e-14)&(np.sign(slip)*d.friction<F-1.e-12)),
         "inconsistent sliding or drag")
    avg=.5*(old+d.friction)
    sliding=np.abs(slip)>1.e-15
    avg[sliding]=d.friction[sliding]-np.sign(dx[sliding])*(
          (d.friction[sliding]-old[sliding])**2/(2*k*np.abs(dx[sliding])))
    need(peak(dx*avg-heat-elastic+f.before(elastic))<1.e-13,"incorrect guide work")
    return avg


def verify(body,v,scene,y,r,d):
    p=v.spec
    kin=f.verify(body,scene,y,r,d.travel)
    optic(v,y,r,d)
    veto(v,scene,y,d)
    start=p["start"]
    enabled=bool(p["enabled"])
    dx=d.travel-f.before(d.travel)
    velocity=dx*FS
    acc=(d.speed-f.before(d.speed))*FS
    current=.5*(d.current+f.before(d.current))
    Ldi=p["L"]*(d.current-f.before(d.current))*FS
    react=y.block.shear_a-y.block.shear_b
    old=f.before(react)
    mid=d.travel-.5*dx
    motor=np.interp(f.before(d.travel),np.linspace(-.005,.005,101),[p[key] for key in a.PROFILE])
    eq=(p["mass"]*acc+p["k"]*mid+p["drag"]*velocity-motor*current-old+friction(v,d,dx))
    electric=d.voltage-p["R"]*current-Ldi-motor*velocity
    need(peak(velocity-.5*(d.speed+f.before(d.speed)))<1.e-10 and
         peak(electric)<1.e-10 and
         (not enabled or peak(eq[start:])<1.e-9),"unbalanced carriage")
    track=int(np.flatnonzero(d.cut>=0.)[0]) if np.any(d.cut>=0.) else -1
    if track>=0:need(track==d.cut[-1] and not np.any(d.voltage[track:]),"lost carriage veto")
    need(not np.any(d.travel[:start]) and not np.any(d.current[:start]) and
         (enabled or not np.any(d.travel)),"early release")
    drive=np.cumsum(d.voltage*current*DT)
    heat=np.cumsum((p["R"]*current**2+p["drag"]*velocity**2)*DT)
    energy=.5*(p["mass"]*d.speed**2+p["k"]*d.travel**2+p["L"]*d.current**2)
    work=np.cumsum(dx*old)
    exchanged=-np.cumsum(dx*react)
    balance=peak(drive+work-heat-energy-d.stick_J-d.slide_J)
    need(max(balance,peak(drive-d.drive),peak(heat-d.heat),peak(work-d.reaction),
             peak(exchanged-d.trim))<1.e-11,"stage work")
    actual_dt=peak(work+exchanged)
    m,n=f.base.frames(scene)
    windows=np.concatenate([np.arange(end-900,end) for end in (m,m+n,m+2*n)])
    tilt=.5*(scene.block["tilt_a"]-scene.block["tilt_b"])+r.mid
    diff=d.seen-tilt
    first=p["start"]
    legal=not enabled or (0<=kin["release"]<first and
            peak(d.travel)<.00112 and peak(d.current)<.62 and track<0 and peak(d.speed)<.035)
    end=track if track>=0 else len(r)
    # Estimate the dominant rocking frequency after release for comparisons
    # long enough to see at least three cycles. Preserve the raw duration.
    span=r.theta[first:end]
    rate=None
    if len(span)>=FS*.25:
        ww=span-np.polyval(np.polyfit(np.arange(len(span)),span,1),np.arange(len(span)))
        spectrum=np.abs(np.fft.rfft(ww*np.hanning(len(ww)),131072))
        hz=np.fft.rfftfreq(131072,DT)
        use=(hz>=7.) & (hz<=32.) & (hz>=3./(len(ww)*DT))
        if np.any(use):rate=hz[use][np.argmax(spectrum[use])]
    # Remove credit for operation after the proposed physical travel
    # limit or after loss of the stage supply, even with a tiny error.
    supply=p["fail_at"]>=len(d)
    kin["domain"]=int(kin["domain"] and peak(d.travel)<.003)
    return kin|dict(powered=int(supply),friction_uJ=d.slide_J[-1]*1.e6,stop=track,reason=int(d.reason[-1]),ok=int(legal),unlock=first,
        advance_ms=(end-first)*DT*1000.,band_Hz=rate,precut_deg=np.rad2deg(peak(span)) if len(span) else None,
        K_low=min(motor),K_high=max(motor),R_ohm=p["R"],temp_C=p["temperature"] if p["temperature"]>=0. else None,
        peak_A=peak(d.current),peak_V=peak(d.voltage),slide_mm=peak(d.travel)*1000.,
        rate_mm_s=peak(d.speed)*1000.,ref_mm=peak(d.ref)*1000.,
        mean_A=np.sqrt(np.mean(current[start:]**2)),
        input_mJ=drive[-1]*1.e3,heating_mJ=heat[-1]*1.e3,
        difference_mJ=exchanged[-1]*1.e3,error_pJ=balance*1.e12,delay_uJ=actual_dt*1.e6,
        mismatch_deg=np.rad2deg(peak(diff[windows])),
        settle_deg=np.rad2deg(peak(tilt[windows])),aim_deg=np.rad2deg(np.mean(d.ideal[windows])),
        rate_gf=peak(react[windows])/GF,
        movement_um=1.e6*np.ptp(d.travel[windows]),before_mm=1000.*y.block.height[first-1])


def read_pair(part,pose,remain,scan,body,d,spec,anchor=None):
    j,_=f.base.frames(d)
    y,r,u=a.run(body,d,spec)
    other,angle,v=a.run(body,d,spec,True)
    log=[]
    for alpha,beta in zip((*y,r,u),(*other,angle,v),strict=True):
        need(np.array_equal(alpha[:j],beta[:j]),"changed motion before step")
        log.extend([data_hash(i.tobytes()) for i in (alpha,beta)])
    if anchor:need(log[:8]==anchor,"locked actuator changed old lift")
    phase=spec.spec["start"]
    history=f.histories((*y,r),phase)
    left=verify(body,spec,d,y,r,u)
    right=verify(body,spec,d,other,angle,v)
    for k in ("peak_A","peak_V","slide_mm","rate_mm_s","ref_mm","mean_A","delay_uJ","error_pJ",
              "heating_mJ","friction_uJ","swing_deg","mismatch_deg","horizontal_uJ","vertical_uJ","drive_uJ",
              "lever_pm","error_pNm","force_nN","rotational_pJ","sensor_uJ"):
        left[k]=max(left[k],right[k])
    for k in ("domain","edge_mm","ok"):left[k]=min(left[k],right[k])
    if right["stop"]>=0 and left["stop"]<0:
        left.update({k:right[k] for k in ("stop","reason","advance_ms","band_Hz","precut_deg")})
    if left["floor_mm"] is not None and right["floor_mm"] is not None:
        left["floor_mm"]=min(left["floor_mm"],right["floor_mm"])
    elif right["floor_mm"] is None:left["floor_mm"]=None
    outcome=f.score(d,y,other)
    pieces=f.split(d,y,r)
    exact=bool(outcome["full_both"] and left["domain"] and left["ok"] and left["powered"] and scan)
    row=rounded(dict(seed=part.seed,index=part.i,strategy=pose,remaining_deg=remain,
          scan=int(scan),complete=int(exact))|outcome|pieces|left,10)
    return row,history,log


def plan():
    flow=replace(P,observation="flow",period=160,delay=120)
    original=replace(P,ki=120000.,kd=28.,tau=.002,cancel=True)
    safe=replace(P,speed=17.,smooth=.020,kp=3500.,kd=33.)
    path=EVIDENCE/"grip_modes.json"
    winner={}
    if path.is_file():
        prediction=json.loads(path.read_text())
        need(prediction["method"]==digest(Path(grip_modes.__file__)),"repeat grip_modes")
        law=dict(grip_modes.candidates())[prediction["minimax"]]
        opt=replace(P,kp=law.spring,kd=law.drag,speed=law.speed,smooth=law.ease,
                    ki=law.integral,tau=law.pole,cancel=bool(law.cancel))
        winner=dict(search=opt,search_flow=replace(opt,observation="flow",period=160,delay=120),
                    search_fine=replace(opt,observation="perfect"),
                    search_prior=replace(opt,observation="prior"),
                    tick=replace(opt,clock=1),late=replace(opt,clock=5),
                    guide=replace(opt,dry=.030,clock=1),rough=replace(opt,dry=.120,clock=1),
                    latched=replace(opt,stale=.345),backwards=replace(opt,flipped=True),
                    blackout=replace(opt,power=.615),
                    live=replace(opt,observation="flow",period=160,delay=120,clock=1,
                                 dry=.030,stage=3.175e-6),
                    blind_flow=replace(opt,observation="flow",period=160,delay=120,
                                 clock=1,dry=.030,stage=3.175e-6,stale=.345))
        winner.update(copper=replace(winner["live"],handmade=True),wound=replace(opt,handmade=True))
    return dict(winner,locked=replace(P,observation="locked"),
                filtered=safe,filtered_zero=replace(safe,observation="blind"),
                filtered_prior=replace(safe,observation="prior"),
                filtered_flow=replace(safe,observation="flow",period=160,delay=120),
                filtered_soft=replace(safe,kp=2200.,kd=24.),
                filtered_fast=replace(safe,speed=25.,smooth=.014),
                filtered_slow=replace(safe,speed=12.,smooth=.024),
                filtered_fine=replace(safe,observation="perfect"),
                filtered_keep=replace(safe,end=.070),
                original=original,stationary=replace(original,observation="blind"),
                integral=replace(original,cancel=False),
                cancel=replace(original,ki=0.),
                damp=replace(original,ki=0.,cancel=False),
                stiff=replace(P,kp=14000.,kd=60.),soft=replace(P,kp=2200.,kd=24.),
                brisk_stiff=replace(P,kp=14000.,kd=60.,speed=35.),
                zero=replace(P,observation="blind"),
                prior=replace(P,observation="prior"),flow=flow,
                drift=replace(flow,drift=30.e-6),
                angle=replace(P,correct=False),
                mark=P,perfect=replace(P,observation="perfect"),
                brisk=replace(P,speed=35.),slow=replace(P,speed=15.),
                freeze=replace(P,end=.070),coarse=replace(P,stage=3.175e-6),
                error=replace(P,error=4.),miss=replace(P,bias=100.e-6),
                wrong=replace(P,polarity=-1),lost=replace(P,cutoff=.485))


def pilot(seed,index,pose="same",body="centre",choices=None):
    part=f.article(index,seed)
    d,scan,remain=f.settings(part,pose)
    prev,_=f.anchor()[seed,index,pose]
    red=f.BODIES[body]
    y,r,ref,rv,check,old=f.run_pair(red,d)
    print("Prior",seed,index,pose,body,rounded(check|f.score(d,y,ref),5),flush=True)
    prefix=f.histories((*y,r),plan_start(part,d))
    del y,r,ref,rv
    for k in choices or plan():
        spec=a.generate(part,d,plan()[k],prior(prev))
        x,past,_=read_pair(part,pose,remain,scan,red,d,spec,old if k=="locked" else None)
        need(past==prefix,"changed since release")
        print(k,*[x[p] for p in ("complete","held","step","domain","stop","reason","band_Hz","individual_gf",
             "common_gf","half_gf","aim_deg","sustained_deg","slide_mm","peak_A","rate_mm_s",
             "slip_um","movement_um","delay_uJ","horizontal_uJ")],flush=True)


def plan_start(part,d):
    return a.generate(part,d,P).spec["start"]


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seed",type=int,default=f.p.FRESH)
    cli.add_argument("--index",type=int,default=34)
    cli.add_argument("--pose",choices=f.CASES,default="same")
    cli.add_argument("--body",choices=f.BODIES,default="centre")
    cli.add_argument("choices",nargs="*")
    opt=cli.parse_args()
    pilot(opt.seed,opt.index,opt.pose,opt.body,opt.choices)
