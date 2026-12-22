"""Checks added after an outside review, so NOT blind: stronger rivals, the drive law, each walk on its own, and what the heat test can show.
SPDX-License-Identifier: MIT.   bin/light python3 -B -m independent.commercial.studies.reality.rivals [walk N | heat | arm | save]     -> rivals.json

The frozen predictions are read, never changed. The regression uses no physics. Its form was chosen on the two building walks only (`pick`),
then fitted on the first 100 s of each confirmation walk and scored on the same hidden half as the joint model."""
import json, sys
import numpy as np
from . import model as M, study as S
from .raw import JOINTS
KIND = dict(HAA="hip, sideways", HFE="hip, forward", KFE="knee"); PART = S.OUT / "rivals"
FORMS = {f"{l} lags, every {e}{', sign' if s else ''}, ridge {r:g}": (l, e, s, r) for l in (11, 21, 41, 81) for e in (1, 2) for s in (0, 1) for r in (1e-4, 1e-2)}


def lagged(i, v, lags, every, sign):
    """Rows of past current and joint speed (the newest `lags` samples, each `every` apart) and a constant.
    sign: also which way it turns now, alone and times current. That is a crude friction term, so report the form without it too."""
    X = [S.M.shift(a, k * every) for a in (i, v) for k in range(lags)]
    if sign: X += [np.tanh(v / .05), np.tanh(v / .05) * np.abs(i)]
    return np.stack(X, 1)


def fit_lagged(X, T, rows, ridge):
    """Ridge regression on standardised columns. Hidden rows must arrive as NaN and are refused."""
    if not np.isfinite(T[rows]).all(): raise ValueError("a hidden row reached the fit")
    m, s = X[rows].mean(0), X[rows].std(0) + 1e-12; Z = (X[rows] - m) / s; t = T[rows].mean(); w = np.linalg.solve(Z.T @ Z + ridge * len(Z) * np.eye(Z.shape[1]), Z.T @ (T[rows] - t)); return lambda X: (X - m) / s @ w + t


def regress(mission, forms, fitted_on=None):
    """-> {form: [mean torque error of each joint on the hidden half]}. fitted_on: the first 100 s of another day instead of this one."""
    raw = S.walk(mission); n = len(raw["t"]); first = n // 2; d = S.hide(raw, first); src = d if fitted_on is None else S.hide(S.walk(fitted_on), int(S.FIT_S / S.DT)); rows = np.arange(100, int(S.FIT_S / S.DT)); out = {}
    for f, (l, e, s, r) in forms.items():
        out[f] = []
        for j in range(12): X = lagged(d["i"][:, j], d["v"][:, j], l, e, s); p = fit_lagged(X if fitted_on is None else lagged(src["i"][:, j], src["v"][:, j], l, e, s), src["T"][:, j], rows, r)(X[first:]); out[f].append(round(float(np.abs(p - raw["T"][first:, j]).mean()), 4))
    return out


def walk(mission):
    f, p = S.opened(f"own-{mission}"); d = S.walk(mission); a = f["first_scored_sample"]; w = S.walking(d, a); o = dict(mission=mission, joints={})
    for j, J in enumerate(JOINTS):
        T = d["T"][a:, j]; e = lambda m: np.abs(p[f"{m}/{J}"] - T); g = p[f"law/{J}"] - T
        o["joints"][J] = dict(model=round(float(e("law").mean()), 4), line=round(float(e("line").mean()), 4), none=round(float(e("none").mean()), 4), model_walking=round(float(e("law")[w].mean()), 4), drive_law_walking=round(float(e("drive")[w].mean()), 4), less_own_mean=round(float(np.abs(g - np.median(g)).mean()), 4))
    return o


def heat():
    """How much of the hour was recorded, what the gaps assume, and whether the constant-heat form can follow it when fitted to it."""
    f, p = S.opened("heat"); R = S.ur(); t, i2, T, seen = S.session(R, S.WARM, ()); on = seen > 0; edge = np.flatnonzero(np.diff(on.astype(int))); gaps = np.diff(edge)[::2] * S.STEP; o = dict(seconds=round(float(t[-1])), recorded_s=round(float(on.sum() * S.STEP)), longest_gap_s=round(float(gaps.max())), mean_i2_recorded=i2[on].mean(0).round(3).tolist(), mean_i2_gaps_assumed=i2[~on].mean(0).round(3).tolist(), end_k={}, refit={}, refit_k_per_s_a2={})
    i2 = np.nan_to_num(i2); busy = i2.copy(); busy[~on] = i2[on].mean(0); T0 = [float(T[on, j][0]) for j in range(6)]; last = np.flatnonzero(on)[-1]
    for k, src in (("gaps at rest, as published", i2), ("gaps as busy as the runs", busy)):
        for m in ("winding", "idle"): o["end_k"][f"{m}, {k}"] = [round(float(M.heat(np.array(f["fit"][f"{m}/{j}"]), src[:, j], T0[j], S.STEP)[last] - T[last, j]), 2) for j in range(6)]
    for m in ("winding", "idle"):
        for k, src in (("at rest", i2), ("busy", busy)): 
            x = [M.fit_heat(src[:, j], T[:, j], on, T0[j], S.STEP, m == "idle") for j in range(6)]; o["refit"][f"{m}, {k}"] = [round(float(np.abs(M.heat(x[j], src[:, j], T0[j], S.STEP) - T[:, j])[on].mean()), 2) for j in range(6)]
            o["refit_k_per_s_a2"][f"{m}, {k}"] = [float(f"{q[0]:.3g}") for q in x]
    return o


