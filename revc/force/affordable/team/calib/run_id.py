"""Station procedure plus identification for one device (plant side driver).

`calibrate(q_true, ramp_s, seed)` runs the station procedures on the true
device and passes ONLY the records to identify.py. Returns (constants,
details, station_seconds). The identifier never receives truth.
"""
from __future__ import annotations
import numpy as np
from . import station as S, identify as I

NAMEPLATE_NA = 0.043 / 0.0038
NAMEPLATE_GUIDE = 50.


def station_seconds(ramp_s, free=True, idle=True):
    """Powered test time only (excludes handling)."""
    t = .15 + 2 * ramp_s + .02
    if free:
        t += 3 * (.06 + .12)
    if idle:
        t += .10
    return t


def calibrate(q, ramp_s=1.0, seed=0, motor=True):
    rng = np.random.default_rng(seed)
    idle = I.tare(S.idle(q, rng=rng))
    stop = S.stop_ramp(q, ramp_s=ramp_s, rng=rng)
    sens = I.sensor(stop)
    out = dict(sensor=sens, idle=idle)
    if motor:
        fr_rec = S.free_steps(q, rng=rng)
        na, g = NAMEPLATE_NA, NAMEPLATE_GUIDE
        for _ in range(3):  # free-motion guide <-> stop-ramp force constant
            mot = I.motor(stop, guide=g)
            na = mot["newton_A"]
            fr = I.free(fr_rec, na)
            g = fr["guide"]
        out.update(motor=mot, free=fr)
    return out, station_seconds(ramp_s, free=motor)


def law_from(details, use):
    """use subset of {'tare','gain','motor','free'}"""
    law = {}
    if "gain" in use:
        law["load_scale"] = details["sensor"]["load_scale"]
        law["tare"] = details["sensor"]["tare"]
    if "tare" in use:
        law["tare"] = details["idle"]["tare"]
    if "motor" in use and "motor" in details:
        m = details["motor"]
        law.update(newton_A=m["newton_A"], coulomb=max(0., m["coulomb"]),
                   traction=max(0., m["traction"]))
    if "free" in use and "free" in details:
        f = details["free"]
        law.update(drag=max(0., f["drag"]), guide=f["guide"])
    return law
