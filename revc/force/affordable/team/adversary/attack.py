"""Adversarial challenges against the cheap-motor bench (gm28, mode 4).

Usage (from repository root, light jobs only, each < 120 s):
  python3 -B -m revc.force.affordable.team.adversary.attack <experiment> [n]

Experiments
  baseline   reference vs cheap on development devices (sanity)
  transfer   reference vs cheap on unseen transfer devices (indices withheld)
  spread     cheap plant motor varies like the reference population; law nominal
  spreadcal  as spread, but law constants set to each unit's plant (ideal station)
  hot        hot winding (+30% R) and weaker magnet (-7% kt), law nominal
  sensor:<name>  one sensor impairment from SENSOR on the cheap profile
  tare:<name>    same impairment, then a free-air tare procedure before the job

Only priced observations enter the deployed controller. The plant changes
here are hidden from the law unless the experiment says a calibration
station measured them.
"""
from __future__ import annotations
import json, sys, time
from functools import lru_cache
import numpy as np
from .. import common as c
from ... import lab, jobs as J, prototype as p
from .... import finger

OUT = c.OUT / "adversary"
GF = 0.00980665
# Plant motor fields the reference population varies (relative spread
# reused for the cheap motor). Law equivalents the controller holds.
MOTOR = ("dry", "viscous", "kt", "r", "per_load", "sliding", "stribeck", "inertia")
LAWMAP = {"dry": "coulomb", "viscous": "drag", "per_load": "traction"}

SENSOR = {
    # name: rig changes (bias in N, beta gain, force_rms N, memory hysteresis,
    # relax creep, latency in 50 us ticks, nonlin N at full range squared)
    "bias+0.3gf": dict(bias=.3 * GF), "bias+0.6gf": dict(bias=.6 * GF),
    "bias-0.6gf": dict(bias=-.6 * GF), "bias+2gf": dict(bias=2 * GF),
    "bias+10gf": dict(bias=10 * GF),
    "gain0.98": dict(beta=.98), "gain1.03": dict(beta=1.03), "gain1.10": dict(beta=1.10),
    "noise3x": dict(force_rms=3 * .00104), "noise10x": dict(force_rms=10 * .00104),
    "noise30x": dict(force_rms=30 * .00104),
    "hyst0.002": dict(memory=.002), "hyst0.01": dict(memory=.01), "hyst0.03": dict(memory=.03),
    "creep0.01": dict(relax=.01), "creep0.03": dict(relax=.03), "creep0.1": dict(relax=.1),
    "lat1ms": dict(latency=20), "lat5ms": dict(latency=100),
    "nonlin0.02": dict(nonlin=.02), "nonlin0.1": dict(nonlin=.1),
    "gain0.99": dict(beta=.99), "gain1.01": dict(beta=1.01), "gain1.015": dict(beta=1.015),
    "creep0.001": dict(relax=.001), "creep0.003": dict(relax=.003),
    "hyst0.005": dict(memory=.005),
    # Combined near-threshold impairments (each passes alone).
    "combo_marginal": dict(beta=1.01, memory=.002, relax=.003, force_rms=3 * .00104),
    # Hall (TMAG5273, SLYS045C sec. 5.7) + printed flexure, tared each approach.
    # Noise: 11 uT rms (Z, 32x avg) at an assumed 65 uT/gf (30 mT over 4.5 N) = 0.17 gf.
    # Gain: NdFeB Br -0.12%/K plus sensor drift; dT after station calibration.
    # Creep 0.12% (Latsch et al. 2023, printed PLA, abstract). Hysteresis unknown.
    "hall_dT0_h0.1": dict(force_rms=.17 * GF, relax=.0012, memory=.001),
    "hall_dT5_h0.1": dict(force_rms=.17 * GF, relax=.0012, memory=.001, beta=1 - .0015 * 5),
    "hall_dT10_h0.1": dict(force_rms=.17 * GF, relax=.0012, memory=.001, beta=1 - .0015 * 10),
    "hall_dT20_h0.1": dict(force_rms=.17 * GF, relax=.0012, memory=.001, beta=1 - .0015 * 20),
    "hall_dT0_h1": dict(force_rms=.17 * GF, relax=.0012, memory=.01),
    # FSR-like: 10% hysteresis capped by the bench's 0.1 N play band, 5% creep.
    "fsr_like": dict(memory=.1, relax=.05, beta=1.06),
    "hyst0.003": dict(memory=.003), "hyst0.004": dict(memory=.004),
    # Phidgets 3132 (780 g): hysteresis max 390 mg total width -> +-0.195 gf
    # (Phidgets load cell table). Station gain residual 0.5% assumed.
    "phidgets3132": dict(memory=.00195 * GF / GF * 1., beta=1.005),
    "phidgets3132_lo": dict(memory=.00195, beta=.995),
}


