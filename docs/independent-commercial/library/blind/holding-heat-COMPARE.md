# Compared: heat after holding 17.3 N·m for 10 minutes, blind against ours

Written 2026-12-23. Reading and hand sums only. Nothing was run for this page. Nothing on either side was measured on our joint.

## Conclusion

**The two agree.** In 25 °C air the hottest winding is about 37 °C on both sides. The bare drive board is about 67 °C (blind) and 59 to 72 °C (ours).

- **We had no 10-minute value.** [THERMAL](../../topics/THERMAL.md) covers the drive, mostly at 30 A with a fan, in 40 °C air. The motor's heat sits in other studies, as an end temperature. The "ours" figures below apply our stored formulas by hand.
- **The agreement is weaker than it looks.** Both motor figures start from the same test of a different motor, and both board figures from the same maker's table.
- **Two of our motor errors pull in opposite directions.** We are too harsh on uneven heating and probably too kind on cooling. Do not correct one without the other.
- **No part, gear ratio or setting should change because of this page.** THERMAL should gain a line for this hold, and should say that a bare x1 has no proven room in 40 °C air.

## Terms

- **K/W:** degrees of warming per watt. Lower is better.
- **Hot phase:** at standstill one of the three windings can make twice the average heat.
- **Settled:** after hours, when nothing warms any further.
- **Taper:** the temperature range where the drive lowers its own current.
- **Bad day:** motor 10% weaker, 30% more winding resistance, twice the gear friction.
- **Expected / pessimistic:** our two drive heat cases. The second has 1.42 times the heat and a hotter transistor.

## The conditions differ

| | Blind | Ours |
|---|---|---|
| Load, gear | 17.3 N·m, 15:1 | 17.28 N·m, 15:1 |
| Gear friction | 10%, a judgment | 0.61 N·m + 11.9% of load |
| Current, peak of one phase | 15.4 A (12.5 to 17.4) | 16.1 A; load only 13.9; bad day 20.3 |
| Air | 25 °C | 40 °C |
| Drive cooling | none | 12 V fan |
| Supply, switching rate | 24 and 36 V, 15 kHz | 37.8 V; THERMAL 15 kHz, PACKAGE 20 kHz |
| Motor cooling, winding to air | 1.516 K/W, not scaled | 1.27 K/W, scaled by weight |
| Where the "twice the heat" applies | only from copper to stator, 0.4 K/W | the whole path to air |

Our currents are in `studies/legratio/points.csv`, rows 15.0, 9 cells. The motor model is in `studies/gearing/front.py` and `catalog.py`. All are under `independent/commercial/`.

## Motor winding, side by side

Expected case, motor paying all gear friction.

| Hottest winding | Blind | Ours, by hand | Agree? |
|---|---:|---:|---|
| Copper heat, cold | 8.5 W | 9.3 W | yes; the current explains it |
| **10 min, 25 °C air** | **37 °C** (29 to 55) | **37 °C** (31 to 48) | **yes** |
| Settled, 25 °C air | 41 °C | 51 °C | no; 16 K against 26 K of warming |
| 10 min, 40 °C air | not given | 52 °C (up to 64) | – |
| Settled, 40 °C air | not given | 68 °C | – |
| Bad day, 10 min, 40 °C air | not given | 66 °C (up to 93) | – |
| Bad day, settled, 40 °C air | not given | 104 °C | – |

**How ours was worked out, 25 °C air:**

1. Heat: 1.5 × 0.024 Ω × 16.1² = 9.33 W. The hot phase counts double: 18.7 W.
2. Settled: 18.7 × 1.273 = 23.8 K. Warm copper has more resistance, so 23.8 / (1 − 0.0039 × 23.8) = 26.2 K, or 51 °C.
3. Heat store of the whole motor: 857 J/K per kg × 0.84 kg = 720 J/K (`studies/robotpack/runs.py`, `warm`).
4. Time constant: 1.273 × 720 / 0.907 = 1,011 s. After 600 s, 1 − e^(−0.594) = 45% is done.
5. Warming: 0.45 × 26.2 = 11.7 K, or **37 °C**.

- **The 48 °C** uses only the coil's heat store, 255 J/K per kg. It is a deliberate upper bound: 0.86 × 26.2 = 22.6 K.
- **The 31 °C** lets the three windings share their heat.
- **A second model of ours gives 36 °C.** `studies/robotpack/pack.py` splits the path into 0.3 and 0.97 K/W. The case warms about 5.5 K, and the hot winding stands about 6 K above it. The 0.3 K/W has no source line in the code.

## Drive board, side by side

