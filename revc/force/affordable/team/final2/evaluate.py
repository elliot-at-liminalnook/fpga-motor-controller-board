"""Score the freeze-v2 candidates against the reference on a never-seen population.

Mirrors team/final/evaluate.py (v1, imported read-only for grading, retention,
pair bootstrap and the protocol verdict, so both freezes grade identically):
  * Seed derived from the v2 freeze commit with a DIFFERENT derivation:
    sha256('final2-' + commit). Refuses if it equals the v1 seed 862481500 or
    any jobs.POP seed.
  * 128 pairs = 256 devices; devices 2i, 2i+1 form pair i; bootstrap by pair.
  * Reference on the frozen bench (lab.engine); candidates on the v1 snapshot.
  * Reported separately: per-family retention, mean, 95% CI, protocol verdict
    (MEETS / FAILS / INCONCLUSIVE / UNRESOLVED / INVALID), UNCONDITIONED counts,
    gains/losses, exceptions (never merged into task failures; any exception
    makes a verdict INVALID), trips, new peak hazards; calibration outcomes
    (self-test pick, breakaway fallback) per V2 device.
  * Families 6-9: manip_final2.py (reduced two-finger model).
What it does not do: tune anything, touch transfer devices or the v1 final
population, or show that any device is reliable to use (simulation only).

Usage (heavy, via the queue; see run_final2.sh):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.final2.evaluate --freeze <commit>
Pre-freeze checks (no commit needed):
  ... evaluate --check development:0:24 | choice:24:48
"""
from __future__ import annotations
import argparse, hashlib, json, subprocess, time
from collections import Counter
from pathlib import Path
import numpy as np
from .. import common as c
from ... import jobs as J
from ..final import bench as B, evaluate as E1, candidates as K1
from . import candidates as C

HERE = Path(__file__).resolve().parent
OUT = B.ROOT / "revc/out/affordable/team/final2"
FAMILIES = E1.FAMILIES
V1_SEED = 862481500
V2_DESIGNS = {"V2_priced": (C.n20_drive, True), "V2_priced_refface": (C.n20_drive, False),
              "V2_fit0483": (C.fit_drive, True)}


# Pre-freeze diagnosis arms (NOT candidates; investigator components on the same devices).
def D_face_only(case, condition="bench"):
    """team/face P_face('DRUM_DS30_CUSHION'): P_priced + face, no spread, no station."""
    return C.F.P_face(C.FACE, case, condition)


def D_fit_only(case, condition="bench"):
    """tier100 F1_fit0483_priced: FIT0483 + enc + 10 N + priced mechanics, no face/spread."""
    return K1._finish(C.priced_mech(C.fit_drive(case)), condition, "sim", K1.RELAX)


DIAG = dict(D_face_only=D_face_only, D_fit_only=D_fit_only)


def seed_from(commit):
    out = subprocess.check_output(["git", "rev-parse", commit], text=True).strip()
    h = int(hashlib.sha256(("final2-" + out).encode()).hexdigest(), 16)
    s = 1 + h % (2**30 - 2)
    if s == V1_SEED or s in J.POP.values():
        raise SystemExit("v2 seed collides with v1 or a working population")
    return out, s


def primary():
    for line in (HERE / "NOMINATION.md").read_text().splitlines():
        if line.startswith("PRIMARY:"):
            return line.split(":", 1)[1].strip()
    raise SystemExit("NOMINATION.md has no PRIMARY line; nominate before any final run")


def plan(kind):
    names = list(C.CANDIDATES)
    if kind == "full":
        return [(n, "bench") for n in names] + [("V2_priced", "wear135")]
    if kind == "check":
        return [(n, "bench") for n in names + list(DIAG)] + [("V2_priced", "wear135")]
    raise ValueError(kind)


