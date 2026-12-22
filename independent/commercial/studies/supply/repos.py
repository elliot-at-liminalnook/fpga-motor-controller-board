#!/usr/bin/env python3
"""Count commits, authors and releases of public firmware repositories.

usage: bin/light python3 -B studies/supply/repos.py [--clone]
--clone fetches commit history only (no file contents) into data/raw/supply/git.
Only counts are kept. No author name or address is written out.
"""
import collections, json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data/raw/supply/git"
ASOF = "2026-12-21"
REPOS = {
 "moteus": "https://github.com/mjbots/moteus", "vesc": "https://github.com/vedderb/bldc",
 "odrive_v3": "https://github.com/odriverobotics/ODrive", "tinymovr": "https://github.com/tinymovr/Tinymovr",
 "simplefoc": "https://github.com/simplefoc/Arduino-FOC", "dynamixel_sdk": "https://github.com/ROBOTIS-GIT/DynamixelSDK",
 "novanta_ingenialink": "https://github.com/ingeniamc/ingenialink-python",
 "apicula_gowin": "https://github.com/YosysHQ/apicula", "nextpnr": "https://github.com/YosysHQ/nextpnr"}

def git(name, *a):
    return subprocess.run(["git", "-C", str(RAW/name), *a], capture_output=True, text=True, check=True).stdout

def one(name):
    log = [l.split("\t") for l in git(name, "log", "HEAD", f"--until={ASOF}T23:59:59Z", "--format=%H%x09%cs%x09%ae").splitlines()]
    year = collections.Counter(l[1][:4] for l in log)
    last = [l for l in log if l[1] > "2025-12-21"]
    who = collections.Counter(l[2].lower() for l in last)
    allwho = collections.Counter(l[2].lower() for l in log)
    tags = [t for t in git(name, "for-each-ref", "refs/tags", "--sort=creatordate", "--format=%(creatordate:short) %(refname:short)").splitlines()]
    return dict(url=REPOS[name], head=log[0][0], first=log[-1][1], last=log[0][1], commits=len(log),
        by_year=dict(sorted(year.items())), last12=len(last), authors_last12=len(who),
        top_author_share_last12=round(who.most_common(1)[0][1]/len(last), 3) if last else None,
        top_author_share_all=round(allwho.most_common(1)[0][1]/len(log), 3),
        tags=len(tags), latest_tags=tags[-3:])

if __name__ == "__main__":
    if "--clone" in sys.argv:
        for n, u in REPOS.items():
            if not (RAW/n).exists():
                r = subprocess.run(["git", "clone", "-q", "--bare", "--filter=tree:0", u, str(RAW/n)], capture_output=True, text=True)
                print(n, r.returncode, r.stderr[-200:])
    out = {"asof": ASOF, "label": "counted by us from public commit history", "note": "one person can use several addresses, so author counts are upper bounds and top shares lower bounds", "repos": {}}
    for n in REPOS:
        if (RAW/n).exists(): out["repos"][n] = one(n)
    (HERE/"repos.json").write_text(json.dumps(out, indent=1)+"\n")
    for n, r in out["repos"].items(): print(n, r["first"], r["last"], r["commits"], r["last12"], r["authors_last12"], r["top_author_share_last12"], r["by_year"], r["latest_tags"])
