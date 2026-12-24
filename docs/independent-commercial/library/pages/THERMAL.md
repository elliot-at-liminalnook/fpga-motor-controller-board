# Page corrections: THERMAL, GEARING, EVIDENCE-MOTORS, EVIDENCE-MECHANICS

**Proposal only: needs the owner's yes. Nothing applied.**

*2026-12-23, repaired after [a review](THERMAL-REVIEW.md). Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates.*

**Two things matter most.**

1. **No bad-day "pass" in these pages is safe if the motor pays for all friction.** The standing check leaves out the motor's own drag. With it, 15:1 with a real two-stage gear is 0 to 7% short (proposals 1, 3 to 5).
2. **THERMAL's tables describe the drive as delivered, with a 120 A limit. Our settings list says 60 A.** At 8:1 the drive then cuts even our expected pulse (proposals 2, 6 and 7).

Three more sentences are plainly wrong against their sources: proposals 8, 9 and 10. The advice does not change: start at 15:1, buy the drive, test one motor first.

**Words.** *Motor drag*: torque lost inside the motor itself. *Bad day*: motor 10% weak, 30% more winding resistance, twice the gear friction. *Eased*: motor torque lowered after a stop, until it carries only the load. *Junction*: the hot spot inside a power switch. *Guess*: the drive's own estimate of it. *Thermistor*: the board's temperature sensor.

**How to apply.** Search for the old text, not a line number. Each old text stands once in its page, except in 3a, which stands twice on purpose. Links inside the new texts are written for the page they go into. Code paths are relative to `independent/commercial/`, library paths to `library/`.

## The sums behind the changes

**Motor drag at rest.** `studies/gearing/front.py` and `studies/package/sweep.py` add `iron` (the drag) to the moving currents, not to the standing one.

- Drag for the M8325s is not measured. Three measured motors, scaled by weight, give 0.056, 0.110 and 0.165 N·m (`code-studies/legratio-REVIEW.md`, section 1).
- On a bad day the winding reaches 110 °C at 21.0 A, which is 1.559 N·m.
- 15:1, two stages: (17.28 × 1.238 + 1.22) / 15 = 1.507 N·m. Margin without drag: 1.559 / 1.507 = +3%.
- With 0.056 N·m: 1.563 N·m, about 0%. With 0.165: 1.672 N·m, −7%.
- 14:1, one stage: 21.43 / 14 = 1.531 N·m. Only 0.028 N·m of drag fits.
- **The "1% left" at 15:1 is something else.** The stored row says "battery voltage for speed" (`studies/legratio/points.csv`). That check already counts drag.
- **Main doubt:** the gear friction was measured on a whole actuator, so part of the drag may be counted twice. Then the −7% becomes about −2%.

**The 60 A limit.** The drive allows `limit − (limit + 20) × (guess − 115) / 25` (`vendor/moteus/fw/bldc_servo_control.h:1021-1030`).

- At 120 A, a 60 A pulse starts to be cut at 115 + 25 × 60 / 140 = 125.7 °C. At 60 A the cut starts at 115 °C.
- Stored guesses after 200 ms, expected / pessimistic: 102.7 / 111.0 °C at 24 V, 111.8 / 122.3 at 33.6 V, 115.8 / 126.6 at 37.8 V.
- At 115.8 °C the limit is 60 − 80 × 0.8 / 25 = 57.4 A.

## Proposals, most important first

### 1. THERMAL: the gearing advice (T4, T6)

Old:

```text
For the drive's heat alone, 8.5:1 is enough. **The motor needs more:** 15:1 on a bad day with a real two-stage gear, and then with only about 1% left. A 14:1 gear passes only with one-stage friction. With one stage, and a motor that carries only the load at rest, 11.5:1 to 16:1 passes ([Package](PACKAGE.md)). On expected values 10:1 is enough. For the leg, [start at 15:1](LEGRATIO.md). At 8.5:1 the 200 ms pulse passes in both cases at 37.8 V. If the joint must push for 2 seconds while stalled, plan on 11:1.
```

New:

