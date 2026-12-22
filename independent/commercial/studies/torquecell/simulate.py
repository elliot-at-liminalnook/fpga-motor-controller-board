# SPDX-License-Identifier: MIT
"""Calibrate each torque-measuring method with hanging weights, then score it on a later, hotter session.

Our simulation. Each "unit" is one physical sensor with its own random faults inside the limits in sources.csv.
The estimator sees only: raw sensor reading, temperature reading (lagging, 0.5 C noise), motor current, joint motion,
and the calibration weights as the user believes them. True torque is used only for scoring.
Recipes are chosen on selection units and reported once on confirmation units.
"""
import json, math, pathlib, sys
import numpy as np
try: from . import budget as B
except ImportError: import budget as B
S = B.S; HERE = pathlib.Path(__file__).resolve().parent
SEED = {"development": 71001, "selection": 72001, "confirmation": 75001}; UNITS = {"development": 8, "selection": 16, "confirmation": 32}
# Retired: 73001 (seen while the sensor model was corrected) and 74001 (seen by the author and a reviewer before the second set of corrections).
DTIME = 0.2; NPLAY = np.array([0.05, 0.15, 0.4])   # thresholds of the hysteresis elements, share of full scale. Each adds a third of the
# published full-scale loop. Larger thresholds (0.1, 0.3, 0.5) hid hysteresis at small loads and made home-made gauges five times too good.
WANDER = S["dyjn104_zero"] / 50                  # slow drift over an hour, share of full scale, from a published test of a bought flange


class Play:
    """Backlash-style memory: the state follows the input only after it has moved by r."""
    def __init__(s, r, shape): s.r = r; s.p = np.zeros(shape)
    def step(s, x): s.p = np.minimum(np.maximum(s.p, x - s.r), x + s.r); return s.p


def u(rng, a, n): return rng.uniform(-a, a, n)


class Sensor:
    """raw = gain*(torque with stiction, bend, hysteresis, creep, side load) + zero(T) + noise, in N.m."""
    def __init__(s, kind, name, FS, load, n, rng, bearing=None):   # bearing: range that sizes the mount bearing; a hard stop shrinks the cell, not the bearing
        s.FS, s.n = FS, n; s.knee = 1.; pc = FS / 100; z = np.zeros(n)
        s.gain = 1 + u(rng, .15, n); s.zero = u(rng, 1.5 * pc, n); s.side = u(rng, S["xtalk_moment"] / S["xtalk_load"], n)
        s.stick = z; s.A = z; s.phase = rng.uniform(0, 2 * np.pi, (4, n)); s.enc = 0
        if kind.startswith("lever"): p = "cell"; tz, tg = (S["mini_tcz"], S["mini_tcs"]) if name == "finger" else (S["cell_tcz"], S["cell_tcs"])
        elif kind == "flange": p = "flange"; tz, tg = S["flange_tcz"], S["flange_tcs"]
        elif kind == "premium": p = "prem"; tz, tg = S["prem_tcz"], S["prem_tcs"]
        elif kind == "homemade": p = "home1" if name == "finger" else "home20"; tz, tg = S["home_tcz"], S["home_tcz"]
        else: p = None
        if p: s.bend = u(rng, S[p + ("_lin" if kind == "homemade" else "_nonlin")] * pc, n); s.loop = rng.uniform(.3, 1, n) * S[p + "_hyst"] * pc
        if p: s.creep = u(rng, (.5 if kind == "homemade" else B.creep_final() if p == "cell" else S[p + "_creep"]) / 100, n); s.tz = u(rng, tz * pc, n); s.tg = u(rng, tg / 100, n); s.noise = 2e-4 * FS
        if kind.startswith("lever") or kind.startswith("spring"): s.stick = rng.uniform(.3, 1, n) * S["mount_stick"] / 100 * (bearing or FS)
        if kind.startswith("spring"):
            K = B.spring_k(FS); two = kind != "spring one"; ordinary = kind == "spring two ordinary"
            s.bend = u(rng, .2 * pc, n); s.loop = rng.uniform(.3, 1, n) * S["sea_hyst"] * pc; s.creep = u(rng, 1e-3, n)
            s.tz = rng.normal(0, 1, n) * K * math.radians(S["ma600_tc"]) * (2**.5 if two else 1); s.tg = u(rng, 3e-4, n)   # steel softens about 0.03 %/C, estimate
            s.noise = K * math.radians(S["as5047_noise"] if ordinary else S["ma600_noise"]) * (2**.5 if two else 1) / 10**.5   # ten readings averaged
            if two: s.enc = K * math.radians(S["as5047_inl"] if ordinary else S["ma600_inl_cal"])
        s.plays = [Play(r * FS, n) for r in NPLAY]; s.w = s.loop[None] / (3 * 2 * NPLAY[:, None] * FS)
        s.st = Play(s.stick, n); s.c = z.copy(); s.wan = z.copy()
        s.wstep = 0 if kind.startswith("spring") else WANDER * FS * (2 if kind == "homemade" else 1)   # twice the bought value: estimate
    def step(s, tau, side, T, q, rng, dt=DTIME, live=False):
        x = s.st.step(tau); x = x + s.side * side
        y = x + s.bend * 4 * (np.abs(x) / s.FS) * (1 - np.abs(x) / s.FS) * np.sign(x) - sum(w * (x - p.step(x)) for w, p in zip(s.w, s.plays))
        s.c = s.c + (s.creep * x - s.c) * (1 - math.exp(-dt / 600)); y = y + s.c
        D = (T - 25) + (s.knee - 1) * np.maximum(T - 40, 0)      # knee 1: straight-line drift. The cell sheets stop compensating or operating at 40 C
        y = s.gain * (1 + s.tg * D) * y + s.zero + s.tz * D + rng.normal(0, 1, s.n) * s.noise
        if live: s.wan = s.wan + rng.normal(0, 1, s.n) * s.wstep * math.sqrt(2 * dt / 3600)
        y = y + s.wan
        if s.enc:                                    # two encoders: each has once- and twice-per-turn error at its own angle
            for i in range(2): y = y + s.enc / 1.5 * (np.sin(q + s.phase[2 * i]) + .5 * np.sin(2 * q + s.phase[2 * i + 1]))
        return y


