"""Installed cost per accepted powered hinge, on the PROTOCOL.md boundary.

Run from the repository root:

    python3 -B -m revc.force.affordable.team.econ.cost

Boundary (PROTOCOL.md "A price is the cost of a working installation"):
one accepted hinge in a batch of eight, commercial time at $45/h, shared
calibration station and a fraction of operational infrastructure.

Two boundaries are reported for every design, including the $805.02 reference:

* ``original``: the boundary COST.md used. Yield 1, no station capital,
  no host computer share, no maintenance.
* ``full``: yield < 1 (failed starts lose parts and labor), station capital
  amortized over ``station_units`` hinges, host computer share, calibration
  operator time. Maintenance is reported separately per year.

Prices come from prices.csv (each row has a kind, a URL and an observation
date). The reference is re-derived from revc/force/shop.csv with the same
arithmetic as revc/force/shop.py and checked against shop.bill('lift').
"""
from dataclasses import dataclass, replace, asdict
import argparse
import csv
import json
import math
from functools import lru_cache
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = ROOT / "revc/out/affordable/team/econ"
SHOP = ROOT / "revc/force/shop.csv"
TIERS = (25, 50, 75, 100, 150, 250, 500)
REFERENCE_TOTAL = 805.02          # COST.md headline
REFERENCE_DRIVE = 194.25473       # revc/evidence/economics-boards.csv region,24,1,P-m4 per_good_USD
REFERENCE_POSITION = 45.0         # revc/reference/install-budgets.csv position
REFERENCE_KITS = ("hinge", "press", "side", "mixed")   # shop.py SETS['lift']

# Calibration stations. Capital in USD, preparation hours at the labor rate.
# 'original' is the combined example in revc/force/evidence/shop_tools.csv.
# 'basic' uses the smaller F1 set from the same file plus a fixture allowance.
# 'dynamic' adds an allowance (not a quote) for a reference force transducer.
STATIONS = {
    "none": dict(capital=0.0, prep_h=0.0, source="no station"),
    "basic": dict(capital=995.0 + 300.0, prep_h=6.0,
                  source="F1 small set $995 (shop_tools.csv) + $300 fixture allowance"),
    "original": dict(capital=2430.0 + 500.0, prep_h=12.0,
                     source="shop_tools.csv combined: $2,430 weights + $500 fixture + 12 h"),
    # Calib (bulletin 16:42): with a bridge in the loop only sensor gain (<1%)
    # needs a reference; zero is a runtime tare. An M1 set is far better than 1%.
    "gain": dict(capital=820.0 + 150.0, prep_h=3.0,
                 source="Rice Lake M1 500 g-1 g set $820 (list, 2026-12-16) + $150 jig allowance + 3 h"),
    # Calib (bulletin 16:57, calib/cost.py): one Kern 200 g M1 weight (RS UK 0920619,
    # GBP47.29 at an assumed 1.27 USD/GBP = $60.06) + $25 printed gravity fixture + 4 h;
    # about 6.2 min per unit including 10% re-runs. Gravity fixture friction not simulated.
    "dead_weight": dict(capital=60.06 + 25.0, prep_h=4.0,
                        source="calib dead-weight station: Kern 200 g M1 $60.06 + $25 fixture + 4 h"),
    "dynamic": dict(capital=2430.0 + 500.0 + 3000.0, prep_h=16.0,
                    source="original + $3,000 reference transducer allowance (unquoted)"),
}


@dataclass(frozen=True)
class Rates:
    batch: int = 8              # hinges built per batch (price breaks, whole packs)
    hour: float = 45.0          # commercial labor USD/h
    labor: float = 1.0          # multiplier on all minutes
    yield_fraction: float = 1.0 # accepted / started
    robot: int = 24             # hinges sharing boards and robot infrastructure
    station_units: int = 80     # hinges over which station capital is spread
    station: str | None = None  # override the design's station
    host: bool = False          # include host computer share
    board_min: float = 20.0     # bring-up minutes per shared board
    robot_min: float = 60.0     # integration minutes per robot (supply, cutoff, host)
    allowance: float = 1.0      # multiplier on 'allowance' kind prices
    listed: float = 1.0         # multiplier on source/integrator prices
    calib_min: float | None = None  # override calibration operator minutes per hinge


