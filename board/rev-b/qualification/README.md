# Revision B component qualification

**Engineering evidence only.** The acceptance unit is a manufacturer plus its complete order code. Count distinct uses of the same part separately when the circuit changes the relevant voltage, current, timing, cooling or mounting conditions. The [owner scope](../../../REV-B-PLAN.md#component-qualification-for-every-ordering-code) includes the extracted archive. A checked circuit model or catalog match cannot authorize operation.

## Initial inventory, December 14

For PCB `2b3b2ac82c0eac128a84165e3b2f706b2111746111d6acc449b69e7609072247` the schematic parts list contains 171 grouped rows with 1,149 references. It has 148 distinct manufacturer and identifier pairs. **146 are orderable part identifiers to check.** Two describe board features, covering 14 wire lands and 12 test pads. Keep those features in the reconciliation. Also track 20 mechanical holes outside the electrical bill. The remaining 1,123 component references include one omitted termination, R2304. The same order code is fitted elsewhere. Quantities and identities must be recalculated against the final artifacts.

## Evidence standard

- Use original maker sources for expected order codes, revision, view, dimensions, pin functions, assembly details and limits. Record URL, page or figure and SHA-256. A design symbol can provide an observation only.
- Retain the distinction between recommended operation, a conditional or absolute limit, an assumed stress, a predicted result and a physical measurement. Follow the assumptions and hold points in [the decision record](../../../DECISIONS.md) and [the handoff](../HANDOVER.md).
- Classify each question as verified within scope, partial, discrepancy, unverified or N/A. State the reason and action for gaps, including unavailable drawings, uncertain revisions and inaccessible stress data. Show the omitted population separately.
- Review the [source log](../datasheet-log.md), [passives](../passives.md), [independent drawing checks](../independent/ORIENTATION.md) and [secondary suite](../independent/README.md). These are inputs to the audit. Every archive comparison must use the actual unpacked files.

## The routed board and assembly records agree

PCB `161302fec85f4fd3def8f3c4bf55e32ddfb5f7359682350d2b69f738db0fd7cd` retains the counts above. The live design check matched 4,031 pin assignments including 154 intentional opens. The physical pad count is 4,032 because the Ethernet jack has two shield clips. It compared both assembly options, coordinates, orientation, footprint name, value, full code and each pin to a fresh KiCad export. This checks internal consistency. Independent manufacturer evidence and the final archive comparison are separate steps.

Run these commands from `board/rev-b` with freshly generated schematic, board and electrical reports. Keep the local PDF cache described in [the parts register](../passives.md) and [the solder-pad notes](LANDS.md). All measurements use millimeters except where labeled.

~~~sh
(
  set -e
  source geometry_env.sh
  export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
  python3 -B qualification/inventory.py
  python3 -B qualification/chips.py
  python3 -B qualification/bias.py
  python3 -B qualification/rail_caps.py
  python3 -B qualification/ti_audit.py
  python3 -B qualification/module_audit.py
  python3 -B qualification/stencil.py
  python3 -B fields/metal.py
  python3 -B qualification/toll.py
  python3 -B qualification/device_audit.py
  python3 -B -m unittest discover -s qualification -p 'tests_*.py'
)
~~~

Read `out/qualification/live/reconciliation.json` first. The [pad comparison](LANDS.md) uses 82 maker sheets for 847 placements. The [voltage correction](BIAS.md) covers all 308 X7R capacitor uses. The [TI package and connection checks](TI.md) cover 37 codes and 1,673 pins. The [27 remaining device codes](DEVICES.md) account for 639 more contacts. The [module audit](MODULE.md) links both physical sockets to the Sipeed and Gowin pin lists. The [print study](PRINT.md) checks the entire stencil. The [power transistor check](TOLL.md) reads Infineon's drawing vectors and compares the actual copper. Read the pin-level exceptions and printing limits before considering an assembly process. All evidence here is calculated or read from drawings. Real parts and process tolerances remain untested.