def _sensing_candidates():
    """Import the sensing investigator's candidates read-only (no edits)."""
    try:
        from ..sensing.candidates import CANDIDATES
    except Exception:  # their file may change during the session
        return {}
    out = {}
    for k in ("hall_mlx_x2_stop", "hall_tmag_x4", "bridge_amp"):
        if k in CANDIDATES:
            r = dict(CANDIDATES[k]["rig"])
            out["s_" + k] = r
            b = r.get("beta", 1.)
            # Uncompensated NdFeB Br (-0.12 %/K) after the station: dT 10 K, 20 K.
            if k.startswith("hall"):
                out["s_" + k + "_dT10"] = r | dict(beta=b - .012)
                out["s_" + k + "_dT20"] = r | dict(beta=b - .024)
    return out


SENSOR.update(_sensing_candidates())


@lru_cache
def motor_means(n=48):
    """Population means of the reference motor fields over train devices."""
    devs = c.devices("train", n)
    return {k: float(np.mean([d.world[k] for d in devs])) for k in MOTOR}


def multipliers(case):
    m = motor_means()
    return {k: case.world[k] / m[k] for k in MOTOR}


def spread(case, calibrated=False):
    q = c.cheap(case)
    mult = multipliers(case)
    w = {k: q.world[k] * mult[k] for k in MOTOR}
    w["sliding"] = min(w["sliding"], 1.0)
    law = {}
    if calibrated:
        law = {LAWMAP[k]: w[k] for k in LAWMAP}
        law["kt"] = w["kt"]; law["phase_R"] = w["r"] + q.world["feed"]
        k = w["kt"] / q.law["mpr"]
        law["newton_A"] = k
    return q.modify(world=w, law=law)


def hot(case):
    q = c.cheap(case)
    return q.modify(world=dict(r=q.world["r"] * 1.30, kt=q.world["kt"] * .93))


