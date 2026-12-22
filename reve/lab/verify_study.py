"""Rebuild native test dependencies and check the tracked Revision E study offline."""
import argparse
import unittest

from ..baseline import git, ROOT
from . import (atlas, compile, couple, emf, expanded, forecast, moving, orient,
               readback, regulation, replay, short_select, sidecar, slots,
               substep, terminal, wire)
from .records import check

# A checkout does not redistribute the manufacturer's web page or board XML.
EXTERNAL = {
    "reve.tests.test_catalog.Sourcing.test_unit_corruption",
    "reve.tests.test_n1.PinChecks.test_received_board_adding_an_external_pad_changes_conclusion",
}


def prepare():
    """Use the same host-only builders as the experiments. Always replace stale binaries."""
    for module in (wire, slots, terminal, couple, replay, emf, orient,
                   forecast, regulation, substep, sidecar):
        print("Building", module.__name__, flush=True)
        module.library()
    moving.compile_track()
    short_select.build()
    compile.build("short_unit", ["reve/lab/short_unit.c"], c=True, shared=True)
    compile.build("expanded", [expanded.FILE], c=True, shared=True)


def run(local=False):
    check(ROOT.samefile("."), "Run from the project root")
    readback.validate(local=local)
    atlas.run()
    prepare()
    paths = git("ls-files", "-z", "--", "reve/tests/test_*.py").decode().split("\0")
    names = [p[:-3].replace("/", ".") for p in paths if p]
    check(len(names) >= 133, "Expected at least the 133 Revision E test modules")
    tests = unittest.defaultTestLoader.loadTestsFromNames(names)
    expected = tests.countTestCases()
    check(expected >= 550, "Missing Revision E tests")
    print("Running", expected, "tracked tests from", len(names), "modules", flush=True)
    result = unittest.TextTestRunner().run(tests)
    for case, reason in result.skipped:
        print("SKIPPED", case.id(), reason)
    check(result.wasSuccessful() and not result.expectedFailures, "Unresolved test failure")
    allowed = set() if local else EXTERNAL
    check(result.testsRun == expected and all(c.id() in allowed for c, _ in result.skipped),
          "Skipped a required check")
    print(result.testsRun - len(result.skipped), "passed,", len(result.skipped),
          "external checks skipped. No physical qualification.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="require local originals and zero skips")
    run(**vars(parser.parse_args()))
