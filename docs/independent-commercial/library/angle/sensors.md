# True angle at start: which second sensor could catch a 24 degree slip

*2026-12-23. Reading and hand sums only. Nothing was built, run or measured. Joint figures are from our simulation or are estimates.*

> **Read with the [report](REPORT.md), which counts where the two differ.** The second reviews dropped routes 2 and 3 for the first build. The 3° alarm for two hubs is not proven, because its sum covers the chips only. With the fit check in place, the stray field needed for a silent wrong turn is about twice the figure in finding 4.

## The answer

**Every absolute sensor below could see 24°. Its accuracy is not the problem. Its mounting is.** The worst accuracy figure we read was ±1.2°, twenty times smaller than the slip. But a joint sensor whose magnet has turned by one motor turn still agrees with the motor sensor. A better chip on the same magnet reports the same wrong angle.

**What helps is a second witness that does not hang on the part that slipped.** Four routes do that:

| Route | How it sees a 24° slip | What it misses | Cost |
|---|---|---|---|
| **1. Last angle, stored** after the brake gripped | The joint reading changed by 24° while the braked motor did not turn | A bad or missing record. An arm that really moved looks the same | Software. See [procedure](procedure.md) |
| **2. Second joint sensor on its own hub, on the arm side** | Two readings differ by 24°. An alarm at 3° is possible | Anything both hubs share, such as one shaft or one clamp | About $24 for a ready board. A chip alone is about $5 |
| **3. Turn counter on the motor shaft that counts without power** (ADMT4000) | It says 15 motor turns, the joint sensor says 16 | A strong stray magnetic field can upset it | €21.18 before tax for one chip, plus our own small board and magnet |
| **4. Acceleration sensor on the moving link** | Gravity points 24° away from where it should | Useless on an upright axis. Needs the tilt of the part before it | Price not checked |

**Our choice, a proposal:**

1. **All joints:** route 1, and fix the magnet or target with screws or a pin, not with glue alone.
2. **Joints that can drop a load:** add route 2. Let the **stop board** read the second sensor and the **drive** read the first. Use two different chip types.
3. **No room at the output:** use route 3 instead.
4. **Hollow joints or joints close to a brake:** consider an inductive ring for route 2. It uses no magnet. One listing asks £191.

**What does not help:** more bits, two chips over one magnet, or an ordinary "multi-turn" encoder on the motor. Most of those forget the turns when power goes (finding 7).

## New words

- **Absolute sensor:** knows its angle at power-up, within one turn.
- **INL** (integral non-linearity): the largest angle error over one turn.
- **Stray field:** magnetism from anything except the sensor's own magnet, such as a brake coil.
- **On-axis / off-axis:** the chip sits at the end of the shaft, or beside a ring around it.
- **Hub:** here, whatever fixes the magnet or target to the shaft or arm.
- **PWM angle output:** one wire with pulses. The pulse width gives the angle.

## Why 24° hides, by hand

- One motor turn at the joint is 360° / 15 = **24°**. At 0.4 m that is 0.4 × 0.419 rad = **168 mm**. The [virtual joint](../../topics/VIRTUALJOINT.md) found 173 mm in the middle.
- The program picks the nearest motor turn. So it picks correctly while all errors together stay under half a turn, **12°**.

| Error source, worst case | Degrees at the joint |
|---|---:|
| MA600 INL at 25 °C | 0.60 |
| MA600 drift, 60 K × 0.0045 °/K | 0.27 |
| Gear play, our estimate, 30 mrad | 1.72 |
| Gear wind-up, 17.3 N·m / (half of 1,614 N·m/rad) | 1.23 |
| Motor sensor, 1.2° / 15 | 0.08 |
| **Sum** | **3.9** |

The spare margin is 12 − 3.9 = **8.1°**. An ordinary sensor picks the right turn.

**Now let the hub slip by any angle.** Our stop board compares motor and joint with a limit of 0.065 rad = 3.72° (`LIMITS['cross']`, `independent/commercial/joint/outside/boards.py:26`). A slip passes when it is within 3.72° of 24°, 48° and so on up to 336°. That is 14 windows of 7.45°, or 104° out of 360°. **If every slip angle were equally likely, 29% would pass.** With a 1.5° limit it would be 42° / 360° = 12%. A tighter limit helps but never closes the hole. How real hubs slip is not known.