class Drive:
    """Torque guessed from motor current through a gear with friction that changes with direction, load, heat and tooth position."""
    def __init__(s, name, j, amps, n, rng, tendon=False):
        s.K = j["ideal_nm_per_a"]; s.amps = amps; s.off = u(rng, amps, n)
        a, b = (0.14, 9.6); f = lambda T: B.friction(name, T)
        s.g = np.full(n, (f(b) - f(a)) / (b - a)); s.F = np.full(n, f(a) - s.g[0] * a)
        s.res = S["planet_p95"] / 1.96 if name != "finger" else .5 * f(.14)      # what is left after the published fit
        if tendon: s.g = np.full(n, .0128 * tendon); s.F = np.full(n, (S["tendon"] - .0128 * .14) * tendon); s.res = .5 * S["tendon"] * tendon   # tendon = multiple of the projected friction
        s.F = s.F * rng.uniform(.8, 1.2, n); s.g = s.g * rng.uniform(.8, 1.2, n); s.soft = rng.uniform(0, .4, n)   # friction lost when 35 C hotter, estimate
        s.ph = rng.uniform(0, 2 * np.pi, (2, n)); s.z = np.ones(n)
    def step(s, tau, T, q, moving, sgn, target, rng):
        s.z = s.z + ((sgn if moving else target) - s.z) * (1 - math.exp(-DTIME / (.2 if moving else 2.)))
        fr = s.z * (s.F + s.g * np.abs(tau)) * (1 - s.soft * (T - 25) / 35) + s.res * (np.sin(9 * q + s.ph[0]) + np.sin(23 * q + s.ph[1]))
        return (tau + fr) / (s.K * (1 - S["magnet_tc"] * (T - 25))) + s.off + rng.normal(0, s.amps / 3, len(tau))


SENSORS = ["lever", "lever with stop", "homemade", "flange", "premium", "spring one", "spring two", "spring two ordinary"]
RECIPES = ["zero and one weight", "five weights", "five weights, warm-up zero", "five weights, warm-up zero, zero every 10 min"]


