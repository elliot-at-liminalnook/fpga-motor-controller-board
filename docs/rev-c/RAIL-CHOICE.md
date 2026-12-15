# Nine cells and the higher reduction deserve a common motion test

The [corrected voltage check](BUYER-MOTION.md) uses the published amplifier timing. It preserves the normal-load results here and changes the optional speed comparison.

**Test a nine-cell source with a 12 to 1 heavy drive against the original eight-cell, 8 to 1 reference.** In the 24-motor example the new combination covers the two urgent movements, gives extra voltage for brake release and leaves the cooled commercial drive in contention. Its weakness is sensitivity to mechanical drag, inertia and the voltage rise after a disconnect. Retain a separate 30 A steady and 60 A peak controller test.

## The needed battery current depends on how the robot makes torque

The [regional installation](DISTRIBUTION.md) reserves 5% of an illustrative 150 A supply. Each branch rounds up to the next eighth of an ampere. All motors run at the [ordinary trial load](TRIALS.md). Two heavy joints ask for 34.56 N·m each. With the estimated motor and 90% transmission efficiency that means 60 A apiece at 8 to 1 or 40 A at 12 to 1. The controller must reserve enough current even at the 5% local voltage drop limit. No returning energy helps the reservation.

| Source range at hub | Ratio | Reservation for full request | Allowed phase current per urgent joint | Voltage left above 24 V during brake release | Power wire |
|---|---:|---:|---:|---:|---:|
| Eight cells, 23.2–33.6 V | 8 | 171.13 A | 38 A | −1.07 V | 1.96 kg |
| Eight cells, 23.2–33.6 V | 12 | 149.63 A | 35.3 A | −1.05 V | 1.54 kg |
| Eight cells, 27.2–33.6 V | 8 | 146.25 A | 57 A | +2.90 V | 1.68 kg |
| Nine cells, 26.1–37.8 V | 8 | 152.75 A | 52 A | +1.83 V | 1.76 kg |
| Nine cells, 26.1–37.8 V | 12 | 133.25 A | 40 A | +1.82 V | 1.39 kg |
| Ten cells, 29–38 V | 8 | 136.25 A | 60 A | +4.72 V | 1.66 kg |
| Ten cells, 29–42 V | 8 | 136.25 A | 60 A | +4.72 V | 1.66 kg |

The 8 to 1 regional example needs a guaranteed source floor of **27.98 V** to budget both urgent requests with the original capacitor assumptions. That is 3.50 V per cell on eight or 3.11 V on nine. The [binary search](../../revc/rail_choice.py) finds the first sufficient 0.01 V step and checks the previous step. The reserved current bounds the simulated load because it covers the entire allowed voltage interval. A higher floor only shrinks that interval. A momentary open-circuit reading cannot justify a larger grant.

At 12 to 1 on nine cells the simulation draws 101.77 A in ordinary motion, 127.55 A for the two boosts and **271.08 A** if all motors boost. All 16 brake coils pulling at once with the joints stationary require a separate 54.70 A case. A small positive voltage difference alone cannot establish regulated 24 V coil operation. Verify converter dropout, timing and behavior with a weak source. At 48 motors the two-boost reservation becomes 240.38 A. A 300 A example covers it, a 150 A example cannot even reserve the ordinary motion.

The [84 supply cases](../../revc/evidence/rail-choice-supply.csv) recompute harness sizing and terminal loads. The custom nine-cell, 12 to 1 option costs $5,879 for first-robot electronics plus power wire. The eight-cell, 8 to 1 equivalent is $5,903. These are partial [costs](ECONOMICS.md). Neither difference pays for an extra battery cell group or a new transmission. Source limits of 2.9 and 4.2 V per cell under load are study values. Test actual energy, current, sag, charge acceptance and cost. Reducing the upper charge level to 3.8 V or raising the lower limit to 3.4 V could sacrifice range.

## A warmed-up x1 treats the two gears very differently

At 37.8 V, 15 kHz and 40 °C ambient with the 12 V fan, the [commercial model](BUYER-RATES.md) leaves 208 W of transfer capacity beyond the moving 8 to 1 peak. Starting at the hot stationary 30 A hold, its thermal estimate starts cutting the request at 100 ms and leaves 48.98 A at 200 ms. The hottest junction reaches 127.68 °C, above the study limit of 125 °C.

At 12 to 1 the same ideal joint torque asks for 20 A rising to 40 A. The model clears the steady hold, moving peak and warm stationary pulse. The estimated junction peaks at 90.07 °C or 100.42 °C with ambient raised to 50 °C. Verify speed, reflected inertia, efficiency under backdrive and low-force feel at the output. These tests use published mjbots model data with [source and license](../../revc/reference/mjbots/README.md). There is no executed commercial firmware or physical test.

For the [32 thermal comparisons](../../revc/evidence/rail-choice-commercial.csv), doubling the angle count to 720 and reducing the time step from 1 to 0.25 ms with exact thermal propagation changed delivery by at most 0.034 A and trim time by 0.75 ms. The shared 8- and 10-cell cases reproduce the earlier comparison within 0.0001 in the recorded units.

## A lower voltage ceiling can double the capacitor count

The [disconnect estimate](ISLAND.md) starts at a late trip of 42.5 V on nine cells. Six 150 µF capacitors give 576 µF after two 20% reductions and 5 mΩ after doubling the resistance. At 12 to 1, 72 A, 5 µs delay and the reference speed, the sufficient upper estimate is 49.12 V. Moving the late trip up by 1 V raises this to **49.96 V**. The 50 V study budget then leaves just 0.04 V. A 46 V target needs twelve parts. A fourfold speed increase exceeds the back-voltage condition on the bound. These results require local protection and an independent limit on externally imposed speed or energy.

With ten fully charged cells and a 47 V late trip, tightening the budget from 55 V to 50 V raises the entire 24-motor, 8 to 1 bank count from 104 to 224. The 55 V case exceeds the purchased drives' 51 V and 54 V limits. Even the 50 V budget leaves only 1 V to the lower limit before measurement and switching uncertainties. Cutting the ten-cell charge ceiling to 38 V and trying a 43 V trip gives 112 parts. These thresholds are assumptions. The [installed loss grid](RAIL-POWER.md) stops at 46 V. A separate [switching study](DAMPING.md) includes a 60 V disturbance and shows sensitivity to the return path. Check each proposed terminal limit against actual switching geometry.

The [196 storage cases](../../revc/evidence/rail-choice-storage.csv) use the same upper magnetic energy, ZS capacitor and [individual sharing assumptions](SHARING.md) for every option. They screen a custom bridge at 60 kHz, including previously simulated processor samples where available. For bought drives those same parts are an external budget only. Real ripple at their lower rates and interaction with internal capacitance remain open. Doubling the angle grid from 720 to 1,440 in [eight comparisons](../../revc/evidence/rail-choice-mesh.csv) changed the worst sampled current by at most 0.00003 A. This checks angle resolution only. Supply samples use the endpoints and whole volts in between.

Run `python3 -B -m revc.rail_choice`. The [tests](../../revc/test/test_rail_choice.py) include a hand calculation for stored energy, a missing capacitor, the minimum voltage step, commercial thermal behavior and the brake-release interface. The [manifest](../../revc/evidence/rail-choice.json) identifies source files and results.
