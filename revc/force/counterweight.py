"""Add static tool weight and intentional guide preload to the same arm."""
from dataclasses import dataclass,replace
from functools import lru_cache
from pathlib import Path
import ctypes as ct
import numpy as np

from .. import native
from ..held import need,digest,data_hash,canonical
from . import OUT,EVIDENCE,GF
from . import mounted as m,mount_flight as f
from .reference import rounded
from . import stylus as s
from ..baseline import tab,save


@dataclass(frozen=True)
class Return(m.Fixture):
    trim:float=0.
    shunt:float=0.

    def line(self):
        base=super().line()
        x=s.line(self.head,self.regulator)
        need(base.count(x)==1 and np.isfinite(self.trim+self.shunt),"counterweight inputs")
        return base.replace(x,x+control(self))


def control(t):
    return f" {t.trim} {t.shunt}"


def apply(t,added=0.,shunt=0.,weight=True,trim=None):
    # The original gravity moment already includes the full tool at the
    # housing. Add only potential energy due to *relative* displacement.
    # For an upright tool use the sagged disk as spring origin. The wall
    # coordinate and backing travel are measured from this equilibrium.
    # The bridge is tared here as a separate, unloaded operation. Its
    # residual offset, scale drift, acceleration and noise are still live.
    h=t.head
    g=1000.*GF if weight else 0.
    load=(h.carrier+h.disk)*g+added
    if trim is None:trim=load
    return Return(**vars(replace(t,head=replace(h,bias=h.bias+load))),
                  trim=trim,shunt=shunt)


def adapt(wd):
    dst=wd/"force/wrist"
    (dst/"return.hpp").write_bytes((s.HD/"return.hpp").read_bytes())
    m.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
        ('#include "direction.hpp"','#include "return.hpp"'),
        ("    Servo servo{};","    Return servo{};"),
        ("        out.wire_A=i;", """        // A passive circuit replaces the active drive. The extra
        // resistance absorbs energy too and is counted under coil losses.
        if(guard.denied==j)p.ohm+=servo.shunt;
        out.wire_A=i;"""))


def install(wd):
    m.install(wd)
    adapt(wd)


@lru_cache(maxsize=1)
def mount():
    wd=OUT/"counterweight_kit"
    dst=wd/"force/wrist"
    dst.mkdir(parents=True,exist_ok=True)
    (wd/"m4").mkdir(exist_ok=True)
    (wd/"plant").mkdir(exist_ok=True)
    cell=wd/"plant/loadcell.hpp"
    cell.write_bytes((s.HD.parents[1]/"plant/loadcell.hpp").read_bytes())
    for name in (*s.PARTS,"stand.cpp"):(dst/name).write_bytes((s.HD/name).read_bytes())
    adapt(wd)
    inputs=[dst/x for x in (*s.PARTS,"return.hpp")]+[cell]
    file,info=native.compile_native("counterweight",dst/"stand.cpp",inputs,("-shared","-fPIC"))
    op=ct.CDLL(str(file)).stand
    reference=s.stand()[0]
    op.argtypes=reference.argtypes
    op.restype=reference.restype
    return op,info


def replay(t,base,trip=-1,steps=48):
    # Prescribed motion from an earlier coupled run. A useful screen
    # before restoring the actual interaction with the moving arm.
    pressure,fault=t.path()
    if trip>=0:fault[trip:]=7
    trajectory=(np.r_[0.,base["base"]],np.r_[0.,base["base_w"]])
    a=s.frames(t.head,pressure,housing=trajectory,fault=fault)
    op=mount()[0]
    y=np.empty((t.frames,len(s.READ)))
    why=ct.create_string_buffer(192)
    settings=s.line(t.head,t.regulator)+control(t)
    rc=op(settings.encode(),t.frames,steps,a,len(a),len(s.READ),y,why,len(why))
    need(not rc and np.all(np.isfinite(y)),"motion replay "+why.value.decode())
    return dict(zip(s.READ,y.T,strict=True))


def stats(t,z):
    event=int(z["trip"][-1])
    imax=int(np.argmax(z["peak"]))
    at=max(0,event-1)
    sel=slice(at,None)
    contact=np.flatnonzero(z["peak"]>0.)
    hit=int(contact[0]) if len(contact) else -1
    p=t.head
    current=max(z["max_i"][sel])
    rows=slice(t.segments[0][0]+t.segments[1][0]-360,t.segments[0][0]+t.segments[1][0])
    return rounded(dict(preload_N=t.head.bias,trim_N=t.trim,shunt_ohm=t.shunt,
        free_mm=-p.bias*1000./p.centre,
        off_ms=.05*event if event>=0 else None,
        impact_ms=.05*hit if hit>=0 else None,crest_ms=.05*imax,
        max_gf=max(z["peak"])/GF,raw_gf=max(z["peak_cell"])/GF,
        last_gf=max(z["peak"][-360:])/GF,first_gf=np.mean(z["force"][rows])/GF,
        clearance_um=min(z["level"]-z["face"])*1.e6,over_um=max(z["limit"])*1.e6,
        deepest_mm=max(z["travel"])*1000.,tail_mm=z["relative"][-1]*1000.,
        off_speed_mm_s=z["base_w"][at]*1000.,off_gap_mm=1000.*(p.level-z["face"][at]),
        start_x_mm=1000.*z["relative"][at],farthest_mm=1000.*max(z["base"]-p.level),
        hold_A=np.sqrt(np.mean(z["current"][rows]**2)),hold_mW=p.ohm*1.e3*np.mean(z["current"][rows]**2),
        hot_mJ=z["copper"][-1]*1000.,inductive_V=current*t.shunt if event>=0 else None,
        coil_A=max(z["max_i"]),status=int(z["reason"][-1]),
        earliest=int(z["arrived"][-1]),max_back_um=max(z["heavy"])*1.e6))


