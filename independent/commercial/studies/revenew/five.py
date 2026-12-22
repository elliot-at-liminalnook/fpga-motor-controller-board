"""Recompute the five newer Revision E results that bear most on buy or build.

Inputs are the project's committed result rows at pin.NEW. The counting, resampling, hand sums and
leg model here are ours. Run from the repository root:
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.revenew.five landing
Parts: fingers, fastloop, stop, landing, brakes. Each writes its own JSON file here.
"""
import collections, json, math, sys
from functools import lru_cache
import numpy as np
from . import pin, plant

F = float
HOURS500 = 500 * 3600.


def wilson(k, n, z=1.96):
    p = k / n
    mid, half = p + z * z / 2 / n, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return [(mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)]


# 1 ---------------------------------------------------------------- fingertip
def fingers():
    key = lambda r: (r["seed"], r["pair"])

    def kept(refs, cands, jobs):
        """Counts [reference successes, kept by the candidate] per group of twelve pairs."""
        find = {key(r): r for r in cands}
        out = collections.defaultdict(lambda: np.zeros((len(jobs), 2)))
        for r in refs:
            g = out[r["page"], r["robot"]]
            parts = [(r, None)] + [(a, i) for i, a in enumerate(r["axes"])]
            for a, i in parts:
                for j, name in enumerate(jobs):
                    if a["jobs"].get(name, {}).get("success"):
                        c = find[key(r)]
                        c = c if i is None else c["axes"][i]
                        g[j] += [1, c["jobs"][name]["success"]]
        return np.array([out[k] for k in sorted(out)])

    jobs = [str(i) for i in range(1, 11)]
    common = kept(pin.lines("grip_reference_common.jsonl.gz"), pin.lines("grip_robust_common.jsonl.gz"), jobs)
    rare = kept(pin.lines("grip_reference_extra.jsonl.gz"), pin.lines("grip_robust_extra.jsonl.gz"), ["7"])
    rate = lambda a: a[..., 1] / a[..., 0]
    whole = common.sum(0)
    fam = rate(whole)
    fam[6] = rate(rare.sum(0))[0]
    rng = np.random.default_rng(20261222)
    draws = np.empty((5000, 10))
    for i in range(5000):
        draws[i] = rate(common[rng.integers(0, len(common), len(common))].sum(0) + 1e-12)
        draws[i, 6] = rate(rare[rng.integers(0, len(rare), len(rare))].sum(0))[0]
    mean = draws.mean(1)
    loads = [r for r in pin.table("grip_score-loads.csv") if r["refused"] == "0"]
    spare = np.array([F(r["spare_N"]) for r in loads])
    won = np.array([r["success"] == "1" for r in loads])
    best = max(((won == (spare > c)).sum(), c) for c in np.arange(0, 1.4, .01))
    k, n = map(int, rare.sum(0)[0][::-1])
    others = np.delete(fam, 6).sum()
    return dict(families=[round(F(x), 4) for x in fam], mean=F(fam.mean()),
                interval=[F(x) for x in np.quantile(mean, [.025, .975])],
                recovered=k, of=n, recovery_interval=wilson(k, n),
                alarms_ms=dict(collections.Counter(r["alarm"] for r in loads)),
                lost=int((~won).sum()), lost_spare_max_N=F(spare[~won].max()),
                won_spare_min_N=F(spare[won].min()),
                split_N=round(F(best[1]), 2), split_right=int(best[0]), split_of=len(loads),
                recovery_needed_for_mean_90=F(9.0 - others),
                hand_mean=F((others + 34 / 60) / 10))


