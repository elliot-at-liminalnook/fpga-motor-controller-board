#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Put the VESC adapter through the shared bench's screens on simulated imperfect units.

    cd independent/commercial && for s in "default" "1100 Hz" ...; do bin/light python3 adapters/vesc/bench_screens.py "$s"; done

Units come from bm.device('development', n): their spreads are estimates. Writes bench.json here."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bench import bm

LIB = {"vesc": "libvesc", "edu": "libvesc_edu"}
SPAN = {"vesc": 165.0, "edu": 66.0}            # 1.65 V / (0.5 mohm x gain 20 or 50)


def setup(bw, f_zv=30000, **options):
    return {"config": {"current_bw_hz": bw}, "board": {"pwm_hz": f_zv / 2}, "options": {"f_zv": f_zv, **options}}


SETUPS = {
    "default": setup(0), "1100 Hz": setup(1100), "1100 Hz, V0+V7": setup(1100, sample_mode=1),
    "1100 Hz, 30 kHz PWM, no cut-off": setup(1100, 60000, cc_min_current=0),
}


def unit(board, k):
    return bm.device("development", k, SPAN[board])


def screens(board, motor, name, units=3):
    s, out = SETUPS[name], dict(board=board, motor=motor, setup=name, current=[], inc=[])
    pts = dict(P=[(.005, 0), (.05, 0), (.5, 0), (.5, 20)], H=[(.5, 0), (2, 0), (10, 0), (10, 96), (10, 192)])[motor]
    for iq, w in pts:
        late = {"commands": [{"t": .05, "mode": "current", "iq_a": iq}]}   # let the firmware see a turning motor first
        r = [bm.current(LIB[board], motor, iq, w, settle=.4, more=bm.merge(bm.merge(unit(board, k), s), late)) for k in range(units)]
        bad = [x.get("why") for x in r if not x["ok"]]
        out["current"].append(dict(iq=iq, speed=w, failed=bad) if bad else dict(
            iq=iq, speed=w, err_ma=[round(1e3 * x["error_a"], 2) for x in r], band_ma=[round(1e3 * x["band_a"], 2) for x in r],
            mean_pass=sum(x["mean_pass"] for x in r), band_pass=sum(x["band_pass"] for x in r), of=units))
    for base in dict(P=[0.0, .5], H=[0.0, 5.0])[motor]:
        r = [bm.increments(LIB[board], motor, base, more=bm.merge(unit(board, k), s)) for k in range(units)]
        bad = [x.get("why") for x in r if not x["ok"]]
        out["inc"].append(dict(base=base, failed=bad) if bad else dict(
            base=base, asked_ma=1e3 * r[0]["asked_a"], got_ma=[round(1e3 * x["mean_change_a"], 2) for x in r],
            signs=[x["signs"] for x in r], passed=sum(x["passed"] for x in r), of=units))
    return out


def bandwidth(motor, name):
    m = SETUPS[name]
    r = bm.bandwidth("libvesc", motor, bias=.2 * bm.MOTORS[motor]["i_max_a"], more=m, span=.1, settle=.04,
                     freqs=(60, 100, 200, 300, 450, 600, 800, 1000, 1250, 1500, 1900, 2400, 3000, 3800))
    return {k: r.get(k) for k in ("ok", "why", "bw_3db_hz", "bw_90deg_hz", "peak_gain", "crossover_hz", "phase_margin_deg")} | dict(motor=motor, setup=name)


if __name__ == "__main__":
    f = HERE / "bench.json"
    names = sys.argv[1:] or list(SETUPS)       # one name per call keeps each call under a minute
    res = json.loads(f.read_text()) if f.exists() else {}
    for name in names:
        t = time.time()
        e = dict(screens=[screens(b, m, name) for b, m in (("vesc", "P"), ("edu", "P"), ("vesc", "H"))])
        e["bandwidth"] = bandwidth("H", name)
        res[name] = e; f.write_text(json.dumps(res, indent=1) + "\n")
        print(name, round(time.time() - t, 1), "s")
        for r in e["screens"]: print(" ", json.dumps(r))
        print("  ", json.dumps(e["bandwidth"]), flush=True)
