# Revision B component qualification

**Engineering evidence only.** The acceptance unit is a manufacturer plus its complete order code. Count distinct uses of the same part separately when the circuit changes the relevant voltage, current, timing, cooling or mounting conditions. The [owner scope](../../../REV-B-PLAN.md#component-qualification-for-every-ordering-code) includes the extracted archive. A checked circuit model or catalog match cannot authorize operation.

## Initial inventory, December 14

For PCB `2b3b2ac82c0eac128a84165e3b2f706b2111746111d6acc449b69e7609072247` the schematic parts list contains 171 grouped rows with 1,149 references. It has 148 distinct manufacturer and identifier pairs. **146 are orderable part identifiers to check.** Two describe board features, covering 14 wire lands and 12 test pads. Keep those features in the reconciliation. Also track 20 mechanical holes outside the electrical bill. The remaining 1,123 component references include one omitted termination, R2304. The same order code is fitted elsewhere. Quantities and identities must be recalculated against the final artifacts.

## Evidence standard

- Use original maker sources for expected order codes, revision, view, dimensions, pin functions, assembly details and limits. Record URL, page or figure and SHA-256. A design symbol can provide an observation only.
- Retain the distinction between recommended operation, a conditional or absolute limit, an assumed stress, a predicted result and a physical measurement. Follow the assumptions and hold points in [the decision record](../../../DECISIONS.md) and [the handoff](../HANDOVER.md).
- Classify each question as verified within scope, partial, discrepancy, unverified or N/A. State the reason and action for gaps, including unavailable drawings, uncertain revisions and inaccessible stress data. Show the omitted population separately.
- Review the [source log](../datasheet-log.md), [passives](../passives.md), [independent drawing checks](../independent/ORIENTATION.md) and [secondary suite](../independent/README.md). These are inputs to the audit. Every archive comparison must use the actual unpacked files.
