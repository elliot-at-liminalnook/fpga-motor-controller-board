"""Pass, fail or cannot tell, and what changed since last time. SPDX-License-Identifier: MIT"""
import math
import numpy as np

ORDER = ["pass", "cannot tell", "fail"]
def worst(v): return max(v, key=ORDER.index, default="cannot tell")


def measure(c, t, x):
    k = c["measure"]
    if k == "rms": return float(np.sqrt(np.mean(x**2)))
    if k == "max_abs": return float(np.max(np.abs(x)))
    if k == "mean": return float(np.mean(x))
    if k == "final": return float(x[-1])
    if k == "std": return float(np.std(x))
    if k == "travel": return float(np.ptp(x))
    if k == "first_time_above": i = np.flatnonzero(np.abs(x) > c["above"]); return float(t[i[0]]) if len(i) else math.inf
    y = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)))); f = np.fft.rfftfreq(len(x), t[1] - t[0]); y[f < 20] = 0; return float(f[np.argmax(y)])      # tone_hz: strongest above 20 Hz


def score(c, trace):
    """One check. Missing or broken data is 'cannot tell', never 'pass'."""
    out = dict(name=c["name"], measure=c["measure"], limit=c.get("limit"), at_least=c.get("at_least"), why=c["why"], value=None, verdict="cannot tell")
    miss = [s for s in (c["signal"], c.get("minus")) if s and s not in trace]
    if miss: return out | dict(note=f"no {miss[0]} in this run")
    t = trace["t"]; w = (t >= c.get("from_s", 0.) - 1e-9) & (t <= c.get("to_s", math.inf) + 1e-9); x = trace[c["signal"]] - (trace[c["minus"]] if "minus" in c else 0.)
    if w.sum() < 2: return out | dict(note="no samples in the time window")
    if not np.isfinite(x[w]).all(): return out | dict(note=f"{int((~np.isfinite(x[w])).sum())} of {int(w.sum())} samples are missing")
    v = measure(c, t[w], x[w]); ok = v <= c.get("limit", math.inf) and v >= c.get("at_least", -math.inf)
    return out | dict(value=v if math.isfinite(v) else str(v), verdict="pass" if ok else "fail")


def compare(old, new, drift=.05):
    """Two results of one scenario and level. -> list of (kind, text). 'worse' and 'rule' need a person; 'moved' is a number that shifted
    by more than drift (5 %, as gate G8) of its limit. A rule that was relaxed, dropped or renamed is reported even if everything passes."""
    out = []; a, b = ({c["name"]: c for c in r["checks"]} for r in (old, new))
    if old["status"] != new["status"]: out.append(("worse" if new["verdict"] != "pass" else "moved", f"ended '{new['status']}', was '{old['status']}'"))
    if old.get("expect") != new.get("expect"): out.append(("rule", f"expected ending changed from '{old.get('expect')}' to '{new.get('expect')}'"))
    for n in a.keys() | b.keys():
        x, y = a.get(n), b.get(n)
        if y is None: out.append(("rule", f"{n}: check is gone")); continue
        if x is None: out.append(("rule", f"{n}: new check")); continue
        if any(x[k] != y[k] for k in ("limit", "at_least", "measure")): out.append(("rule", f"{n}: rule changed from {x['measure']} {x['limit']}/{x['at_least']} to {y['measure']} {y['limit']}/{y['at_least']}"))
        if x["verdict"] != y["verdict"]: out.append(("worse" if ORDER.index(y["verdict"]) > ORDER.index(x["verdict"]) else "better", f"{n}: {x['verdict']} -> {y['verdict']} ({x['value']} -> {y['value']})")); continue
        lim = x["limit"] if x["limit"] is not None else x["at_least"]
        if isinstance(x["value"], float) and isinstance(y["value"], float) and abs(x["value"] - y["value"]) > drift * abs(lim): out.append(("moved", f"{n}: {x['value']:.6g} -> {y['value']:.6g}, limit {lim}"))
    return sorted(out, key=lambda x: ("worse", "rule", "moved", "better").index(x[0]))
