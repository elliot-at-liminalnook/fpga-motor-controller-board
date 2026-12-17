"""Run the frozen primary P_priced and embed2 variants on the six bench families.

What it does: builds P_priced exactly as team/final/candidates.py does (read-only
import), moves the profile onto the embed2 snapshot (team/embed2/sim, a copy of
team/final/sim with OFF-by-default fields), applies one ARM's law changes, and
grades families 1, 2, 3, 4, 5, 10 with the frozen graders (jobs.grade,
jobs.adjustments). For every run it also records diagnostics from the traces:
predictor feed-forward peak, guard trips, dither-on fraction and dither copper
power. The reference ($805.02 hinge, frozen lab.engine) is graded alongside so
retention can be formed on the same devices.

Populations: development / tune / train for design; transfer indices >= 160
only for out-of-sample checks (0-159 are spent). Never the final seed.

Usage (light <= 120 s, or heavy through team/q):
  python3 -B -m revc.force.affordable.team.embed2.evalx POP START N ARM[,ARM...] [TAG]
Writes revc/out/affordable/team/embed2/runs/<TAG>_<POP>_<START>_<N>.csv
"""
from __future__ import annotations
import csv, os, sys, time
import numpy as np
from ... import jobs as J
from ..final import candidates as K
from ..final import bench as FB
from . import bench as B

FAMILIES = (1, 2, 3, 4, 5, 10)
GF = 0.00980665
R_COPPER = 4.0   # ohm, N20 6 V HPCB: 6 V / 1.5 A stall (team/final/drives.py, Pololu table)

ARMS = {
    "frozen": {},                                  # P_priced as frozen (relax=1, double fit)
    "off": dict(relax=0.),                         # plain mode 4 (fallback target)
    # (1) MCU forms of the predictor
    "f32_12_4k": dict(rx_impl=1., rx_grid=12., rx_dec=1.),
    "f32_12_1k": dict(rx_impl=1., rx_grid=12., rx_dec=4.),
    "f32_6_1k": dict(rx_impl=1., rx_grid=6., rx_dec=4.),
    "f32_4_1k": dict(rx_impl=1., rx_grid=4., rx_dec=4.),
    "f32_3_500": dict(rx_impl=1., rx_grid=3., rx_dec=8.),
    # (2) faults, frozen clamp 2 mm/s, no guard / guard
    "flip": dict(rx_fault=1., rx_fault_k=-1.),
    "x20": dict(rx_fault=1., rx_fault_k=20.),
    "xm20": dict(rx_fault=1., rx_fault_k=-20.),
    "nan": dict(rx_fault=2.),
    "slip_p5": dict(rx_fault=3., rx_fault_v=.005),
    "slip_m5": dict(rx_fault=3., rx_fault_v=-.005),
    "tau5_x5": dict(rx_fault=4., rx_fault_k=5.),
    # (2) the same with the clamp removed (relax_max 1 m/s): what the clamp buys
    "x20_noclamp": dict(rx_fault=1., rx_fault_k=20., relax_max=1.),
    "xm20_noclamp": dict(rx_fault=1., rx_fault_k=-20., relax_max=1.),
    "slip_p5_noclamp": dict(rx_fault=3., rx_fault_v=.005, relax_max=1.),
    # (3) dither duty cycling
    "dg_0.05": dict(dg_on=1., dg_hold=.05),
    "dg_0.1": dict(dg_on=1., dg_hold=.1),
    "dg_0.3": dict(dg_on=1., dg_hold=.3),
    "dg_1.0": dict(dg_on=1., dg_hold=1.),
    "nodither": dict(dither=0.),
    # added 19:06 (second build): constant wrong output and ramped dither gate
    "const_p2": dict(rx_fault=5., rx_fault_v=.002),
    "const_m2": dict(rx_fault=5., rx_fault_v=-.002),
    "dg_0.1r0.3": dict(dg_on=1., dg_hold=.1, dg_ramp=.3),
    "dg_0.1r1.0": dict(dg_on=1., dg_hold=.1, dg_ramp=1.),
    "dg_0.3r0.5": dict(dg_on=1., dg_hold=.3, dg_ramp=.5),
}
GUARD = dict(rx_guard=1., rx_gerr=.02, rx_gtime=.005)
for _k in [k for k in ARMS if k.startswith(("flip", "x20", "xm20", "nan", "slip", "tau5", "const"))]:
    ARMS[_k + "+g"] = ARMS[_k] | GUARD
