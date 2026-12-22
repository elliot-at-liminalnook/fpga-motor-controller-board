"""Faults, healthy work and scores. The same lists go to every drive, unchanged. SPDX-License-Identifier: MIT

faults.py: the fault list.  work.py: healthy work.  play.py: strikes one fault in one run.  scoring.py: distances, layers, false stops.  report.py: the one command.
level1.py: more faults inside the level 1 drive. A fault or a job never names a drive. A part that cannot do a fault raises KeyError, which counts as "not tested", never as "passed"."""
from .faults import CASES, FAULTS, KINDS                           # noqa: F401
from .scoring import score, tally                                  # noqa: F401
from .work import JOBS, WORK                                       # noqa: F401