# 2 ---------------------------------------------------------------- 60 kHz on one processor
def fastloop():
    rows = pin.table("held_cpu-cases.csv.gz")
    modes = {r["mode"]: r for r in pin.table("held_cpu-modes.csv")}
    base = collections.defaultdict(list)
    for r in rows:
        base[r["mode"], r["condition"]].append(r)
    ordinary = collections.defaultdict(set)
    for mode in modes:                    # the 1,008 are seven motions of 144 each
        for (m, c), v in base.items():
            if m == mode and len(v) == 144:
                ordinary[mode].add(c)
    ok = lambda r: (r["valid"] == "1" and r["fault"] == "0.0" and r["calibration"] == "1" and r["exceeded"] == "0"
                    and F(r["torque_rms"]) <= 2 and F(r["torque_peak"]) <= 5)
    count = {}
    for m in modes:
        use = [r for c in ordinary[m] for r in base[m, c]]
        light = {c: sum(map(ok, base[m, c])) for c in sorted(ordinary[m])}
        count[m] = dict(trials=len(use), passes=sum(map(ok, use)), project=int(modes[m]["meets"]), by_motion=light)
    # Hand schedule of the last slot, in processor clocks at 480 MHz.
    t = {(r["cpu"], r["task"], int(r["slot"])): r for r in pin.table("ahead-tasks.csv")}
    ch = {(r["cpu"], int(r["n"])): r for r in pin.table("gather-chunks.csv") if r["table_enabled"] == "0"}
    late = {}
    for cost, early in (("table", 10), ("busy", 0)):
        ready = (7 + 12 - .5) * 320 + 124 + 80          # middle of reading 19, convert, move
        tail = int(ch["m7", 12 - early][cost]) + int(t["m7", "issue", 0][cost]) + 240
        late[cost] = 8000 - ready - tail
    total = lambda cpu, cost, over: over + sum(int(r[cost]) for (c, _, _), r in t.items() if c == cpu)
    bare = {c: total("m4", c, 0) for c in ("optimistic", "table", "busy")}
    return dict(modes=count, hand_margin_clocks=late, hand_margin_us={k: v / 480 for k, v in late.items()},
                project_margin=[{k: r[k] for k in ("cost", "early", "worst", "slowest", "total")}
                                for r in pin.table("allocation-timing.csv")
                                if (r["cpu"], r["path"], r["reading"], r["n"]) == ("m7", "early", "raw", "12")],
                g474=dict(clock_limit=8400, control_only=bare,
                          note="control tasks alone, before reading the converter, entry, messages or protection"))


# 3 ---------------------------------------------------------------- how fast a stop must be, and false stops
def stop():
    case = collections.defaultdict(dict)
    for r in pin.table("intervene-states.csv.gz"):
        case[r["number"]][F(r["delay_us"])] = r
    delays = sorted(next(iter(case.values())))
    at = {d: dict(reversed=sum(int(c[d]["reversed"]) for c in case.values()),
                  high=sum(int(c[d]["high"]) for c in case.values()),
                  worst_A=max(F(c[d]["peak"]) for c in case.values())) for d in delays}
    mono = all(int(c[a][k]) <= int(c[b][k]) for c in case.values() for k in ("reversed", "high")
               for a, b in zip(delays, delays[1:]))

    def between(us):
        lo, hi = max(d for d in delays if d <= us), min(d for d in delays if d >= us)
        return dict(us=us, reversed=[at[lo]["reversed"], at[hi]["reversed"]], high=[at[lo]["high"], at[hi]["high"]])

    # Hand bound: current cannot climb faster than twice the supply across the smaller inductance.
    worst = max((F(c[20.0]["peak"]) - F(c[5.0]["peak"])) /
                (2 * F(c[5.0]["bus"]) / min(F(c[5.0]["Lq"]), F(c[5.0]["Lu"])) * 15e-6) for c in case.values())
    healthy = {}
    for name, f, kind in (("logic", "logic-streams.csv", None), ("adjacent", "adjacent_held-trials.csv.gz", "kind"),
                          ("alarm", "alarm_held-trials.csv.gz", "kind")):
        rows = [r for r in pin.table(f) if r["group"] == "ordinary"]
        if kind:
            first = rows[0][kind]
            rows = [r for r in rows if r[kind] == first]
        healthy[name] = dict(trials=len(rows), seconds=sum(int(r["inputs"]) for r in rows) / 60000)
    odd = [r for r in pin.table("adjacent_held-trials.csv.gz") if r["group"] == "changed" and r["kind"] == "index"]
    seconds = sum(h["seconds"] for h in healthy.values())
    return dict(cases=len(case), by_delay_us=at, monotone=mono,
                reset_typical=between(14.9), reset_worst=between(61.4),
                detect_1ms="beyond the 0.5 ms the project tabulates", hand_bound_used=worst,
                healthy=healthy, healthy_runs=sum(h["trials"] for h in healthy.values()), healthy_seconds=seconds,
                changed_machines=dict(of=len(odd), stopped=sum(int(r["false"]) for r in odd)),
                upper_false_stops_per_500h=3 / seconds * HOURS500,
                hours_needed_for_0_6=3 / .6 * 500)


# 4 ---------------------------------------------------------------- landing and gear ratio
@lru_cache(None)
def law():
    return {(r["motor"], r["gear"]): (F(r["frequency"]), F(r["zeta"])) for r in pin.table("land_confirmation-groups.csv")}


