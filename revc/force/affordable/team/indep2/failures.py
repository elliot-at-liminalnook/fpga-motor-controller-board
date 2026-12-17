"""List why One-gram trials fail in an indep2 job (light; reads JSON only).
python3 -B -m revc.force.affordable.team.indep2.failures main_n20"""
import sys
from .tabulate import load


def main(job):
    for sub, rows in load(job).items():
        by = {}
        for r in rows:
            by.setdefault(r["k"], {})[r["arm"]] = r
        print(job, sub)
        for k in sorted(by):
            d = by[k]; arms = list(d)
            if all(d[a]["gram_ok"] for a in arms):
                continue
            a0 = d[arms[0]]
            line = f" k={k:3d} {a0['law']:6s} pad={a0['pad']*1e3:5.2f}mm pow={a0['power']:.2f} "
            for a in arms:
                r = d[a]
                why = "".join(c for c, bad in (("R", r["rel_gf"] > .25), ("P", r["rip_gf"] > 2), ("A", r["abs_N"] > .1)) if bad)
                line += f"| {a}:{'ok' if r['gram_ok'] else why} rel={r['rel_gf']:.2f} rip={r['rip_gf']:.2f} "
            fa = d[arms[0]].get("fit_A"); ft = d[arms[0]].get("fit_tau")
            line += f"| fitA={fa*1e3 if fa is not None else float('nan'):.3f}mm/s tau={ft}"
            print(line)


if __name__ == "__main__":
    main(sys.argv[1])
