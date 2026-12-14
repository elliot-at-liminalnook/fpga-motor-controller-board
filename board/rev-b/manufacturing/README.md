# The first complete manufacturing review ZIP matches the editable sources

**The independent check found no missing copper or unwanted connections in the first complete ZIP.** On December 14, [kicad-fab-check](../independent/README.md) compared all six copper layers, both masks, both paste layers, both legends and the board outline. It matched 4,321 drilled holes, 4,053 schematic pins and the component positions. Its connectivity check used 4,026 connected pad locations and 4,299 vias. The test copies revealed both inserted breaks and a bridge. All 17 source files in the exact plot comparison also matched after removing timestamps. The comparison verifies the transfer of this design into the archive. The circuit and assembly process still need qualification.

[The readback program](package.py) also matches the power-source table to 27 named rails. It compares 120 module contacts against the socket pads and follows five serial registers through all 40 status bits. A test changes the interface lists, a module pad, a parallel input and a serial link to check rejection. The [component audit](../qualification/README.md) covers the manufacturer pin meanings.

**Keep the engineering hold.** The first review export on December 14 used PCB `bffa57f7`. All 1,131 component placements and the other 46 board features reconciled after extraction. This checks file correspondence. Keep [the open engineering questions](../HANDOVER.md) and [component qualifications](../qualification/README.md) with the review.

## Read the guide before using the plots

The first archive had SHA-256 `bc01f0802262a5c0aceded8174ba9c9b6be9a9896beba885048b53dcfa63aa45`. It is a rehearsal. Use the hash and independent comparison from the final handoff for final review. Rebuild after any source change. The files stay local in `board/rev-b/out/manufacturing`.

- `READ-ME-FIRST.md` links the circuit, assembly guide, part and pin tables and process notes. [The template](BUILD-NOTES.md) lists the layer stack, mask, drill and insulation assumptions.
- The [exporter](package.py) rechecks the copied schematic and board including the filled zones and schematic parity. It exports 74 schematic sheets. KiCad reported no enabled violations or unconnected pairs. `verification/review.json` names the four electrical and five board checks ignored by the project. Do not report coverage of ignored checks.
- [The assembly generator](assembly_maps.py) combines actual placement and pad locations with the independently checked component envelopes. Printing the guide does not define a mounting pattern. Every one of the 1,177 labels must be readable by page from the exported PDF. The two mechanical sheets use the front view and include a separate table of 20 mounting holes and 14 plated wire holes. Connector holes and vias appear in the two drill maps.
- `component-bom.csv` covers the 145 order codes. `lands-only.csv` isolates the two placeholder codes. `parts.csv` keeps both populations for reconciliation to all 1,157 electrical positions. The proposed module, cooling, harness and external protection require separate integration.
- The unpacker checks the manifest, archive paths, member types, case collisions, size bounds and exact editable sources. A fresh XML netlist and two fresh position files from the extracted sources must agree with the archived exports. The check compares the entire table and recalculates the pin and quantity counts. It keeps the archive SHA-256 in the external evidence to avoid a circular hash.

## Rebuild and check the complete ZIP

Run from `board/rev-b` with current [component data](../qualification/README.md), including the body and [switching](../qualification/SWITCHING.md) checks. Use the system KiCad CLI and matching Python module, pycairo, Liberation Sans and Poppler. The independent checker has its own [pinned runtime](../independent/README.md).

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