def setup(rows, gear=None, rotor=1.):
    g = lambda k: np.array([F(r[k]) for r in rows])
    ratio = g("gear") if gear is None else np.full(len(rows), F(gear))
    table = law()                          # use the project's own setting for that gear where it has one
    gains = np.array([table.get((r["motor"], f"{q:g}"), table[r["motor"], "12"]) for r, q in zip(rows, ratio)])
    return dict(body=g("body_kg"), foot=g("foot_kg"), reflected=rotor * g("inertia") * (ratio / g("lever")) ** 2,
                floor=g("floor_N_m"), damper=g("damper"), drag=8., entry=g("entry"), speed=g("speed"),
                push=g("coefficient") * ratio / g("lever"), nominal=g("force_per_A") * ratio / g("gear"),
                rate=gains[:, 0], damping=gains[:, 1], offset=g("noise"))


FLAG = 4 * 8.35 * plant.G


def landing(dt=1e-5):
    rows = pin.table("land_confirmation-runs.csv.gz")
    col = lambda k: np.array([F(r[k]) for r in rows])
    ours = plant.land(setup(rows), dt=dt)
    err = ours["peak"] / col("ground") - 1
    hand = plant.hand_peak(col("body_kg"), col("foot_kg"), col("reflected"), col("floor_N_m"),
                           np.sqrt(col("speed") ** 2 + 2 * plant.G * col("entry")))
    out = dict(runs=len(rows), project_settled=int(col("good").sum()), project_flags=int(col("impact").sum()),
               ours_settled=int(ours["settled"].sum()), ours_flags=int((ours["peak"] > FLAG).sum()),
               travel_agree=int(((~ours["survived"]) == (col("bad") > 0)).sum()),
               settled_agree=int((ours["settled"] == (col("good") > 0)).sum()),
               peak_error_median=F(np.median(abs(err))), peak_error_max=F(abs(err).max()),
               hand_ratio_median=F(np.median(hand / col("ground"))),
               hand_ratio_range=[F(x) for x in np.quantile(hand / col("ground"), [.05, .95])])
    out["slower_drive"] = {f"{1e3 * d:g} ms": int(plant.land(setup(rows), dt=dt, delay=d)["settled"].sum())
                           for d in (1e-4, 5e-4, 1e-3, 2e-3, 5e-3)}
    m83 = [r for r in rows if r["motor"] == "M83" and r["gear"] == "12"]

    def m83row(o):
        flag = o["peak"] > FLAG
        return dict(of=len(flag), settled=int(o["settled"].sum()), flagged=int(flag.sum()),
                    both=int((o["settled"] & ~flag).sum()), worst_N=F(o["peak"].max()), mean_N=F(o["peak"].mean()))

    out["M83_no_motor_same_peak"] = {}      # hardest force unchanged (1 %) when the motor never pushes
    for g in (8, 14):
        on, dead = (plant.land(setup(m83, g), dt=dt, limit=x)["peak"] for x in (60., 0.))
        out["M83_no_motor_same_peak"][str(g)] = dict(same=int((abs(dead / on - 1) < .01).sum()), of=len(on),
                                                    flagged_same=int(((abs(dead / on - 1) < .01) & (on > FLAG)).sum()), flagged=int((on > FLAG).sum()))
    out["M83"] = {str(g): dict(project=[int(r["good"]) for r in pin.table("land_confirmation-groups.csv")
                                        if r["motor"] == "M83" and r["gear"] == str(g)],
                               project_worst=[F(r["worst"]) for r in pin.table("land_confirmation-groups.csv")
                                              if r["motor"] == "M83" and r["gear"] == str(g)],
                               ours=m83row(plant.land(setup(m83, g), dt=dt)),
                               heavier_rotor=m83row(plant.land(setup(m83, g, 53 / 32), dt=dt)))
                  for g in (6, 8, 8.5, 10, 11.25, 12, 14, 16)}
    return out


# 5 ---------------------------------------------------------------- brake after a power loss while falling
PAIRS = (("D50", 16), ("D63", 12), ("M83", 6), ("M83", 8))
ROTOR = dict(D50=55e-6, D63=140e-6, M83=320e-6)


def brake_case(rows, sizes, constant, when=None, cut=.015, dt=1e-5, speed=1.2, drag=8., entry=.006):
    b = lambda k: np.array([F(sizes[s][k]) for s, _, _ in rows])
    tr = np.array([g / .14 for _, _, g in rows])
    k = np.array([constant[m] for _, m, _ in rows]) * tr
    gains = np.array([law()[m, str(g) if (m, str(g)) in law() else "12"] for _, m, g in rows])
    start, ninety = b("t11_ms") / 1e3, b("t1_ms") / 1e3
    if when is not None:
        start, ninety = np.full(len(rows), when), np.full(len(rows), when + 1e-4)
    p = dict(body=8 + b("kg"), foot=.35, speed=speed, floor=60e3, damper=45., drag=drag, entry=entry, push=k, nominal=k,
             reflected=(np.array([ROTOR[m] for _, m, _ in rows]) + b("inertia_micro") * 1e-6) * tr ** 2,
             rate=gains[:, 0], damping=gains[:, 1], offset=0.)
    return plant.land(p, dt=dt, cut=cut, brake=(b("nominal_Nm") * tr, start, ninety))


