# Independent checks apply to the board and the extracted files

**A second calculation can expose an error in our model.** Agreement still depends on the copper, material values, contacts and loads we supplied. The [primary checks](../fields/README.md) remain mandatory. The [gate voltage problem](../fields/SWITCH-HOLD.md) remains open.

The [run plan](../../../REV-B-PLAN.md#independent-checks-now-lead-steps-5-and-6) prioritizes KiPI, KiCad Thermal Sim and kicad-fab-check, followed by kisi, PyPEEC and PCB Thermal Lab. The [additional scope](../../../REV-B-PLAN.md#add-the-first-board-risk-checks-to-the-same-run) adds seven checks for first-board risks. Only local, isolated runs count as evidence. Report each comparison as pass, disagreement, failed execution, unsupported or skipped. A stale result is skipped. Each pass applies only to the stated scope.

[The two heating models](THERMAL.md) flag overheating at 30 A per motor with both cooling options. They disagree about warm-up. This blocks timing claims.

The [first trial ZIP](FAB.md) matched every exported layer. Always test the final ZIP separately.

## Run locally

From the repository root use `board/rev-b/independent/run.sh --archive /absolute/path/to/the-B-package.zip`. Run one check by adding `feed`, `thermal`, `fab`, `si`, `loop` or `volume`. Use `--report` to validate the last evidence without running solvers. `--summary` prints the coverage that [the normal verification](../../../docs/rev-b/check.py) also reports. Full runs and readback return a failing status unless every selected case passed. The normal documentation checks do not certify a board.

Find the local report in `board/rev-b/out/independent/results/SUMMARY.md`. Each adjacent JSON file includes the full input and evidence hashes. A new run first retires the previous result. Interrupted work, missing tools, modified source, changed evidence and mismatched boards cannot retain a pass. Keep raw run directories in place for local readback.

### Dependencies and credit

[Source pins](sources.json) include upstream URLs, authors, licenses, archive notices, commit IDs and worktree digests. We matched the HTTPS Git remote, GitHub commit and tree, verified object integrity with Git and hashed the checked-out files. GitHub reported verified commits for KiPI, kicad-fab-check and kisi. The other three commits were unsigned. Hashes identify their bytes without proving a signer. Keep dependency downloads separate from offline checks.

Run `python3 -B board/rev-b/independent/provenance.py --fetch` to fetch missing pinned commits. Omitting `--fetch` only verifies. The tools run in private Linux mount and network namespaces under Bubblewrap. We expose system tools, verified libraries, adapter code, the named inputs and one scratch directory. No plugin manager, package setup hook or upstream dependency installer runs. The adapter uses a private Python 3.14 environment with the system numerical libraries and [verified geometry packages](../geometry_env.sh).

For [the feed comparison](DC.md) use `bash board/rev-b/independent/prepare-dc.sh --fetch` to provision the [pinned headers](headers.txt). Arch packages must pass SHA-256 and gpgv checks against the specified packager fingerprints and local trust store. Only headers are extracted. We compile our own [triangulation adapter](cdt.cpp) locally with GCC, Boost, Eigen, CGAL, GMP and MPFR. Do not ship the local binaries. No third-party project source is vendored here.

The local analysis uses [KiPI by Drew Maatman](https://github.com/drewsum/KiPI) under GPL-3.0-or-later, [KiCad Thermal Sim by PoeAlex](https://github.com/PoeAlex/KiCad_Thermal_Sim) under MIT, [kicad-fab-check by Creopus AI Private Limited](https://github.com/creopus/kicad-fab-check) under Apache-2.0, [kisi by David Riehl and contributors](https://github.com/riehlies/kisi) under GPL-3.0-only, [PyPEEC by Thomas Guillod](https://github.com/otvam/pypeec) under MPL-2.0 and [PCB Thermal Lab by Gerhard Malberg](https://github.com/gerhardmalberg/pcb-thermal-lab) under Apache-2.0. See [Guillod and Sullivan's paper](https://doi.org/10.21105/joss.06644) for PyPEEC. Preserve upstream LICENSE, LICENSE.txt, NOTICE and CITATION.cff where present. A pin alone supplies no result.
