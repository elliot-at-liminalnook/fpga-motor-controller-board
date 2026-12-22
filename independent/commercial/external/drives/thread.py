"""Print a saved Discourse topic as plain text. SPDX-License-Identifier: MIT"""
import html, json, re, sys
for f in sys.argv[1:]:
    d = json.load(open(f)); print("#####", f, d["title"], d["created_at"][:10], "posts", d["posts_count"])
    for p in d["post_stream"]["posts"]:
        t = re.sub(r"<img[^>]*src=\"([^\"]+)[^>]*>", r"[IMG \1]", p["cooked"])
        t = html.unescape(re.sub(r"<[^>]+>", "", t))
        print(f"--- #{p['post_number']} {p['username']} staff={p.get('staff')} {p.get('user_title') or ''} {p['created_at'][:10]}\n" + re.sub(r"\s*\n\s*", "\n", t).strip())