ORIGINAL = Rates()
FULL = Rates(yield_fraction=0.9, host=True)


@lru_cache(maxsize=None)
def read(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=None)
def prices():
    out = {}
    for r in read("prices.csv"):
        assert r["key"] not in out, r["key"]
        assert r["kind"] in ("source-price", "integrator-price", "allowance"), r
        assert r["kind"] == "allowance" or r["url"], r["key"]
        assert r["observed"], r["key"]
        breaks = sorted((int(q), float(p)) for q, p in
                        (b.split(":") for b in r["breaks"].split()))
        assert breaks[0][0] == 1 and all(p > 0 for _, p in breaks)
        out[r["key"]] = dict(r, breaks=breaks, pack=int(r["pack"]))
    return out


def unit_price(item, packs, rates):
    """Price per pack at the break reached by ordering ``packs`` packs."""
    p = [v for q, v in item["breaks"] if q <= max(packs, 1)][-1]
    return p * (rates.allowance if item["kind"] == "allowance" else rates.listed)


def line(item, units, rates):
    """Cash for ``units`` pieces: whole packs at the reached price break."""
    packs = math.ceil(units / item["pack"] - 1e-9)
    return packs * unit_price(item, packs, rates), packs


def design(arch, rates=FULL):
    """Cost per accepted hinge for one design. Returns a dict of components."""
    a = {r["arch"]: r for r in read("archs.csv")}[arch]
    bom = [r for r in read("bom.csv") if r["arch"] == arch]
    return _cost(a, bom, rates)


def quote(hinge, board=None, robot=("board_nre", "psu", "cutoff", "host"),
          minutes=60.0, calib=10.0, channels=8, station="basic", rates=FULL,
          replace_key=None, replace_rate=0.0, name="quote"):
    """Price an ad-hoc design without editing the CSVs.

    hinge, board: {price key: quantity}. Keys must exist in prices.csv.
    Example: quote({"gm2804_bare": 1, "load_3132": 1}, {"tmc6300": 8}, minutes=70)
    """
    a = dict(arch=name, label=name, channels_per_board=str(channels),
             assembly_min=str(minutes), calib_min=str(calib), station=station,
             replace_rate=str(replace_rate), replace_min="15",
             replace_key=replace_key or next(iter(hinge)))
    bom = [dict(arch=name, key=k, qty=str(q), scope="hinge") for k, q in hinge.items()]
    bom += [dict(arch=name, key=k, qty=str(q), scope="board") for k, q in (board or {}).items()]
    bom += [dict(arch=name, key=k, qty="1", scope="robot") for k in robot]
    return _cost(a, bom, rates)


