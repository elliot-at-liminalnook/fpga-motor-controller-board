"""Audit Revision C with an independent spectral calculation and paired inputs.

Force conversion is illustrative. C's clamp measures reaction moment.
A fixed perpendicular lever transmits that moment to one point.
"""
import argparse
import csv
import json
import math
import numpy as np

from ..baseline import save, tab
from ..held import need, digest
from . import GF, EVIDENCE, OUT, C_INPUT

# (preload Nm, sine peak Nm, example lever m). Independent of dyno.Exercise.
TASKS = {"P": (.14, .0007, .035), "arm": (1.6, .008, .3), "H": (8.64, .0288, .45)}
RATE, PERIOD, START = 20000, 400, 1200
COLUMNS = {"target": 2, "request": 3, "current": 4, "sensed_A": 5, "motor": 7,
           "load": 9, "seen": 11, "rotor": 13, "speed": 14,
           "trip": 18, "active": 22, "fault": 23, "wire_A": 30}


def rounded(row, sig=9):
    return {k: float(f"{v:.{sig}g}") if isinstance(v, (float, np.floating)) else v
            for k, v in row.items()}


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def tone(values, origin):
    """Peak sine coefficient. A quarter-cycle delay gives -90 degrees."""
    n = len(values)
    need(n > 0 and n % PERIOD == 0 and np.all(np.isfinite(values)), "invalid 50 Hz window")
    # Convert the FFT's cosine coefficient at the first sample into a sine
    # coefficient at the stated absolute 50 us frame-midpoint reference.
    bin_value = np.fft.rfft(values)[n // PERIOD]
    return bin_value * 2j / n * np.exp(-2j * np.pi * (origin + .5 - START) / PERIOD)


def wave(k):
    return np.sin(2 * np.pi * (k + .5 - START) / PERIOD)


def score(y, start, dc, size):
    """Decompose total squared error into mean, tone, and remaining AC."""
    k = np.arange(start, start + len(y))
    mean = float(np.mean(y))
    h = tone(y, start)
    residual = y - mean - h.real * wave(k) - h.imag * wave(k + PERIOD // 4)
    gap = rms(y - dc - size * wave(k))
    rest = rms(residual)
    err = math.hypot(mean - dc, abs(h - size) / math.sqrt(2), rest)
    need(abs(gap - err) < 5e-12 * (1. + abs(dc)), "energy decomposition")
    return dict(bias=mean - dc, rms=gap, peak=float(abs(h)), gain=float(abs(h)) / size,
                phase=float(np.angle(h, deg=True)) if abs(h) > size * 1.e-8 else "",
                other=rest, tone_error=float(abs(h - size)) / size)


def verify_file(path, controller, group):
    if group == "original":
        info = json.loads((EVIDENCE.parent.parent / "evidence" / f"dyno-{controller}.json").read_text())
        sha = info["raw" if controller == "arm" else "observed"]
    else:
        info = json.loads((EVIDENCE / (group + ".json")).read_text())
        need(info["reference"] == C_INPUT, "wrong baseline")
        sha = info["runs"][controller]["trace"]
    need(digest(path) == sha, "trace source changed " + str(path))


def read(path, motor, label, axis, n):
    # Independent column numbers. The original C fixture prints axis and
    # frame first followed by SI data. Normalize axis B to closing positive.
    prefix = f"{motor}_{label} {axis} "
    with path.open() as f:
        raw = np.loadtxt((line[len(prefix):] for line in f if line.startswith(prefix)))
    need(raw.shape == (n, 47) and np.all(np.isfinite(raw)) and
         np.array_equal(raw[:, 0], np.arange(n)), "missing/extra/invalid records " + prefix)
    z = raw[:, 1:]
    sign = 1 - 2 * axis
    data = {name: z[:, i - 2] * sign for name, i in COLUMNS.items()}
    need(np.all(data["trip"] == -sign) and np.all(data["active"][200:] == sign)
         and np.all(data["fault"] == 0), "fixture stopped " + prefix)
    t, amplitude, _ = TASKS[motor]
    k = (np.arange(n) // 10) * 10
    x = np.clip((k - 100) / 700, 0, 1)
    polarity = {"small": 1, "null": 0, "inverse": -1}[label]
    target = t * x * x * (3 - 2*x) + polarity * amplitude * np.where(k >= START, wave(k - .5), 0)
    need(np.max(np.abs(data["target"] - target)) < 1.e-9, "input scale, polarity or timing")
    return data


def replay(controller, long=False):
    base = OUT / (controller + "-long.txt") if long else OUT.parent / ("dyno-" + controller + ".txt")
    signed = base if long else OUT / (controller + "-probes.txt")
    verify_file(base, controller, "settling" if long else "original")
    if not long:
        verify_file(signed, controller, "probes")
    for motor in (["P"] if long else TASKS):
        for axis in (0, 1):
            k = 16000 if long else 3200
            trio = [read(base if lab == "small" else signed, motor, lab, axis, k)
                    for lab in ("small", "null", "inverse")]
            p, z, m = trio
            for key in p:
                need(np.array_equal(p[key][:START], z[key][:START]) and
                     np.array_equal(p[key][:START], m[key][:START]), "unequal starting conditions")
            yield motor, axis, trio


def summaries(controller, motor, axis, trio, start, end):
    dc, amp, radius = TASKS[motor]
    p, z, m = trio
    i = slice(start, end)
    yp, yz, ym = (trial["load"][i] for trial in trio)
    # Suppress transients common to the three separate runs. Only 'raw'
    # is achieved tracking. Other rows describe diagnostic interventions.
    for mode, result, center in (("raw", yp, dc), ("null", yz, dc),
                                 ("positive_minus_null", yp - yz, 0.),
                                 ("odd", .5 * (yp - ym), 0.),
                                 ("even", .5 * (yp + ym) - yz, 0.)):
        r = score(result, start, center, amp)
        attention = mode in {"raw", "positive_minus_null", "odd"}
        yield rounded(dict(controller=controller, fixture=motor, axis=axis, mode=mode,
                     from_ms=start/20, to_ms=end/20, lever_mm=radius*1000,
                     preload_Nm=dc, amplitude_Nm=amp,
                     bias_Nm=r["bias"], measured_tone_Nm=r["peak"], gain=r["gain"],
                     phase_deg=r["phase"], other_Nm=r["other"],
                     tracking_rms_Nm=r["rms"] if attention else "",
                     equivalent_bias_gf=r["bias"]/(GF*radius),
                     equivalent_peak_gf=r["peak"]/(GF*radius),
                     tracking_rms_gf=r["rms"]/(GF*radius) if attention else "",
                     tone_error_pct=100*r["tone_error"] if attention else "",
                     stopped_rotor_samples_pct=np.mean(p["speed"][i] == 0)*100 if mode == "raw" else "",
                     sensor_to_load_rms_gf=rms(p["seen"][i]-yp)/(GF*radius) if mode == "raw" else "",
                     drive_to_load_rms_gf=rms(p["motor"][i]-yp)/(GF*radius) if mode == "raw" else "",
                     wire_range_mA=np.ptp(p["wire_A"][i])*1000 if mode == "raw" else ""))


def validate(rows):
    path = EVIDENCE.parent.parent / "evidence/shortlist-force.csv"
    with path.open() as f:
        base = {(row["case"], int(row["axis"])): row for row in csv.DictReader(f)}
    first = [r for r in rows if r["from_ms"] == 80 and r["mode"] == "raw"]
    need(len(first) == 12, "initial window missing")
    for row in first:
        old = base[(row["fixture"] + "_small", row["axis"])]
        for before, now in (("gain", "gain"), ("rms_Nm", "tracking_rms_Nm"),
                            ("mean_offset_Nm", "bias_Nm"), ("angle_deg", "phase_deg"),
                            ("residual_Nm", "other_Nm"), ("tone_error_pct", "tone_error_pct")):
            expected = float(old[row["controller"] + "_" + before])
            if now == "bias_Nm":
                expected *= 1 - 2 * row["axis"]
            need(math.isclose(expected, row[now], rel_tol=2e-7, abs_tol=1e-11), "old calculation " + now)
    for r in rows:
        if r["fixture"] != "P":
            continue
        if r["from_ms"] == 80 and r["mode"] == "null":
            need(r["gain"] > .95, "review initial no-tone transient")
        if r["from_ms"] == 720 and r["mode"] == "raw":
            need(r["gain"] < .01 and abs(r["equivalent_bias_gf"]) < .5,
                 "review sustained adjustment failure")


def chart(controller, axis, trio):
    # Each point averages half a millisecond. Min and max include frame
    # averages, not within-frame switching peaks.
    t, a, r = TASKS["P"]
    def view(y):
        return (y.reshape(-1, 10) - t) / (r * GF)
    y, null, rev = (view(d["load"]) for d in trio)
    estimate = view(trio[0]["seen"])
    initial = view(trio[0]["target"])
    for k in range(len(y)):
        yield rounded(dict(controller=controller, axis=axis, center_ms=k*.5+.25,
            request_gf=initial[k, 0], actual_gf=y[k].mean(), low_gf=y[k].min(), high_gf=y[k].max(),
            sensor_gf=estimate[k].mean(), null_gf=null[k].mean(), inverse_gf=rev[k].mean()), sig=7)


def run(record=False):
    rows, data = [], []
    for controller in ("arm", "fpga"):
        for motor, axis, trio in replay(controller):
            rows.extend(summaries(controller, motor, axis, trio, 1600, 3200))
        for motor, axis, trio in replay(controller, True):
            for start in range(3200, 16000, 1600):
                rows.extend(summaries(controller, motor, axis, trio, start, start+1600))
            data.extend(chart(controller, axis, trio))
    validate(rows)
    need(len(data) == 6400 and len(rows) == 220, "paired coverage")
    save(EVIDENCE / "reference.csv", tab(rows), record)
    save(EVIDENCE / "settling.csv", tab(data), record)
    for row in rows:
        if row["axis"] == 0 and row["fixture"] == "P" and row["from_ms"] in (80, 720):
            print(*(row[k] for k in ("controller", "from_ms", "mode", "gain",
                                    "equivalent_bias_gf", "tracking_rms_gf")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