ARMS["frozen+g"] = GUARD
# rx_guard 2 (added 19:24): also reject a fit whose first prediction exceeds the clamp
GUARD2 = GUARD | dict(rx_guard=2.)
for _k in ("flip", "x20", "xm20", "nan", "slip_p5", "slip_m5", "tau5_x5", "const_p2", "const_m2"):
    ARMS[_k + "+g2"] = ARMS[_k] | GUARD2
ARMS["frozen+g2"] = GUARD2
ARMS["f32_12_1k+g2"] = ARMS["f32_12_1k"] | GUARD2
# the full proposal (19:35): MCU form + guard 2 + dither held 0.1 s then ramped over 1.0 s
ARMS["proposal"] = ARMS["f32_12_1k"] | GUARD2 | dict(dg_on=1., dg_hold=.1, dg_ramp=1.)
ARMS["frozen+g3"] = dict(rx_guard=1., rx_gerr=.03, rx_gtime=.005)
ARMS["f32_12_1k+g"] = ARMS["f32_12_1k"] | GUARD
ARMS["f32_6_1k+g"] = ARMS["f32_6_1k"] | GUARD
ARMS["dg_0.3+g"] = ARMS["dg_0.3"] | GUARD


def pop_seed(pop):
    if pop == "final":
        raise SystemExit("final population is spent")
    return J.POP[pop]


COND = os.environ.get("EMBED2_COND", "bench")   # a team/final plant condition


def candidate(case, arm, condition=None):
    q, _ = K.P_priced(case, condition or COND)
    return B.from_final(q).modify(law=ARMS[arm])


def diag(y, target_min=.5):
    """Trace diagnostics (simulation readouts)."""
    ff = np.asarray(y.rx_ff)
    vib = np.asarray(y.dgate)
    on = np.abs(vib) > 1e-12
    return dict(ff_max_mm_s=1e3 * float(np.max(np.abs(ff))) if len(ff) else 0.,
                rx_off=int(np.max(y.rx_off) > 0),
                nonfinite=int(not np.all(np.isfinite(ff))),
                dither_on=float(np.mean(on)),
                dither_W=float(np.mean(vib ** 2)) * R_COPPER,
                peak_N=float(np.max(y.actual)))


def score(q, k, engine):
    if k == 3:
        ys = {s: engine(q, 3, s) for s in (0, 1, -1)}
        d = J.adjustments(ys)
        ds = [diag(y) for y in ys.values()]
        dd = {key: max(x[key] for x in ds) for key in ds[0]}
        dd["dither_on"] = float(np.mean([x["dither_on"] for x in ds]))
        dd["dither_W"] = float(np.mean([x["dither_W"] for x in ds]))
        return d, dd
    y = engine(q, k)
    return J.grade(k, y, q.device.gap), diag(y)


def run(pop, start, n, arms, tag="x", with_ref=True):
    seed = pop_seed(pop)
    if pop == "transfer" and start < 160:
        raise SystemExit("transfer indices 0-159 are spent; use >= 160")
    rows = []
    for i in range(start, start + n):
        case = J.sample(seed, i)
        designs = (["reference"] if with_ref else []) + list(arms)
        for a in designs:
            t0 = time.time()
            try:
                if a == "reference":
                    q, eng = K.reference(case, COND)
                else:
                    q, eng = candidate(case, a), B.engine
                err = ""
            except Exception as e:
                q, eng, err = None, None, "build: " + str(e)[:100]
            for k in FAMILIES:
                d, dd, e2 = {}, {}, err
                if not e2:
                    try:
                        if a == "reference":
                            d = (J.adjustments({s: eng(q, 3, s) for s in (0, 1, -1)}) if k == 3
                                 else J.grade(k, eng(q, k), q.device.gap))
                        else:
                            d, dd = score(q, k, eng)
                    except Exception as ex:
                        e2 = str(ex)[:120]
                rows.append(dict(pop=pop, device=i, material=case.material, arm=a, family=k,
                                 success=int(d.get("success", 0)) if not e2 else 0,
                                 exception=e2, peak_N=d.get("peak_N", dd.get("peak_N", "")),
                                 relative_gf=d.get("relative_gf", ""),
                                 **{kk: dd.get(kk, "") for kk in
                                    ("ff_max_mm_s", "rx_off", "nonfinite", "dither_on", "dither_W")},
                                 seconds=round(time.time() - t0, 2)))
    return rows


def write(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    pop, start, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    arms = sys.argv[4].split(",")
    tag = sys.argv[5] if len(sys.argv) > 5 else "x"
    for a in arms:
        if a not in ARMS:
            raise SystemExit("unknown arm " + a)
    rows = run(pop, start, n, arms, tag, with_ref="noref" not in tag)
    p = B.OUT / "runs" / f"{tag}_{pop}_{start}_{n}.csv"
    write(rows, p)
    print(p, len(rows))
