# Reproduce A without changing it

Revision A is a **held engineering reference**. No build step or file integrity check is a release. Keep the local archive, source and logs independently.

| Item | Identifier |
|---|---|
| Integrated A tests | `93bbe87fdc8231ab4680e08cffbf4c311b82aed2` |
| Review export commit | `d4bed7c80af0bb3f086ff750c94e71110c54fe80` |
| R board SHA-256 | `9b7f66844be376359849adf430da5ff60fb5f60491509761838cba37cc753f00` |
| Local archive | `board/dual/out/RevA-HOLD-2026-12-12.zip`, excluded by git |
| Archive SHA-256 | `ab15c812790cbc1112ab6d2fff9019335a946e40cc574c7a251b56d74d21ab68` |

The two commits differ only in documentation. Retain both in Git. An isolated export avoids placing generated files in this tree. From a trusted full clone with local prerequisites, for example

```sh
set -eu
tmp=$(mktemp -d)
git archive d4bed7c80af0bb3f086ff750c94e71110c54fe80 | tar -xf - -C "$tmp"
ln -s "$PWD/docs/datasheets" "$tmp/docs/datasheets"
(cd "$tmp" && python3 board/dual/check.py)
```

Use the tool versions in the old README at that commit and [FPGA notes](../../fpga/dual/README.md). Check the actual tool paths. For the exact regression export 93bbe87 instead. Supply a lawfully obtained [manual matching the SHA-256](../reference/vesc6_mkvi_manual/verify.py) at its stated path for the later OCR test. Do not commit the manual or manufacturer PDFs. Run `make check` in that scratch directory. It stops at the first failure. The original package includes evidence/runSuite.py and instructions for running all remaining commands independently on an inspected export. Use its evidence/regression-C/plan.json, results.jsonl and logs as comparison. Do not run unknown archived scripts just because a checksum matches.

For the local ZIP, compare the digest above and the 2,292 file digests with [the planning check](../../VERIFICATION.md). After extracting to a new folder, from RevA-HOLD run

```sh
sha256sum -c SHA256SUMS --quiet
python3 -B source/board/dual/review_package.py .
python3 -B source/board/dual/regression_report.py evidence/regression-C source | diff - evidence/regression-C/INDEX.md
```

This verifies the stored archive, not byte-identical regeneration. Dates, proprietary source data, numerical solvers, package layouts, tool versions and input libraries matter. The ZIP is local and is not recovered by a Git clone. Preserve it separately. For rebuilding held outputs see [CAM](../../board/dual/CAM.md), [geometry](../../board/dual/fields/README.md), [plan](../../board/dual/REV-A-PLAN.md) and [review script](../../board/dual/review_package.py). Always use a fresh staging destination. Never mix B materials into A.

## Baseline spot check during planning

Clean git archive d4bed7c with local datasheet directory. [Host](../../host/tests/run_all.py) 5/5 test files exited zero, [DC analytical fixtures](../../board/dual/fields/test_dc.py) and [power entry](../../board/dual/test_power_entry.py) exited zero. [Dual design check](../../board/dual/check.py) returned zero with 113 layout passes, six open and seven planted passes. [Historical winding fixture](../../sim/05_motor_plant/dual.py) returned 1 as expected, 76.034 A vs 75.944 A.

## V10 repeat at fdaf0e5cb79517ea21621ca54b28a88cdb3025c5

The [110-command comparison](regression.csv) records both exit statuses, invocation method, elapsed seconds and log hashes. The command lists matched exactly. The export was isolated from Revision B engineering changes. The repeat ran from December 12 at 17:50 until 22:28 Eastern with interruptions at commands 23 and 95 and a user pause. Durations include time stopped. The same [nine commands](../../board/dual/REGRESSION.md) returned nonzero as before. All 101 others exited zero. **The combined run is incomplete.** Only the first 22 completed under make. The other 88 were executed independently after verifying previous log hashes. Check 23 returned Python exit 1 instead of the original make exit 2 and reproduced 12 failed assertions.

The A build reported 114.7 MHz for the required 36 MHz clock and 276.2 MHz for 50 MHz. These results apply only to that design and its timing checks. The local board/rev-b/out/regression/INDEX.md links the logs verified with board/dual/regression_report.py. No acceptance limit was changed.
