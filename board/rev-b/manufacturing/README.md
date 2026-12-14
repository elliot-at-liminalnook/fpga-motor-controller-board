# Review the two held archives together

**Keep both local.** Use the [current handover](../HANDOVER.md) to identify the board. The outer ZIP preserves the review. It contains the original manufacturing ZIP byte for byte. Neither file authorizes a build, a purchase or powered testing.

| Location | What to review |
|---|---|
| `out/checkpoint/RevB-H-checkpoint-HOLD-….zip` | Start at `READ-ME-FIRST.md`. Look up each component under `qualification/index.html`. Follow the 13 tool results in `independent/SUMMARY.md` to their individual cases and limits. |
| `out/manufacturing/RevB-H-manufacturing-review-HOLD-….zip` | Extract separately. Read the design files, component and position lists, assembly drawings and process assumptions. Its checksum must equal the inner file recorded in `CHECKPOINT.json`. |

The [checkpoint builder](checkpoint.py) verifies the same PCB and ZIP across both reports. It regenerates the per-part checks and requires a successful independent comparison of the extracted artwork. Other studies can fail with a recorded outcome. Missing files and stale results stop the bundle. It extracts the new ZIP into a temporary directory, verifies every checksum and compares the full file tree to the checked inputs.

## Separate logic timing from board readiness

