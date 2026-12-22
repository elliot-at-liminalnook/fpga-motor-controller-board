# Let a connected coil slow the bounce before adding a powered correction

**A passive coil preserved 15 of 20 difficult grasps, including all four that passed with fixed support.** Adding voltage sped up decay in the small-motion model. It also moved the support too far. With 0.15 mm allowed movement, adding voltage left only 10 successful grasps. Keep this optional mechanism off the list of mandatory controller hardware.

[Physical starting point and parts](COIL.md) · [Registered comparison](DRIVEN-TEST.md) · [Selected gains](../../reve/evidence/driven-chosen.csv) · [All grasp results](../../reve/evidence/suspended-groups.csv) · [Corrective voltage](../../reve/controller/damper.h) · [Independent paired solver](../../reve/lab/suspended.c)

## An attractive control result failed the mechanical test

Model the carriage, the object and the coil together. Include the movement of 8 g at the sensor. At each 1 ms update retain a fraction of the old force change and add the remaining fraction of the new one. Apply a voltage in opposition. At the 1.5 mm limit for the H2W coil, keeping 95% and commanding 0.875 V per newton increased the slowest amplitude decay from 9.55/s to 27.51/s. That shortens the time to reach 37% of the original vibration from 105 to 36 ms. Moving the measurement seven milliseconds into the past reduced the nominal worst case to 6.1/s.

Of 1,300 combinations, 823 produced growth or no decay on at least one of 200 sticking-load cases. The comparison includes an extra 0.15 Ω of bridge and connection resistance. A second time calculation reproduced 16 signed responses to below 2.1 × 10⁻¹³ in the state comparison. Those checks establish consistency for small motion. A slipping object changes which part of the mechanism transmits force.

## Keep both the stroke and the broken wire in view

Reintegrate the vertical load, motor, friction, floor, energy and original alarm on the paired 2.8 s histories. Reject comparisons when changes in the alarm would have changed the assumed normal grip. The added controller can act only 22–200 ms after the alarm. It has a 1.5 V ceiling, a separate 0.50 A observation limit and an assumed external movement check. Withdrawal in this test leaves a closed resistive winding. A broken conductor was tested separately.

| Support | Comparable pairs of 20 | Physical recoveries | Over travel or current | Passed | Peak sag |
|---|---:|---:|---:|---:|---:|
| Fixed | 20 | 4 | 0 | 4 | 0 |
| H2W 6× passive | 20 | 14 | 0 | 14 | 317 µm |
| H2W 6× active | 20 | 14 | 3 | 13 | 376 µm |
| H2W 6× open wire | 15 | 0 | 3 | 0 | 447 µm |
| Dayton 3× passive | 19 | 13 | 0 | 13 | 433 µm |
| Dayton 3× active | 19 | 13 | 0 | 13 | 534 µm |
| H2W 10× passive | 20 | 15 | 0 | 15 | 139 µm |
| H2W 10× active | 20 | 15 | 6 | 10 | 153 µm |
| Dayton 5× passive | 20 | 15 | 5 | 10 | 160 µm |

Totals by failure overlap. Sixfold and threefold cases allow 1.5 mm, tenfold and fivefold cases allow 0.15 mm. The 10× passive case needs a preloaded 27,000 N/m spring and an idealized guide. Peak current was 18.35 mA. The tightest limit leaves about 11 µm for all unmodeled errors. Friction, compliance, lever alignment and preload may erase that margin. The open-wire case approximates high resistance. This mechanism cannot prove support without power.

Across 480 comparisons the maximum numerical energy residual was 4.1 × 10⁻¹² J or less. The untouched fixture reproduced every original alarm and force sample. Explicit withdrawal, invalid readings, a stale flag and a malformed voltage stopped all 20 per injection. The case that actually took 4 ms but claimed one remained undetected by the age check. Only an independent timestamp can establish freshness.

These are eight development and twelve selection attempts chosen around the sliding boundary. The passive result was 6/8 and 9/12. Different objects and a revised contact law may reverse the conclusion. Keep [the broader trial](BOUNCE.md), [unseen slide estimate](FALL.md) and [ten-family score](GRIP.md) separate. Choose a direct stroke witness and characterize actual passive damping before proposing electronics for a powered support.
