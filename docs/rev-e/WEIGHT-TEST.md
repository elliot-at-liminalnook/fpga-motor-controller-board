# Retest the quarter-weight table away from its design point

**Freeze the 25% power weighting selected by [the first sweep](TRADE-TEST.md).** It reduced the worst simulated torque harmonic to 3.13% of mean and kept the 36 A early line comparison in 60/60 runs. Full inverse torque did better at the shaft but crossed the line limit twice. A fixed positive operating point may perform poorly on reversed power flow.

Compare the original current law, full inverse torque, the quarter-weight table and the equal-weight table on 12 fresh assemblies in both directions. Use 40 and 49.9 A near resonance at 24 and 25 rad/s. Also vary speed, capacitance from 80% to 120%, inductor tolerance, path resistance and the standard short, base and remote feeders. Keep the full history including ramp and braking. Repeat the original failure separately. Treat command admissibility, calibration, torque tracking, power, phase peaks and crossing the earlier low voltage threshold as separate outcomes.

Repeat a sudden 42 to 0 V supply interruption on a low-inductance short feed at four times time resolution. Test the new table during drive and return, both directions, late comparator and 2 µs assumed isolation. Preserve new cases even if the earlier screen rejects them. These are software and dynamometer comparisons. No hardware is qualified.
