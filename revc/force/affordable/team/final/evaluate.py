"""Score the frozen candidates against the reference on a never-seen population.

What it does
  * The final population seed is derived from the git commit that froze the
    candidates (seed_from), so nobody could tune on it before that commit.
  * 128 pairs = 256 devices; devices 2i and 2i+1 form pair i. Single-finger
    families 1, 2, 3, 4, 5, 10 are graded per device; the bootstrap resamples
    whole pairs (PROTOCOL.md).
  * The reference runs on the frozen bench (lab.engine), candidates on the
    frozen snapshot (team/final/bench.py) or the frozen bench, as each
    candidate function returns (team/final/candidates.py).
  * Every plant condition in the plan is run for the reference AND the
    candidate, as candidates.condition_world defines it (shared where physical).
  * Reported separately: per-family retention, mean, 95% CI by whole pairs,
    the protocol verdict, UNCONDITIONED success counts for both, gains and
    losses, simulator exceptions (never merged into task failures), electrical
    trips, peak-force hazards.
  * Families 6-9: manip's reduced two-finger model (team/manip) on a fresh
    object draw seeded from the same commit, through final/manip_final.py.
    It is a NEW REDUCED MODEL, not the single-finger bench.
What it does not do: it does not tune anything, does not touch transfer or
choice devices, and is not evidence that either device is reliable to use.

Usage (heavy; through the queue; see run_final.sh):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.final.evaluate \
      --freeze <commit> [--pairs 128] [--plan full|reduced] [--workers 4]
"""
from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys, time
from multiprocessing import get_context
import numpy as np
from .. import common as c
from ... import jobs as J
from . import bench as B, candidates as K

FAMILIES = (1, 2, 3, 4, 5, 10)
OUT = B.OUT
GF = 0.00980665
# Peak limits stated by the protocol (PROTOCOL.md table): Touch never above 2 gf,
# Fragile below 0.15 N, Squeeze below 4.4 N. Other families: only the relative check.
PEAK_LIMIT = {1: 2 * GF, 2: .15, 5: 4.4}
# Snapshot builds frozen 2026-12-16 18:14 EST (team/final/bench.py). The runner
# refuses to run if the sources or driver no longer hash to these.
FROZEN_BUILDS = {"sim": "98b282da5ecf14ed91053819", "sim_creep": "2074b2317d9e40ba93907718"}


def seed_from(commit):
    out = subprocess.check_output(["git", "rev-parse", commit], text=True).strip()
    h = int(hashlib.sha256(("final-" + out).encode()).hexdigest(), 16)
    s = 1 + h % (2**30 - 2)
    for v in J.POP.values():
        if s == v:
            raise SystemExit("final seed collides with a working population")
    return out, s


def primary():
    """Read the nominated primary from NOMINATION.md (line 'PRIMARY: <name>')."""
    p = B.HERE / "NOMINATION.md"
    for line in p.read_text().splitlines():
        if line.startswith("PRIMARY:"):
            return line.split(":", 1)[1].strip()
    raise SystemExit("NOMINATION.md has no PRIMARY line; nominate before any final run")


def plan(kind, prim):
    """List of (design, condition). Reference rows are added per condition."""
    names = list(K.CANDIDATES)
    if kind == "full":
        return [(n, cnd) for cnd in K.CONDITIONS for n in names]
    if kind == "reduced":   # bench for all; other conditions for the primary and C_creep
        out = [(n, "bench") for n in names]
        for cnd in K.CONDITIONS[1:]:
            out += [(n, cnd) for n in dict.fromkeys((prim, "C_creep"))]
        return out
    if kind == "check":     # pre-freeze: bench and rigid for every candidate
        return [(n, cnd) for cnd in ("bench", "rigid") for n in names]
    if kind == "choice":
        return [(n, cnd) for cnd in ("bench", "rigid") for n in ("P_priced", "P_leader_relax")]
    raise ValueError(kind)


def _result(q, k, engine):
    if k == 3:
        return J.adjustments({s: engine(q, 3, s) for s in (0, 1, -1)})
    return J.grade(k, engine(q, k), q.device.gap)


