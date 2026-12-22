"""Print the readable text of a saved page. SPDX-License-Identifier: MIT"""
import html, re, sys
for f in sys.argv[1:]:
    t = open(f, errors="replace").read()
    m = re.search(r"<article.*?</article>|<main.*?</main>", t, re.S)
    t = m.group(0) if m else t
    t = re.sub(r"<(script|style|nav|footer).*?</\1>", " ", t, flags=re.S)
    t = re.sub(r"<img[^>]*?src=\"?([^\" >]+)[^>]*>", r" [IMG \1] ", t)
    t = re.sub(r"</(p|h\d|li|tr|div|pre|figure)>|<br[^>]*>", "\n", t)
    t = re.sub(r"</t[dh]>", " | ", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    print("#####", f); print(re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", t)).strip())
