#!/usr/bin/env python3
"""The stall's small boards through the ordinary case runner (cases.py's run): the router routes, lays the tracks,
and KiCad's own rule check looks at the board. A case passes when every net is on the board within its rounds and
KiCad finds nothing unconnected and no copper error. For a board with no hand answer that pass is the proof that
an answer exists.

    python3 run_stall.py <router directory> [case ...]        (no names: the six of SIX below)

The router directory is tools/router or a copy of it. Two things differ from cases.py's own run, and both are said
here because they make the check HARDER to pass by luck, not easier: the negotiation gets exactly the case's rounds
(120) with no early stop for lack of progress (cases.py stops after 15 such rounds, which is how a stall hides), and
packing during the run is off (the board's stall happens without it too; see tools/router/README.md).
"""
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, str(HERE))
import cases            # noqa: E402  (the router directory's)
import negotiate        # noqa: E402
import cases_stall      # noqa: E402

# Boards that fit (the router with HISTORY_SPREAD = 1.0 lays every net and KiCad passes the result) and that the
# router as it stood on 2026-12-10 left in conflict after 120 rounds.
SIX = ["scatter_44_2", "scatter_48_1", "scatter_48_2", "scatter_48_3", "scatter_48_5", "scatter_52_4"]


def main():
    names = sys.argv[2:] or SIX
    cases.CASES.update(cases_stall.CASES)
    real = negotiate.Negotiator.run

    def run(self, nets, **k):
        k.update(patience=None, pack=False)
        k["rounds"] = k["rounds"] - 40                       # (cases.py adds 40 to a case's rounds; here: exactly the case's)
        return real(self, nets, **k)
    negotiate.Negotiator.run = run
    work = Path(tempfile.mkdtemp(prefix="stall-cases-", dir=os.environ.get("TMPDIR")))
    print(f"Stall cases, router in {sys.argv[1]}; HISTORY_SPREAD = {getattr(negotiate, 'HISTORY_SPREAD', 'not in this router (the cell alone)')}")
    began = time.time()
    verdicts = [cases.run(name, work) for name in names]
    print(f"        {verdicts.count('PASS')} of {len(verdicts)} pass, {verdicts.count('FAIL')} fail, {time.time() - began:.0f} s; boards in {work}")
    sys.stdout.flush()
    os._exit(0 if all(v == "PASS" for v in verdicts) else 1)


if __name__ == "__main__":
    main()