def _cost(a, bom, rates):
    arch = a["arch"]
    table = prices()
    assert bom, arch
    starts = math.ceil(rates.batch / rates.yield_fraction - 1e-9)
    ch = int(a["channels_per_board"])
    boards = math.ceil(rates.robot / ch)
    local = shared_board = shared_robot = 0.0
    lines = []
    for r in bom:
        item, q = table[r["key"]], float(r["qty"])
        if r["scope"] == "hinge":
            cash, packs = line(item, q * starts, rates)
            per = cash / rates.batch           # charged to accepted hinges
            local += per
        elif r["scope"] == "board":
            cash, packs = line(item, q * boards, rates)
            per = cash / rates.robot
            shared_board += per
        else:
            if r["key"] == "host" and not rates.host:
                continue
            cash, packs = line(item, q, rates)
            per = cash / rates.robot
            shared_robot += per
        lines.append(dict(key=r["key"], scope=r["scope"], packs=packs, cash=cash,
                          per_hinge=per, kind=item["kind"]))
    minutes_build = float(a["assembly_min"]) * rates.labor
    minutes_cal = (float(a["calib_min"]) if rates.calib_min is None
                   else rates.calib_min) * rates.labor
    labor = (minutes_build + minutes_cal) * starts / rates.batch * rates.hour / 60.0
    infra_labor = (rates.board_min * boards + rates.robot_min) * rates.labor \
        / rates.robot * rates.hour / 60.0
    st = STATIONS[rates.station or a["station"]]
    # The original boundary (COST.md) excluded station capital.
    station = 0.0 if rates == ORIGINAL else \
        (st["capital"] + st["prep_h"] * rates.hour) / rates.station_units
    total = local + labor + shared_board + shared_robot + infra_labor + station
    item = table[a["replace_key"]]
    maint = float(a["replace_rate"]) * (unit_price(item, 1, rates)
                                        + float(a["replace_min"]) * rates.hour / 60.0)
    return dict(arch=arch, label=a["label"], starts=starts, boards=boards,
                parts_local=local, labor_local=labor, board_share=shared_board,
                robot_share=shared_robot, infra_labor=infra_labor, station=station,
                total=total, minutes=(minutes_build + minutes_cal),
                maintenance_per_year=maint, lines=lines)


# ---------------------------------------------------------------- reference

def shop_rows():
    with SHOP.open() as f:
        return [r for r in csv.DictReader(f) if r["kit"] in REFERENCE_KITS]


def reference(rates=ORIGINAL, yen=150.0):
    """Re-derive the $805.02 lifting hinge from shop.csv, then extend it.

    Same arithmetic as revc/force/shop.py price(): whole packs for the
    batch, labor = minutes x starts x rate, divided by the batch.
    """
    starts = math.ceil(rates.batch / rates.yield_fraction - 1e-9)
    parts = minutes = 0.0
    lines = []
    for x in shop_rows():
        value = float(x["pack_amount"]) / (yen if x["source"] == "yen" else 1.0)
        value *= rates.allowance if x["source"] in ("budget", "proxy") else rates.listed
        packs = float(x["use"]) * starts / float(x["lot"])
        cash = math.ceil(packs - 1e-9) * value
        parts += cash
        minutes += float(x["minutes"]) * starts * rates.labor
        lines.append(dict(key=x["code"], scope="hinge", packs=math.ceil(packs - 1e-9),
                          cash=cash, per_hinge=cash / rates.batch,
                          kind="allowance" if x["source"] in ("budget", "proxy", "work")
                          else "integrator-price"))
    parts /= rates.batch
    labor = minutes * rates.hour / 60.0 / rates.batch
    drive = REFERENCE_DRIVE + REFERENCE_POSITION
    host = 80.0 * rates.allowance / rates.robot if rates.host else 0.0
    st = STATIONS[rates.station or "original"]
    station = 0.0 if rates == ORIGINAL else \
        (st["capital"] + st["prep_h"] * rates.hour) / rates.station_units
    total = parts + labor + drive + host + station
    # GL30 replacement allowance, same rule as the candidates (5%/year, 20 min)
    maint = 0.05 * (50.99 + 20 * rates.hour / 60.0)
    return dict(arch="reference", label="Reference lifting hinge (COST.md)", starts=starts,
                parts_local=parts, labor_local=labor, board_share=drive, robot_share=host,
                infra_labor=0.0, station=station, total=total,
                minutes=minutes / starts, maintenance_per_year=maint, lines=lines)


# ---------------------------------------------------------------- DIY cash

DIY_SHIPPING = 10.0   # allowance per distinct vendor order
DIY_STATION = 60.06 + 25.0  # calib 16:57: Kern 200 g M1 weight (RS UK 0920619, GBP47.29 at an
                             # assumed 1.27 USD/GBP) + $25 printed gravity fixture allowance


