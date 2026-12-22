"""List saved GitHub issues whose title or body matches a pattern. SPDX-License-Identifier: MIT
usage: issues.py PATTERN file..."""
import json, re, sys
pat = re.compile(sys.argv[1], re.I)
for f in sys.argv[2:]:
    for i in json.load(open(f)):
        t = i["title"]; b = i["body"] or ""
        if "pull_request" in i or not pat.search(t + " " + b): continue
        m = pat.search(b)
        s = re.sub(r"\s+", " ", b[max(0, m.start()-120):m.end()+160]) if m else ""
        print(f"{f.split('/')[-1].split('-')[0]}#{i['number']} {i['created_at'][:10]} {i['state']} c{i['comments']} | {t[:95]} | {s[:300]}")
