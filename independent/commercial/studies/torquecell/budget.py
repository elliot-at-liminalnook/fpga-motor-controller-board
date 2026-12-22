# SPDX-License-Identifier: MIT
"""Error budget in N.m and parts cost for ways of measuring joint torque after the gears.

Every percentage comes from sources.csv. Terms are limits, so the root-sum-square (RSS) is read as a
"most of the time" figure (about 95%) and the plain sum as the worst case. Conditions: calibrated at 25 C,
used at 60 C (the hottest case in the pinned contract), load = the joint's rated load.
"""
import csv, json, math, pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent
PIN = "b4a964611aa18faf94900b588df1fafdd03a2535"
S = {r["id"]: float(r["value"]) for r in csv.DictReader(open(HERE / "sources.csv"))}
DT = 60 - 25                                     # K
EURUSD = 1.1                                     # estimate, only used to add euro and dollar prices


def creep_final():
    """TAL cells: 0.05% of range in the first 3 min. The model creeps towards a final value with a 600 s time constant, so final = 0.05 / (1 - e^-0.3)."""
    return S["tal_creep3"] / (1 - math.exp(-180 / 600))


def rotor():
    """Heavy joint, N.m. Speeding up the rotor pushes back on its housing by J*N*a. Current must supply it too, and the joint sees it multiplied by N again."""
    j = profiles()["H"]; N, a = j["gear"], j["accel"]; out = {"joint_accel_rad_s2": a, "gear": N}
    for k in ("rotor_j", "rotor_j_likely"):
        h = S[k] * N * a; out[k] = {"false reading of a floating housing": round(h, 4), "left after subtracting": round(S["accel_left"] * h, 4), "same term in a torque estimate from current": round(h * N, 4), "left in the current estimate": round(S["accel_left"] * h * N, 4)}
    return out


def lever_travel(goal_hz=100., arm=.075, force=490.3):
    """How far a 50 kg cell plus bracket may give at full load while the heavy joint's 175 Hz resonance stays above goal_hz. Two springs in series; frequency goes with the square root of stiffness."""
    K = 21762.; need = K * (goal_hz / 175)**2; k = need * K / (K - need); return {"goal_hz": goal_hz, "housing_stiffness_nm_per_rad": round(k), "largest_travel_mm": round(1000 * force * arm**2 / k, 3)}


def profiles():
    t = subprocess.run(["git", "show", f"{PIN}:revb/profiles.json"], cwd=HERE, capture_output=True, text=True, check=True).stdout
    return json.loads(t)


def joints():
    P = profiles(); out = {}
    for name, key, load in (("finger", "P", 0.14), ("arm", "arm", 1.6), ("heavy", "H", 8.64)):
        j = P[key]; k = j["kt"] * j["gear"] * j["eff"]
        out[name] = {"load": load, "peak": k * j["peak"], "ideal_nm_per_a": j["kt"] * j["gear"]}
    return out


def friction(name, T):
    """Extra motor torque to lift, N.m, for the gear used as each joint's stand-in."""
    if name == "finger":
        g = (S["servo_band2"] - S["servo_band"]) / (0.259285 - 0.14)
        return S["servo_band"] + g * (T - 0.14)
    return (T + S["planet_fix"]) / (1 - S["planet_load"]) - T


def common(T): return {"sideways load": S["xtalk_moment"] / S["xtalk_load"] * S["side_share"] * T, "weight and arm length": S["weigh_err"] / 100 * T}


def gauge_terms(p, FS, T, amp=True):
    pc = FS / 100
    t = {"straightness": S[p + "_nonlin"] * pc, "hysteresis": S[p + "_hyst"] * pc, "repeatability": S[p + "_rep"] * pc,
         "creep": S[p + "_creep"] * pc, "zero drift with heat": S[p + "_tcz"] * DT * pc, "gain drift with heat": S[p + "_tcs"] * DT / 100 * T}
    if amp: t["amplifier drift"] = S["ina_tc"] * DT / 3300 * FS          # full scale is 1 mV/V x 3.3 V = 3300 uV
    return t


def spring_k(FS): return FS / math.radians(2)    # design choice: 2 degrees of twist at full scale


