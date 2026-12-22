"""Checks added after an outside review of REVENEW: what our earlier counts left out and where our two leg results stop holding. SPDX-License-Identifier: MIT
  independent/commercial/bin/light python3 -B -m independent.commercial.studies.revenew.review        -> review.json, about a minute
Counts are from the project's committed rows at pin.NEW. Leg results are our simulation."""
import json
import numpy as np
from . import five, pin, plant
F = float; RATIOS = (8, 10, 12, 14)


def healthy():
    """Healthy runs the monitor stopped, set by set and rule by rule. The third set was missing from five.stop()."""
    A = pin.table("adjacent_held-trials.csv.gz"); L = pin.table("alarm_held-trials.csv.gz"); D = pin.table("travel-drive.csv.gz"); G = pin.table("logic-streams.csv"); ordinary = {r["episode"] for r in A if r["group"] == "ordinary"}
    by = lambda R: {k: [sum(int(r["false"]) for r in R if r["group"] == "ordinary" and r["kind"] == k), sum(r["group"] == "ordinary" and r["kind"] == k for r in R)] for k in sorted({r["kind"] for r in R})}
    T = [r for r in D if r["event"] == "-" and r["episode"] in ordinary]; hit = [r for r in T if r["old_false"] == "1"]; run = [r for r in D if r["event"] == "-"]
    a, l = by(A), by(L); logic = [r for r in G if r["group"] == "ordinary"]; zero = {k: v for k, v in l.items() if not k.startswith("repeat")}
    pairs = {(r["motor"], r["index"]) for r in T}; bad = sorted({f"{r['motor']} device {r['index']}, reader {r['reader']}" for r in hit})
    return dict(motions=sorted(ordinary), logic=[sum(int(r["false"]) for r in logic), len(logic)], adjacent=a, alarm=l, newest=[len(hit), len(T)], newest_seconds=sum(int(r["inputs"]) for r in T) / 6e4,
                newest_start_up=sum(int(r["original"]) < 60 for r in hit), pairs=[len(bad), len(pairs)], pairs_interval=five.wilson(len(bad), len(pairs)), which=bad,
                pooled=[len(hit) + a["index"][0] + max(v[0] for v in zero.values()) + sum(int(r["false"]) for r in logic), len(T) + a["index"][1] + 528 + len(logic)],
                all_fault_free=[sum(int(r["old_false"]) for r in run), len(run)], all_unwanted=sum(int(r["old_false"]) for r in D))


def notice():
    """Time from the fault to the monitor's decision, in the 160 cases of the stop table."""
    e = np.array([F(r["elapsed_us"]) for r in pin.table("intervene-states.csv.gz") if F(r["delay_us"]) == 0]); return dict(cases=len(e), median_us=F(np.median(e)), over_1ms=int((e > 1000).sum()), longest_ms=F(e.max()) / 1e3)


def scale():
    """docs/rev-e/SCALE.md prints these; read them from its table instead of copying by hand."""
    out = {}
    for line in pin.text("docs/rev-e/SCALE.md").splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if len(c) == 5 and c[1].isdigit(): out[c[0]] = dict(hidden=int(c[1]), late=int(c[4]))
    return out


def ratios():
    m = json.loads((pin.HERE / "landing.json").read_text())["result"]["M83"]; g = lambda n, k: m[str(n)]["ours"][k]
    return {f"14:1 against {n}:1": dict(worst=g(14, "worst_N") / g(n, "worst_N"), mean=g(14, "mean_N") / g(n, "mean_N")) for n in (8, 10, 12)}


def rows(): return [r for r in pin.table("land_confirmation-runs.csv.gz") if r["motor"] == "M83" and r["gear"] == "12"]


def delay(dt=1e-5):
    """How late the drive may act before M83 landings stop settling, per gear ratio."""
    R = rows(); return {f"{g}:1": {f"{d * 1e3:g} ms": int(plant.land(five.setup(R, g), dt=dt, delay=d)["settled"].sum()) for d in (1e-4, 1e-3, 2e-3, 5e-3)} for g in RATIOS} | {"of": len(R)}


def delay_by_motor(dt=1e-5):
    """The same for the project's own twelve motor and gear pairs."""
    R = pin.table("land_confirmation-runs.csv.gz"); out = {}
    for d in (1e-4, 1e-3):
        s = plant.land(five.setup(R), dt=dt, delay=d)["settled"]
        for r, ok in zip(R, s): k = f"{r['motor']} {r['gear']}:1"; out.setdefault(k, {}); out[k][f"{d * 1e3:g} ms"] = out[k].get(f"{d * 1e3:g} ms", 0) + int(ok)
    return out


def catch(size="80", gear=14, speed=1.2, torque=1., cut=.015, dt=2e-5):
    """Of nine cases (three frictions, three foot clearances), how many the motor brake stops within travel."""
    sizes = {r["size"]: dict(r, nominal_Nm=F(r["nominal_Nm"]) * torque) for r in pin.table("cobot.csv", "reve/reference/")}; k = {r["motor"]: F(r["force_per_A"]) * .14 / F(r["gear"]) for r in pin.table("land_confirmation-runs.csv.gz")}
    grid = [(d, e) for d in (4., 8., 14.) for e in (.003, .006, .009)]; o = five.brake_case([(size, "M83", gear)] * 9, sizes, k, drag=np.array([d for d, _ in grid]), entry=np.array([e for _, e in grid]), speed=speed, cut=cut, dt=dt); return int(o["locked"].sum())


def brakes():
    B = {"80": "4 N·m", "100": "9 N·m"}; out = {}
    for s, n in B.items():
        for g in (12, 14): out[f"{n} at {g}:1"] = dict(speed={f"{v} m/s": catch(s, g, speed=v) for v in (1., 1.2, 1.3, 1.4, 1.6)}, torque={f"{t:.0%}": catch(s, g, torque=t) for t in (1., .9, .8, .6)}, cut={f"{c} ms": catch(s, g, cut=c / 1e3) for c in (5, 15, 50)})
    return out


def limit(size="80", gear=14, lo=1., hi=1.6):
    """Fastest approach at which all nine are still caught, to 0.01 m/s."""
    while hi - lo > .01: mid = (lo + hi) / 2; lo, hi = (mid, hi) if catch(size, gear, speed=mid) == 9 else (lo, mid)
    return round(lo, 2)


def main():
    out = dict(pin=pin.NEW, label="counts: the project's simulation rows. landing, delay and brakes: our simulation", healthy=healthy(), notice=notice(), scale=scale(), ratios=ratios(), delay=delay(), delay_by_motor=delay_by_motor(), brakes=brakes(), fastest_all_caught_m_s={"4 N·m at 14:1": limit()},
               slower_processor={k: [int(r["worst"]), int(r["slowest"])] for r in pin.table("allocation-timing.csv") if r["cpu"] == "m4" and r["screen"] == "1" for k in [" ".join(r[q] for q in ("path", "reading", "n", "cost"))]}, later_commits=[l.split("\t") for l in pin.git("log", "--reverse", "--format=%h%x09%cI%x09%s", f"{pin.NEW}..{LATER}").decode().splitlines()])
    (pin.HERE / "review.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n"); print(json.dumps(out, indent=1, ensure_ascii=False))


LATER = "1a6bb999"          # newest commit when this was written; listed, not read


if __name__ == "__main__": main()