| Board sensor | Blind | Ours | Agree? |
|---|---:|---:|---|
| Bare x1, 25 °C air, 36 V, 15 kHz, 15.4 A | 67 °C | about 59 / 72 °C, interpolated | yes |
| Same, but 37.8 V, 20 kHz, 16.1 A | not given | 79 °C by the maker's table | – |
| **As we would build it: 12 V fan**, 37.8 V, 20 kHz, 16.1 A | not given | **39 °C**; 54 °C in 40 °C air | – |
| Largest endless hold, bare, 40 °C air, 37.8 V, 15 kHz | not given | 21 / 16 A | see below |
| Largest endless hold, 12 V fan, same | not given | 42 / 34 A | – |

- **The 59 / 72 °C** come from stored turning cases at 10 and 25 A (`studies/thermal/results.json`, `thermistor_turning`). Expected warming is 23.0 and 57.4 K, pessimistic 31.4 and 82.6 K. Between them, at 15.4 A, we read about 34 and 47 K.
- **The 79 °C:** heat is 1.522 + 0.1362 × 16.1 + 0.01145 × 16.1² = 6.7 W. Times 8.1 K/W that is 54 K.
- **The 39 °C:** the same 6.7 W × 2.1 K/W = 14 K.
- **The board settles in minutes on both sides.** The time constant is 8.1 × 14.8 = 120 s. Our bare 30 A run begins to be cut after 60 s at 37.8 V, which fits.
- **One sensor reading is not the whole board.** In a 30 A stall THERMAL finds 51 to 74 °C, depending on the rotor angle. The blind page uses the maker's turning average.

## Where they part

**1. Uneven heating: the blind page is better supported.**
The total heat leaving the motor does not double when one phase is hot. Only the step from that winding to the case does. Our own [similar motors](../heat/similar.md) page, finding 4, reaches the same form and gives factors of 1.11 to 1.58, not 2. The blind split gives (2 × 0.4 + 1.116) / 1.516 = 1.26. This explains most of the 10 K gap once settled.

**2. Cooling: neither is well supported.**
Both use the maker's 1.516 K/W for a MAD8318. We reduce it to 1.27 for the heavier motor, and the blind page does not. The blind choice is safer. Measured motors of about 230 g differ by 1.7 times, so weight predicts cooling badly.

**3. Neither range covers the worst published motor.**
The maxon EC 90 flat lists 2.6 K/W inside and 1.91 outside. Scaled to 840 g, at 16.1 A in 25 °C air, the hot phase would reach about 89 °C after 10 minutes. That is far above the blind 55 °C and our 48 °C. It is a rating, not a test, and the scaling is weak.

**4. The blind margin on the board is too large.**
It counts 33 K to a 100 °C limit from the maker's calculator. The firmware begins to cut at 90 °C (105 − 15). So the room is 23 K in 25 °C air, before the separate transistor guess is considered.

**5. The blind page finds a fault in the motor table that is not one.**
It reads the speed/torque gradient as 21 mΩ instead of 24. The same 0.87 ratio appears for two other motors on that page, so it is a formula choice ([M8325s](../heat/m8325s.md), finding 9). Its "7.4 W" should be ignored.

## Which is better supported

| Value | Better | Why |
|---|---|---|
| Current | Equal | 15.4 and 16.1 A lie inside each other's range. Gear friction is unmeasured |
| Winding after 10 min | Equal, low to medium confidence | Different sums, same 37 °C, but one shared source |
| Winding, settled | Blind for the form, neither for the number | See 1 and 2 above |
| Winding range | Blind, slightly | It is wider and allows a poor mount. Still too narrow |
| Board, bare | Ours | It solves the real copper and runs the maker's transistor guess. The blind sum uses one average |
| Board, as built | Ours | The blind page has no fan |

**An outside check, weak but independent of both.** A 0.77 kg exoskeleton actuator held 17.5 N·m at 8:1 in 22 °C air. Its sensor read about 83 °C after 15 minutes, so 61 K of warming. Our gear asks 1.9 times less motor torque, so about 3.6 times less heat if the motors were alike. That gives about 17 K, against 12 K here at 10 minutes. The order of size fits.

## Should our value change?

**Keep the inputs. Add the missing answer and its limits.**

| Page | Suggested change | What it moves |
|---|---|---|
| `topics/THERMAL.md` | Add: "17.3 N·m at 15:1 is 16 A. With the fan the board sits near 54 °C in 40 °C air" | Nothing. It answers the question people ask |
| `topics/THERMAL.md` | Add: a bare x1 holds 21 A expected but only 16 A pessimistic at 15 kHz, and this joint needs 16.1 A. At 20 kHz it is worse | Confirms that the fan is needed |
| `topics/THERMAL.md:101` | "The example motor makes about 53 W at 30 A" is the older 39 mΩ motor. The M8325s makes 32 W cold | The housing warms less than implied |
| `studies/gearing/front.py` | Split the path in two, and double only the inner part. Do it together with a wider cooling range, up to the maxon figure | See below |
| `topics/PACKAGE.md`, `topics/LEGRATIO.md` | State that a 10-minute hold is far easier than an endless one | Helps when planning tests and rests |

