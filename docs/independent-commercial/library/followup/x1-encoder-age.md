# How old is the motor angle on an x1 and an n1?

**On paper, the two boards behave differently, because they carry different encoder chips.**

| Board | Fitted chip, every published revision | Age of the reading when the drive gets it | Angle the drive then uses |
|---|---|---|---|
| **n1** (r1, r1.1, r1.2, r1.3) | AS5047P | About one control step, 50 µs | **About right**, within about 5 µs |
| **x1** (r1, the only one) | MA600 | Almost nothing, about 2 µs | **About one step ahead**, 50 µs |

The firmware adds one step of motion to every reading. That cancels the n1's old reading. The x1's reading is already fresh, so the same step becomes an error.

**At 12 rad/s at the joint, the x1's error is 0.18 rad, or 10° electrical.** With a 60 A order, steady speed and a cold motor (25 °C):

| Case | n1 (angle right) | x1 (one step ahead) |
|---|---:|---:|
| Torque, no heating current | as ordered | 1.6% low |
| Braking torque, regen limit at `0` | as ordered | **16% above the order** |
| Returned to the supply, limit off (`nan`) | 750 W | 736 W |
| Returned to the supply, limit at `0` | 604 W | **750 W** |

**What to do**
- **x1:** leave `servo.max_regen_power_W` at `nan`. In full braking at our 12 rad/s top speed, `0` gives no dependable benefit: the two settings are within about 3% of each other between 25 and 80 °C, and winding temperature decides which is lower (sum D). `0` also raises the braking torque 16% above the order.
- **n1:** the setting should work as the maker intends. It still removes only 146 W of 750 W here.
- **Either board:** the clamp must do the whole job alone.
- **Before buying an x1:** ask or check which encoder chip is fitted. A distributor lists the MA600 as not for new designs (finding 2).
- Ordinary torque hardly suffers. This is not a reason to avoid the x1.

Nothing was measured or run. This comes from data sheets, board files and code, with sums by hand. "Pin" means our saved copy of the maker's source, commit `dfd74db`.

## Words used

- **Control step:** one round of the drive's calculation, 50 µs at our 20 kHz.
- **Electrical angle:** rotor angle times the pole pairs, 20 here.
- **Braking current (q)** makes torque. **Heating current (d)** makes almost only heat.
- **Chip select (CS):** the wire the drive pulls low to start a reading and lets go high to end it.
- **Lead:** how far the angle in use is ahead of the true angle at the moment the currents were sampled.

## Hand sums

Inputs are those of [regen-limit.md](regen-limit.md): 0.083 N·m/A, 20 pole pairs, 15:1, heat 0.0407 W/A² × I².

**A. Timing in one step.** Time zero is the current sample. Values marked * are our estimates, not from a source.

| Item | n1, AS5047P | x1, MA600 |
|---|---:|---:|
| When the chip fixes the reading | end of the *previous* request: −50 + 3 to 6* = −47 to −44 µs | start of *this* request: +1 to 2* µs |
| Delay left inside the chip | 1.5 to 1.9 µs | −0.5 to +0.5 µs |
| Wait for the chip's own refresh | 0 to about 5 µs (see finding 3) | 0 to 1.3 µs |
| So the reading describes the time | −53 to −45 µs | about −1 to +3 µs |
| The code adds one step | +50 µs | +50 µs |
| **Lead** | **about −3 to +5 µs** | **about +49 to +53 µs** |

**B. Lead as an angle.** Motor speed × 20 × lead.

| Joint | Electrical speed | x1, 50 µs | n1, at worst 5 µs |
|---:|---:|---:|---:|
| 2 rad/s | 600 rad/s | 0.03 rad, 1.7° | 0.003 rad |
| 6 rad/s | 1,800 rad/s | 0.09 rad, 5.2° | 0.009 rad |
| 12 rad/s | 3,600 rad/s | 0.18 rad, 10.3° | 0.018 rad, 1.0° |

**C. Full 60 A order at 12 rad/s on the x1.** sin 0.18 = 0.179, cos 0.18 = 0.984.

- Limit off: real braking current 60 × 0.984 = 59.0 A. Torque is 1.6% low. A stray 60 × 0.179 = 10.7 A appears on the other axis.
- Power: 59.0 × 0.083 × 180 = 882 W. Heat: 0.0407 × 60² = 146 W. Returned: **736 W**.
- Limit at `0`: both orders reach 60 A. Real braking current 59.0 + 10.7 = 69.8 A. Real heating current 59.0 − 10.7 = 48.3 A.
- Torque: 69.8 ÷ 60 = **1.16 times the order**. The total is still 85 A.
- Power: 69.8 × 0.083 × 180 = 1,043 W. Heat: 0.0407 × (69.8² + 48.3²) = 293 W. Returned: **750 W**.

