#!/usr/bin/env python3
"""Cost and delay of depending on a drive vendor, against being our own vendor, over years 1 to 5.

usage: bin/light python3 -B studies/supply/model.py
Every input is an estimate from params.csv (low, likely, high). Drive prices are left out: architecture/ covers them.
Installed drives are assumed to keep working after a vendor disappears. Only new builds and repairs stop.
"""
import csv, json, math, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent
YEARS, DRIVES = 5, 24
def table(f): return list(csv.DictReader(f.read_text().splitlines(), delimiter="|"))
P = {r["name"]: tuple(float(r[k]) for k in ("low", "likely", "high")) for r in table(HERE/"params.csv")}
LIKELY = {k: v[1] for k, v in P.items()}
OPTIONS = {
 # name: (maker, published design, common interface, second accepted drive, weeks of spares; 26 means the uncertain 'cover' input)
 "closed drive, small Western maker": ("small", 0, 0, 0, 0),
 "closed actuator, Chinese maker": ("china", 0, 0, 0, 0),
 "closed drive, large maker": ("large", 0, 0, 0, 0),
 "open drive, nothing prepared": ("small", 1, 0, 0, 0),
 "open drive, 26 weeks of spares": ("small", 1, 0, 0, 26),
 "open drive, 52 weeks of spares": ("small", 1, 0, 0, 52),
 "open drive, interface and spares": ("small", 1, 1, 0, 26),
 "open drive, interface, spares, second drive": ("small", 1, 1, 1, 26),
 "own card as planned": ("own", 0, 0, 0, 0),
 "own card, alternates and spares": ("own", 1, 0, 0, 26)}

def terms(name, p, robots=2):
    """Standing cost and the yearly events: (kind, chance, what it costs in year y as (hours, cash, weeks of blocked builds))."""
    maker, openhw, layer, second, stock = OPTIONS[name]; r = p["rate"]
    cover = p["cover"] if stock == 26 else stock
    held = p["unit"]*DRIVES*robots*cover/52*(1+p["hold"]*YEARS)                # bought once, then carried
    late = lambda w: max(0, w-cover)
    if maker == "own":
        h = p["h_custom"] + p["h_keep"]*YEARS; cash = p["proto_custom"] + held
        eol = 1-(1-p["part_eol"])**p["n_parts"]; sh = 1-(1-p["short_part"])**p["n_parts"]
        rep = (p["h_respin_alt"], 1000, p["wk_respin_alt"]) if openhw else (p["h_respin"], p["usd_respin"], p["wk_respin"])
        ws = min(p["wk_short_part"], p["wk_respin_alt"]) if openhw else p["wk_short_part"]      # an alternate also shortens a shortage
        return h, cash, [("loss", eol, lambda y: (rep[0], rep[1], late(rep[2]))), ("short", sh, lambda y: (0, 0, late(ws)))]
    h = layer*(p["h_layer"]+p["h_layer_keep"]*YEARS) + second*(p["h_second"]+p["h_second_keep"]*YEARS); cash = second*p["kit_second"] + held
    q = 1-(1-p["exit_large" if maker == "large" else "exit_small"])*(1-p["drop"])*(1-(p["trade"] if maker == "china" else 0))
    if second: mv = (p["h_move_second"], 0, p["wk_move_second"])
    elif layer: mv = (p["h_move_layer"], p["usd_move"], p["wk_move_layer"])
    else: mv = (p["h_move"], p["usd_move"], p["wk_move"])
    if maker == "china": mv = (mv[0]+p["h_joint"], mv[1]+p["usd_joint"], mv[2]+p["wk_joint"])  # joint is redesigned too
    def loss(y):                                                               # an open board may be built again, but then we maintain it to year five
        sb = (p["h_selfbuild"]+p["h_orphan"]*(YEARS-y), p["usd_selfbuild"], p["wk_selfbuild"])
        x = min(mv, sb, key=lambda x: x[0]*r+x[1]) if openhw else mv
        return x[0], x[1], late(x[2])
    ws = min(p["wk_short_buy"], p["wk_move_second"]) if second else p["wk_short_buy"]
    return h, cash, [("loss", q, loss), ("short", p["short_buy"], lambda y: (0, 0, late(ws))), ("break", p["brk"], lambda y: (p["h_brk"], 0, 0))]

