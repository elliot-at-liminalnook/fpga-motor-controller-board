"""Shared by the tests: where things are, and a PASS / FAIL line counter. Each test_*.py runs alone:
    python3 host/tests/test_registers.py       (exit status 1 if anything failed)
"""
import pathlib
import sys

sys.dont_write_bytecode = True          # the tests import files from sim/ and fpga/: leave nothing behind there

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))


class Report:
    def __init__(self, title):
        self.failed, self.count = 0, 0
        print(title)

    def __call__(self, passed, text):
        self.count += 1
        self.failed += not passed
        print(f"  {'PASS' if passed else 'FAIL'}  {text}")
        return bool(passed)

    def raises(self, kind, call, text):
        """PASS if call() raises `kind`."""
        try:
            call()
        except kind as e:
            return self(True, f"{text} (refused: {str(e)[:70]})")
        except Exception as e:                                   # the wrong kind of refusal is a failure too
            return self(False, f"{text}: raised {type(e).__name__}: {e}")
        return self(False, f"{text}: NOT refused")

    def finish(self, not_covered=""):
        if not_covered:
            print("NOT covered: " + not_covered)
        print(f"{self.count - self.failed} of {self.count} checks passed")
        sys.exit(1 if self.failed else 0)
