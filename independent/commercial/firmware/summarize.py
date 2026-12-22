#!/usr/bin/env python3
"""Print the tables in docs/independent-commercial/FIRMWARE.md from firmware/results/.

SPDX: Apache-2.0
"""
import json
import pathlib

RESULTS = pathlib.Path(__file__).resolve().parent / "results"
IMAGES = ["torque", "reflex", "recorder", "supervisor", "deadtime", "sync", "all"]


def load(name):
    return [json.loads(line) for line in (RESULTS / f"{name}.jsonl").read_text().splitlines()]


def steps(rows, image, board, pwm=30000, features=None):
    return {r["mode_name"]: r["isr_cycles"] for r in rows
            if (r["image"], r["board"], r["pwm_arg"]) == (image, f"moteus-{board}", pwm)
            and (features is None or r["features"] == features)}


def cost(rows, image, board, pwm=30000, base="off", base_features=""):
    """(largest rise in any mode's worst step, in any mode's median, the worst step)"""
    before = steps(rows, base, board, pwm, base_features)
    after = steps(rows, image, board, pwm)
    return (max(after[m]["max"] - before[m]["max"] for m in before),
            max(after[m]["p50"] - before[m]["p50"] for m in before),
            max(r["max"] for r in after.values()))


def main():
    timing, margin = load("timing"), load("margin")
    size = json.loads((RESULTS / "size.json").read_text())
    ram = {r["image"]: r for r in load("function") if r["kind"] == "ram"}
    off = size["variants"]["off"]
    print("image  +worst c1/n1/x1  +median c1  worst step  share30  +CCM  +pool  stack-lowest  +flash  lines")
    for image in IMAGES:
        c = {b: cost(timing, image, b) for b in ("c1", "n1", "x1")}
        worst = max(v[2] for v in c.values())
        v = size["variants"][image]
        lines = size["lines"]["per_feature"].get(image.upper())
        print(image, "/".join(str(int(c[b][0])) for b in c), int(c["c1"][1]), int(worst),
              f"{worst / 5666:.0%}", v["ccm"] - off["ccm"],
              ram[image]["pool_used"] - ram["off"]["pool_used"], ram[image]["lowest_stack"],
              v["flash"] - off["flash"], sum(lines.values()) if lines else
              sum(sum(x.values()) for x in size["lines"]["per_feature"].values())
              + size["lines"]["shared_hooks"])
    for b in ("c1", "n1", "x1"):
        print("reading the analog pin alone,", b, max(
            steps(timing, "off", b, features="analog")[m]["max"] - r["max"]
            for m, r in steps(timing, "off", b, features="").items()))
    for board, pwm in (("n1", 0), ("x1", 0), ("c1", 60000)):
        rows = [r for r in timing if r["board"] == f"moteus-{board}" and r["pwm_arg"] == pwm]
        for image in ("off", "all"):
            mine = [r for r in rows if r["image"] == image]
            print(board, pwm, image, "worst", max(r["isr_cycles"]["max"] for r in mine), "of",
                  mine[0]["period_cycles"])
    print("\nmargin: image board pwm, unanswered at 0 extra, last extra with all answered, "
          "last extra running, reply us p50/max at 0 extra")
    for key in dict.fromkeys((r["image"], r["board"], r["pwm_arg"]) for r in margin):
        rows = [r for r in margin if (r["image"], r["board"], r["pwm_arg"]) == key]
        answered = 0
        for r in rows:
            if r["unanswered"] or r["failed"]:
                break
            answered = r["extra_cycles"]
        good = [r["extra_cycles"] for r in rows if not r["failed"]]
        reply = rows[0]["reply_cycles"]
        print(*key, rows[0]["unanswered"], answered, max(good, default=None),
              f"{reply['p50'] / 170:.0f}/{reply['max'] / 170:.0f}",
              f"background {rows[0]['background_fraction']:.0%}", "fault", rows[-1]["fault"])

    print("\n500 queries at random moments: image board pwm lease+clock, late, reply us p50/max")
    for r in load("more"):
        if r["kind"] == "queries":
            print(r["image"], r["board"], r["pwm_arg"], r["lease_and_clock"], r["late"],
                  f"{r['reply_us']['p50']:.0f}/{r['reply_us']['max']:.0f}")
    print("\nRevision E: options, flags, control, + readings (rails checked), + switch edges, of 8,500; control of 2,833")
    for r in json.loads((RESULTS / "reve.json").read_text())["rows"]:
        control = r["control_max"]
        whole = control + r["checked_max"]
        edges = whole + r["edge_max"] if r["edge_max"] else None
        print(r["path"], r["options"], r["optimisation"], control, whole, edges, f"{whole / 8500:.0%}",
              edges and f"{edges / 8500:.0%}", f"{control / 2833:.0%}")


if __name__ == "__main__":
    main()
