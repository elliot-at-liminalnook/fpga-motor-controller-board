"""Print text of product descriptions for given handles. python3 -I body.py FILE HANDLE..."""
import json,re,sys,html
d=json.load(open(sys.argv[1]))
for p in d["products"]:
    if p["handle"] in sys.argv[2:]:
        t=html.unescape(re.sub(r"<[^>]+>"," ",p["body_html"]));print("##",p["handle"],re.sub(r"\s+"," ",t)[:3500],"\n")
