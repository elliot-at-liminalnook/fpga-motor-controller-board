#!/usr/bin/env python3
"""Read price and stock from dated public copies of shop pages (Internet Archive).

usage: bin/light python3 -B studies/supply/history.py [--fetch]
Raw copies go to data/raw/supply/archive (git-ignored). history.json keeps one row per copy with its hash.
A copy shows the listing on that day only. Price is the first variant listed.
"""
import hashlib, json, pathlib, re, subprocess, sys, time
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data/raw/supply/archive"
UA = "Mozilla/5.0 (compatible; offline-literature-check/1.0)"
PAGES = {
 "moteus-r4.5": ["mjbots.com/products/moteus-r4-5"],
 "moteus-r4.11": ["mjbots.com/products/moteus-r4-11"],
 "moteus-c1": ["mjbots.com/products/moteus-c1"],
 "moteus-n1": ["mjbots.com/products/moteus-n1"],
 "moteus-x1": ["mjbots.com/products/moteus-x1"],
 "odrive-v3.6": ["shop.odriverobotics.com/products/odrive-v36", "odriverobotics.com/shop/odrive-v36"],
 "odrive-pro": ["shop.odriverobotics.com/products/odrive-pro", "odriverobotics.com/shop/odrive-pro"],
 "odrive-s1": ["shop.odriverobotics.com/products/odrive-s1", "odriverobotics.com/shop/odrive-s1"],
 "dynamixel-xl330-m288": ["www.robotis.us/dynamixel-xl330-m288-t"],
 "dynamixel-xm430-w350": ["www.robotis.us/dynamixel-xm430-w350-r"],
 "cubemars-ak80-9": ["store.tmotor.com/goods.php?id=982", "store.tmotor.com/product/ak80-9-dynamical-modular.html", "www.cubemars.com/goods-982-AK80-9.html"],
 "st3215": ["www.waveshare.com/st3215-servo.htm"]}

def curl(*a): return subprocess.run(["curl", "-sSL", "--compressed", "--max-time", "60", "-A", UA, *a], capture_output=True).stdout

def fetch():
    for n, urls in PAGES.items():
        got = []
        for u in urls:
            cdx = curl("--get", "https://web.archive.org/cdx/search/cdx", "--data-urlencode", "url="+u, "-d", "fl=timestamp", "-d", "filter=statuscode:200", "-d", "collapse=timestamp:6").decode()
            got += [(t, u) for t in cdx.split() if t.isdigit()]; time.sleep(6)
        got.sort(); pick = {}
        for t, u in got: pick.setdefault((t[:4], (int(t[4:6])-1)//4), (t, u))     # one per four months
        if got: pick["last"] = got[-1]
        for t, u in sorted(set(pick.values())):
            p = RAW/n/(t+".html")
            if p.exists(): continue
            p.parent.mkdir(parents=True, exist_ok=True)
            b = curl(f"https://web.archive.org/web/{t}id_/https://{u}"); time.sleep(5)
            if len(b) > 3000: p.write_bytes(b); (RAW/n/(t+".url")).write_text(u)
            else: print("short", n, t, len(b), b[:80])

def parse(b):
    s = b.decode("utf-8", "replace"); price = cur = stock = None
    m = re.search(r'og:price:amount"?\s+content="([\d.,]+)"', s) or re.search(r'property="product:price:amount"\s+content="([\d.,]+)"', s)
    if m: price = float(m[1].replace(",", ""))
    m = re.search(r'(?:og|product):price:currency"?\s+content="(\w+)"', s); cur = m[1] if m else None
    if price is None:
        m = re.search(r'"price"\s*:\s*"?([\d.]+)"?\s*,\s*"priceCurrency"\s*:\s*"(\w+)"', s) or None
        if m: price, cur = float(m[1]), m[2]
        else:
            m = re.search(r'itemprop="price"[^>]*content="([\d.]+)"', s)
            if m: price = float(m[1])
    if price is None and "AK80-9" in s:                                        # maker's own shop software
        m = re.search(r"Compare\.add\(982,'AK80-9'[^)]*'\$([\d.]+)'\)", s) or re.search(r'"price"\s*:\s*"([\d.]+)"', s)
        if m: price, cur = float(m[1]), "USD"
    a = re.findall(r'schema\.org\\?/(InStock|OutOfStock|PreOrder|BackOrder|SoldOut|Discontinued|LimitedAvailability)', s)
    if a: stock = a[0] if len(set(a)) == 1 else "mixed"                    # some versions of the product out of stock
    else:
        v = re.findall(r'"available"\s*:\s*(true|false)', s)
        if v: stock = "InStock" if v[0] == "true" else "OutOfStock"
    return price, cur, stock

if __name__ == "__main__":
    if "--fetch" in sys.argv: fetch()
    rows = []
    for n in PAGES:
        for p in sorted((RAW/n).glob("*.html")):
            b = p.read_bytes(); pr, c, st = parse(b)
            rows.append(dict(product=n, date=f"{p.stem[:4]}-{p.stem[4:6]}-{p.stem[6:8]}", price=pr, currency=c, stock=st,
                url=f"https://web.archive.org/web/{p.stem}/https://{p.with_suffix('.url').read_text()}", sha256=hashlib.sha256(b).hexdigest()))
    (HERE/"history.json").write_text(json.dumps({"label": "documented by vendor, read from dated archive copies", "rows": rows}, indent=1)+"\n")
    for r in rows: print(r["product"], r["date"], r["price"], r["currency"], r["stock"])
