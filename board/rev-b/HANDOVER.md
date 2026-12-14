# Revision B remains on engineering hold

**Next after the current deliverables.** The owner queued [the end-to-end motor test bench](../../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) at 00:32 UTC. Start with the final package hashes and the two independent command and feedback pin traces. No schedule change. The scope and acceptance tests are in the roadmap. Keep the current dimensional review and exports first.

**December 14 update.** Include [the complete component review](../../REV-B-PLAN.md#component-qualification-for-every-ordering-code). Owner deadline now December 14 at 19:48 UTC after one extension. The 01:48 UTC session refresh covers the extension. Reserve 15:48–19:48 UTC for final verification, exports, archive checks and documentation. Rebuild the report against the final PCB and extracted manufacturing ZIP, retaining raw per-reference and per-use evidence. Confirm the exact end time in the live instructions before continuing.

The [last group of device checks](qualification/DEVICES.md) matched all 639 contacts. Combine the three component groups and reconcile the per-use evidence with the archive. Keep online-only packing details separate from the original drawing hashes.

Use PCB `161302fe` or a newer identified revision. [All 16 power devices](qualification/TOLL.md) changed mask and stencil. The source connection also widened on the twelve phase devices. Regenerate field and switching evidence from the same filled layout. [Five component families](qualification/LANDS.md#change-54-positions-to-match-five-more-maker-drawings) now use revised lands. Keep R2304 free of paste on the default stencil. The [47 capacitor changes](qualification/LANDS.md) preserve the 0.60 mm battery spacing rule. Repeat [the complete inventory](qualification/README.md) after any edit, including the final extracted archive. The [startup screen](qualification/BIAS.md) flags U902 stability with 67.91 µF directly attached. Keep the isolated gate supply and gate driver bypass verification open. Rebuild all board-specific field results after each geometry change.

Keep the [rounded pad regressions](qualification/SOLDER.md) and rerun the solder check whenever copper or mask changes. The older check missed 19 holes. Clearance on U108 pin 6 equals the design minimum. Require independent mask and hole readback.

**Start with the [independent verification](independent/README.md) and [six physical steps](../../REV-B-PLAN.md#physical-board-run).** The six-layer board now uses the 51 Ω gate circuit with the [revised fault detector](fields/DETECTOR.md). Voltage in normal switching improved. Confirm input voltage during supply failure and motor backdrive, missing component detection and energy in a fault. No test here authorizes power.

On `d1117b5`, the [sensitivity study](independent/SENSITIVITY.md) traced much of the fault delay variation to the Zener diode. Evaluate early trips as well as late trips. Keep the large modeled pad-to-sensor temperature gap and extra control period in the regression cases.

The [revised solder and hole geometry](independent/ORIENTATION.md) passed the orientation replay, including actual module contacts, clip holes and 16 transistor stencils. Keep the solder process hold. The geometry change requires new physical inputs for electrical and heat checks.

The [independent circuit comparison](independent/XYCE.md) reproduced the original pin violation and the improvement. The [six FPGA proofs](independent/FORMAL.md) cover synchronous logic. They do not cover transistor turnoff or a stopped clock.

1. [The feed cross-check](independent/DC.md) passed on both earlier versions and `75b745b`. [Both thermal models](independent/THERMAL.md) flag high temperatures with the proposed heatsink. The primary model puts Q401 at 130.5 °C and TH401 at 83.1 °C on average. Check both banks and contact quality before trusting any thermal shutdown. Compare the source against the extracted archive. Follow the [seven additional checks](../../REV-B-PLAN.md#add-the-first-board-risk-checks-to-the-same-run) alongside D-B6. Check the network and the 10 MHz switching loop before relying on thermal margins.
2. Resume [the held checks](fields/SWITCH-HOLD.md) with the matching layout. Complete the loop sequence, fine mesh edge tests, brake cases, local and two-motor heat tests and full regression. A changed layout invalidates prior board evidence.
3. Inspect the archive contents after extraction. Preserve the primary checks, negative tests and all release blockers. Keep the [physical board](README.md) separate from the [model and coupon checkpoint](../../revb/RESULT.md).

The existing logic study does not establish timing on the module. The external support, energy sink, insulation, independent trips and actual temperatures still need physical qualification. Leave Revision A untouched. No purchases, external distribution, fabrication, programming or powered operation.
