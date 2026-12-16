"""Installed cost of each sensing option per finger, and family 6-9 hand calculations.

Costs: parts from candidates.py (cited source prices); everything else is an
ALLOWANCE at the protocol's $45/h, labelled as such. Batch of eight assumed
equal to unit prices (conservative: no quantity breaks).

Family hand calculations (not simulated; the bench lacks families 6-9):
  F8 Obstruction: finger at 20 mm/s hits a stiff obstruction; the soft cable
  (law.spring 600 N/m in cheap()) then sets the force rise: 600 x 0.02 = 12 N/s.
  Detection time = threshold / 12 N/s + sensor latency. Budget 15 ms.
  F6 Lift: squeeze per side >= m g / (2 mu); <= 6 N. With unknown mu the
  controller must squeeze near the cap; force error must stay below the margin.
"""
from __future__ import annotations
from .candidates import CANDIDATES, cost

RATE = 45.0  # $/h (PROTOCOL.md)
ALLOW = {  # minutes of assembly per finger (ALLOWANCE), board/connector share $
    "bridge_amp": (15, 1.0), "bridge_hx711_bound": (15, 1.0), "bridge_nau7802": (15, 1.0),
    "hall_tmag_fast": (10, 1.0), "hall_tmag_avg": (10, 1.0), "hall_mlx_soft": (10, 1.0),
    "hall_mlx_x2_stop": (12, 1.0), "hall_tmag_x4": (12, 1.5), "optical_flexure": (10, 1.0),
    "fsr400": (5, 0.5), "magnetic_skin": (20, 1.5), "sensorless_gm28": (0, 0.0),
    "hall_x2_no_hysteresis": (12, 1.0), "hall_x2_stiff": (12, 1.0), "hall_x2_stiff_lowhyst": (12, 1.0), "bridge_cal": (15, 1.0),
}
STATION_MIN = 3.0  # minutes of shared calibration station per sensored finger (ALLOWANCE)


def installed(name):
    minutes, board = ALLOW[name]
    station = 0. if name == "sensorless_gm28" else STATION_MIN
    labour = (minutes + station) * RATE / 60
    return dict(name=name, parts_usd=cost(name), board_usd=board, labour_usd=round(labour, 2),
                installed_usd=round(cost(name) + board + labour, 2))


def obstruction_ms(threshold_N, latency_ms, rate_N_s=600 * 0.02):
    """F8: time from contact to detection (calc)."""
    return 1000 * threshold_N / rate_N_s + latency_ms


def lift_margin(m=0.36, mu=0.5, cap=6.0, g=9.80665):
    """F6: squeeze needed per side and margin below the cap (calc)."""
    need = m * g / (2 * mu)
    return need, cap - need


if __name__ == "__main__":
    from .. import common as c
    rows = [installed(n) for n in CANDIDATES]
    c.save_csv(c.OUT / "sensing" / "installed_cost.csv", rows)
    for r in rows:
        print(r)
    # F8 detection: contact sensor threshold 5 sigma of 0.2 gf (bridge, 1 ms mean)
    print("F8 bridge  %.1f ms" % obstruction_ms(5 * .002, 0.25))
    print("F8 hall    %.1f ms" % obstruction_ms(5 * .005, 1.3))
    # sensorless in motion: threshold 3 x 0.1-0.2 N (sensorless.py RMS 8-20 gf)
    print("F8 sensorless gm28 %.1f-%.1f ms" % (obstruction_ms(.3, 1), obstruction_ms(.6, 1)))
    print("F8 geared dry 2.8 N alone exceeds the 1 N peak budget")
    for mu in (.3, .5, 1.):
        print("F6 mu %.1f need %.2f N margin %.2f N" % ((mu,) + lift_margin(mu=mu)))