def brakes(dt=1e-5):
    H = pin.table("holding-results.csv.gz")
    S = {r["id"]: r for r in pin.table("holding-starts.csv.gz")}
    new = [r for r in H if (r["group"], r["case"], r["condition"]) == ("new", "power", "normal")]
    sizes = {r["size"]: r for r in pin.table("cobot.csv", "reve/reference/")}
    constant = {}
    for r in pin.table("land_confirmation-runs.csv.gz"):
        constant[r["motor"]] = F(r["force_per_A"]) * .14 / F(r["gear"])
    held = collections.Counter((r["size"], r["motor"], int(r["gear"])) for r in new if r["held"] == "1")
    rows = [(s, m, g) for s in sizes for m, g in PAIRS]
    o = brake_case(rows, sizes, constant, dt=dt)
    table = [dict(size=s, motor=m, gear=g, project_of_4=held[s, m, g], ours=int(l), stroke_mm=round(1e3 * F(d), 1))
             for (s, m, g), l, d in zip(rows, o["locked"], o["stroke"])]
    sharp = [r for r in table if r["project_of_4"] in (0, 4)]
    plan = [("80", "M83", 14), ("90", "M83", 14), ("100", "M83", 14)]
    q = brake_case(plan, sizes, constant, dt=dt)
    grid = [(d, e) for d in (4., 8., 14.) for e in (.003, .006, .009)]
    many = [(z, "M83", g, d, e) for z in ("80", "90", "100") for g in (8, 10, 12, 14) for d, e in grid]
    o9 = brake_case([m[:3] for m in many], sizes, constant, drag=np.array([m[3] for m in many]), entry=np.array([m[4] for m in many]), dt=dt)
    spread = collections.Counter()
    for m, l in zip(many, o9["locked"]):
        spread[f"{m[0]} at {m[2]}:1"] += int(l)
    quick = brake_case(rows, sizes, constant, when=1e-4, dt=dt)
    free = collections.Counter()
    for r in pin.table("arrest-runs.csv.gz"):
        if r["panel"] == "fresh" and r["case"] == "stuck":
            free[r["path"], "n"] += 1
            free[r["path"], "kept"] += r["fail"] == "0"
    # Hand sum, size 80 on M83 at 8:1: fall while waiting, then constant net braking force.
    J = (320e-6 + 25.609e-6) * (8 / .14) ** 2
    entry = math.sqrt(1.2 ** 2 + 2 * plant.G * .006)
    return dict(trials=len(new), static_enough=sum(int(r["pure"]) for r in new), captured=sum(held.values()),
                table=table, sharp_cells=len(sharp), sharp_agree=sum(r["ours"] == (r["project_of_4"] == 4) for r in sharp),
                at_14_to_1=[dict(size=s, locked=int(l), stroke_mm=round(1e3 * F(d), 1))
                            for (s, _, _), l, d in zip(plan, q["locked"], q["stroke"])],
                M83_of_9=spread, instant_brake_locks=int(quick["locked"].sum()), instant_of=len(rows), real_locks=int(o["locked"].sum()),
                no_support=dict(cases=free["free", "n"], stayed_in_travel=free["free", "kept"]),
                hand=hand_brake(4.0, 8, J, .0175))


def hand_brake(torque, gear, J, wait, body=8.52, v=1.0, start=.0075, lever=.14):
    """Free fall for `wait`, then a constant brake force. v is leg-shortening speed at the cut."""
    m = body + J
    pull = body * plant.G
    v1 = v + pull / m * wait
    fall = v * wait + pull / m * wait ** 2 / 2
    net = torque * gear / lever - pull
    slide = m * v1 ** 2 / 2 / net if net > 0 else math.inf
    return dict(start_mm=1e3 * start, wait_mm=1e3 * fall, slide_mm=1e3 * slide, total_mm=1e3 * (start + fall + slide),
                travel_mm=65.0)


PARTS = dict(fingers=fingers, fastloop=fastloop, stop=stop, landing=landing, brakes=brakes)


def main():
    for name in sys.argv[1:] or PARTS:
        out = dict(pin=pin.NEW, label="our simulation" if name in ("landing", "brakes") else "recomputed from the project's simulation rows",
                   result=PARTS[name]())
        (pin.HERE / f"{name}.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
