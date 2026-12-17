"""Simulated calibration station. Plant side: knows the true device.

Each procedure runs the frozen C++ bench on the TRUE device profile and
returns ONLY what the station's instruments and the device's own sensors
would report. The identifier (identify.py) consumes these records.

Station instruments (modelled here, priced in CALIB.md):
  - a stiff stop carrying a reference load cell: contact force + white noise
    STATION_RMS_N, quantized to STATION_LSB_N, read at 20 kHz, then
    decimated to 1 kHz averages;
  - the device's own bridge (sensed), own current ADC (q_adc) and own
    encoder (encoder) are taken from the bench's own sensor models.

Current-mode tests use an inert outer loop (mode 0, kp=ki=0, kd~0) so the
station's current request passes through the device's own current regulator
via the bench input `current` (Intent.correction). Commanded current, not
true current, is what a deployed controller can set; identifying constants
relative to it absorbs current-sense gain and offset.
"""
from __future__ import annotations
import numpy as np
from ... import lab
from .... import finger
from ...jobs import HZ

STATION_RMS_N = 0.0005   # 0.5 mN rms per 20 kHz sample (assumed; see CALIB.md)
STATION_LSB_N = 0.0001
DECIM = 20               # 20 kHz -> 1 kHz records

INERT = dict(mode=0., kp=0., ki=0., kd=1e-6, dither=0.)


def _dec(x):
    n = len(x) // DECIM * DECIM
    return np.asarray(x[:n]).reshape(-1, DECIM).mean(axis=1)


def _record(y, rng, station=True):
    out = dict(t=_dec(np.arange(len(y)) / HZ), raw=_dec(y.sensed),
               i_meas=_dec(y.q_adc), i_set=_dec(y.amps), pos=_dec(y.encoder),
               angle=_dec(y.raw_angle))
    if station:
        f = y.actual + STATION_RMS_N * rng.standard_normal(len(y))
        out["ref_N"] = _dec(np.round(f / STATION_LSB_N) * STATION_LSB_N)
    return out


def stop_ramp(q, peak_A=.45, ramp_s=1.0, stop_m=3e-4, rng=None, settle_s=.15):
    """Triangle current request against the station stop.

    0 -> small approach current (reach the stop) -> linear ramp up to peak_A
    -> back down to the approach level. ramp_s is the duration of each leg.
    """
    rng = rng or np.random.default_rng(0)
    n0 = int(settle_s * HZ); n1 = int(ramp_s * HZ)
    lo = .06
    cur = np.r_[np.linspace(0, lo, n0), np.linspace(lo, peak_A, n1),
                np.linspace(peak_A, lo, n1), np.full(int(.02 * HZ), lo)]
    u = finger.schedule(len(cur) / HZ, surface=stop_m)
    u[:, list(finger.INPUT).index("current")] = cur
    y = lab.run(q.modify(law=INERT), u)
    rec = _record(y, rng)
    rec["leg"] = _dec(np.r_[np.zeros(n0), np.ones(n1), -np.ones(n1), np.zeros(int(.02 * HZ))])
    return rec


def free_steps(q, levels=(.08, .12, .16), each_s=.06, back_s=.12, rng=None):
    """No contact. Current steps forward then reverse to return; own sensors only."""
    rng = rng or np.random.default_rng(1)
    seq = []
    for a in levels:
        seq += [np.full(int(each_s * HZ), a), np.full(int(back_s * HZ), -a * .8)]
    cur = np.concatenate(seq)
    u = finger.schedule(len(cur) / HZ, surface=.05)
    u[:, list(finger.INPUT).index("current")] = cur
    y = lab.run(q.modify(law=INERT), u)
    return _record(y, rng, station=False)


def idle(q, seconds=.10, rng=None):
    """Powered, zero request, no contact: own sensors only (runtime tare)."""
    rng = rng or np.random.default_rng(2)
    u = finger.schedule(seconds, surface=.05)
    y = lab.run(q.modify(law=INERT), u)
    return _record(y, rng, station=False)


def stop_steps(q, levels=(.10, .25, .40), hold_s=1.0, avg_s=.4, stop_m=3e-4, rng=None,
               readability_N=.0000981):
    """Step-and-hold current levels against a slow reference (balance-like).

    Each level is held hold_s; the station reports the mean of the last avg_s
    of the contact force rounded to the balance readability (0.01 g), and the
    device's own bridge mean over the same window. Returns per-level means.
    """
    rng = rng or np.random.default_rng(0)
    n = int(hold_s * HZ)
    cur = np.concatenate([np.linspace(0, levels[0], int(.1 * HZ))] + [np.full(n, a) for a in levels])
    u = finger.schedule(len(cur) / HZ, surface=stop_m)
    u[:, list(finger.INPUT).index("current")] = cur
    y = lab.run(q.modify(law=INERT), u)
    k0 = int(.1 * HZ); w = int(avg_s * HZ)
    ref, raw = [], []
    for j in range(len(levels)):
        end = k0 + (j + 1) * n
        f = y.actual[end - w:end].mean() + STATION_RMS_N / np.sqrt(w) * rng.standard_normal()
        ref.append(np.round(f / readability_N) * readability_N)
        raw.append(y.sensed[end - w:end].mean())
    return dict(ref_N=np.array(ref), raw=np.array(raw), seconds=len(cur) / HZ)


def breakaway(q, peak_A, ramp_s=.4, rng=None):
    """Free air, own sensors only: slow current ramp 0 -> +peak, back to 0,
    0 -> -peak, back to 0. The identifier finds the current at first motion."""
    rng = rng or np.random.default_rng(3)
    n = int(ramp_s * HZ)
    up = np.linspace(0, peak_A, n)
    cur = np.r_[up, up[::-1], -up, -up[::-1]]
    u = finger.schedule(len(cur) / HZ, surface=.05)
    u[:, list(finger.INPUT).index("current")] = cur
    y = lab.run(q.modify(law=INERT), u)
    return _record(y, rng, station=False)
