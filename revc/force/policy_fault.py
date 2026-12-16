"""Close the loop through a hypothetical shared disable and the inherited brake model."""
import argparse
from dataclasses import replace
import numpy as np
from ..baseline import save,tab
from ..held import need,digest,canonical
from ..variants import unique
from . import OUT,EVIDENCE
from .reference import rounded
from . import policy as p

WHEN=2790
TRACES=("ok","reverse","copy","retreat","monitor_blind","both_blind","fake","shared_fake",
        "plus_one","one_stop")
SEEN=("blind","fake","shared_fake","both_blind")


def capture(wd):
    # A disposable fault injector on the delivered force. The second
    # arithmetic path only sees its own delivery or the stipulated common error.
    path=wd/"plant/hand_stop.hpp"
    s=unique(path.read_text(),"struct HandStop {","""struct HandStop {
    double monitor_input=0.;
    int inject=0,starts=0;""")
    path.write_text(unique(s,"        seen=queue[(k+n-delay)%n];",
        """        seen=queue[(k+n-delay)%n];
        monitor_input=seen;
        if(j>=starts) {
            if(inject==1 || inject==4)seen=0.;
            if(inject==2 || inject==3)seen=3.50;
            if(inject>=3)monitor_input=seen;
        }"""))
    p.arm_bench.patch(wd,"arm_trial.cpp",
       ("        review.initialize(std::cin);","""        review.initialize(std::cin);
        touch.starts=review.when;
        touch.inject=review.kind=="blind"?1:review.kind=="fake"?2:
            review.kind=="shared_fake"?3:review.kind=="both_blind"?4:0;"""),
       ("h.observer.start,e.observer.start,touch.seen);",
        "h.observer.start,e.observer.start,touch.monitor_input);"))


class NoSupport(p.routed_arm.Run):
    """Zero holding torque with cutoff time selected by the monitor."""
    def shaft(self,j):
        values=super().shaft(j)
        return (*values[:5],0.,*values[6:])


def conditions():
    values=p.routed_arm.MODES["touch"]|dict(rest=5100)
    base=p.routed_arm.Run("wall",**values)
    air=replace(base,label="air",height_mm=58.)
    yield p.Check(air,"ok",WHEN,1,True)
    yield p.Check(base,"ok",WHEN,1,True)
    for key in ("copy","reverse","reverse_e","push","low","bad_crc","epoch","expired","other","stale",
                "stale_joint","no_grant","plus_one","starved","fake","shared_fake"):
        yield p.Check(air,key,WHEN,1,True)
    for key in ("monitor_blind","blind","both_blind"):
        yield p.Check(base,key,WHEN,1,True)
    for t,key in ((base,"push"),(air,"retreat")):
        for ticks in (0,1,2,5,10):yield p.Check(t,key,WHEN,ticks,True)
    for name,kw in (("slow",dict(timing="slow")),
                    ("refine",dict(steps=2)),("commute",dict(feed_delay=11.))):
        yield p.Check(replace(air,label=name,**kw),"retreat",WHEN,1,True)
    yield p.Check(NoSupport(**vars(replace(air,label="none"))),"retreat",WHEN,1,True)
    # Repeat the failures of the original independent shaft check.
    severe=p.routed_arm.Run("heavy",layout="local",**p.routed_arm.MODES["fast"])
    follow=p.approach.make("sweep","sweep",24)
    for t,j in ((severe,530),(follow,3100)):
        for later in (-1,1):yield p.Check(t,"one_stop",j,later,True)


