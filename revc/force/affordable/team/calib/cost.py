"""Calibration station cost per actuator (calculation; prices cited in CALIB.md).

All inputs are explicit. Labour at $45/h (PROTOCOL.md). Handling time is an
ALLOWANCE (no measurement). Run: python3 -B -m revc.force.affordable.team.calib.cost
"""
from __future__ import annotations
from .. import common as c

RATE = 45.0  # $/h, PROTOCOL.md

STATIONS = {
    # balance-referenced bench station (simulated procedure: 1 level x 1 s + 0.1 s idle tare)
    "balance": dict(
        capital={"OHAUS Scout SKX622 620 g x 0.01 g (Fisher S14532 list)": 1020.00,
                 "F1 mass set, small range (COST.md shop_tools)": 995.00,
                 "fixture, stop, clamp, harness allowance (COST.md)": 500.00},
        setup_h=12.0,            # COST.md preparation allowance
        yearly={"balance service/verification allowance": 150.0},
        powered_s=1.1 + 0.1 + 2.0,  # sim powered time + 2 s balance stabilisation allowance
        handling_s=120.0,        # mount, connect, scan, unmount: allowance
        retry=0.05),             # failed/rejected calibrations re-run: allowance
    # DIY: one M1 200 g weight in a printed gravity fixture, batch of 8
    "dead_weight": dict(
        capital={"Kern 200 g M1 weight (RS UK 0920619, GBP47.29 ex VAT at 1.27 USD/GBP)": 60.06,
                 "printed gravity fixture and stop allowance": 25.00},
        setup_h=4.0, yearly={}, powered_s=1.2 + 5.0, handling_s=300.0, retry=0.10),
}


def per_unit(st, units, years=1.0):
    cap = sum(st["capital"].values()) + st["setup_h"] * RATE + years * sum(st["yearly"].values())
    per_s = (st["powered_s"] + st["handling_s"]) * (1 + st["retry"])
    labour = per_s / 3600 * RATE
    return dict(capital_total=cap, capital_per_unit=cap / units, labour_per_unit=labour,
                total_per_unit=cap / units + labour, seconds_per_unit=per_s,
                units_per_hour=3600 / per_s, station_hours=units * per_s / 3600)


def main():
    rows = []
    for name, st in STATIONS.items():
        for units in (8, 80, 1000, 10000):
            r = dict(station=name, units=units, **{k: round(v, 3) for k, v in per_unit(st, units).items()})
            rows.append(r)
            print(r)
    c.save_csv(c.OUT / "calib" / "station_cost.csv", rows)


if __name__ == "__main__":
    main()
