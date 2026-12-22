"""Checks on studies/supply: hand sums, simulation against expectation, quotes and who said them, stock, and shared chips."""
import glob, importlib.util, json, pathlib, random, re, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]; S = ROOT/"studies/supply"
def load(n):
    sp = importlib.util.spec_from_file_location("supply_"+n, S/(n+".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M, H = load("model"), load("history")
RES = json.loads((S/"results.json").read_text())

class Model(unittest.TestCase):
    def test_no_signed_links_are_stored(self):
        """Failure seen 2026-12-22: GitHub flagged a publisher's expired download signature in receipts.json."""
        from pathlib import Path; import ast, re
        d = Path(__file__).resolve().parents[1]/"studies/supply"; self.assertNotRegex((d/"receipts.json").read_text(), r"X-Amz-|(ASIA|AKIA)[A-Z0-9]{16}")
        f = next(n for n in ast.parse((d/"fetch.py").read_text()).body if getattr(n, "name", "") == "public"); g = dict(re=re); exec(compile(ast.Module([f], []), "f", "exec"), g)
        self.assertEqual(g["public"]("https://a.b/c.csv?X-Amz-Expires=3600&X-Amz-Signature=0"), "https://a.b/c.csv"); self.assertEqual(g["public"]("https://a.b/c?id=7"), "https://a.b/c?id=7")

    def test_hand_sum_closed_drive(self):
        # 1-0.95*0.95 = 9.75% a year. Five years * (9.75% * 400 h + 15% * 30 h) = 217.5 h. Cash 5*9.75%*$2,000 = $975
        e = M.expected("closed drive, small Western maker", M.LIKELY)
        self.assertAlmostEqual(e["hours"], 217.5, places=6); self.assertAlmostEqual(e["cash"], 975, places=6)
        self.assertAlmostEqual(e["usd"], 22725, places=4); self.assertAlmostEqual(e["weeks"], 5*(.0975*16+.3*8), places=6)
    def test_hand_sum_own_card(self):
        # 2,500 h + 5*300 h, plus 5*(1-0.97^5)*300 h. Cash 50,000 + 5*(1-0.97^5)*10,000
        q = 1-.97**5; e = M.expected("own card as planned", M.LIKELY)
        self.assertAlmostEqual(e["usd"], (4000+5*q*300)*100+50000+5*q*10000, places=4)
    def test_simulation_matches_expectation(self):
        rng = random.Random(5); n = 40000
        for name in ("closed actuator, Chinese maker", "open drive, nothing prepared", "own card as planned"):
            s = [M.simulate(name, rng, M.LIKELY) for _ in range(n)]; e = M.expected(name, M.LIKELY); base, cash, _ = M.terms(name, M.LIKELY)
            fixed = base*M.LIKELY["rate"]+cash
            self.assertLess(abs(sum(x[0] for x in s)/n-fixed-e["event_usd"]), .03*e["event_usd"], name)
            self.assertLess(abs(sum(x[2] for x in s)/n-e["weeks"]), .03*e["weeks"], name)
            self.assertLess(abs(sum(x[3] > 0 for x in s)/n-e["loss5"]), .01, name)
    def test_no_events_costs_only_standing_work(self):
        p = dict(M.LIKELY, **{k: 0 for k in ("exit_small", "drop", "brk", "short_buy", "part_eol", "short_part")})
        self.assertEqual(M.expected("open drive, nothing prepared", p)["usd"], 0)
        self.assertEqual(M.expected("own card as planned", p)["usd"], 450000)
    def test_worse_risk_never_costs_less(self):
        for name in M.OPTIONS:
            for k in ("exit_small", "exit_large", "drop", "trade", "part_eol", "short_buy", "short_part", "brk"):
                a, b = M.expected(name, dict(M.LIKELY, **{k: 0})), M.expected(name, dict(M.LIKELY, **{k: .3}))
                self.assertGreaterEqual(b["usd"]+1e-9, a["usd"]); self.assertGreaterEqual(b["weeks"]+1e-9, a["weeks"])
    def test_saved_results_are_current(self):
        for n, v in RES["options"].items():
            self.assertAlmostEqual(v["likely"]["usd"], M.expected(n, M.LIKELY)["usd"], delta=1)
        self.assertEqual(RES["observed_lines"], M.observed())

    def test_interface_break_even(self):
        # closed: 5*9.75%*(42,000-17,000)/100 = 121.9 h. Open: 9.75%*(183,000-5*17,000)/100 = 95.6 h
        self.assertEqual(RES["hours_an_interface_may_cost_over_five_years"], dict(closed_drive=122, open_drive=96))
    def test_lost_open_drive_needs_upkeep(self):
        # Self-build is $21,000 plus 150 h a year to year five. Years 1 to 5: 81, 66, 51, 36 and 21 thousand, but moving costs 42 at most.
        # So 42+42+42+36+21 = $183,000. 9.75% of it, plus five years of 15% * 30 h * $100, is $20,092.50
        self.assertAlmostEqual(M.expected("open drive, nothing prepared", M.LIKELY)["event_usd"], .0975*183000+2250, places=4)
        # With no upkeep the first version's figure returns: 5*9.75%*21,000 + 2,250
        self.assertAlmostEqual(M.expected("open drive, nothing prepared", dict(M.LIKELY, h_orphan=0))["event_usd"], 12487.5, places=4)
        self.assertLessEqual(M.expected("open drive, nothing prepared", dict(M.LIKELY, h_orphan=5000))["event_usd"], M.expected("closed drive, small Western maker", M.LIKELY)["event_usd"])
    def test_same_shortage_hits_both_routes_alike(self):
        self.assertEqual([M.shortage(k, 52, M.LIKELY) for k in ("open drive, nothing prepared", "open drive, 26 weeks of spares", "open drive, 52 weeks of spares", "own card as planned")], [52, 26, 0, 52])
        # buyer given the card's 47.2% yearly chance and 20 weeks: 5*0.4723*20 + 9.75%*(4 years at 16 or 14 weeks) = 47.2 + 7.4
        self.assertAlmostEqual(RES["weeks_blocked_if_buyer_has_the_own_cards_shortages"]["open drive, nothing prepared"], 5*(1-.88**5)*20+.0975*(3*16+2*14), delta=.06)
        # a bought drive's worst gap must reach the lead time quoted for the chip inside it
        lead = max(float(r["lead_weeks"]) for r in M.table(S/"dist.csv") if r["part"] == "STM32G474CEU6" and r["lead_weeks"])
        self.assertGreaterEqual(M.P["wk_short_buy"][2], lead)
    def test_pay_off_scales_spares_with_volume(self):
        # One robot a year needs 12 spares: 12*$120*(1+0.15*5) = $2,520, or $504 for each of its five robots. So robots = (478,253-20,092.5)/(369+504)
        own = M.expected("own card as planned", M.LIKELY)["usd"]; save = 18069.9-17700.9                                                     # architecture/model.json, 24 joints, 100 robots, no joint stops
        self.assertAlmostEqual(M.pay_off("own card as planned", "open drive, 26 weeks of spares", save, M.LIKELY), (own-20092.5)/(save+504), delta=1)
        self.assertAlmostEqual(M.pay_off("own card as planned", "open drive, nothing prepared", save, M.LIKELY), (own-20092.5)/save, delta=1)
        self.assertIsNone(M.pay_off("own card as planned", "open drive, nothing prepared", -100, M.LIKELY))
        self.assertEqual(set(RES["robots_in_five_years_for_own_card_to_pay"]["card_as_costed"].values()), {None})
    def test_saving_is_the_architecture_studys_present_one(self):
        """Missed once: the architecture study corrected its prices and the saved $651 a robot stayed. Now $369."""
        r = json.loads((ROOT/"architecture/model.json").read_text()); x = r["robots"]["24 | 100"]; pay = RES["robots_in_five_years_for_own_card_to_pay"]; lean = pay["lean_card_saving_per_robot"]
        self.assertEqual(lean["likely"], round(x["moteus"]["likely"]-x["custom lean"]["likely"])); self.assertEqual(lean["p5_p50_p95"], x["moteus"]["minus_custom_lean"]); self.assertEqual(lean["chance_moteus_is_cheaper"], x["moteus"]["cheaper_than_custom_lean"])
        self.assertEqual(pay["card_as_costed_saving_per_robot"], round(x["moteus"]["likely"]-x["custom as costed"]["likely"])); self.assertEqual(pay["architecture_share_never_repaid_by_5000_robots"], r["crossover"]["24"]["moteus"]["never_by_5000"])
        # (478,253-20,092.5)/369 = 1,242 robots with no spares on either side
        self.assertAlmostEqual(pay["lean_card_likely_saving"]["neither side holds spares"], (478253-20092.5)/369, delta=2)
    def test_report_pay_off(self):
        t = (ROOT.parents[1]/"docs/independent-commercial/topics/SUPPLY.md").read_text(); pay = RES["robots_in_five_years_for_own_card_to_pay"]; s = pay["lean_card_saving_per_robot"]
        for a, b in {"Neither side holds spares": "neither side holds spares", "Both hold 26 weeks of spares": "both hold 26 weeks", "Only the drive buyer holds 26 weeks": "only the buyer holds 26 weeks"}.items():
            self.assertIn(f"| {a} | {pay['lean_card_likely_saving'][b]:,} | {pay['lean_card_p95_saving'][b]:,} |", t); self.assertIsNone(pay["lean_card_p5_saving"][b])
        self.assertIn(f"likely ${s['likely']} per robot, with a range from a ${-s['p5_p50_p95'][0]:,.0f} loss to a ${s['p5_p50_p95'][2]:,.0f} saving", t)
        self.assertIn(f"{100*pay['architecture_share_never_repaid_by_5000_robots']:.0f}% of draws had not repaid", t)
    def test_report_table(self):
        t = (ROOT.parents[1]/"docs/independent-commercial/topics/SUPPLY.md").read_text()
        rows = {"Open drive, nothing prepared": "open drive, nothing prepared", "**Open drive, 26 weeks of spares**": "open drive, 26 weeks of spares", "**Open drive, 52 weeks of spares**": "open drive, 52 weeks of spares",
            "Open drive, spares, common interface": "open drive, interface and spares", "Same, plus a second accepted drive": "open drive, interface, spares, second drive",
            "Closed drive, small maker": "closed drive, small Western maker", "Closed drive, large maker": "closed drive, large maker",
            "Chinese actuator with motor inside": "closed actuator, Chinese maker", "Own card as planned": "own card as planned", "Own card, alternates laid out, spares": "own card, alternates and spares"}
        for a, b in rows.items():
            c = [x.strip(" *") for x in next(l for l in t.splitlines() if l.startswith("| "+a+" |")).split("|")[2:8]]; v = RES["options"][b]
            n = [float(x.replace(",", "")) for x in re.findall(r"[\d,]+", " ".join(c))]; lo, mid, hi = v["usd_p5_p50_p95"]
            want = (mid, lo, hi, v["hours_p5_p50_p95"][1], v["first_drive_p5_p50_p95"][1], v["mean_weeks"], v["weeks_blocked_by_one_52_week_shortage"]); self.assertEqual(len(n), len(want), a)
            for got, w, tol in zip(n, want, (501, 501, 501, 51, 1, .6, .6)): self.assertLess(abs(got-w), tol, (a, got, w))

class Sources(unittest.TestCase):
    facts = M.table(S/"facts.csv"); rec = {r["id"]: r for r in json.loads((S/"receipts.json").read_text())}
    def test_quotes(self):
        seen = 0
        for f in self.facts:
            if not f["quote"]: continue
            self.assertEqual(self.rec[f["source"]]["status"], 200, f["source"])
            raw = ROOT/"data/raw/supply"/self.rec[f["source"]]["file"]
            if not raw.exists(): continue
            t = " ".join(p.read_text(errors="replace") for p in (pathlib.Path(str(raw)+".txt"), raw) if p.exists())
            self.assertIn(re.sub(r"\s+", "", f["quote"]).lower(), re.sub(r"\s+", "", t).lower(), f); seen += 1
        if not seen: self.skipTest("raw copies are not in git. Run studies/supply/fetch.py")
    def test_forum_quotes_name_the_speaker(self):
        """The first version credited a visitor's post to ST staff."""
        for f in self.facts:
            if "community." not in self.rec.get(f["source"], {}).get("url", ""): continue
            self.assertTrue(f["speaker"], f)
            if not f["speaker"].startswith("ST "): self.assertIn("unverified forum post", f["label"])
            p = ROOT/"data/raw/supply"/(self.rec[f["source"]]["file"]+".txt")
            if p.exists(): t = p.read_text(); i = t.index(f["quote"]); self.assertIn(f["speaker"], t[i-80:i])
        self.assertNotRegex((ROOT.parents[1]/"docs/independent-commercial/topics/SUPPLY.md").read_text(), "ST staff (said|wrote|confirmed)")
    def test_processor_lead_times_are_reported(self):
        q = [f["quote"] for f in self.facts if f["source"] == "fusion-oct"]
        self.assertIn("STMicroelectronics is quoting 52+ weeks on MCUs", q); self.assertIn("MCUs at 40+ weeks", q)
    def test_a_line_still_on_sale_has_not_ended(self):
        rows = json.loads((S/"history.json").read_text())["rows"]; names = {"ODrive v3.6": "odrive-v3.6", "CubeMars AK80-9": "cubemars-ak80-9"}
        for r in M.table(S/"lines.csv"):
            if r["line"] not in names: continue
            seen = max(x["date"] for x in rows if x["product"] == names[r["line"]] and x["stock"] in ("InStock", "mixed"))
            self.assertEqual(seen[:7], r["last_seen_on_sale"]); self.assertGreater(seen, r["event_date"]); self.assertNotEqual(r["event_kind"], "sales end")
    def test_stock_sample_is_thin_in_2026(self):
        s = M.stock_seen(); self.assertEqual(s, RES["moteus_stock_pages"]); self.assertEqual((s["copies"], s["in_stock"], s["copies_2026"]), (33, 33, 5)); self.assertEqual(s["products_2026"], ["moteus-n1", "moteus-r4.11"])
    def test_absence_claim(self):
        p = ROOT/"data/raw/supply/1260h/source.html.txt"
        if not p.exists(): self.skipTest("raw copy absent")
        t = p.read_text().lower(); self.assertIn("unitree", t); self.assertNotIn("gowin", t)
    def test_unquoted_facts_say_why(self):
        for f in self.facts:
            if not f["quote"]: self.assertRegex(f["label"]+f["source"], "index|not stored|counted|unknown|vendor.lock|1260h")
    def test_page_reader(self):
        self.assertEqual(H.parse(b'<meta property="og:price:amount" content="1,084.00"><meta property="og:price:currency" content="USD"> "availability":"http://schema.org/OutOfStock"'), (1084.0, "USD", "OutOfStock"))
        self.assertEqual(H.parse(b"nothing"), (None, None, None))
    def test_shared_chips(self):
        if not (ROOT/"vendor/moteus/hw").exists(): self.skipTest("vendor source absent")
        d = {"moteus-c1": "c1", "moteus-r4.x": "controller", "moteus-n1": "n1", "moteus-r5": "r5", "moteus-x1": "x1"}
        for r in M.table(S/"shared_parts.csv"):
            if r["board"] not in d: continue
            t = "".join(pathlib.Path(p).read_text(errors="replace") for p in glob.glob(str(ROOT/"vendor/moteus/hw"/d[r["board"]]/"*.*sch")))
            self.assertIn(r["controller chip"], t, r); self.assertIn(r["gate driver"], t, r)

if __name__ == "__main__": unittest.main()
