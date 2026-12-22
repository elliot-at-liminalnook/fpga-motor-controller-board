"""Blind test of the open environment's joint, body, drive and heat models on recordings of real robots. SPDX-License-Identifier: MIT

  python3 -B -m independent.commercial.studies.reality.study freeze walk MISSION     fit on the first 100 s, predict the second half, store the hash
  ... freeze moved MISSION          predict a whole other walk with the numbers fitted on the development walk
  ... freeze arm | freeze heat      the UR5
  ... score                         open the hidden part, only if every hash still matches -> results.json

`hide` replaces every target after the split by NaN BEFORE any fit or prediction sees the record. The first freeze of a name stays: a second
one with another result is refused and must be written down as a new name."""
import datetime, hashlib, json, sys
from pathlib import Path
import numpy as np
from . import model as M
from .raw import JOINTS, OUT, RAW, UR
HERE = Path(__file__).resolve().parent; FROZEN = HERE / "frozen"; LB = .45359237
DEV, SELECT, CONFIRM = "2024-10-01-11-29-55", "2024-11-03-08-17-23", ("2024-11-14-11-17-02", "2024-11-18-13-48-19", "2024-12-09-11-53-11")
FIT_S, DT = 100., .0025; FIT_RUNS = ("halfspeed16lb1", "fullspeed16lb1")                         # one run per speed, light payload
GROUPS = dict(repeat=("halfspeed16lb2", "halfspeed16lb3", "fullspeed16lb2", "fullspeed16lb3"), heavier=tuple(f"{s}speed45lb{k}" for s in ("half", "full") for k in (1, 2, 3)), heavier_cold=tuple(f"coldstart{s}speed45lb{k}" for s in ("half", "full") for k in (1, 2, 3)))
COLD = GROUPS["heavier_cold"]; WARM = ("halfspeed16lb1", "halfspeed16lb2", "halfspeed16lb3", "fullspeed16lb1", "fullspeed16lb2", "fullspeed16lb3", *GROUPS["heavier"]); now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def walk(mission): z = np.load(OUT / f"anymal-{mission}.npz"); return {k: z[k] for k in z.files}


def hide(d, first):
    """Torque and the gear-side angle and speed are targets: the torque is made from that angle, so all of them must go."""
    d = {k: v.copy() for k, v in d.items()}
    for k in ("T", "G", "V"): d[k][first:] = np.nan
    return d


def digest(pred): h = hashlib.sha256(); [h.update(k.encode() + np.ascontiguousarray(pred[k]).tobytes()) for k in sorted(pred)]; return h.hexdigest()


def freeze(name, pred, notes):
    pred = {k: np.asarray(v, np.float32) for k, v in pred.items()}
    if not all(np.isfinite(v).all() for v in pred.values()): raise ValueError("NaN in a prediction: it used something hidden")
    FROZEN.mkdir(exist_ok=True); f = FROZEN / f"{name}.json"; sha = digest(pred)
    if f.exists() and json.loads(f.read_text())["sha256"] != sha: raise SystemExit(f"{name} is already frozen with another result")
    np.savez(OUT / f"pred-{name}.npz", **pred)
    if not f.exists(): f.write_text(json.dumps(dict(name=name, frozen_utc=now(), sha256=sha, model_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [*M.CODE, HERE / "model.py"]}, **notes), indent=1) + "\n")
    print(name, "frozen", sha[:12])


def opened(name):
    f = json.loads((FROZEN / f"{name}.json").read_text()); z = np.load(OUT / f"pred-{name}.npz"); p = {k: z[k] for k in z.files}
    if digest(p) != f["sha256"]: raise SystemExit(f"{name}: prediction is not the frozen one")
    return f, p


# ---------------------------------------------------------------- walking robot
def walking(d, a, b=None): s = slice(a, b); return np.all((d["mode"][s] == 13) & (d["kp"][s] == 85), 1)


