"""Tier-100 candidates on the frozen snapshot engine (simulation only).

Every design here is built from the FROZEN final candidate code (team/final,
imported read-only) plus a stated parameter change. All use the frozen 'sim'
snapshot (learn relax=1 law), the Phidgets-like cell (candidates.CELL), the
declared free-air tare and the frozen plant conditions (candidates.condition_world).
The reference is candidates.reference on the frozen bench (lab.engine).

Populations (information rule): 'development' for design and screening,
'transfer' indices >= 160 for out-of-sample checks (0-159 used by others).
The final population (seed 862481500) is never touched.

Usage (heavy; through the queue, single process, no pools):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.tier100.sim \
      <tag> <pop> <start> <n> <cond,cond> <design,design|all>
Writes revc/out/affordable/team/tier100/<tag>_rows.csv and <tag>_report.json.
"""
from __future__ import annotations
import json, sys, time
from pathlib import Path
from ... import jobs as J
from ..common import save_csv
from ...spring import cable
from ..final import candidates as K, drives as D, evaluate as E

OUT = Path(__file__).resolve().parents[5] / "revc/out/affordable/team/tier100"
FINAL_SEED = 862481500


def priced_mech(q):
    """P_priced's mechanics (frozen candidates.py): linear 2 kN/m catalogue series
    spring and 60 N/m crossed-strip steel flexure pivot, no output friction."""
    q = cable(q, K.SPRING_K, 0.)
    return q.modify(world=dict(guide_k=K.PIVOT_K, output_dry=0.), law=dict(guide=K.PIVOT_K))


def drive(name, dither_N, counts=None, mech=True, cell=None):
    """make(case, condition) for a catalogue drive with dither (N at contact),
    optional motor-shaft encoder counts, optional priced mechanics, cell, tare, relax=1."""
    def make(case, condition="bench"):
        q = D.make(case, name, motor_counts=counts, after=K.dith(case, name, dither_N))
        q = q.modify(rig=cell or K.CELL)   # cell set before the tare, as in candidates.py
        if mech:
            q = priced_mech(q)
        return K._finish(q, condition, "sim", K.RELAX)
    make.__name__ = f"{name}_{dither_N:g}N_{counts or 'stock'}_{'priced' if mech else 'refmech'}"
    return make


DESIGNS = {
    # frozen C_fit0483 (reference cable/hinge mechanics), unchanged
    "F0_fit0483_frozen": K.C_fit0483,
    # FIT0483 + 12-bit motor-shaft encoder + P_priced mechanics, frozen 10 N dither
    "F1_fit0483_priced": drive("micro", 10., 4096),
    # same, dither 13.5 N (= 10 N x 1.35, sized to keep the frozen dither/band ratio at wear x1.35)
    "F2_fit0483_priced_d13p5": drive("micro", 13.5, 4096),
    # FIT0483 stock encoder (no retrofit), priced mechanics, 10 N dither (econ micro_lean)
    "F3_fit0483_stock_priced": drive("micro", 10., None),
    # 2204 gimbal (motors' gm22 model) + 12-bit AS5600-class encoder, drum direct, priced mechanics, 0.3 N dither
    "G22_2204_priced": drive("gm22", .3, None),
    # Pololu-150:1-class gearmotor (hpcb model; proxy for the $6.99 Waveshare N20 150:1) stock encoder
    "H150_stock_priced": drive("hpcb", 10., None),
    # same with a retrofitted 12-bit motor-shaft encoder
    "H150_enc_priced": drive("hpcb", 10., 4096),
}

# Commodity 1 kg bar cell: HTC-Sensor TAL220F datasheet (docs/datasheets/tal220/TAL220F.pdf,
# p.1, 1 kg column): hysteresis +-0.05 %FS, creep +-0.1 %FS/30 min, output 1.0 +-0.15 mV/V.
# Hysteresis half width 0.0005 x 1 kg x 9.80665 = 0.0049 N (calculation), modelled as the
# rig 'memory' field exactly as candidates.CELL models the Phidgets 3132 (0.00195 N).
# Creep is NOT added (bench creep stays at its bridge value; a 30 min spec says little
# about a 1-2 s task). Gain residual after the station kept at +0.5 % (beta 1.005).
COMMODITY_CELL = dict(memory=.0049, beta=1.005)


DESIGNS["F4_fit0483_priced_commodity_cell"] = drive("micro", 10., 4096, cell=COMMODITY_CELL)
DESIGNS["F5_fit0483_priced_d13p5_commodity_cell"] = drive("micro", 13.5, 4096, cell=COMMODITY_CELL)


def plain_pivot(make, dry=.44):
    """Remove the $1.50 steel flexure pivot: a plain printed pin pivot instead.
    Modelled as candidate-only output friction 'dry' N at the pad: 0.44 N is mech's
    calculation for a plain printed bushing (MECH.md section G: assumed mu 0.25, 1.5 mm
    pin, ~41 N radial load, 35 mm lever; no measurement). The 4 mN ball-bearing figure
    does not apply: two MR126 bearings cost $7 against the $1.50 flexure. Return
    stiffness: the frozen bench default (guide_k 50 N/m, controller told 50). Applied
    after the tare (free-air tare reads zero force either way)."""
    def m(case, condition="bench"):
        q, eng = make(case, condition)
        return q.modify(world=dict(output_dry=dry, guide_k=50.), law=dict(guide=50.)), eng
    return m


