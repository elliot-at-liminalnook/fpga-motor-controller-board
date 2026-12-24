# Debate, side A: use 8 lithium cells, not 9

**Eight cells are the better first battery if the leg uses 12:1 gears. They give up speed, which we can calculate, for voltage room, which we have not proven on nine.** At 15:1 this case fails.

One-sided by design. Project numbers are simulation or estimates; nothing was measured.

- **Full / empty:** 33.6 / 22.0 V on eight, 37.8 / 24.8 V on nine. "Empty" is 2.9 V a cell, less 5% sag.
- **Clamp:** a switch and resistor that burn returned braking energy.
- **Bad day:** motor 10% weak, 30% more winding resistance, double gear friction.

## The case

**1. Eight cells survive a dead clamp with real room.**
- Value: the battery drops out in hard braking, with the clamp dead and backup diodes at 85 °C. The supply peaks at 47.5 V on eight, 52.9 V on nine. The drive limit is 54 V.
- Source: `studies/package/supply.json`; moteus `docs/reference/hardware.md`.
- Type: our simulation. Confidence: medium for the gap, low for each peak.
- Affects: topics/PACKAGE.md.

**2. The drive maker's advice stops at eight.**
- Value: at most 8 cells for sharp braking, unless a battery able to charge is always attached. A battery helps only below about 75 to 80% charge.
- Source: [moteus electrical guide](https://github.com/mjbots/moteus/blob/main/docs/guides/electrical-setup.md), "Hardware design considerations".
- Type: maker's advice, without test data. Confidence: high for the wording.
- Affects: RECOMMENDATION.md.

**3. That charge rule can cost nine cells their energy lead.**
- Value: nine cells at 80% hold 9 × 0.80 = 7.2 cells' worth. Eight full cells hold 8.0, but then rely on clamp and diodes. If both stop at 80%, nine keeps its 12.5% lead.
- Type: estimate, same cell type. Confidence: medium.
- Affects: topics/REGEN.md.

**4. Eight cells keep the x1 at full rated power.**
- Value, at 15 kHz: 1,000 W up to 36 V, falling evenly to 500 W at 44 V. At 37.8 V: 1,000 − 500 × 1.8 / 8 = 888 W.
- Source: moteus `docs/reference/hardware.md`, peak power table.
- Type: maker's specification and hand sum. Confidence: high.
- Affects: topics/THERMAL.md.

**5. Eight cells stay below the voltage where most n1 damage was seen.**
- Value: mostly 36 V or higher, with poor motor-wire solder. Firmware 1.1 or newer corrects the setting, so this is only a second layer. Braking can still pass 36 V.
- Source: [mjbots, 2026-08-20](https://blog.mjbots.com/2026/08/20/moteus-n1-gate-drive-strength-fix/).
- Type: maker's report, no board count. Confidence: medium.
- Affects: topics/PACKAGE.md.

**6. With 12:1 gears, eight cells beat today's choice on expected values.**

| Smallest margin, two-stage gear, 20 kHz | 8 cells, 12:1 | 9 cells, 15:1 (today) | 9 cells, 12:1 |
|---|---:|---:|---:|
| Expected, motor pays all friction | **14%** | 9% | 19% |
| Bad day, motor pays all friction | fails | 1% | fails |
| Bad day, motor carries only the load | 3% | 1% | 8% |

- Source: `studies/legratio/points.csv`, M8325s rows. One gear kit makes both ratios ([Leg ratio](../../topics/LEGRATIO.md)).
- The last row needs a program that eases motor torque after a stop. It exists only in simulation. Treat 1% and 3% as zero.
- Type: our calculation. Confidence: medium for the order, low for exact margins.
- Affects: topics/LEGRATIO.md.

**7. The virtual joint does not need the ninth cell for speed.**
- Value: 100 rpm/V × 22.0 V / 15 = 147 rpm, or 15.4 rad/s unloaded. Its fastest lowering is about 6 rad/s. Load uses some of that room.
- Source: `library/bench/safety.md`; [Virtual joint](../../topics/VIRTUALJOINT.md).
- Type: estimate. Confidence: medium.
- Affects: topics/VIRTUALJOINT.md.

## The two worst facts for this side

**1. At 15:1, the ratio we advise, eight cells fail.**
- At 20 kHz the leg fails even on expected values: the empty battery cannot give the speed. The best 15 kHz result, with a kinder one-stage gear, is 0.2%.
- At the same ratio, nine cells did as well or better in every row compared above.
- So this case depends on 12:1. That ratio cannot give the 54 N·m our 43.5 kg robot's knee needs in a fast crouch on a bad day.

**2. Eight cells do not fix a battery that refuses charge.**
- A full, cold or switched-off pack can refuse at either count.
- Our clamp would start at 36.6 V, or 4.58 V a cell. On nine it is 4.53 V. Both exceed the 4.30 V cut-off in a TI example ([Cells](../battery/cells.md), finding 10).
- With a working clamp, nine still has 11.7 V left.

Eight cells also need 12.5% more current for equal power: 27% more wire heat.

## What I would do

Buy no pack yet. Plan for eight cells if the leg passes the two measurements that 12:1 needs. If it must stay at 15:1, choose nine and prove the clamp and diodes first.

## Experiment card

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

- **Question:** does a real M8325s with 12:1 gears reach 34.56 N·m at 12 rad/s on 22.0 V?
- **Why:** it decides this debate.
- **Method:** a guarded test stand and a supply that can absorb current. Repeat at 24.8 V.
- **Expected by hand:** 144 motor rad/s is 1,375 rpm. That needs 13.8 V before losses, 62% of 22.0 V.
- **Would change our minds:** it fails at 22.0 V but passes at 24.8 V. Then choose nine.
- **Load:** hardware. **Priority:** high.
