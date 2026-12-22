"""Print a saved GitHub issue and its comments. SPDX-License-Identifier: MIT
usage: comments.py REPO NUMBER (run in data/raw/drives)"""
import glob, json, sys
r, n = sys.argv[1], int(sys.argv[2])
own = {"moteus": "moteus", "bldc": "vesc", "ODrive": "odrive", "Tinymovr": "tinymovr"}[r]
i = next(i for f in glob.glob(f"gh/{own}-issues-*.json") for i in json.load(open(f)) if i["number"] == n)
print(f"##### {r}#{n} {i['created_at'][:10]} {i['user']['login']} [{i['author_association']}] {i['title']}\n{(i['body'] or '')[:1800]}")
for c in json.load(open(f"gh/c-{r}-{n}.json")):
    print(f"--- {c['user']['login']} [{c['author_association']}] {c['created_at'][:10]}\n{c['body'][:900]}")
