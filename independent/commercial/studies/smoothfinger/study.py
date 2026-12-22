"""Friction-free finger: what caused the gap, and does a bought drive close it?

Each part takes about a minute:  bin/light python3 -B -m studies.smoothfinger.study PART
Parts: isolate_a isolate_b noise steps drives:NAME (names below) force_gain
       partner:NAME (what rounding combines with), friction:NAME:LEVEL, hand:NAME:CODES
Results are merged into results.json with the command that made them.
"""
import fcntl, json, subprocess as sp, sys
import numpy as np
from studies.smoothfinger import pinned as p

RESULT = p.HERE / "results.json"
ISOLATE_A = [("as pinned", {}, {}), ("current reading not rounded", dict(ADC_FRAC=60), {}), ("pulse width not rounded", dict(PWM_FRAC=60), {}),
             ("pulse remainder carried forward", dict(CARRY=1), {}), ("neither rounded", dict(ADC_FRAC=60, PWM_FRAC=60), {}),
             ("motor angle not rounded", dict(ENC=1), {}), ("loop gain halved", dict(GAIN=.5), {}), ("loop gain doubled", dict(GAIN=2), {})]
ISOLATE_B = [("samples 2 us later", {}, dict(shift=1344)), ("samples 0.5 us later", {}, dict(shift=1596)), ("samples 0.5 us earlier", {}, dict(shift=1764)), ("samples 2.3 us earlier", {}, dict(shift=2064)), ("14 samples, not 7", {}, dict(n=14, shift=2016)),
             ("quiet torque sensor", {}, dict(torque_noise=0.)), ("solver step halved", {}, dict(steps=2)), ("half the current range", dict(RANGE=.5), {}),
             ("6 samples, not 7", {}, dict(n=6, shift=2068)), ("force loop off", dict(KI=0, KP=0), {})]
NOISE = (0, .1, .2, .3, .5, 1., 1.65, 4.7)
VOLT = {"servo.voltage_mode_control": 1}
R20 = {"servo.current_sense_ohm": .02}
CONFIG = {
    "c1": ("moteus/libmoteus.so", {}, {}), "c1_voltage": ("moteus/libmoteus.so", VOLT, {}), "c1_gain40": ("moteus/libmoteus.so", {"csa_gain": 40}, {}),
    "c1_10mohm": ("moteus/libmoteus.so", {"servo.current_sense_ohm": .01}, dict(shunt=.01)), "c1_20mohm": ("moteus/libmoteus.so", R20, dict(shunt=.02)), "n1": ("moteus/libmoteus_n1.so", {}, {}), "x1": ("moteus/libmoteus_x1.so", {}, {}),
    "odrive056_gain80": ("odrive/libodrive56.so", {"csa_gain": 80}, {}), "odrive056": ("odrive/libodrive56.so", {}, {}), "c1_rewound": ("moteus/libmoteus.so", {}, dict(wind=4)),
}
CODES = (.6, 1.65, 4.7); BWS = (25, 50, 100, 200, 400, 1000, 2000)  # the moteus adapter follows the maker's tool and stops at 1000


