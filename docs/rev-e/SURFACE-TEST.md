# Can a measured motor drive tell us how hot this one gets?

**Test which cooling predictions transfer between two inverters that use the same transistor.** [EPC91124](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91124_qsg.pdf#page=8) and [EPC91202](https://epc-co.com/epc/portals/0/epc/documents/guides/EPC91202_qsg.pdf#page=9) both report phase current and temperature rise at 48 V, 50 ns dead time and 20, 50 and 100 kHz. Use the manufacturer's published measurements as an external challenge. These are observations of other equipment.

## Use 50 kHz for calibration and save the remaining tests

- Decode the graphical symbols in Figures 8 and 9 respectively. Use each plotted current rather than assigning it the nearest nominal setting. Compare the plots with the surrounding text. Keep natural convection with and without the stated heatsinks separate. Use ±0.3 A and ±1 K as diagram reading allowances, with experimental error unknown.
- Compare three predictions. Use current squared alone, a fitted slope multiplying the [Revision C bridge loss](../rev-c/HEAT-MAP.md) and that same loss augmented by one nonnegative current-squared term for external series loss. Calibrate only on 50 kHz. Keep the hot model nearest 50 ns as the primary electrical comparison. Repeat at 25 °C and another gap as sensitivities. Do not tune a thermal constant for every frequency.
- Compare the predictions against 20 and 100 kHz separately, and against the other board with the same nominal cooling arrangement. Record absolute errors. Treat 5 K as a useful research target for identifying differences. A fit inside that error does not qualify any controller. Differences in driver, active devices, local heat paths, case measurement, board resistance and air exposure remain.
- Check the separate pulse tests and local temperature sensor example on pp. 9–10 of the two guides. Test unit and labeling consistency using the whole-period mean square of the current. Show where measurement conditions preclude a comparison.

## Compare standing and moving duty on the proposed drive

Use [real controller histories](HOT-TEST.md) on the synthetic 42 V heavy job. Use the same output torques at both ratios. Start with the phase currents actually present at the two turn-offs. Estimate each switch individually. Count a plateau, cooldown and repeated efforts. Test a common cooler and an individual path. Vary ambient and mounting resistance. Challenge identical current limits in different rotor positions, motion and contact states.

Use the [two separate surface responses](../rev-c/CONTACT-HEAT.md) and explicit assumptions about intervening material. Check analytical steady and rectangular cases, time resolution and the effect of fast local heating before treating any adaptive budget as a candidate. Keep the 125 °C model comparison, independent protection and all unsupported combinations visible.
