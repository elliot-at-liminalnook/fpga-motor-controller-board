"""Score manip2 variants on families 6-9 (+ '7b') and retention vs 'ref'.

python3 -B -m revc.force.affordable.team.manip2.score2 --n 48 --seed 2 --variants ref pp_tilt --fams 6 7 8 9 --tag x
Populations: development (design, fresh seeds), transfer (out-of-sample check,
seeds >= 160 only: manip.model.objects namespace offset 900000).
Writes revc/out/affordable/team/manip2/<tag>/<variant>.pkl and summary.json.
"""
import argparse, json, pickle, time
from pathlib import Path
import numpy as np
from ..manip.model import objects
from .families2 import SCORERS
from .fingers2 import V

OUT = Path(__file__).resolve().parents[5] / "revc/out/affordable/team/manip2"


def fam_key(k):
    return k if k in ("7b", "7c") else int(k)


def run(names, n, pop, fams, seed):
    o = objects(n, seed=seed, pop=pop)
    res = {}
    for v in names:
        res[v] = {}
        for k in fams:
            t = time.time()
            res[v][k] = SCORERS[k](V[v], o)
            print(f"{v} F{k} {int(res[v][k]['success'].sum())}/{n} ({time.time()-t:.1f}s)", flush=True)
    return o, res


def retention(res, ref="ref"):
    out = {}
    for v in res:
        fam = {}
        for k in res[v]:
            if k not in res.get(ref, {}): continue
            r = res[ref][k]["success"]; a = res[v][k]["success"]
            n = int(r.sum())
            fam[str(k)] = dict(ref_successes=n, alt_successes=int(a.sum()),
                               retained=float((r & a).sum() / n) if n else float("nan"),
                               gains=int((a & ~r).sum()), cases=len(r))
        vals = [x["retained"] for kk, x in fam.items() if x["ref_successes"] and kk in ("6", "7", "8", "9")]
        out[v] = dict(families=fam, mean_6to9=float(np.mean(vals)) if len(vals) == 4 else float("nan"))
    return out


def bootstrap(res, v, ref="ref", fams=(6, 7, 8, 9), reps=2000, seed=1):
    n = len(res[ref][fams[0]]["success"]); rng = np.random.default_rng(seed)
    R = {k: res[ref][k]["success"] for k in fams}; A = {k: res[v][k]["success"] for k in fams}
    m = []
    for _ in range(reps):
        ix = rng.integers(0, n, n)
        m.append(np.mean([(R[k][ix] & A[k][ix]).sum() / max(R[k][ix].sum(), 1) for k in fams]))
    return [float(x) for x in np.percentile(m, [2.5, 97.5])]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=48)
    p.add_argument("--pop", default="development")
    p.add_argument("--seed", type=int, default=2)
    p.add_argument("--variants", nargs="+", default=["ref", "pp_tilt"])
    p.add_argument("--fams", nargs="+", default=["6", "7", "8", "9"])
    p.add_argument("--tag", default="dev")
    p.add_argument("--merge", action="store_true")
    a = p.parse_args()
    assert a.pop in ("train", "tune", "development", "transfer")
    if a.pop == "transfer":
        assert a.seed >= 160, "transfer seeds 0-159 are spent"
    assert not (a.pop == "development" and a.seed in (0, 1)) or a.tag.startswith("repro"), \
        "development seeds 0 and 1 were used by manip for tuning/selection"
    d = OUT / a.tag; d.mkdir(parents=True, exist_ok=True)
    if not a.merge:
        _, res = run(a.variants, a.n, a.pop, [fam_key(k) for k in a.fams], a.seed)
        for v in res:
            old = d / f"{v}.pkl"
            prev = pickle.loads(old.read_bytes()) if old.exists() else {}
            prev.update(res[v]); old.write_bytes(pickle.dumps(prev))
        return
    res = {x.stem: pickle.loads(x.read_bytes()) for x in sorted(d.glob("*.pkl"))}
    summ = retention(res)
    for v in summ:
        if all(k in res[v] for k in (6, 7, 8, 9)) and all(k in res["ref"] for k in (6, 7, 8, 9)):
            summ[v]["ci95"] = bootstrap(res, v)
    (d / "summary.json").write_text(json.dumps(dict(n=a.n, pop=a.pop, seed=a.seed, retention=summ), indent=1))
    for v, s in summ.items():
        print(f"{v:14s} mean={s['mean_6to9']:.3f} ci={np.round(s.get('ci95', [np.nan]*2), 3)}",
              " ".join(f"F{k}:{x['alt_successes']}/{x['cases']} ret={x['retained']:.2f}"
                       for k, x in s["families"].items()))


if __name__ == "__main__":
    main()
