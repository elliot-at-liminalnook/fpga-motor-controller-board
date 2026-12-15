"""Test the independent scoring method on public physical records from NIST.

This is a new analysis, not a reproduction of their table. Do not infer
synchronization where the archive has none. Do not extract or execute files.
"""
import argparse
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np

from ..baseline import save, tab
from ..held import need, digest
from . import ROOT, EVIDENCE, GF
from .reference import rms, rounded

ARCHIVE = ROOT / "docs/datasheets/revc/force/nistforce.zip"
SOURCE = "https://www.nist.gov/system/files/documents/el/isd/Finger-Force-Tracking.zip"
SHA = "4477ee4fc5977cc9aae8ec430a87e915e4048ed9a4e04dac985f24a0037e5950"
FS = 3000
FINGERS = [(m, i) for m in ("Impedance", "Resistance") for i in range(3)
           if m == "Impedance" or i != 0]


def acquire(fetch, path=ARCHIVE):
    if fetch and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".download")
        need(not part.is_symlink() and not path.is_symlink(), "invalid archive path")
        with part.open("xb") as f:
            try:
                subprocess.run(["curl", "-q", "--proto", "=https", "--fail", "--silent",
                                "--show-error", "--max-filesize", "43748704", "--max-time",
                                "150", SOURCE], stdout=f, check=True)
                f.flush()
                need(digest(part) == SHA, "public archive changed")
            except BaseException:
                part.unlink(missing_ok=True)
                raise
        part.rename(path)
    need(path.is_file() and not path.is_symlink() and digest(path) == SHA,
         "need matching NIST archive, use --fetch for first run")
    return path


def pair(z, method, finger, target):
    base = f"Finger Force Tracking/Hand 1 {method}/"
    base += ("Set Point" if target else "Time Varying") + f"/F{finger}_"
    suffix = f"_{target}N" if target else ""
    def load(name, header):
        item = z.getinfo(name)
        need(item.file_size < 13e6 and item.compress_type == ZIP_DEFLATED, "unexpected file")
        with z.open(item) as f:
            if header:
                expected = b"Time, Force X, Force Y, Force Z, Force_d X, Force_d Y, Force_d Z"
                need(f.readline().strip() == expected, "sensor fields changed")
            a = np.loadtxt(f, delimiter=",")
        need(np.all(np.isfinite(a)) and a.ndim == 2 and a.shape[1] == (7 if header else 6),
             "malformed data")
        return a
    onboard = load(base + method + suffix + ".csv", True)
    force = load(base + "LoadCell" + suffix, False)
    need(np.all(np.diff(onboard[:, 0]) >= 0) and 59 < onboard[-1, 0] < 61, "hand clock")
    return onboard, force[:, :3]


def start_point(magnitude, threshold):
    # Four consecutive 100 ms windows avoid detecting a single vibration.
    step = FS // 10
    v = magnitude[:len(magnitude)//step*step].reshape(-1, step).mean(1)
    valid = np.flatnonzero(np.convolve((v > threshold).astype(int), np.ones(4), "valid") == 4)
    need(valid.size > 0, "missing sustained contact")
    return int(valid[0]) * step


def block(x, width):
    need(len(x) > 0 and len(x) % width == 0, "partial averaging bins")
    return np.asarray(x).reshape(-1, width).mean(1)


def describe(method, finger, target, h, xyz):
    # Fixed windows in distinct clocks. The experimenter did not supply
    # aligned timestamps for the reference instrument.
    dynamic = not target
    load = np.linalg.norm(xyz, axis=1)
    alpha = [start_point(load, threshold) for threshold in (.12, .2, .3)]
    start = alpha[1]
    need(3*FS < min(alpha) and max(alpha) + 45*FS <= len(load), "insufficient record")
    window = slice(start + 5*FS, start + 45*FS)
    sample = h[(h[:, 0] >= 5) & (h[:, 0] < 45)]
    inside = np.linalg.norm(sample[:, 1:4], axis=1)
    goal = np.linalg.norm(sample[:, 4:7], axis=1)
    if not dynamic:
        need(np.allclose(goal, target, atol=.001, rtol=0), "steady request")
    ref = load[window]
    magnitude_rms = rms(ref-target) if not dynamic else ""
    z = xyz[:3*FS, 2]
    need(np.max(np.abs(np.mean(xyz[:3*FS], axis=0))) < .15, "opening offset")
    means = [load[j+5*FS:j+45*FS].mean() for j in alpha]
    row = dict(method=method, digit=finger, input_N=target or "variable",
               onboard_samples=len(h), median_hand_ms=1000*np.median(np.diff(h[:, 0])),
               load_samples=len(load), load_duration_s=len(load)/FS, first_s=start/FS,
               contact_sensitivity_ms=1000*np.ptp(alpha)/FS, sensitivity_mean_N=np.ptp(means),
               hand_request_mean_N=goal.mean(), hand_sensor_mean_N=inside.mean(),
               hand_estimate_rms_error_N=rms(inside-goal), reference_mean_N=ref.mean(),
               reference_z_mean_N=xyz[window, 2].mean(), reference_magnitude_rms_error_N=magnitude_rms,
               largest_magnitude_N=ref.max(), reference_change_N=ref[-5*FS:].mean()-ref[:5*FS].mean(),
               opening_z_mean_N=z.mean(), first_200ms_z_mean_N=z[:600].mean(),
               later_opening_z_mean_N=z[600:].mean(),
               later_opening_z_10ms_sd_gf=block(z[600:], 30).std()/GF)
    row.update({f"opening_z_sd_{d}_gf": block(z, n).std()/GF
                for d, n in (("raw", 1), ("1ms", 3), ("10ms", 30), ("100ms", 300), ("1s", 3000))})
    return rounded(row, 8)


def run(record=False, fetch=False):
    rows = []
    with ZipFile(acquire(fetch)) as z:
        need(len(set(z.namelist())) == len(z.namelist()) == 55, "archive inventory")
        for method, digit in FINGERS:
            for target in (1, 5, 10, 0):
                row = describe(method, digit, target, *pair(z, method, digit, target))
                if target == 1 or not target:
                    print(method, digit, target, *(row[k] for k in ("first_s", "hand_request_mean_N",
                          "hand_sensor_mean_N", "reference_mean_N", "opening_z_sd_10ms_gf")), flush=True)
                rows.append(row)
    save(EVIDENCE / "nist.csv", tab(rows), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--fetch", action="store_true", help="Get pinned public data from NIST if absent")
    args = ap.parse_args()
    run(args.record, args.fetch)
