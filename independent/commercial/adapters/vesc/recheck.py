#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Numbers behind the corrected README rows.

    bin/light python3 adapters/vesc/recheck.py delay|zero|wander|channel|encoder   # one section of recheck.json
    bin/light python3 adapters/vesc/recheck.py steps:MOTOR:BASE_A:COUNTS             # one cell, for example steps:H:5:2.06

Vendor code executed on our simulated motor, 'development' units only. Nothing here is a measurement.
VESC noise has not been measured by anyone we found. 2.06 and 2.93 counts are what the maker of the moteus n1
measured on its board, which has the same 80.6 mA step (external/drives/noise.json)."""
import json, math, sys
from pathlib import Path
import numpy as np
from bench_screens import bm, setup, unit
from characterise import model_step, t63
OUT = Path(__file__).resolve().parent / "recheck.json"
TUNED = setup(1100, 60000, cc_min_current=0, latch_halves=2)      # 30 kHz PWM; the maker's 25 us calculation misses the 16.7 us load point
TONES = (60, 100, 200, 300, 450, 600, 800, 1000, 1250, 1500, 1900, 2400, 3000, 3800)
CODES = (.6, 2.06, 2.93)


def sweep(bias, amp, more):
    r = bm.bandwidth("libvesc", "H", bias, amp=amp, span=.1, settle=.04, freqs=TONES, more=more)
    if not r["ok"]: return dict(ok=False, why=r["why"])
    return {k: None if r[k] is None or math.isnan(r[k]) else r[k] for k in ("bw_3db_hz", "crossover_hz", "phase_margin_deg", "peak_gain")}


def delay():
    """Motor H, 1100 Hz, 3 A swing on 12 A."""
    return {"30 kHz PWM, duty after half a period": sweep(12., None, setup(1100, 60000)), "30 kHz PWM, duty after a full period": sweep(12., None, setup(1100, 60000, latch_halves=2)),
            "15 kHz PWM, duty after half a period": sweep(12., None, setup(1100)), "15 kHz PWM, V0+V7": sweep(12., None, setup(1100, sample_mode=1)),
            **{f"hand model, 2000 Hz step, 30 kHz PWM, duty after {n} period": hand_step(k / 60000) for n, k in (("half a", 1), ("a full", 2))}}


def hand_step(latch):
    """characterise.model_step: the vendor's control law written out by hand on 50 mohm and 20 uH. It matches vendor code within 2% at half a period."""
    t, i = model_step(2000, 1 / 30000, latch, .05, 20e-6, 2., 10., 24.); q = (i - 2) / 8
    return dict(t63_us=1e6 * t63(t, q), overshoot=float(q.max() - 1))


def zero():
    """Motor H, 2 A swing, 50 mA cut-off removed. Node capacitance is a guess, so two values."""
    out = {}
    for n, bw in (("default", 0), ("1100 Hz", 1100)):
        for bias in (12., 0.):
            for c in (1e-9, 4e-9):
                out[f"{n}, on {bias:.0f} A, {c * 1e9:.0f} nF"] = sweep(bias, 2., bm.merge(setup(bw, cc_min_current=0), {"sense": {"noise_codes": .6}, "bridge": {"coss_f": c}}))
    return out


def noisy(k, codes, s): return bm.merge(bm.merge(unit("vesc", k), s), {"sense": {"noise_codes": codes}})


def steps(m, base, codes, n=3):
    """One cell: small steps on the VESC 6 board, tuned."""
    r = [bm.increments("libvesc", m, float(base), more=noisy(k, float(codes), TUNED)) for k in range(n)]; assert all(x["ok"] for x in r), r
    return {f"motor {m}, {1e3 * r[0]['asked_a']:.0f} mA around {float(base):g} A, {codes} counts": dict(passed=sum(x["passed"] for x in r), of=n, change_ma=[1e3 * x["mean_change_a"] for x in r], signs=[x["signs"] for x in r])}


def wander(n=6):
    """10-100 Hz noise in true current at rest, tuned. Hand: count x noise x sqrt(2/3) x sqrt(90 Hz / 15 kHz)."""
    out = {}
    for m, iq in (("P", .5), ("H", 2.)):
        for codes in CODES:
            r = [bm.current("libvesc", m, iq, settle=.4, more=noisy(k, codes, TUNED)) for k in range(n)]; assert all(x["ok"] for x in r), r
            out[f"motor {m}, {iq:g} A, {codes} counts"] = dict(units=n, wander_ma=1e3 * float(np.median([x["band_a"] for x in r])), worst_error_ma=1e3 * max(abs(x["error_a"]) for x in r), hand_ma=80.6 * codes * math.sqrt(2 / 3 * 90 / 15000))
    return out


def one(iq, fault, dur, speed, **more):
    r = bm.run(bm.case("libvesc", "H", speed=speed, duration=dur, more=bm.merge({"commands": [{"t": .05, "mode": "current", "iq_a": iq}], "faults": [fault]}, more)), trace=True); assert r.ok, r.err
    return dict(fault=r["tele_fault"], fault_after_ms=None if r["tele_fault_t"] is None else 1e3 * (r["tele_fault_t"] - .3), peak_a=float(np.hypot(r.tr["id"], r.tr["iq"]).max()), end_iq_a=float(r.tr["iq"][-200:].mean()), end_reported_iq_a=float(r.tr["tele_iq"][-200:].mean()))


def channel():
    """One current channel reads zero or half. Shaft turned slowly so every angle is met. Fault 18 = unbalanced currents."""
    return {f"{a} A asked, channel x{g}": one(a, {"t": .3, "type": "gain_step", "ch": 0, "value": g}, 1.3, 5.) for a, g in ((10, 0), (30, 0), (30, .5))}


def encoder():
    """5 A asked, shaft turned by a machine, vendor's own observer. Fault 30 = encoder slip."""
    slip, freeze = {"t": .3, "type": "enc_jump", "value": math.pi / 7}, {"t": .3, "type": "enc_freeze"}; out = {}
    for check in (0, 1):
        for erpm in (1000, 2500, 5000):
            for n, f in (("half-turn slip", slip), ("frozen", freeze)):
                out[f"{n}, {erpm} erpm, slip check {'on' if check else 'off'}"] = one(5, f, 1.2, erpm / 7 * math.tau / 60, options={"additional_faults": check})
    out["MT6835 line stuck low, 2500 erpm"] = one(5, {"t": .3, "type": "enc_drop"}, 1.2, 2500 / 7 * math.tau / 60, encoder={"drop_word": "zero", "drop_silent": 1})
    return out


if __name__ == "__main__":
    for s in sys.argv[1:]:
        s, *a = s.split(":"); new = globals()[s](*a); print(s, json.dumps(new, indent=1), flush=True)
        d = json.loads(OUT.read_text()) if OUT.exists() else {}; d[s] = {**(d.get(s, {}) if a else {}), **new}      # read late: sections may run side by side
        OUT.write_text(json.dumps(dict(sorted(d.items())), indent=1, default=float) + "\n")