def fullscale(kind, name, j):
    if kind == "lever with stop": return 1.5 * j["load"]
    if kind == "flange": return {"finger": 2., "arm": 10., "heavy": 50.}[name]
    if kind == "premium": return {"finger": 2., "arm": 10., "heavy": None}[name]
    return j["peak"]


def session(n, load, rng, minutes=60):
    """Held-out use. Gravity-like load, random pushes, holds, warming to about 60 C. Every 10 min, 6 s swinging slightly and evenly about the pose
    that carries no torque, so that stiction and hysteresis average out."""
    N = int(minutes * 60 / DTIME); t = np.arange(N) * DTIME; q = np.zeros((N, n)); mv = np.zeros(N, bool); push = np.zeros((N, n)); k = 0; now = np.zeros(n); sg = np.ones((N, n)); tg = np.zeros((N, n))
    while k < N:
        d = int(rng.uniform(2, 8) / DTIME); goal = rng.uniform(-1.5, 1.5, n); m = min(N, k + d); s = (np.arange(1, d + 1) / d)[:m - k, None]
        q[k:m] = now + (goal - now) * (3 * s**2 - 2 * s**3); mv[k:m] = True; sg[k:m] = np.sign(goal - now); now = goal; p = rng.uniform(-.7, .7, n) * (rng.random(n) < .5)
        k = m; d = int(rng.uniform(2, 20) / DTIME); m = min(N, k + d); q[k:m] = now; push[k:m] = p; tg[k:m] = rng.uniform(-1, 1, n); sg[k:m] = sg[k - 1]; k = m
    tau = load * (rng.uniform(.4, .8, n) * np.sin(q) + push)
    tare = np.zeros(N, bool)
    for c in range(0, N, int(600 / DTIME)): tare[c:c + int(6 / DTIME)] = True
    ph = (np.arange(N) % int(600 / DTIME)) * DTIME; tau[tare] = (.15 * load * np.sin(2 * np.pi * ph[tare] / 3))[:, None]; q[tare] = 0; mv[tare] = False
    T = 25 + rng.uniform(25, 35, n) * (1 - np.exp(-t[:, None] / S["warm_tau"])); side = S["side_share"] * load * np.sin(2 * np.pi * t[:, None] / rng.uniform(20, 90, n)); side[tare] = 0
    return t, tau, q, mv, sg, tg, T, side, tare


def temp_reading(T, rng):
    out = np.empty_like(T); s = T[0].copy(); a = 1 - math.exp(-DTIME / 60)
    for i in range(len(T)): s = s + (T[i] - s) * a; out[i] = s
    return out + rng.normal(0, .5, T.shape[1])       # one fixed reading error per unit


