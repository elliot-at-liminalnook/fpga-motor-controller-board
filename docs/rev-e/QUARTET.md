# Calibrate the supply path as well as each motor

**Investigate a 10:1 reduction for an M8325s joint needing 38.4 N·m before gear loss at 24 rad/s.** Across eight fresh four-motor groups the modeled current correction cut the worst torque variation from 5.80% to 1.85%. But raising the shared path from 10 to 12 mΩ changed the number clearing the electrical checks from **eight to zero**. A good calibration on one unloaded motor cannot establish group capability.

[Comparison](QUARTET-TEST.md) · [144 selections](../../reve/evidence/quartet-groups.csv) · [24 rankings](../../reve/evidence/quartet-rank.csv) · [264 subsequent trials](../../reve/evidence/quartet_fresh-groups.csv) · [individual measurements in the simulation](../../reve/evidence/quartet_fresh-drives.csv.gz)

## Use each motor's own torque constant

At a nominal 0.083 N·m/A the 38.4 N·m request needs 57.8 A at 8:1, 46.3 A at 10:1 or 38.6 A at 12:1. The [host conversion](../../reve/controller/effort_profile.py) uses each motor's generator calibration and returns a refusal before rounding if the chosen command requires more than its compatible current. This comparison uses 60 A for constant current, 49.999 A with the [quarter correction](BEAT.md). The latter needs room for a 20% adjustment. Test at both current signs. Never automatically increase the permitted range.

Three changes occur with increased reduction. Current falls, generator voltage rises and any motor inertia appears larger at the joint by the square of the ratio. At 10:1 the motor contribution to joint inertia is 1.56 times the 8:1 example. A 12:1 design fails the independent speed comparison at 24 rad/s on all 24 selection trials, even though the electrical histories look usable. At the lower demand the fixed rule favors 8:1 when it can provide the effort. This study treats lower reduction as a preference for interaction. A costed gear design, speed rating, impact, efficiency, friction, torque measurement and [mechanical support](HOLD.md) could reverse it.

## A few more milliohms change the result

The [confirmation rule](QUARTET-FRESH.md) uses eight fresh groups of four simultaneous motors. Exercise a 10 ms push and a 30 ms braking demand of −19.2 N·m, with the [shared 42 V model](HUB.md) and a single braking switch across 1 Ω. The table counts groups clearing *all* commissioning, voltage, current, switching and mean effort screens out of eight. Standard branch wiring means 0.5 µH, 20 mΩ **per branch**, plus the choked inlet. Resistances in the headings are additional shared supply resistances. Each group is replayed across columns.

| Speed | Effort before loss | Selection | Near at 5 mΩ | Standard at 5 mΩ | 10 mΩ | 12 mΩ | 15 mΩ |
|---:|---:|---|---:|---:|---:|---:|---:|
| 20 rad/s | 31.5 N·m | 8:1 constant | 8 | 8 | 8 | 8 | 8 |
| 20 rad/s | 38.4 N·m | 10:1 corrected | 8 | 8 | 8 | 8 | 0 |
| 24 rad/s | 31.5 N·m | 8:1 constant | 8 | 8 | 8 | 8 | 0 |
| 24 rad/s | 38.4 N·m | 10:1 corrected | 8 | 8 | 8 | 0 | 0 |

At the upper demand and speed the worst local minima were 40.47, 40.019, 39.85 and 39.57 V for standard leads from 5 through 15 mΩ. At approximately 105 A, just 2 mΩ adds 0.21 V drop. **Treat the 10 mΩ example as unresolved.** A 19 mV margin cannot cover an unmeasured supply, connector and alarm threshold. The circuit does not include the full power cost of [isolation](INTERRUPT.md). The near, standard and longer leads are assumed installed electrical characteristics, not cable length guarantees.

The same 16 high-demand groups at 5 and 10 mΩ passed with constant current at 10:1 too. The largest standard deviation over the push or brake, divided by target magnitude, was 5.80% with constant current versus 1.85% with compensation. Every paired comparison improved. The worst swing during the push fell from 5.65 to 1.52 N·m. Worst phase current increased from 52.87 to 55.24 A. Both gave mean errors under 0.3% after the first 2 ms, much smaller than the assumed physical uncertainty. This is **gear-scaled motor torque in the model**. The controller never reads that number.

At 5 mΩ the same corrected groups gave about 54.08 J of total inward shaft work on braking, 49.94 J returned at the feeder boundaries during that interval and 50.86 J in the brake over the whole event. The windows differ. The brake can keep drawing after the command ends. Each parallel 2 Ω element would average 50.86 W at two cycles per second under ideal sharing. Four local capacitors can also see over 22 A combined root mean square current during the boost. A 10 ms waveform cannot qualify them for [long repeated demand](BRANCH.md).

## Ask about the wiring before promising force

Measure the change in voltage at the distribution point with independently measured signed total current. Compare each local terminal against the distribution point at the same time. This distinguishes common source resistance from branch loss. Add the worst accepted voltage error, connector aging, source dynamics and a separate fault allowance. Use prior externally reviewed low-energy steps only. A stationary motor test alone cannot cover the moving electrical load or establish a safe energy sink. Display the achievable **simultaneous** envelope, refuse requests outside it and suggest the limiting route, a smaller demand or a different reduction. No live testing is authorized.

Of 64 independent challenges, 43 cleared the numerical screens. Long leads lost four groups below 40 V. A different thick lead produced 120.22 A at the source in one, above 120 A. Halving the 800 µF common capacitance led to the shortest brake cycles corresponding to 22.5–23.0 kHz in all four, above the 15 kHz comparison. The 5% resistance variation, including a higher threshold and 50 µs delay, did not cross the voltage screens with the chosen leads. In all 12 trials with a broken element, temperature disabling or total sink loss, the common bus exceeded the 58 V model region. None qualifies as a successful stop. [Eight refinements](../../reve/evidence/quartet_fresh-grid.csv) shifted extrema by under 4.3 mV and 11 mA, with no change to a verdict.

The [following investigation](SHED-TEST.md) asks what happens to braking when an explicitly coasting-permitted application reduces return before a stop. It cannot replace an independent veto or catch.
