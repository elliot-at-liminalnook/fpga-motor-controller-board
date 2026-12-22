#!/usr/bin/env python3
"""Run every measurement of the additions and keep the raw JSON lines in firmware/results/.

    python3 -B firmware/measure.py [function|timing|margin|more]...

Each run is one short single thread process under bin/light, one after another.
Deterministic: the same image and program give the same numbers, so finished runs are
kept in build/fwext/cache under the hashes of both. SPDX: Apache-2.0
"""
import hashlib
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
PROBE = BASE / "build/fwemu-target/release/ext"
MORE = PROBE.with_name("more")
IMAGES = BASE / "build/fwext"
OUT = HERE / "results"
BOARDS = ["c1", "n1", "x1"]
ALL = "torque,reflex,recorder,supervisor,deadtime,sync"
# What is switched on when the cost of each image is measured.
ON = {"off": "", "torque": "torque", "reflex": "reflex", "recorder": "recorder",
      "supervisor": "supervisor", "deadtime": "deadtime", "sync": "sync", "all": ALL}

JOBS = {
    "function": [(v, b, 30000, w, w if w in ("reflex", "recorder") else "") for v, b, w in [
        ("torque", "x1", "torque"), ("torque", "c1", "friction"), ("reflex", "c1", "reflex"),
        ("recorder", "c1", "recorder"), ("supervisor", "c1", "supervisor"),
        ("deadtime", "c1", "deadtime"), ("sync", "c1", "sync"),
        *[(v, "c1", "ram") for v in ON],
        # And again with everything compiled in.
        ("all", "x1", "torque"), ("all", "c1", "friction"), ("all", "c1", "reflex"),
        ("all", "c1", "recorder"), ("all", "c1", "supervisor"), ("all", "c1", "deadtime"),
        ("all", "c1", "sync")]] + [("all", "n1", 0, "reflex", "reflex")],
    "timing": [(v, b, 30000, "timing", f) for b in BOARDS for v, f in ON.items()]
    + [("off", b, 30000, "timing", "analog") for b in BOARDS]
    + [(v, b, p, "timing", ON[v]) for v in ("off", "all")
       for b, p in (("n1", 0), ("x1", 0), ("c1", 60000))],
    "margin": [(v, b, 30000, "margin", ON[v]) for b in BOARDS for v in ("off", "all")]
    + [(v, b, 0, "margin", ON[v]) for b in ("n1", "x1") for v in ("off", "all")]
    + [(v, "c1", 30000, "margin", ON[v]) for v in ON if v not in ("off", "all")],
    # With the program `more`: 500 queries at random moments, and the encoder check with its
    # documented limits, alone against a hard stop and with every other addition on.
    "more": [("all", b, p, "queries", ALL)
             for b, p in (("n1", 0), ("x1", 0), ("c1", 30000), ("n1", 30000), ("x1", 30000))]
    + [("all", b, p, "queries-extra", ALL) for b, p in (("n1", 0), ("x1", 0), ("c1", 30000))]
    + [(v, "c1", 30000, "queries", ON[v]) for v in ON if v != "all"]
    + [("all", "c1", 30000, w, "") for w in ("press", "raised")]
    + [("all", "c1", 30000, w, ALL.replace("supervisor,", "")) for w in ("together", "together-raised")],
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(job, probe):
    image, board, pwm, what, features = job
    key = hashlib.sha256(repr((sha(probe), sha(IMAGES / f"{image}.elf"), job)).encode()).hexdigest()
    kept = IMAGES / "cache" / f"{key}.json"
    if kept.exists():
        return json.loads(kept.read_text())
    done = subprocess.run([BASE / "bin/light", probe, IMAGES / f"{image}.elf", board, str(pwm),
                           what, features], capture_output=True, text=True,
                          env={**os.environ, "RTIMEOUT": "300"})
    rows = [{"image": image, "features": features, "pwm_arg": pwm, **json.loads(line)}
            for line in done.stdout.splitlines()]
    if done.returncode:
        rows.append({"image": image, "features": features, "pwm_arg": pwm, "kind": "error",
                     "board": board, "what": what, "stderr": done.stderr[-2000:]})
    else:
        kept.parent.mkdir(exist_ok=True)
        kept.write_text(json.dumps(rows))
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    errors = 0
    # ONLY=off,torque fills the cache without writing results.
    only = os.environ["ONLY"].split(",") if "ONLY" in os.environ else None
    for name in sys.argv[1:] or JOBS:
        rows = [row for job in JOBS[name] if only is None or job[0] in only for row in run(job, MORE if name == "more" else PROBE)]
        errors += sum(r["kind"] == "error" for r in rows)
        for r in rows:
            # 100 points of every trace would be 1 MB; the tests only need the ends.
            r.pop("trace_t_pos_vel_ipk_torque_on", None)
        if only:
            continue
        (OUT / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(name, len(rows), "rows", errors, "errors", flush=True)
    if only:
        return errors != 0
    (OUT / "images.json").write_text(json.dumps(
        {v: sha(IMAGES / f"{v}.elf") for v in ON}, indent=1) + "\n")
    return errors != 0


if __name__ == "__main__":
    sys.exit(main())
