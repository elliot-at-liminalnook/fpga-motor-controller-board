#!/usr/bin/env python3
"""Read what probe.py wrote and print the answers to its three questions for the rounds from --from on.

    python3 probe_read.py <probe .json> [--from=40]
"""
import collections
import json
import sys


def main():
    d = json.load(open(sys.argv[1]))
    opt = dict(a[2:].split("=") for a in sys.argv[2:] if a.startswith("--"))
    lo = int(opt.get("from", 40))
    rows = [r for r in d["rounds"] if r["round"] >= lo]
    if not rows:
        print("no rounds from", lo); return
    ever = collections.Counter(n for r in rows for n in r["nets"])
    at_once = [len(r["nets"]) for r in rows]
    print(f"rounds {rows[0]['round']} to {rows[-1]['round']}: nets in conflict at one time {min(at_once)} to {max(at_once)} (mean {sum(at_once) / len(at_once):.1f}); "
          f"nets in conflict at SOME time {len(ever)}; in every round {sum(1 for v in ever.values() if v == len(rows))}")
    pairs = collections.Counter()
    sizes = collections.Counter()
    fresh = total = 0
    moved = stayed = 0
    seen_routes = collections.defaultdict(dict)
    period = collections.Counter()
    prev = {}
    for r in rows:
        for n, c in r["nets"].items():
            for p in c["partners"]:
                if p in r["nets"]:
                    pairs[tuple(sorted((n, p)))] += 1
            sizes["via only" if c["cells"] == 0 else "1-5" if c["cells"] <= 5 else "6-10 (one bare crossing)" if c["cells"] <= 10 else
                  "11-20" if c["cells"] <= 20 else "over 20"] += 1
            fresh += c["fresh"]; total += c["cells"]
            if n in prev:
                if prev[n] == c["key"]:
                    stayed += 1
                else:
                    moved += 1
            if c["route"] in seen_routes[n]:
                period[r["round"] - seen_routes[n][c["route"]]] += 1
            seen_routes[n][c["route"]] = r["round"]
        prev = {n: c["key"] for n, c in r["nets"].items()}
    print("conflicts by size (cells of the net's centre line inside another net's space): " + ", ".join(f"{k}: {v}" for k, v in sorted(sizes.items())))
    print(f"cells in conflict that had NO history when the conflict was found: {fresh} of {total} ({100 * fresh / max(total, 1):.0f} %)")
    print(f"a net in conflict two rounds running: the same cells {stayed} times, other cells {moved} times")
    print(f"a net came back to a route it had before: {sum(period.values())} times; rounds between: " + ", ".join(f"{k}: {v}" for k, v in sorted(period.items())[:12]))
    print(f"routes tried, per net in conflict: " + ", ".join(f"{n}: {len(v)}" for n, v in sorted(seen_routes.items(), key=lambda kv: -len(kv[1]))[:12]))
    print(f"pairs of nets in conflict with each other (pair: rounds x 2), {len(pairs)} pairs: " + ", ".join(f"{a}/{b}: {v}" for (a, b), v in pairs.most_common(12)))
    print(f"history: {rows[0]['hist_cells']} cells with any at round {rows[0]['round']}, {rows[-1]['hist_cells']} at round {rows[-1]['round']}; largest {rows[-1]['hist_max']:.0f}")


if __name__ == "__main__":
    main()