**D. From what speed does `0` make full braking worse on the x1?**
- Extra heat is 146 W. Extra braking power is about 60 × (motor speed ÷ 1,000) × 0.083 × motor speed.
- Cold, they are equal at motor speed² = 146 × 1,000 ÷ 4.98 = 29,300, so 171 rad/s. That is 11.4 rad/s at the joint.
- **A warm winding moves this point.** Its resistance rises and its torque per amp falls. We use the temperature factors in `joint/outside/data.py`: +0.393% per °C for the winding, and −0.064% per °C for torque per amp. The path stays at 0.0031 Ω.

| Winding | Resistance in all | Torque per amp | Extra heat | Equal at, joint | At 12 rad/s: `nan` / `0` returns |
|---:|---:|---:|---:|---:|---:|
| 25 °C | 0.0271 Ω | 0.0830 N·m/A | 146 W | 11.4 rad/s | 736 / 750 W |
| 80 °C | 0.0323 Ω | 0.0801 N·m/A | 174 W | 12.7 rad/s | 676 / 657 W |

- At 12 rad/s the two settings tie with the winding near 48 °C. **So this is a near tie, not a rule.**
- Hard slowing pushes the other way. The extra 0.03 rad of finding 8 adds about 26 W of braking power, enough to bring the 80 °C row back to a tie.
- Type: estimate. Confidence: high that it is a near tie, medium for the exact speeds.
- On an n1 at 80 °C the same sums give 690 W and 516 W, so there `0` keeps its benefit.

**E. Lowering 17.3 N·m (13.9 A) with the limit at `0`.** The position loop holds the torque, so it orders less braking current when the angle leads. Cold motor, gear friction ignored.

| Joint | Braking power | n1 returns | x1 returns | `nan` returns |
|---:|---:|---:|---:|---:|
| 2 rad/s | 34.6 W | nothing, draws 7.8 W | nothing, draws 5 W | 27 W |
| 6 rad/s | 104 W | nothing, draws 7.8 W | 24 W | 96 W |
| 12 rad/s | 208 W | 53 W | 120 W | 200 W |

- n1 at 12 rad/s: heating current is cut to 60 A. Heat 0.0407 × (13.9² + 60²) = 154 W. 208 − 154 = 53 W after rounding.
- x1 at 12 rad/s: the loop orders 5.8 A braking and 46 A heating. The real currents are 13.9 A and 44.2 A. Heat 87 W. 208 − 87 = 120 W after rounding.
- So for lowering, `0` still helps on an x1. It just helps less.

**F. At 30 kHz, the factory rate.** The lead shrinks to 33 µs, 0.12 rad at 12 rad/s. Real braking current 59.6 + 7.2 = 66.7 A, 11% above the order. Returned: 997 − 293 = 704 W, against 744 W with `nan`. The two settings are equal at 14 rad/s cold, above our top speed.

**G. How sure is the n1's 604 W?** It is for no lead at all. A lead of −3 to +5 µs gives about 594 to 619 W.

## Findings

