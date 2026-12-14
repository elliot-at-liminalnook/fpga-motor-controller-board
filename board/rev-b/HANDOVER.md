# Revision B remains on engineering hold

**December 14, 05:47 UTC.** [The control comparison](independent/MOTOR.md) reproduces slow response with extra delay. Retain both timing failures. The [support tests and proof](independent/MUTATION.md) account for all 255 injected changes. All 13 secondary adapters have now run on B designs. Their results expire on input changes. Rebuild and check the current report before packaging.

**December 14, 05:26 UTC.** Review [the Ethernet and socket alignment sensitivity](qualification/ALIGNMENT.md) during assembly planning. Keep TI's exact example as the reference. The outward pad proposal remains a numerical comparison only. Include the shorted regulator, independent mechanical support and unresolved assembly holds in the readback report.

**December 14, 05:05 UTC.** Keep the [FPGA overvoltage finding](qualification/CUTOFF.md) open. U902 can apply 5 V to the 3.3 V rail through its inductor. No series cutoff is fitted. A tighter setting could help slow faults. It cannot protect against a short across the switch. Include the [pin and alarm checks](qualification/SUPPLIES.md) in the final component report.

**December 14, 04:32 UTC.** Use `bffa57f7` for the next field tests and manufacturing export. It fixes the two [command masks](qualification/PERMISSION.md). Regenerate the switching and thermal evidence after the copper change. Keep the grant-without-drive counterexample in the external support tests.

**Next after the current deliverables.** The owner queued [the end-to-end motor test bench](../../ROADMAP.md#test-the-actual-fpga-and-board-as-one-machine) at 00:32 UTC. Start with the final package hashes and the two independent command and feedback pin traces. No schedule change. The scope and acceptance tests are in the roadmap. Keep the current dimensional review and exports first.

**December 14 update.** Include [the complete component review](../../REV-B-PLAN.md#component-qualification-for-every-ordering-code). Owner deadline now December 14 at 19:48 UTC after one extension. The 01:48 UTC session refresh covers the extension. Reserve 15:48–19:48 UTC for final verification, exports, archive checks and documentation. Rebuild the report against the final PCB and extracted manufacturing ZIP, retaining raw per-reference and per-use evidence. Confirm the exact end time in the live instructions before continuing.

**December 14, 04:01 UTC.** PCB `7cf915dd` supersedes `687ca4dd` after a 4 mm Ethernet move. The [fitted model](independent/CLEARANCE.md) reopened with 1,220 solids. The [grouped stencil trial](qualification/PRINT.md) clears C908. Keep both assembly questions open. Use the matching local results in `out/panel4.log` and `out/clear7cf.log`. The older matrix ended deliberately after the medium eddy-current case. Rerun the complete study on this board.

**December 14, 03:33 UTC.** PCB `687ca4dd` removes the special 55.6 kΩ part. The [3.255 V setting](qualification/LOGIC.md) passes startup, direct-current distribution and voltage window checks. Use the 145 component codes from the [live inventory](qualification/README.md). Repeat field, thermal, switching and archive checks on matching data. The 10 MHz matrix calculation started at 03:33 UTC. Verify the SHA-256 before reusing any result.

**December 14, 03:22 UTC.** The [supply revision](qualification/LOGIC.md) at `97f29fa` passed schematic, filled-board, orientation and printed-opening geometry checks. Preserve the 0.05 mm supply baseline. The [per-use audit](qualification/STRESS.md) and family checks at `8957d37` add per-reference stress estimates, special order flags and the 38-state divider comparison. Rebuild the thermal and switching studies on the selected design. The prior `161302fe` PyPEEC comparison gave 6.488 versus 6.487 nH and 11.518 versus 10.246 mΩ.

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
