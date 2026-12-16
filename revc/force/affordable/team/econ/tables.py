"""Write the markdown tables used in ECON.md from the cost model.

    python3 -B -m revc.force.affordable.team.econ.tables

Output: revc/out/affordable/team/econ/tables.md. Paste, never retype numbers.
"""
from dataclasses import replace

from . import cost

ORDER = ["reference", "cheap_bench", "bench_cell", "gimbal_cell", "gimbal_lean",
         "n20_capstan_cell", "n20_capstan_hall2", "hpcb_lean", "micro_lean_enc", "micro_lean", "n20_lean",
         "roller_cell", "micro_cell",
         "n20_cell_enc", "n20_cell", "n20_cell_direct", "servo_cell", "n20_steel",
         "servo_hall", "n20_hall", "n20_cur", "xl330_cur", "servo_cur"]


def total(arch, rates):
    return (cost.reference(rates) if arch == "reference" else cost.design(arch, rates))["total"]


def main():
    out = []
    sc = cost.SCENARIOS
    cols = [("Original", "original"), ("Full", "full"), ("Gain station", "full_gain_station"),
            ("Batch 1", "full_batch1"), ("Batch 48", "full_batch48"),
            ("48/robot", "full_robot48"), ("8/robot", "full_robot8"),
            ("½ min", "full_labor_half"), ("2× min", "full_labor_double"),
            ("Yield 0.7", "full_yield70"), ("Station/8", "full_station8"),
            ("Station/800", "full_station800"), ("Free labor", "full_free_labor"),
            ("Production", "production")]
    out.append("### Sensitivity (USD per accepted hinge)\n")
    out.append("| Design | " + " | ".join(c for c, _ in cols) + " |")
    out.append("|---|" + "---:|" * len(cols))
    for a in ORDER:
        out.append(f"| {a} | " + " | ".join(f"{total(a, sc[k]):.0f}" for _, k in cols) + " |")
    out.append("\n### Full-boundary breakdown\n")
    out.append("| Design | Total | Tier | Hinge parts | Labor (min) | Boards | Robot | Station | Maint./yr |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for a in ORDER:
        d = cost.reference(cost.FULL) if a == "reference" else cost.design(a)
        out.append(f"| {a} | {d['total']:.2f} | {cost.tier(d['total']) or '>500'} | "
                   f"{d['parts_local']:.2f} | {d['labor_local'] + d['infra_labor']:.2f} "
                   f"({d['minutes']:.0f}) | {d['board_share']:.2f} | {d['robot_share']:.2f} | "
                   f"{d['station']:.2f} | {d['maintenance_per_year']:.2f} |")
    out.append("\n### Minute budget (max build + calibration minutes per hinge)\n")
    out.append("| Design | Now | $50 | $75 | $100 | $150 | $250 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|")
    for a in ORDER[1:]:
        m = cost.design(a)["minutes"]
        out.append(f"| {a} | {m:.0f} | " + " | ".join(
            f"{cost.minute_budget(a, t)[0]:.0f}" for t in (50, 75, 100, 150, 250)) + " |")
    out.append("\n### Uncertainty over allowances (2,000 draws)\n")
    out.append("| Design | P10 | Median | P90 | P(≤$100) | P(≤$150) | P(≤$250) |")
    out.append("|---|---:|---:|---:|---:|---:|---:|")
    for a in ORDER:
        u = cost.uncertainty(a)
        out.append(f"| {a} | {u['p10']:.0f} | {u['p50']:.0f} | {u['p90']:.0f} | "
                   f"{u['P_le_100']:.2f} | {u['P_le_150']:.2f} | {u['P_le_250']:.2f} |")
    out.append("\n### Tiers\n")
    out.append("| Tier | Base | Optimistic | Pessimistic |")
    out.append("|---:|---|---|---|")
    for r in cost.tier_rows():
        out.append(f"| ${r['tier']} | {r['base']} | {r['optimistic']} | {r['pessimistic']} |")
    out.append("\n### DIY cash\n")
    out.append("| Design | Pair cash | Per working | Eight cash | Per hinge | Hours (pair) |")
    out.append("|---|---:|---:|---:|---:|---:|")
    for a in ORDER:
        f = cost.diy_reference if a == "reference" else (lambda n, a=a: cost.diy(a, n))
        p2, p8 = f(2), f(8)
        out.append(f"| {a} | {p2['cash']:,.0f} | {p2['cash_per_working']:.0f} | "
                   f"{p8['cash']:,.0f} | {p8['cash_per_working']:.0f} | {p2['personal_hours']:.1f} |")
    out.append("\n### Floors at zero labor\n")
    for name, r in (("batch 8", replace(cost.FULL, hour=0.0)),
                    ("production", replace(sc["production"], hour=0.0))):
        best = min(ORDER[1:], key=lambda a: total(a, r))
        out.append(f"- {name}: cheapest {best} ${total(best, r):.2f}; "
                   f"gimbal_lean ${total('gimbal_lean', r):.2f}; "
                   f"n20_capstan_hall2 ${total('n20_capstan_hall2', r):.2f}")
    out.append("\n## Report blocks\n")
    out += report_blocks()
    cost.OUT.mkdir(parents=True, exist_ok=True)
    (cost.OUT / "tables.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


EVIDENCE = {
    "reference": "baseline",
    "cheap_bench": "91.5% [87.9, 94.9], One gram 56% (adversary, 48 transfer)",
    "bench_cell": "91.2% [87.7, 94.6], One gram 52% (adversary, 48 transfer)",
    "gimbal_cell": "cogging needs a map (motors)",
    "gimbal_lean": "cogging needs a map (motors)",
    "n20_capstan_cell": "with creep term 96.05% [94.0, 97.9], all floors pass (adversary, 96 transfer)",
    "n20_capstan_hall2": "89.4% [85.7, 92.9], One gram 68%, Squeeze 71% (adversary, 48 transfer)",
    "roller_cell": "HOLD.md, with the reference sensor",
    "micro_lean": "92.8% [87.0, 97.5] priced mechanics, 24 dev (econ); creep term cuts its One gram 8->4 (motors 17:35)",
    "hpcb_lean": "90.6% [84.3, 95.7] priced mechanics, 24 dev (econ)",
    "n20_lean": "proxy: Waveshare gearbox not modelled",
    "micro_lean_enc": "FIT0483 + motor enc + 8 N dither + creep: One gram 8/8 rigid, 6/6 presliding of dev refs (motors 17:35)",
    "micro_cell": "FIT0483 0/8 tracking without friction compensation (simaudit)",
    "n20_cell_enc": "150:1 efficiency fails",
    "n20_cell": "150:1 class 88.9%, One gram 52% (adversary, 48 transfer)",
    "n20_cell_direct": "150:1 fails",
    "servo_cell": "STS3215 output encoder 0.64 (motors, 24 dev)",
    "n20_steel": "150:1 fails",
    "servo_hall": "STS3215 output encoder 0.64 (motors)",
    "n20_hall": "150:1 fails",
    "n20_cur": "sensorless fails (sensing, learn)",
    "xl330_cur": "sensorless fails; XL330 0.55 even with a bridge (motors)",
    "servo_cur": "sensorless fails",
}
KEY = ["reference", "cheap_bench", "bench_cell", "gimbal_lean", "n20_capstan_cell",
       "n20_capstan_hall2", "hpcb_lean", "micro_lean_enc", "micro_lean", "n20_lean", "n20_cur", "servo_cur"]


def report_blocks():
    sc = cost.SCENARIOS
    o = ["### Candidate architectures (full boundary)\n",
         "| Design | Total | Tier | Hinge parts | Labor (min) | Boards | Robot | Station | Maint./yr | Capability evidence |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for a in sorted(ORDER, key=lambda a: -total(a, sc["full"])):
        d = cost.reference(cost.FULL) if a == "reference" else cost.design(a)
        o.append(f"| {a} | {d['total']:.2f} | {cost.tier(d['total']) or '>500'} | "
                 f"{d['parts_local']:.2f} | {d['labor_local'] + d['infra_labor']:.2f} "
                 f"({d['minutes']:.0f}) | {d['board_share']:.2f} | {d['robot_share']:.2f} | "
                 f"{d['station']:.2f} | {d['maintenance_per_year']:.2f} | {EVIDENCE[a]} |")
    cols = [("Original", "original"), ("Full", "full"), ("Gain st.", "full_gain_station"),
            ("Dead-wt st.", "full_deadweight_station"), ("No st.", "full_no_station"),
            ("Batch 1", "full_batch1"),
            ("Batch 48", "full_batch48"), ("48/robot", "full_robot48"), ("8/robot", "full_robot8"),
            ("½ min", "full_labor_half"), ("2× min", "full_labor_double"),
            ("Yield 0.7", "full_yield70"), ("Station/8", "full_station8"),
            ("Free labor", "full_free_labor"), ("Production", "production")]
    o += ["\n### Sensitivity subset\n",
          "| Design | " + " | ".join(c for c, _ in cols) + " |", "|---|" + "---:|" * len(cols)]
    for a in KEY:
        o.append(f"| {a} | " + " | ".join(f"{total(a, sc[k]):.0f}" for _, k in cols) + " |")
    o += ["\n### Uncertainty subset\n",
          "| Design | Station | P10 | Median | P90 | P(≤ $100) | P(≤ $150) | P(≤ $250) |",
          "|---|---|---:|---:|---:|---:|---:|---:|"]
    for a in KEY:
        for st, base in (("basic", None), ("dead weight", sc["full_deadweight_station"])):
            if a == "reference" and base:
                continue
            u = cost.uncertainty(a, base=base)
            o.append(f"| {a} | {st if a != 'reference' else 'original'} | {u['p10']:.0f} | "
                     f"{u['p50']:.0f} | {u['p90']:.0f} | {u['P_le_100']:.2f} | "
                     f"{u['P_le_150']:.2f} | {u['P_le_250']:.2f} |")
    o += ["\n### Minute budget subset\n", "| Design | Now | $75 | $100 | $150 | $250 |",
          "|---|---:|---:|---:|---:|---:|"]
    for a in KEY[1:]:
        m = cost.design(a)["minutes"]
        o.append(f"| {a} | {m:.0f} | " + " | ".join(
            f"{cost.minute_budget(a, t)[0]:.0f}" for t in (75, 100, 150, 250)) + " |")
    o += ["\n### DIY subset\n",
          "| Design | Cash for a pair | Per working hinge | Cash for eight | Per hinge | Hours for a pair |",
          "|---|---:|---:|---:|---:|---:|"]
    for a in KEY:
        f = cost.diy_reference if a == "reference" else (lambda n, a=a: cost.diy(a, n))
        p2, p8 = f(2), f(8)
        o.append(f"| {a} | {p2['cash']:,.0f} | {p2['cash_per_working']:.0f} | "
                 f"{p8['cash']:,.0f} | {p8['cash_per_working']:.0f} | {p2['personal_hours']:.1f} |")
    o.append("\n### Robot of 24 (hinges only)\n")
    for a in KEY:
        o.append(f"- {a}: ${24 * total(a, sc['full']):,.0f}")
    return o


if __name__ == "__main__":
    main()