def vendor(item):
    url = item["url"]
    if not url.startswith("http"):
        return "allowance" if item["kind"] == "allowance" else url
    return url.split("/")[2].replace("www.", "")


def diy(arch, n=2, extra_builds=1):
    """Cash a hobbyist pays for ``n`` working hinges plus one rejected build.

    Single-unit prices, whole packs and per-vendor shipping. Shared boards
    are bought for exactly the hinges built, with a 5-board PCB minimum.
    Personal time is reported in hours, not dollars.
    """
    a = {r["arch"]: r for r in read("archs.csv")}[arch]
    table = prices()
    r1 = Rates(batch=n, robot=n)
    starts = n + extra_builds
    cash = 0.0
    vendors = set()
    boards = math.ceil(n / int(a["channels_per_board"]))
    for r in read("bom.csv"):
        if r["arch"] != arch:
            continue
        item, q = table[r["key"]], float(r["qty"])
        if r["key"] == "host":
            continue  # assume an existing laptop
        units = q * (starts if r["scope"] == "hinge" else boards if r["scope"] == "board" else 1)
        if r["key"] == "board_fab":
            units = max(units, 5)   # typical prototype PCB minimum order
        packs = math.ceil(units / item["pack"] - 1e-9)
        cash += packs * item["breaks"][0][1]
        vendors.add(vendor(item))
    vendors.discard("allowance")
    ship = DIY_SHIPPING * len(vendors)
    hours = (float(a["assembly_min"]) + float(a["calib_min"])) * starts / 60.0 + 4.0
    return dict(arch=arch, n=n, starts=starts, parts=cash, shipping=ship,
                station=DIY_STATION, cash=cash + ship + DIY_STATION,
                cash_per_working=(cash + ship + DIY_STATION) / n,
                vendors=len(vendors), personal_hours=hours)


def diy_reference(n=2, extra_builds=1):
    """Reference hinge built by a hobbyist: whole packs for n+1 starts, no labor
    charge, drive and position kept at the 24-axis allocation (COST.md does the
    same in its one-unit case; a real single build would need its own drive)."""
    r = reference(Rates(batch=n + extra_builds, hour=0.0))
    parts = r["parts_local"] * (n + extra_builds)
    drive = (REFERENCE_DRIVE + REFERENCE_POSITION) * n
    cash = parts + drive + DIY_SHIPPING * 6 + DIY_STATION
    return dict(arch="reference", n=n, starts=n + extra_builds, parts=parts + drive,
                shipping=DIY_SHIPPING * 6, station=DIY_STATION, cash=cash,
                cash_per_working=cash / n, vendors=6,
                personal_hours=270 * (n + extra_builds) / 60 + 4.0)


# ---------------------------------------------------------------- reports

def archs():
    return [r["arch"] for r in read("archs.csv")]


def everything(rates):
    return [reference(rates)] + [design(a, rates) for a in archs()]


SCENARIOS = {
    "original": ORIGINAL,
    "full": FULL,
    "full_batch1": replace(FULL, batch=1),
    "full_batch48": replace(FULL, batch=48),
    "full_robot48": replace(FULL, robot=48),
    "full_robot8": replace(FULL, robot=8),
    "full_labor_half": replace(FULL, labor=0.5),
    "full_labor_double": replace(FULL, labor=2.0),
    "full_hour90": replace(FULL, hour=90.0),
    "full_yield70": replace(FULL, yield_fraction=0.7),
    "full_station8": replace(FULL, station_units=8),
    "full_station800": replace(FULL, station_units=800),
    "full_dynamic_station": replace(FULL, station="dynamic"),
    "full_allowance_double": replace(FULL, allowance=2.0),
    "full_free_labor": replace(FULL, hour=0.0),
    "full_gain_station": replace(FULL, station="gain", calib_min=5.0),
    "full_deadweight_station": replace(FULL, station="dead_weight", calib_min=6.2),
    # Calib 17:17: if per-unit sensor gain is known to ~1% (vendor), run-time tare
    # alone matches the station. Phidgets lists 3132 rated output 800 uV/V +- 800 nV/V
    # (phidgets.com prodid=223, read 2026-12-16; unverified, no per-unit certificate).
    "full_no_station": replace(FULL, station="none", calib_min=0.0),
    # A designed-for-assembly production case: larger batch and robot, long
    # station life, half the minutes, better yield. Not a forecast.
    "production": replace(FULL, batch=48, robot=48, station_units=800,
                          labor=0.5, yield_fraction=0.95),
}

