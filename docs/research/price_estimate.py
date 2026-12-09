#!/usr/bin/env python3
"""What five boards would cost to have made: the sums behind price-estimate.md (2026-11-30).

Three things are worked out here from the circuit as it stands, and checked against a hand calculation:
  1. The parts for one board, at LCSC's prices (price-estimate/lcsc-prices.json, read 2026-11-29 and 2026-11-30).
  2. JLCPCB's assembly charge, from its published fee table (read 2026-11-29), with the joints and kinds of part
     counted from circuit.py and the footprint files.
  3. The total for five boards at each of the three makers, with the bare-board and assembly prices their own
     calculators showed (typed below, with the date and where they came from).

It FAILS when the parts total no longer matches the figure written in price-estimate.md: the circuit or the price
list changed, and the estimate must be worked again.

Not covered: anything a maker would charge after reviewing the real files; duties and taxes; spares and minimum
order quantities; parts LCSC has none of (priced here as if it had); the two parts with no price read (placeholders,
marked); prices that change from day to day. The makers' own figures cannot be rerun offline: tools/price/ has the
scripts that read them, and they need a browser and the internet.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
CHANNEL = HERE.parents[1] / "board" / "channel"
sys.path.insert(0, str(CHANNEL))
import circuit  # noqa: E402

PRICES = json.loads((HERE / "price-estimate" / "lcsc-prices.json").read_text())
KICAD_FOOTPRINTS = pathlib.Path("/usr/share/kicad/footprints")
BOARDS = 5
RECORDED_PARTS = 231.96          # $ per board, as written in price-estimate.md (230.25 until the audit fixes of 2026-12-06)

ok = True


def report(passed, text):
    global ok
    ok &= bool(passed)
    print(f"  {'PASS' if passed else 'FAIL'}  {text}")


def lcsc(key):
    """(first price break's unit price, its quantity, LCSC number, stock) for a searched part number."""
    row = PRICES[key]
    qty, price = re.match(r"([\d,]+)\+\s*\$([\d.]+)", row["prices"][0]).groups()
    return float(price), int(qty.replace(",", "")), row["lcsc"], row["stock"]


# circuit.py value -> the LCSC search it was priced from
CHIP = {"LFE5U-45F-6BG256C": "LFE5U-45F-6BG256C", "DRV8353RS": "DRV8353RSRGZR", "FT232HQ": "FT232HQ-REEL", "ISO7763DW": "ISO7763DWR",
        "TPS48111LQDGXRQ1": "TPS48111LQDGXRQ1", "IPB027N10N5": "IPB027N10N5ATMA1", "IPB020N10N5LF": "IPB020N10N5LF",
        "CSD19538Q3A": "CSD19538Q3A", "ADS1220IPWR": "ADS1220IPWR", "ADS7038": "ADS7038IRTER", "INA240A1": "INA240A1PWR",
        "LM5164DDAR": "LM5164DDAR", "TPS62933DRLR": "TPS62933DRLR", "TLV62569PDDCR": "TLV62569PDDCR", "TLV73325PDBVR": "TLV73325PDBVR",
        "TPS2116DRLR": "TPS2116DRLR", "TPS2553DBVR": "TPS2553DBVR", "TCAN1044AVDRQ1": "TCAN1044AVDRQ1", "ESD2CAN24DBZRQ1": "ESD2CAN24DBZRQ1",
        "TPD4E1U06DBVR": "TPD4E1U06DBVR", "AM26LV31EIPWR": "AM26LV31EIPWR", "AM26LV32EIPWR": "AM26LV32EIPWR", "LM339LVPWR": "LM339LVPWR",
        "UCC27524DR": "UCC27524DR", "SN74LVC1G66": "SN74LVC1G66DBVR", "SN74LVC1G14DBVR": "SN74LVC1G14DBVR", "SN74LVC1G08DBVR": "SN74LVC1G08DBVR",
        "SN74LVC1G32DBVR": "SN74LVC1G32DBVR", "SN74LVC1G74DCTR": "SN74LVC1G74DCTR", "SN74LVC1G123DCTR": "SN74LVC1G123DCTR",
        "SN74LVC2G08DCTR": "SN74LVC2G08DCTR", "24AA025E48T-E/OT": "24AA025E48T-E/OT", "W25Q32JVSSIQ": "W25Q32JVSSIQ",
        "MBRA1H100T3G 100V 1A": "MBRA1H100T3G", "SMBJ58A": "SMBJ58A", "0456050.DRSDE 50A 80VDC": "0456050.DRSDE",
        "CSS2H-2512R-L500F 0.5m 1%": "CSS2H-2512R-L500F", "USB4105-GF-A": "USB4105-GF-A", "10k NTC": "NCP18XH103F03RB",
        # added with the audit fixes of 2026-12-06 (prices read that day); ",215" is Nexperia's reel of 3,000
        "BAS16": "BAS16", "BZX84-C15": "BZX84-C15,215", "BZX84-C5V1": "BZX84-C5V1,215", "SMBJ5.0A": "SMBJ5.0A"}
GUESS = {"EEHZS1K101UP": (3.00, "Panasonic hybrid 100 uF 80 V: NOT AT LCSC; $3 is a placeholder, not read"),
         "ICM-42688-P": (10.00, "motion sensor: LCSC offers only a 5,000 reel; $10 is a placeholder, not read"),
         "pin header": (0.10, "placeholder $0.10 per header, not read")}


def priced(value, footprint, kind):
    """(line name, unit price, where it came from) for one part."""
    if value.startswith("ECS-2520MV"):
        return "12 MHz oscillator", lcsc("ECS-2520MV-120-BN-TR")[0], "LCSC " + lcsc("ECS-2520MV-120-BN-TR")[2]
    if value in CHIP:
        p, _, c, stock = lcsc(CHIP[value])
        return CHIP[value], p, f"LCSC {c}, stock {stock}"
    if "EEHZS1K101" in value:
        return "EEHZS1K101UP (placeholder)", *GUESS["EEHZS1K101UP"]
    if value == "ICM-42688-P":
        return "ICM-42688-P (placeholder)", *GUESS["ICM-42688-P"]
    m = re.match(r"(SR[NP]\w+-\w+)", value)
    if m:
        p, _, c, stock = lcsc(m.group(1))
        return m.group(1), p, f"LCSC {c}, stock {stock}"
    if "GH_BM" in footprint:
        mp = re.search(r"BM\d+B-GHS-TBT", footprint).group(0)
        return mp, lcsc(mp)[0], "LCSC " + lcsc(mp)[2]
    if "JST_XH" in footprint:
        return "S3B-XH-SM4-TB", lcsc("S3B-XH-SM4-TB")[0], "LCSC " + lcsc("S3B-XH-SM4-TB")[2]
    if "PinHeader" in footprint:
        return "pin header (placeholder)", *GUESS["pin header"]
    proxies = [("R", None, "resistor 0603, any value", "0603WAF1002T5E"), ("LED", None, "LED 0603", "KT-0603R"),
               ("FerriteBead", None, "ferrite 0603", "BLM18PG601SN1D")]
    for k, _, name, key in proxies:
        if kind == k:
            return name, lcsc(key)[0], f"LCSC {lcsc(key)[2]} as a stand-in"
    if kind == "C":
        if "0402" in footprint:
            key, name = "CL05B104KO5NNNC", "cap 0402 100n"
        elif "1210" in footprint:
            key, name = (("C1210C225K1RACTU", "cap 1210 100 V") if "100V" in value else
                         ("GRM32ER71E226KE15L", "cap 1210 22u 25 V") if "25V" in value else ("CL32A226KOJNNNE", "cap 1210 22u 10 V"))
        elif "0805" in footprint:
            key, name = "CL21A106KAYNNNE", "cap 0805 (the 100 V ones will cost more)"
        elif value.startswith(("10u", "2.2u", "4.7u")):
            key, name = "CL10A106MQ8NNNC", "cap 0603 2.2 to 10u"
        elif value.startswith(("1u", "470n")):
            key, name = "CL10A105KB8NNNC", "cap 0603 1u"
        elif "C0G" in value or value.endswith("p"):
            key, name = "CL10C101JB8NNNC", "cap 0603 C0G"
        else:
            key, name = "CL10B104KB8NNNC", "cap 0603 100n and less"
        return name, lcsc(key)[0], f"LCSC {lcsc(key)[2]} as a stand-in"
    return None


def footprint_pads(footprint):
    lib, name = footprint.split(":")
    folder = CHANNEL / "channel.pretty" if lib == "channel" else KICAD_FOOTPRINTS / f"{lib}.pretty"
    return re.findall(r'\(pad "([^"]*)" (smd|thru_hole|np_thru_hole|connect)', (folder / f"{name}.kicad_mod").read_text())


LEADLESS = ("BGA", "QFN", "WQFN", "SON", "LGA", "DDA", "HSOP", "DGX", "DRL")   # joints hidden under the part: X-ray

print("Price estimate for five boards (docs/research/price-estimate.md)")
print("1. Parts for one board, at LCSC's prices")
lines, unpriced = {}, []
smt_joints = hand_joints = xray = 0
kinds = set()
for _, ref, lib, value, footprint, nets, _, note in circuit.PARTS:
    name = footprint.split(":")[1]
    if any(k in name for k in ("SolderWire", "SolderJumper", "MountingHole", "Fiducial", "TestPoint")):
        continue                                     # wire pads, solder jumpers and (since 2026-12-06) mounting holes,
                                                     # alignment marks and test points: bare board, nothing to buy or place
    pads = footprint_pads(footprint)
    leadless = any(k in name for k in LEADLESS)
    smt_joints += sum(1 for number, kind in pads if kind == "smd" and number)
    if not leadless:                                 # a leadless part's through holes are vias in its pad, not leads
        hand_joints += sum(1 for _, kind in pads if kind == "thru_hole")
    xray += leadless
    if "PinHeader" not in name:
        kinds.add((value, footprint))
    p = priced(value, footprint, lib.split(":")[1])
    if p is None:
        unpriced.append(f"{ref} {value}")
        continue
    line = lines.setdefault(p[0], [0, p[1], p[2]])
    line[0] += 1
total = sum(n * price for n, price, _ in lines.values())
placeholders = sum(n * price for n, price, src in lines.values() if "placeholder" in src)
for key, (n, price, src) in sorted(lines.items(), key=lambda kv: -kv[1][0] * kv[1][1])[:12]:
    print(f"        {n:3d} x ${price:8.4f} = ${n * price:7.2f}  {key:34s} {src}")
print(f"        ... {len(lines) - 12} more lines. Per board ${total:.2f}, of which ${placeholders:.2f} are placeholders")
report(not unpriced, f"every part priced: {len(unpriced)} not ({', '.join(unpriced[:5])})")
mosfets = sum(n * price for k, (n, price, _) in lines.items() if k.startswith("IPB0"))
hand = 9 * 4.7705 + 1 * 7.473
report(abs(mosfets - hand) < 0.005, f"the ten MOSFETs by hand: 9 x $4.7705 (IPB027N10N5) + 1 x $7.473 (IPB020N10N5LF) = ${hand:.2f}; from the list ${mosfets:.2f}")
report(abs(total - RECORDED_PARTS) < 0.01,
       f"parts per board ${total:.2f}, as price-estimate.md says (${RECORDED_PARTS:.2f}); if not, circuit.py or the prices changed: work the estimate again")

print("2. JLCPCB's assembly charge, from its fee table (jlcpcb.com/help/article/pcb-assembly-price, read 2026-11-29; Standard PCBA)")
area_cm2 = 18.0 * 15.0
fees = {
    "setup, one side": 25.56,
    "stencil, one side": 8.21,
    f"SMT joints {smt_joints} x {BOARDS} x $0.0016": smt_joints * BOARDS * 0.0016,
    f"hand joints {hand_joints} x {BOARDS} x $0.0164": hand_joints * BOARDS * 0.0164,
    "hand-soldering labour, per order": 3.58,
    f"feeder loading {len(kinds)} kinds x $1.53": len(kinds) * 1.53,
    f"X-ray {xray * BOARDS} parts x $0.49 (51 to 200)": xray * BOARDS * 0.49,
    f"packing $0.50 + $0.00003 x {area_cm2:.0f} cm2": 0.50 + 0.00003 * area_cm2,
    "confirm parts placement": 0.45,
    "fixtures, 2 for 1 to 29 boards": 16.42,
}
for k, v in fees.items():
    print(f"        {k:44s} ${v:7.2f}")
assembly_jlc = sum(fees.values())
# the counts typed here are those of 2026-12-06 (1,644 joints, 36 by hand and 125 kinds before the audit fixes)
hand = 25.56 + 8.21 + 1738 * 5 * 0.0016 + 26 * 5 * 0.0164 + 3.58 + 133 * 1.53 + 60 * 0.49 + (0.50 + 0.00003 * 270) + 0.45 + 16.42
report(abs(assembly_jlc - hand) < 0.01 and 51 <= xray * BOARDS <= 200 and area_cm2 <= 650,
       f"by hand: 25.56 + 8.21 + 1738 x 5 x 0.0016 + 26 x 5 x 0.0164 + 3.58 + 133 x 1.53 + 60 x 0.49 + 0.51 + 0.45 + 16.42 = ${hand:.2f}; "
       f"computed ${assembly_jlc:.2f} (the large-board fee starts above 650 cm2; this board is {area_cm2:.0f})")

print("3. Five boards, all told")
# The makers' own calculators, read with tools/price/ (no files uploaded, nothing ordered). Prices in USD.
QUOTED = {
    "JLCPCB": dict(board=127.13,      # cart.jlcpcb.com/quote, 2026-11-29: 4 layers, 180 x 150 mm, ENIG, epoxy filled and capped,
                                      # 0.2 mm vias, 5 pcs (base $41.70 + ENIG + filling + small-via option and its 4-wire test)
                   assembly=assembly_jlc, shipping=35.0),   # shipping: about, for this weight (the page showed $25.51 for a light board)
    "PCBWay": dict(board=372.15,      # pcbway.com/orderonline.aspx, 2026-11-29: 4 layers, 3/3 mil (the FPGA's 0.1 mm), 0.2 mm holes, ENIG, 5 pcs
                   assembly=393.80,   # pcbway.com/quotesmt.aspx, 2026-11-30: turnkey, 5 pcs, 129 kinds, 446 SMD parts, 6 BGA/QFP, 5 THT
                                      # NOT read again after the audit fixes of 2026-12-06, which added 8 kinds of part
                   shipping=0.0),     # $28.95, shown offset by an assembly discount of the same
    "MacroFab": dict(board=740.38,    # factory.macrofab.com/quick_quote, 2026-11-29: 4 layers, Extended (3 mil), Extended drill, 5 pcs, 33 days
                     assembly=None, shipping=None),   # labour and shipping need the design uploaded: not priced
}
parts5 = BOARDS * total
for maker, q in QUOTED.items():
    known = q["board"] + parts5 + (q["assembly"] or 0) + (q["shipping"] or 0)
    missing = " + assembly labour and shipping, not priced" if q["assembly"] is None else ""
    print(f"        {maker:9s} board ${q['board']:7.2f} + assembly {('$%.2f' % q['assembly']) if q['assembly'] is not None else 'n/a':>8s} "
          f"+ parts ${parts5:.2f} + shipping {('$%.2f' % q['shipping']) if q['shipping'] is not None else 'n/a':>6s} "
          f"= ${known:,.2f}{missing} (${known / BOARDS:.0f} a board)")
jlc5 = 127.13 + assembly_jlc + parts5 + 35.0
report(abs(jlc5 - (127.13 + hand + 5 * RECORDED_PARTS + 35.0)) < 0.05,
       f"JLCPCB by hand: 127.13 + {hand:.2f} + 5 x {RECORDED_PARTS} + 35 = ${127.13 + hand + 5 * RECORDED_PARTS + 35.0:,.2f}; computed ${jlc5:,.2f}")
print("        Not covered: the makers' review of the real files, duties, spares, LCSC's shortages, prices after the dates above.")
sys.exit(0 if ok else 1)
