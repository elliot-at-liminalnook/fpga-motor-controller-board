# What does faster switching buy?

**For the robot motors we checked, very little that a bought drive cannot already give.** Motor plus drive heat is least somewhere between 11 and 50 kHz, depending on motor, drive size, load and an uncertain iron-loss figure. Stock drives cover most of that range, and missing the best rate costs little: at most 3 W at 24 kHz in our cases.

**One small ironless motor is the exception, and near top speed it is harder than we first reported.** At its maker's own torque rating and 10,000 rpm on 48 V, a 100 kHz drive leaves it no continuous torque. One bought route gives most of the rated torque on paper: a drive that switches at 200 kHz. **A VESC with three added inductors no longer does.** We had given it too short a calculation delay. With the delay its maker states it keeps running, but reaches only about half the rated torque within the heat limit, and is close to losing control. moteus with those inductors lost control of the current and shut down. ODrive's own engineer puts that speed out of its reach.

Written 2026-12-21, corrected 2026-12-22 after an independent review, VESC runs repeated 2026-12-22 04:47 UTC with the longer delay. Everything here is simulation, maker's data or estimate. We measured nothing.

## The idea

A drive makes a voltage by switching the supply on and off thousands of times a second. The current therefore zigzags around its wanted value. That zigzag is **ripple**. **Inductance**, in µH, is the motor's resistance to rapid current change.

- Ripple current halves when switching rate or inductance doubles, or when supply voltage halves. The winding heat it makes falls by four.
- Heat in the motor's iron falls only slowly with rate.
- The drive's own switching heat rises in step with the rate, or faster.

Currents below are peak phase amps unless marked RMS.

## Ordinary robot motors

Motor heat is ripple heat in copper plus an estimate for iron. Drive heat is switching only, for the large moteus x1 board. Rated current, working speed.

| Motor and speed | Motor heat at 15 / 60 / 100 kHz | Drive heat at 15 / 60 / 100 kHz |
|---|---|---|
| M8325s, 9.9 µH, 917 rpm | 11.5 / 5.3 / 4.1 W | 6.8 / 30.2 / 54.9 W |
| MAD 8318, 8 µH, 1,500 rpm | 16.8 / 7.7 / 5.9 W | 5.8 / 25.7 / 46.6 W |
| mj5208, 32 µH, 2,000 rpm | 3.0 / 1.5 / 1.1 W | 1.9 / 8.0 / 14.2 W |

The best rate moves with load, drive size and iron loss. Published ring tests suggest our iron figure may be up to 2.2 times too low, so we also doubled it. Ranges cover every moteus board size that suits the motor.

| Rate with least total heat | Rated current | Half current | Same two, iron loss doubled |
|---|---:|---:|---:|
| M8325s | 14 kHz | 21–22 | 21–22 and 30–33 |
| MAD 8318 | 20–21 kHz | 28–31 | 29–31 and 40–45 |
| mj5208 | 11–18 kHz | 17–28 | 21–28 and 28–42 |
| be8108, 41 µH | 16–22 kHz | 22–33 | 25–33 and 32–50 |

The minimum is shallow. A fixed 24 kHz costs at most 2.8 W over the best rate, and 30 kHz at most 3.5 W. 100 kHz costs up to 41 W.

## What it is worth in torque

Continuous motor torque before gears, in N·m. "Drag" is the motor's own measured friction and iron loss when turning.

| Motor | Drag ignored: 15 / 60 / 100 kHz | Drag included: 15 / 60 / 100 kHz |
|---|---|---|
| M8325s | 2.97 / 3.16 / 3.20 | no drag data |
| MAD 8318, 1,500 rpm | 1.72 / 2.09 / 2.15 | 0 / 0.43 / 0.68 |
| mj5208 | 0.307 / 0.332 / 0.338 | 0.234 / 0.267 / 0.273 |
| be8108 | 0.665 / 0.704 / 0.712 | 0.486 / 0.538 / 0.549 |

With drag ignored, going from 60 to 100 kHz adds 1–3%. **The MAD 8318 shows a second case where rate matters.** In still air at 1,500 rpm, drag alone uses 27 of its 36 W, so 60 to 100 kHz adds 57% to the little that is left. More airflow, less speed or a lower supply voltage is probably the cheaper cure.

