"""How closely must a torque reading and an acceleration reading share one instant?

Reruns the pinned Revision C instrument model (revc/force/elbow.py at b4a9646) on
the project's saved fast-lift traces, whose hashes are pinned. 64 instruments.
Run: bin/light python3 -B -m studies.smoothfinger.skew
"""
import json, shutil, sys
from dataclasses import replace
import numpy as np
from scipy.interpolate import CubicSpline
from studies.smoothfinger import pinned as p

RESULT = p.HERE / "skew.json"


def pinned_modules():
    p.extract(); d = p.SRC / "revc/out/force/percussion"; d.mkdir(parents=True, exist_ok=True)
    for n in ("region_fast", "region_normal"): shutil.copy(p.REPO / f"revc/out/force/percussion/{n}.npy", d / f"{n}.npy")  # load() checks the pinned hash
    sys.path.insert(0, str(p.SRC))
    from revc.force import elbow, elbow_grid
    return elbow, elbow_grid


def streams(obs, d, i, late, name="region_fast"):
    """Acceleration readings whose true instants are late by late[n] seconds.

    The pinned model is evaluated at whole delays 5 us apart and interpolated per reading."""
    lo = 5e-6*np.floor(late.min()/5e-6); grid = np.arange(lo, late.max() + 10.1e-6, 5e-6)
    packs = [obs.read(name, replace(d, accel_delay=d.accel_delay + g), i, SEED) for g in grid]
    a = np.array([q.acceleration for q in packs]); j = np.clip(((late - lo)/5e-6).astype(int), 0, len(grid) - 2); f = (late - lo)/5e-6 - j; n = np.arange(a.shape[1])
    return replace(packs[0], acceleration=(1 - f)*a[j, n] + f*a[j + 1, n])


def two_clocks(obs, d, i, name, phase, stamped):
    """An accelerometer on its own clock, 0.5% slow, beside the 8 kHz torque converter.

    stamped=False: use the newest reading. True: note each data-ready edge to 1 us, wait one
    reading more, and interpolate (cubic) to the torque reading's instant."""
    T = 125e-6; ref = obs.read(name, d, i, SEED); n = len(ref.time); t = (phase + np.arange(n))*T*1.005  # instants of its readings
    k = np.floor(t/T).astype(int); keep = k < n; t, k = t[keep], k[keep]
    grid = np.arange(0, 130e-6, 5e-6)  # earlier delay = later instant; the pinned model needs a positive delay, so shift both by 125 us
    a = np.array([obs.read(name, replace(d, accel_delay=d.accel_delay + T - g), i, SEED).acceleration for g in grid])
    f = (t - k*T)/5e-6; j = np.clip(f.astype(int), 0, len(grid) - 2); f = f - j; x = (1 - f)*a[j, k] + f*a[j + 1, k]
    now = np.arange(n)*T
    if stamped: y = CubicSpline(np.round(t*1e6)*1e-6, x)(np.clip(now, t[0], t[-1]))
    else: y = x[np.clip(np.searchsorted(t, now, side="right") - 1, 0, len(x) - 1)]
    return replace(ref, acceleration=y)


SEED = None


def main():
    global SEED
    obs, grid = pinned_modules(); SEED = grid.SEED; row = obs.cases()["region_fast"]; N = 64
    devs = [obs.device(i, SEED) for i in range(N)]; models = [grid.calibrate(d, i)["learned"] for i, d in enumerate(devs)]
    out = {"label": "our simulation; pinned project instrument model", "pin": p.PIN, "command": "bin/light python3 -B -m studies.smoothfinger.skew", "threshold_n": 1.0, "instruments": N}
    def judge(packs):
        r = [grid.assess(m, q, "region_fast", row) for m, q in zip(models, packs)]
        return dict(false_contacts=sum(x["bad"] for x in r), worst_n=round(max(x["peak"] for x in r), 3), typical_n=round(float(np.median([x["peak"] for x in r])), 3))
    out["fixed_change_us"] = {str(us): judge([obs.read("region_fast", replace(d, accel_delay=d.accel_delay + us*1e-6), i, SEED) for i, d in enumerate(devs)]) for us in (-10, -5, 0, 5, 10, 12.5, 15, 17.5, 20, 25, 33.3, 50)}
    n = len(obs.read("region_fast", devs[0], 0, SEED).time); rng = np.random.default_rng(7)
    jit = {}
    for us in (1, 5, 10, 25): jit[str(us)] = judge([streams(obs, d, i, rng.uniform(-us, us, n)*1e-6) for i, d in enumerate(devs)])
    out["random_jitter_plus_minus_us"] = jit
    ph = rng.random((N, 2))
    for key, st in (("two_free_running_clocks_newest_reading", False), ("two_free_running_clocks_time_stamped", True)):
        r, refused = [], 0
        for i, d in enumerate(devs):
            # gap=1: the torque reading waits one 125 us period, because the acceleration arrives that much later here.
            try: m = obs.fit(two_clocks(obs, d, i, obs.CAL, ph[i, 0], st), 6, 1)
            except Exception as e:
                if "unrecognised configuration" not in str(e): raise
                refused += 1; continue
            r.append(grid.assess(m, two_clocks(obs, d, i, "region_fast", ph[i, 1], st), "region_fast", row))
        out[key] = dict(calibration_refused=refused, false_contacts=sum(x["bad"] for x in r), worst_n=round(max((x["peak"] for x in r), default=0), 3), typical_n=round(float(np.median([x["peak"] for x in r])), 3) if r else None)
    a = obs.run("region_fast"); f = obs.arm.sense(a, obs.NOM_POSITION, 0.); act = slice(270, int(row["stop"]) if int(row["stop"]) >= 0 else len(f))
    slope = float(np.max(np.abs(f[act][10:] - f[act][:-10])/(10*obs.DT))); out["hand"] = {"largest_acceleration_slope_m_s3_over_0.5ms": slope, "n_per_us": obs.NOMINAL*slope*1e-6/obs.END}
    RESULT.write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()