def save(part, value, cmd=None):
    lock = open(p.OUT / "study.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)  # short parts may finish together
    d = json.loads(RESULT.read_text()) if RESULT.exists() else {"label": "our simulation", "pin": p.PIN}
    d[part] = {"command": f"bin/light python3 -B -m studies.smoothfinger.study {cmd or part}", "results": value}
    RESULT.write_text(json.dumps(d, indent=1) + "\n")


def unit(stream, i):
    """One imperfect device. Spreads are our estimates, not maker tolerances.

    Stream 3 was the confirmation set of a first pass whose bandwidth sweep was too narrow; the final pass uses fresh units."""
    r = np.random.default_rng([{"selection": 2, "confirmation": 4, "friction": 5, "hand": 6}[stream], i, 5150])
    return dict(seed=int(r.integers(1, 2**31)), r_err=round(float(r.uniform(-.1, .1)), 4), l_err=round(float(r.uniform(-.1, .1)), 4))


def isolate(cases):
    out = {}
    for name, env, kw in cases:
        try: r = [p.arm(env, axis=a, **kw)[0] for a in (0, 1)]
        except (ValueError, sp.CalledProcessError) as e: out[name] = {"outcome": f"stopped or refused: {e}"[:160]}; print(name, out[name], flush=True); continue
        out[name] = {"axis_a": r[0], "axis_b": r[1]}
        print(f"{name:36s} {r[0]['rms_gf']:.3f} {r[1]['rms_gf']:.3f}  ripple {r[0]['ripple_gf']:.3f} {r[1]['ripple_gf']:.3f}", flush=True)
    return out


def drives(name, codes=CODES):
    lib, opt, kw = CONFIG[name]; out = {}
    for c in codes:
        pick = {}
        for bw in BWS:
            try: pick[bw] = float(np.mean([p.drive(lib, opt, bw=bw, noise=c, **unit("selection", i), **kw)["rms_gf"] for i in range(3)]))
            except (ValueError, RuntimeError) as e: pick[bw] = None; print(name, c, bw, str(e)[:100])
        ok = {b: v for b, v in pick.items() if v is not None}
        if not ok: out[str(c)] = {"selection_rms_gf": pick, "outcome": "stopped at every setting"}; continue
        best = min(ok, key=ok.get); raw, cal = [], []; info = ""
        for i in range(12):
            u = unit("confirmation", i); a = p.drive(lib, opt, bw=best, noise=c, **u, **kw); info = a.pop("info"); raw.append(a)
            # Calibrate once, then repeat with the request pre-shaped for this unit's measured size and delay.
            b = p.drive(lib, opt, bw=best, noise=c, **{**u, "seed": u["seed"] + 1}, shape=round(2.0394/max(a["peak_gf"], .7), 4), lead_deg=round(-a["phase_deg"], 2), **kw); b.pop("info"); cal.append(b)
        q = lambda r, k: dict(median=round(float(np.median([x[k] for x in r])), 3), worst=round(float(np.max([x[k] for x in r])), 3))
        out[str(c)] = {"bandwidth_hz": best, "selection_rms_gf": pick, "drive": info, "units": 12, "rms_gf": q(raw, "rms_gf"), "ripple_gf": q(raw, "ripple_gf"), "rms_gf_after_calibration": q(cal, "rms_gf")}
        print(name, c, best, out[str(c)]["rms_gf"], out[str(c)]["ripple_gf"], out[str(c)]["rms_gf_after_calibration"], flush=True)
    return out


# What does rounding combine with? Both paths switch at 60 kHz, three pulses per update. One pulse (20 kHz) triples the
# winding ripple. PWM_FRAC=-2 makes the pulse step four times coarser. SPREAD copies the logic path's pulse steps.
# Four average forces, because one is not representative.
PARTNER = {"as pinned": ({}, {}), "one pulse per update": ({}, dict(pulses=1)), "one pulse, step 4 times coarser": (dict(PWM_FRAC=-2), dict(pulses=1)),
           "three pulses, step 4 times coarser": (dict(PWM_FRAC=-2), {}), "current not rounded": (dict(ADC_FRAC=60), {}),
           "current not rounded, one pulse": (dict(ADC_FRAC=60), dict(pulses=1)), "0.5 code of noise": (dict(GAUSS=.5), {}), "motor angle not rounded": (dict(ENC=1), {}),
           "pulse steps as in the logic path": (dict(SPREAD=1, PWM_FRAC=60), {}), "one update more delay": (dict(WAIT=1), {}), "0.1 code of noise after rounding": (dict(POST=.1), {}),
           "one extra bit": (dict(ADC_FRAC=1), {}), "half the current range": (dict(RANGE=.5), {})}
PRELOAD_GF = (0., .7, 1.4, 2.1)


def partner(name):
    env, kw = PARTNER[name]; r = []
    for g in PRELOAD_GF:
        for a in (0, 1):
            pre = p.PRELOAD + g*p.LEVER*p.GF; s, y = p.arm(env, axis=a, frames=8000, start=6400, preload=pre, **kw)
            r.append(dict(preload_offset_gf=g, axis=a, rms_gf=s["rms_gf"], ripple_gf=s["ripple_gf"], sensed_minus_true_ma=float(1e3*np.std((y[:, p.SENSED] - y[:, p.Q])[6400:]))))
    v = [x["rms_gf"] for x in r]; print(name, "median", round(float(np.median(v)), 3), "range", round(min(v), 3), round(max(v), 3), flush=True)
    return dict(median=float(np.median(v)), lowest=min(v), highest=max(v), runs=r)


LEVELS = {"0": 0., "0.3": .3*p.LEVER*p.GF, "1.6": .000561, "3": 3*p.LEVER*p.GF, "21": .00718}  # gram-force: newton-metres


def friction(name, level):
    """Fixed friction at the output. Bandwidth is chosen at each level on 8 units and scored on 24 fresh ones, at 1.65 codes of noise."""
    d = LEVELS[level]
    if name.startswith("arm"):   # arm_CODES: the pinned Arm path has a torque-balance check that the bought-drive bench leaves out
        c = float(name[4:]); r = []
        for s in ((1, 2, 3) if c else (1,)):
            for a in (0, 1):
                try: r.append(p.arm(dict(GAUSS=c, SEED=s), axis=a, frames=8000, start=6400, drag=d)[0]["rms_gf"])
                except ValueError: r.append(None)
        ok = [x for x in r if x is not None]; return dict(friction_gf=d/p.LEVER/p.GF, runs=r, median=float(np.median(ok)) if len(ok) == len(r) else None, stopped=len(r) - len(ok))
    return dict(friction_gf=d/p.LEVER/p.GF, **choose(name, 1.65, [(bw, {}) for bw in (25, 50, 100, 400, 1000)], "friction", 24, drag=d))


def choose(name, codes, settings, stream, count, **more):
    lib, opt, kw = CONFIG[name]; pick = {}
    def one(bw, extra, st, i):
        try: return p.drive(lib, {**opt, **extra}, bw=bw, noise=codes, **unit(st, i), **kw, **more)["rms_gf"]
        except (ValueError, RuntimeError): return None
    for bw, extra in settings:
        r = [one(bw, extra, "selection", i) for i in range(8)]; pick[str(extra.get("servo.pid_dq_hz", bw))] = None if None in r else float(np.mean(r))
    ok = {k: v for k, v in pick.items() if v is not None}
    if not ok: return dict(selection_rms_gf=pick, outcome="stopped at every setting")
    best = min(ok, key=ok.get); bw, extra = settings[list(pick).index(best)]; r = [one(bw, extra, stream, i) for i in range(count)]
    return dict(selection_rms_gf=pick, bandwidth_hz=float(best), units=count, runs=r, median=None if None in r else float(np.median(r)), stopped=r.count(None))


def hand(name, codes):
    """Current-loop bandwidth written straight into the drive, past the 1000 Hz limit of the maker's set-up tool."""
    return choose(name, codes, [(1000, {"servo.pid_dq_hz": h}) for h in (400, 1000, 2000, 3000)], "hand", 24)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "isolate_a": save(a, isolate(ISOLATE_A))
    elif a == "isolate_b": save(a, isolate(ISOLATE_B))
    elif a == "noise": save(a, {str(n): [p.arm(dict(GAUSS=n, SEED=s))[0] for s in ((1, 2, 3) if n else (1,))] for n in NOISE})
    elif a == "steps": save(a, {str(b): p.arm(dict(ADC_FRAC=b))[0] for b in (0, 1, 2, 3, 4)})
    elif a.startswith("drives:"): save("drives_" + a[7:], drives(a[7:]), a)
    elif a == "force_gain":  # development units only: does more force feedback help the stock c1?
        r = {str(ki): [p.drive(noise=.6, bw=200, seed=x, ki=ki, **({"kp": 0} if ki == 0 else {})) for x in (1, 2)] for ki in (0, 5, 20, 40)}; save(a, r)
        print({k: [(round(x["rms_gf"], 3), round(x["bias_gf"], 3)) for x in v] for k, v in r.items()})
    elif a.startswith("partner:"): save(a, partner(a[8:]), f'"{a}"')
    elif a.startswith("friction:"): _, n, l = a.split(":"); r = friction(n, l); print(a, r, flush=True); save(a, r)
    elif a.startswith("hand:"): _, n, c = a.split(":"); r = hand(n, float(c)); print(a, r, flush=True); save(a, r)
    else: raise SystemExit(__doc__)
