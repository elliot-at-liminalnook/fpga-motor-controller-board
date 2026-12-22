#!/usr/bin/env python3
"""Turn a saved ROBOTIS e-manual page into plain text lines (untrusted input: text only)."""
import html, re, sys
t = open(sys.argv[1], errors="replace").read()
t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
t = re.sub(r"</(tr|p|li|h\d)>", "\n", t); t = re.sub(r"</t[dh]>", " | ", t)
print("\n".join(l.strip() for l in html.unescape(re.sub(r"<[^>]+>", "", t)).splitlines() if l.strip(" |")))