def free_air_tare(q, ms=60):
    """Declared procedure: hold zero request in free air, average raw reading."""
    n = int(ms * finger.FS / 1000)
    # Take the plant's stimulus frames from the simulator (the object sits
    # where it sits); the controller is asked for zero force and to stay open.
    u = np.array(q.device.inputs(1)[:n])
    names = list(finger.INPUT)
    u[:, names.index("target")] = 0.
    u[:, names.index("withdraw")] = 1.
    y = lab.run(q, u)
    tail = y.sensed[-n // 2:]
    return float(np.mean(tail))


def sensor(case, name, tare=False):
    q = c.cheap(case).modify(rig=SENSOR[name])
    if tare:
        q = q.modify(law=dict(tare=free_air_tare(q)))
    return q


def _n20_capstan(d, rigid):
    """econ 17:01 'n20_capstan_hall2' drive as modelled by motors (read-only
    import): N20 10:1 + 10:1 capstan, MT6701 on motor shaft, dither 3 N."""
    from ..motors import drives as D, candidates as MC
    q = D.make(d, "n20_10x10", after=MC.dith(d, "n20_10x10", 3.))
    if rigid:  # do not inherit the reference gear presliding (motors 16:56)
        q = q.modify(world=dict(pre=0., hard_share=0.))
    return q


ASSEMBLED = {
    "n20cap": lambda d: _n20_capstan(d, False),
    "n20cap_rigid": lambda d: _n20_capstan(d, True),
}

def strict_scorecard(make, cases, families=c.FAMILIES):
    """Like common.scorecard but counts simulator exceptions separately
    instead of silently scoring them as task failures (seen 17:22, when a
    sibling bench was rebuilt mid-run and 96 runs raised)."""
    out = {k: [] for k in families}
    rows, errors = [], 0
    for d in cases:
        q = make(d)
        for k in families:
            try:
                r = c.family(q, k)
                s, err = int(r["success"]), ""
            except Exception as e:
                r, s, err = {}, 0, str(e)[:120]
                errors += 1
            out[k].append(s)
            rows.append(dict(device=d.index, material=d.material, family=k, success=s,
                             peak_N=r.get("peak_N", ""), trip=r.get("trip", ""), error=err))
    return out, rows, errors


MAKERS = {
    "baseline": lambda d: c.cheap(d),
    "spread": spread,
    "spreadcal": lambda d: spread(d, True),
    "hot": hot,
}


def run(exp, n=8, start=0):
    pop = "transfer" if exp.startswith("transfer") else "development"
    devs = c.devices(pop, n, start)
    t0 = time.time()
    paired = exp in ("baseline", "transfer") or exp.startswith(("transfer:", "baseline:"))
    ref, rref = c.scorecard(c.reference, devs) if paired else (None, None)
    if exp in ("baseline", "transfer"):
        make = c.cheap
    elif paired:  # e.g. transfer:micro or baseline:micro:dither
        parts = exp.split(":")
        flags = parts[2:]
        sens = [f.split("=", 1)[1] for f in flags if f.startswith("sensor=")]

        def make(d):
            q = (ASSEMBLED[parts[1]](d) if parts[1] in ASSEMBLED
                 else c.cheap(d, parts[1], dither="dither" in flags))
            for f in flags:  # wear=X: plant dry and load friction x X, law unchanged
                if f.startswith("wear="):
                    x = float(f.split("=", 1)[1])
                    q = q.modify(world=dict(dry=q.world["dry"] * x,
                                            per_load=q.world["per_load"] * x))
            for f in flags:  # hinge=X: Coulomb friction at the output hinge, N at the pad
                if f.startswith("hinge="):
                    q = q.modify(world=dict(output_dry=float(f.split("=", 1)[1])))
            if "spread" in flags:  # unit spread like the reference population, law nominal
                m = multipliers(d)
                w = {k: q.world[k] * m[k] for k in MOTOR if k in q.world}
                if "sliding" in w:
                    w["sliding"] = min(w["sliding"], 1.)
                q = q.modify(world=w)
            if "recal" in flags:  # station re-identifies friction after wear
                q = q.modify(law=dict(coulomb=q.world["dry"], traction=q.world["per_load"]))
            for f in flags:  # dscale=X: re-size the dither amplitude
                if f.startswith("dscale="):
                    q = q.modify(law=dict(dither=min(q.law["dither"] * float(f.split("=")[1]),
                                                     .95 * q.law["max_I"])))
            if sens:  # impaired sensor, then the declared free-air tare
                q = q.modify(rig=SENSOR[sens[0]])
                q = q.modify(law=dict(tare=free_air_tare(q)))
            return q
    elif exp.startswith("sensor:"):
        make = lambda d: sensor(d, exp.split(":", 1)[1])
    elif exp.startswith("tare:"):
        make = lambda d: sensor(d, exp.split(":", 1)[1], tare=True)
    else:
        make = MAKERS[exp]
    alt, rows, errors = strict_scorecard(make, devs)
    if pop == "transfer":  # withhold indices of the reserved population
        order = {d.index: start + i for i, d in enumerate(devs)}
        for r in rows + (rref or []):
            r["device"] = "T%02d" % order[r["device"]]
    summary = dict(exp=exp, pop=pop, n=n, start=start, errors=errors, alt={k: int(sum(v)) for k, v in alt.items()},
                   seconds=round(time.time() - t0, 1))
    if ref is not None:
        fam, mean = c.retention(ref, alt)
        summary.update(ref={k: int(sum(v)) for k, v in ref.items()},
                       retention=round(mean, 4),
                       per_family={k: round(v["retained"], 3) for k, v in fam.items()})
        c.save_csv(OUT / f"{exp.replace(':', '_')}{f'_s{start}' if start else ''}_ref.csv", rref)
    tag = exp.replace(':', '_') + (f"_s{start}" if start else "")
    c.save_csv(OUT / f"{tag}.csv", rows)
    with open(OUT / "summary.jsonl", "a") as f:
        f.write(json.dumps(summary) + "\n")
    print(json.dumps(summary))
    return summary


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8,
        int(sys.argv[3]) if len(sys.argv) > 3 else 0)
