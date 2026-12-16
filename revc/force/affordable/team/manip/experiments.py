"""Short falsification sweeps on the manip model (development population).

python3 -B -m revc.force.affordable.team.manip.experiments <name>
Writes revc/out/affordable/team/manip/exp_<name>.csv with success counts and
retention against the stored dev96 reference results.
"""
import sys, pickle
from dataclasses import replace
import numpy as np
from .model import objects
from . import families as F
from .fingers import VARIANTS, CHEAP_FORCE
from .score import OUT

N = 96
V = VARIANTS


def sweeps(name):
    g = V["gm28_pad"]
    if name == "f8_noise":
        for rms in (.001, .002, .0036, .005, .010, .020):
            for pad in (.00157, .0008, .0004):
                yield f"gm28 rms={rms*1e3:.1f}mN pad={pad*1e3:.2f}mm", replace(g, force_rms=rms, pad=pad), (8,)
        for pad in (.0008, .0004):
            yield f"ref pad={pad*1e3:.2f}mm", replace(V["ref"], pad=pad), (8,)
    elif name == "f8_onset":
        for on in (.001, .002, .005, .010):
            F.ONSET = on
            yield f"ref onset={on*1e3:.0f}mN", V["ref"], (8,)
            yield f"gm28 5mN onset={on*1e3:.0f}mN", replace(g, force_rms=.005), (8,)
        F.ONSET = .002
    elif name == "f9_tilt":
        for c in (0., .15, .27, .40, .58):
            yield f"gm28_pad tilt={c}", replace(V["gm28_tilt"], tilt=c), (6, 9)
            yield f"gm28_sl current tilt={c}", replace(V["gm28_sl"], tilt=c, release="current"), (6, 9)
        for c in (.27, .58):
            yield f"hpcb_gear tilt={c}", replace(V["hpcb_gear"], tilt=c, release="reading"), (6, 9)
    elif name == "f6_gear":
        h = V["hpcb_gear"]
        for ki, ramp, db in ((30., 60., 0.), (10., 60., 0.), (30., 20., 0.), (10., 20., .2),
                             (5., 10., .3), (0., 20., 0.)):
            yield f"hpcb_gear ki={ki} ramp={ramp} db={db}", replace(h, ki=ki, ramp=ramp, deadband=db), (6, 7)
            yield f"hpcb_sea ki={ki} ramp={ramp} db={db}", replace(V["hpcb_sea"], ki=ki, ramp=ramp, deadband=db), (6, 7)
    elif name == "robust":
        for kc in (.02, .05, .10):
            yield f"gm28_sl k_cal={kc}", replace(V["gm28_sl"], k_cal=kc), (6, 7)
        for fr in (.02, .05, .10, .20):
            yield f"cand_gimbal gain_rms={fr}", replace(V["cand_gimbal"], force_gain=fr), (6, 7, 9)
        for d in (1, 2, 3, 4):
            pass
    elif name == "f7_drop":
        for drop in (.70, .55, .40):
            for v in ("ref", "ref_fixed", "cand_gimbal", "gm28_skin"):
                yield f"{v} drop_to={drop}", (V[v], drop), (7,)
    elif name == "relax":
        for g in (0., .1, .3):
            for v in ("cand_gimbal", "cand_gimbal_rate", "ref"):
                yield f"{v} relax_g={g}", (V[v], dict(relax_g=g)), (6, 9)
    elif name == "f8_rate":
        c = V["cand_gimbal_soft2"]
        for per in (1, 2, 4, 8, 13):
            for rms in (.001, .002):
                yield f"soft contact rms={rms*1e3:.0f}mN period={per}ms", replace(c, period_ms=per, force_rms=rms), (8,)
    elif name == "vib":
        for amp in (0., .00005, .0001, .0002):
            for v in ("ref", "lead_tilt", "cand_gimbal_soft2"):
                yield f"{v} vib={amp*1e3:.2f}mm@12Hz", (V[v], dict(vib=amp)), (9,)
    elif name == "sensorless8":
        for thr in (.12, .08, .05, .03, .02):
            for v in ("gm28_sl", "cand_gm28_sl"):
                yield f"{v} effort_thr={thr}", replace(V[v], effort_thr=thr), (8,)
    elif name == "f7_grip":
        for grip in (3., 4., 5., 5.5):
            yield f"gm28_sl grip={grip}", replace(V["gm28_sl"], grip=grip), (6, 7)
        for mf in (.2, .3, .4):
            yield f"ref mu_floor={mf}", replace(V["ref"], mu_floor=mf), (6, 7)


def main():
    name = sys.argv[1]
    lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 999)
    o = objects(N)
    ref = pickle.loads((OUT / "dev96_final" / "ref.pkl").read_bytes())
    rows = []
    for j, (label, f, fams) in enumerate(sweeps(name)):
        if not lo <= j < hi: continue
        row = dict(label=label)
        drop = None; oo = o
        if isinstance(f, tuple):
            f, drop = f
            if isinstance(drop, dict) and "vib" in drop:
                F.VIB = (drop["vib"], 12.); drop = None
            elif isinstance(drop, dict):
                oo = dict(o); rg = np.random.default_rng(5)
                oo["relax_g"] = np.full((len(o["m"]), 2), drop["relax_g"])
                oo["relax_tau"] = rg.uniform(.1, 1.5, (len(o["m"]), 1)) * np.ones((1, 2))
                if drop["relax_g"] == 0: oo.pop("relax_g"); oo.pop("relax_tau")
                drop = None
        for k in fams:
            r = F.SCORERS[k](f, oo) if drop is None else F.score7(f, oo, drop=drop)
            a = r["success"]; rs = ref[k]["success"]
            row[f"F{k}"] = int(a.sum())
            row[f"F{k}_ret"] = round(float((a & rs).sum() / max(rs.sum(), 1)), 3)
            for key in ("latency_ms", "peak_N", "impact_delayed", "slide_mm"):
                if key in r:
                    x = np.asarray(r[key], float); x = x[np.isfinite(x)]
                    if len(x): row[f"F{k}_{key}_med"] = round(float(np.median(x)), 3)
            for key in ("nominal_pass", "delayed_pass", "open_pass", "obstruct_pass", "false_alarm", "height_ok"):
                if key in r: row[f"F{k}_{key}"] = int(np.sum(r[key]))
        print(row, flush=True); rows.append(row)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    suffix = "" if len(sys.argv) <= 3 else f"_{lo}"
    with open(OUT / f"exp_{name}{suffix}.csv", "w") as fh:
        fh.write(",".join(keys) + "\n")
        for r in rows: fh.write(",".join(str(r.get(k, "")) for k in keys) + "\n")


if __name__ == "__main__":
    main()