def expected(name, p, robots=2):
    h, cash, ev = terms(name, p, robots); s = [sum(q*f(y)[i] for _, q, f in ev for y in range(1, YEARS+1)) for i in range(3)]; one = [ev[0][2](y) for y in range(1, YEARS+1)]
    return dict(hours=h+s[0], cash=cash+s[1], usd=(h+s[0])*p["rate"]+cash+s[1], weeks=s[2], event_usd=s[0]*p["rate"]+s[1], loss5=1-(1-ev[0][1])**YEARS,
                one_loss=sum(x[0]*p["rate"]+x[1] for x in one)/YEARS, one_loss_weeks=sum(x[2] for x in one)/YEARS)    # average over the year it happens in

def first_drive(name, p): return p["h_custom"]/p["h_week"] if OPTIONS[name][0] == "own" else p["wk_first_buy"]

def shortage(name, weeks, p):
    """Blocked weeks from one shortage of the chips inside. A second drive or an alternate helps only if it uses other chips; assumed here."""
    maker, alt, _, second, stock = OPTIONS[name]
    if second: weeks = min(weeks, p["wk_move_second"])
    elif maker == "own" and alt: weeks = min(weeks, p["wk_respin_alt"])
    return max(0, weeks-(p["cover"] if stock == 26 else stock))

def pay_off(own, buy, save, p):
    """Robots in five years at which the own card repays, with both sides' spares scaled to volume. None if it never does."""
    d = lambda n: expected(own, p, n/YEARS)["usd"]-expected(buy, p, n/YEARS)["usd"]-save*n
    a, b = d(0), d(0)-d(1)
    return round(a/b) if b > 0 else None

def draw(rng): return {k: rng.triangular(a, c, b) for k, (a, b, c) in P.items()}

def simulate(name, rng, p):
    h, cash, ev = terms(name, p); w = 0; n = 0
    for year in range(1, YEARS+1):
        for kind, q, f in ev:
            if rng.random() < q: x, y, z = f(year); h += x; cash += y; w += z; n += kind == "loss"
    return h*p["rate"]+cash, h, w, n

def pct(v, q): v = sorted(v); return v[min(len(v)-1, int(q*len(v)))]

def observed():
    """Count each kind of event apart. No yearly rate is given: ended lines without dates cannot be put over product-years."""
    rows = table(HERE/"lines.csv"); f = lambda s: int(s[:4]) + (int(s[5:7])-1)/12
    dated = [r for r in rows if r["seen_from"]]; kinds = [r["event_kind"] for r in dated]
    return dict(dated_lines=len(dated), product_years=round(sum(f("2026-12")-f(r["seen_from"]) for r in dated), 1), maker_warnings=kinds.count("maker warning"),
        legal_blocks=kinds.count("legal block"), sales_ended_in_dated_lines=kinds.count("sales end"), discontinued_series_without_dates=len(rows)-len(dated))

def stock_seen():
    rows = [r for r in json.loads((HERE/"history.json").read_text())["rows"] if r["product"].startswith("moteus") and r["stock"]]; now = [r for r in rows if r["date"] >= "2026"]
    return dict(copies=len(rows), in_stock=sum(r["stock"] == "InStock" for r in rows), copies_2026=len(now), products_2026=sorted({r["product"] for r in now}))

