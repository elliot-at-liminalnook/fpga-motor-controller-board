# Debate, side B: use 9 lithium cells, not 8

**Nine cells are the better provisional choice, because they work with both leg gears we are weighing, 12:1 and 15:1. Eight work only at 12:1.** The price is voltage room after a double failure.

One-sided, answering [side A](battery-A.md). Project numbers are simulation or estimates; nothing measured. A's terms apply. **Margin:** available divided by needed, minus one.

## The case

**1. At 15:1, the ratio we advise, eight cells cannot turn the leg fast enough.**
- Value: nine cells have 8.7% to spare on expected values and 1.0% on a bad day. Eight have 8/9 of the voltage.
- By hand: 1.087 × 8/9 = 0.97, so 3% short. Bad day: 1.010 × 8/9 = 0.90, so 10% short.
- Source: `studies/legratio/points.csv`, two-stage gear, 20 kHz; `studies/package/sweep.py:86`.
- Type: our calculation and hand sum. Confidence: high for the order, low for exact margins.
- Affects: topics/LEGRATIO.md.

**2. At 12:1, nine still wins at 20 kHz.**
- Value: 19% against 14% expected. On a bad day with eased torque, 8% against 3%.
- A's "14% beats 9%" changes gear and battery together. The gear earns the gain.
- Source: A's own table. Type: our calculation. Confidence: medium.
- Affects: topics/PACKAGE.md.

**3. Nine cells tolerate a weaker battery and longer wires.**
- By hand, 12:1, bad day, 20 kHz: the leg needs 22.04 / 1.031 = 21.4 V. A nearly empty pack rests at 2.9 V a cell.
- Eight: 23.2 − 21.4 = 1.8 V may be lost in cells and wire. Nine: 26.1 − 21.4 = 4.7 V, or 2.6 times as much.
- Voltage only: winding heat still limits nine to 8%.
- Type: estimate. Confidence: medium; 2.9 V is our assumption.
- Affects: topics/LATEST.md.

**4. The ninth cell keeps the gear choice open.**
- 12:1 needs two measurements first: leg load, and motor torque at high current.
- At 12:1 on a bad day, the motor cannot give the 54 N·m our 43.5 kg robot's knee needs. No battery fixes that.
- 15:1 also misses that case, by 3%, but on voltage.
- Source: `studies/legratio/checks.json`. Type: our calculation. Confidence: medium.
- Affects: RECOMMENDATION.md.

## Answers to side A

| A's point | Answer |
|---|---|
| 1. Dead clamp: 47.5 against 52.9 V | **True, and our worst fact.** It takes a dead clamp, a lost battery and hot diodes together. With the clamp working, nine peaks at 42.3 V, 11.7 V under the limit |
| 2. The maker stops at eight | The advice covers sharp braking without an always-attached battery that can charge. It gives no test. Eight alone is no cure: with no clamp or added diodes, our model reaches 73 V at **both** counts |
| 3. The 80% rule costs energy | **Conceded** if eight is charged full: 7.2 against 8.0 cells' worth |
| 4. Less drive power on nine | True at 15 kHz. At 20 kHz the limit scales to 888 × 20/15 = 1,184 W. Drive heat rises |
| 5. n1 damage above 36 V | Real, but the maker's fix is firmware 1.1 or newer |
| 6. 12:1 on eight beats today's choice | See 2 above |
| 7. The virtual joint does not need the speed | **Conceded.** The leg sets the need |

Sources: `studies/package/supply.json`; [moteus electrical guide](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Hardware design considerations"; `vendor/moteus/docs/reference/hardware.md`, "Power Limits"; [mjbots, 2026-08-20](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/), read through `EVIDENCE-DRIVES.md`.

## The two worst facts for this side

**1. Nine cells leave 1.1 V if the clamp dies.**
- Eight leave 6.5 V. Our model cannot prove 1.1 V.
- Nine goes against the maker's advice whenever the battery cannot charge: full, cold or switched off.

**2. Nine cells need a changed drive setting, and then barely pass.**
- At the delivered 15 kHz, nine passes **no** bad-day row with a two-stage gear. Eight at 12:1 passes with 6.6%, if torque is eased.
- At 20 kHz and 15:1, nine has 1%. Treat that as zero.
- Source: `points.csv`. Side A missed this.

## An idea that could remove the first weakness

**Charge nine cells to only 75 to 80%, and fit the lower-voltage diodes.**
- The pack then rests near 35.4 to 35.8 V ([Cells](../battery/cells.md), finding 16; low confidence).
- The SMCJ36A diode is specified for 36 V standing, and conducts from 40.0 V at the lowest ([Vishay 88394](https://www.vishay.com/docs/88394/smcj.pdf), p. 2, 25 °C).
- Our eight-cell run with that diode peaked at 47.5 V. We expect about the same. **Not yet run.**
- The clamp must start below 40 V, for example 38.5 V. The charger must enforce the limit.

## What I would do

Plan for nine cells, 20 kHz and 15:1. Buy no pack yet. **Switch to eight if the clamp and diodes fail on the bench and 12:1 passes its two measurements.**

## Experiment card

- **Question:** does a nine-cell pack held to 35.8 V, with SMCJ36A diodes and a 38.5 V clamp, stay well below 54 V?
- **Why:** it could replace the 1.1 V.
- **Method:** rerun `studies/package/supply.py` with that start voltage, clamp working and dead, diodes at 85 °C. Repeat from 37.8 V.
- **Expected by hand:** about 47.5 V with the clamp dead.
- **Would change our minds:** above 50 V, or diodes over 150 °C where eight cells survive.
- **Load:** light. **Priority:** high.
