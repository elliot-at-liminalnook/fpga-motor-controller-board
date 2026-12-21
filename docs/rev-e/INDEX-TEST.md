# Can ordinary optical switches separate sensor error from magnet variation?

**Test whether the same imperfect mark can be a good reference twice.** Mount a temporary opaque code wheel on the rotor with two fixed optical gates. When a physical edge crosses A and later B, the shaft has advanced by their unknown separation. This holds under uneven speed and unequal edge spacing, provided both pickups actually see the same rigid edge at the same radius and threshold. An edge observed at different radii on a skewed part can violate that assumption.

[Watanabe, IMEKO 2012](https://www.imeko.org/publications/wc-2012/IMEKO-WC-2012-TC14-O13.pdf), [Geckeler and colleagues, 2014](https://www.imeko.org/publications/tc14-2014/IMEKO-TC14-2014-02.pdf) and [two adjustable reading heads](https://www.mdpi.com/2075-1702/12/4/246) motivate geometric error separation and careful choice of spacing. Their results on precision instruments do not transfer to printed wheels.

## Test the whole turn before adding an instrument

On confirmation devices 2250–2265 compare the existing [two-order amplitude correction](COAST.md) against a spatial integral over the entire mechanical turn. Retain constituent magnetic terms seen on multiple sweeps. Include once-per-revolution strength variation, the unmodeled seventeenth and nineteenth electrical terms, a trapezoid, nominal and sine cases. Retain the earlier high-order encoder error and magnetic pitch challenges. Use the four prior voltage and encoder pairings. Keep the same torque, current and orientation screens. A successful ideal-current test still needs voltage and timing verification.

Construct two motor and sensor combinations that yield identical voltage, angle and mark-to-mark data despite requiring different current for the same torque. Check whether an independent rigid angular interval separates them. Report the conditioning of this inference. Preserve a deliberately blind sensor placement.

## Test a shared optical reference

Model a wheel of nominal 32 mm pickup radius. Try 24, 48 and 96 repeating edges. Estimate a once-per-turn anchor from a distinctive gap. Compare edge identity against the original assembly. Never supply measured pitch, gate separation, actual shaft angle, motion law, true sensor bias or correct pairings to the estimator. Compare a single-head equal-spacing assumption with two heads observing the same events. Search head placement before evaluation, including mounting error. Compare fixed repeatable, random and direction-dependent errors. Keep the magnetic sensor in its final mount. Report the effect of disturbed mounting and of mistaken identities or missing events.

Use the registered development and selection streams, then fresh challenge devices. Assess a deterministic low-speed geometric correction on a full sweep without read noise and report noise separately. As a target, require ≤0.05° mechanical root mean square and ≤0.15° peak mapping error after a constant zero shift. These correspond to 1° and 3° electrical on M83. Preserve false rejections and approved bad maps. Check the effect on actual simulated torque and shaft motion before deciding whether to add the instrument to the setup accessories. No hardware operation.