def score_device(task):
    """One device, one design, one condition, six families. Exceptions are recorded."""
    seed, i, pos, design, condition = task
    case = J.sample(seed, i)
    info, build_err = {}, ""
    try:
        if design == "reference":
            q, engine = C.reference(case, condition)
        elif design in V2_DESIGNS:
            drv, face = V2_DESIGNS[design]
            q, engine, info = C.calibrated(case, condition, drv, face, want_info=True)
        else:
            q, engine = (C.CANDIDATES.get(design) or DIAG[design])(case, condition)
    except Exception as e:
        q, engine, build_err = None, None, "build: " + repr(e)[:110]
    rows = []
    for k in FAMILIES:
        r, err = {}, build_err
        if not err:
            try:
                r = E1._result(q, k, engine)
            except Exception as e:
                err = repr(e)[:120]
        rows.append(dict(design=design, condition=condition, device=pos, index=i,
                         material=case.material, family=k,
                         success=int(r.get("success", 0)) if not err else 0, exception=err,
                         trip=r.get("trip", ""), peak_N=r.get("peak_N", ""),
                         sel_pick=info.get("sel_pick", ""), bk_fallback=info.get("bk_fallback", "")))
    return rows


def evaluate(seed, idx, todo, out, boot=True, log=print):
    """Serial (no process pool, team rule). idx = list of device indices."""
    n = len(idx)
    tasks = [(seed, i, p, "reference", "bench") for p, i in enumerate(idx)]
    tasks += [(seed, i, p, d, cnd) for d, cnd in todo for p, i in enumerate(idx)]
    t0 = time.time(); rows = []
    for j, t in enumerate(tasks):
        rows += score_device(t)
        if j % 64 == 63:
            log(f"{j + 1}/{len(tasks)} device-runs {time.time() - t0:.0f} s", flush=True)
    log(f"{len(tasks)} device-runs in {time.time() - t0:.0f} s (serial)", flush=True)
    # The reference is unchanged by wear135 (v1 convention): alias its bench rows.
    for cnd in {cnd for _, cnd in todo} - {"bench"}:
        rows += [dict(r, condition=cnd) for r in rows if r["design"] == "reference" and r["condition"] == "bench"]
    out.mkdir(parents=True, exist_ok=True)
    c.save_csv(out / "rows.csv", rows)
    report = []
    for d, cnd in todo:
        r = E1.compare(rows, d, cnd, n, boot)
        sel = [x for x in rows if x["design"] == d and x["condition"] == cnd and x["family"] == 1]
        if d in V2_DESIGNS:
            r["calibration"] = dict(sel_pick=dict(Counter(x["sel_pick"] for x in sel)),
                                    breakaway_fallbacks=int(sum(int(x["bk_fallback"] or 0) for x in sel)))
        report.append(r)
    return rows, report, time.time() - t0


