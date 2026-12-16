"""Price-vs-retention frontier for the $100 tier (calculation + simulation readout).

Reads this study's simulation outputs (<tag>_rows.csv) and prices each step with
price.py (econ cost model, read-only). Pools development 0-63 and transfer
160-223 per design and condition (128 devices = 64 pairs) and reports each
population separately as well.

Usage: python3 -B -m revc.force.affordable.team.tier100.frontier
Writes revc/out/affordable/team/tier100/frontier.csv and frontier.md.
"""
from __future__ import annotations
import csv, json
from dataclasses import replace
from ..econ import cost as C
from ..final import evaluate as E
from . import price as P
from .sim import OUT


def load():
    """{pop: rows} with device indices local to the population file."""
    out = {"development": [], "transfer": []}
    seen = {}
    for p in sorted(OUT.glob("*_rows.csv")):
        if p.name.startswith("smoke"):
            continue
        pop = "development" if p.name.startswith("dev") else "transfer"
        for r in csv.DictReader(p.open()):
            key = (pop, r["design"], r["condition"], r["device"], r["family"])
            if key in seen:          # reruns must agree (determinism check)
                assert seen[key] == r["success"], ("nondeterministic", p.name, key)
                continue
            seen[key] = r["success"]
            r = dict(r, device=int(r["device"]), family=int(r["family"]), success=int(r["success"]))
            out[pop].append(r)
    return out


def score(rows, design, condition, n):
    try:
        return E.compare(rows, design, condition, n)
    except Exception:
        return None


def pooled(data, design, condition):
    rows = [dict(r) for r in data["development"]]
    rows += [dict(r, device=r["device"] + 64) for r in data["transfer"]]
    have = {(r["design"], r["condition"]) for r in rows}
    if (design, condition) not in have or ("reference", condition) not in have:
        return None
    # both populations must contain the design, or the pooled score is not pooled
    for pop in data.values():
        if not any(r["design"] == design and r["condition"] == condition for r in pop):
            return None
    return E.compare(rows, design, condition, 128)


DW = replace(C.FULL, **P.DW)
R48 = replace(DW, robot=48)

# (step label, arch, swap, rates, minutes, sim design, what it gives up)
STEPS = [
    ("F1 FIT0483 + 12-bit motor enc + priced mechanics, dead-weight station", "micro_lean_enc", None,
     DW, None, "F1_fit0483_priced", "vs P_priced ($139.69): no capstan, 100:1 gear with a 5.8 N friction band (dither 10 N)"),
    ("+ commodity 1 kg cell (Adafruit 4540) instead of Phidgets 3132", "micro_lean_enc_cc", None,
     DW, None, "F4_fit0483_priced_commodity_cell", "cell hysteresis 2.5x (TAL220F sheet), no per-part datasheet"),
    ("+ robot of 48 hinges shares boards, supply, cutoff, host", "micro_lean_enc_cc", None,
     replace(DW, robot=48), None, "F4_fit0483_priced_commodity_cell", "a single fault domain twice as large; nothing in the bench"),
    ("+ plain printed pin pivot instead of the steel flexure", "micro_lean_enc_cc",
     {"flexure_pivot": "print_part"}, replace(DW, robot=48), None, "F6_fit0483_priced_plain_pivot",
     "output friction (4 mN assumed, optimistic); F6 simulated with the Phidgets cell"),
]


def main():
    data = load()
    rows = []
    for label, arch, swap, rates, mins, sim, gives in STEPS:
        hinge = None
        d = P.price(arch, rates, minutes=mins, swap=swap)
        if swap:  # removing a part: drop the duplicated print_part line by pricing without it
            h = dict(P.ARCHS[arch][0]); h.pop("flexure_pivot")
            P.ARCHS["_tmp"] = (h,) + P.ARCHS[arch][1:]
            d = P.price("_tmp", rates, minutes=mins)
            P.ARCHS.pop("_tmp")
        m100 = None
        if swap:
            P.ARCHS["_tmp"] = (h,) + P.ARCHS[arch][1:]
            m100 = P.minutes_for("_tmp", 100., rates); P.ARCHS.pop("_tmp")
        else:
            m100 = P.minutes_for(arch, 100., rates)
        row = dict(step=label, arch=arch, total=round(d["total"], 2), assembly_min=d["minutes"],
                   assembly_min_for_100=round(m100, 1), sim=sim, gives_up=gives)
        for cnd in ("bench", "wear135", "hinge4mN"):
            for pop in ("development", "transfer"):
                r = score(data[pop], sim, cnd, 64) if any(
                    x["design"] == sim and x["condition"] == cnd for x in data[pop]) else None
                row[f"{cnd}_{pop[:3]}"] = (f"{r['mean']:.3f} OG {r['families']['3']['retained']:.2f}"
                                           if r else "")
            r = pooled(data, sim, cnd)
            row[f"{cnd}_pooled"] = (f"{r['mean']:.3f} [{r['ci95'][0]:.3f},{r['ci95'][1]:.3f}] "
                                    f"OG {r['families']['3']['retained']:.2f} "
                                    f"({r['families']['3']['alt_successes']}/{r['families']['3']['ref_successes']}) "
                                    f"{r['verdict'].split(' ')[0]}" if r else "")
        rows.append(row)
    with (OUT / "frontier.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # all designs, pooled
    allrows = []
    for sim in sorted({r["design"] for r in data["development"]} - {"reference"}):
        for cnd in ("bench", "wear135", "hinge4mN"):
            r = pooled(data, sim, cnd)
            dev = score(data["development"], sim, cnd, 64) if any(
                x["design"] == sim and x["condition"] == cnd for x in data["development"]) else None
            tr = score(data["transfer"], sim, cnd, 64) if any(
                x["design"] == sim and x["condition"] == cnd for x in data["transfer"]) else None
            if not (r or dev or tr):
                continue
            fmt = lambda x: (f"{x['mean']:.3f} [{x['ci95'][0]:.3f},{x['ci95'][1]:.3f}] " +
                             " ".join(f"F{k}:{v['retained']:.2f}({v['alt_successes']}/{v['ref_successes']})"
                                      for k, v in x["families"].items()) +
                             f" exc={x['exceptions']} {x['verdict'].split(' ')[0]}") if x else ""
            allrows.append(dict(design=sim, condition=cnd, development=fmt(dev), transfer=fmt(tr),
                                pooled=fmt(r)))
    with (OUT / "designs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(allrows[0])); w.writeheader(); w.writerows(allrows)
    for r in rows:
        print(json.dumps(r))
    for r in allrows:
        print(r["design"], r["condition"], "| dev", r["development"], "| tr", r["transfer"],
              "| pooled", r["pooled"])


if __name__ == "__main__":
    main()