The outer guide links all ten [review gates](../../../VERIFICATION.md#acceptance-matrix-for-the-next-run-and-later-qualification) to evidence and remaining work. It keeps the [retained timing results](../../../revb/evidence/sensor-routes.json) in `logic/seed-2.json`. Six of seven placements of test logic met the checks. The high-power correction trial had only seven calibrated wire segments. The check needs ten. None of these fixtures verifies the board's complete controller, sensor and network timing.

## Check the sealed files without rebuilding

**Use the handover hashes before interpreting a result.** Run the [standalone reader](read_sealed.py) from `board/rev-b`. Set `BUNDLE` to the outer ZIP, `ZIP` to the separate manufacturing file and `EXPECTED` to the full outer SHA-256 in the [handover](../HANDOVER.md). The reader uses only the Python standard library.

~~~sh
python3 -I -B manufacturing/read_sealed.py "$BUNDLE" --archive "$ZIP" --sha256 "$EXPECTED"
~~~

The reader checks every file hash, the archived board and exact inner ZIP, the 13 independent statuses and the associated fabrication result. It compares the schematic XML, both placement variants, assembly order, drawing index, pin connections and component records. It reads the embedded report data as text. It checks the front copper, stencil, mask, drills and narrow lead overlays against the exported tables. The tables also preserve back copper and mask. The test neither executes browser code nor renders pixels.

Run `python3 -B manufacturing/tests_sealed.py "$BUNDLE"` for [eight negative controls](tests_sealed.py). The tests change only in-memory copies of verified data. They check a placement angle, R2304 population, a connector suffix, an Ethernet signal, a copper dimension, a mask opening, a drill and a lead gap. Each requires the specific failure expected for that edit.

Use the [workspace verification](../qualification/REPORT.md#recheck-a-specific-zip) to check the source and the retained evidence as well. Agreement within a pair of archives cannot authenticate an untrusted pair, establish manufacturer ratings or resolve hardware risks.

## What the first archive established

**The independent check found no missing copper or unwanted connections in the first complete ZIP.** On December 14, [kicad-fab-check](../independent/README.md) compared all six copper layers, both masks, both paste layers, both legends and the board outline. It matched 4,321 drilled holes, 4,053 schematic pins and the component positions. Its connectivity check used 4,026 connected pad locations and 4,299 vias. The test copies revealed both inserted breaks and a bridge. All 17 source files in the exact plot comparison also matched after removing timestamps. The comparison verifies the transfer of this design into the archive. The circuit and assembly process still need qualification.

[The readback program](package.py) also matches the power-source table to 27 named rails. It compares 120 module contacts against the socket pads and follows five serial registers through all 40 status bits. A test changes the interface lists, a module pad, a parallel input and a serial link to check rejection. The [component audit](../qualification/README.md) covers the manufacturer pin meanings.

**Keep the engineering hold.** The first review export on December 14 used PCB `bffa57f7`. All 1,131 component placements and the other 46 board features reconciled after extraction. This checks file correspondence. Keep [the open engineering questions](../HANDOVER.md) and [component qualifications](../qualification/README.md) with the review.

## The new label check caught a covered orientation mark

**A centered label covered part of the red pad 1 mark at D604.** The text list still matched. The drawing now shifts affected labels away from the dot. A larger key repeats the 28 smallest labels in the page margin. The change affects only the drawing.

The [PDF readback](printed_labels.py) uses Poppler's `pdftocairo` and `pdftotext` on each of the 16 detail pages. It registers vector paths against the 294 × 242 mm outline, then locates each label and red dot against the board index. It requires a positive gap between each dot and every assigned label box. The 3 µm allowance covers vector rounding and registration in drawing coordinates. It says nothing about fabrication accuracy.

The [negative tests](tests_package.py) cover the original D604 overlap and an 80 µm error in the indicated pad at U902. Both must fail even when the label count matches. `verification/review.json` reports 230 assigned marks separately from five repeats in neighboring views. A reader still needs to compare the physical top markings with the package drawings.

## Read the guide before using the plots

The first archive had SHA-256 `bc01f0802262a5c0aceded8174ba9c9b6be9a9896beba885048b53dcfa63aa45`. It is a rehearsal. Use the hash and independent comparison from the final handoff for final review. Rebuild after any source change. The files stay local in `board/rev-b/out/manufacturing`.

- `READ-ME-FIRST.md` links the circuit, assembly guide, part and pin tables and process notes. [The template](BUILD-NOTES.md) lists the layer stack, mask, drill and insulation assumptions.
- The [exporter](package.py) rechecks the copied schematic and board including the filled zones and schematic parity. It exports 74 schematic sheets. KiCad reported no enabled violations or unconnected pairs. `verification/review.json` names the four electrical and five board checks ignored by the project. Do not report coverage of ignored checks.
- [The assembly generator](assembly_maps.py) combines actual placement and pad locations with the independently checked component envelopes. Printing the guide does not define a mounting pattern. Every one of the 1,177 labels must be readable by page from the exported PDF. The two mechanical sheets use the front view and include a separate table of 20 mounting holes and 14 plated wire holes. Connector holes and vias appear in the two drill maps.
- `component-bom.csv` covers the 145 order codes. `lands-only.csv` isolates the two placeholder codes. `parts.csv` keeps both populations for reconciliation to all 1,157 electrical positions. The proposed module, cooling, harness and external protection require separate integration.
- The unpacker checks the manifest, archive paths, member types, case collisions, size bounds and exact editable sources. A fresh XML netlist and two fresh position files from the extracted sources must agree with the archived exports. The check compares the entire table and recalculates the pin and quantity counts. It keeps the archive SHA-256 in the external evidence to avoid a circular hash.

## Rebuild the review from the current evidence

Run from `board/rev-b` with current [component data](../qualification/README.md), including the body and [switching](../qualification/SWITCHING.md) checks. Use the system KiCad CLI and matching Python module, pycairo, Liberation Sans and Poppler. The independent checker has its own [pinned runtime](../independent/README.md).

For the complete review use the [serial workflow](../qualification/REPORT.md#rebuild-from-the-retained-sources). Once all inputs are current, this command starts at export, reads back the new ZIP, runs the fabrication comparison and builds the two linked reports.

~~~sh
nice -n 12 python3 -B qualification/rebuild.py --from-stage package
~~~

An unresolved study returns a nonzero exit status. Check the stage log and the retained failures separately from archive integrity. To check both files **without replacing any evidence**, set `ZIP` and `BUNDLE` to the absolute paths of the original inner file and its outer checkpoint. Run this from the repository root.

~~~sh
python3 -B docs/rev-b/check.py --revb-archive "$ZIP" --revb-checkpoint "$BUNDLE"
~~~

## Diagnose only the manufacturing export

These commands in `board/rev-b` produce an inner ZIP and refresh the independent fabrication result. A new result requires a new report and checkpoint.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B manufacturing/tests_archive.py -v
  python3 -B manufacturing/tests_package.py -v
  python3 -B manufacturing/package.py
)
~~~

Copy the **exact** archive path from the last line to `archive` for an independent run. The first command below repeats the readback without replacing the original file.

~~~sh
python3 -B manufacturing/package.py --read "$archive"
independent/run.sh fab --archive "$archive"
~~~

The earlier [trial command](cam.py) emits just the manufacturing artwork and source subset. A trial cannot qualify as the complete package. The [secondary comparison](../independent/case_fab.py) checks the unpacked copper and other files and injects both an open and a short. Require its own evidence for the same ZIP. The manufacturing review by itself makes no claim about those results.