def fit_walk(d, variants=("law", "none", "library")):
    n = int(FIT_S / DT); rows = np.r_[walking(d, 0, n), np.zeros(len(d["t"]) - n, bool)]; rows[:20] = False; rows[n - 20:] = False; out = {}
    for j, name in enumerate(JOINTS):
        i, q, T = (d[k][:n, j] for k in ("i", "q", "T")); o = {v: M.fit_joint(i, q, T, v).tolist() for v in variants}; o["line"] = M.line(i, T).tolist(); o["drive"] = M.fit_drive(d, j, rows)
        (s, off), *_ = np.linalg.lstsq(np.c_[d["G"][:n, j] - q, np.ones(n)], T, rcond=None); o["spring"] = [float(s), float(off)]; o["mean"] = float(T.mean()); out[name] = o
    return out


def predict_walk(d, fit, first):
    p = {}
    for j, name in enumerate(JOINTS):
        f = fit[name]; i, q = d["i"][:, j], d["q"][:, j]
        for v in ("law", "none", "library"): p[f"{v}/{name}"] = M.forward(f[v], i, q)[0][first:]
        p[f"line/{name}"] = (f["line"][0] * i + f["line"][1])[first:]; p[f"drive/{name}"] = M.asked(d, j, **f["drive"])[first:]; p[f"drive_record/{name}"] = M.asked(d, j)[first:]
        p[f"gear_angle/{name}"] = (q + (p_full(f["law"], i, q) - f["spring"][1]) / f["spring"][0])[first:]
    return p


def p_full(x, i, q): return M.forward(x, i, q)[0]


def freeze_walk(mission, moved=False):
    raw = walk(mission); n = len(raw["t"]); first = 0 if moved else n // 2; d = hide(raw, first); del raw
    if moved: src = json.loads((FROZEN / f"own-{DEV}.json").read_text()); fit = src["fit"]
    else: fit = fit_walk(d)
    freeze(("moved-" if moved else "own-") + mission, predict_walk(d, fit, first), dict(mission=mission, first_scored_sample=first, samples=n, fitted_on=DEV if moved else mission, fit_seconds=[0, FIT_S], fit=fit))


avg5 = lambda x: np.convolve(x, np.ones(5) / 5, "same")
def stat(e): return dict(mae=round(float(np.abs(e).mean()), 4), rms=round(float(np.sqrt((e**2).mean())), 4), p95=round(float(np.percentile(np.abs(e), 95)), 4))


def peaks(p, T, w=200):
    """Largest torque in each half second, model against record."""
    n = len(T) // w * w; a, b = np.abs(p[:n]).reshape(-1, w).max(1), np.abs(T[:n]).reshape(-1, w).max(1); k = b > np.median(b); return dict(median_ratio=round(float(np.median(a[k] / b[k])), 3), median_miss=round(float(np.median(np.abs(a[k] / b[k] - 1))), 3), miss90=round(float(np.percentile(np.abs(a[k] / b[k] - 1), 90)), 3))


def twins(d, j, first, picks=3000, seed=0):
    """How differently the recorded torque comes out when the recorded motor signals look alike: hidden half against first half. Half the
    difference counts for each reading, so divide by root two. An upper guess of the scatter no model on these signals can beat."""
    from scipy.spatial import cKDTree
    i, v, T = avg5(d["i"][:, j]), avg5(d["v"][:, j]), avg5(d["T"][:, j]); a = avg5(np.gradient(avg5(d["v"][:, j]), DT)); m = np.zeros(len(v)); z = 0.
    for k, x in enumerate(v * DT): z = min(1., max(-1., z + x / .01)); m[k] = z                                               # which way it last moved
    X = np.c_[i / i.std(), v / v.std(), a / a.std(), m]; r = np.random.default_rng(seed).choice(np.arange(first + 10, len(v) - 10), picks, False); dist, k = cKDTree(X[10:first - 10]).query(X[r]); ok = dist < np.median(dist)
    return float(np.abs(T[r] - T[10 + k])[ok].mean() / np.sqrt(2))