def variant(gap=.2,k=120.,d=3.5,park=2.55,load=.318,open_speed=.085,
            shunt=0.,nominal=None,**ch):
    t=f.staged(gap=gap,**ch)
    return apply(replace(t,head=replace(t.head,centre=k,viscous=d),
              regulator=replace(t.regulator,suspension=k,clear=-park*.001,retract_speed=open_speed)),
              load-.01605*9.80665,shunt,trim=nominal)


def plan():
    # Test preload, parking and damping separately. Gap and sweep refer
    # to the same nominal target even where a monitor vetoes the approach.
    for kwargs in (dict(clearance=.12),{}):
        yield "balance",apply(f.staged(**kwargs),weight=False)
        yield "gravity",apply(f.staged(**kwargs))
        yield "preload",apply(f.staged(**kwargs),added=.318-.01605*9.80665)
        yield "damped",apply(f.staged(h=s.Head(viscous=3.5),**kwargs),
                            added=.318-.01605*9.80665)
        yield "park",variant(d=1.4,**kwargs)
        yield "together",variant(**kwargs)
    for values in (dict(steps=2),dict(shunt=36.),dict(load=.75),dict(park=1.55),
                   dict(load=.285,d=2.8,nominal=.318),dict(k=190.,load=.51)):
        yield "other",variant(clearance=.12,**values)
    for gap in (.08,.35):
        yield "distance",variant(gap,clearance=.12)
    for angle in (.08,.1,.11,.115,.125,.13,.14,.16,.20):
        yield "play",variant(clearance=angle)
    for when in (90,102,110,115,120,122,124,126,128,130,132,135,140,145,150,155,160,170,190,235,285):
        yield "expired",replace(variant(),kind="expired",when=when*20)


def parameters(t):
    return dict(wall_mm=(t.head.level-m.PLACE)*1000.,gear_deg=t.spec.clearance,depth_mm=-t.regulator.clear*1000.,
             damping=t.head.viscous,k=t.head.centre,frames=t.frames,refine=t.spec.steps,
             scenario=t.kind,loss_ms=.05*t.when if t.kind=="expired" else None)


def standard(t,data,z):
    a=m.score(t,data,z)
    r=stats(t,z)
    return rounded(dict(**parameters(t),**r,**a,lifted=f.accepted(t,a,z)))


def evaluate(tests,title,record,adaptation=install,score=standard,extra=None):
    storage=OUT/title
    storage.mkdir(exist_ok=True,parents=True)
    rows=[]
    logs=[]
    with m.p.fixture(adaptation) as (wd,tool,info):
        meta=m.build(wd,info)|dict(model=digest(Path(__file__)),cases=logs,
               code=digest(wd/"force/wrist/return.hpp"),placement=digest(Path(f.__file__)))
        if extra:meta.update(extra(wd))
        for i,(label,t) in enumerate(tests):
            data,z,receipt=m.packet(wd,tool,t)
            result=score(t,data,z)
            a=m.capture(data,z)
            np.savez_compressed(storage/f"{i}.npz",**a)
            logs.append(dict(case=i,group=label,stimulus=data_hash(t.line().encode()),
                        result=receipt,signals={k:data_hash(v.tobytes()) for k,v in a.items()}))
            rows.append(dict(case=i,group=label,**result))
            print(i,label,*[result.get(k) for k in ("touch","arrived","arm_off","off_ms","max_gf",
                    "clearance_um","deepest_mm","hold_mW","step_error_gf","lifted")],flush=True)
    save(EVIDENCE/(title+".csv"),tab(rows),record)
    save(EVIDENCE/(title+".json"),canonical(meta),record)


def replay_grid():
    for added in (0.,.08,.12,.16,.20,.32,.45,.6):
        for shunt in (0.,6.,36.):
            yield "bias",apply(f.staged(clearance=.12),added=added,shunt=shunt)
    for k in (120.,190.,260.,340.):
        for d in (1.4,2.5,3.5,5.):
            for park in (1.5,2.4):
                yield "spring",variant(k=k,d=d,park=park,load=.00265*k,open_speed=.035,clearance=.12)
    for n,(label,t) in enumerate(plan()):
        if n<6:yield label,t


def screen(record):
    import json
    init=OUT/"mount_flight/23.npz"
    with np.load(init) as data:
        keys=("base","base_w","trip")
        base={k:data[k] for k in keys}
    expected=json.loads((EVIDENCE/"mount_flight.json").read_text())["cases"][23]
    need(all(data_hash(base[k].tobytes())==expected["signals"][k] for k in keys),"base has changed")
    logs=[]
    rows=[]
    cut=int(base["trip"][-1])
    need(cut==2563,"trip index")
    for i,(label,t) in enumerate(replay_grid()):
        z=replay(t,base,cut)
        audit=s.inspect(t.head,z)
        logs.append(dict(series=data_hash(np.array(list(z.values())).tobytes()),
                    test=data_hash(t.line().encode())))
        rows.append(rounded(dict(case=i,group=label,**parameters(t),**stats(t,z),**audit)))
    meta=dict(build=mount()[1],trace=expected,model=digest(Path(__file__)),cases=logs)
    save(EVIDENCE/"return_screen.csv",tab(rows),record)
    save(EVIDENCE/"return_screen.json",canonical(meta),record)


if __name__=="__main__":
    import argparse
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--record",action="store_true")
    opt=arg.parse_args()
    screen(opt.record)
    evaluate(plan(),"counterweight",opt.record)
