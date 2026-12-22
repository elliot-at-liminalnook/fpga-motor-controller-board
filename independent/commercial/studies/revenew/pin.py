"""Read committed Revision E files at one fixed commit. Read-only git, never the working tree."""
import csv, gzip, io, json, subprocess
from functools import lru_cache
from pathlib import Path

NEW = "0058b8ec1c68fe114283521ef4935cce0ad97ad7"
OLD = "e77d0b55911ec8ecc0bdb2764d9eac2b570b7374"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


@lru_cache(None)
def raw(path):
    return git("show", f"{NEW}:{path}")


def text(path):
    data = raw(path)
    return (gzip.decompress(data) if path.endswith(".gz") else data).decode()


def table(name, folder="reve/evidence/"):
    return list(csv.DictReader(io.StringIO(text(folder + name))))


def lines(name):
    return [json.loads(x) for x in text("reve/evidence/" + name).splitlines() if x]


def commits():
    out = git("log", "--reverse", "--format=%h%x09%cI%x09%s", f"{OLD}..{NEW}").decode()
    return [x.split("\t") for x in out.splitlines()]