def options(name, j):
    T, FS = j["load"], j["peak"]; o = {}
    mini = {"cell_tcz": S["mini_tcz"], "cell_tcs": S["mini_tcs"]} if name == "finger" else {}
    def cell(fs):
        new = {**mini, "cell_creep": creep_final()}; old = {k: S[k] for k in new}; S.update(new); t = gauge_terms("cell", fs, T); S.update(old)
        t["mount stiction"] = S["mount_stick"] / 100 * FS; return t      # the bearing is sized by the joint, not by the cell
    o["load cell on a lever"] = cell(FS)
    o["load cell on a lever, stop at 1.5x rated"] = cell(1.5 * T)
    h = "home1" if name == "finger" else "home20"; pc = FS / 100
    o["home-made strain gauges on a spoke"] = {"straightness": S[h + "_lin"] * pc, "hysteresis": S[h + "_hyst"] * pc,
        "zero drift with heat": S["home_tcz"] * DT * pc, "amplifier drift": S["ina_tc"] * DT / 3300 * FS}
    fl = {"finger": 2.0, "arm": 10.0, "heavy": 50.0}[name]                # sizes sold
    o["bought torque flange, $135 class"] = gauge_terms("flange", fl, T)
    if name != "heavy": o["premium torque sensor, $1,470 class"] = gauge_terms("prem", 2.0 if name == "finger" else 10.0, T)
    K = spring_k(FS); hy = {"spring hysteresis": S["sea_hyst"] * pc, "mount stiction": S["mount_stick"] * pc}
    dtc = math.radians(S["ma600_tc"] * DT); n = math.radians(S["ma600_noise"])
    o["one encoder across a spring"] = {**hy, "angle drift with heat": K * dtc, "angle noise (2 sigma)": 2 * K * n}
    o["two calibrated encoders, MA600"] = {**hy, "angle error": K * math.radians(S["ma600_inl_cal"]) * 2**.5, "angle drift with heat": K * dtc * 2**.5, "angle noise (2 sigma)": 2 * K * n * 2**.5}
    o["two ordinary encoders, AS5047P"] = {**hy, "angle error": K * math.radians(S["as5047_inl"]) * 2**.5, "angle noise (2 sigma)": 2 * K * math.radians(S["as5047_noise"]) * 2**.5}
    o["two ordinary encoders, AS5047P, after an unloaded sweep"] = {**hy, "angle error": S["sweep_left"] * K * math.radians(S["as5047_inl"]) * 2**.5, "angle noise (2 sigma)": 2 * K * math.radians(S["as5047_noise"]) * 2**.5}
    if name == "heavy":                                                   # published for 50 and 80 N.m only
        o["magnetoelastic disk (research)"] = {"straightness": S["mag_lin"] / 100 * 50, "hysteresis": S["mag_hyst"] / 100 * 50, "noise (2 sigma)": 2 * S["mag_noise"], "Earth's field": S["mag_stray"] * S["earth"] / S["mag_sens"]}
        o["optical sensor (research)"] = {"straightness": S["optic_nonlin"] / 100 * 80, "hysteresis": S["optic_hyst"] / 100 * 80, "zero drift with heat": S["optic_tcz"] / 100 * DT * 80}
    if name == "finger":                          # these sit at the motor and miss friction in the tendon
        for k in o:
            if "lever" in k or "bought" in k or "premium" in k: o[k]["tendon friction after the sensor"] = S["tendon"]
    if name == "heavy": o["bought torque flange, $135 class"]["slow wander over an hour"] = 2 * S["dyjn104_zero"]
    for t in o.values(): t.update(common(T))
    return o


def baselines(name, j):
    T = j["load"]; ma = {"finger": 0.002}.get(name, 0.020)
    b = {"motor current, no friction model": friction(name, T), "milliampere limit alone, perfect gears": ma * j["ideal_nm_per_a"]}
    b["friction model, 95% of errors"] = S["planet_p95"] if name != "finger" else 0.5 * friction(name, T) * 1.96
    if name == "finger": b["tendon joint without servo gears"] = S["tendon"]
    return b