**Two joint sensors have no such windows.** MA600 (0.60 + 0.27) plus AS5047P (1.2) gives 2.1° at worst. An alarm at 3° fits above that. It means at most 0.4 m × 0.052 rad = 21 mm at the hand, for a slip of any size. Play and wind-up drop out if both sensors sit on the arm side.

## The sensors compared

| Sensor | Kind | Accuracy | Drift | Stray field | How it is fixed | Price for one |
|---|---|---|---|---|---|---|
| MPS MA600 | Magnetic, on- or off-axis | 0.2° typical, 0.6° max; 0.1° max after correction (p. 7) | 0.0045 °/K max to 85 °C (p. 7) | No rejection claimed in the data sheet | Your own magnet and hub | Board $24 (project price list) |
| ams AS5047P | Magnetic, on-axis | ±0.8° best placed; ±1.2° with 0.5 mm offset and temperature (p. 9) | Inside the ±1.2° | Rejects an even field (p. 3) | Your own magnet and hub | Chip $4.85 (project price list) |
| ams AS5600 | Magnetic, on-axis | ±1° (p. 10) | Not read | Rejects an even field (p. 3) | Your own magnet and hub | Not checked |
| RLS AksIM-2 | Magnetic ring, off-axis | ±0.15° worst as fitted, by ring size; ±0.014° or better after self-calibration (p. 21) | Not read | **Fails above 20 mT**, ring damaged above 50 mT (p. 26) | Ring, press fit or other | Not on the page we read |
| Same Sky AMT21, AMT22 | Capacitive, shaft 2 to 8 mm | 0.2° typical, no maximum given (p. 1) | Not given | No magnet. No figure given | Sleeve pressed on a stub shaft | AMT21 €61.26 |
| Vishay RAIK060 | Inductive ring, 25 mm bore | 0.044° at 25 °C (p. 1) | Not read | "Not sensitive"; tested at 2 mT, 50 Hz (p. 1, 3) | **Rotor held by screws** (p. 9) | £191.36, one variant, search listing |
| Renesas IPS2550 | Inductive chip, own coils | ±0.1% of one period = 0.36° for a full-turn coil, ±0.2% near the supply limits, ideal coils (p. 11) | Not read | "Immune" (p. 1) | Any metal target, can be screwed on | Not checked |
| iC-Haus iC-PZ | Optical, off-axis disc | Data sheet not opened, **unverified** | Unverified | Unverified | Disc | Not checked |
| ADI ADMT4000 | Magnetic **turn counter** | ±0.25° typical, ±0.9° max (p. 3) | Inside the maximum | Must stay under 31 mT, **also while off** (p. 3, 20) | Your own magnet and hub | €21.18 |

## What it would change in our design

1. **A second joint sensor belongs to the stop board, not to the drive.** On x1 and n1 our health and stop wires use aux1 pins D and E ([FAULTWIRE](../../topics/FAULTWIRE.md), lines 36 to 40). AksIM-2 and AMT21 need the same pins. Only aux2 is left, and the first sensor uses it.
2. **Fix the hubs to different parts.** Put the second one on the arm, past the last coupling. Two hubs on one gear shaft both miss a slipping arm clamp.
3. **Show the leftover.** After the drive has picked its turn, the host should read both sensors, compute the difference and refuse to open the brake above a limit. moteus does not do this (finding 1).
4. **Measure the angle pulse rate at set-up.** Do not trust the delivered state (finding 3).
5. **Keep the magnet strong and the brake far away.** A strong stray field can make a healthy joint pick the wrong turn (finding 4).

## Findings

**1. moteus picks the nearest turn and reports success, however poor the match.**
- Value: it forms two candidate positions, keeps the nearer one and sets the state to "output". There is no limit on the leftover and no warning.
- Source: `independent/commercial/vendor/moteus/fw/motor_position.h`, lines 1501 to 1582. The maker's guide (`docs/guides/dual-encoders.md` in the same source tree) calls this use "disambiguation" and gives no slip check.
- Type: code reading. Confidence: high, the code is short.
- Affects: COMMISSIONING, VIRTUALJOINT. Our simulated board does the same with one `round()` (`boards.py:112`).

