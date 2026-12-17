"""Price the tier-100 candidates with econ's cost model (calculation only).

econ/cost.py is imported read-only. New prices live in this directory's
prices_extra.csv (source URL and date per row). They are merged into econ's
price table IN MEMORY for the duration of a call (unittest.mock.patch on
cost.prices); no econ file is changed.

Usage: python3 -B -m revc.force.affordable.team.tier100.price
Writes revc/out/affordable/team/tier100/prices.csv and frontier.csv.
"""
from __future__ import annotations
import csv, math
from dataclasses import replace
from pathlib import Path
from unittest import mock
from ..econ import cost as C

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[4] / "revc/out/affordable/team/tier100"


def table():
    t = dict(C.prices())
    with (HERE / "prices_extra.csv").open() as f:
        for r in csv.DictReader(f):
            assert r["key"] not in t, r["key"]
            assert r["url"] and r["observed"], r["key"]
            r = dict(r, breaks=sorted((int(q), float(p)) for q, p in
                                      (b.split(":") for b in r["breaks"].split())),
                     pack=int(r["pack"]))
            t[r["key"]] = r
    return t


BOARD_DC = {"drv8833": 4, "stm32g431": 1, "board_fab": 1, "board_passives": 8, "mspm0": 1,
            "ads131m08": 1}                                  # econ micro_lean_enc board rows
BOARD_BLDC = {"tmc6300": 8, "ads131m08": 1, "stm32g431": 2, "board_fab": 1,
              "board_passives": 8, "mspm0": 1}               # econ gimbal_lean board rows
LINK = {"series_spring": 1, "flexure_pivot": 1, "print_part": 1, "pad": 1, "fasteners": 1,
        "harness_combined": 1}
ENC = {"mt6701": 1, "magnet_diam": 1, "sensor_pcb": 1}

# name -> (hinge parts, board parts, assembly min, calib min (basic station), sim design, note)
ARCHS = {
    "micro_lean_enc": (dict(fit0483=1, **ENC, load_3132=1, **LINK), BOARD_DC, 60, 10,
                       "F1_fit0483_priced / F2 (d13.5)", "econ row, unchanged"),
    "micro_lean": (dict(fit0483=1, load_3132=1, **LINK), BOARD_DC, 55, 10,
                   "F3_fit0483_stock_priced", "econ row, unchanged"),
    "micro_lean_enc_cc": (dict(fit0483=1, **ENC, load_commodity_1kg=1, **LINK), BOARD_DC, 60, 10,
                          "F4 / F5 (commodity cell)", "micro_lean_enc with the Adafruit 4540 1 kg cell"),
    "gm22_lean": (dict(gm2204_260kv=1, as5600=1, magnet_diam=1, sensor_pcb=1, capstan_printed=1,
                       tendon=1, load_3132=1, **LINK), BOARD_BLDC, 70, 10,
                  "G22_2204_priced", "econ gimbal_lean with a 2204 260KV and AS5600; drum direct"),
    "n20_lean": (dict(n20_hall=1, load_3132=1, **LINK), BOARD_DC, 55, 10,
                 "H150_stock_priced", "econ row; motor model is the Pololu 150:1 proxy"),
    "n20_lean_enc": (dict(n20_hall=1, **ENC, load_3132=1, **LINK), BOARD_DC, 60, 10,
                     "H150_enc_priced", "n20_lean + motor-shaft MT6701 (magnet fit unverified)"),
    "n20_lean_enc_cc": (dict(n20_hall=1, **ENC, load_commodity_1kg=1, **LINK), BOARD_DC, 60, 10,
                        "H150_enc_priced_commodity_cell", "n20_lean_enc with the Adafruit 4540 1 kg cell"),
    "n20_lean_enc_cc_pin": (dict(n20_hall=1, **ENC, load_commodity_1kg=1,
                                 **{k: v for k, v in LINK.items() if k != "flexure_pivot"}),
                            BOARD_DC, 60, 10, "not simulated (F6 tests the pin on the FIT0483)",
                            "n20_lean_enc_cc without the steel flexure pivot"),
}
ARCHS["micro_lean_enc_cc_pin"] = (
    {k: v for k, v in ARCHS["micro_lean_enc_cc"][0].items() if k != "flexure_pivot"}, BOARD_DC, 60, 10,
    "F6_fit0483_priced_plain_pivot (Phidgets cell)", "micro_lean_enc_cc without the steel flexure pivot")

DW = dict(station="dead_weight", calib_min=6.2)      # econ's calib dead-weight station


def price(name, rates=C.FULL, minutes=None, swap=None):
    """Cost dict. minutes overrides assembly minutes; swap = {old_key: new_key}."""
    hinge, board, mins, cal, _, _ = ARCHS[name]
    hinge = {(swap or {}).get(k, k): q for k, q in hinge.items()}
    a = dict(arch=name, label=name, channels_per_board="8", assembly_min=str(mins if minutes is None
                                                                              else minutes),
             calib_min=str(cal), station="basic", replace_rate="0.5", replace_min="15",
             replace_key=next(iter(hinge)))
    bom = [dict(arch=name, key=k, qty=str(q), scope="hinge") for k, q in hinge.items()]
    bom += [dict(arch=name, key=k, qty=str(q), scope="board") for k, q in board.items()]
    bom += [dict(arch=name, key=k, qty="1", scope="robot")
            for k in ("board_nre", "psu", "cutoff", "host")]
    t = table()
    with mock.patch.object(C, "prices", lambda: t):
        return C._cost(a, bom, rates)


def minutes_for(name, ceiling, rates):
    """Largest assembly minutes (calibration minutes as in rates) with total <= ceiling."""
    t0 = price(name, rates, minutes=0)["total"]
    starts = math.ceil(rates.batch / rates.yield_fraction - 1e-9)
    slope = starts / rates.batch * rates.hour / 60.0 * rates.labor
    return (ceiling - t0) / slope


SCEN = {
    "full_basic": C.FULL,
    "full_deadweight": replace(C.FULL, **DW),
    "deadweight_robot48": replace(C.FULL, robot=48, **DW),
    "deadweight_robot48_batch48": replace(C.FULL, robot=48, batch=48, **DW),
    "production": replace(C.FULL, batch=48, robot=48, station_units=800, labor=0.5,
                          yield_fraction=0.95, **DW),
}


def main():
    rows = []
    for n in ARCHS:
        for s, r in SCEN.items():
            d = price(n, r)
            rows.append(dict(arch=n, scenario=s, total=round(d["total"], 2),
                             parts=round(d["parts_local"], 2), labor=round(d["labor_local"], 2),
                             board=round(d["board_share"], 2), robot=round(d["robot_share"], 2),
                             infra=round(d["infra_labor"], 2), station=round(d["station"], 2),
                             minutes=d["minutes"],
                             assembly_min_for_100=round(minutes_for(n, 100., r), 1),
                             sim=ARCHS[n][4], note=ARCHS[n][5]))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "prices.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['arch']:18s} {r['scenario']:28s} ${r['total']:7.2f}  parts {r['parts']:6.2f} "
              f"labor {r['labor']:6.2f} board {r['board']:5.2f} robot {r['robot']:5.2f} "
              f"infra {r['infra']:4.2f} station {r['station']:5.2f}  asm-min for $100: "
              f"{r['assembly_min_for_100']}")
    return rows


if __name__ == "__main__":
    main()