# Price of adding a force sensor to an otherwise identical drive.
SENSING_PAIRS = (("n20_cur", "n20_hall"), ("n20_cur", "n20_cell"),
                 ("servo_cur", "servo_hall"), ("servo_cur", "servo_cell"))


def tier(total):
    for t in TIERS:
        if total <= t + 1e-9:
            return t
    return None


def minute_budget(arch, ceiling, rates=FULL):
    """Largest hinge build+calibration minutes keeping the full total <= ceiling.

    Total is linear in hinge minutes: total = fixed + m * starts/batch * hour/60.
    Returns a negative number when even zero minutes cannot fit.
    """
    fixed = design(arch, replace(rates, labor=0.0))["total"] + \
        design(arch, rates)["infra_labor"]
    starts = math.ceil(rates.batch / rates.yield_fraction - 1e-9)
    slope = starts / rates.batch * rates.hour / 60.0
    return (ceiling - fixed) / slope, fixed


def uncertainty(arch, n=2000, seed=20261216, base=None):
    """Monte Carlo over allowances. Not a forecast: the spreads are stated guesses.

    labor minutes x lognormal(sigma 0.4), allowance prices x lognormal(sigma 0.4),
    listed prices x uniform(0.9, 1.25), yield uniform(0.7, 0.97),
    station life log-uniform(20, 400) hinges. Rate fixed at $45/h (protocol).
    """
    rng = random.Random(f"{seed}-{arch}")
    out = []
    for _ in range(n):
        r = replace(base or FULL, labor=rng.lognormvariate(0, 0.4),
                    allowance=rng.lognormvariate(0, 0.4),
                    listed=rng.uniform(0.9, 1.25),
                    yield_fraction=rng.uniform(0.7, 0.97),
                    station_units=int(round(math.exp(rng.uniform(math.log(20), math.log(400))))))
        out.append(reference(r)["total"] if arch == "reference" else design(arch, r)["total"])
    out.sort()
    q = lambda f: out[min(n - 1, int(f * n))]
    row = dict(arch=arch, p10=round(q(0.1), 2), p50=round(q(0.5), 2), p90=round(q(0.9), 2))
    for t in TIERS:
        row[f"P_le_{t}"] = round(sum(x <= t for x in out) / n, 3)
    return row


OPTIMISTIC = replace(FULL, labor=0.5, robot=48, station_units=800)
PESSIMISTIC = replace(FULL, labor=2.0, yield_fraction=0.7)