def score_device(task):
    """Worker: one device, one design, one condition, six families."""
    seed, i, design, condition = task
    case = J.sample(seed, i)
    make = K.reference if design == "reference" else K.CANDIDATES[design]
    rows = []
    try:
        q, engine = make(case, condition)
        build_err = ""
    except Exception as e:      # construction or tare failed: an exception, not a task failure
        q, engine, build_err = None, None, "build: " + str(e)[:110]
    for k in FAMILIES:
        r, err = {}, build_err
        if not err:
            try:
                r = _result(q, k, engine)
            except Exception as e:
                err = str(e)[:120]
        rows.append(dict(design=design, condition=condition, device=i, material=case.material,
                         family=k, success=int(r.get("success", 0)) if not err else 0,
                         exception=err, trip=r.get("trip", ""), peak_N=r.get("peak_N", "")))
    return rows


def run_tasks(tasks, workers):
    if workers <= 1:
        return [r for t in tasks for r in score_device(t)]
    with get_context("fork").Pool(workers) as pool:
        out = pool.map(score_device, tasks, chunksize=2)
    return [r for rows in out for r in rows]


def table(rows, design, condition, n):
    """{family: int array over devices 0..n-1}, exceptions, trips, peaks."""
    succ = {k: np.zeros(n, int) for k in FAMILIES}
    exc = {k: np.zeros(n, bool) for k in FAMILIES}
    trip = {k: np.zeros(n, bool) for k in FAMILIES}
    peak = {k: np.full(n, np.nan) for k in FAMILIES}
    for r in rows:
        if r["design"] == design and r["condition"] == condition:
            i, k = r["device"], r["family"]
            succ[k][i] = r["success"]; exc[k][i] = bool(r["exception"])
            trip[k][i] = r["trip"] in (1, 1., "1", True)
            peak[k][i] = float(r["peak_N"]) if r["peak_N"] not in ("", None) else np.nan
    return succ, exc, trip, peak


def retention(ref, alt):
    return c.retention(ref, alt)


def pair_bootstrap(ref, alt, reps=2000, seed=7):
    n = len(next(iter(ref.values())))
    pairs = n // 2
    R = {k: np.asarray(v)[:2 * pairs].reshape(pairs, 2) for k, v in ref.items()}
    A = {k: np.asarray(v)[:2 * pairs].reshape(pairs, 2) for k, v in alt.items()}
    rng = np.random.default_rng(seed)
    m = []
    for _ in range(reps):
        ix = rng.integers(0, pairs, pairs)
        _, mean = c.retention({k: R[k][ix].ravel() for k in R}, {k: A[k][ix].ravel() for k in A})
        m.append(mean)
    lo, hi = np.nanpercentile(m, [2.5, 97.5])
    return float(lo), float(hi)


def compare(rows, design, condition, n, boot=True):
    rs, rexc, rtrip, rpeak = table(rows, "reference", condition, n)
    a, aexc, atrip, apeak = table(rows, design, condition, n)
    fam, mean = retention(rs, a)
    lo, hi = pair_bootstrap(rs, a) if boot else (float("nan"), float("nan"))
    for k in FAMILIES:
        r, x = rs[k].astype(bool), a[k].astype(bool)
        lim = PEAK_LIMIT.get(k)
        over = lambda p: np.nan_to_num(p, nan=-1.) > lim if lim else np.zeros(n, bool)
        fam[k].update(gains=int((x & ~r).sum()), losses=int((r & ~x).sum()),
                      exceptions_alt=int(aexc[k].sum()), exceptions_ref=int(rexc[k].sum()),
                      trips_alt=int(atrip[k].sum()), trips_ref=int(rtrip[k].sum()),
                      peak_over_limit_alt=int(over(apeak[k]).sum()),
                      peak_over_limit_ref=int(over(rpeak[k]).sum()),
                      new_peak_hazards=int((over(apeak[k]) & ~over(rpeak[k])).sum()),
                      peak_above_ref=int((np.nan_to_num(apeak[k], nan=-1.) >
                                          1.2 * np.nan_to_num(rpeak[k], nan=1e9) + .05).sum()))
    exc_total = int(sum(v["exceptions_alt"] for v in fam.values()))
    ref_exc = int(sum(v["exceptions_ref"] for v in fam.values()))
    unsupported = [k for k, v in fam.items() if not v["supported"]]
    # Protocol: floors apply to families with >= 24 reference successes; a family
    # with fewer is UNRESOLVED (reported, never silently passed or failed).
    # Protocol: "Label a point estimate above 90% with a lower bound below it
    # inconclusive" -> INCONCLUSIVE, not FAILS (auditor fix 2026-12-16).
    fails = (mean < .9 or
             any(v["supported"] and v["retained"] < .75 for v in fam.values()))
    if exc_total or ref_exc:
        verdict = "INVALID (simulator exceptions; rerun)"
    elif fails:
        verdict = "FAILS"
    elif boot and lo < .9:
        verdict = "INCONCLUSIVE (point estimate >= 0.90, 95% lower bound < 0.90)"
        if unsupported:
            verdict += f"; families {unsupported} UNRESOLVED (< 24 reference successes)"
    elif unsupported:
        verdict = f"UNRESOLVED (families {unsupported} have < 24 reference successes)"
    else:
        verdict = "MEETS" if boot else "MEETS point estimate (no CI)"
    return dict(design=design, condition=condition, devices=n, mean=mean, ci95=[lo, hi],
                verdict=verdict, unconditioned=dict(reference={k: int(rs[k].sum()) for k in FAMILIES},
                                                    candidate={k: int(a[k].sum()) for k in FAMILIES}),
                exceptions=exc_total, reference_exceptions=ref_exc,
                trips=int(sum(v["trips_alt"] for v in fam.values())),
                new_peak_hazards=int(sum(v["new_peak_hazards"] for v in fam.values())),
                families={str(k): v for k, v in fam.items()})