def main(n=20000):
    rng = random.Random(20261221); out = {"label": "estimate", "years": YEARS, "draws": n, "robots_per_year_for_spares": 2, "observed_lines": observed(), "moteus_stock_pages": stock_seen(), "options": {}}
    draws = [draw(rng) for _ in range(n)]
    base = {}
    for name in OPTIONS:
        e = expected(name, LIKELY); s = [simulate(name, rng, p) for p in draws]; base[name] = [x[0] for x in s]
        out["options"][name] = dict(likely={k: round(v, 3) for k, v in e.items()}, usd_p5_p50_p95=[round(pct([x[0] for x in s], q)) for q in (.05, .5, .95)],
            hours_p5_p50_p95=[round(pct([x[1] for x in s], q)) for q in (.05, .5, .95)], weeks_p5_p50_p95=[round(pct([x[2] for x in s], q), 1) for q in (.05, .5, .95)],
            mean_weeks=round(sum(x[2] for x in s)/n, 1), weeks_to_first_drive=round(first_drive(name, LIKELY)), weeks_blocked_by_one_52_week_shortage=round(shortage(name, 52, LIKELY)),
            first_drive_p5_p50_p95=[round(pct([first_drive(name, p) for p in draws], q)) for q in (.05, .5, .95)], chance_any_loss=round(sum(x[3] > 0 for x in s)/n, 3))
    for name in OPTIONS: out["options"][name]["chance_cheaper_than_own_card_as_planned"] = round(sum(a < b for a, b in zip(base[name], base["own card as planned"]))/n, 4)
    L = LIKELY; own = expected("own card as planned", L); op = expected("open drive, nothing prepared", L)
    cheap = {k: v[0] for k, v in P.items()}                                    # own card at its cheapest, moves at their dearest
    dear = dict(L, h_move=P["h_move"][2], usd_move=P["usd_move"][2]); ownlow = dict(L, **{k: cheap[k] for k in ("h_custom", "proto_custom", "h_keep", "part_eol", "n_parts", "h_respin", "usd_respin")})
    a, b = expected("own card as planned", ownlow)["usd"], dear["h_move"]*L["rate"]+dear["usd_move"]
    one = L["h_move"]*L["rate"]+L["usd_move"]
    ratio = [expected("own card as planned", p)["usd"]/(p["h_move"]*p["rate"]+p["usd_move"]) for p in draws]
    f = lambda k: expected(k, L)["one_loss"]
    out["break_even"] = dict(one_unprepared_move_usd=one, losses_in_five_years_to_match_own_card=round(own["usd"]/one, 1), same_p5_p50_p95=[round(pct(ratio, q), 1) for q in (.05, .5, .95)],
        same_with_cheapest_own_card_and_dearest_move=round(a/b, 1), cheapest_own_card_usd=round(a), open_drive=round(own["usd"]/f("open drive, nothing prepared"), 1),
        open_drive_if_no_upkeep_followed=round(own["usd"]/(L["h_selfbuild"]*L["rate"]+L["usd_selfbuild"]), 1), closed_chinese_actuator=round(own["usd"]/f("closed actuator, Chinese maker"), 1),
        hours_only=dict(own=round(own["hours"]), one_move=L["h_move"], moves_to_match=round(own["hours"]/L["h_move"], 1)))
    out["supply_events_only_usd"] = {k: round(expected(k, L)["event_usd"]) for k in OPTIONS}
    out["own_card_design_upkeep_and_prototypes_usd"] = round(own["usd"]-own["event_usd"])
    out["open_drive_event_usd_by_yearly_upkeep_after_loss"] = {f"{h} h": round(expected("open drive, nothing prepared", dict(L, h_orphan=h))["event_usd"]) for h in (0, 50, 150, 300, 800)}
    M = json.loads((HERE.parents[1]/"architecture/model.json").read_text()); rob = M["robots"]["24 | 100"]     # per robot, from architecture/
    lo, mid, hi = rob["moteus"]["minus_custom_lean"]
    save = rob["moteus"]["likely"]-rob["custom lean"]["likely"]; full = rob["moteus"]["likely"]-rob["custom as costed"]["likely"]
    plan, alt = "own card as planned", "own card, alternates and spares"; bare, sp = "open drive, nothing prepared", "open drive, 26 weeks of spares"; both = "open drive, interface, spares, second drive"
    cases = {"neither side holds spares": (plan, bare), "both hold 26 weeks": (alt, sp), "only the buyer holds 26 weeks": (plan, sp), "only the buyer holds spares, with interface and second drive": (plan, both)}
    out["robots_in_five_years_for_own_card_to_pay"] = dict(lean_card_saving_per_robot=dict(likely=round(save), p5_p50_p95=[lo, mid, hi], chance_moteus_is_cheaper=rob["moteus"]["cheaper_than_custom_lean"]),
        card_as_costed_saving_per_robot=round(full), card_as_costed={k: pay_off(*v, full, L) for k, v in cases.items()}, lean_card_likely_saving={k: pay_off(*v, save, L) for k, v in cases.items()},
        lean_card_p95_saving={k: pay_off(*v, hi, L) for k, v in cases.items()}, lean_card_p5_saving={k: pay_off(*v, lo, L) for k, v in cases.items()},
        architecture_share_never_repaid_by_5000_robots=M["crossover"]["24"]["moteus"]["never_by_5000"])
    same = dict(L, short_buy=1-(1-L["short_part"])**L["n_parts"], wk_short_buy=L["wk_short_part"])            # buyer given the own card's shortages
    out["weeks_blocked_if_buyer_has_the_own_cards_shortages"] = {k: round(expected(k, same)["weeks"], 1) for k in (bare, sp, "open drive, 52 weeks of spares", plan, alt)}
    out["weeks_blocked_if_a_shared_chip_is_short"] = {f"{d} weeks": {f"{c} weeks of spares": max(0, d-c) for c in (0, 26, 52)} for d in (12, 26, 52)}
    lost = lambda k: sum(terms(k, L)[2][0][1]*(expected_loss(k, y) - expected_loss("open drive, interface and spares", y)) for y in range(1, YEARS+1))/L["rate"]
    def expected_loss(k, y): x = terms(k, L)[2][0][2](y); return x[0]*L["rate"]+x[1]
    out["hours_an_interface_may_cost_over_five_years"] = dict(closed_drive=round(lost("closed drive, small Western maker")), open_drive=round(lost(bare)))
    out["spares_usd_two_robots_a_year"] = {f"{c} weeks": dict(drives=round(DRIVES*2*c/52), buy=round(DRIVES*2*c/52*L["unit"]), with_five_years_holding=round(DRIVES*2*c/52*L["unit"]*(1+L["hold"]*YEARS))) for c in (26, 52)}
    sw = {}
    for k in P:
        lo, hi = dict(L, **{k: P[k][0]}), dict(L, **{k: P[k][2]})
        f = lambda p: expected("own card as planned", p)["usd"]-expected("open drive, interface, spares, second drive", p)["usd"]
        sw[k] = [round(f(lo)), round(f(hi))]
    out["own_minus_prepared_open_usd"] = dict(sorted(sw.items(), key=lambda x: -abs(x[1][1]-x[1][0]))[:8])
    out["seller_loss_without_and_with_preparation"] = {k: dict(usd=round(expected(k, L)["one_loss"]), weeks=round(expected(k, L)["one_loss_weeks"], 1)) for k in OPTIONS}
    (HERE/"results.json").write_text(json.dumps(out, indent=1)+"\n"); return out

if __name__ == "__main__":
    o = main()
    for k, v in o["options"].items(): print(f"{k:45} ${v['usd_p5_p50_p95']} h {v['hours_p5_p50_p95']} weeks {v['mean_weeks']} first {v['first_drive_p5_p50_p95']} 52wk {v['weeks_blocked_by_one_52_week_shortage']} cheaper {v['chance_cheaper_than_own_card_as_planned']}")
    print(json.dumps({k: v for k, v in o.items() if k != "options"}, indent=1))