def study(name, kind, split, amps=None, tendon=0, scale=None, rest="anywhere"):
    """rest: friction in a gear at standstill may sit "anywhere" in its band, or "keeps" the sign of the last motion."""
    j = B.joints()[name]; load = j["load"]; n = UNITS[split]; rng = np.random.default_rng([SEED[split], sum(map(ord, name + kind))])   # same units for every current error, so rows compare fairly
    current = amps is not None; FS = None if current else fullscale(kind, name, j)
    if current: sen = Drive(name, j, amps, n, rng, tendon)
    else:
        sen = Sensor(kind, name, FS, load, n, rng, bearing=j["peak"]); scale = dict(scale or {}); added = scale.pop("add bearing", 0)
        for k, v in scale.items(): setattr(sen, k, getattr(sen, k) * v)
        if added: sen.stick = rng.uniform(.3, 1, n) * added; sen.st.r = sen.stick
        if scale and "stick" in scale: sen.st.r = sen.stick
        if scale and "loop" in scale: sen.w = sen.w * scale["loop"]
    err = 1 + rng.normal(0, S["weigh_err"] / 200, n)         # true torque / believed torque, 0.25% taken as 2 sigma
    # --- calibration at 25 C: 20 s per weight, last 5 s averaged. The arm is at +90 or -90 degrees.
    seq = [0, .5, 1, .5, 0, -.5, -1, -.5, 0]; Y = []; X = []; Z = []
    for f in seq:
        for sg in ((1, -1) if current else (1,)):            # with current, creep up then creep down past the weight and use both
            acc = []; q0 = math.pi / 2 * np.sign(f)
            for i in range(int(20 / DTIME)):
                q = q0 + (sg * .02 * i * DTIME if current else 0); tau = err * f * load * np.ones(n)
                r = sen.step(tau, 25. * np.ones(n), q * np.ones(n), True, float(sg), 0, rng) if current else sen.step(tau, S["side_share"] * abs(f) * load * 0, 25., q, rng)
                if i * DTIME >= 15: acc.append(r)
            Y.append(np.mean(acc, 0)); X.append(f * load); Z.append(sg)
    Y, X, Z = np.array(Y), np.array(X), np.array(Z)
    t, tau, q, mv, sg, tg, T, side, tare = session(n, load, rng); tg = sg if rest == "keeps" else tg; Tm = temp_reading(T, rng)
    # --- warm-up with no load, the day before: gives zero against temperature
    warm = np.zeros(n) if current else warm_slope(sen, rng)
    raw = np.empty_like(tau); inp = tau
    if name == "finger" and kind in ("lever", "lever with stop", "flange", "premium"):    # these sit at the motor, so they miss friction in the tendon
        z = np.ones(n); inp = tau.copy()
        for i in range(len(t)):
            z = z + ((sg[i] if mv[i] else tg[i]) - z) * (1 - math.exp(-DTIME / (.2 if mv[i] else 2.))); inp[i] += z * (S["tendon"] + .0128 * (np.abs(tau[i]) - .14)) * (not tare[i])
    if current: sen.off = u(rng, amps, n)      # the stated current error is what remains after calibration, so draw it afresh here
    if not current: sen.wan = rng.normal(0, 1, n) * sen.wstep          # a day has passed since calibration; one more hour's worth, estimate
    for i in range(len(t)): raw[i] = sen.step(tau[i], T[i], q[i], mv[i], sg[i], tg[i], rng) if current else sen.step(inp[i], side[i], T[i], q[i], rng, live=True)
    out = {}
    def score(e):
        ok = ~tare; ok[:int(6 / DTIME)] = False
        f = lambda m: {"rms": np.sqrt(np.mean(e[m]**2, 0)), "p95": np.percentile(np.abs(e[m]), 95, 0)}
        return {"all": f(ok), "moving": f(ok & mv), "still": f(ok & ~mv)}
    if current:
        for rec in ("straight line", "friction model", "friction model, magnet heat", "friction model, magnet heat, none assumed at rest"):
            est = np.empty_like(raw)
            for a in range(n):
                k0, b0 = np.polyfit(Y[:, a], X, 1); est[:, a] = k0 * raw[:, a] + b0
                if rec != "straight line":           # X = K*(i-b) - z*(F+g|X|), least squares in K, b, F, g
                    M = np.c_[Y[:, a], np.ones(len(X)), -Z, -Z * np.abs(X)]; K, b, F, g = np.linalg.lstsq(M, X, rcond=None)[0]
                    Ks = K * (1 - S["magnet_tc"] * (Tm[:, a] - 25)) if "heat" in rec else K; m = Ks * raw[:, a] + b
                    z = np.empty(len(t)); s = 1.
                    for i in range(len(t)):
                        if mv[i]: s += (sg[i, a] - s) * (1 - math.exp(-DTIME / .2))
                        elif "rest" in rec: s -= s * (1 - math.exp(-DTIME / 2.))
                        z[i] = s                      # at rest the true state is hidden; keep the last direction or assume zero
                    w = m - z * F; est[:, a] = w / (1 + z * g * np.sign(w))
            out[rec] = score(est - tau)
    else:
        for rec in RECIPES:
            est = np.empty_like(raw)
            for a in range(n):
                if rec == RECIPES[0]: k = load / (Y[2, a] - Y[0, a]); b = Y[0, a]
                else: g, b = np.polyfit(X, Y[:, a], 1); k = 1 / g
                e = raw[:, a] - b
                if "warm-up" in rec: e = e - warm[a] * (Tm[:, a] - 25)
                if "10 min" in rec:                  # re-zero at a pose known to carry no torque; uses only past samples
                    c = 0.
                    for s in np.flatnonzero(np.diff(np.r_[0, tare.astype(int)]) == 1):
                        w = slice(s + int(3 / DTIME), s + int(6 / DTIME)); c = e[w].mean(); e2 = s + int(6 / DTIME); nx = min(len(e), s + int(606 / DTIME)); e[e2:nx] -= c
                est[:, a] = k * e
            out[rec] = score(est - tau)
    return out


