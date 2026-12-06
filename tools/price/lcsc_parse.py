import sys, re, pathlib, json
out = {}
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.txt")):
    mpn = f.stem.replace("_", "/") if "E_OT" in f.stem else f.stem
    t = f.read_text(); lines = [l.strip() for l in t.split("\n")]
    url = lines[0]
    r = {"url": url[5:], "rows": []}
    # result rows: an MPN-like line followed by a C-number line
    for i in range(len(lines) - 12):
        if re.fullmatch(r"C\d{3,9}", lines[i + 1]) and lines[i] and len(lines[i]) < 40:
            seg = lines[i:i + 30]
            stock = next((seg[k - 1] for k in range(1, len(seg)) if seg[k] == "In Stock"), "?")
            prices = [re.sub(r"\s+", " ", s) for s in seg if re.match(r"\d[\d,]*\+\s*\$", s)]
            tag = next((s for s in seg if s.startswith("SMT ")), "")
            r["rows"].append([lines[i], lines[i + 1], lines[i + 2], stock, prices[:3], tag])
    if not r["rows"]:
        r["title"] = lines[1][:80]
        r["prices"] = [re.sub(r"\s+", " ", s) for s in lines if re.match(r"\d[\d,]*\+\s*\$", s)][:4]
        m = [l for l in lines if "Stock" in l][:4]; r["stock"] = m
        r["cnum"] = [l for l in lines if re.fullmatch(r"C\d{3,9}", l)][:2]
    out[mpn] = r
json.dump(out, open(sys.argv[2], "w"), indent=1)
for k, r in out.items():
    if r["rows"]:
        exact = [x for x in r["rows"] if x[0].upper() == k.upper()]
        x = (exact or r["rows"])[0]
        print(f"{k:22s} {'EXACT' if exact else 'near '} {x[0]:24s} {x[1]:9s} {x[2][:14]:14s} stock {x[3]:>8s} {' '.join(x[4][:2])} {x[5]}  (rows {len(r['rows'])})")
    else:
        print(f"{k:22s} NO ROWS title={r['title']} prices={r['prices'][:2]} stock={r['stock'][:2]} c={r['cnum']}")
