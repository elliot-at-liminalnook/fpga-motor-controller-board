# SPDX-License-Identifier: MIT
"""Runs market/check.py, which nothing in bin/check ran before, and ties MARKET.md to the reset-stop result."""
import importlib.util, io, json, sys, unittest
from contextlib import redirect_stdout
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]; M = ROOT / "market"; DOCS = ROOT.parents[1] / "docs/independent-commercial"


class Market(unittest.TestCase):
    @unittest.skipUnless((ROOT / "data/raw/market").is_dir(), "raw copies are not in git. Run market/fetch.py")
    def test_every_cell_has_its_support(self):
        """Quotes, hashes, certificates, schematic traces, hand sums and planted faults. All of it lives in market/check.py."""
        sys.path.insert(0, str(M))
        try: s = importlib.util.spec_from_file_location("market_check", M / "check.py"); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
        finally: sys.path.remove(str(M))
        out = io.StringIO()
        with redirect_stdout(out): bad = c.main()
        self.assertFalse(bad, out.getvalue())

    def test_report_counts(self):
        rows = json.loads((M / "market.json").read_text()); rows = rows if isinstance(rows, list) else rows["items"]; cells = [c for r in rows for c in r["cells"].values()]; t = (DOCS / "MARKET.md").read_text()
        self.assertIn(f"The table has {len(rows)} products and 13 fields each. **{sum(c['label'] == 'unknown' for c in cells)} of {len(cells)} cells", t)
        self.assertIn(f"{sum(c.get('seen') == 'stored copy' for c in cells)} cells carry a quote", t)

    def test_reset_time_is_the_reset_studys_present_one(self):
        """This page said 18 us after the reset study had moved to 15, or 61 at worst. RESETSTOP.md: gates empty at 14.9 us typical, 61.4 us slow and leaky."""
        row, = [l for l in (DOCS / "topics/RESETSTOP.md").read_text().splitlines() if l.startswith("| Transistor gates empty |")]; v = [float(x.strip(" *µs")) for x in row.strip("|").split("|")[1:]]
        for p in ("MARKET.md", "CLAIMS.md", "PROJECT-EVIDENCE.md"): t = (DOCS / p).read_text(); self.assertIn(f"about {v[0]:.0f} µs, or {v[3]:.0f} µs with the worst leakage", t, p); self.assertNotIn("18 µs", t, p)


if __name__ == "__main__": unittest.main()
