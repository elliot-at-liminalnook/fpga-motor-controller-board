"""Hand off the carried weight to the table before opening the grip."""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE,OUT
from .finger import FS,INPUT
from .pinch import MOTION
from .caliper import NEW,mixed,observe,plane
from .transfer import smooth
from .weights import exposure
from .flight import witness
from .reference import rounded


def carry(i,seed,adjust=None):
    s,e,g,data,est=observe(i,mixed(i,seed),seed,scan=plane.Scan(),adjust=adjust)
    guess=est["both"] or est["aperture"]
    if guess:
        s.rule.update(normal_goal=1.,norm_first=e[-1]+80)
        s.rule.update(zip(("guess_a","guess_b"),np.deg2rad(guess)))
    return s


def insert(s,extra=.135):
    m=s.moves[1]
    # Start after the last loaded step and a 55 ms dwell. Descent
    # takes 320 ms with the staged command in hoist.setup.
    start=m["at"]+2*m["count"]+round(.055*FS)
    land=start+round(.32*FS)
    n=round(extra*FS)
    need(abs(s.path[land-1,list(MOTION).index("lift")])<1.e-12,"descent timing")
    def wait(y):
        return np.vstack((y[:land],np.repeat(y[land-1:land],n,axis=0),y[land:]))
    s.path=wait(s.path)
    s.commands=tuple(wait(u) for u in s.commands)
    s.moves[2]["at"]+=n
    s.plan=replace(s.plan,during=s.plan.during+n/FS)
    k=list(INPUT).index
    for name,u in zip(("left_cell","right_cell"),s.commands):
        u[:,k("temperature")],u[:,k("thermometer")]=exposure(len(u),s.meta[name])
    return start,land


def prepare(s,strategy="touch",bias=0.,fault="",extra=.135,hold_um=80.):
    # Do not mutate the shared sensor or policy dictionaries between runs.
    s=replace(s,moves=[m.copy() for m in s.moves],rule=dict(s.rule),sensors=dict(s.sensors))
    start,land=insert(s,extra)
    t=(1.+np.arange(len(s.path))-start)/FS
    height=dict(level=0.,lower=-35.,touch=80.,gentle=80.,continue_down=80.)[strategy]
    lift=s.path[:,list(MOTION).index("lift")]
    low,stop=s.plan.marks()[2:4]
    if strategy in ("gentle","continue_down"):
        # Split the last 620 micrometres off the original descent.
        # This prescribed path starts the feedback correction unchanged
        # in height, but reaches heavy loads at a lower speed.
        need(extra>=.505,"soft approach timing")
        lift+=(620.+hold_um+bias)*1.e-6*smooth(t/.32,5)-.00062*smooth((t-.32)/.37,5)
        land+=round(.37*FS)
        s.rule.update(weigh_at=start-1200,place_at=land,place_until=stop if strategy=="continue_down" else low)
    else:
        lift+=(height+bias)*1.e-6*smooth(t/.32,5)
        if strategy=="touch": s.rule.update(place_at=land,place_until=low)
    if fault in ("seized","cut"): s.sensors[fault]=start/FS
    elif fault=="sign": s.sensors["total_scale"]*=-1.
    else: need(not fault,"unknown fault")
    return s,start,land


def check(s,strategy="touch",bias=0.,fault="",extra=.135,hold_um=80.):
    s,start,land=prepare(s,strategy,bias,fault,extra,hold_um)
    g=s.run()
    return assess(s,start,land,g,strategy,bias,fault,extra)


