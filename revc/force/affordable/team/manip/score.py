"""Score finger variants on families 6-9 and compute retention vs 'ref'.

python3 -B -m revc.force.affordable.team.manip.score --n 48 --variants ref gm28_sl ...
Writes revc/out/affordable/team/manip/<tag>/{cases.csv,summary.json}.
"""
import argparse, json, pickle, time
from pathlib import Path
import numpy as np
from .model import objects
from .families import SCORERS
from .fingers import VARIANTS

OUT = Path(__file__).resolve().parents[5] / "revc/out/affordable/team/manip"


def stressed(o, relax):
    """Stress population: relaxing surfaces, Prony g ~ U(0, relax), tau ~ U(0.1, 1.5) s."""
    if not relax: return o
    o = dict(o); rg = np.random.default_rng([77, len(o["m"])])
    o["relax_g"] = rg.uniform(0., relax, (len(o["m"]), 1)) * np.ones((1, 2))
    o["relax_tau"] = rg.uniform(.1, 1.5, (len(o["m"]), 1)) * np.ones((1, 2))
    return o


def run(names, n, pop="development", fams=(6, 7, 8, 9), seed=0, relax=0.):
    o = stressed(objects(n, seed=seed, pop=pop), relax)
    res = {}
    for v in names:
        res[v] = {}
        for k in fams:
            t = time.time()
            res[v][k] = SCORERS[k](VARIANTS[v], o)
            print(f"{v} F{k} {int(res[v][k]['success'].sum())}/{n} ({time.time()-t:.1f}s)", flush=True)
    return o, res


def retention(res, ref="ref"):
    out = {}
    for v in res:
        fam = {}
        for k in res[v]:
            r = res[ref][k]["success"]; a = res[v][k]["success"]
            n = int(r.sum())
            fam[k] = dict(ref_successes=n, alt_successes=int(a.sum()),
                          retained=float((r & a).sum() / n) if n else float("nan"),
                          gains=int((a & ~r).sum()), supported=n >= 24, cases=len(r))
        vals = [x["retained"] for x in fam.values() if x["ref_successes"]]
        out[v] = dict(families=fam, mean_6to9=float(np.mean(vals)) if vals else float("nan"))
    return out


def bootstrap(res, v, ref="ref", reps=2000, seed=1):
    """95% interval of mean 6-9 retention, resampling whole cases (object+device pair)."""
    rng = np.random.default_rng(seed)
    fams = sorted(res[ref]); n = len(res[ref][fams[0]]["success"])
    R = {k: res[ref][k]["success"] for k in fams}; A = {k: res[v][k]["success"] for k in fams}
    m = []
    for _ in range(reps):
        ix = rng.integers(0, n, n)
        vals = [(R[k][ix] & A[k][ix]).sum() / max(R[k][ix].sum(), 1) for k in fams]
        m.append(np.mean(vals))
    return [float(x) for x in np.percentile(m, [2.5, 97.5])]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=48)
    p.add_argument("--pop", default="development")
    p.add_argument("--variants", nargs="+", default=list(VARIANTS))
    p.add_argument("--fams", nargs="+", type=int, default=[6, 7, 8, 9])
    p.add_argument("--tag", default="dev")
    p.add_argument("--merge", action="store_true", help="only merge saved variants")
    p.add_argument("--relax", type=float, default=0., help="stress: max Prony fraction")
    p.add_argument("--seed", type=int, default=0, help="fresh development draw")
    a = p.parse_args()
    assert a.pop in ("train", "tune", "development"), "optimizer populations only"
    d = OUT / a.tag; d.mkdir(parents=True, exist_ok=True)
    o = objects(a.n, seed=a.seed, pop=a.pop)
    if not a.merge:
        _, res = run(a.variants, a.n, a.pop, tuple(a.fams), seed=a.seed, relax=a.relax)
        for v in res:
            old = d / f"{v}.pkl"
            prev = pickle.loads(old.read_bytes()) if old.exists() else {}
            prev.update(res[v]); old.write_bytes(pickle.dumps(prev))
        return
    res = {v.stem: pickle.loads(v.read_bytes()) for v in sorted(d.glob("*.pkl"))}
    rows = []
    for v in res:
        for k in sorted(res[v]):
            for b in range(a.n):
                row = dict(variant=v, family=k, case=b, mass_g=round(o["m"][b] * 1e3, 1),
                           mu=round(float(o["mu"][b].mean()), 3))
                for key, val in res[v][k].items():
                    x = np.asarray(val)[b]
                    row[key] = int(x) if x.dtype == bool else round(float(x), 4)
                rows.append(row)
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(d / "cases.csv", "w") as fh:
        fh.write(",".join(keys) + "\n")
        for r in rows: fh.write(",".join(str(r.get(k, "")) for k in keys) + "\n")
    summ = retention(res)
    for v in summ:
        if all(k in res[v] for k in res["ref"]): summ[v]["ci95"] = bootstrap(res, v)
    (d / "summary.json").write_text(json.dumps(dict(n=a.n, pop=a.pop, retention=summ), indent=1))
    for v, s in summ.items():
        print(f"{v:13s} mean={s['mean_6to9']:.3f} ci={np.round(s.get('ci95', [np.nan]*2), 3)}",
              " ".join(f"F{k}:{x['alt_successes']:2d}/{x['cases']} ret={x['retained']:.2f}"
                       for k, x in sorted(s["families"].items())))


if __name__ == "__main__":
    main()