```text
For the drive's heat in the 200 ms pulse, 8.5:1 is enough at 37.8 V and the delivered 120 A limit. With our 60 A limit use 9:1, by hand. **The motor needs more.** On a bad day with a real two-stage gear, 15:1 had 1% of battery voltage and 3% of standing heat to spare. The heat figure left out the motor's own drag at rest. With drag it is 0 to 7% short, by hand, unless the torque is eased after a stop. If the motor cools worse than we guess, it is short by far more. A 14:1 gear passed only with one-stage friction, and with drag it probably fails too. With one stage, and a motor that carries only the load at rest, 11.5:1 to 16:1 passes ([Package](PACKAGE.md)). On expected values 10:1 was enough without drag. With drag it takes up to about 10.7:1 with one stage, or 11:1 with two, by hand. For the leg, [start at 15:1](LEGRATIO.md). If the joint must push for 2 seconds while stalled, plan on 11:1 for the drive.
```

- **Reason:** the 1% was a voltage margin, the heat margin left out drag, and the 14:1 sentence falls with it.
- **Source:** sums above. The 9:1 is from `code-studies/thermal-REVIEW.md`, section 5: a guess of 120.0 °C against a cut at 116.1 at 8.5:1, and 113.6 against 117.1 at 9:1. Worse cooling: `guide/prior-3.md` (−31% if the motor cooled like one maker's flat motor).
- **Type and confidence:** estimate. High that drag was left out, medium on 0 to 7%.

### 2. THERMAL: the opening answer (T3)

Old:

```text
It then gives 60 A for 200 ms in our expected case. In our pessimistic case it still does so up to 33.6 V, but at 37.8 V the drive cuts to 55 A.** All of this is simulation. Nothing was measured.
```

New:

```text
At the drive's delivered 120 A limit and 15 kHz it then gives 60 A for 200 ms in our expected case. In our pessimistic case it still does so up to 33.6 V. At 37.8 V that case gives 55 to 60 A: undecided, because the margin is smaller than our cell-size error.** With the 60 A limit on our [settings list](PACKAGE.md) the drive cuts earlier. By hand, the full pulse then passes in both cases only at 24 V. At 37.8 V the expected case gives about 57 A, and the pessimistic case much less. All of this is simulation or hand sums. Nothing was measured.
```

- **Reason:** the sentence is true only for a limit we do not plan to use. The 55 A rests on about 1 °C.
- **Source:** sums above; `topics/PACKAGE.md`, settings list (`servo.max_current_A` 60). Cell size: the thermistor reads 30.83 K above the air at 0.5 mm and 29.60 K at 0.25 mm (`studies/thermal/mesh.json`).
- **Type and confidence:** our simulation plus hand scaling. High on the formula, medium on the amps.

### 3. GEARING: three bad-day "passes" (G2)

**3a.** Old, in both M8325s 14:1 rows:

```text
passes, 107 °C
```

New, in both rows:

```text
passed at 107 °C without the motor's own drag; about 113 to 127 °C with it, by hand, so **probably fails** unless eased
```

**3b.** Old, MAD8318 row:

```text
passes, 106 °C
```

New:

```text
passed at 106 °C without the motor's own drag; with it, by hand, about 125 °C at 20.8 mΩ, which **fails** unless eased, or about 96 °C at the 15 mΩ that the same drive maker also prints
```

- **Reason:** drag at rest is missing. Our limit is 110 °C.
- **Source:** `front.py:85-125`. M8325s: 113, 119 and 127 °C for 0.056, 0.102 and 0.165 N·m. MAD8318: 0.127 N·m, measured by the drive maker. The two resistances: `followup/motor-choice-COUNT.md`, change 4, 3 of 3 votes.
- **Type and confidence:** estimate. High on the omission, medium on the temperatures, because of the possible double counting.

### 4. GEARING: the 15:1 margin (G3)

**4a.** Old:

```text
At 15:1 it passes by 1%, which counts as zero.
```

New:

```text
At 15:1 it passes by 1% on battery voltage, which counts as zero. Its standing heat passed by 3% before the motor's own drag was counted. With drag it is 0 to 7% short, by hand, unless the torque is eased.
```

**4b.** Old, same paragraph:

```text
**the three "passes" at 14:1 and 17:1 assume the friction of one gear stage.**
```

New:

```text
**the three bad-day figures at 14:1 and 17:1 also assume the friction of one gear stage.**
```

- **Reason:** as proposal 1. 4b only keeps the paragraph in step with proposal 3.
- **Source:** sums above. **Type and confidence:** as proposal 1.

### 5. GEARING: the passing range and the ratio table (G5, G4)

**5a.** Old:

```text
Its passing range is 14:1 to 15:1 on a bad day with one-stage friction, or 11.5:1 to 16:1 if the motor carries only the load at rest.
```

New:

```text
Its passing range was 14:1 to 15:1 on a bad day with one-stage friction, before the motor's own drag at rest was counted. With drag, by hand, only 15:1 may be left, and only below about 0.13 N·m of drag. A real 15:1 gear has two stages, and there it is 0 to 7% short. The range is 11.5:1 to 16:1 if the motor carries only the load at rest and the gear has one stage.
```

**5b.** Old:

```text
they make the motor carry the full friction at rest, the harshest reading.
```

New:

```text
they make the motor carry the full gear friction at rest, a harsh reading, but they leave out the motor's own drag. By hand, for heat alone and one gear stage, drag of 0.056 to 0.165 N·m moves the factor-2 column to 10.1:1 to 10.7:1 on printed values and 14.3:1 to 15.4:1 on a bad day.
```

- **Reason:** same omission. "Harshest" is untrue while drag is left out.
- **Source:** by hand. Lowest ratio = 19.35 / (1.971 − drag) on printed values, or 21.43 / (1.559 − drag) on a bad day. At 15:1 with one stage, 1.559 − 1.429 = 0.13 N·m of room.
- **Type and confidence:** estimate, medium.

### 6. THERMAL: one note on the current limit for every table (T5, T17)

Old, the last bullet of "Terms":

```text
- Currents are the **peak of one motor phase**, at the worst of 36 rotor positions.
```

New:

```text
- Currents are the **peak of one motor phase**, at the worst of 36 rotor positions.
- **Current limit.** Every table on this page uses the drive's delivered 120 A limit and, unless it says otherwise, 15 kHz. Our [settings list](PACKAGE.md) says 60 A. The drive then starts to cut a 60 A pulse at a guess of 115 °C, not 126 °C. By hand, that lowers the 37.8 V row of the warmest-air table by about 10 °C, to about 39 and 29 °C. The tables must be run again. At 15:1 the pulse stays clear of either limit, by hand.
```

- **Reason:** the tables and our settings list describe two different drives. One note is safer than one per table. The table cells must stay as they are: `test_thermal.py` compares them.
- **Source:** the stored guess rises 1.16 °C per degree of air in the expected case (98.4 °C at 25 °C, 115.8 at 40) and 1.11 in the pessimistic one (110.6 and 127.3, uncut). At 15:1: about 98 °C against a cut at 121.8 (`code-studies/thermal-REVIEW.md`, section 5).
- **Type and confidence:** hand scaling. High that a cut comes earlier, medium on the air figures.

### 7. THERMAL: the finned sink (T17)

Old:

```text
- **A finned sink under the fan passes 200 ms in both cases**, but only up to 41 °C air in the pessimistic one. It keeps the pessimistic junction at 113 °C in that pulse.
```

New:

```text
- **At the delivered limit, a finned sink under the fan passes 200 ms in both cases**, but only up to 41 °C air in the pessimistic one. It keeps the pessimistic junction at 113 °C in that pulse. With our 60 A limit it is cut in both, by hand only to about 56 A in the expected case. Of the coolers in this table, only tape to a 40 °C housing, or the fan with a pad to one, then keeps the full pulse in both cases.
```

- **Reason:** with 60 A the verdict turns round.
- **Source:** `studies/thermal/results.json`, guess after 200 ms, expected / pessimistic. Finned sink and fan 116.3 / 123.2 °C. Tape to 40 °C 106.5 / 109.0. Fan and pad to 40 °C 104.0 / 105.8. The cut starts at 115.
- **Type and confidence:** our simulation, high on which rows are cut.

### 8. THERMAL: the check against the maker's network (T1). Wrong now

Old:

```text
five of six within 11%, one 30% high. The hottest is within 1%
```

New:

```text
five of six within 11%. The sixth, 30% high, is the switch beside the thermistor, and it is the hottest one in our stalls. We cannot tell whether its junction is too hot or our thermistor too cold
```

- **Reason:** the 1% belongs to switch 5. Our stalls are hottest at switch 0.
- **Source:** `studies/thermal/blind.json`: 5.6 against 4.3 K/W at switch 0, 14.7 against 14.6 at switch 5. All 56 stored stalls have hot angle 0. The maker's figures include a safety margin (`vendor/moteus/fw/moteus_hw.cc`, x1 block), so the 30% is not a clean error.
- **Type and confidence:** our simulation against the maker's code, high.

### 9. GEARING: the springy gear was not measured (G1). Wrong now

Old:

```text
The springy figure is the only stiffness measured on a real robot gearbox, and there 12:1 tracks 26% worse over a bus.
```

New:

```text
The springy figure, 1,614 N·m/rad, was calculated for a cable-driven leg, not measured on a gearbox. Printed planetary gears have measured 202 to 1,394. With the springy figure, 12:1 tracks 26% worse over a bus.
```

- **Source:** [arXiv 1806.10632](https://ar5iv.labs.arxiv.org/html/1806.10632), section III, opened again for this repair: calculated from the cable maker's stiffness and the pulley geometry. Printed gears: [2510.07197](https://arxiv.org/html/2510.07197v2), V-B, and [2611.24142](https://arxiv.org/abs/2611.24142), as read by the library.
- **Type and confidence:** published calculation, high.

### 10. EVIDENCE-MECHANICS: there was a separate test (C1). Wrong now

Old:

```text
They name no separate test data and applied a 2 Hz filter, so live use would probably do worse.
```

New:

```text
The 0.39 N·m comes from the data used for the fit, after a 2 Hz filter. In a separate test, moved by hand at 1 and 2 Hz, the same model did worse: an RMS error of 0.28 N·m on a signal of only 0.36 N·m RMS. Adding rotor inertia cut that to 0.061 N·m, but the inertia was fitted to that same test.
```

- **Reason:** the page's guess was right, but the test exists.
- **Source:** [arXiv 2110.01562](https://ar5iv.labs.arxiv.org/html/2110.01562), section III-D, opened again for this repair.
- **Type and confidence:** published measurement, high.

### 11. EVIDENCE-MOTORS: the 14:1 pass (M5)

Old:

```text
[Package](topics/PACKAGE.md), sized at 14:1, passes with 5%, but fails its bad day with 21–25%.
```

New:

```text
[Package](topics/PACKAGE.md), sized at 14:1, passed with 5% before the motor's own drag at rest was counted, and fails its bad day with 21–25%.
```

- **Reason:** same omission. Keep the link and the "14:1": `test_documents.py` needs both on this page.
- **Source:** 14:1 has room for 0.028 N·m of drag. **Type and confidence:** estimate, medium.

### 12. GEARING: the 5% torque loss (G7)

**12a.** Old:

```text
Compared by torque per motor volume, we expect about 5% loss.
```

New:

```text
Compared by torque per motor volume, and by how much field the current adds, we expect about 5% loss. That is a guess from four other motors, not a design input. A loss up to 25% is not excluded.
```

**12b.** Old, same paragraph:

```text
In [Package](PACKAGE.md) a 5% loss passes, but
```

New:

```text
In [Package](PACKAGE.md) a 5% loss passed before the motor's own drag at rest was counted, but
```

- **Source:** `heat/magnets.md`; `heat/SECOND.md`, where 5% was refused as a design input. **Type and confidence:** estimate, low on the 5%.

### 13. GEARING: the pass counts (G9)

Old:

```text
- Motors needing more than 143 A, and batteries above 13 cells, were not tried.
```

New:

```text
- **All pass counts leave out the motor's own drag while standing.** The moving checks include it. Some joints would fail with it, for bought and perfect drives alike. The counts must be run again.
- Motors needing more than 143 A, and batteries above 13 cells, were not tried.
```

- **Source:** `front.py:85-125` feeds every count. **Type and confidence:** code reading, high.

### 14. THERMAL: the longest stalled hold (T8)

Old:

```text
- **Longest stalled hold at 37.8 V: 42 A expected, 34 A pessimistic.** A comment in the maker's code mentions 36 A with a fan, but gives no voltage, switching rate or air temperature. It is mild evidence that our expected case is optimistic.
```

New:

```text
- **Longest stalled hold at 37.8 V and 15 kHz: 42 A expected, 34 A pessimistic** at the delivered limit, with junctions near 131 and 145 °C by hand. With our 60 A limit, about 40 and 32 A by hand. At the 20 kHz on our settings list, about 36 and 28 A, so [plan on about 31 A](../library/followup/drive-heat-again.md). A comment in the maker's code gives 36 A with a fan, or 32 A with a more cautious constant, but no voltage, switching rate or air temperature. It is mild evidence that our expected case is optimistic.
```

- **Source:** `vendor/moteus/fw/moteus_hw.cc`, x1 block; `followup/drive-heat-again.md`; `code-studies/thermal-REVIEW.md`, section 2.
- **Type and confidence:** estimate, medium. The 40 and 32 A are scaled with the maker's heat formula for a turning motor.

### 15. THERMAL: hot junctions the cooling table hides (T2)

Old:

```text
"No" means the 30 A hold itself is cut.*
```

New:

```text
"No" means the 30 A hold itself is cut.*

At the delivered 120 A limit, in the pessimistic case, which is probably too harsh, both rows with a fan and a pad reach a simulated 176 °C after 2 s, and the plain fan 172 °C. The switch's limit is 150 °C. The finned sink with fan reaches 128 °C, and the tape to a 40 °C housing 108 °C. So the amps alone do not rank these coolers.
```

- **Source:** `studies/thermal/results.json`: 176.1 and 175.9, 172.3, 127.9 and 108.3 °C. **Type and confidence:** our simulation, high as a record of the file.

### 16. THERMAL: hot junctions in the gear table (T9)

Old:

```text
This agrees with the project's own move from 8:1 to 8.5:1.
```

New:

```text
Pessimistic junctions above 150 °C pass the part's limit, although the drive allows the current. By this measure 11:1 is the first ratio here that stays below it for 2 s. The table uses the delivered 120 A limit. With our 60 A limit, by hand, the pessimistic 200 ms pulse is also cut at 8.5:1, and the expected 2 s pulse is cut slightly at 9:1. From 10:1 up nothing changes.

This agrees with the project's own move from 8:1 to 8.5:1.
```

- **Source:** `results.json`, `gear_ratio_37V8`: 155.4 °C at 10:1, 139.3 at 11:1. The 60 A sums: `code-studies/thermal-REVIEW.md`, section 5. For 10:1 after 2 s, about 116 °C against a cut at 119.
- **Type and confidence:** our simulation; hand scaling for 60 A, medium. The 10:1 margin is thin.

### 17. THERMAL: the bench test (T14)

Old:

```text
A cut within 200 ms at 33.6 V, 15 kHz and 40 °C air would prove both our cases wrong.
```

New:

```text
This is a proposal, not an approved procedure. For this test keep the delivered 120 A limit, and wait a few minutes after power-up. Then a cut within 200 ms at 33.6 V, 15 kHz and 40 °C air would prove both our cases wrong.
```

- **Reason:** at 60 A the pessimistic case is itself cut there: 122.3 °C against 115. After power-up the guess starts high and takes about a minute to settle.
- **Source:** `vendor/moteus/CHANGELOG.md`, 1.2.0. **Type and confidence:** maker's note and our simulation, high.

### 18. THERMAL: motor heat in the comparison (T10)

Old:

```text
At 30 A the example motor makes about 53 W, against 8 to 12 W in the drive.
```

New:

```text
At 30 A the project's older 39 mΩ motor makes about 53 W, and the M8325s about 32 W cold or 43 W hot, against 8 to 12 W in the drive.
```

- **Source:** 1.5 × 0.039 Ω × 900 A² = 53 W. 1.5 × 0.024 × 900 = 32 W, times 1.33 at 110 °C = 43 W. The 24 mΩ is the [maker's](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html); one user's drive read 32.
- **Type and confidence:** estimate, high for the sum.

### 19. THERMAL: limits of the model (T7, T11, T12, T13)

**19a.** Old:

```text
At 48 V the expected case is 59.5 A, just cut.*
```

New:

```text
At 48 V the expected case is 59.5 A, just cut.*

The pessimistic endless figures are probably about 6 °C too hot at 37.8 V, because a correction meant for short pulses is also added there.
```

**19b.** Old:

```text
so most of the gap is the x1's cautious guess, not hotter hardware.
```

New:

```text
so most of the gap is the x1's cautious guess, not hotter hardware. Our model also gave the custom stage about 5% too little cooling area. Corrected, that stage would run about 2 °C cooler at 30 A.
```

**19c.** Old:

```text
hottest junction under 0.5 °C higher
```

New:

```text
hottest junction under 0.5 °C higher; thermistor 1.2 °C lower, and it had not settled
```

**19d.** Old:

```text
because 1 mm cells hid the cut at 37.8 V.
```

New:

```text
because 1 mm cells showed no cut at 37.8 V. A 0.25 mm check puts the thermistor back near its 1 mm value, so the cut is undecided.
```

- **Source:** 19a: 3.69 W × 1.42 × 1.2 K/W = 6.3 °C (`code-studies/thermal-REVIEW.md`, section 4). 19b: section 6 there; 4.7% of area, 2 °C is medium confidence. 19c and 19d: `studies/thermal/mesh.json`, thermistor 29.47, 30.83 and 29.60 K at 1, 0.5 and 0.25 mm.
- **Type and confidence:** code reading and our simulation, high unless noted.

### 20. THERMAL: what is known about the maker's tests and firmware (T15, T16)

**20a.** Old:

```text
- Anything measured. We found no outside heat test of the x1.
```

New:

```text
- Anything measured by us. We found no third-party heat test of the x1. The maker reports locked-rotor pulses to 111 A on its test fixture, in code comments and without raw data.
```

**20b.** Old:

```text
- Which firmware a new x1 ships with, or whether it has this junction guess.
```

New:

```text
- Which firmware a new x1 ships with. The junction guess needs 1.2.0 or newer, and our figures apply only with it.
```

- **Source:** `vendor/moteus/fw/moteus_hw.cc:590-603`; `vendor/moteus/CHANGELOG.md`, 1.2.0 of 2026-11-09. **Type and confidence:** maker's own notes, high.

### 21. GEARING: 8:1 and the heat factor (G8, G6)

**21a.** Old:

```text
and 163 °C if it heats 2 times more.
```

New:

```text
and 163 °C if it heats 2 times more. Both leave out the motor's own drag. With 0.165 N·m, the largest of our three estimates, they become about 132 and 191 °C, by hand.
```

**21b.** Old:

```text
We now use 2.
```

New:

```text
We now use 2, the harsh end for sharing heat between phases. A two-part heat model of other motors gives 1.1 to 1.6, and nearer 2 when the case is well cooled. Nobody has published it for this motor. How well the whole motor cools matters more, and is not published either.
```

- **Source:** 21a: `front.py`'s heat formula by hand; the verdicts do not change. 21b: `heat/similar.md`, finding 4, and `guide/prior-3.md`. **Type and confidence:** estimate, medium.

### 22. EVIDENCE-MOTORS: what exists for the M8325s (M1, M3, M4)

**22a.** Old:

```text
we found no measurement of that motor.
```

New:

```text
we found no torque-against-current curve for that motor. One user's rough geared runs disagree with each other by about 20%, so they do not settle it.
```

**22b.** Old:

```text
Run `flux_half_a` at 91 to 102 A and again with no loss.
```

New:

```text
Run `flux_half_a` at 91 to 102 A as a stress case, at our estimate of 258 A for the M8325s, and again with no loss.
```

**22c.** Old:

```text
- No M8325s, D6374 or other Revision E catalogue motor was measured.
```

New:

```text
- No M8325s, D6374 or other Revision E catalogue motor appears in these recordings. Elsewhere, one student paper gives 0.102 N·m of static friction for an M8325S, inferred from current, and one user's drive read 32 mΩ against the maker's 24.
```

- **Source:** 22a and the 32 mΩ: [forum thread](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819), posts 3, 8 and 10 (user report, low). 22b: `studies/gearing/catalog.py:39` (estimate). 22c: [student paper, 2023](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), section 4.4.2 and Table 4.3 (inferred, medium). The thread and the paper were read earlier, not reopened for this repair.

### 23. EVIDENCE-MECHANICS: three verdict rows (C4, C5, C2)

**23a.** Old:

```text
| 0.33° of play | **Plausible** | 0.12° cycloidal,
```

New:

```text
| 0.33° of play | **Plausible for a finished actuator, possibly far too small for a kit gear** | 0.15° measured on an AK80-9; one user reports about 2.0° on new kit gears with two 5:1 stages; 0.12° cycloidal,
```

**23b.** Old:

```text
243 N·m/rad printed planetary, 1,614 calculated for a cable leg. The same joint would then resonate near 18 or 48 Hz
```

New:

```text
202 and 243 N·m/rad on two printed planetary gears, 822 and 1,394 on two builds of a third, 1,614 calculated for a cable leg. The first two were plotted against commanded torque and may be too high. At 243 or 1,614 the same joint would resonate near 18 or 48 Hz
```

**23c.** Old:

```text
| **Supported** for loaded, moving servos | Efficiency lifting and lowering: 63/62%, 60/58%, 70/71% |
```

New:

```text
| **Fair first rule** for loaded, moving servos | Efficiency lifting and lowering: 63/62%, 60/58%, 70/71%. The AK80-9 law gives 16% less friction lowering than lifting |
```

- **Source:** 23a: [2404.05039](https://arxiv.org/html/2404.05039), II-D (measured); kit gear from `gears/REPORT.md`, item 3 (user report, no method, low). 23b: papers as in proposal 9, the 822 and 1,394 from `gears/play.md` (measured); √(243 / 21,762) × 175 Hz = 18 Hz. 23c: by hand from the paper's 8.8%: 0.088 / 0.912 = 0.0965 lifting, 0.088 / 1.088 = 0.0809 lowering.

## Dropped

- **T5** (rewording of the "Cut" term): proposal 6 says it directly below.
- **M2** (why a 26 to 27 N·m result looks unlikely): it rests on the same guess as proposal 12.
- **C3** (more support for 87% gear efficiency): it adds a guess about the second stage and changes no verdict.
- **The note under each cooling and gear table** (part of T17): replaced by one note for the page.

## Apply together with

- The proposals for [CLAIMS](CLAIMS-REVIEW.md) and [PACKAGE](PACKAGE-REVIEW.md) use the same figures: 57 A, 9:1, and 0 to 7% short at 15:1. Applied alone, these pages would disagree with them.
- STATUS still says that 15:1 passes a bad day by about 1%. Another session owns that page.
- No heading changes, so no section link breaks. `test_documents.py` and `test_thermal.py` were read, not run.

## Experiment cards

**1. Which ratios pass a bad day once drag counts at rest?**
- **Why it matters:** proposals 1, 3 to 5, 11 to 13 and 21 depend on it.
- **Method:** add `iron` at zero speed to the standing current in `front.py` and `sweep.py`. Run 0, 0.056, 0.102 and 0.165 N·m. Repeat without the gear's fixed friction, to bound the double counting.
- **Expected by hand:** M8325s 14:1 with one stage at 113, 119 and 127 °C. 15:1 with two stages 0 to 7% short.
- **Would change our minds:** 15:1 with two stages passing un-eased at 0.102 N·m or more.
- **Load:** light. **Priority:** high. Measuring one motor's drag and cooling is worth more.

**2. What do THERMAL's tables say at 60 A?**
- **Why it matters:** proposals 2, 6, 7, 14 and 16 are hand scaling from 120 A runs.
- **Method:** make `servo.max_current_A` an input in `studies/thermal/firmware.cpp` and `drive.py`. Reproduce today's tables at 120 A, then run 60 A, at 15 and 20 kHz.
- **Expected by hand:** at 37.8 V, 8:1 and 15 kHz, about 57 A after 200 ms in the expected case. 9:1 passes 200 ms in both cases.
- **Would change our minds:** a full 60 A in the pessimistic case at 8:1, or a cut at 9:1.
- **Load:** light. **Priority:** medium, because 15:1 does not depend on it.

## What this does not cover

- How many amps remain in a deep cut at 60 A. That needs the run in card 2.
- The M8325s's true drag, resistance and cooling. Nobody has published a direct measurement that we found.
- The RobStride 04 tables, prices, landing forces and servo fits. We did not recheck them.
- Statements in the four pages that are not listed here. They are neither confirmed nor corrected.