def warm_slope(sen, rng):
    """Zero drift per degree, from an unloaded 30 min warm-up. Failure kept as a test: a 60x60 broadcast once made this fit noise."""
    tw = np.linspace(25, 60, 60); Y = np.array([sen.step(np.zeros(sen.n), 0., x, 0., rng, dt=30.) for x in tw])
    return np.polyfit(tw + rng.normal(0, .5, 60), Y, 1)[0]


def published_checks():
    """Repeat two published experiments with our sensor model. Median of 200 sensors. The model must land near the measurement."""
    rng = np.random.default_rng(5); n = 200
    s = Sensor("homemade", "arm", 8.5, 2., n, rng); X = np.r_[np.linspace(0, 2, 11), np.linspace(2, 0, 11)]        # arXiv 2510.10843: weights to 2 N.m, body good to 8.5
    Y = np.array([[s.step(np.full(n, x), 0., 25., 0., rng) for _ in range(50)][-1] for x in X]); g, b = np.polyfit(X, Y, 1)
    home = float(np.median(np.sqrt(np.mean(((Y - b) / g - X[:, None])**2, 0))))
    f = Sensor("flange", "heavy", 50., 8.64, n, rng); g = f.gain; y0 = f.step(np.zeros(n), 0., 25., 0., rng)       # arXiv 2603.16040: 1 h at rest, zero torque
    Y = np.array([f.step(np.zeros(n), 0., 25., 0., rng, dt=2., live=True) for _ in range(1800)]); drift = float(np.median(np.sqrt(np.mean(((Y - y0) / g)**2, 0))))
    return {"home-made gauges RMS, N.m": {"model": round(home, 4), "published": S["leg_rmse"]}, "bought flange 1 h drift RMS, N.m": {"model": round(drift, 4), "published": [S["dyjn104_10"], S["dyjn104_zero"]]}}


def brief(s):  # median unit and the worst tenth of units
    return {w: {m: {"median_unit": round(float(np.median(v)), 5), "p90_unit": round(float(np.percentile(v, 90)), 5)} for m, v in d.items()} for w, d in s.items()}


def ratio(a, b, k=2000):
    """How many times larger the median of a is than that of b, with the middle 90% over resampled units."""
    r = np.random.default_rng(9); d = [np.median(r.choice(a, len(a))) / np.median(r.choice(b, len(b))) for _ in range(k)]
    return {"ratio": round(float(np.median(a) / np.median(b)), 2), "middle_90_pct": [round(float(x), 2) for x in np.percentile(d, (5, 95))]}


def row(r): return {w: round(float(np.median(r[w]["p95"])), 5) for w in ("all", "moving", "still")}


def crossing(levels, err, limit):
    """Stiction level at which the lever's error reaches the current estimate's. None if it never does in the range tried."""
    for a, b, x, y in zip(levels, levels[1:], err, err[1:]):
        if x < limit <= y: return round(a + (b - a) * (limit - x) / (y - x), 2)


