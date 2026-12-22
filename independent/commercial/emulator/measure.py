#!/usr/bin/env python3
"""Run every measurement and store the raw JSON lines in emulator/results/.

    ../bin/heavy python3 -B measure.py          # four processes, about 3 minutes

Everything is deterministic: the same firmware image gives the same output.
"""
import concurrent.futures
import hashlib
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
PROBE = BASE / "build/emu-target/release/probe"
HEAD = BASE / "build/firmware/moteus.elf"
RELEASE = BASE / "data/raw/moteus/moteus-fw-1.2.1+g715c18c227.elf"
OUT = HERE / "results"

BOARDS = ["c1", "n1", "x1"]
JOBS = []
for board in BOARDS:
    # 0 is the board's default: c1 30 kHz, n1 20 kHz, x1 15 kHz.
    for pwm in [0, 30000, 60000]:
        if board == "c1" and pwm == 30000:
            continue
        for what in ["timing", "margin", "latency"]:
            JOBS.append((HEAD, "pinned", board, pwm, what))
    for what in ["info", "timeout", "encoder", "gate"]:
        JOBS.append((HEAD, "pinned", board, 0, what))
for board in BOARDS:
    JOBS.append((RELEASE, "release-1.2.1", board, 0, "timing"))
    JOBS.append((RELEASE, "release-1.2.1", board, 0, "latency"))


def run(job):
    elf, firmware, board, pwm, what = job
    done = subprocess.run([PROBE, elf, board, str(pwm), what], capture_output=True, text=True)
    rows = []
    for line in done.stdout.splitlines():
        row = json.loads(line)
        rows.append({"firmware": firmware, "pwm_arg": pwm, **row})
    # Release 1.2.1 has no jerk limit, so its timing run stops at that command.
    expected = firmware != "pinned" and "unknown option" in done.stderr
    if done.returncode and not expected:
        rows.append({"firmware": firmware, "pwm_arg": pwm, "kind": "error", "board": board,
                     "what": what, "stderr": done.stderr[-2000:]})
    return what, rows


def main():
    OUT.mkdir(exist_ok=True)
    collected = {}
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for what, rows in pool.map(run, JOBS):
            collected.setdefault(what, []).extend(rows)
    errors = 0
    for what, rows in collected.items():
        errors += sum(r["kind"] == "error" for r in rows)
        (OUT / f"{what}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    images = {
        name: hashlib.sha256(path.read_bytes()).hexdigest()
        for name, path in [("pinned", HEAD), ("release-1.2.1", RELEASE)]
    }
    (OUT / "images.json").write_text(json.dumps(images, indent=1) + "\n")
    print(f"{sum(map(len, collected.values()))} rows, {errors} errors")
    return errors != 0


if __name__ == "__main__":
    sys.exit(main())
