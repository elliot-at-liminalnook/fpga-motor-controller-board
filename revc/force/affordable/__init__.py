"""Affordable single-hinge actuation research. No device I/O."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DOC = ROOT / "docs/rev-c/force/affordable"
OUT = ROOT / "revc/out/affordable"
EVIDENCE = HERE / "evidence"
PRECISION = "a5fefe5b8352ef244b5c63327cc467e4335c1217"
GF = 0.00980665
