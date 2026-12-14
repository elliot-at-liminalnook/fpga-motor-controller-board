# Independent checks apply to the board and the extracted files

**The [motor comparison](MOTOR.md) reproduces a timing risk.** Doubling the modeled delay to 100 µs causes all nine heavy response cases to miss the target. The [support interlock tests](MUTATION.md) detect 244 injected changes. A separate proof accounts for the 11 remaining changes.

**A second calculation can expose an error in our model.** Agreement still depends on the copper, material values, contacts and loads we supplied. The [primary checks](../fields/README.md) remain mandatory. The [gate voltage problem](../fields/SWITCH-HOLD.md) remains open.

The [run plan](../../../REV-B-PLAN.md#independent-checks-now-lead-steps-5-and-6) prioritizes KiPI, KiCad Thermal Sim and kicad-fab-check, followed by kisi, PyPEEC and PCB Thermal Lab. The [additional scope](../../../REV-B-PLAN.md#add-the-first-board-risk-checks-to-the-same-run) adds seven checks for first-board risks. Only local, isolated runs count as evidence. Report each comparison as pass, disagreement, failed execution, unsupported or skipped. A stale result is skipped. Each pass applies only to the stated scope.

The [10 MHz switching loop](LOOP.md) uses PyPEEC magnetic integrals and a separate mesh. The [three-dimensional heat calculation](VOLUME.md) uses PCB Thermal Lab, Gmsh and Elmer on the hot B-U switch pair.

The [independent signal study](SI.md) compares controlled lines and actual pad transitions, and flags potential coupling at clock, current and thermal inputs.

[The two heating models](THERMAL.md) flag overheating at 30 A per motor with both cooling options. They disagree about warm-up. This blocks timing claims.

[The CadQuery fit check](CLEARANCE.md) caught a panel collision at the Ethernet jack. Run it after the [package checks](../qualification/README.md). It exports and reopens a fitted STEP model for space planning.

[The footprint check](ORIENTATION.md) found the Ethernet connector hole spacing and four kinds of solder or contact geometry to review. It covers all custom footprints.

Two circuit solvers [reproduced the voltage spikes and fault input problem](XYCE.md). Six [FPGA proofs](FORMAL.md) cover command exclusion, vetoes, restart, expiry, support and recorder isolation.

The [sensitivity study](SENSITIVITY.md) ranks the biggest uncertainties in fault delay, temperature and motor control. A one-sample delay and the sensor's distance from the switch both matter.

The [first trial ZIP](FAB.md) matched every exported layer. Always test the final ZIP separately.

## Run locally

From the repository root use `board/rev-b/independent/run.sh --archive /absolute/path/to/the-B-package.zip`. Run one check by adding `feed`, `thermal`, `fab`, `xyce`, `formal`, `orientation`, `sensitivity`, `si`, `loop`, `volume`, `clearance`, `motor` or `mutation`. Use `--report` to validate the last evidence without running solvers. `--summary` prints the coverage that [the normal verification](../../../docs/rev-b/check.py) also reports. Full runs and readback return a failing status unless every selected case passed. The normal documentation checks do not certify a board.

Find the local report in `board/rev-b/out/independent/results/SUMMARY.md`. Each adjacent JSON file includes the full input and evidence hashes. A new run first retires the previous result. Interrupted work, missing tools, modified source, changed evidence and mismatched boards cannot retain a pass. Keep raw run directories in place for local readback.

### Dependencies and credit

[Source pins](sources.json) include upstream URLs, authors, licenses, archive notices, commit IDs and worktree digests. We matched the HTTPS Git remote, GitHub commit and tree, verified object integrity with Git and hashed the checked-out files. The per-project `github_verification` entries distinguish verified commits from unsigned commits. Hashes identify their bytes without proving a signer. Keep dependency downloads separate from offline checks.

Run `python3 -B board/rev-b/independent/provenance.py --fetch` to fetch missing pinned commits. Omitting `--fetch` only verifies. The tools run in private Linux mount and network namespaces under Bubblewrap. We expose system tools, verified libraries, adapter code, the named inputs and one scratch directory. No plugin manager, package setup hook or upstream dependency installer runs. The adapter uses a private Python 3.14 environment with the system numerical libraries and [verified geometry packages](../geometry_env.sh).

For [the feed comparison](DC.md) use `bash board/rev-b/independent/prepare-dc.sh --fetch` to provision the [pinned headers](headers.txt). Arch packages must pass SHA-256 and gpgv checks against the specified packager fingerprints and local trust store. Only headers are extracted. We compile our own [triangulation adapter](cdt.cpp) locally with GCC, Boost, Eigen, CGAL, GMP and MPFR. Do not ship the local binaries. No third-party project source is vendored here.

The local analysis uses [KiPI by Drew Maatman](https://github.com/drewsum/KiPI) under GPL-3.0-or-later, [KiCad Thermal Sim by PoeAlex](https://github.com/PoeAlex/KiCad_Thermal_Sim) under MIT, [kicad-fab-check by Creopus AI Private Limited](https://github.com/creopus/kicad-fab-check) under Apache-2.0, [kisi by David Riehl and contributors](https://github.com/riehlies/kisi) under GPL-3.0-only, [PyPEEC by Thomas Guillod](https://github.com/otvam/pypeec) under MPL-2.0 and [PCB Thermal Lab by Gerhard Malberg](https://github.com/gerhardmalberg/pcb-thermal-lab) under Apache-2.0. See [Guillod and Sullivan's paper](https://doi.org/10.21105/joss.06644) for PyPEEC. Preserve upstream LICENSE, LICENSE.txt, NOTICE and CITATION.cff where present. A pin alone supplies no result.

The same [source record](sources.json) credits the additional tools and hashes their notices.

- [Xyce](https://github.com/Xyce/Xyce) by National Technology & Engineering Solutions of Sandia, LLC and contributors, GPL-3.0-or-later. The [signed runtime](xyce-runtime.json) uses the open-source serial release. The local deck translator is described in [the comparison](XYCE.md).
- [SymbiYosys](https://github.com/YosysHQ/sby) by Claire Xenia Wolf and YosysHQ contributors, ISC. See [the proof harnesses and ABC launch change](FORMAL.md).
- [KiCad Chirality](https://github.com/rune-lynx/kicad-chirality) by Keith and Rune Lynx Claude, Apache-2.0.
- [SALib](https://github.com/SALib/SALib) by Takuya Iwanaga, Will Usher, Jon Herman and contributors, MIT. Keep CITATIONS.rst.
- [CadQuery](https://github.com/CadQuery/cadquery) by CadQuery contributors, Apache-2.0. Keep CITATION.cff.
- [motulator](https://github.com/Aalto-Electric-Drives/motulator) by Aalto Electric Drives, MIT.
- [MCY](https://github.com/YosysHQ/mcy) by Claire Xenia Wolf and contributors, ISC. Keep COPYING for both YosysHQ tools.

From the repository root, run these additional setup steps only when the local cache is absent. [Arch runtime verification](arch_runtime.py) checks the pinned packager signatures and hashes. [Nix runtime verification](nix_runtime.py) checks the official [Nix binary cache key](https://nix.dev/manual/nix/2.30/command-ref/conf-file.html), signed archive hashes and the canonical installed tree. These installs remain local to the ignored B output directory.

```sh
cd board/rev-b/independent
python3 -B arch_runtime.py --fetch
python3 -B arch_runtime.py --fetch node-packages.txt
python3 -B kisi_runtime.py --fetch
python3 -B tests_si.py
python3 -B nix_runtime.py --fetch xyce-runtime.json
python3 -B tests_extended.py
python3 -B nix_runtime.py --fetch volume-runtime.json
python3 -B arch_runtime.py --fetch peec-packages.txt
python3 -B python_runtime.py --fetch peec-wheels.json
(
  source ../geometry_env.sh
  python3 -B -m unittest tests_volume tests_peec tests_drawings
)
```