def assess(s,start,land,g,strategy,bias,fault,extra):
    low,stop=s.plan.marks()[2:4]
    z=g.block
    x=witness(g,s)
    weight=s.block["mass"]*9.80665
    region=slice(land,low)
    terminal=slice(low-round(.010*FS),low)
    supported=min(z.floor[terminal])>0. and x["grounded"]
    clear=x["clear"] and not np.any(z.height[-1000:])
    guided="place_at" in s.rule
    delivered=(x["feasible"] and not x["premature"] and supported and clear
               and not z.place_fault[-1] and (not guided or bool(z.place_done[low-1]))
               and not np.any(z.height[low:stop]))
    peak=np.max(z.floor[start:stop])
    first=np.flatnonzero(z.floor[start:low]>0.)
    impulse=np.max(z.floor[start:low])/FS
    energy=z.ground_J[low-1]-z.ground_J[start-1]
    before=(abs(z.speed[start+first[0]-1]) if len(first) else None)
    span=round(.005*FS)
    net=max(np.convolve(z.floor[start:stop]-weight,np.ones(span)/span,mode="valid"))
    return rounded(dict(i=x["i"],seed=x["seed"],mass_g=s.block["mass"]*1000.,
        method=strategy,bias_um=bias,extra_ms=extra*1000.,fault=fault,
        mean_before_N=np.mean(z.shear_a[start-1000:start]+z.shear_b[start-1000:start]),
        final_um=(z.lift[low-1])*1.e6,trim_um=z.place_m[low-1]*1.e6,
        sensing_fault=int(z.place_fault[-1]),inferred=int(z.place_done[low-1]),
        no_table=int(not supported),false_positive=int(z.place_done[low-1] and not supported),
        arrival_mm_s=before*1.e3 if before is not None else None,
        landing_uJ=energy*1.e6,impulse_mNs=impulse*1.e3,excess5_N=net,
        opening_N=np.mean(z.floor[terminal]),min_table_N=min(z.floor[terminal]),
        weight_error_gf=(np.mean(z.floor[terminal])-weight)/GF,
        end_weight_N=z.place_weight[low],unloaded_gf=np.mean(z.floor[region])/GF,
        frame_N=peak,press_N=peak-weight,
        at_rest_mm=1.e3*max(z.height[terminal]),bounce_um=1.e6*max(z.height[low:stop]),
        grounded=x["grounded"],cleared=int(clear),step_lift=x["lift"],
        completed=int(delivered),return_ms=((first[0]-(land-start))*1000./FS if len(first) else None)),9)


def summary(rows):
    x=rows[0]
    def total(k): return sum(y[k] for y in rows)
    def top(k):
        a=[y[k] for y in rows if y[k]!=None]
        return max(a,default=None)
    return rounded(dict(seed=x["seed"],method=x["method"],bias_um=x["bias_um"],
        fault=x["fault"],extra_ms=x["extra_ms"],n=len(rows),lifted=total("step_lift"),
        contact=len(rows)-total("no_table"),inferred=total("inferred"),
        faulted=total("sensing_fault"),false_positive=total("false_positive"),
        open=total("cleared"),complete=total("completed"),
        speed_mm_s=top("arrival_mm_s"),impact_uJ=top("landing_uJ"),impulse_mNs=top("impulse_mNs"),
        max5_N=top("excess5_N"),bounce_um=top("bounce_um"),
        weight_min_gf=min(r["weight_error_gf"] for r in rows),
        weight_max_gf=top("weight_error_gf"),highest_mm=top("at_rest_mm"),
        trim_um=max(abs(y["trim_um"]) for y in rows)),8)


def main(record):
    data=[]
    table=[]
    for seed in (NEW,6065657):
        base=[carry(i,seed) for i in range(18)]
        variants=[("level",0,""),("touch",0,""),("gentle",0,""),
                  ("continue_down",0,""),("continue_down",60,""),("continue_down",-60,"")]
        if seed==NEW:
            variants.extend((("lower",0,""),("continue_down",200,""),
                ("continue_down",0,"cut"),("continue_down",0,"seized")))
        else:
            variants=[x for x in variants if x[0] in ("level","continue_down")]
        for name,bias,fault in variants:
            rows=[check(s,name,bias,fault,extra=.505 if name in ("gentle","continue_down") else .135)
                  for s in (base if not fault else base[:5])]
            r=summary(rows)
            print(seed,name,bias,fault,*(r[k] for k in ("lifted","contact","inferred","faulted",
                 "complete","speed_mm_s","impact_uJ","max5_N","bounce_um")),flush=True)
            table.append(r)
            data+=rows
        del base
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"setdown_all.csv").write_text(tab(data))
    save(EVIDENCE/"setdown.csv",tab(table),record)


def higher(record):
    full=[]
    rows=[]
    # Start 80 um higher than the previous approach. Allow another 55 ms
    # for a light load to descend. Test on different hands and inclines.
    for seed in (NEW,6132161):
        batch=[carry(i,seed) for i in range(18)]
        for bias in (-60.,0.,60.):
            cases=[check(s,"continue_down",bias,extra=.56,hold_um=160.) for s in batch]
            full+=cases
            row=summary(cases)|dict(hold_um=160.)
            rows.append(row)
            print(seed,bias,*(row[k] for k in ("contact","inferred","faulted","complete",
                  "speed_mm_s","impact_uJ","max5_N","bounce_um")),flush=True)
        del batch
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"setdown_high_all.csv").write_text(tab(full))
    save(EVIDENCE/"setdown_high.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--higher",action="store_true")
    opt=p.parse_args()
    (higher if opt.higher else main)(opt.record)
