"""The study must never depend on changing the comparison."""
import unittest
from reve.baseline import unexpected


class BaselineTests(unittest.TestCase):
    def test_frozen_files(self):
        bad = ["docs/rev-d/COMMERCIAL.md", "revc/m4/step.c", "REV-D-PLAN.md",
               "board/dual/out/a", "Makefile", "fpga/new", "reve-old/check", "tools/foo",
               "docs/rev-e-danger", "site-old/a", "docs/site/a", "docs/reference/README.md", "LICENSE"]
        new = ["reve/test.py", "docs/rev-e/TEST.md", "site/worker.js", "STATUS.md", "REV-E-PLAN.md"]
        self.assertEqual(unexpected(bad+new), sorted(bad))
