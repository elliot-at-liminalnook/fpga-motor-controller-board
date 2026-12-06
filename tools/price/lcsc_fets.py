"""Parse LCSC list JSON pages into a table of N-channel candidates. Usage: python3 -I fet_table.py OUT.json pages..."""
import json, re, sys
rows = {}
for f in sys.argv[2:]:
    for p in json.load(open(f))["result"]["dataList"]:
        par = {x["paramNameEn"]: x["paramValueEn"] for x in (p.get("paramVOList") or [])}
        if "N" not in (par.get("Type", "") + p["productIntroEn"])[:12] and "N-Channel" not in p["productIntroEn"]: continue
        def num(s, unit):
            m = re.match(r"([\d.]+)\s*(m?)" + unit, s or "")
            return float(m.group(1)) * (1 if m.group(2) == "m" or unit != "Ω" else 1000) if m else None
        rds = par.get("RDS(on)", "")
        m = re.match(r"([\d.]+)\s*(m?)Ω@([\d.]+)V", rds)
        r = (float(m.group(1)) * (1 if m.group(2) else 1000), float(m.group(3))) if m else (None, None)
        qg = re.match(r"([\d.]+)\s*(n|p)C", par.get("Gate Charge(Qg)", ""))
        q = float(qg.group(1)) * (1 if qg.group(1) and qg.group(2) == "n" else 1e-3) if qg else None
        price = {x["ladder"]: x["usdPrice"] for x in (p["productPriceList"] or [])}
        def at(n):
            ks = [k for k in price if k <= n]
            return price[max(ks)] if ks else None
        rows[p["productCode"]] = dict(code=p["productCode"], mpn=p["productModel"], brand=p["brandNameEn"], pkg=p["encapStandard"],
            stock=p["stockNumber"], p1=at(1) or at(min(price) if price else 0), p10=at(10), p50=at(50), p100=at(100), minbuy=p["minBuyNumber"],
            vds=par.get("Drain to Source Voltage"), id=par.get("Current - Continuous Drain(Id)"), rds=r[0], rds_v=r[1], rds_raw=rds,
            qg=q, qg_raw=par.get("Gate Charge(Qg)"), vth=par.get("Gate Threshold Voltage (Vgs(th))"), tj=par.get("Operating Temperature"),
            smt=p.get("smtLabel"), pdf=p.get("pdfUrl"), intro=p["productIntroEn"], url=p["url"])
json.dump(list(rows.values()), open(sys.argv[1], "w"), indent=0)
print(len(rows))
