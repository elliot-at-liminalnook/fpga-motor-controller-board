"""Did the real joint do what the simulation said beforehand? Reports gates R1 to R4 (SPEC section 6). SPDX-License-Identifier: MIT
  python3 -m independent.commercial.openstack.path.compare predict swing out.json          run the scenario at both fast levels, write the prediction
  ... compare score prediction.json RUN_FOLDER bench.json out.json                         score a recorded run against it

Order matters: the prediction carries the time it was made and the hashes of robot, script and scenario. A run that started
before it, or used other files, is refused. A run from a simulator is scored for practice, and ladder.py will not take it."""
import datetime, hashlib, json, math, sys
from pathlib import Path
import numpy as np
LIMITS = dict(R1=dict(median=.10, p99=.25), R2=dict(noise=1.5, torque=.05), R3=dict(angle_rad=2e-3, ring_kd=.25, ring_hz=.15), R4=dict(period=.02, torque=.05))      # SPEC section 6
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


class Refused(Exception): "Not a fair comparison."


def share(a, b): return abs(a / b - 1) if b else math.inf


def lag_error(tr, n):
    """How far the joint is from its target, counted from the moment the target first moves. Runs may not be compared by the clock:
    a drive takes 18 to 40 ms to switch on, which put two good runs 25 mrad apart (a test keeps that case)."""
    a = tr[f"seen/{n}/ask_rad"]; a0 = a[np.flatnonzero(np.isfinite(a))[0]]; k = np.flatnonzero(np.abs(a - a0) > 1e-4)
    if not len(k): raise Refused(f"{n}: the target never moves")
    return tr["t"][k[0]:] - tr["t"][k[0]], tr[f"seen/{n}/q_rad"][k[0]:] - a[k[0]:]


def swing_error(a, b, names):
    """Worst joint: RMS difference between the two runs' distances from target. Blind to a wrong starting angle, which fit.py checks."""
    out = []
    for n in names:
        (ta, x), (tb, y) = lag_error(a, n), lag_error(b, n); t = ta[ta <= min(ta[-1], tb[-1])]
        if len(t) < 10: raise Refused("less than ten common samples")
        out.append(float(np.sqrt(np.mean((x[:len(t)] - y[np.clip(np.searchsorted(tb, t + 1e-9, "right") - 1, 0, None)])**2))))
    return max(out)


def gates(pred, seen):
    """pred, seen: plain numbers. Missing on either side -> 'cannot tell'. -> {gate: {verdict, parts}}"""
    L, both = LIMITS, lambda *k: all(x in pred and x in seen and np.all(np.isfinite(pred[x])) and np.all(np.isfinite(seen[x])) for x in k); out = {}
    def part(g, name, ok, val, lim): out.setdefault(g, {})[name] = dict(value=val, limit=lim, verdict="cannot tell" if ok is None else "pass" if ok else "fail")
    def rel(g, name, key, lim): v = share(seen[key], pred[key]) if both(key) else None; part(g, name, None if v is None else v <= lim, v, lim)
    enough = both("reply_us") and len(seen["reply_us"]) >= 1000                                                  # a 99th percentile of fewer is a guess
    for name, q, lim in (("median", 50, L["R1"]["median"]), ("p99", 99, L["R1"]["p99"])): v = share(np.percentile(seen["reply_us"], q), np.percentile(pred["reply_us"], q)) if enough else None; part("R1", name, None if v is None else v <= lim, v, lim)
    v = max(seen["noise_a"] / pred["noise_a"], pred["noise_a"] / seen["noise_a"]) if both("noise_a") and min(seen["noise_a"], pred["noise_a"]) > 0 else None; part("R2", "noise", None if v is None else v <= L["R2"]["noise"], v, L["R2"]["noise"]); rel("R2", "torque", "torque_per_amp", L["R2"]["torque"])
    v = seen.get("swing_rms_rad"); part("R3", "angle", None if v is None or not math.isfinite(v) else v <= L["R3"]["angle_rad"], v, L["R3"]["angle_rad"]); rel("R3", "ring onset", "ring_kd", L["R3"]["ring_kd"]); rel("R3", "ring tone", "ring_hz", L["R3"]["ring_hz"])
    rel("R4", "pendulum period", "period_s", L["R4"]["period"]); rel("R4", "holding torque", "hold_nm", L["R4"]["torque"])
    worst = lambda p: "fail" if any(x["verdict"] == "fail" for x in p.values()) else "cannot tell" if any(x["verdict"] == "cannot tell" for x in p.values()) else "pass"
    return {g: dict(verdict=worst(p), parts=p) for g, p in out.items()}


def files_of(r): return {k: v for k, v in r["sha256"].items()}


def predict(scenario, levels=("joint", "switch"), bench=None):
    """bench: other predicted numbers (reply_us, noise_a, torque_per_amp, ring_kd, ring_hz, period_s, hold_nm), with their source."""
    from ..interface import run
    out = dict(made_utc=now(), scenario=scenario, bench=bench or {}, runs={})
    for l in levels: r, tr = run.execute(scenario, l, out=False); names = list(r["levels"]); out["runs"][l] = dict(verdict=r["verdict"], label=r["label"], t=tr["t"].tolist(), seen={f"seen/{n}/{c}": [None if x != x else x for x in tr[f"seen/{n}/{c}"].tolist()] for n in names for c in ("q_rad", "ask_rad")}); out["sha256"] = files_of(r)
    return out


def score(pred, result, trace, bench=None, started_utc=None):
    """result, trace: what interface/run.py returned or stored for the recorded run."""
    if files_of(result) != pred["sha256"]: raise Refused("robot, script or scenario changed since the prediction")
    if not started_utc: raise Refused("say when the recording started")
    if datetime.datetime.fromisoformat(started_utc) <= datetime.datetime.fromisoformat(pred["made_utc"]): raise Refused("the prediction was made after the recording")
    real = result.get("level") == "real" and result.get("label") == "measurement"; out = dict(evidence="measurement" if real else "simulation", scenario=pred["scenario"], predicted_utc=pred["made_utc"], started_utc=started_utc, by_level={})
    for l, r in pred["runs"].items():
        p = {"t": np.array(r["t"]), **{k: np.array(v, float) for k, v in r["seen"].items()}}; names = sorted({k.split("/")[1] for k in r["seen"]})
        out["by_level"][l] = gates(pred["bench"], {**(bench or {}), "swing_rms_rad": swing_error(p, trace, names)})
    out["gates"] = out["by_level"]["joint" if "joint" in out["by_level"] else next(iter(out["by_level"]))]; return out


def main(a):
    if a[0] == "predict": r = predict(a[1]); Path(a[2]).write_text(json.dumps(r) + "\n"); print(f"{a[2]}: sha256 {hashlib.sha256(Path(a[2]).read_bytes()).hexdigest()}. Commit it before you measure."); return 0
    pred = json.loads(Path(a[1]).read_text()); f = Path(a[2]); b = json.loads(Path(a[3]).read_text()); r = score(pred, json.loads((f / "run.json").read_text()), dict(np.load(f / "trace.npz")), b.get("numbers"), b.get("started_utc")); Path(a[4]).write_text(json.dumps(r, indent=1) + "\n")
    print(f"evidence: {r['evidence']}"); [print(f"{g}: {x['verdict']}   " + ", ".join(f"{n} {p['verdict']}" for n, p in x["parts"].items())) for g, x in r["gates"].items()]; return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
