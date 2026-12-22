#!/usr/bin/env python3
"""Cycle cost of Revision E's own controller C on a Cortex-M4F.

    bin/light python3 -B firmware/reve/run.py      # writes firmware/results/reve.json

The headers come out of the pinned commits with git show; nothing is edited. Built with the
compiler the vendor pins for moteus, run in the vendor's cycle calibrated emulator, and
checked against the same program built for this computer. SPDX: MIT
"""
import json
import pathlib
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parents[1]
ROOT = BASE.parents[1]
WORK = BASE / "build/fwext/reve"
PROBE = BASE / "build/fwemu-target/release/ext"
PINS = {"first": "b4a964611aa18faf94900b588df1fafdd03a2535",
        "regulate": "e77d0b55911ec8ecc0bdb2764d9eac2b570b7374"}
ARM = ["-mcpu=cortex-m4", "-mthumb", "-mfpu=fpv4-sp-d16", "-mfloat-abi=hard"]
FIELDS = ("steps fault valid accumulate_max accumulate_sum control_max control_sum track_max "
          "average_max law_max overhead packed_max packed_wrong fast_max fast_wrong checked_max "
          "checked_wrong rail_wrong edge_max").split()
FLOATS = "current_q current_u request error_peak turn".split()
STEPS = 400
# Revision E's code is the same in every row. "on" is a made-up worst case with every option;
# "picked" is the profile Revision E chose.
OPTIONS = {"on": [], "off": ["-DLEAN"], "picked": ["-DPICKED"]}
LEVELS = {"-O2": ["-O2"], "-O3": ["-O3"], "-O3 -ffast-math": ["-O3", "-ffast-math"]}


def decode(words):
    n, m = len(FIELDS), len(FIELDS) + len(FLOATS)
    row = dict(zip(FIELDS, words))
    row.update(zip(FLOATS, struct.unpack("<5f", struct.pack("<5I", *words[n:m]))))
    raw = struct.pack(f"<{len(words) - m}I", *words[m:])
    return row, struct.unpack(f"<{len(raw) // 2}H", raw)


def extract(path, pin):
    headers = WORK / path
    headers.mkdir(parents=True, exist_ok=True)
    names = subprocess.run(["git", "ls-tree", "--name-only", pin, "reve/controller/"], cwd=ROOT,
                           text=True, capture_output=True, check=True).stdout.split()
    for name in names:
        text = subprocess.run(["git", "show", f"{pin}:{name}"], cwd=ROOT, capture_output=True, check=True).stdout
        (headers / pathlib.Path(name).name).write_bytes(text)
    if path == "regulate":
        # The face-off study reads the picked profile out of the pinned evidence files.
        sys.path.insert(0, str(BASE))
        from studies.faceoff.build import NEW, profile
        assert NEW == pin
        profile(headers)
    return headers


def on_host(path, define, name):
    host = WORK / f"{path}-{name}"
    subprocess.run(["gcc", "-O2", "-ffp-contract=off", "-Wall", *define, "-o", host], check=True)
    return decode([int(x) for x in subprocess.run([host], text=True, capture_output=True).stdout.split()])


def main():
    gcc = next((BASE / "build/bazel").glob("*/external/com_arm_developer_gcc/bin/arm-none-eabi-gcc"))
    report = {"command": "bin/light python3 -B firmware/reve/run.py", "core_hz": 170000000, "rows": []}
    for path, pin in PINS.items():
        headers = extract(path, pin)
        common = [f"-DPATH_{path.upper()}", "-I", str(headers), str(HERE / "harness.c")]
        for option, more in OPTIONS.items():
            if option == "picked" and path == "first":
                continue
            define = [*more, *common]
            reference = on_host(path, define, "host")
            for level, flags in LEVELS.items():
                elf = WORK / f"{path}-{option}{level.replace(' ', '')}.elf"
                subprocess.run([gcc, *ARM, *flags, "-ffreestanding", "-nostdlib", "-Wall", *define,
                                "-T", HERE / "ram.ld", "-o", elf], check=True)
                subprocess.run([gcc.with_name("arm-none-eabi-objcopy"), "-O", "binary", "-j", ".text",
                                elf, elf.with_suffix(".bin")], check=True)
                count = len(FIELDS) + len(FLOATS) + STEPS * 3 // 2
                done = subprocess.run([PROBE, elf.with_suffix(".bin"), "c1", "0", "program", str(count)],
                                      text=True, capture_output=True, check=True)
                row, widths = decode(json.loads(done.stdout))
                apart = max(abs(a - b) for a, b in zip(widths, reference[1]))
                report["rows"].append({
                    "path": path, "options": option, "pin": pin, "optimisation": level, **row,
                    "program_bytes": elf.with_suffix(".bin").stat().st_size,
                    "widths_differ_from_host_by_at_most": apart, "host_error_peak": reference[0]["error_peak"]})
        if path == "regulate":
            late = on_host(path, ["-DPICKED", "-DLATE", *common], "late")[0]
            report["update_one_step_later"] = {k: late[k] for k in ("steps", "valid", "fault")}
    (BASE / "firmware/results/reve.json").write_text(json.dumps(report, indent=1) + "\n")
    for r in report["rows"]:
        print(r["path"], r["options"], r["optimisation"], {k: r[k] for k in (
            "fault", "valid", "accumulate_max", "packed_max", "fast_max", "checked_max", "packed_wrong",
            "fast_wrong", "checked_wrong", "rail_wrong", "control_max", "edge_max", "error_peak",
            "widths_differ_from_host_by_at_most", "program_bytes")})
    print("update one step later:", report["update_one_step_later"])


if __name__ == "__main__":
    main()
