#!/usr/bin/env python3
"""Runs every test_*.py here, one after another, and says which failed. Exit status 1 if any did.
case_*.py files are not run: each is a failure kept as a case, expected to fail until its cause is fixed.

usage: run_all.py [--no-verilog]        (--no-verilog leaves out test_verilog.py, which needs Verilator and a minute)
"""
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
tests = sorted(p for p in here.glob("test_*.py") if not ("--no-verilog" in sys.argv and p.name == "test_verilog.py"))
failed = []
for test in tests:
    print(f"==== {test.name}", flush=True)
    if subprocess.run([sys.executable, str(test)]).returncode != 0:
        failed.append(test.name)
print(f"==== {len(tests) - len(failed)} of {len(tests)} test files passed" + (f"; FAILED: {', '.join(failed)}" if failed else ""))
sys.exit(1 if failed else 0)