def arm():
    """Was the arm's test motion new, and did every fit stay off its limits?"""
    f = json.loads((S.FROZEN / "arm.json").read_text()); R = S.ur(); k = [x[0] for x in f["fit"]["law"]]
    return dict(nm_per_a=[round(x, 2) for x in k], search_limit_nm_per_a=50., at_limit=[j + 1 for j, x in enumerate(k) if x > 49.9], same_program_gap_deg={b: round(float(S.align(R[a], R[b])[0]), 2) for a, b in (("halfspeed16lb1", "halfspeed16lb2"), ("halfspeed16lb1", "halfspeed45lb1"), ("fullspeed16lb1", "fullspeed45lb1"))})


def pick(parts):
    """The form with the smallest error over the two building walks."""
    s = {f: float(np.mean([parts[f"walk{k}"]["regression"][f] for k in (0, 1)])) for f in FORMS}; return min(s, key=s.get), s


def save():
    parts = {f.stem: json.loads(f.read_text()) for f in PART.glob("*.json")}; best, scores = pick(parts); out = dict(label="published measurements by others; predictions are our simulation or our regression. Made after scoring, not blind", chosen_form=best, forms_on_building_walks={k: round(v, 3) for k, v in sorted(scores.items(), key=lambda z: z[1])}, walks={})
    for k, m in enumerate(S.CONFIRM, 2): p = parts[f"walk{k}"]; out["walks"][m] = {J: dict(p["joints"][J], regression=p["regression"][best][j], regression_plain=p["regression"][best.replace(", sign", "")][j], regression_21=p["regression"]["21 lags, every 1, ridge 0.0001"][j]) for j, J in enumerate(JOINTS)}
    r = json.loads((S.HERE / "results.json").read_text())["walks"]
    for m in S.CONFIRM:
        e = regress(m, {best: FORMS[best]}, S.DEV)[best]
        for j, J in enumerate(JOINTS): out["walks"][m][J].update(model_other_day=r[f"moved-{m}"]["second_half"][J], regression_other_day=e[j])
    out["heat"], out["arm"] = parts["heat"], parts["arm"]; (S.HERE / "rivals.json").write_text(json.dumps(out, indent=1) + "\n")


def table(r):
    """What the report prints. Averages over the three confirmation walks, then the model walk by walk."""
    L = ["| Joint | Straight line | Regression with memory | Our model | Our model, walk by walk | Drive law, while walking | Our model, same moments |", "|---|---:|---:|---:|---|---:|---:|"]
    for k, n in KIND.items():
        c = lambda q: [np.mean([x[q] for J, x in w.items() if J.endswith(k)]) for w in r["walks"].values()]; L.append(f"| {n.capitalize()} | {np.mean(c('line')):.1f} | {np.mean(c('regression')):.1f} | **{np.mean(c('model')):.1f}** | {', '.join(f'{x:.1f}' for x in c('model'))} | {np.mean(c('drive_law_walking')):.1f} | {np.mean(c('model_walking')):.1f} |")
    return L


def counts(r):
    x = [J for w in r["walks"].values() for J in w.values()]; return dict(of=len(x), beats_regression=sum(j["model"] < j["regression"] for j in x), beats_plain=sum(j["model"] < j["regression_plain"] for j in x), halves_regression=sum(2 * j["model"] <= j["regression"] for j in x), beats_regression_other_day=sum(j["model_other_day"] < j["regression_other_day"] for j in x), drive_law_better=sum(j["drive_law_walking"] < j["model_walking"] for j in x))


def main(a):
    PART.mkdir(parents=True, exist_ok=True)
    if a[0] == "walk": k = int(a[1]); m = (S.DEV, S.SELECT, *S.CONFIRM)[k]; (PART / f"walk{k}.json").write_text(json.dumps(dict(walk(m), regression=regress(m, FORMS))))
    elif a[0] == "heat": (PART / "heat.json").write_text(json.dumps(heat()))
    elif a[0] == "arm": (PART / "arm.json").write_text(json.dumps(arm()))
    else: save(); r = json.loads((S.HERE / "rivals.json").read_text()); print("\n".join(table(r)), counts(r), r["chosen_form"], json.dumps(r["heat"], indent=0), sep="\n")


if __name__ == "__main__": main(sys.argv[1:])
