"""List products and variant prices from a Shopify products.json capture. Usage: python3 -I shop.py FILE..."""
import json,sys
for f in sys.argv[1:]:
    d=json.load(open(f))
    ps=d.get("products") or [d.get("product")]
    print("#",f,len(ps))
    for p in ps:
        for v in p["variants"]:
            print(f'{v["price"]:>9} avail={v.get("available")} {v.get("sku")} | {p["title"]} | {v["title"]} | {p["handle"]}')