def measure(c,data):
    y,veto,stream,observer,touch,mech,m=data
    t=c.spec
    j=c.when
    at=int(m["trip"][-1])
    stop=at+1+c.wait if at>=0 and c.wait>=0 else -1
    need(stop<t.frames,"no room for shutdown")
    model=replace(t,cut=stop)
    if c.frames!=t.frames:
        # The retained energy audit allocates its arrays from the full
        # recording length. Never change the plan's own expiry to match.
        from types import SimpleNamespace
        model=SimpleNamespace(frames=c.frames,body=model.body,shaft=model.shaft,**vars(model))
    residual,loss=p.F.verify_energy(model,y,mech)
    if at>=0:need(np.all(m["trip"][at:]==at),"unexpected rearm")
    x,z=p.arm_trial.fingertip(y["H_q"],y["arm_q"],t.body())
    if stop>=0:
        need(m["live"][stop]==0 and not m["live"][stop:].any(),"ignored joint veto")
    prior=(stop if stop>=0 else j)-1
    d=1000.*np.hypot(x-x[prior],z-z[prior])
    drop=1000.*(z[prior]-z)
    tail=slice(prior+1,None)
    energy=sum(mech[k+"_heat"][-1] for k in p.F.BRANCHES)
    if isinstance(t,NoSupport):need(stop>=0 and energy==0.,"no mechanical support")
    return rounded(dict(case=c.label,plan=t.label,fault=c.kind,frame=j,delay=c.wait,
        force_trigger=touch["latch"][-1],monitor_trigger=(m["retreat"][j]-1)*10 if m["retreat"][j] else -1,
        bad=at,cause=int(m["reason"][-1]),cut=stop,
        H_stop=p.arm_trial.first(1.-y["H_active"]),arm_stop=p.arm_trial.first(1.-y["arm_active"]),
        H_before=m["actual_h"][j-1],H_code=m["actual_h"][j],H_expected=m["code_h"][j],
        arm_before=m["actual_e"][j-1],arm_code=m["actual_e"][j],arm_expected=m["code_e"][j],
        commanded_h=y["H_request_uA"][j]*1.e-6,commanded_e=y["arm_request_uA"][j]*1.e-6,
        H_prelimit=y["H_mean"][j-1],H_next=y["H_mean"][j+1],H_four=y["H_mean"][j+4],
        winding_h=max(y["H_peak"][j:]),winding_e=max(y["arm_peak"][j:]),
        peak_N=max(y["force"]),final_N=y["force"][-1],hold_peak_N=max(y["force"][tail]),
        z_before_mm=1000.*z[prior],travel_mm=max(d[tail]),drop_mm=max(0.,max(drop[tail])),
        rise_mm=max(0.,-min(drop[tail])),end_mm=z[-1]*1000.,
        end_change_mm=np.ptp(z[-100:])*1000.,monitor_ms=(len(x)-prior-1)*.05,
        spring_error_J=residual,other_heat_J=loss,brake_J=energy),9)


def display(c,data):
    y,_,_,_,contact,_,m=data
    _,z=p.arm_trial.fingertip(y["H_q"],y["arm_q"],c.spec.body())
    # Retain every update around the injected command, and pressure extrema.
    at=int(m["trip"][-1])
    keep={at,at+1,at+2,len(z)-1,np.argmax(y["force"]),np.argmax(z),np.argmin(z)}
    for k in range(c.when-40,c.frames):
        if k>c.when+40 and k%10 and k not in keep:continue
        yield rounded(dict(case=c.label,frame=k,from_event_ms=(k-c.when)*.05,
              applied_h_A=y["H_mean"][k],request_h_A=y["H_request_uA"][k]*1.e-6,
              permitted_h_A=m["amps_h"][k],applied_e_A=y["arm_mean"][k],
              request_e_A=y["arm_request_uA"][k]*1.e-6,permitted_e_A=m["amps_e"][k],
              active_h=int(y["H_active"][k]),active_e=int(y["arm_active"][k]),
              reaction_N=y["force"][k],reported_N=contact["seen"][k],watch_N=m["sample"][k]*.05,
              z_mm=z[k]*1.e3,bad=int(m["trip"][k]>=0)),8)


def main(record):
    cases=list(conditions())
    need(len({c.label for c in cases})==len(cases),"scenario names")
    for case in cases:case.line()
    entries=[];rows=[];waves=[]
    with p.fixture(capture) as (wd,tool,info):
        meta=dict(build=info,challenge=digest(wd/"plant/hand_stop.hpp"),
            changes={f:digest(wd/"m4"/f) for f in (*p.ADDITIONS,"arm_trial.cpp","receive_pulse.h",
            "request_stage.c","share_request.h")},runs=entries)
        for c in cases:
            (d,),note=p.packet(wd,tool,[c])
            entries.append(note)
            row=measure(c,d)
            rows.append(row)
            if c.kind in TRACES and c.wait<=1:waves.extend(display(c,d))
            print(*(row[k] for k in ("case","bad","cause","cut","peak_N","drop_mm","rise_mm",
                                    "end_change_mm")),flush=True)
    save(EVIDENCE/"policy_fault.csv",tab(rows),record)
    save(EVIDENCE/"policy_fault_traces.csv",tab(waves),record)
    save(EVIDENCE/"policy_fault.json",canonical(meta),record)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--record",action="store_true")
    main(a.parse_args().record)