# ---- parts cost per joint, USD. (price, True if quoted in sources.csv, False if our estimate)
def cost():
    e = EURUSD; amp = ("bridge amplifier board and wiring", 10, False); cal = 0
    mounts = {"finger": 15, "arm": 35, "heavy": 60}; out = {}
    for n in mounts:
        c = S["tal221_price"] if n == "finger" else S["cell_price"]     # 20 and 50 kg cells are quoted; the finger's 1.5 kg TAL221 is assumed to cost what the 100 g one does
        body = {"finger": 40, "arm": S["milled_price"] * e, "heavy": S["milled_price"] * e}[n]
        flange_mount = {"finger": 20, "arm": 25, "heavy": 35}[n]; sp = {"finger": 25, "arm": 40, "heavy": 60}[n]
        out[n] = {"load cell on a lever": [("cell", c, True), ("bearing and lever bracket", mounts[n], False), amp],
                  "home-made strain gauges on a spoke": [("four gauges", 4 * S["gauge_price"], True), ("machined spoke", body, n != "finger"), ("adhesive and coating", 5, False), amp],
                  "bought torque flange, $135 class": [("sensor", S["flange_price"], True), ("adapters", flange_mount, False), amp],
                  "one encoder across a spring": [("encoder board", S["ma600_price"], True), ("cut spring, magnet, bearing", sp, False)],
                  "two calibrated encoders, MA600": [("two encoder boards", 2 * S["ma600_price"], True), ("cut spring, magnets, bearing", sp + 5, False)]}
        if n != "heavy": out[n]["premium torque sensor, $1,470 class"] = [("sensor", S["prem_price"], True), ("adapters", flange_mount, False), amp]
        else: out[n]["premium torque sensor, EUR 2,528 class"] = [("sensor", S["futek_price"] * e, True), ("adapters", flange_mount, False), amp]
    kit = 120                                     # estimate: weights, 0.1 g scale, arm, angle gauge. Bought once.
    return {n: {k: {"per_joint": round(sum(x[1] for x in v), 2), "quoted_share": round(sum(x[1] for x in v if x[2]) / sum(x[1] for x in v), 2),
                    **{f"for_{q}": round(kit + q * sum(x[1] for x in v)) for q in (1, 24, 48)}} for k, v in d.items()} for n, d in out.items()}


def run():
    rep = {"pin": PIN, "conditions": __doc__.split("\n\n")[1].replace("\n", " "), "joints": {}, "cost_usd": cost(), "heavy_rotor_nm": rotor(), "heavy_lever_travel": lever_travel()}
    for n, j in joints().items():
        r = {"rated_nm": j["load"], "peak_nm": round(j["peak"], 3), "baselines_nm": {k: round(v, 5) for k, v in baselines(n, j).items()}, "options": {}}
        for k, t in options(n, j).items():
            rss = math.sqrt(sum(v * v for v in t.values())); big = max(t, key=t.get)
            r["options"][k] = {"rss_nm": round(rss, 5), "sum_nm": round(sum(t.values()), 5), "rss_pct_of_rated": round(100 * rss / j["load"], 2), "largest_term": big, "terms_nm": {a: round(b, 6) for a, b in t.items()}}
        K = spring_k(j["peak"]); r["spring_nm_per_rad"] = round(K, 1)
        if n == "heavy": r["heavy_resonance_hz_with_spring"] = round(175 * math.sqrt(K / 21762), 1)
        rep["joints"][n] = r
    return rep


if __name__ == "__main__":
    r = run(); (HERE / "budget.json").write_text(json.dumps(r, indent=1) + "\n")
    print(r["heavy_rotor_nm"], r["heavy_lever_travel"])
    for n, d in r["joints"].items():
        print(n, d["rated_nm"], "peak", d["peak_nm"], d["baselines_nm"], "K", d["spring_nm_per_rad"], d.get("heavy_resonance_hz_with_spring"))
        for k, v in d["options"].items(): print(f"   {k:44s} rss {v['rss_nm']:.4f} sum {v['sum_nm']:.4f}  {v['rss_pct_of_rated']:6.1f}%  {v['largest_term']}")
        for k, v in r["cost_usd"][n].items(): print("      $", k, v)
