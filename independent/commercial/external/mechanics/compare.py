#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Put friction error and current-sensing error in the same units.

Inputs: our three result files, pinned project joints and limits (read with
`git show`), and constants printed in the cited papers. No simulation.
Every amount is N.m at the joint; amperes are peak phase, converted with the
joint's own ideal N.m/A = motor constant x gear ratio. That is the error in
CALCULATED torque with perfect gears. The "delivered" fields multiply by the
project's efficiency: the change in OUTPUT torque while lifting.
"""
import subprocess
from common import *
import bam_table as bt

PIN = "b4a964611aa18faf94900b588df1fafdd03a2535"
ROOT = HERE.parents[3]


def pinned(path):
    return json.loads(subprocess.run(["git", "-C", str(ROOT), "show", f"{PIN}:{path}"],
                                     capture_output=True, text=True, check=True).stdout)


# Printed in the papers (published measurement). Sources in library.json.
def ak80_9(T):                       # arXiv 2110.01562: 0.37 N.m + 8.8% of ideal gear torque
    ideal = (T + 0.37) / (1 - 0.088)
    return ideal - T
def capstan(T): return T * (1 / 0.95 - 1)      # OSTI 1340266: 95% transmission efficiency, 16-32 N.m tests
def raven_tendon(T, arm=0.035):      # pinned docs/rev-c/force/ROUTING.md: 0.08238 N + 0.0128 F at the pad
    return (0.08238 + 0.0128 * T / arm) * arm
PACT = {"first": 0.14, "middle": 0.24, "last": 0.32}   # arXiv 2611.05302, tendon-transmission losses, one pose
FIT_LEAVES = 0.516                   # median after/before ratio on other gears: replication/friction/joints.json, "ratio"[1]
def assumed(T, eff): return T * (1 / eff - 1)  # the project's own efficiency model, load moving up


def bam_half(name, T, w):
    dn, up = bt.band(bt.load(name), T, w)
    return None if up is None else (up - (dn or 0.0)) / 2


def main():
    J = pinned("revb/profiles.json"); C = pinned("reve/reference/contract.json")
    dxl, erg = (json.loads((HERE / f).read_text()) for f in ("dxl_result.json", "ergocub_result.json"))
    lim = C["signed_phase_peak_A"]; t = C["tasks"]["joint"]
    joints = {"finger": ("P", t["finger_bias_Nm"], lim["P"]), "arm": ("arm", t["arm_bias_Nm"], lim["H"]),
              "heavy": ("H", t["heavy_bias_Nm"], lim["H"])}
    rep = {"pin": PIN, "note": "friction = extra motor torque needed to move the load up; the same amount helps on the way down", "joints": {}}
    for name, (p, T, L) in joints.items():
        K = J[p]["kt"] * J[p]["gear"]; cur = K * L["absolute_A"]; rel = T * C["current"]["relative_error"]
        fr = {}
        def add(k, v, label, residual=None):
            if v is None: fr[k] = {"friction_nm": None, "label": label}; return
            fr[k] = {"friction_nm": v, "pct_of_load": 100 * v / T, "equiv_ma_on_this_joint": 1e3 * v / K,
                     "times_current_limit": v / cur, "label": label}
            if residual is not None:
                fr[k]["left_after_identification_nm"] = residual; fr[k]["left_times_current_limit"] = residual / cur
        eff = J[p]["eff"]
        add(f"project assumption, efficiency {J[p]['eff']}", assumed(T, J[p]["eff"]), "estimate (project)")
        if name != "finger": add("planetary 9:1 (AK80-9)", ak80_9(T), "published measurement", 0.39)
        if name == "heavy":
            add("capstan 6:1, synthetic rope", capstan(T), "published measurement, extrapolated below 16 N.m")
            add("cable pulley, single stage (Capler-Leg), whole torque error", 0.004 * T, "published measurement, steady state only")
            add("cycloidal 10:1, static back-drive", 1.99, "published measurement")
            y = erg["hip_yaw_100to1"]; add("harmonic 100:1, unloaded", float(np.mean([y[s]["false_torque_nm"][1] for s in ("left", "right")])),
                "published measurement; analysis ours", float(np.mean([y["friction_model"][k]["model_mae_nm"] for k in y["friction_model"]])))
        if name == "arm":
            for m in ("xm540", "xh540"):
                u = dxl[m]["unseen_trajectory_type"]       # own constant, NOT the fitted line: a fitted line already hides friction
                add(f"spur servo {m.upper()}, mean error with the motor's own constant, over its test loads", dxl[m]["ideal_motor_ke_times_i"]["all"]["mae_nm"],
                    "published measurement; analysis ours", u["extended"]["all"]["mae_nm"])
        if name == "finger":
            add("tendon over two small bearing pulleys", raven_tendon(T), "estimate from published measurement (Raven)")
            for k, loss in PACT.items(): add(f"tendon finger, {k} joint (PACT)", assumed(T, 1 - loss), "published measurement at one pose, applied to our load")
            for m in ("xl320", "xl330"): add(f"spur servo {m.upper()}, half holding band", bam_half(m, T, 0.0), "vendor code executed")
        rep["joints"][name] = {"load_nm": T, "ideal_nm_per_a": K, "current_limit_a": L["absolute_A"], "current_error_nm": cur,
                               "current_error_pct_of_load": 100 * cur / T,
                               "current_error_delivered_nm": eff * cur, "current_error_delivered_pct_of_load": 100 * eff * cur / T,
                               "mA_as_pct_of_load": {str(m): {"calculated": 0.1 * K * m / T, "delivered": 0.1 * eff * K * m / T} for m in (2, 20, 200)}, "relative_half_pct_nm": rel, "transmissions": fr}
    # If current sensing were ten times worse, how much would the total grow?
    H = rep["joints"]["heavy"]; res, c = 0.39, H["current_error_nm"]
    rss = lambda a, b: float(np.hypot(a, b))
    rep["ten_times_worse_current_sensing_heavy_ak80_9"] = {"now_nm": rss(res, c), "ten_times_nm": rss(res, 10 * c),
        "increase_pct": 100 * (rss(res, 10 * c) / rss(res, c) - 1), "label": "estimate: independent errors added as root sum of squares"}
    # The 0.39 N.m is a 95% limit. Read as RMS (bell-shaped errors) it is 0.39/1.96, and the same current error weighs more.
    grow = lambda left, a, b: 100 * (rss(left, b) / rss(left, a) - 1)
    rep["ten_times_worse_current_sensing_heavy_ak80_9"]["increase_pct_if_residual_is_read_as_rms"] = grow(res / 1.96, c, 10 * c)
    # Current error e adds 10% to a leftover friction error r when sqrt(r^2 + e^2) = 1.1 r, so r = e / sqrt(0.21).
    rep["leftover_friction_pct_of_load_below_which_current_adds_10pct"] = {
        n: {m: {b: x / 0.21 ** 0.5 for b, x in v.items()} for m, v in j["mA_as_pct_of_load"].items()} for n, j in rep["joints"].items()}
    F = rep["joints"]["finger"]; k = F["ideal_nm_per_a"]; ft = {"projected_tendon": raven_tendon(F["load_nm"]), "pact_first_joint": assumed(F["load_nm"], 1 - PACT["first"])}
    rep["total_error_growth_2_to_20_mA_pct"] = {
        "label": "estimate: independent errors added as root sum of squares",
        **{f"finger_{n}_no_friction_fit": grow(x, 0.002 * k, 0.02 * k) for n, x in ft.items()},
        **{f"finger_{n}_after_typical_fit": grow(FIT_LEAVES * x, 0.002 * k, 0.02 * k) for n, x in ft.items()},
        "heavy_cable_stage": grow(0.004 * H["load_nm"], 0.002 * H["ideal_nm_per_a"], 0.02 * H["ideal_nm_per_a"])}
    # Friction low enough for a 20 mA / 2 mA error to be the bigger one:
    rep["friction_share_where_current_error_wins_pct"] = {n: j["current_error_pct_of_load"] for n, j in rep["joints"].items()}
    # Project rule: driving gives eff * ideal, back-driving gives ideal / eff.
    # Compare measured N.m/A with the motor's own constant (from volts and speed).
    rep["servo_efficiency"] = {}
    for m in ("xm430", "xm540", "xh540"):
        ke = dxl[m]["voltage_check"]["all"]["ke_output_vs_rad"]; up, dn = dxl[m]["lifting_vs_lowering_nm_per_a"]
        rep["servo_efficiency"][m] = {"lifting": up / ke, "lowering": ke / dn}
    # Joint resonance if only stiffness changes: f ~ sqrt(k). Project heavy joint 21,762 N.m/rad at 175 Hz.
    rep["resonance_hz_if_stiffness_were"] = {str(k): 175 * (k / 21762) ** 0.5 for k in (1614, 242.7)}
    dump(HERE / "compare_result.json", rep)
    print(rep["servo_efficiency"], rep["resonance_hz_if_stiffness_were"])
    for n, j in rep["joints"].items():
        print(f"\n{n}: load {j['load_nm']} N.m, {j['ideal_nm_per_a']} N.m/A, current limit {1e3*j['current_limit_a']:.0f} mA = {j['current_error_nm']:.5f} N.m = {j['current_error_pct_of_load']:.2f}%")
        for k, f in j["transmissions"].items():
            if f["friction_nm"] is None: print("  ", k, "cannot lift"); continue
            print(f"   {k:52s} {f['friction_nm']:.4f} N.m {f['pct_of_load']:5.1f}% {f['equiv_ma_on_this_joint']:7.0f} mA x{f['times_current_limit']:.0f}", f"left {f['left_after_identification_nm']:.2f} x{f['left_times_current_limit']:.0f}" if "left_after_identification_nm" in f else "")
    for k in ("ten_times_worse_current_sensing_heavy_ak80_9", "leftover_friction_pct_of_load_below_which_current_adds_10pct", "total_error_growth_2_to_20_mA_pct"): print(k, rep[k])


if __name__ == "__main__":
    main()
