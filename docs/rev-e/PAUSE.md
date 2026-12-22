# A longer pause helps the switches at the cost of heat and low-current accuracy

**Keep both driver candidates on hold.** With the lower-cost TI LMG1205, 8.2 Ω and 75 ns between switches passed all 144 main comparisons when timing varied. The worst output still had only 27 mV left to an absolute limit. The 50 mV search target allows room for unmodeled pin and loop behavior. It is a proposed screen with no demonstrated link to lifetime.

[Source of the voltage limit](RETURN-PATH.md) · [Initial test](PAUSE-TEST.md) · [Mismatch test](SKEW-TEST.md)

## A single timing corner picked the wrong combination

The two transistors in a motor terminal take turns connecting it to either supply rail. If both conduct together they can short the supply. A longer delay lets the first turn off more completely. The motor current keeps flowing during the gap. The resulting voltage error and switching loss depend on the direction and size of the current.

[Three of twelve combinations](../../reve/evidence/pause-costs.csv) passed all 18 initial paired events with a presumed 8 ns reduction in the gap. None also had 50 mV of pin reserve. The 1 A overlap limit is an engineering comparison. It excludes capacitor displacement current. Use the largest loss at ±56 A per switched terminal and the largest absolute voltage error at ±0.75 A, at 60 kHz. These are extremes across 42, 47 and 55 V. The heat excludes ordinary conduction during the rest of the period.

| Gate resistance | Requested gap at 480 MHz | Tested gap | Pin reserve | Switching loss | Voltage error |
|---|---:|---:|---:|---:|---:|
| 6.2 Ω | 29 clocks | 52.42 ns | 8.97 mV | 3.81 W | 19.56 mV |
| 8.2 Ω | 36 clocks | 67.00 ns | 28.37 mV | 4.51 W | 25.02 mV |
| 8.2 Ω | 48 clocks | 92.00 ns | 28.37 mV | 4.89 W | 38.56 mV |

The lowest-loss choice also cleared [84 variations](../../reve/evidence/pause-stress.csv.gz) of voltage, capacitance, temperature, wiring, timing and resistance. These cases kept the same association between the drive strengths and timing. A longer gap can allow a larger voltage swing on a lightly loaded output.

## Changing that association breaks 65 of 144 cases

Cross [four combinations of driver strength](GATES.md) with both current directions at 72 A, four environments and timing shifts of −8, 0 and +8 ns. Include ±1% resistor variation on the strong charge and weak discharge curve. On the 6.2 Ω design, the violations by shift were **3, 31 and 31 of 48**. At 42 V alone, 17 of 36 crossed the output limit. The [complete records](../../reve/evidence/skew-grid.csv.gz) include all excursions. The minimum reached −0.360 V against −0.300 V absolute. At 8.2 Ω and 36 clocks the minimum was −0.273 V. The largest moving reference peak fell from 89.80 to 85.03 V.

[42 initial](../../reve/evidence/pause-pairs.csv) and [16 mismatch](../../reve/evidence/skew-pairs.csv) comparisons between 50 and 25 ps steps or ngspice and Xyce stayed within the [prior numerical limits](POWER-TEST.md), with less than 0.12 mV change of the output minimum. A first run lost a solve to a timeout. A complete repeat solved all 304 runs including refinements. This checks numerical consistency. Both solvers use the same device, loop and tied-output approximations. The commanded turn-on delay gives no guarantee of timely protective turn-off. Recheck the [fast current veto](CREST.md) separately.
