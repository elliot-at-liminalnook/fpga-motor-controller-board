"""Print markdown tables from the motors output CSVs (no simulation).

python3 -B -m revc.force.affordable.team.motors.tables
"""
import csv
from . import drives as D

OUT = D.OUT


def read(name):
    p = OUT / name
    if not p.exists():
        return []
    with open(p) as f:
        return list(csv.DictReader(f))


def one_gram():
    print("| Sweep | value | dither N | One gram pass /6 | median step error gf | median ripple gf |")
    print("|---|---:|---:|---:|---:|---:|")
    for s in ("fric", "dry", "per_load", "sliding", "stribeck", "gap", "cog", "ripple",
              "inertia", "resolution"):
        for r in read(f"one_gram_{s}.csv"):
            print(f"| {s} | {r['value']} | {r['dither_N']} | {r['passes']} | {r['rel_gf_med']} | {r['ripple_gf_med']} |")


def candidates(n=24):
    rows = read(f"candidates_development{n}.csv")
    if not rows:
        return
    print("| Configuration | retention | min family | Touch | Fragile | One gram | Hold | Squeeze | Track |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    r0 = rows[0]
    print(f"| reference successes | | | {r0['ref1']} | {r0['ref2']} | {r0['ref3']} | {r0['ref4']} | {r0['ref5']} | {r0['ref10']} |")
    for r in rows:
        print(f"| {r['config']} | {r['retention']} | {r['min_family']} | {r['f1']} | {r['f2']} | {r['f3']} | {r['f4']} | {r['f5']} | {r['f10']} |")


def both(n=24):
    """Inherited presliding vs rigid stick, side by side (retention, One gram)."""
    inh = {r["config"]: r for r in read(f"candidates_development{n}.csv") + read(f"candidates_development{n}_bigdither.csv")}
    rig = {r["config"]: r for r in read(f"candidates_development{n}_pre0.csv")}
    print("| Configuration | inherited retention | inherited One gram | rigid retention | rigid One gram | rigid min family | rigid Fragile / Hold / Squeeze / Track |")
    print("|---|---:|---:|---:|---:|---:|---|")
    for name in list(rig) + [k for k in inh if k not in rig]:
        a, b = inh.get(name, {}), rig.get(name, {})
        print(f"| {name} | {a.get('retention', '—')} | {a.get('f3', '—')} | {b.get('retention', '—')} | {b.get('f3', '—')} | "
              f"{b.get('min_family', '—')} | {b.get('f2', '—')} / {b.get('f4', '—')} / {b.get('f5', '—')} / {b.get('f10', '—')} |")


def screen():
    print("| Drive | USD (cited/assumed) | reflected kg | friction at 4.5 N, N | band/load | backlash um | um/count | peak N | copper W at 4.5 N fwd |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in D.summary():
        print(f"| {r['drive']} | {r['usd']} | {r['reflected_kg']} | {r['friction_at_4p5N']} | {r['band_over_load_4p5']} | {r['backlash_um']} | {r['count_um']} | {r['peak_N']} | {r['copper_W_4p5_fwd']} |")


def sweeps():
    for s in ("inertia", "cog", "hot", "dry"):
        rows = read(f"sweep_{s}_development8.csv")
        if not rows:
            continue
        print(f"\n{s}: value cal dither retention f1 f2 f3 f4 f5 f10 (ref {rows[0]['ref1']} {rows[0]['ref2']} {rows[0]['ref3']} {rows[0]['ref4']} {rows[0]['ref5']} {rows[0]['ref10']})")
        for r in rows:
            print(f"| {r['value']} | {r['calibrated']} | {r['dither']} | {r['retention']} | {r['f1']} | {r['f2']} | {r['f3']} | {r['f4']} | {r['f5']} | {r['f10']} |")


if __name__ == "__main__":
    screen(); print(); one_gram(); print(); candidates(); sweeps()
