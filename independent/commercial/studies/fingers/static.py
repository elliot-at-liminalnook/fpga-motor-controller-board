#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Hand-sized sums about finger servos: friction in newtons at the fingertip, heat,
bus time, smallest effort step, price. Writes static.json. Runs in a few seconds."""
import json, math, sys, zipfile
import numpy as np
from model import *

KINDS = ("xl330", "sts3215", "xm430", "gl30_bought", "gl30_custom")


def edges(kind, F, fric=1.0):
    """Effort range (N at the pad) over which a still joint stays still at pad force F."""
    a = Act(**{**SERVOS[kind](), "lever": LEVER}); f = lambda e: fric * L().friction(a, e * LEVER, -F * LEVER, 0.0) / LEVER
    def bis(g, lo, hi):
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (lo, m) if g(m) > 0 else (m, hi)
        return (lo + hi) / 2
    up = bis(lambda e: e - F - f(e), F, 6 * F + 50); dn = -bis(lambda e: F + e - f(-e), -F, 6 * F + 50)
    return dn, up


def stick(kind):
    out = {}
    for F in (0.0098, .1, 1.0, 4.0, 4.5):
        dn, up = edges(kind, F); out[str(F)] = dict(lets_go=dn, presses=up, half_band=(up - dn) / 2)
    return out


def heat(kind, F=4.0):
    a = SERVOS[kind](); dn, up = edges(kind, F); w = lambda e: (e * LEVER / a["kt"]) ** 2 * a["R"]
    return dict(force_n=F, watts_after_pressing=w(up), watts_ideal=w(F), watts_lowest_that_holds=w(max(dn, 0)))


def bus(n, baud, read=4, write=2, fast=True, overhead=0.0):
    """Seconds for one read-all plus write-all. Packet sizes: ROBOTIS Protocol 2.0 page,
    Fast Sync Read example (3 servos, 4 bytes: 17 bytes out, 32 back). 10 bits a byte."""
    b = 14 + n + (8 + n * (read + 4) if fast else n * (11 + read)) + 14 + n * (1 + write)
    return b * 10 / baud + overhead


def feetech(n, baud=1e6, read=4, write=2, turn=0.0):
    """Estimate: assumes Dynamixel Protocol 1 style framing, not checked against a Feetech manual."""
    return (8 + n + n * (6 + read) + 8 + n * (1 + write)) * 10 / baud + n * turn


def current_step(kt, R, V, counts=1):
    """XL330/XC330 regulate supply current. At standstill supply power = winding heat,
    so winding current = sqrt(V*I/R): torque follows the square root of the request."""
    return kt * math.sqrt(V * counts * 1e-3 / R)


def raw_xm430():
    """Published XM430-W350 logs: how much current is present when the joint is still and barely loaded?"""
    K = json.loads((ROOT / "external/mechanics/dxl_result.json").read_text())["xm430"]["K_nm_per_a"]; e = []; files = 0
    with zipfile.ZipFile(ROOT / "data/raw/mechanics/dxl-bench/servo_bench_logs.zip") as z:
        for n in sorted(z.namelist()):
            if "/xm430_processed/" not in n or not n.endswith(".json"): continue
            d = json.loads(z.read(n)); x = d["entries"]
            if d["trajectory"] == "nothing": continue
            files += 1; m, ma, l = d["mass"], d.get("arm_mass", d.get("arm-mass")), d["length"]
            q = np.array([r["position"] for r in x]); i = np.array([r["load"] for r in x]); on = np.array([r["torque_enable"] for r in x], bool)
            tau = (m + ma / 2) * 9.80665 * l * np.sin(q); still = np.convolve(np.abs(np.gradient(q)), np.ones(21), "same") < 1e-9
            sel = on & still & (np.abs(tau) < 0.2); e += list(K * i[sel] - tau[sel])
    e = np.abs(np.array(e)); return dict(label="published measurement, our analysis", logs=files, rows=len(e), load_below_nm=.2,
        median_hidden_nm=float(np.median(e)), p95_hidden_nm=float(np.percentile(e, 95)), median_as_n_at_35mm=float(np.median(e)) / LEVER, p95_as_n_at_35mm=float(np.percentile(e, 95)) / LEVER)


# USD per powered joint. (low, likely, high, source)
PRICE = {
    "xl330": (27.49, 27.49, 27.49, "robotis.us listing, search index"), "xc330": (103.39, 103.39, 103.39, "robotis.us listing, search index"),
    "sts3215": (16.99, 20, 33.97, "Waveshare, Seeed, RobotShop listings"), "hl3915": (40, 40, 65, "Seeed datasheet; reseller"),
    "xm430": (229.90, 310.39, 310.39, "Sinlinelec; robotis.us (W210 variant)"),
    "servo_share": (5, 8, 12, "estimate: 1/8 of a 40 USD supply converter plus bus adapter share"),
    # Low: the project's own allowance. Likely: two Honeywell FSS005 buttons at the middle of 82.07 and 100.50, one
    # two-channel ADS131M02 at 3.35, 8 for adapter and wire. High: the old upper estimate. The processor is priced apart.
    "tip": (72, 193.92, 300, "studies/forcesensor/prices.csv; mounting left out"),
    "helper": (12.77, 25.81, 70, "NUCLEO-G431KB 17.81 plus 8 for adapter and wire, forcesensor/prices.csv; high: B-G431B-ESC1 with firmware share"),
    "gl30": (40.79, 50.99, 57.62, "DigiKey 100+; CubeMars; RobotShop"), "gl30_mech": (20, 32.5, 65, "b4a9646:revc/force/shop.csv capstan 22, bearings 3.5, cable 7"),
    "c1": (61, 69, 69, "architecture/prices.csv"), "can_share": (3, 10, 29, "architecture/prices.csv port, four drives a port"),
    "custom": (155, 194.25, 291, "b4a9646:docs/rev-c/force/COST.md P drive share, x0.8 to x1.5"), "custom_enc": (30, 45, 70, "architecture/prices.csv enc_two"),
}
PARTS = {"xl330": ("xl330", "servo_share"), "sts3215": ("sts3215", "servo_share"), "xm430": ("xm430", "servo_share"), "xc330": ("xc330", "servo_share"),
         "gl30_bought": ("gl30", "gl30_mech", "c1", "can_share"), "gl30_custom": ("gl30", "gl30_mech", "custom", "custom_enc")}
NEEDS_HELPER = ("xl330", "xc330", "sts3215", "xm430")      # a servo cable needs a small board to run at 2 ms without USB


def cost(kind, sensor, helper=None):
    """One joint with its own tip. helper: None means only where the servo cable needs one."""
    h = kind in NEEDS_HELPER and sensor if helper is None else helper
    return [round(sum(PRICE[p][j] for p in PARTS[kind] + (("tip",) if sensor else ()) + (("helper",) if h else ())), 2) for j in range(3)]


def held(codes, ma_per_code=10, fs=30e3, hold=1e-3):
    """White noise per sample at the PWM rate has the same low-frequency strength as sqrt(1/(fs*hold)) as much noise held for `hold`."""
    return codes * ma_per_code / math.sqrt(fs * hold)


def slope(reg):
    """PWM Slope(62) by hand: volts a second, time from 0 to 5 V, and how far a 250 Hz or 125 Hz square dither can really swing."""
    a = SERVOS["xl330"](); v = reg * SLOPE_UNIT; n = v * volts(a) / 1e3
    return dict(volts_per_ms=v / 1e3, ms_0_to_5v=5e3 / v, newtons_per_ms=n, largest_half_swing_n={"flip every 2 ms": n, "flip every 4 ms": 2 * n})


def main():
    x = bam("xl330", 5.0, 885); r = dict(
        label="vendor-fitted friction (BAM), our XM430 fit, project tendon friction; arithmetic ours", lever_m=LEVER,
        stick_n={k: stick(k) for k in KINDS}, heat_w={k: heat(k) for k in KINDS}, noise_held_1ms_ma={str(c): held(c) for c in (.6, 1.65, 4.7)}, codes_per_sample_for_ma={str(m): m / held(1) for m in (6, 16.5, 47)}, pwm_slope={str(q): slope(q) for q in (140, 255)},
        rotor_mass_at_pad_kg={k: SERVOS[k]()["J"] / LEVER ** 2 for k in KINDS},
        effort_step_n=dict(xl330_pwm=x["steps"], xl330_current_first_ma=current_step(x["kt"], x["R"], 5) / LEVER,
                           xl330_current_at_100ma=(current_step(x["kt"], x["R"], 5, 101) - current_step(x["kt"], x["R"], 5, 100)) / LEVER,
                           sts3215_pwm=SERVOS["sts3215"]()["steps"], xm430_current=SERVOS["xm430"]()["steps"]),
        bus_ms={f"{n} servos": dict(dxl_4M_fast=1e3 * bus(n, 4e6), dxl_1M_fast=1e3 * bus(n, 1e6), dxl_57600_default=1e3 * bus(n, 57600, fast=False),
                                    feetech_1M_estimate=1e3 * feetech(n)) for n in (1, 4, 7, 16, 20)},
        bam_fitted_command_delay_ms={k: 1e3 * json.loads((PARAMS / k / "m6.json").read_text()).get("command_delay", float("nan")) for k in ("xl330", "feetech_sts3215_12V", "feetech_sts3215_7_4V")},
        xl330_stall_check=dict(predicted_nm=(5 / x["R"] * x["kt"] * (1 - x["lm"]) - x["fb"]), maker_nm=.52),
        encoder_step_mm=2 * math.pi / 4096 * LEVER * 1e3, raw_xm430=raw_xm430(), cost_usd_low_likely_high={**{f"{k}/{'pad' if s else 'none'}": cost(k, s) for k in PARTS for s in (0, 1)}, "gl30_bought/pad+helper": cost("gl30_bought", 1, 1)}, prices=PRICE)
    json.dump(r, open(HERE / "static.json", "w"), indent=1); return r

if __name__ == "__main__":
    r = main()
    for k, v in r["stick_n"].items(): print(k, {f: {a: round(b, 3) for a, b in w.items()} for f, w in v.items()}, "heat", {a: round(b, 3) for a, b in r["heat_w"][k].items()}, "mass %.2f kg" % r["rotor_mass_at_pad_kg"][k])
    for k in ("effort_step_n", "bus_ms", "bam_fitted_command_delay_ms", "xl330_stall_check", "raw_xm430", "pwm_slope", "cost_usd_low_likely_high"): print(k, json.dumps(r[k]))