**1. Every published n1 has an AS5047P.**
- Value: part `AS5047P-ATSM` in r1, r1.1, r1.2 and r1.3, in both schematic and board file. No MA600 in any of them.
- Source: pin, `hw/n1/*/moteus_n1.sch` and `.brd`; [folder online](https://github.com/mjbots/moteus/tree/main/hw/n1). The firmware picks the same chip for this board (`fw/moteus_controller.cc:512-517`).
- Type: maker's design files, code reading. Confidence: high for the files. We did not look at a real board. The four revisions match the online folder.
- Affects: `CONTROLLERS.md:207`.

**2. The only published x1 has an MA600.**
- Value: U7, value `MA600`, order code `MA600GQE-0000`, marked as fitted.
- Source: pin, `hw/x1/r1/aux1.kicad_sch:4531-4551` and `hw/x1/moteus_x1.kicad_pcb:43273-43321`. The online folder also lists only `r1`. The firmware selects `kDefaultOnboardMa600` for families 3 and 4 (x1 and r5).
- The maker's [encoder overview](https://mjbots.github.io/moteus/guides/encoder-overview/) says the onboard chip is an AS5047P or an MA600, without saying which board has which. The [encoder reference](https://mjbots.github.io/moteus/reference/encoders/) still names only the AS5047P. The [x1 launch post](https://blog-575.pages.dev/2025/05/01/moteus-x1) names no chip.
- The maker's [current online schematic](https://raw.githubusercontent.com/mjbots/moteus/main/hw/x1/aux1.kicad_sch) still says `MA600GQE-0000` (read through a page-summary tool, 2026-12-23).
- **A later x1 may carry another chip.** [DigiKey](https://www.digikey.co.uk/en/products/detail/monolithic-power-systems-inc/MA600GQE-0000-P/24709818) lists the MA600 as "Not For New Designs". Search summaries say the chip maker points new designs to the MA600A, but its own pages would not load, so that part is **unverified**.
- We have no public figure for the MA600A's delay. If an x1 has that chip, this page does not cover it. Read the marking on the real board.
- Type: maker's design files, code reading; distributor listing for the chip's status. Confidence: high for the published files, low for what a future board will carry.
- Affects: `regen-limit.md`, "The angle question".

**3. The AS5047P answers with the reading from the previous request.**
- Value: the reading is fixed when CS goes high, and sent during the next request. In this firmware the next request is one control step later.
- Its own delay is 90 to 110 µs. The chip predicts that away at constant speed, leaving 1.5 to 1.9 µs. The firmware reads the corrected register (it sends `0xffff`, so address 0x3FFF).
- The 1.5 to 1.9 µs is listed for the chip's pulse outputs. Printed page 9 says the correction covers SPI too. So the n1's "within about 5 µs" is our inference, not a maker's figure for SPI.
- The refresh row prints 202, 222 and 247 "ns". That cannot be squared with a rate. We read it as possibly kHz, so 4.0 to 5.0 µs. **Unverified.** It changes the lead by at most 5 µs.
- Source: [AS5047P v2-00](https://www.infineon.com/row/public/documents/24/49/infineon-as5047p-datasheet-en.pdf), printed pp. 7, 8, 9, 10, 13 and figure 15 (our saved copy); pin, `fw/as5047.h:35-45`.
- Type: maker's specification, code reading. Confidence: high for the one-step age, medium for the last few µs.
- Affects: `CONTROLLERS.md:207`.

**4. The MA600 answers with a fresh reading.**
- Value: new data every 1/800 kHz = 1.25 µs. The output is frozen when CS goes low and sent in that same request.
- Added delay is −0.5 to +0.5 µs with its filter at settings 5 to 12, at constant speed. At setting 0 it is 32 µs.
- Source: MPS MA600 Rev. 1.0, 28 June 2023, pp. 7, 16 (table 4, figure 11) and 28 (table 12); [distributor's copy](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf). It is marked proprietary, not confidential or preliminary. The maker's product page did not load, so we could not confirm that the maker posts this same revision.
- We used nothing from the confidential MA600A sheet.
- Type: maker's specification. Confidence: medium to high. The sheet is clear, but we read a distributor's copy.
- Affects: `regen-limit.md`, which left this open.

**5. The firmware sets the MA600's filter to 6, so its delay stays cancelled.**
- Value: the default `aux1.spi.filter_us` is 64, which the code turns into setting 6: 80 µs time constant, 5.8 kHz bandwidth, delay cancelled at constant speed.
- **Trap:** `filter_us = 0` selects setting 0. That brings back 32 µs of delay. It would cut the lead to about 18 µs by accident, with more noise. We do not advise it as a fix.
- Source: pin, `fw/aux_common.h:52`, `fw/ma732.h:89-106`, `fw/aux_port.h:1168-1183`; MA600 table 12.
- Type: code reading, maker's specification. Confidence: high.
- Affects: x1 settings in `joint/outside/data.py`.

**6. The read order is the same on both boards.**
1. The hardware samples the phase currents (`fw/bldc_servo.cc:586-600`, `856-861`).
2. The drive pulls CS low and starts the encoder request (`:893`, `fw/stm32_spi.h:111`).
3. It waits for the current readings to finish (`:904`, `:928-929`).
4. It collects the encoder answer and lets CS go high (`:979`, `fw/stm32_spi.h:138`).
5. It filters the angle and **adds one step of motion** (`fw/motor_position.h:1302-1359`).
6. It uses that angle to split the currents of point 1 into q and d (`fw/bldc_servo_control.h:588-615`).
- So the currents belong to time zero, but the angle belongs to the reading plus one step.
- Type: code reading. Confidence: high.
- Affects: `regen-limit.md`, sums F and G.

**7. We found no correction for the chip's age.**
- Value: the code treats an AS5047P and an MA600 the same after the read. We found no setting for encoder age or lead.
- A search of the maker's documents and blog found nothing on it either (two web searches, and a text search of the pin's `docs` and changelog).
- Type: code reading, search result. Confidence: medium. Absence is hard to prove.
- Affects: a possible question to the maker. We have not contacted anyone.

**8. Speeding up or slowing down adds a smaller error, on both boards.**
- Value: the firmware's own filter (400 Hz) trails by acceleration ÷ 1,013². At our limit of 100 rad/s² at the joint, that is 1,500 ÷ 1.03 million × 20 = 0.029 rad electrical, 1.7°.
- It is a lag while speeding up and a lead while slowing down. In hard braking it therefore adds to the x1's lead: 0.18 + 0.03 = 0.21 rad.
- The MA600's own filter adds only about 0.0002 rad (80 µs setting, by its published transfer function).
- Source: pin, `fw/motor_position.h:76, 832-835`; MA600 p. 28, equations 2 to 4.
- Type: estimate. Confidence: medium.
- Affects: braking sums above, which leave this out except where sum D says so.

**9. Our controller comparison has a row that fits the x1, but it is labelled as a mistake.**
- Value: the simulation ran moteus code twice, with the encoder answer one step old and with a fresh one. These are typical errors on motor M83 at 12 A:

| Row in `CONTROLLERS.md` | Turning | Fast | Encoder it matches |
|---|---:|---:|---|
| moteus | 147 mA | 298 mA | AS5047P: n1, c1 |
| moteus, angle not late | 199 mA | 520 mA | MA600: **x1** |

- The page calls the second row "our mistake". It was the wrong case for an n1, but on paper it is the right one for an x1.
- Both rows use n1 code and matched electronics. The second is a stand-in for an x1's encoder timing, not a simulation of an x1.
- This is not independent proof of the lead. We chose the encoder age in that simulation.
- M83 is not our joint's motor, so the figures do not carry over.
- **A second effect:** the same study's "as bought" runs always give the x1 one step of encoder delay, as if it had an AS5047P (`independent/commercial/studies/faceoff/setups.py:105-107`, function `native`). So every x1 result made through that function has the wrong encoder age. On paper its turning errors under load are too good. We did not list the tables or estimate the size.
- Source: `CONTROLLERS.md`, table "matched load" and the note at line 207; `setups.py`, `MATCH`.
- Type: our simulation, code reading. Confidence: high that the rows need the board named.
- Affects: `CONTROLLERS.md`; `studies/faceoff/setups.py`.

## Pages to correct

| Place | Now | Should say |
|---|---|---|
| `regen-limit.md`, first table | "Angle exact" or "one step ahead", undecided for the x1 | On paper, "one step ahead" is the x1 and "exact" is the n1 |
| `regen-limit.md`, "MA600 answer age: unverified" | Unverified | Fresh within about 2 µs, from MA600 Rev. 1.0 |
| `regen-limit.md`, bench supply advice | `0` may help | On an x1 it helps in lowering. In full braking near 12 rad/s it is a near tie with `nan`, and braking torque rises 16% |
| `CONTROLLERS.md:207` | The usual encoder is an AS5047P, one request old | True for the n1 and c1. The x1 has an MA600 with a fresh answer |
| `CONTROLLERS.md`, both matched tables | "moteus" and "moteus, angle not late" | Name the boards: the first has the n1 and c1 encoder timing, the second the x1's |
| `studies/faceoff/setups.py:105-107` | Gives c1, n1 and x1 an AS5047P's delay | The x1 should have no such delay. Its "as bought" results need a rerun or a warning |

## What would change our mind

- A measured d and q split on a real x1 that shows a lead well under 50 µs.
- An x1 board with a different chip from the published files.
- A maker's MA600 sheet with a different delay or read order.
- A line in the firmware that corrects for age and that we missed.
- A calibration that hides the lead. We think it cannot: the tool turns the motor both ways and averages the two (`lib/python/moteus/calibrate_encoder.py:309-345`), so an error that follows speed should cancel.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| 1. Does encoder age alone explain the two columns? | Checks sums C, D and E | Maker's simulated drive, our motor, 20 kHz, 60 A. Feed the encoder value fresh, then one step old. 60 A braking at 180 rad/s, `nan` and `0`. Log the motor's true currents | Fresh: 59.0 A and 736 W, then 69.8 A and 750 W. Old: 60 A and 750 W, then 60 A and 604 W | The two ages differ by less than 5% | Light | High, together with card 2 of `regen-limit.md` |
| 2. Would removing the added step fix the x1? | A small firmware change could restore the setting | Same run, fresh encoder. Use the angle before the added step for q and d only | Results move to the "old" column of card 1 | Current loop turns unstable, or no change | Light | Medium |
| 3. What is the lead on real boards? | Settles the question | Guarded dynamometer: a machine that turns the motor at a set speed and measures torque. x1 and n1 at 20 kHz, no arm. Order heating current only, −20 A then +20 A, braking current zero. Repeat at several speeds, both directions. Half the torque difference between the two orders removes drag. No shared clock is needed | At 180 rad/s, 20 × 0.179 × 0.083 = 0.30 N·m on the x1, and 0.03 N·m or less on the n1. It grows with speed. −20 A should brake and +20 A should drive, in both directions. A part that stays the same at all speeds is a fixed calibration error, not a lead | Same torque on both boards | Hardware | Medium, before any use of the setting on an x1 |
| 4. When does each chip fix its reading? | Replaces our estimates marked * in sum A | Scope on CS and on the drive's debug pin | CS falls 1 to 2 µs after the current sample and rises 3 to 6 µs after it | Any figure above 10 µs | Hardware | Low |

## Sources opened

- Pin `dfd74db`: `fw/ma732.h`, `fw/as5047.h`, `fw/stm32_spi.h`, `fw/aux_port.h`, `fw/aux_common.h`, `fw/bldc_servo.cc`, `fw/bldc_servo_control.h`, `fw/motor_position.h`, `fw/moteus_controller.cc`, `fw/moteus_hw.cc`, `fw/test/simulation_fixture.h`, `lib/python/moteus/calibrate_encoder.py` (parts of each).
- Pin board files, part names only: `hw/n1` (four revisions), `hw/x1`, `hw/c1`, `hw/r5`.
- Pin documents: `docs/reference/encoders.md`, `docs/reference/configuration.md`, `docs/reference/hardware.md`, `docs/guides/encoder-overview.md`.
- MPS MA600 Rev. 1.0, pp. 1, 2, 7, 16, 25, 26, 28. AS5047P v2-00, printed pp. 7 to 13.
- Online, through a page-summary tool: the maker's `hw/x1` and `hw/n1` folder listings, the encoder overview, the x1 launch post, the MA600 blog tag page. The MPS product page returned an error.
- Project: `library/followup/regen-limit.md`, `joint/outside/data.py` (one line), `library/audit/angle.md` (one line).
- Added in the repair: `CONTROLLERS.md:176-210`, `studies/faceoff/setups.py` (parts), the maker's current online x1 schematic, and DigiKey's MA600 page. Three pages on the MPS site returned an error.

## Changed after review

The main claim, the timing sums and the advice did not change. The review is [x1-encoder-age-REVIEW.md](x1-encoder-age-REVIEW.md).

- **Crossover (summary, sum D, table of corrections).** The page said `0` returns more than `nan` above 11.4 rad/s. That is true only for a cold motor. It now says "near tie" and shows a warm case. Our 80 °C figures (676 and 657 W) differ from the review's (705 and 689 W) because we also let torque per amp fall with heat, and start from the 25 °C used in `data.py`.
- **Controller comparison (new finding 9).** The row that matches an x1's encoder is "moteus, angle not late". While checking this we found that the same study's "as bought" x1 runs all use the wrong encoder delay.
- **Hardware card 3.** The old test needed two clocks matched to a few microseconds and did not say how. The review's torque test replaces it. We added orders of both signs, because the unwanted torque brakes in both directions and would otherwise look like drag.
- **Chip on a future x1 (finding 2, "What to do").** Now a buying check. The review had only a search summary. DigiKey's page confirms the "not for new designs" status. The move to the MA600A is still unverified at its maker.
- **Smaller points.** Refresh wait up to 5 µs, the n1's 5 µs marked as our inference, a range for the 604 W, and the 30 kHz crossover.
- **Kept as it was.** About 0.0002 rad for the MA600's own filter. The review's 0.00024 rad rounds to the same figure.
