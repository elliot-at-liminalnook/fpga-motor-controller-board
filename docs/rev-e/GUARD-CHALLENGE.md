# Give the wiring check more observations from the same pulse

**Keep the fast excessive-current check.** Increasing the number of probes before the first diagnostic pulse improved coverage of very low inductance cases. It also stopped 39 of 132 ordinary cases in the [first screen](../../reve/evidence/guard-screen.csv). That costs real time for someone attempting setup.

On previously unused challenge devices 2050–2061 compare the original and new checks on identical samples. Add the two early widths where the budget permits. Keep the maximum-current observation from the first four samples. Use 32 for phase balance and polarity. Compare 90% with 65% of the inferred worst-case current. Cutting the duty buys more time for an independent cutoff, but can reduce the accuracy of the winding estimate.

Use the same motors, switches, 12 V, defects and spacing as [before](GUARD-TEST.md). Run the full winding estimate with the same grouping and programmed-gap correction on ordinary cases. Capture timing as a separate comparison. The diagnostic check uses a dedicated pulse at each width. Include the additional duration and energy in the profile and reduce repeats if necessary. A screen refusal remains a failure to commission that case. Compare 90% before and after the change to isolate measurement noise from any reduction in excitation.

**A failed guard is disqualifying for the fault it missed.** Report both numerical trip events and false refusals. These checks only reduce exposure. No positive result can establish engineering readiness in the absence of a separately validated protective path.
