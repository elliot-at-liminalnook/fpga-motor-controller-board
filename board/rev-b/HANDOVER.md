# Revision B remains on engineering hold

**Start with the [independent verification](independent/README.md) and [six physical steps](../../REV-B-PLAN.md#physical-board-run).** The December 13 priority change paused the switching work at `72e10ad`. The six-layer board at `75b745b` uses the 51 Ω gate circuit. The fault detector still sees excessive voltage in a model. Do not assemble the alternate circuit by inference.

On `d1117b5`, the [sensitivity study](independent/SENSITIVITY.md) traced much of the fault delay variation to the Zener diode. Evaluate early trips as well as late trips. Keep the large modeled pad-to-sensor temperature gap and extra control period in the regression cases.

The [revised solder and hole geometry](independent/ORIENTATION.md) passed the orientation replay, including actual module contacts, clip holes and 16 transistor stencils. Keep the solder process hold. The geometry change requires new physical inputs for electrical and heat checks.

The [independent circuit comparison](independent/XYCE.md) confirms the pin violation and identifies a promising clamp move. The [six FPGA proofs](independent/FORMAL.md) cover synchronous logic. They do not cover transistor turnoff or a stopped clock.

1. [The feed cross-check](independent/DC.md) passed on both earlier versions and `75b745b`. [Both thermal models](independent/THERMAL.md) flag high temperatures with the proposed heatsink. The primary model puts Q401 at 130.5 °C and TH401 at 83.1 °C on average. Check both banks and contact quality before trusting any thermal shutdown. Compare the source against the extracted archive. Follow the [seven additional checks](../../REV-B-PLAN.md#add-the-first-board-risk-checks-to-the-same-run) alongside D-B6. Check the network and the 10 MHz switching loop before relying on thermal margins.
2. Resume [the held checks](fields/SWITCH-HOLD.md) with the matching layout. Complete the loop sequence, fine mesh edge tests, brake cases, local and two-motor heat tests and full regression. A changed layout invalidates prior board evidence.
3. Inspect the archive contents after extraction. Preserve the primary checks, negative tests and all release blockers. Keep the [physical board](README.md) separate from the [model and coupon checkpoint](../../revb/RESULT.md).

The existing logic study does not establish timing on the module. The external support, energy sink, insulation, independent trips and actual temperatures still need physical qualification. Leave Revision A untouched. No purchases, external distribution, fabrication, programming or powered operation.
