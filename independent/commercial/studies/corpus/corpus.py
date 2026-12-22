"""Merge the readers' items, and check every quotation against the pinned commit.

python3 -B -m independent.commercial.studies.corpus.corpus annotate   rewrite the derived fields and counts
python3 -B -m independent.commercial.studies.corpus.corpus            check only

items.json   what twelve readers extracted, plus fields this script derives
review.json  hand-made decisions: duplicates, resolutions, corrections to CLAIMS.md
counts.json  the totals that the report quotes
"""
import collections
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def load(name):
    return json.loads((HERE / name).read_text())


def flat(text):
    """Collapse whitespace, so a quotation may cross a line break."""
    return re.sub(r"\s+", " ", text).strip()


class Pinned:
    """Text of committed files, read in one git process and never from the working tree."""

    def __init__(self, commit, files):
        files = sorted(set(files))
        ask = "".join(f"{commit}:{f}\n" for f in files)
        out = subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT, input=ask.encode(),
                             stdout=subprocess.PIPE, check=True).stdout
        self.text, at = {}, 0
        for f in files:
            end = out.index(b"\n", at)
            head = out[at:end].decode()
            at = end + 1
            if head.endswith(" missing"):
                self.text[f] = None
                continue
            size = int(head.split()[-1])
            self.text[f] = flat(out[at:at + size].decode())
            at += size + 1

    def has(self, file, quote):
        text = self.text.get(file)
        return bool(text and flat(quote)) and flat(quote) in text


def sources(review):
    """Every extra quotation in the review file, as (label, file, quote)."""
    for key, value in review["resolutions"].items():
        yield f"resolution {key}", value["source"]["file"], value["source"]["quote"]
    for row in review["corrections"]:
        for s in row["sources"]:
            yield row["id"], s["file"], s["quote"]
    for row in review["contradictions"]:
        if "b_source" in row:
            yield row["id"], row["b_source"]["file"], row["b_source"]["quote"]
    for s in review["requirement_sources"]:
        yield "requirement", s["file"], s["quote"]


def missing(rows, commit):
    """Rows (label, file, quote) whose quotation is absent at this commit."""
    rows = list(rows)
    pinned = Pinned(commit, [r[1] for r in rows])
    return [r for r in rows if not pinned.has(r[1], r[2])]


def quoted(items):
    return [(i["id"], i["file"], i["quote"]) for i in items]


def annotate(items, review):
    lead = {m: g[0] for g in review["duplicate_groups"] for m in g}
    early = {r[0] for r in missing(quoted(items), review["pins"]["earlier"])}
    for i in items:
        i["duplicate_of"] = lead[i["id"]] if lead.get(i["id"], i["id"]) != i["id"] else None
        r = review["resolutions"].get(i["id"])
        i["status"] = r["status"] if r else "current"
        i["resolution"] = r["note"] if r else None
        i["at_b4a9646"] = i["id"] not in early
        i["citation_note"] = review["citation_notes"].get(i["id"])
    return items


def lines(name):
    return [x for x in (HERE / name).read_text().split("\n") if x.strip()]


def count(items, review):
    unique = [i for i in items if not i["duplicate_of"]]
    tally = lambda rows, key: dict(sorted(collections.Counter(r[key] for r in rows).items()))
    return {
        "items": len(items),
        "quotes_missing": len(missing(quoted(items), review["pins"]["primary"])),
        "quotes_repaired": 0,
        "items_dropped": 0,
        "quotes_only_at_e77d0b5": sum(not i["at_b4a9646"] for i in items),
        "duplicate_groups": len(review["duplicate_groups"]),
        "repeats_merged": len(items) - len(unique),
        "distinct_results": len(unique),
        "superseded": sum(i["status"] == "superseded" for i in items),
        "qualified": sum(i["status"] == "qualified" for i in items),
        "review_quotes": len(list(sources(review))),
        "corrections": len(review["corrections"]),
        "notes_read": len(lines("files.txt")),
        "notes_not_read": len(lines("not-read.txt")),
        "distinct_by_favours": tally(unique, "favours"),
        "distinct_by_kind": tally(unique, "kind"),
        "custom_physical": sorted(i["id"] for i in unique if i["favours"] == "custom hardware"
                                  and i["kind"] == "physical outcome simulated"),
    }


def dump(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n")


def main(argv):
    items, review = load("items.json"), load("review.json")
    if argv == ["annotate"]:
        dump("items.json", annotate(items, review))
        dump("counts.json", count(items, review))
    bad = missing(quoted(items) + list(sources(review)), review["pins"]["primary"])
    for row in bad:
        print("MISSING", *row, sep=" | ")
    print(json.dumps(load("counts.json"), indent=1))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