def line(r):
    return (f"{r['design']:18s} {r['condition']:8s} mean={r['mean']:.3f} "
            f"ci=[{r['ci95'][0]:.3f},{r['ci95'][1]:.3f}] {r['verdict']} exc={r['exceptions']} "
            f"trips={r['trips']} newpeak={r['new_peak_hazards']} | " +
            " ".join(f"F{k}:{v['retained']:.2f}({v['alt_successes']}/{v['ref_successes']})"
                     for k, v in r["families"].items()) +
            (f" | cal={r['calibration']}" if "calibration" in r else ""))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--freeze")
    a.add_argument("--check", help="pre-freeze: population:start:stop (development or choice only)")
    a.add_argument("--designs", nargs="*", help="check only: subset of designs")
    a.add_argument("--pairs", type=int, default=128)
    a.add_argument("--manip-n", type=int, default=128)
    a.add_argument("--part", help="final run in chunks: reference | <design>:<condition> | manip")
    a.add_argument("--merge", action="store_true", help="final run: combine parts and report")
    x = a.parse_args()
    for s in B.SNAPSHOTS:
        if B.build_hash(s) != E1.FROZEN_BUILDS[s]:
            raise SystemExit(f"snapshot {s} differs from the v1 frozen build")
    B.native("sim")
    if x.check:
        pop, lo, hi = x.check.split(":"); lo, hi = int(lo), int(hi)
        assert pop in ("development", "choice"), "pre-freeze checks use development/choice only"
        assert pop != "choice" or lo >= 24, "choice indices < 24 were the v1 prechecks"
        todo = [t for t in plan("check") if not x.designs or t[0] in x.designs]
        out = OUT / "check" / f"{pop}_{lo}_{hi}_{'-'.join(x.designs) if x.designs else 'all'}"
        rows, report, secs = evaluate(J.POP[pop], list(range(lo, hi)), todo, out)
        (out / "report.json").write_text(json.dumps(dict(population=pop, idx=[lo, hi], seconds=secs,
                                                        results=report), indent=1, default=float))
        for r in report:
            print(line(r), flush=True)
        return
    commit, seed = seed_from(x.freeze)
    out = OUT / commit
    if (out / "report.json").exists():
        raise SystemExit(f"{out}/report.json exists: the final run is done once per commit")
    prim = primary()
    todo = plan("full")
    n = 2 * x.pairs
    if x.part:      # one chunk (< 5 min): 'reference', '<design>:<condition>' or 'manip'
        out.mkdir(parents=True, exist_ok=True)
        f = out / f"rows_{x.part.replace(':', '_')}.csv"
        if f.exists():
            raise SystemExit(f"{f} exists: each part runs once")
        if x.part == "manip":
            from . import manip_final2
            manip_final2.main(seed, x.manip_n, out)
            f.write_text("done\n")
            return
        if x.part == "reference":
            tasks = [(seed, i, i, "reference", "bench") for i in range(n)]
        else:
            d, cnd = x.part.split(":")
            assert (d, cnd) in todo, x.part
            tasks = [(seed, i, i, d, cnd) for i in range(n)]
        t0 = time.time()
        rows = [r for t in tasks for r in score_device(t)]
        c.save_csv(f, rows)
        print(f"part {x.part}: {len(tasks)} device-runs in {time.time() - t0:.0f} s", flush=True)
        return
    if x.merge:     # combine the parts, grade, report
        import csv
        parts = ["reference"] + [f"{d}:{cnd}" for d, cnd in todo]
        rows = []
        for p in parts:
            for r in csv.DictReader(open(out / f"rows_{p.replace(':', '_')}.csv")):
                r = dict(r); r["device"] = int(r["device"]); r["family"] = int(r["family"])
                r["success"] = int(r["success"])
                r["trip"] = float(r["trip"]) if r["trip"] not in ("", None) else ""
                rows.append(r)
        for cnd in {cnd for _, cnd in todo} - {"bench"}:
            rows += [dict(r, condition=cnd) for r in rows if r["design"] == "reference" and r["condition"] == "bench"]
        c.save_csv(out / "rows.csv", rows)
        report = []
        for d, cnd in todo:
            r = E1.compare(rows, d, cnd, n)
            sel = [z for z in rows if z["design"] == d and z["condition"] == cnd and z["family"] == 1]
            if d in V2_DESIGNS:
                r["calibration"] = dict(sel_pick=dict(Counter(z["sel_pick"] for z in sel)),
                                        breakaway_fallbacks=int(sum(int(z["bk_fallback"] or 0) for z in sel)))
            report.append(r)
        secs = None
    else:           # everything in one process (serial)
        rows, report, secs = evaluate(seed, list(range(n)), todo, out)
    summary = dict(commit=commit, seed=seed, derivation="sha256('final2-'+commit)", pairs=x.pairs,
                   devices=n, families=FAMILIES, primary=prim, plan="full", seconds=secs,
                   builds={s: B.build_hash(s) for s in B.SNAPSHOTS},
                   manip=json.loads((out / "manip.json").read_text()) if (out / "manip.json").exists() else None,
                   note="Single-finger bench families 1-5,10. Families 6-9: manip.json (reduced "
                        "two-finger model, NOT the V2 candidates). Exceptions counted separately; "
                        "any makes a verdict INVALID.",
                   results=report)
    (out / "report.json").write_text(json.dumps(summary, indent=1, default=float))
    for r in report:
        print(line(r), flush=True)
    if not x.merge:
        from . import manip_final2
        manip_final2.main(seed, x.manip_n, out)

if __name__ == "__main__":
    main()
