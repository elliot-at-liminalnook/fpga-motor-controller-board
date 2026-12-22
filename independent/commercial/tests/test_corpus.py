"""Checks for the merged project evidence.

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_corpus
"""
import copy
import re
import unittest

from independent.commercial.studies.corpus import corpus as c

REPORT = c.ROOT / "docs/independent-commercial/PROJECT-EVIDENCE.md"


class Corpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items, cls.review = c.load("items.json"), c.load("review.json")
        cls.pin = cls.review["pins"]["primary"]
        cls.ids = {i["id"] for i in cls.items}

    def test_every_quotation_is_in_its_note(self):
        self.assertEqual(c.missing(c.quoted(self.items), self.pin), [])
        self.assertEqual(c.missing(c.sources(self.review), self.pin), [])

    def test_planted_false_quotations_are_caught(self):
        real = next(i for i in self.items if i["id"] == "04-00")
        self.assertIn("None of the 48", real["quote"])
        planted = [
            ("number", real["file"], real["quote"].replace("48", "47")),
            ("file", "docs/rev-c/force/COMMON.md", real["quote"]),
            ("absent", "docs/rev-c/NOT-A-NOTE.md", real["quote"]),
            ("empty", real["file"], " "),
        ]
        self.assertEqual(c.missing(planted, self.pin), planted)
        wrapped = [("wrap", real["file"], real["quote"].replace(" ", "\n  "))]
        self.assertEqual(c.missing(wrapped, self.pin), [])

    def test_ten_items_need_the_later_pin(self):
        early = {r[0] for r in c.missing(c.quoted(self.items), self.review["pins"]["earlier"])}
        self.assertEqual(early, {"09-05", "09-06", "09-27", "09-28", "09-29",
                                 "10-14", "10-17", "10-25", "10-26", "10-27"})

    def test_derived_fields_and_totals_are_current(self):
        again = c.annotate(copy.deepcopy(self.items), self.review)
        self.assertEqual(again, self.items)
        self.assertEqual(c.count(self.items, self.review), c.load("counts.json"))

    def test_ids_and_groups(self):
        self.assertEqual(len(self.ids), len(self.items))
        members = [m for g in self.review["duplicate_groups"] for m in g]
        self.assertEqual(len(members), len(set(members)))
        self.assertTrue(set(members) <= self.ids)
        used = [x for row in self.review["corrections"] for x in row["items"]]
        used += [x for row in self.review["contradictions"] for x in row["a_items"] + row["b_items"]]
        self.assertTrue(set(used) <= self.ids)

    def test_every_superseded_item_is_resolved(self):
        noted = {i["id"] for i in self.items if i.get("superseded_by")}
        self.assertTrue(noted)
        self.assertEqual(noted - set(self.review["resolutions"]), set())

    def test_report_matches_the_data(self):
        text = REPORT.read_text()
        self.assertEqual(set(re.findall(r"\b\d\d-\d\d\b", text)) - self.ids, set())
        named = set(re.findall(r"^\| (C\d+) \|", text, re.M))
        self.assertEqual(named, {r["id"] for r in self.review["corrections"]})
        self.assertEqual(self.unknown_numbers(text), ["0.0098"])   # newtons in one gram-force
        self.assertEqual(self.unknown_numbers("It rose to 77.77 gf in 1,234 trials."), ["1234", "77.77"])

    def test_later_work_still_says_what_we_quote(self):
        """The later findings live in our own documents, which change. A stale quotation must fail here."""
        flat = lambda s: " ".join(s.split())
        rows = self.review["later"]["sources"]; self.assertGreaterEqual(len(rows), 5)
        for r in rows:
            with self.subTest(r["quote"]): self.assertIn(flat(r["quote"]), flat((c.ROOT / r["file"]).read_text()))

    def test_two_wrong_decisions_stay_corrected(self):
        """CLOCK.md: the detector switched off at about 19.1 us, long before a 147 us heartbeat. RESULT.md fixes no boost duration."""
        by = {r["id"]: r["problem"] for r in self.review["corrections"]}
        self.assertNotIn("existing 147", by["C10"]); self.assertIn("19 µs", by["C10"])
        self.assertNotIn("misses its own targets", by["C18"])

    def unknown_numbers(self, text):
        """Numbers of three or more digits, or with a decimal point, that no tracked file holds."""
        find = lambda s: set(re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d),(?=\d{3})", "", s)))
        body = re.sub(r"`[^`]*`|\]\([^)]*\)|\b\d\d-\d\d\b", " ", text)
        known = find(" ".join((c.HERE / n).read_text() for n in ("items.json", "review.json", "counts.json")))
        return sorted(n for n in find(body) - known if "." in n or len(n) >= 3)


if __name__ == "__main__":
    unittest.main()