**What the split would move.** With our 0.3 and 0.97 K/W, the settled winding in 40 °C air falls from 68 to about 57 °C. That would seem to allow a lower gear ratio. **Do not take that room.** With maxon-like cooling the same joint settles near 111 °C, just over our 110 °C limit. A measurement must decide.

**Not moved:** the x1, the fan, the M8325s, 15:1 and the brake.

## Findings

| # | Claim and conditions | Source | Type | Confidence | Affects |
|---|---|---|---|---|---|
| 1 | Hot winding about 37 °C after 10 min, 25 °C air, 15.4 to 16.1 A | [blind page](holding-heat.md), steps 2 and 3; our formulas above | estimate | medium for the sum, low for the real motor: another motor's cooling | `topics/THERMAL.md` |
| 2 | Bare x1 board 59 to 72 °C, 25 °C air, 36 V, 15 kHz, 15.4 A | blind page, step 4; `studies/thermal/results.json` | estimate; our simulation | medium: one shared maker's table | `topics/THERMAL.md` |
| 3 | Bare x1 holds 21 / 16 A for ever at 37.8 V, 40 °C, 15 kHz | [THERMAL](../../topics/THERMAL.md), "Cooling choices" | our simulation | medium: the pessimistic case may be too harsh | `topics/PACKAGE.md` |
| 4 | x1 firmware cuts from 90 °C on the board sensor | `vendor/moteus/fw/bldc_servo_structs.h`, `temperature_margin` 15 and `fault_temperature` 105 | code reading | high | blind margin only |
| 5 | Heat table 15 and 20 kHz; 8.1 K/W bare, 2.1 with 12 V fan, 14.8 J/K | `vendor/moteus/docs/mpat.html:3105-3136` | maker's measurement | medium-high: agrees with its 25 A rating | `studies/thermal` |
| 6 | MAD8318: 1.516 K/W, 735.5 J/K, still air | `vendor/moteus/docs/mpat.html`, comment dated 2025-04-17 | maker's measurement | high for that motor, low for ours; mount not stated | `studies/gearing/catalog.py:27` |
| 7 | maxon EC 90 flat: 2.6 and 1.91 K/W, 46 and 283 s, 600 g | [maker's sheet, copy](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/38/EC-90-BLDC-MOTOR-SPEC.pdf), lines 17 to 20, as read by our heat pages | maker's specification | high for the sheet, low when scaled | cooling range |
| 8 | 17.5 N·m held 15 min: about 83 °C, 22 °C air | [hip exoskeleton](https://arxiv.org/pdf/2004.00467), section VI-A, Fig. 10, as read by our heat pages | measured; graph read by eye | medium; low as a check on ours | outside check |

## What neither page covers

- **The brake coil beside the motor.** Held at an average of 8 V across 9.55 Ω it makes about 64 / 9.55 = 6.7 W. That is almost as much as the motor's 9.3 W. If all of it entered the motor's case, it would add about 6.7 × 0.97 = 6.5 K once settled. *Estimate, low confidence: the brake has its own surface.* The coil figure is in `joint/outside/brake.py` (mayr B.8981.EN, p. 15).
- **A closed joint, or a printed plastic one.** Both pages assume open air.
- **The motor's sensor.** As delivered, moteus reads this motor's sensor too low when hot ([heat report](../heat/REPORT.md), finding 1). At 37 to 68 °C that does no harm. Near 110 °C it does.
- **The virtual joint.** Its inputs leave heat out (`thermal={}` in `joint/outside/data.py`). It draws a winding temperature instead, 50 °C nominal and 20 to 110 °C. That range covers every value here except the 111 °C maxon case.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**A. Ten minutes and settled, with a split heat path**
- **Question:** what does our own model give at 16.1 A when only the inner path is doubled?
- **Why it matters:** the hand sums above are the only 10-minute values we have.
- **Method:** call the existing motor heat step for 600 s and 3 h, at 25 and 40 °C air. Inner / outer pairs: 0.3 / 0.97, 0.4 / 1.12 and 2.1 / 1.5 K/W.
- **Expected by hand:** 36, 38 and 89 °C after 10 min in 25 °C air.
- **Would change our minds:** more than 3 °C from these.
- **Load:** light. **Priority:** medium.

**B. The real motor**
- Already written as card A in the [heat report](../heat/REPORT.md): one bare, clamped motor with a sensor on each phase. **Add one line to it: write down the 10-minute reading at 16 A.**
- **Expected:** 37 °C from 25 °C air. **Would change our minds:** over 50 °C.
- **Load:** hardware, guarded, nobody near it. **Priority:** high; it is the only thing that settles the cooling figure.

## Not checked

- No web page was opened for this comparison. Outside figures are as the blind page and our heat pages report them.
- The interpolated 59 / 72 °C are for a turning motor. We have no stored bare-board run at 16 A standing still.
- The transistor's own temperature at 16 A was not worked out.