## The exception: one 51 mm ironless motor

This is the Alva STM-51-12-M in two windings. The maker rates it at **0.094 N·m continuous, unmounted, in still air**, which is about 5 W of winding heat. The same page lists 25 W continuous loss. With its own 12.5 °C/W that would be a 312 °C rise, so 25 W needs far better cooling. We show it as "well cooled"; that thermal path is not ours to promise.

Bare motor on 48 V. Torque is what remains after ripple heat, with no drive voltage limit.

| Winding and speed | | 24 kHz | 30 kHz | 60 kHz | 100 kHz | 200 kHz |
|---|---|---:|---:|---:|---:|---:|
| 4.5 µH, 10,000 rpm | Ripple heat | 108 W | 69 W | 17 W | 6.2 W | 1.6 W |
| | Torque, maker's rating | 0 | 0 | 0 | 0 | 0.078 |
| | Torque, well cooled | 0 | 0 | 0.115 | 0.180 | 0.202 |
| 4.5 µH, 4,000 rpm | Ripple heat | 49 W | 32 W | 8.2 W | 3.0 W | 0.7 W |
| | Torque, maker's rating | 0 | 0 | 0 | 0.062 | 0.087 |
| 18 µH, 5,000 rpm | Ripple heat | 24 W | 16 W | 4.4 W | 1.6 W | 0.4 W |
| | Torque, maker's rating | 0 | 0 | 0.038 | 0.077 | 0.090 |

**What bought drives can do at the maker's rating, on 48 V.** "+33 µH" means one inductor in each motor wire.

| Drive | 4.5 µH at 4,000 rpm, bare / +33 µH | 4.5 µH at 10,000 rpm, bare / +33 µH |
|---|---|---|
| ODrive S1, Pro (24 kHz) | 0 / 0.087 N·m | Out of reach: 3,000 electrical turns a second against a practical 1,000–1,200 |
| moteus (15–60 kHz) | 0 / 0.093 | 0 / heat allows 0.07–0.09, but control is lost |
| VESC 6 (to 30 kHz) | 0 / 0.087 | 0 / 0.044–0.050 with its real control delay. Heat alone would allow 0.082 |
| Novanta Everest S (100 kHz) | 0.062 / 0.093 | 0 / 0.093 |
| Novanta Denali | 0.087 / 0.094 at 200 kHz | 0 / 0.093 at 100 kHz. At 200 kHz it can use only 78% of the supply; this needs 84% |
| Novanta Capitan (200 kHz) | 0.087 / 0.094 | **0.078** / 0.094 |

These come from heat and voltage limits only, except the VESC figures with inductors, which also use the control runs below. In those runs moteus with inductors gets 0.085 N·m at 4,000 rpm, not 0.093. We could not run ODrive's current or Novanta's firmware.

**moteus settings matter, but do not rescue the bare motor at top speed.** It must reserve time each cycle to measure current. The default amplifier gain of 20 leaves 64% of the supply usable at 60 kHz; gain 10 leaves 76% and gain 5 leaves 82%, with more current noise. Even at gain 5 and 54 V, its absolute maximum, ripple heat is 20 W against 5 W. The 18 µH winding does reach 5,000 rpm on moteus, which we earlier denied.

## Can their control loops keep up?

We ran the makers' real control code on our simulated motor, 4.5 µH winding, 48 V, asking for 2.97 A.

| Setup | 4,000 rpm | 8,000 rpm | 10,000 rpm |
|---|---|---|---|
| moteus c1, 25 kHz, +33 µH | 2.88 A | 2.53 A | **Shuts down**, 4 of 4 runs |
| moteus c1, 30 kHz, +33 µH | 2.87 A | **Runs away** | **Shuts down**, 4 of 4 runs |
| VESC 6, 30 kHz, +33 µH | 2.87 A | 2.45 A | **2.17 A** ideal, 2.11–2.12 A on three imperfect units, plus 2.7 A that makes no torque |
| VESC 6, 30 kHz, bare | 4.75 A | Over-current trip | Over-current trip |
| Same VESC with inductors, delay too short (our first version) | 2.95 A | 2.86 A | 2.79 A |