def table(name, rep):
    j = B.joints()[name]; rep["joints"][name] = R = {}
    todo = [(k, k, None, 0, None) for k in SENSORS if fullscale(k, name, j)] + [("spring two ordinary, swept, 10% of angle error left", "spring two ordinary", None, 0, {"enc": .1}), ("spring two ordinary, swept, no angle error left", "spring two ordinary", None, 0, {"enc": 0.})]
    todo += [(f"current, {a * 1000:g} mA", "current", a, 0, None) for a in (.002, .02, .2)]
    if name == "finger": todo += [(f"tendon current, {a * 1000:g} mA" + (f", {m}x friction" if m > 1 else ""), "current", a, m, None) for a, m in ((.002, 1), (.02, 1), (.02, 3), (.02, 6))]
    for key, kind, a, ten, sc in todo:
        sel = study(name, kind, "selection", a, ten, sc); best = min(sel, key=lambda r: np.median(sel[r]["all"]["rms"])); con = study(name, kind, "confirmation", a, ten, sc)
        R[key] = {"chosen_recipe": best, "confirmation": brief(con[best]), "rms_by_recipe": {r: round(float(np.median(v["all"]["rms"])), 5) for r, v in con.items()}}
        c = R[key]["confirmation"]; print(f"{name:7s}{key:52s} p95 {c['all']['p95']['median_unit']:.4f} (bad unit {c['all']['p95']['p90_unit']:.4f}) moving {c['moving']['p95']['median_unit']:.4f} still {c['still']['p95']['median_unit']:.4f} | {best} | {R[key]['rms_by_recipe']}", flush=True)


def stress(name, rep):
    """What the recommended method's advantage depends on. Same confirmation units in every row."""
    J = rep["joints"][name]; peak = B.joints()[name]["peak"]; X = rep.setdefault("stress", {})[name] = {}; lev = {}; levels = (.5, 1, 1.5, 2, 4)
    go = lambda kind="lever", sc=None: study(name, kind, "confirmation", scale=sc)[RECIPES[3]]
    for s in levels: lev[s] = go(sc={"stick": s / S["mount_stick"]}); X[f"lever, mount stiction up to {s:g}% of range"] = row(lev[s])
    X["lever, side-load error 5x"] = row(go(sc={"side": 5.})); X["lever, hysteresis 20x"] = row(go(sc={"loop": 20.})); X["lever, creep halved to the Phidgets 30 min limit"] = row(go(sc={"creep": S["cell_creep"] / B.creep_final()}))
    X["lever, drift 3x steeper above 40 C"] = row(go(sc={"knee": 3.})); X["lever, all drift 3x"] = row(go(sc={"tz": 3., "tg": 3.}))
    X["lever with stop, mount bearing twice as sticky"] = row(go("lever with stop", {"stick": 2.}))
    X["flange beside a support bearing with stiction up to 0.5% of peak"] = row(go("flange", {"add bearing": S["mount_stick"] / 100 * peak}))
    rec = J["current, 20 mA"]["chosen_recipe"]; cur = study(name, "current", "confirmation", .02)[rec]; sel = study(name, "current", "selection", .02, rest="keeps"); krec = min(sel, key=lambda r: np.median(sel[r]["all"]["rms"]))
    keep = study(name, "current", "confirmation", .02, rest="keeps")[krec]; X["current 20 mA"] = row(cur); X["current 20 mA, friction at rest keeps its last direction"] = row(keep)
    X["gain of lever over current"] = {w: ratio(cur[w]["p95"], lev[.5][w]["p95"]) for w in ("all", "moving")} | {"all, friction at rest keeps its last direction": ratio(keep["all"]["p95"], lev[.5]["all"]["p95"])}
    X["stiction at which the lever loses its advantage, % of range"] = {w: crossing(levels, [float(np.median(lev[s][w]["p95"])) for s in levels], float(np.median(cur[w]["p95"]))) for w in ("all", "moving")}
    for k, v in X.items(): print(f"{name:7s}{k:66s}{v}", flush=True)


def main(name, part):
    out = HERE / "simulation.json"; rep = json.loads(out.read_text()) if out.exists() else {}
    if rep.get("seeds") != SEED: rep = {}                       # never mix results from different units
    rep |= {"label": "our simulation", "units": UNITS, "seeds": SEED, "metric": "N.m over a 60 min session warming 25 to 50-60 C, slow moves of 2-8 s, new loads up to 1.5x rated"}; rep.setdefault("joints", {})
    {"table": table, "stress": stress}[part](name, rep); rep["published_checks"] = published_checks(); out.write_text(json.dumps(rep, indent=1) + "\n")


if __name__ == "__main__": main(*sys.argv[1:])         # simulate.py JOINT table|stress. Split so that each run stays short.
