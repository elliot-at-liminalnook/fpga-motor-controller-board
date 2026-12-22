#!/usr/bin/env python3
"""List every file the vendor build fetched, with the hash bazel verified.

Reads bazel's own record of what it resolved plus its repository cache, which
is addressed by SHA-256, and re-hashes each cached file.
"""
import ast
import hashlib
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
BUILD = HERE.parent / "build"


def walk(node, name=""):
    if isinstance(node, dict):
        name = node.get("name", name) if isinstance(node.get("name", name), str) else name
        yield name, node
        for value in node.values():
            yield from walk(value, name)
    elif isinstance(node, (list, tuple)):
        for value in node:
            yield from walk(value, name)


text = (BUILD / "bazel-resolved.bzl").read_text()
text = re.sub(r"<unknown object [^>]*>", "None", text)
resolved = ast.literal_eval(text.split("=", 1)[1].strip())
known = {}
for name, node in walk(resolved):
    urls = node.get("urls") or ([node["url"]] if node.get("url") else [])
    sha = node.get("sha256")
    if isinstance(sha, str) and re.fullmatch("[0-9a-f]{64}", sha) and isinstance(urls, (list, tuple)) and urls:
        known.setdefault(sha, (name, urls[0]))
    if isinstance(node.get("sha256s"), dict):
        for path, sha in node["sha256s"].items():
            known.setdefault(sha, (name, path))
# Pins that live inside repository rules rather than in their attributes.
externals = next((BUILD / "bazel").glob("*/external"))
for source in externals.glob("com_github_mjbots_*/**/*.bzl"):
    body = source.read_text(errors="replace")
    for sha in re.findall(r'"([0-9a-f]{64})"', body):
        url = re.findall(r'"(https?://[^"]+)"', body)
        known.setdefault(sha, (f"{source.relative_to(externals)}", url[0] if len(url) == 1 else ""))
for source in externals.glob("rules_rust/**/*.bzl"):
    for key, sha in re.findall(r'"([^"]+)": "([0-9a-f]{64})"', source.read_text(errors="replace")):
        known.setdefault(sha, (str(source.relative_to(externals)), key))

rows = []
for path in sorted((BUILD / "bazel-repo/content_addressable/sha256").glob("*/file")):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == path.parent.name, path
    name, url = known.get(digest, ("?", "?"))
    rows.append((name, url, digest, path.stat().st_size))
rows.sort(key=lambda r: -r[3])
unknown = [r[2:] for r in rows if r[0] == "?"]
if unknown:
    # Bazel records only the repositories it resolved in its latest run, so names
    # are complete only right after a build from an empty build/bazel.
    raise SystemExit(f"{len(rows)} files hash correctly but {len(unknown)} have no known "
                     "origin; dependencies.tsv left as it was. Run this directly after a "
                     "first build.")
out = HERE / "dependencies.tsv"
with out.open("w") as f:
    f.write("# Fetched by the vendor's pinned bazel build. Hash re-checked on disk.\n"
            "# NOT fetched: LLVM-20.1.8-Linux-X64.tar.xz, 2021269412 bytes, sha256 pin\n"
            "# 1ead36b3dfcb774b57be530df42bec70ab2d239fbce9889447c7a29a4ddc1ae6 (over the 500 MB limit)\n"
            "name\turl_or_key\tsha256\tbytes\n")
    for r in rows:
        f.write("\t".join(map(str, r)) + "\n")
print(json.dumps({"files": len(rows), "bytes": sum(r[3] for r in rows)}))