DESIGNS["F6_fit0483_priced_plain_pivot"] = plain_pivot(DESIGNS["F1_fit0483_priced"])

DESIGNS["H150_enc_priced_commodity_cell"] = drive("hpcb", 10., 4096, cell=COMMODITY_CELL)


def waveshare_bound(dither_ratio=1.5):
    """Waveshare DCGM-N20-12V-EN-200RPM (page read 2026-12-16): 12 V, 1:150, 200 rpm,
    no-load <= 0.1 A, stall >= 1.2 kg cm at <= 1.1 A. Calculation: R ~ 12/1.1 = 10.9 ohm,
    output kt ~ (12 - 0.1 x 10.9)/(200 rpm) = 0.521 N m/A, ideal stall torque 0.521 x 1.0 =
    0.521 N m, listed >= 0.118 N m -> gear efficiency >= 0.23 (a LOWER BOUND only).
    Worst case on the hpcb model: per_load = 1/0.23 - 1 = 3.35, dry x (0.1/0.066) = 1.52,
    controller calibrated to it (catalogue convention), dither = 1.5 x band at 4.5 N
    (H150's 10 N is 1.52 x its 6.57 N band)."""
    def make(case, condition="bench"):
        q0 = D.make(case, "hpcb", motor_counts=4096)
        w = dict(dry=q0.world["dry"] * .1 / .066, per_load=1 / .23 - 1)
        band = w["dry"] + w["per_load"] * 4.5
        q = D.make(case, "hpcb", motor_counts=4096, world=w,
                   after=K.dith(case, "hpcb", dither_ratio * band))
        q = priced_mech(q.modify(rig=K.CELL))
        return K._finish(q, condition, "sim", K.RELAX)
    return make


DESIGNS["H150_enc_waveshare_worst"] = waveshare_bound()

DESIGNS["N4_H150_enc_cc_pin"] = plain_pivot(DESIGNS["H150_enc_priced_commodity_cell"])


def indices(pop, start, n):
    if pop == "transfer" and start < 160:
        raise SystemExit("transfer indices 0-159 are spent; use >= 160")
    if pop not in ("development", "train", "tune", "transfer"):
        raise SystemExit("population not allowed: " + pop)
    return list(range(start, start + n))


def score(seed, i, local, design, make, condition):
    case = J.sample(seed, i)
    rows = []
    try:
        q, engine = make(case, condition)
        err0 = ""
    except Exception as e:
        q, engine, err0 = None, None, "build: " + str(e)[:110]
    for k in E.FAMILIES:
        r, err = {}, err0
        if not err:
            try:
                r = E._result(q, k, engine)
            except Exception as e:
                err = str(e)[:120]
        rows.append(dict(design=design, condition=condition, device=local, index=i,
                         material=case.material, family=k,
                         success=int(r.get("success", 0)) if not err else 0,
                         exception=err, trip=r.get("trip", ""), peak_N=r.get("peak_N", "")))
    return rows


def run(tag, pop, start, n, conds, names):
    seed = J.POP[pop]
    assert seed != FINAL_SEED
    idx = indices(pop, start, n)
    t0 = time.time()
    rows = []
    ref_conds = sorted({c if K.condition_world(K.lab.reference(J.sample(seed, 0)), c, "reference")
                        else "bench" for c in conds}, key=K.CONDITIONS.index)
    for c in ref_conds:
        for loc, i in enumerate(idx):
            rows += score(seed, i, loc, "reference", K.reference, c)
    for c in conds:
        if c not in ref_conds:
            rows += [dict(r, condition=c) for r in rows
                     if r["design"] == "reference" and r["condition"] == "bench"]
    for d in names:
        for c in conds:
            for loc, i in enumerate(idx):
                rows += score(seed, i, loc, d, DESIGNS[d], c)
        print(f"{d} done {time.time() - t0:.0f} s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    save_csv(OUT / f"{tag}_rows.csv", rows)
    rep = [E.compare(rows, d, c, len(idx)) for d in names for c in conds]
    meta = dict(tag=tag, pop=pop, start=start, n=n, seconds=round(time.time() - t0),
                label="simulation", results=rep)
    (OUT / f"{tag}_report.json").write_text(json.dumps(meta, indent=1, default=float))
    for r in rep:
        print(f"{r['design']:26s} {r['condition']:8s} mean={r['mean']:.3f} "
              f"ci=[{r['ci95'][0]:.3f},{r['ci95'][1]:.3f}] {r['verdict'][:12]} exc={r['exceptions']} "
              + " ".join(f"F{k}:{v['retained']:.2f}({v['alt_successes']}/{v['ref_successes']})"
                         for k, v in r["families"].items()), flush=True)
    return rows, rep


if __name__ == "__main__":
    tag, pop, start, n, conds, names = sys.argv[1:7]
    names = list(DESIGNS) if names == "all" else names.split(",")
    run(tag, pop, int(start), int(n), conds.split(","), names)
