"""Loop-rate screen on the FROZEN bench (simulation).

Question: how slow can the outer (force) loop run before mode 4 loses tasks?
The frozen bench runs the current loop every 50 us (20 kHz) and the force law
every `outer` ticks (default 5 -> 4 kHz). The force sensor CIC output stays at
4 kHz (force_period=5) unless `--sensor` ties it to the outer rate.

Usage: python3 -B -m revc.force.affordable.team.embedded.rates [--n 8] [--sensor]
Development population only.
"""
from __future__ import annotations
import argparse, json, time
from ..common import devices, cheap, scorecard, retention, reference, save_csv, OUT

DIR = OUT / "embedded"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--n", type=int, default=8)
    a.add_argument("--motor", default="gm28")
    a.add_argument("--sensor", action="store_true", help="also slow the force sensor")
    a.add_argument("--outers", default="5,10,20,40,80")
    s = a.parse_args()
    cases = devices("development", s.n)
    ref, _ = scorecard(reference, cases)
    rows, summary = [], {}
    for k in [int(v) for v in s.outers.split(",")]:
        def make(c, k=k):
            q = cheap(c, s.motor)
            rig = dict(force_period=k) if s.sensor else {}
            return q.modify(law=dict(outer=k), rig=rig)
        t = time.time()
        alt, r = scorecard(make, cases)
        fam, mean = retention(ref, alt)
        summary[k] = dict(outer_hz=20000 / k, mean_retention=mean,
                          successes={f: v["alt_successes"] for f, v in fam.items()},
                          ref_successes={f: v["ref_successes"] for f, v in fam.items()},
                          seconds=round(time.time() - t, 1))
        print(k, json.dumps(summary[k]), flush=True)
        for x in r:
            rows.append(dict(outer=k, **x))
    tag = f"rates_{s.motor}_{'sensor' if s.sensor else 'law'}_n{s.n}"
    DIR.mkdir(parents=True, exist_ok=True)
    save_csv(DIR / f"{tag}.csv", rows)
    (DIR / f"{tag}.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