def evaluate(seed, n, todo, workers, out, boot=True, log=print):
    conds = sorted({cnd for _, cnd in todo}, key=K.CONDITIONS.index)
    # The reference is unchanged by 'rigid' and 'wear135': run 'bench' once and alias.
    ref_conds = sorted({"bench" if not K.condition_world(K.lab.reference(J.sample(seed, 0)), cnd,
                                                         "reference") else cnd for cnd in conds},
                       key=K.CONDITIONS.index)
    tasks = [(seed, i, "reference", cnd) for cnd in ref_conds for i in range(n)]
    tasks += [(seed, i, d, cnd) for d, cnd in todo for i in range(n)]
    t0 = time.time()
    rows = run_tasks(tasks, workers)
    log(f"{len(tasks)} device-runs in {time.time() - t0:.0f} s ({workers} workers)")
    for cnd in conds:
        if cnd not in ref_conds:
            rows += [dict(r, condition=cnd) for r in rows
                     if r["design"] == "reference" and r["condition"] == "bench"]
    out.mkdir(parents=True, exist_ok=True)
    c.save_csv(out / "rows.csv", rows)
    report = [compare(rows, d, cnd, n, boot) for d, cnd in todo]
    return rows, report


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--freeze", required=True)
    a.add_argument("--pairs", type=int, default=128)
    a.add_argument("--plan", default="full", choices=("full", "reduced"))
    a.add_argument("--workers", type=int, default=int(os.environ.get("QTHREADS", "4")))
    a.add_argument("--manip-n", type=int, default=128)
    x = a.parse_args()
    commit, seed = seed_from(x.freeze)
    out = OUT / commit
    if (out / "report.json").exists():
        raise SystemExit(f"{out}/report.json exists: the final run is done once per commit")
    prim = primary()
    todo = plan(x.plan, prim)
    hashes = {s: B.build_hash(s) for s in B.SNAPSHOTS}
    if hashes != FROZEN_BUILDS:
        raise SystemExit(f"snapshot build hashes {hashes} differ from frozen {FROZEN_BUILDS}")
    for s in B.SNAPSHOTS:
        B.native(s)   # refuses if not built or the library changed
    n = 2 * x.pairs
    t0 = time.time()
    rows, report = evaluate(seed, n, todo, x.workers, out)
    summary = dict(commit=commit, seed=seed, pairs=x.pairs, devices=n, families=FAMILIES,
                   primary=prim, plan=x.plan, builds=hashes, seconds=round(time.time() - t0),
                   note="Single-finger bench families 1-5,10 only. Families 6-9: see manip.json "
                        "(new reduced two-finger model). Exceptions are counted, never scored "
                        "as task failures silently: any exception makes a verdict INVALID.",
                   results=report)
    (out / "report.json").write_text(json.dumps(summary, indent=1, default=float))
    for r in report:
        print(f"{r['design']:15s} {r['condition']:9s} mean={r['mean']:.3f} "
              f"ci=[{r['ci95'][0]:.3f},{r['ci95'][1]:.3f}] {r['verdict']} exc={r['exceptions']} "
              f"trips={r['trips']} newpeak={r['new_peak_hazards']} | " +
              " ".join(f"F{k}:{v['retained']:.2f}({v['alt_successes']}/{v['ref_successes']})"
                       for k, v in r["families"].items()), flush=True)
    from . import manip_final
    manip_final.main(seed, x.manip_n, out)


if __name__ == "__main__":
    main()
