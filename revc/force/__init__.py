"""Offline precision force study. Keep original design fixtures untouched."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "revc/out/force"
EVIDENCE = HERE / "evidence"
DOC = ROOT / "docs/rev-c/force"
C_INPUT = "e33eba855e7ae453f21943923248a005e11f2fbf"
GF = .00980665  # newtons per gram-force under standard gravity
