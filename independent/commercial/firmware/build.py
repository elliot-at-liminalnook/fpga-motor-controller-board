#!/usr/bin/env python3
"""Build the moteus firmware with our additions, one ELF per choice of additions.

  python3 firmware/build.py            # every variant, then results/size.json
  python3 firmware/build.py all sync   # only these
  python3 firmware/build.py --sizes    # only write results/size.json again
  python3 firmware/build.py --diff     # turn edits in the copy back into patches/

vendor/moteus is only read. firmware/patches/*.patch is the complete list of changes;
each variant differs from the next only in fw/ext_features.h. SPDX: Apache-2.0
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
VENDOR = BASE / "vendor/moteus"
WORK = BASE / "build/fwext"
COPY = WORK / "moteus"
PATCHES = HERE / "patches"
FEATURES = ["TORQUE", "REFLEX", "RECORDER", "SUPERVISOR", "DEADTIME", "SYNC"]
VARIANTS = {"off": [], **{f.lower(): [f] for f in FEATURES}, "all": FEATURES}
# Region sizes: fw/stm32g474.ld and fw/moteus_hw's application range (see README).
CCM = 32768


def lines_changed():
    """Lines added per feature: its own header, and what its #if blocks hold."""
    text = (PATCHES / "0001-hooks.patch").read_text().splitlines()
    result = {f: {"header": 0, "hooks": 0} for f in FEATURES}
    shared = removed = 0
    current = None
    for line in text:
        if line.startswith(("+++", "---", "diff")):
            continue
        if line.startswith("-"):
            removed += 1
        if not line.startswith("+"):
            continue
        body = line[1:]
        opened = re.match(r"#if MOTEUS_EXT_(\w+)", body)
        if opened:
            current = opened[1]
        if current in result:
            result[current]["hooks"] += 1
        else:
            shared += 1
        if body.startswith("#endif"):
            current = None
    for f in FEATURES:
        source = (PATCHES / f"ext_{f.lower()}.patch").read_text().splitlines()
        code = [l[1:] for l in source if l.startswith("+") and not l.startswith("+++")]
        result[f]["header"] = len(code)
    return {"per_feature": result, "shared_hooks": shared, "vendor_lines_removed": removed}


def write_features(chosen):
    path = COPY / "fw/ext_features.h"
    text = path.read_text()
    for f in FEATURES:
        text = re.sub(rf"(#define MOTEUS_EXT_{f}) \d", rf"\1 {int(f in chosen)}", text)
    path.write_text(text)


def make_patches():
    write_features([])
    names = [f"ext_{f.lower()}.h" for f in FEATURES]
    PATCHES.mkdir(exist_ok=True)

    def diff(*args):
        out = subprocess.run(["diff", "-uN", *args], cwd=WORK, text=True, capture_output=True)
        # No timestamps, so that the files only change when the code does.
        return re.sub(r"^((?:---|\+\+\+) \S+)\t.*$", r"\1", out.stdout, flags=re.M)

    (PATCHES / "0001-hooks.patch").write_text(diff(
        "-r", *[f"-x{n}" for n in names], "a/fw", "b/fw").replace(
            "diff -uN -r " + " ".join(f"-x{n}" for n in names), "diff"))
    for f, n in zip(FEATURES, names):
        (PATCHES / f"ext_{f.lower()}.patch").write_text(diff(f"a/fw/{n}", f"b/fw/{n}"))


def refresh():
    if not COPY.exists():
        shutil.copytree(VENDOR, COPY, symlinks=True)
    shutil.rmtree(COPY / "fw")
    shutil.copytree(VENDOR / "fw", COPY / "fw", symlinks=True)
    for patch in sorted(PATCHES.glob("*.patch")):
        subprocess.run(["patch", "-p1", "--quiet", "-i", str(patch)], cwd=COPY, check=True)


def sections(elf):
    size = next((BASE / "build/bazel").glob(
        "*/external/com_arm_developer_gcc/bin/arm-none-eabi-size"))
    out = subprocess.run([size, "-A", elf], text=True, capture_output=True, check=True).stdout
    return {m[1]: int(m[2]) for m in re.finditer(r"^\.(\S+)\s+(\d+)", out, re.M)}


def build(name):
    write_features(VARIANTS[name])
    subprocess.run([HERE / "bazel.sh", "build", "//fw/emulator:firmware"], check=True,
                   stdout=subprocess.DEVNULL, stderr=(WORK / f"{name}.log").open("w"))
    built = sorted((BASE / "build/bazel").glob(
        "*/execroot/com_github_mjbots_moteus/bazel-out/stm32g4-opt-*/bin/fw/moteus.elf"),
        key=lambda p: p.stat().st_mtime)[-1]
    out = WORK / f"{name}.elf"
    out.unlink(missing_ok=True)
    shutil.copy(built, out)
    print(name, sections(out)["text"], flush=True)


def main():
    links = {"a": VENDOR, "b": COPY}
    WORK.mkdir(parents=True, exist_ok=True)
    for link, target in links.items():
        if not (WORK / link).exists():
            (WORK / link).symlink_to(target)
    if sys.argv[1:] == ["--diff"]:
        make_patches()
        return
    if sys.argv[1:] != ["--sizes"]:
        refresh()
        for name in sys.argv[1:] or VARIANTS:
            build(name)
    report = {"command": "python3 firmware/build.py", "ccm_bytes": CCM, "variants": {}}
    for name in VARIANTS:
        elf = WORK / f"{name}.elf"
        if elf.exists():
            s = sections(elf)
            report["variants"][name] = {
                "flash": sum(s[k] for k in ("text", "ARM.extab", "ARM.exidx", "data", "ccmram")),
                "ccm": s["ccmram"], "static_ram": s["data"] + s["bss"]}
    report["lines"] = lines_changed()
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/size.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