def score_walk(name):
    f, p = opened(name); d = walk(f["mission"]); a = f["first_scored_sample"]; out = {}
    w = walking(d, a)
    for j, J in enumerate(JOINTS):
        T, i, v = d["T"][a:, j], d["i"][a:, j], d["v"][a:, j]; still = np.abs(avg5(v)) < .05; o = dict(mean_abs_torque=round(float(np.abs(T).mean()), 3), peak_torque=round(float(np.abs(T).max()), 1))
        for m in ("law", "none", "library", "line"): e = p[f"{m}/{J}"] - T; o[m] = dict(stat(e), avg5_mae=round(float(np.abs(avg5(e)).mean()), 4), still_mae=round(float(np.abs(e[still]).mean()), 4), moving_mae=round(float(np.abs(e[~still]).mean()), 4), peaks=peaks(p[f"{m}/{J}"], T))
        o["still_share"] = round(float(still.mean()), 3); o["mean_only"] = stat(f["fit"][J]["mean"] - T); o["gear_angle_mrad"] = stat(1e3 * (p[f"gear_angle/{J}"] - d["G"][a:, j])); o["twist_mrad"] = stat(1e3 * (d["G"][a:, j] - d["q"][a:, j]))
        for m in ("drive", "drive_record"): o[m] = stat((p[f"{m}/{J}"] - T)[w])
        big = np.abs(i) > 25; e = avg5(p[f"law/{J}"] - T) * np.sign(T); o["over_25A"] = dict(share=round(float(big.mean()), 4), bias=round(float(e[big].mean()), 2) if big.sum() > 50 else None, mean_torque=round(float(np.abs(T[big]).mean()), 1) if big.sum() > 50 else None)
        x = f["fit"][J]["law"]; g = avg5(np.gradient(avg5(d["V"][a:, j]), DT)); go = np.abs(v) > .05; o["size_nm"] = dict(rotor_inertia=round(float((x[5] * np.abs(g))[go].mean()), 2), dry=round(float((x[2] + x[3] * np.abs(T))[go].mean()), 2), drag=round(float((x[4] * np.abs(v))[go].mean()), 2))      # average size while moving
        if a: o["look_alike"] = round(twins(d, j, a), 3)
        out[J] = o
    more = {} if a else dict(second_half={J: round(float(np.abs(p[f"law/{J}"][len(d["t"]) // 2:] - d["T"][len(d["t"]) // 2:, j]).mean()), 4) for j, J in enumerate(JOINTS)})      # same rows as the fresh fit's score
    return dict(**more, mission=f["mission"], fitted_on=f["fitted_on"], frozen_utc=f["frozen_utc"], walking_share=round(float(w.mean()), 3), joints=out)


# ---------------------------------------------------------------- UR5
def ur(): z = np.load(OUT / "ur5.npz"); return {k: z[k] for k in z.files}
def ch(x, k): return x[:, UR[k]:UR[k] + 6]
def payload(run): return (1.6 if "16lb" in run else 4.5) * LB


def freeze_arm():
    R = ur(); r = {m: M.arm(RAW / "ur", m) for m in {payload(k) for k in R}}; J = range(6)
    mot = {k: (ch(x, "v_ask"), ch(x, "a_ask"), M.loads(r[payload(k)], np.radians(ch(x, "q_ask")), ch(x, "v_ask"), ch(x, "a_ask"))) for k, x in R.items()}; act = {k: ch(R[k], "i") for k in FIT_RUNS}; ask = {k: ch(x, "i_ask") for k, x in R.items()}; del R
    fit, none, line = [], [], []
    for j in J:
        parts = [(*(z[:, j] for z in mot[k]), act[k][:, j]) for k in FIT_RUNS]; fit.append(M.fit_need(parts)); none.append(M.fit_need(parts, False)); line.append([np.concatenate([p[3] for p in parts]).mean()])
    p = {}
    for k in sum(GROUPS.values(), ()):
        p[f"load/{k}"] = mot[k][2]; p[f"maker/{k}"] = ask[k]
        for n, f in (("law", fit), ("none", none)): p[f"{n}/{k}"] = np.stack([M.need(f[j], *(z[:, j] for z in mot[k])) for j in J], 1)
        p[f"mean/{k}"] = np.tile(np.array(line)[:, 0], (len(ask[k]), 1))
    freeze("arm", p, dict(fitted_on=FIT_RUNS, names="k_nm_a zero_a f0_nm f1 drag_nm_s kgm2".split(), fit=dict(law=np.array(fit).tolist(), none=np.array(none).tolist(), mean=line)))


def align(x, y):
    """Best shift between two runs of one program, from the commanded angles only."""
    a, b = ch(x, "q_ask"), ch(y, "q_ask"); best = None
    for s in range(-3500, 3501, 5):
        A, B = (a[s:], b) if s >= 0 else (a, b[-s:]); n = min(len(A), len(B))
        if n < 1500: continue
        e = np.abs(A[:n:10] - B[:n:10]).mean(); best = min(best or (9e9, 0), (e, s))
    s0 = best[1]
    for s in range(s0 - 5, s0 + 6): A, B = (a[s:], b) if s >= 0 else (a, b[-s:]); n = min(len(A), len(B)); best = min(best, (np.abs(A[:n] - B[:n]).mean(), s))
    return best


def score_arm():
    f, p = opened("arm"); R = ur(); k = np.array(f["fit"]["law"])[:, 0]; out = dict(frozen_utc=f["frozen_utc"], nm_per_a=k.round(2).tolist(), groups={}, repeat={}); per = lambda e: np.abs(e).mean(0).round(4).tolist()
    for g, runs in GROUPS.items():
        i = np.concatenate([ch(R[r], "i") for r in runs]); o = dict(mean_abs_current=per(i))
        for m in ("law", "none", "maker", "mean"): e = np.concatenate([p[f"{m}/{r}"] for r in runs]) - i; o[m] = dict(mae_a=per(e), mae_nm=(np.abs(e).mean(0) * k).round(3).tolist(), rms_a=np.sqrt((e**2).mean(0)).round(4).tolist())
        s = np.concatenate([np.abs(ch(R[r], "v")) < .005 for r in runs]); e = np.abs(np.concatenate([p[f"law/{r}"] for r in runs]) - i); o["law"]["still_mae_nm"] = [round(float(e[s[:, j], j].mean() * k[j]), 3) for j in range(6)]; o["law"]["moving_mae_nm"] = [round(float(e[~s[:, j], j].mean() * k[j]), 3) if (~s[:, j]).any() else None for j in range(6)]
        if g == "repeat": t = np.concatenate([p[f"load/{r}"] for r in runs]) - np.concatenate([ch(R[r], "T_ask") for r in runs]); o["body_against_maker_nm"] = per(t)
        out["groups"][g] = o
    for c in ("halfspeed16lb", "fullspeed16lb", "halfspeed45lb", "fullspeed45lb", "coldstarthalfspeed45lb", "coldstartfullspeed45lb"):
        E, Q, how = [], [], []
        for a, b in ((1, 2), (1, 3), (2, 3)):
            x, y = R[f"{c}{a}"], R[f"{c}{b}"]; e, s = align(x, y); x, y = (x[s:], y) if s >= 0 else (x, y[-s:]); n = min(len(x), len(y)); ok = np.abs(ch(x[:n], "q_ask") - ch(y[:n], "q_ask")).max(1) < .2; how.append([s, n, round(float(e), 3), round(float(ok.mean()), 3)])
            E.append((ch(x[:n], "i") - ch(y[:n], "i"))[ok]); Q.append(((ch(x[:n], "q") - ch(x[:n], "q_ask")) - (ch(y[:n], "q") - ch(y[:n], "q_ask")))[ok])
        out["repeat"][c] = dict(shift_samples_gap_share=how, current_a=per(np.concatenate(E)), torque_nm=(np.abs(np.concatenate(E)).mean(0) * k).round(3).tolist(), one_run_nm=(np.abs(np.concatenate(E)).mean(0) * k / np.sqrt(2)).round(3).tolist(), tracking_mrad=(np.radians(np.abs(np.concatenate(Q)).mean(0)) * 1e3).round(4).tolist())
    return out


# ---------------------------------------------------------------- UR5 heat
STEP = .5
def session(R, runs, hidden):
    """Runs on one clock with gaps. Current during a gap: that of the two runs beside it at rest, an assumption."""
    t0 = R[runs[0]][0, 0]; t1 = R[runs[-1]][-1, 0]; t = np.arange(t0, t1, STEP); i2, T, seen = np.full((len(t), 6), np.nan), np.full((len(t), 6), np.nan), np.zeros(len(t), int); rest = {}
    for n, r in enumerate(runs):
        x = R[r]; k = np.clip(((x[:, 0] - t0) / STEP).astype(int), 0, len(t) - 1); c = np.bincount(k, minlength=len(t)); on = c > 0; s = np.abs(ch(x, "v_ask")).max(1) == 0; rest[n] = (ch(x, "i")[s]**2).mean(0)
        for j in range(6): i2[on, j] = np.bincount(k, ch(x, "i")[:, j]**2, len(t))[on] / c[on]; T[on, j] = (np.nan if r in hidden else 1) * np.bincount(k, ch(x, "temp")[:, j], len(t))[on] / c[on]
        seen[on] = n + 1
    gap = seen == 0; last = np.maximum.accumulate(seen)
    for k in np.flatnonzero(gap): i2[k] = .5 * (rest[last[k] - 1] + rest[min(last[k], len(runs) - 1)])
    return t - t0, i2, T, seen


def freeze_heat():
    R = ur(); hid = COLD[3:]; t, i2, T, seen = session(R, COLD, hid); rows = (seen >= 1) & (seen <= 3); p, fit = {}, {}
    # The warm session is predicted from its first reading alone, with the cold session's numbers and room temperature.
    tw, iw, Tw, sw = session(R, WARM[:3] + WARM[3:], WARM); start = ch(R[WARM[0]], "temp")[0]; del R
    for j in range(6):
        T0 = float(T[0, j])
        for name, idle in (("winding", False), ("idle", True)): x = M.fit_heat(i2[:, j], T[:, j], rows, T0, STEP, idle); fit[f"{name}/{j}"] = x.tolist(); p[f"{name}/cold/{j}"] = M.heat(x, i2[:, j], T0, STEP); p[f"{name}/warm/{j}"] = M.heat(x, iw[:, j], float(start[j]), STEP)
        p[f"flat/cold/{j}"] = np.full(len(t), T[rows, j][-1]); p[f"flat/warm/{j}"] = np.full(len(tw), start[j]); a = np.polyfit(t[rows], T[rows, j], 1); p[f"trend/cold/{j}"] = np.polyval(a, t)
    freeze("heat", p, dict(fitted_on=COLD[:3], names="K/s per A2, K/s idle, time constant s, room C", fit=fit))


def score_heat():
    f, p = opened("heat"); R = ur(); out = dict(frozen_utc=f["frozen_utc"], fit=f["fit"])
    for s, runs, lo in (("cold", COLD, 4), ("warm", WARM, 2)):
        t, i2, T, seen = session(R, runs, ()); k = seen >= lo; o = dict(seconds=round(float(t[-1])), rise_k=[round(float(T[k, j][-1] - T[seen > 0, j][0]), 2) for j in range(6)], mean_i2=i2.mean(0).round(3).tolist())
        for m in ("winding", "idle", "flat") + (("trend",) if s == "cold" else ()): o[m] = dict(mae_k=[round(float(np.abs(p[f"{m}/{s}/{j}"][k] - T[k, j]).mean()), 2) for j in range(6)], end_k=[round(float(p[f"{m}/{s}/{j}"][k][-1] - T[k, j][-1]), 2) for j in range(6)])
        out[s] = o
    return out


def score():
    r = dict(label="published measurements by others; predictions are our simulation", scored_utc=now(), walks={f.stem: score_walk(f.stem) for f in sorted(FROZEN.glob("*-20*.json"))})
    if (FROZEN / "arm.json").exists(): r["arm"] = score_arm()
    if (FROZEN / "heat.json").exists(): r["heat"] = score_heat()
    (HERE / "results.json").write_text(json.dumps(r, indent=1) + "\n")


def main(a):
    if a[0] == "score": score()
    elif a[1] == "arm": freeze_arm()
    elif a[1] == "heat": freeze_heat()
    else: freeze_walk(a[2], moved=a[1] == "moved")


if __name__ == "__main__": main(sys.argv[1:])
