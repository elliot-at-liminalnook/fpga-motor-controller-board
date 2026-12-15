"""A fast contact cue and an independent calculation for sustained force.

Both estimates use the same physical wrist sensor. They are *not*
independent protection. Durations and filters explored on these records
must be re-tested on data collected after selecting the algorithm.
"""
import argparse
import numpy as np

from . import EVIDENCE
from ..baseline import save, tab
from ..held import need
from .reference import rounded
from .wrist import (TIP, mass_and_balance, samples, point_map, contact,
                    average, load)

STARTS = np.arange(300000, 6000000, 50000)
LIMIT = 50000                        # us
FAST, SLOW, MEDIAN, COUNT = 24, 12, 35, 4
THRESHOLD = .5
LAG = 6500                           # us, free arm fit. See wrist.py.


def median(x, n):
    need(n % 2 == 1 and len(x) >= n, "median filter size")
    return np.median(np.lib.stride_tricks.sliding_window_view(x, n, axis=0), axis=-1)


def chain(cal, take, w, change=0):
    """Return the two streams on matching wrench times plus release times."""
    d = dict(samples(cal, take, LAG+change))
    a, b = d["pose"].box(FAST), d["aligned"].box(SLOW)
    need(np.array_equal(a.t, b.t), "asynchronous source grid")
    return a.t, a.ready, b.ready, a.six@w.T, b.six[:, :3]


def build_input(t, onset, duration, amplitude, direction):
    """5 ms raised-cosine transitions. Duration includes both transitions."""
    x = np.minimum(t-onset, onset+duration-t)
    rise = .5*(1.-np.cos(np.pi*np.clip(x/5000., 0., 1.)))
    return (rise*amplitude)[:, None]*direction


def threshold(x):
    """Four consecutive readings on the same component with the same sign."""
    window = np.lib.stride_tricks.sliding_window_view(x, COUNT, axis=0)
    yes = (window.min(-1) > THRESHOLD) | (window.max(-1) < -THRESHOLD)
    return np.any(yes, axis=1)


def natural(t, r1, r2, a, b):
    x = threshold(a[:, :2])
    y = threshold(median(b, MEDIAN))
    def rises(v):
        return int(np.sum(np.diff(np.r_[False, v].astype(int)) > 0))
    return rises(x), rises(y)


def experiment(chain_data, w, point, direction, level, width):
    t, r1, r2, x1, x2 = chain_data
    hit1, hit2, ambiguous, late, latencies = [], [], 0, 0, []
    point_input = w@contact(point)
    for k in STARTS:
        # Use a fresh, isolated injection at each origin. Include enough
        # unaltered history to fill all filters. Never start before tare.
        i, j = np.searchsorted(t, [k-91000, k+85000])
        need(i >= 0 and j <= len(t) and t[i] < k-80000 and t[j-1] >= k+70000, "short trial")
        raw = build_input(t[i:j], k, width, level, direction)
        a = x1[i+FAST-1:j, :2]
        b = x2[i+SLOW-1:j]
        def arrival(stream, clock, filt):
            change = threshold(stream)
            times = clock[i+filt+COUNT-2:j]-k
            need(len(change) == len(times), "lost filter times")
            return min(times[change & (times >= 0)], default=1.e6)
        if min(arrival(a, r1, FAST), arrival(median(b, MEDIAN), r2, SLOW+MEDIAN-1)) <= LIMIT:
            ambiguous += 1
            continue
        y1 = a+average(raw, FAST)@point_input[:2].T
        y2 = median(b+average(raw, SLOW), MEDIAN)
        h = arrival(y1, r1, FAST)
        j2 = arrival(y2, r2, SLOW+MEDIAN-1)
        hit1.append(h <= LIMIT)
        hit2.append(j2 <= LIMIT)
        if min(h, j2) <= LIMIT:
            latencies.append(min(h, j2)*.001)
        elif min(h, j2) < 1.e6:
            late += 1
    fast_false, slow_false = natural(*chain_data)
    return dict(origins=len(STARTS), fast_natural=fast_false, slow_natural=slow_false,
                ambiguous=ambiguous, fast_hits=sum(hit1), slow_hits=sum(hit2),
                either=len(latencies), behind_deadline=late,
                missed=len(STARTS)-len(latencies)-ambiguous,
                median_ms=np.median(latencies) if latencies else None,
                p95_ms=np.percentile(latencies, 95) if latencies else None)


AXES = {"X": np.array([1., 0., 0.]), "Y": np.array([0., 1., 0.]),
        "Z": np.array([0., 0., 1.]), "XYZ": np.ones(3)/np.sqrt(3)}


def run(record=False):
    cal, takes = load()
    _, com = mass_and_balance(cal)
    w = point_map(dict(samples(cal, takes[0], LAG))["pose"].box(FAST).six, TIP)
    out = []
    for shift in (0, 2000, -2000):
        streams = chain(cal, takes[1], w, shift)
        for axis, v in AXES.items():
            for location, r in (("tip", TIP), ("COM", com)):
                for duration, amplitude in ((85000, 1.), (85000, -1.), (85000, .75),
                                            (25000, 1.), (10000, 1.), (10000, 5.)):
                    if shift and (duration, amplitude) != (85000, 1.):
                        continue
                    row = dict(lag_us=LAG+shift, axis=axis, location=location,
                               duration_ms=duration*.001, level_N=amplitude,
                               **experiment(streams, w, r, v, amplitude, duration))
                    out.append(rounded(row))
                    if amplitude == 1. and axis == "X":
                        print(*(row.get(k) for k in ("lag_us", "location", "duration_ms",
                              "fast_natural", "slow_natural", "ambiguous", "either", "median_ms")))
    save(EVIDENCE/"wrist_pair.csv", tab(out), record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record", action="store_true")
    run(ap.parse_args().record)
