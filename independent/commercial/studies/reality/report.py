"""Prints the report's tables and the criteria from results.json. SPDX-License-Identifier: MIT
  python3 -B -m independent.commercial.studies.reality.report"""
import json
from pathlib import Path
import numpy as np
from .raw import JOINTS
from .study import CONFIRM
HERE = Path(__file__).resolve().parent; KIND = dict(HAA="Hip, sideways", HFE="Hip, forward", KFE="Knee")


def joints(r, kind, part=""): return [r["walks"][f"{kind}-{m}"]["joints"][j] for m in CONFIRM for j in JOINTS if j.endswith(part)]
def span(a, n=1): return f"{np.min(a):.{n}f}–{np.max(a):.{n}f}"
def mean(o, *k): return float(np.mean([dig(x, k) for x in o]))
def dig(x, k):
    for q in k: x = x[q]
    return x


def verdicts(r):
    c = json.loads((HERE / "criteria.json").read_text()); fit = {k: json.loads((HERE / f"frozen/{k}.json").read_text())["fit"] for k in [f"own-{m}" for m in CONFIRM]}; out = {}
    for kind in ("own", "moved"):
        o = joints(r, kind); t = lambda f: f"{sum(map(bool, map(f, o)))} of {len(o)}"
        out[kind] = dict(C1=t(lambda x: x["law"]["mae"] * 2 <= x["line"]["mae"]), C2=t(lambda x: x["law"]["peaks"]["median_miss"] <= .10), C3=t(lambda x: x["law"]["mae"] < x["none"]["mae"]), C5=t(lambda x: x["library"]["mae"] <= x["law"]["mae"]))
    g = [abs(fit[f"own-{m}"][j]["drive"]["gain"] - 1) <= .05 for m in CONFIRM for j in JOINTS]; out["own"]["C4"] = f"{sum(g)} of {len(g)}"
    a = [half(r, m, j) for m in CONFIRM for j in JOINTS]; out["moved"]["C6"] = f"{sum(x <= 1.25 for x in a)} of {len(a)}"; return {k: c[k] for k in c if k[0] == "C"}, out


def half(r, m, j): return r["walks"][f"moved-{m}"]["second_half"][j] / r["walks"][f"own-{m}"]["joints"][j]["law"]["mae"]


def lines(r):
    L = ["| Joint, mean torque | Straight line | Our model, dry friction off | Our model | Same, numbers from an earlier day |", "|---|---:|---:|---:|---:|"]
    for k, n in KIND.items(): o, m = joints(r, "own", k), joints(r, "moved", k); L.append(f"| {n}, {mean(o, 'mean_abs_torque'):.0f} N·m | {mean(o, 'line', 'mae'):.1f} | {mean(o, 'none', 'mae'):.1f} | **{mean(o, 'law', 'mae'):.1f}** ({span([x['law']['mae'] for x in o])}) | {np.mean([r['walks'][f'moved-{w}']['second_half'][j] for w in CONFIRM for j in JOINTS if j.endswith(k)]):.1f} |")
    a = r["arm"]; g = a["groups"]; name = ["Base", "Shoulder", "Elbow", "First wrist"]; L += ["| UR5 joint | Average current only | Maker's own model | Our model, friction off | Our model | Spread between repeat runs |", "|---|---:|---:|---:|---:|---:|"]
    rep = np.mean([a["repeat"][c]["one_run_nm"] for c in ("halfspeed45lb", "fullspeed45lb")], 0)
    for j in range(4): L.append(f"| {name[j]} | {g['heavier']['mean']['mae_nm'][j]:.1f} | {g['heavier']['maker']['mae_nm'][j]:.1f} | {g['heavier']['none']['mae_nm'][j]:.1f} | **{g['heavier']['law']['mae_nm'][j]:.1f}** | {rep[j]:.1f} |")
    h = r["heat"]["warm"]; L += ["| UR5 joint | 1 | 2 | 3 | 4 | 5 | 6 |", "|---|---:|---:|---:|---:|---:|---:|"]; row = lambda n, v: f"| {n} | " + " | ".join(f"{x:.1f}" for x in v) + " |"
    L += [row("Measured rise over 66 min, K", h["rise_k"]), row("Miss at the end, winding heat only", h["winding"]["end_k"]), row("Miss at the end, constant heat added", h["idle"]["end_k"])]
    return L


def main():
    r = json.loads((HERE / "results.json").read_text()); print("\n".join(lines(r))); c, v = verdicts(r); [print(k, "|", s, "|", v["own"].get(k), "|", v["moved"].get(k)) for k, s in c.items()]
    for kind in ("own", "moved"):
        for k in KIND:
            o = joints(r, kind, k); print(kind, k, {n: round(mean(o, *p), 3) for n, p in dict(T=("mean_abs_torque",), law=("law", "mae"), law5=("law", "avg5_mae"), rms=("law", "rms"), p95=("law", "p95"), none=("none", "mae"), library=("library", "mae"), line=("line", "mae"), mean=("mean_only", "mae"), still=("law", "still_mae"), still_line=("line", "still_mae"), moving=("law", "moving_mae"), peak=("law", "peaks", "median_ratio"), miss=("law", "peaks", "median_miss"), miss90=("law", "peaks", "miss90"), drive=("drive", "mae"), drive_rec=("drive_record", "mae"), angle=("gear_angle_mrad", "mae"), twist=("twist_mrad", "mae"), share=("still_share",), inertia=("size_nm", "rotor_inertia"), dry=("size_nm", "dry"), drag=("size_nm", "drag")).items()}, "alike", round(np.mean([x.get("look_alike", np.nan) for x in o]), 2), "bias over 25 A", [x["over_25A"]["bias"] for x in o if x["over_25A"]["bias"] is not None][:12])
    print("later day / fresh fit", span([half(r, m, j) for m in CONFIRM for j in JOINTS], 2), round(float(np.mean([half(r, m, j) for m in CONFIRM for j in JOINTS])), 2))
    for f in ("law", "drive"):
        for k in KIND: x = [json.loads((HERE / f"frozen/own-{m}.json").read_text())["fit"][j][f] for m in CONFIRM for j in JOINTS if j.endswith(k)]; print(f, k, [span(q, 2) for q in zip(*[(v.values() if isinstance(v, dict) else v) for v in x])])


if __name__ == "__main__": main()