def tier_rows():
    out = []
    for t in TIERS:
        fit = [d["arch"] for d in everything(FULL) if d["total"] <= t]
        opt = [d["arch"] for d in everything(OPTIMISTIC) if d["total"] <= t]
        pes = [d["arch"] for d in everything(PESSIMISTIC) if d["total"] <= t]
        out.append(dict(tier=t, base=" ".join(fit) or "(empty)",
                        optimistic=" ".join(opt) or "(empty)",
                        pessimistic=" ".join(pes) or "(empty)"))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, rates in SCENARIOS.items():
        for d in everything(rates):
            rows.append(dict(scenario=name, arch=d["arch"], total=round(d["total"], 2),
                             parts_local=round(d["parts_local"], 2),
                             labor_local=round(d["labor_local"], 2),
                             board_share=round(d["board_share"], 2),
                             robot_share=round(d["robot_share"], 2),
                             infra_labor=round(d["infra_labor"], 2),
                             station=round(d["station"], 2),
                             minutes=round(d["minutes"], 1),
                             maint_per_year=round(d["maintenance_per_year"], 2),
                             tier=tier(d["total"]) or ">500"))
    with (OUT / "scenarios.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    lines = []
    for d in everything(FULL):
        for x in d["lines"]:
            lines.append(dict(arch=d["arch"], **{k: (round(v, 4) if isinstance(v, float) else v)
                                                 for k, v in x.items()}))
    with (OUT / "lines_full.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lines[0]))
        w.writeheader()
        w.writerows(lines)
    diys = [diy_reference(n) for n in (2, 8)] + [diy(a, n) for a in archs() for n in (2, 8)]
    with (OUT / "diy.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(diys[0]))
        w.writeheader()
        w.writerows([{k: round(v, 2) if isinstance(v, float) else v for k, v in d.items()}
                     for d in diys])
    comp = [dict(arch=d["arch"], **{k: round(d[k], 2) for k in
                 ("parts_local", "labor_local", "board_share", "robot_share",
                  "infra_labor", "station", "total", "minutes", "maintenance_per_year")})
            for d in everything(FULL)]
    for c, d in zip(comp, everything(FULL)):
        c["priced_parts"] = round(sum(x["per_hinge"] for x in d["lines"]
                                      if x["kind"] != "allowance"), 2)
        c["allowance_parts"] = round(sum(x["per_hinge"] for x in d["lines"]
                                         if x["kind"] == "allowance"), 2)
        c["labor_all"] = round(d["labor_local"] + d["infra_labor"], 2)
        c["tier"] = tier(d["total"]) or ">500"
    with (OUT / "breakdown_full.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(comp[0]))
        w.writeheader()
        w.writerows(comp)
    budget = []
    for a in archs():
        row = dict(arch=a, minutes_now=design(a)["minutes"],
                   nonlabor=round(minute_budget(a, 25)[1], 2))
        for t in TIERS:
            row[f"max_min_{t}"] = round(minute_budget(a, t)[0], 1)
        budget.append(row)
    with (OUT / "minute_budget.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(budget[0]))
        w.writeheader()
        w.writerows(budget)
    inc = []
    for a, b in SENSING_PAIRS:
        x, y = design(a), design(b)
        inc.append(dict(base=a, with_sensor=b, delta_total=round(y["total"] - x["total"], 2),
                        delta_parts=round(y["parts_local"] + y["board_share"]
                                          - x["parts_local"] - x["board_share"], 2),
                        delta_labor=round(y["labor_local"] + y["infra_labor"]
                                          - x["labor_local"] - x["infra_labor"], 2)))
    with (OUT / "sensing_increment.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(inc[0]))
        w.writeheader()
        w.writerows(inc)
    mc = [uncertainty(a) for a in ["reference"] + archs()]
    with (OUT / "uncertainty.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(mc[0]))
        w.writeheader()
        w.writerows(mc)
    dw = SCENARIOS["full_deadweight_station"]
    mc = [uncertainty(a, base=dw) for a in archs()]
    with (OUT / "uncertainty_deadweight.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(mc[0]))
        w.writeheader()
        w.writerows(mc)
    tiers = tier_rows()
    with (OUT / "tiers.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tiers[0]))
        w.writeheader()
        w.writerows(tiers)
    # Console summary
    names = list(SCENARIOS)
    table = {}
    for r in rows:
        table.setdefault(r["arch"], {})[r["scenario"]] = r["total"]
    head = ["arch"] + names
    print(",".join(head))
    for a, v in table.items():
        print(",".join([a] + [f"{v[n]:.2f}" for n in names]))
    if args.json:
        print(json.dumps(rows[:5], indent=1))


if __name__ == "__main__":
    main()
