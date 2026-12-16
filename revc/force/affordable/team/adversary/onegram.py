"""Why One gram fails on transfer devices: continuous metrics, ref vs cheap.

Run: python3 -B -m revc.force.affordable.team.adversary.onegram [n]
"""
import json, sys
from collections import Counter
from .. import common as c
from .attack import OUT


def main(n=48):
    rows = []
    for k, d in enumerate(c.devices("transfer", n)):
        r = c.family(c.reference(d), 3)
        a = c.family(c.cheap(d), 3)
        rows.append(dict(device="T%02d" % k, material=d.material, ref=r["success"], cheap=a["success"],
                         ref_rel=round(r["relative_gf"], 3), cheap_rel=round(a["relative_gf"], 3),
                         ref_abs=round(r["absolute_N"], 4), cheap_abs=round(a["absolute_N"], 4),
                         ref_rip=round(r["ripple_gf"], 3), cheap_rip=round(a["ripple_gf"], 3),
                         cheap_valid=a["valid"], ref_valid=r["valid"]))
    c.save_csv(OUT / "onegram_transfer.csv", rows)
    lost = [x for x in rows if x["ref"] and not x["cheap"]]
    why = Counter()
    for x in lost:
        why["relative>0.25gf" if x["cheap_rel"] > .25 else "other"] += 1
        why["ripple>2gf"] += x["cheap_rip"] > 2.
        why["abs>0.1N"] += x["cheap_abs"] > .1
        why["invalid"] += not x["cheap_valid"]
    mats = Counter(x["material"] for x in lost)
    s = dict(exp="onegram_transfer", n=n, lost=len(lost), why=dict(why), materials=dict(mats),
             median_lost_rel_gf=sorted(x["cheap_rel"] for x in lost)[len(lost) // 2] if lost else None)
    print(json.dumps(s))
    with open(OUT / "summary.jsonl", "a") as f:
        f.write(json.dumps(s) + "\n")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 48)
