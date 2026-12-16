"""Observability twins: physically different states that the sensors cannot tell apart.

Part A (frozen bench, gm28 mode 4, Hold family): a force-sensor zero error b
makes the closed loop settle at true force 1 N - b. Shift the object gap so
the motor encoder ends at the same place. Compare the motor-side signals the
controller has (phase current q_adc, encoder) against their noise and against
the friction band. If they agree, a monitor that uses only motor signals cannot
detect the sensor drift while in contact.

Part B (independent 1-DOF model, not the bench): with no force sensor at all,
a motor at rest with Coulomb friction Fc supports any contact force in
[k_i i - Fc, k_i i + Fc]. Two current histories ending at the same current give
contact forces about 2 Fc apart.

Run: python3 -B -m revc.force.affordable.team.adversary.twins
"""
from __future__ import annotations
import json
from dataclasses import replace
import numpy as np
from .. import common as c
from ... import lab, jobs as J

OUT = c.OUT / "adversary"
GF = 0.00980665


def hold_trace(case, bias=0., hot=False):
    q = c.cheap(case).modify(rig=dict(bias=bias))
    if hot:  # hidden from the law: +30% winding R, -7% torque constant
        q = q.modify(world=dict(r=q.world["r"] * 1.30, kt=q.world["kt"] * .93))
    return lab.engine(q, 4)


def plateau(y, ms=800):
    n = int(ms * J.HZ / 1000)
    return dict(force=float(np.mean(y.actual[-n:])), enc=float(np.mean(y.encoder[-n:])),
                cur=float(np.mean(y.q_adc[-n:])), cur_sd=float(np.std(y.q_adc[-n:])),
                enc_sd=float(np.std(y.encoder[-n:])))


def match_gap(case, target_enc, bias, hot, iters=18):
    lo, hi = -0.0012, 0.0012
    for _ in range(iters):
        mid = .5 * (lo + hi)
        b = plateau(hold_trace(replace(case, gap=max(1e-5, case.gap + mid)), bias, hot))
        if b["enc"] > target_enc:
            hi = mid
        else:
            lo = mid
    return mid, b


def hot_twin(case, rounds=3):
    """Cold motor, good sensor vs hot motor with sensor zero error chosen so the
    phase current AND encoder plateaus match. Returns the true force gap."""
    a = plateau(hold_trace(case))
    bias = 7. * GF  # calc: (1 - b)/0.93 = 1 -> b = 0.07 N
    for _ in range(rounds):
        shift, b = match_gap(case, a["enc"], bias, True)
        # 1 gf of true force is k_i^-1 = 1/11.32 A/N * 0.0098 N = 0.87 mA
        bias += (b["cur"] - a["cur"]) / (GF / 11.3158 * .93) * GF
    shift, b = match_gap(case, a["enc"], bias, True)
    return dict(material=case.material, bias_gf=bias / GF, force_cold_N=a["force"],
                force_hot_N=b["force"], dforce_gf=(a["force"] - b["force"]) / GF,
                dcur_mA=1e3 * (a["cur"] - b["cur"]), cur_sd_mA=1e3 * a["cur_sd"],
                denc_um=1e6 * (a["enc"] - b["enc"]), gap_shift_um=1e6 * shift)


def bench_twin(case, bias_gf=5., iters=18):
    a = plateau(hold_trace(case))
    b0 = plateau(hold_trace(case, bias_gf * GF))
    # Find a gap shift that brings the encoder back to A's plateau.
    lo, hi = -0.0006, 0.0006
    best = None
    for _ in range(iters):
        mid = .5 * (lo + hi)
        g = max(1e-5, case.gap + mid)
        cb = replace(case, gap=g)
        b = plateau(hold_trace(cb, bias_gf * GF))
        best = (mid, b)
        if b["enc"] > a["enc"]:
            hi = mid
        else:
            lo = mid
    shift, b = best
    return dict(material=case.material, bias_gf=bias_gf,
                force_A_N=a["force"], force_B_N=b["force"],
                dforce_gf=(a["force"] - b["force"]) / GF,
                enc_A_um=1e6 * a["enc"], enc_B_um=1e6 * b["enc"],
                denc_um=1e6 * (a["enc"] - b["enc"]), enc_unshifted_um=1e6 * (a["enc"] - b0["enc"]),
                gap_shift_um=1e6 * shift,
                cur_A_mA=1e3 * a["cur"], cur_B_mA=1e3 * b["cur"],
                dcur_mA=1e3 * (a["cur"] - b["cur"]), cur_sd_mA=1e3 * a["cur_sd"])


# ---- Part B: independent lumped model (tip-referred, gm28 nominal) ----

def lumped(currents, k_i=11.3158, Fc=.0792, m=.2178, b=.3154, ks=600., ko=20000.,
           gap=.0006, dt=1e-5, hold=1.5):
    """Motor (mass m) -> series spring ks -> massless tip -> object ko at gap.

    Coulomb friction Fc with stiction (stick when |v|<1e-6 and net force <= Fc).
    Returns final (current, motor position, contact force) for each step held.
    """
    x = v = 0.
    k_eff = ks * ko / (ks + ko)
    out = []
    for i in currents:
        for _ in range(int(hold / dt)):
            spring = k_eff * max(0., x - gap)  # contact force through series path
            drive = k_i * i - spring - b * v
            vstick = 2. * dt * Fc / m  # one step of friction deceleration
            if abs(v) < vstick and abs(drive) <= Fc:
                v = 0.
                continue
            fr = -Fc * np.sign(v if abs(v) >= vstick else drive)
            v += dt * (drive + fr) / m
            x += dt * v
        out.append(dict(current_A=i, x_um=1e6 * x, force_N=k_eff * max(0., x - gap)))
    return out


def lumped_twin():
    i = .12
    ramp = lambda a, b: list(np.linspace(a, b, 60))
    up = lumped(ramp(0., i) + [i] * 20, hold=.02)[-1]
    down = lumped(ramp(0., 2 * i) + ramp(2 * i, i) + [i] * 20, hold=.02)[-1]
    return dict(current_A=i, force_up_N=up["force_N"], force_down_N=down["force_N"],
                dforce_gf=(down["force_N"] - up["force_N"]) / GF,
                x_up_um=up["x_um"], x_down_um=down["x_um"],
                band_calc_gf=2 * .0792 / GF)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for case in c.devices("development", 4):
        for bias in (5., -5.):
            r = bench_twin(case, bias)
            rows.append(r)
            print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
    c.save_csv(OUT / "twins_bench.csv", rows)
    hot = []
    for case in c.devices("development", 4):
        r = hot_twin(case)
        hot.append(r)
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
    c.save_csv(OUT / "twins_hot.csv", hot)
    t = lumped_twin()
    print(json.dumps(t))
    (OUT / "twins_lumped.json").write_text(json.dumps(t, indent=1))


if __name__ == "__main__":
    main()
