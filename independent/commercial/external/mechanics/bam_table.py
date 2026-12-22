#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""What the BAM authors' fitted servo models say friction hides.

Runs the vendored BAM friction function (vendor code executed, Apache-2.0,
pinned in vendor.lock) with its bundled parameters. The parameters come from
the authors' pendulum logs, which are NOT published, so this is a fitted model
of real servos, not a raw measurement.

Hold a load tau_L still. Any motor torque between tau_dn (load about to win)
and tau_up (motor about to win) looks identical at the output, so the current
cannot say which load is there. Half that band is the unavoidable error.
"""
import sys, types
sys.dont_write_bytecode = True
from common import *

BAM = HERE.parent.parent / "vendor" / "bam"
SERVOS = ("xl320", "xl330", "mx64", "mx106", "feetech_sts3215_7_4V", "feetech_sts3215_12V",
          "waveshare_st3025", "erob80_50", "erob80_100",
          "mangdang_md300_id_1", "mangdang_md300_id_2", "mangdang_md300_id_3")


def load(name, model="m6"):
    if "colorama" not in sys.modules:            # substitution: terminal colours only
        c = types.ModuleType("colorama")
        class Blank:
            def __getattr__(self, _): return ""
        c.Fore = c.Back = c.Style = Blank(); sys.modules["colorama"] = c
    if str(BAM) not in sys.path: sys.path.insert(0, str(BAM))
    from bam.model import load_model
    return load_model(motor_name=name, model=model)


def band(m, load, w):
    """Motor torque at which the load just wins / the motor just wins."""
    f = lambda tm: m.compute_frictions(tm, -load, w)[0]
    up = lambda t: t - load - f(t); dn = lambda t: load - t - f(t)
    def root(g, a, b):
        ga, gb = g(a), g(b)
        if ga * gb > 0: return None
        for _ in range(80):
            c = (a + b) / 2; gc = g(c)
            if ga * gc <= 0: b = c
            else: a, ga = c, gc
        return (a + b) / 2
    # Below zero motor torque the joint holds by itself (not back-drivable).
    return root(dn, 0.0, load), root(up, load, 60 * load)


def row(name, frac=0.25, model="m6"):
    m = load(name, model); p = m.get_parameter_values(); kt, R = p["kt"], p["R"]
    stall = kt * m.actuator.vin / R; L = frac * stall; out = {
        "kt_output_nm_per_a": kt, "R_ohm": R, "vin": m.actuator.vin, "model_stall_nm": stall, "load_nm": L,
        "ma2_nm": kt * 2e-3, "ma20_nm": kt * 20e-3}
    for k, w in (("still", 0.0), ("slow_running", 1e3)):   # 1e3 rad/s only switches Stribeck off
        dn, up = band(m, L, w); lo = 0.0 if dn is None else dn
        half = None if up is None else (up - lo) / 2
        out[k] = {"motor_torque_load_wins_nm": dn, "motor_torque_motor_wins_nm": up, "half_band_nm": half,
                  "half_band_pct_of_load": None if up is None else 100 * half / L,
                  "half_band_ma": None if up is None else 1e3 * half / kt}
    return out


def main():
    rep = {"label": "vendor code executed; fitted parameters from unpublished logs", "load": "25% of model stall torque",
           "servos": {n: row(n) for n in SERVOS}}
    # Three nominally identical MD-300 units: how far apart are they?
    ids = [n for n in SERVOS if n.startswith("mangdang")]
    ks = [rep["servos"][n]["kt_output_nm_per_a"] for n in ids]
    L = 0.2; hb = {}
    for w, k in ((0.0, "still"), (1e3, "slow_running")):
        u = [band(load(n), L, w) for n in ids]
        hb[k] = [{"load_wins": a, "motor_wins": b} for a, b in u]
    rep["mangdang_unit_spread"] = {"kt": ks, "kt_spread_pct_of_mean": 100 * (max(ks) - min(ks)) / float(np.mean(ks)), "load_nm": L, "bands": hb}
    dump(HERE / "bam_result.json", rep)
    for n, r in rep["servos"].items():
        s, v = r["still"], r["slow_running"]
        g = lambda x: "none" if x is None else f"{x:.3g}"
        print(f"{n:22s} kt {r['kt_output_nm_per_a']:.3g} load {r['load_nm']:.3g} still {g(s['motor_torque_load_wins_nm'])}..{g(s['motor_torque_motor_wins_nm'])} half {g(s['half_band_nm'])} Nm {g(s['half_band_pct_of_load'])}% {g(s['half_band_ma'])} mA | run half {g(v['half_band_nm'])} {g(v['half_band_pct_of_load'])}% {g(v['half_band_ma'])} mA")
    print(json.dumps(rep["mangdang_unit_spread"]))


if __name__ == "__main__":
    main()