**Why moteus fails:** at 10,000 rpm the motor turns 43–54 electrical degrees between measuring the current and applying the answer, and its loop does not correct for that. A separate hand model predicts trouble from 8,500 rpm at 25 kHz and 7,000 rpm at 30 kHz, which matches. Adding inductance lowers the limit. Its manual allows 4,000 electrical turns a second; our failure is at 2,400–3,000 with inductors.

**Why the VESC delivers less than it reports:** its maker states about 25 µs per calculation. At 30 kHz a new voltage can load 16.7 µs after the reading or 33.3 µs after, so it must be 33.3. We first used 16.7. With the longer delay the drive reports 2.97 A at 10,000 rpm but 29% of the torque is missing, and winding heat is 63–76% over the rating.

- The voltage stands still while the rotor turns under it, so the current is right at the instant it is read and wrong on average. A hand model of that alone gives 1.07 A of useless current. The simulation gives 2.73. **We have not explained the rest.**
- **It is near its limit.** With *dead time* (the pause when both switches are off) removed, and nothing else changed, the same run trips on over-current.

The VESC needed its speed limit raised from the default 100,000 to 200,000 electrical rpm, the most its settings allow. Bare, while they run, both drives deliver far more current than they report.

## What the inductors cost

They remove ripple heat well: 108 → 2.1 W at 24 kHz. They also cost peak torque, because an inductor stops working above its saturation current. ODrive's engineer advises saturation at 2–3 times the largest current you will command. Peak torque of the 4.5 µH motor is 1.04 N·m for one second, at 23.8 A RMS (33.7 A peak).

| 33 µH part, one per wire | Saturation | Most torque before saturation, no margin | Price each |
|---|---:|---:|---:|
| Vishay IHLP6767GZ | 9 A | 0.29 N·m | CAD 5.73 |
| Codaca CPD3119, 31 × 19 × 33 mm | 21.5 A | 0.68 N·m | CAD 9.65 |
| Codaca CPEX4141L, 41 × 41 × 39 mm | 54 A | full 1.04 N·m | CAD 54.06, none in stock |

The motor itself weighs 44 g, so these are bulky beside it. **No measurement supports this fix.** The figures we first called a user's measurement were an ODrive engineer's simulation; ours agrees with it within 25%. Heat in the inductor's core is unknown and could overturn the answer.

## Quick rule

Multiply phase inductance in µH by rated peak amps. Ripple copper heat stays under 10% of rated heat, at any speed, above:

| Supply | 15 kHz | 30 kHz | 60 kHz | 100 kHz |
|---|---:|---:|---:|---:|
| 24 V | 180 | 90 | 45 | 27 |
| 48 V | 360 | 180 | 90 | 54 |

The M8325s scores 396 and the MAD 8318 279. The two ironless windings score 27 and 13. A maxon slotless motor scores 64; its ripple heat at 30 kHz is 3.8 W of a 5 W budget, but 3.1 W of that is an iron figure we know to be an upper limit. Inductance alone does not mark the hard cases.

For big outrunners that do not need top speed, a lower supply or more turns beats faster switching. The M8325s at 15 kHz falls from 11.5 to 1.5 W at 12 V, and then only just reaches 917 rpm.

## Current accuracy

Makers' control code on our simulated bench, M8325s, 10 A, 96 rad/s, eight simulated drives each.

**Do not choose a drive from this table.** It assumes each drive reads current at the ideal instant with no amplifier lag. With our later estimates of the real reading instants, on this motor and speed, VESC 6 was typically 624 to 730 mA wrong and moteus x1 113 to 114 mA ([Controllers](../CONTROLLERS.md)). *Added on 2026-12-23.*

| Drive and rate | RMS average error | Worst | 10–100 Hz noise, noisy sensor |
|---|---:|---:|---:|
| moteus x1, 15 / 30 / 60 kHz | 73 / 83 / 92 mA | 85 / 95 / 105 mA | 53 / 29 / 29 mA |
| VESC 6, 15 / 30 kHz | 85 / 163 mA | 107 / 187 mA | 33 / 22 mA |

