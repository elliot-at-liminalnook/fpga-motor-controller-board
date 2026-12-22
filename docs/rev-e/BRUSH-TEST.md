# Can inexpensive brushed drives stay below a true winding peak?

**Require a peak on the actual winding and keep the independent trip separate.** Preserve the 6 V, 0.75 A research screen and the earlier [40 kHz counterexample](../rev-d/CURRENT.md). Use a 6.3 V upper supply case, 3.25 Ω minimum total loop and a provisional 52 µH minimum motor winding for an additional restricted comparison. These bounds require independent qualification. Test failure when the installed parts, movement or supply depart from the declaration.

## Fix electrical comparisons before trying another grip

Compare the DRV8833 dual bridge to the single DRV8213 DSG. Use the 0.49 Ω total path outside the winding for the former, 0.37 Ω for the latter, allowing 50 mΩ of inline sensing and 80 mΩ of harness. Use 0.74 Ω and 0.67 Ω challenges. Treat lost pulses, switching transitions, wiring and sensor recovery as uncertain. Check 65, 250 and 650 µH, 40 and 80 kHz, a nominal 6 V, one pickup per carrier and 20 kHz command updates. Preserve the original center timing and test other phases. Keep pressure, release, motion, loss of traction, trips and peak current separate.

Test a no-cost reduction of the driven pulse using an invariant on the current at both pulse edges. Require independent calculation at the corners including an initial current at the proposed limit. Compare a speed allowance equivalent to 0.7 V and 1.6 V of opposing induced voltage. Include an explicit rejected region. Test actual catalog series inductors against no added part, including ±20% tolerance and a further 30% reduction in inductance under load. A saturation or heat qualification shortfall remains a shortfall even when a nominal waveform meets the search target.

## Keep the affordable hand a reference application

Replay Revision D's 96-device 40 kHz case. Cross-check at least one archived trace per condition and keep the full summary. Use new ordinary development or selection equipment for the comparison. Leave commissioning on the original measurement stack, and disclose this shortcut. Compare the same commercial grip at 4.5 N, unannounced friction loss, and a matched unchanged control. Include winding maxima missed by previous scalar summaries. Keep the same software current limit and trip model. The analog shutdown path remains unproven.

Separately investigate whether slow recovery comes from inadequate grip **after** the 2 ms alarm. Compare the existing behavior with a delayed increase in grip after the initial force overshoot, preserving the 7.5 N external limit and simultaneous control group. Keep the documented reference panel intact. Never use its confirmation lot to select or retest a new policy. No change to production ratings or independent electrical protection.