**2. Two chips over one magnet do not catch a slipped magnet.**
- Value: the RLS "redundant" encoder has two separate reading heads and **one** ring. If the ring turns on its shaft, both heads read the same wrong angle.
- Source: [RLS product page](https://www.rls.si/eng/aksim-2-redundant-encoder) for the heads and the ring. The conclusion is ours.
- Type: maker's description plus our reasoning. Confidence: high.
- Affects: any plan that buys "redundancy" as one part.

**3. The MA600 sends no angle pulses in its delivered state.** *(Rewritten: the first version used a sheet marked confidential.)*
- Value: the rate bit is delivered as 1, which means 1 kHz. The pin setting is delivered as 000, and that choice has no pulse pin. The chip must be programmed first. Measure the pulse rate at set-up.
- Source: [MA600 Rev. 1.0](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf), p. 24, 25, 34, 36.
- Type: maker's specification, distributor's copy. Confidence: high for the sheet. No chip was measured.
- Also: search excerpts of the maker's pages say the MA600 is not for new designs and name the MA600A as replacement. The pages themselves did not load for us. No public MA600A data sheet was found, so its behaviour is **unverified**.
- Affects: STOPBOARD lines 71 and 328, MINCUSTOM line 39.

**4. A stray field could make a healthy MA600 pick the wrong turn.**
- Value, by hand: a sideways stray field turns the reading by up to asin(stray / magnet). Our spare margin is 8.1°, and sin 8.1° = 0.141. With a 45 mT magnet, 6.3 mT is enough. With a 20 mT magnet, the low end of the best range, 2.8 mT is enough.
- Source: field range from MA600 Rev. 1.0, p. 7. The MA600 sheet does not use the words "stray field", but p. 13 says to keep high-current paths away from the chip. AS5047P and AS5600 do claim to reject an even field (p. 3 of each). A field that changes across the chip, as near a brake, is not covered by that claim.
- Type: estimate from specifications. Confidence: medium for the sum, low for whether our brake makes such a field. No figure for the brake was found.
- Affects: VIRTUALJOINT, which has no stray field.

**5. RLS names magnetic brakes as a cause of encoder trouble.**
- Value: above 20 mT the AksIM-2 malfunctions for as long as the field lasts. Above 50 mT the ring may be damaged for good.
- Source: [AksIM-2 data sheet MBD01, issue 10](https://cdn.asp.events/CLIENT_Nineteen_F7A1E73F_5056_B725_6BE81DEAAC036B43/sites/MEWeek_2024/media/libraries/exhibitor-products/89438-MBD01_10EN_datasheet_bookmark.pdf), p. 22 and 26. Issue 11 exists and was not opened.
- Type: maker's specification. Confidence: high.
- Affects: any joint with the brake near the sensor.

**6. A chip exists that counts motor turns with no power at all.**
- Value: the ADMT4000 counts 0 to 46 turns at 0 nA supply. 46 / 15 = 3.07 joint turns, so it covers any limited joint. A one-turn slip of the joint sensor shows as a whole count of difference. It also shows a gear or coupling that slipped while off.
- Limits: the magnet must give 16 to 31 mT at 25 °C. The AS5047P wants 35 to 70 mT, so the two cannot simply share one magnet at one distance. Turned past its range while off, it can be wrong **with no fault flag**. A stray field above its maximum can upset the count.
- Setting it up: it must be reset once after assembly, by 46 clockwise turns or a field above 60 mT. With end stops in place, 46 motor turns are not possible. So reset it before the gear goes on, or build in a coil.
- Source: [ADMT4000 Rev. A](https://farnell.com/datasheets/4426417.pdf), p. 3, 4, 16, 18, 20, 38. AS5047P p. 9. Price: [DigiKey](https://www.digikey.fi/en/products/detail/analog-devices-inc/ADMT4000BRUZAB/25673872), €21.18 for one, 238 in stock.
- Type: maker's specification. Confidence: high for the chip, low for our use. moteus does not list it as a supported sensor, so the stop board would have to read it.
- Affects: STOPBOARD (a new input), WHERE-CUSTOM.

**7. "Multi-turn" often means "until the power goes".**
- Value: the AMT22's turn count is lost at power-off and starts again at zero. The RAIK060 does not count while off either. It stores its last position and accepts up to ±90° of movement. It warns only beyond ±90°, so a 24° slip gives **no** warning.
- Source: [AMT22 data sheet](https://www.sameskydevices.com/product/resource/amt22.pdf), p. 3. [RAIK060 data sheet](https://www.vishay.com/docs/32602/raik060.pdf), p. 14.
- Type: maker's specification. Confidence: high.
- Affects: shopping lists. The RAIK060 also shows that a maker already stores the last angle, which supports route 1.

**8. The MA600 may not say that its magnet has gone.**
- Value: its status register holds four flags: memory busy, two memory errors and a parity error. We found none for a weak field. The AS5047P has a "field too low" flag. The AS5600 drives its output low when the magnet is missing.
- But: by default the AS5047P only sets the flag and keeps sending an angle. Somebody must read it.
- Source: MA600 Rev. 1.0, p. 24. AS5047P, p. 26. AS5600, p. 33.
- Type: maker's specification. Confidence: medium, because we searched the text and did not read all 44 pages.
- Affects: STOPBOARD start test. None of these flags sees a magnet that turned and stayed in place.

**9. An inductive target can be screwed on.**
- Value: Vishay fixes the RAIK060 rotor with M2.5 or M1.6 screws, at 0.3 or 0.1 N·m by version, and suggests thread locker. A flat ring with several screws cannot turn by 24° unless the screws fail.
- Source: RAIK060, p. 9. The conclusion is ours.
- Type: maker's specification plus reasoning. Confidence: high for the mounting, medium for the conclusion.
- Affects: the mechanical design. A magnet cup with a pin or a flat should give the same benefit for less.

**10. A patent describes the slipped-joint problem, and its answer has our gap.**
- Value: it puts an absolute encoder directly across the joint, so slip in the drive cannot fool it. It stops the motor when expected and measured angles differ. It relies on one encoder. In what we read, a slip of the encoder's own mounting is not treated.
- Source: [US 8,760,100 B2](https://patents.google.com/patent/US8760100B2/en), description of figures 2B, 3 and 7. Read through a page summary, not in full.
- Type: maker's description. Confidence: medium.

**11. Gravity can settle the turn, but not on every axis.**
- Value, by hand: the LSM6DSO's offset is ±20 mg typical. Across a full 1 g that is 0.020 rad = 1.1°. With the axis tilted 80° from level, only 0.17 g is left and the error grows to about 6.6°. On an upright axis nothing is left.
- Source: [LSM6DSO data sheet](https://www.st.com/resource/en/datasheet/lsm6dso.pdf), p. 9.
- Type: estimate from a typical figure, not a maximum. Confidence: medium. The arm must be still.
- Affects: hips and shoulders with upright axes need another route.

**12. Slipped encoder magnets happen in hobby builds, but nobody counted them.**
- Value: one helper on a maker's forum blames a slipping magnet for a drive that needed calibrating again, and advises a printed sleeve with glue. It is a diagnosis from afar, not a measurement.
- Source: [ODrive forum, July 2024](https://discourse.odriverobotics.com/t/spinout-mechanical-power-issue/11666).
- Type: user report. Confidence: low.
- Nobody we found has published a slip rate or the torque at which a glued encoder magnet turns (two general searches).

## Contradictions with our pages

| File, line | It says | The source says |
|---|---|---|
| topics/STOPBOARD.md, 71 and 328 | MA600 sends 1 kHz pulses | Right once the chip is set up. In its delivered state no pin carries the pulses (finding 3) |
| topics/MINCUSTOM.md, 39 | The chip's pulse pin feeds the watcher while the drive reads other pins. Whether a ready board has that pin was open | A search excerpt of a seller's listing gives six pins: 3.3 V, clock, two data, select, ground. **No pulse pin.** The page is gone (error 410), so check the board |
| COMMISSIONING.md, 106 | "Use an output encoder, a homing move, or a rest position" | One output encoder is not enough if its hub can slip. The virtual joint shows it on 16 of 16 machines |
| COMMISSIONING.md, 156 | Output encoder $30, a guess | $24 for a board fits. A second one for route 2 is not in the sum |
| topics/VIRTUALJOINT.md, faults to worry about | Suggests an end stop, an index mark or a stored angle | Correct, but a second hub and a powerless turn counter are missing. Both need no movement |

**Evidence against our own advice here:**

- **Route 2 adds parts that can fail.** It will sometimes stop a healthy robot. With two sensors that disagree you also do not know which one lies. The right answer is to stay braked, not to vote.
- **Two magnetic sensors share a weakness:** one stray field can push both. That is why we ask for two chip types.
- **Route 1 alone may be enough.** It is free and catches the same 24°. We cannot show that route 2 is worth its cost until somebody knows how often records are lost and how often hubs slip.

## What remains unknown

- The stray field of the size 80 brake and of the motor at the sensor. We found no figure.
- How often magnets slip, by how much, and at what torque.
- The full accuracy of an IPS2550 with home-made coils. The maker's figure is for ideal coils.
- Whether REV's gear kit and the force flange leave room for a second hub.
- Everything about the MA600A: no public data sheet was found.
- Optical sensors in a dusty, greasy joint. We could not open a data sheet.

## Experiment cards

**Hardware cards are proposals, not approved procedures** ([status](../procedures/README.md)).

**A. Add the witnesses to the virtual joint**
- Question: do routes 1, 2 and 3 stop all slips before the brake opens?
- Why: today 16 of 16 one-turn slips pass.
- Method: repeat the two "slipped while off" cases. Add each route alone. Also slip by every angle from 0 to 360°.
- Expected by hand: with today's 3.72° limit, 104° / 360° = 29% of all angles pass. With a second hub and a 3° alarm, none above 3°.
- Would change our minds: healthy machines refused more often than 1 in 100 starts.
- Load: light to heavy, depending on the number of machines. Priority: high.

**B. Stray field of the brake at the sensor**
- Question: how many millitesla reach the chip with the coil on and off?
- Why: 2.8 to 6.3 mT could spoil the choice of turn.
- Method: brake alone on a table, coil from a current-limited supply, a field meter at 10, 20, 30 and 50 mm. No motor and no arm.
- Expected by hand: none. We have no figure to start from.
- Would change our minds: over 2 mT at the planned place means shielding or an inductive sensor.
- Load: hardware. Priority: high, before the joint is drawn.

**C. At what torque does a magnet hub slip?**
- Question: does glue hold as well as a pin or screws?
- Method: unpowered hubs with a lever and small weights, before and after warm and cold cycles. Mark the hub and the shaft.
- Expected by hand: a magnet and cup of about 10 g at 5 mm radius have an inertia near 0.010 kg × (0.005 m)² / 2 = 1.3 × 10⁻⁷ kg·m². Even 10,000 rad/s² needs only 0.0013 N·m. A sound bond should carry far more, so failures would come from bad glue, heat or knocks.
- Would change our minds: any glued hub that slips under 0.05 N·m after the cycles.
- Load: hardware. Priority: medium.

**D. ADMT4000 on the motor shaft**
- Question: does the count stay right through 1,000 power cuts, with the shaft turned by hand while off?
- Method: maker's test board and magnet, no drive power. Then again beside the brake.
- Expected by hand: no errors. The maker states under 1 part in a million wrong at 16 mT.
- Would change our minds: a single wrong count without a flag.
- Load: hardware. Priority: medium.

## Sources

**Opened** (data sheets were searched and read in part, on the pages cited):

- MPS MA600 Rev. 1.0: accuracy, pulse output, delivered settings, status register, mounting.
- MPS AN245, a calibration note: skimmed for alignment. It adds nothing on stray field.
- ams AS5047P, version 2-00, and AS5600, version 1-06, [here](https://www.infineon.com/row/public/documents/24/49/infineon-as5047p-datasheet-en.pdf) and [here](https://www.infineon.com/row/public/documents/24/49/infineon-as5600-datasheet-en.pdf): error, field range, magnet flags.
- RLS AksIM-2 MBD01 issue 10, and the RLS redundant encoder page.
- Same Sky AMT21 and AMT22. Price from [DigiKey](https://www.digikey.fi/en/products/detail/same-sky-formerly-cui-devices/AMT212A-V/8537384).
- Vishay RAIK060, revision 21-Dec-2026: specification, mounting, power-off memory.
- [Renesas IPS2550](https://www.renesas.com/en/document/dst/ips2550-datasheet): accuracy, stray field claim.
- ADI ADMT4000 Rev. A: turn counter, limits, reset, faults. DigiKey page for the price.
- ST LSM6DSO: offset only.
- US patent 8,760,100 B2 and the ODrive forum thread: both through a page summary.
- moteus source and guides: `motor_position.h`, `ma732.h`, `dual-encoders.md`, `encoders.md`.
- Project pages named above, and the project price lists (`independent/commercial/architecture/prices.csv`, `independent/commercial/studies/buildopen/catalogue.csv`).

**Could not open:** MPS product pages, the breakout seller's page, ADI's product page, the iC-PZ data sheet, and the RAIK060 listing with the £191.36 price. For those we had search excerpts only, and the text says so. The shared search allowance ran out near the end, so prices for IPS2550, AS5600, AMT22 and AksIM-2 were not looked up.