"Noisy sensor" is 4.5 converter steps, close to the maker's own figure for x1. Nobody publishes one for VESC. Average accuracy got worse, not better, with rate. moteus gains no noise benefit above 30 kHz because its loop then runs every second cycle. A sample taken 100 ns off centre costs 54 mA at any rate.

## Torque ripple, sound and bearings

- **Joint torque:** below 0.002 N·m at the output of our 8:1 examples, assuming a stiff gearbox. Direct drive was not modelled.
- **Sound:** 10–15 kHz can be audible. We did not predict loudness.
- **Bearings:** switching can cause small discharges through bearing grease. We found no measurements at 48 V or below, so this risk is **unknown**.

## Does this justify a custom board?

Not for the ordinary motors. With **no** switching loss at 100 kHz, the M8325s and its drive would shed about 14 W less than at 15 kHz, and motor torque would rise 8%, from 2.97 to 3.20 N·m. moteus at 60 kHz already gives 3.16.

For the ironless motor near 10,000 rpm, the choice is narrow: one 200 kHz bought drive (Capitan, USD 577), or about half the rated torque from a VESC with bulky inductors. The Capitan is closed hardware. A project that needed that motor at that speed from an open drive would have a real reason for faster hardware. Revision E has not asked for one.

## What the review changed

All ten objections were checked against the original sources. None was rejected.

| Objection | Result |
|---|---|
| Ironless motor credited with 2.2 times its maker's torque | Valid. Now rated at 0.094 N·m. The claim that 100 kHz fixes it is withdrawn |
| Data sheet "not found" | Valid. It was linked in the thread we cited |
| ODrive shown running at speeds its engineer rules out | Valid. S1 (78% of supply), Pro (99%) and the speed limit now applied |
| A simulation described as a user's measurement | Valid. Relabelled; the test no longer picks a convenient voltage |
| moteus held to one gain and 48 V | Valid. Three gains and 54 V added. "Not at any setting" withdrawn |
| "11–20 kHz" too narrow | Valid. It is 11–50 kHz once small boards are included |
| 1–3% claim leaves out drag | Valid. Both columns shown |
| Inductors' lost peak torque missing | Valid. Priced above |
| Two windings called a class | Valid. Wording changed |
| Simple method read 27% high | Valid. Exact method used for both ironless windings |

Checking the inductor fix against real control code then exposed the moteus failure, which neither we nor the reviewer had seen. A later check of the VESC's delay withdrew that route too.

## What this does not show

- **Any real motor, drive or inductor.** The first useful check is winding temperature at fixed speed and load while only the switching rate changes. It needs a motor, moteus, supply, load and temperature sensor; none are owned.
- **That the VESC route works at all in practice.** It is one motor, four simulated runs, fixed speed, near the edge of control. Starting, braking and speed changes were not tried, nor any setting that might make up for the delay.
- **That moteus must fail.** Its delay between measuring and acting is worked out from the maker's emulator count, not documented. At 25 kHz the margin is only 0.5 µs.
- **Whether Novanta or current ODrive firmware controls current well at these speeds.** Novanta's current limits at 100 and 200 kHz are graphs we did not read.
- **Heat in magnets, rotor steel and inductor cores, and extra winding loss at high frequency.** None is modelled. All could make ripple worse than shown.
- **Accurate iron loss.** It comes from makers' measured drag, which may already include some ripple loss. The M8325s value is scaled from another motor.
- **Drive heat at 100 kHz.** The maker fitted its formula from 15 to 60 kHz. We modelled no faster transistors.

## Reproduce

From `independent/commercial`:

```
bin/light python3 -m studies.ripple.run         # results.json, grid.csv; 17 s
bin/light studies/ripple/build_vesc.sh          # once; GPL VESC code
bin/light python3 -m studies.ripple.highspeed   # highspeed.json; 20 s
bin/light python3 -m studies.ripple.vendor      # vendor.json; 80 s
bin/light python3 -B -m unittest tests.test_ripple
```

Sources and access dates are in [sources.tsv](../../../independent/commercial/studies/ripple/sources.tsv). Motor values are in [motors.json](../../../independent/commercial/studies/ripple/motors.json).
