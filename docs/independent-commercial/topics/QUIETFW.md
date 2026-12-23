# Retune the force loop first. Averaging current readings in firmware is a second step

Revised 2026-12-22 06:49 UTC after an outside review. Nothing was measured on hardware. Labels: **estimate** (from data sheets and drawings), **our simulation**, **vendor code executed** (the maker's real control source ran against our simulated motor and joint), **published measurement**.

## Finding

**On a cable finger, a stronger force loop does what we thought needed new firmware.** With one equal search for every drive, a stock moteus c1 at its finest current range (`csa_gain` 40) held force on 20 to 23 of 24 units at all four noise settings that enter after the amplifier. Revision E held 20 to 24. We cannot tell them apart. The object was fairly soft, 2.5 N/mm.

**Our firmware change added nothing measurable there.** It averages 16 readings inside the chip. It helped in two harder places: the tendon finger at high noise (3 to 10 of 24), and an 8 N/mm object if noise is new at every reading (0 to 8 of 12).

**Firmware alone still fails on hard objects.** At 20 N/mm no c1 with its original resistors passed a unit. Three 20 mΩ sense resistors passed 12 of 12 there and led or tied nearly everywhere ([QUIETHW](QUIETHW.md)). So the order is: retune, then change resistors. Averaging is optional.

**Larger resistors need a revised c1 board.** *Corrected on 2026-12-22*. Swapped alone, they let a shorted motor lead overstress the driver chip ([short circuits](SHORT.md)). Wherever this page says 20 mΩ, it means that revised board.

**Two claims are withdrawn:** "at high noise the cable finger fails completely" and "firmware will not do near 4.5 codes". Both came from a weak force loop that we had held fixed.

## How noisy is one reading?

RMS (typical size of the wobble) for one phase-current reading, an **estimate**. Nobody has measured a c1. A *code* is the smallest step the converter can read: 20 mA on a c1 at gain 20, 10 mA at gain 40, 1 mA with 20 mΩ resistors at gain 40, and 4.9 mA on Revision E.

| | Low, parts only | Middle | High |
|---|---:|---:|---:|
| c1 as sold, gain 20 | 22–30 mA | 45 mA | 92 mA |
| c1, gain 40 | 14–21 | 26 | 48 |
| c1, gain 40, 16 averaged, if unexplained noise *changes* at every reading | 6–7 | 8 | 13 |
| The same, if that noise *repeats* through one switching cycle | 6–7 | 18 | 44 |
| c1, 20 mΩ resistors, gain 40 | 1.4–2.1 | 2.6 | 4.8 |
| Revision E, planned board, 75 readings averaged per update | 1.3 | 1.6–4.8 | 2.8–12 |

"Middle" and "high" give every board the same unexplained noise in codes. That is an assumption, not a finding.

| Part, c1 at gain 20 | Size | Source |
|---|---:|---|
| Converter, including rounding | 0.62 codes; 0.81 at the data sheet minimum | STM32G474 DS12288 Rev 6, tables 71 and 68 |
| Amplifier, **if** 40 nV/√Hz | 0.88 to 1.38 codes | DRV8323 SLVSDJ3D p. 16–17. **That sheet gives no noise figure.** 40 is the INA240's, borrowed |
| Pickup from switching, slow drift | Not predictable from paper | |

The amplifier range comes from two typical figures in one data sheet. 10 MHz ÷ gain gives the smaller bandwidth. Settling to 1% in 600 ns gives one 2.4 times wider. We now use the wider, noisier one.

**The parts do not explain the maker's boards.** They predict 1.1 to 1.2 codes for the n1 and r4.11. The maker's plots show 1.6–2.2 on quiet channels and 4.2–4.7 on one n1 channel near zero current (**published measurement**, read from plots). So we add the missing part: "middle" is 2.06 codes and "high" is 4.5, at gain 20.

## Finger results

**Vendor code executed** for moteus, project code for Revision E. Every drive got the same search: ten force-loop settings, then two current-loop speeds, on separate development units. The final units had not been used by any study or reviewer. The force sensor gives 1,000 readings a second.

**Holding 0.05 to 1 N, cable finger, 2.5 N/mm object:**

<!-- equal cable -->
| Drive | Low | Middle, repeats | High, repeats | High, changes | Middle, repeats, enters before amplifier |
|---|---:|---:|---:|---:|---:|
| c1 as sold | not run | 21 of 24 | not run | not run | not run |
| c1, setting 40 | 23 of 24 | 22 of 24 | 21 of 24 | 20 of 24 | 15 of 24 |
| c1, setting 40, 16 averaged | 24 of 24 | 21 of 24 | 22 of 24 | 23 of 24 | 20 of 24 |
| **c1, 20 mΩ, setting 40** | 24 of 24 | 22 of 24 | 24 of 24 | 24 of 24 | 22 of 24 |
| Revision E | 24 of 24 | 22 of 24 | 20 of 24 | 21 of 24 | 24 of 24 |
<!-- end -->

**The same job, tendon finger:**

<!-- equal tendon -->
| Drive | Middle, changes | Middle, repeats | High, repeats | Middle, repeats, first try |
|---|---:|---:|---:|---:|
| c1 as sold | not run | 12 of 24 | not run | 10 of 24 |
| c1, setting 40 | 18 of 24 | 17 of 24 | 3 of 24 | 18 of 24 |
| c1, setting 40, 16 averaged | 15 of 24 | 17 of 24 | 10 of 24 | 18 of 24 |
| **c1, 20 mΩ, setting 40** | 23 of 24 | 23 of 24 | 19 of 24 | 22 of 24 |
| Revision E | 20 of 24 | 15 of 24 | 13 of 24 | 16 of 24 |
<!-- end -->

**1 gram-force steps on 4.5 N, cable finger:**

<!-- equal steps -->
| Drive | Middle, repeats |
|---|---:|
| c1, setting 40 | 2 of 12 |
| c1, setting 40, 16 averaged | 3 of 12 |
| **c1, 20 mΩ, setting 40** | 6 of 12 |
| Revision E | 9 of 12 |
<!-- end -->

- **Differences under about 6 passes of 24 can be luck.** We made many comparisons and did not correct for that.
- **Tendon, middle noise:** the c1 at gain 40 and Revision E cannot be told apart (exact paired chance 0.7 or more).
- **Tendon, high noise:** Revision E beats the unpatched c1, 13 to 3 (chance 0.002). Against the patched c1, 13 to 10 is not separable. The 20 mΩ c1 led with 19.
- **Steps of 1 gram-force stay open.** Revision E passed most, 9 of 12. It beats the unpatched c1 (chance 0.04), but the 20 mΩ c1's 6 is within luck. Our earlier "13 of 24 against 5" counted the same 12 units twice and is withdrawn.
- **"First try" is a warning about tuning.** Four development units gave Revision E poor settings. We saw this after scoring, so we searched again with ten for every drive and scored on new units. The picture did not change.
- **Why TASKS.md looks different:** [TASKS.md](../TASKS.md) found the cable c1 failing at 2.1 codes. Its force law had no direct term, which adds a share of the present force error at once. It also gave Revision E noise that never repeats. Its advice to measure a c1 still stands.
- **[SHOWDOWN](SHOWDOWN.md) compares equal milliamperes** and a Revision E at 3 mA. Here Revision E gets as many codes as the c1, so it is noisier. SHOWDOWN's 1 ms loop also ties only at low noise.

**The stronger loop has a price.** It fitted this one object. In the test with four objects ([QUIETHW](QUIETHW.md)) it failed at 8 N/mm on the 2 mΩ boards. We did not test what it does when the finger loses contact.

## Slow noise and where noise enters

We added a slow 40 Hz wobble, RMS, to middle noise and searched again. "10 mA on each" is unfair to larger resistors, because the same volts give fewer milliamperes there. "Same volts" means 20 µV at the resistor: 10 mA on a stock c1, 4 mA on Revision E and 1 mA with 20 mΩ.

<!-- equal wobble -->
| Drive | Cable, 10 mA on each | Cable, same volts | Tendon, 10 mA on each | Tendon, same volts |
|---|---:|---:|---:|---:|
| c1, setting 40, 16 averaged | 7 of 16 | not run | 2 of 16 | not run |
| **c1, 20 mΩ, setting 40** | not run | 15 of 16 | not run | 12 of 16 |
| Revision E | 5 of 16 | 14 of 16 | 1 of 16 | 6 of 16 |
<!-- end -->

- **At 10 mA the tendon finger nearly always fails, on either drive.** The earlier claim "all drives failed, Revision E included" holds only for the tendon and only at equal milliamperes.
- **At equal volts, both boards with larger resistors do well on the cable.** The tendon stays harder. That is an advantage of the resistor, not of the controller.
- **Averaging cannot remove slow noise.** On a locked shaft a 20 mA wobble came through as 20 mA of real current.
- **Noise that enters before the amplifier** doubles in codes at gain 40. Here Revision E passed 24 of 24 and beat the unpatched c1's 15 (chance 0.004). Part of that is our search: the strongest loop, tried afterwards on the same units, gave that c1 21. The patch gave 20 and larger resistors 22. The earlier warning that most of the gain disappears came from the weak loop.

Real current wobble on a locked shaft, 100 mA asked, middle noise that repeats:

| | Current loop | Whole | Below 100 Hz |
|---|---:|---:|---:|
| c1 as sold | 1,100 Hz | 13.6 mA | 3.1 mA |
| c1, gain 40 | 200 Hz | 3.3 | 2.0 |
| c1, gain 40, 16 averaged | 200 Hz | 2.4 | 1.5 |
| Revision E | 1,100 Hz | 2.0 | 0.6 |

Hand calculation and simulation agree within 25%. The real loops have delay, which the hand formula leaves out.

## The firmware change

Read from `vendor/moteus/fw/bldc_servo.cc` at `dfd74db`: stock firmware takes one reading per phase per switching cycle, and rounds the zero down to a whole code. It runs the converters at 85 MHz. The data sheet limit is 52 MHz with all of them running (table 66).

The chip can add up 2 to 256 readings by itself (RM0440 p. 651–657). Our [patch](../../../independent/commercial/studies/quietfw/oversample.patch) adds one setting, `servo.adc_cur_oversample`. At 1 it leaves the maker's converter setup alone. Above 1 it slows the converters to 42.5 MHz and keeps 1/16 of a code.

| Readings averaged | Time | Extra processor cycles | Share of a 30 kHz step used | Usable voltage at 30 kHz | At 20 kHz |
|---:|---:|---:|---:|---:|---:|
| 1, stock at gain 40 | 0.2 µs | 0 | 70% | 70% | 80% |
| 4 | 1.4 | 210 | 73% | 70% | 80% |
| 8 | 2.8 | 450 | 78% | 59% | 73% |
| 16 | 5.6 | 930 | 86% | **25%** | 50% |

- **The cost is top speed.** Current is readable only while the low-side transistors are on.
- **Use 20 kHz switching with 16 readings.** 86% of a step is too full; [FIRMWARE.md](../FIRMWARE.md) already found late replies there. These times are **estimates**, and the finger runs used 30 kHz.
- **Close readings partly repeat each other.** The amplifier's memory is 0.28 to 0.66 µs at gain 40, and our readings are 0.35 µs apart.

**The review found a fault in the patch, now fixed.** The manual allows writing sampling times only while a converter is enabled and not converting (RM0440 21.4.10, p. 608). The maker writes them after starting. Our first patch wrote them before enabling, which is also outside the rule. It now stops each converter, writes, reads back and restarts, and refuses to run if a value did not stick. The manual also says nothing in the chip blocks such writes. So the maker's setting may well work; only a chip can tell.

## The one measurement that would settle it

**Record raw current codes from one c1 for ten seconds, switching at zero volts, with no motor connected.**

**The c1 can stream them.** Its second auxiliary connector has serial pins C and D (`docs/integration/uart.md`). Setting `aux2.uart.mode` to 3 selects per-cycle debug output (`docs/reference/configuration.md`, marked undocumented there). `servo.emit_debug` bits 4 to 6 pick the three raw codes (`bldc_servo.cc:1151-1158`). That is 7 bytes per step, about 2.1 Mbit/s at 30 kHz. We read this in the source and did not try it.

| Buy | Price |
|---|---:|
| moteus c1 | $69 |
| USB to CAN adapter | 39 |
| Supply with a current limit | 80 |
| Fast serial adapter | 25 |
| Multimeter | 35 |
| Cut-off switch, 5 A fuse, ready-made power lead, insulation | 50 |
| **Total** | **$298** |

Prices are from [ARCHITECTURE.md](../ARCHITECTURE.md) and [MEASURE.md](../MEASURE.md), not rechecked. *Corrected on 2026-12-23:* the first list, $213, left out the meter, switch and fuse. Do not power a drive without them.

**Follow the steps of [First joint, part A](FIRSTJOINT.md#checklist-for-a-beginner-in-order) and take the verdict from its program, not from this page.** A "change resistors" needs a second recording that agrees. The same recordings can also show:

1. Record at gain 20, then 40. If codes double, noise enters before the amplifier.
2. Average the recording down to 100 Hz. This is the part no firmware can remove.
3. Load the patch and compare 4 with 16 readings, which use the same converter speed. This separates "changes" from "repeats".

What to do then, read off our runs and not proven:

| Finger and object | Low or middle noise, up to about 2.6 codes at gain 40 | High noise, about 4.8 codes at gain 40 |
|---|---|---|
| Cable, objects near 2.5 N/mm or softer | Gain 40 and a stronger force loop | The same. If noise doubles with gain, prefer 20 mΩ |
| Tendon | Gain 40. 20 mΩ resistors if you need more margin | 20 mΩ resistors. Averaging helps less |
| Objects of 8 N/mm or harder | 20 mΩ resistors | 20 mΩ resistors; not run on real code at this noise |
| 1 gram-force steps | Not settled. 20 mΩ is the best c1 option | Not run |

Slow noise matters more than fast. First joint's program says "change" above 8.0 mA of slow noise for our mix of finger jobs, and "fine" below 5.4 mA. Larger resistors need the revised board.

One board does not show the spread between boards. The maker says about 2% of boards once failed its noise test ([EVIDENCE-DRIVES.md](../EVIDENCE-DRIVES.md)).

## Choices compared

Scores are our judgment, 0 to 5.

| Choice | Open | Can be simulated faithfully | Cost |
|---|---:|---:|---|
| c1, gain 40 and a stronger force loop | 5 | 4 | About a day of tuning (**estimate**). Half the current range |
| c1, 20 mΩ resistors | 5 | 4 | A revised c1 board with protective parts ([QUIETHW](QUIETHW.md)). The swap alone, $3 and 6.5 hours, is not safe in a short. Reads only ±1.75 A |
| c1 with our patch | 5 | 3: converter timing is not simulated | About a week to port and prove (**estimate**), and top speed |
| Revision E small board | 5 | 2: no board, noise assumed | A whole board |

## What the review changed

| Objection | Result |
|---|---|
| The high-noise failure came from a weak force loop | Right. Reproduced, rerun, claim withdrawn |
| The patch is not needed for cable holding force | Right |
| Tuning effort was unequal | Right. One search for all now. The first run is kept in `results.json` |
| Slow noise: equal milliamperes is unfair to custom hardware | Right. Both cases shown |
| 1 gram-force lead was double counted | Right. Still not settled |
| Amplifier bandwidth too low | Right for the c1. **Partly rejected** for the check: the n1 and r4.11 carry a DRV8353, which settles in 1,000 ns, not 600 (SLVSDY6A p. 14). Their quiet channels stay 1.3 to 1.7 times above our estimate, so they are not "nearly explained" |
| Patch wrote registers at a forbidden moment | Right. Fixed |
| Noise before the amplifier skipped Revision E | Right. The model exempted it. Fixed and rerun |

## Check it

From the repository root, after `independent/commercial/studies/tasks/build.sh` and `studies/quiethw/build.py`:

```
independent/commercial/studies/quietfw/build.sh
export PYTHONPATH=. ; L="independent/commercial/bin/light python3 -B -m independent.commercial"
$L.tests.test_quietfw
$L.studies.quietfw.equal work      # repeat, or run several at once, until "nothing left"; then: save, write
$L.studies.quietfw.study wander    # repeat until it stops saying "more left"
(cd independent/commercial && bin/light python3 -B -m studies.quietfw.budget)
```

Results: [`equal.json`](../../../independent/commercial/studies/quietfw/equal.json), [`budget.json`](../../../independent/commercial/studies/quietfw/budget.json), [`wander.json`](../../../independent/commercial/studies/quietfw/wander.json), and the superseded first run in [`results.json`](../../../independent/commercial/studies/quietfw/results.json). Every firmware substitution is listed in [`patch_fw.py`](../../../independent/commercial/studies/quietfw/patch_fw.py). The vendor files are unchanged.

## What this does not show

- **No hardware.** Motor, finger, sensor and noise are our models. All drives share their errors.
- **The patch has never run on a chip.** It compiled for a PC, with converter registers replaced by our stand-in. The adding-up is our model of the manual.
- **One safety check becomes weaker with the patch.** The firmware checks that the transistors are off at the first reading only. Later readings are protected only by the voltage limit. Fix this before use.
- **Revision E's noise is assumed too.** Its amplifier also sees full switching edges, which we did not model.
- **Few units:** 24 for holding force, 12 to 16 elsewhere. The search itself has luck in it, as the first try showed.
- **Not covered:** loss of contact with the stronger loop, other motors, the gearless finger, heat, 20 kHz runs, gram-force steps at high noise, and patched timing beside CAN traffic.
- **Unexplained:** in our first run, a slower current loop cost the c1 tendon passes even without noise, 7 of 16 at 200 Hz against 16 at 1,100 Hz.
