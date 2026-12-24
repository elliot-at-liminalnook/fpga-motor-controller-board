# Review of x1-encoder-age.md

**The main claim survives.** On paper the n1's angle is about right and the x1's is about one control step (50 µs) ahead. I re-read the code, both data sheets and the board files, and redid every sum. I found no contrary source.

**Four things need correcting:**

1. **The 11.4 rad/s crossover is for a cold motor only.** With the winding near 50 °C it reaches our 12 rad/s top speed. At 80 °C it is 12.6 rad/s. So "`0` returns more than `nan`" is a near tie (14 W in 750 W), not a rule.
2. **A project table is affected, and the page's correction list misses the effect.** In `CONTROLLERS.md` the row that fits an x1 is "moteus, angle not late", not "moteus".
3. **Hardware card 3 cannot work as written.** It compares the drive's reported angle with a scope, but does not say how the two are timed to within 50 µs.
4. **The chip on a future x1 is less certain than the page suggests.** A search result says the maker now steers new designs from the MA600 to the MA600A. I could not open the maker's page to confirm it.

The advice itself stands: leave `servo.max_regen_power_W` at `nan` on an x1, and size the clamp to do the whole job. The better reason is that `0` gives no dependable benefit in full braking and raises braking torque 16% above the order.

Nothing was run or measured. "Pin" is our copy of the maker's source, commit `dfd74db`.

## Verdict per finding

| # | Claim | Verdict | My evidence |
|---|---|---|---|
| 1 | Every published n1 has an AS5047P | **Holds** | `AS5047P-ATSM` in the `.sch` and `.brd` of r1, r1.1, r1.2, r1.3 and the top folder. No MA600 in those files |
| 2 | The published x1 has an MA600 | **Holds for the files** | `hw/x1/r1/aux1.kicad_sch:4551, 4587`; `moteus_x1.kicad_pcb:43273, 43321`. The [current online schematic](https://raw.githubusercontent.com/mjbots/moteus/main/hw/x1/aux1.kicad_sch) still says `MA600GQE-0000`. See correction 4 |
| 3 | The AS5047P answers one request late | **Holds** | AS5047P v2-00, p. 13 and figure 15: sampled when CS rises, sent with the next read. The firmware makes one request per step |
| 4 | The MA600 answer is fresh | **Holds** | MA600 Rev. 1.0, p. 16, table 4: CS falling freezes the output. P. 7: 800 kHz refresh, added delay ±0.5 µs at filter settings 5 to 12 |
| 5 | The firmware uses filter setting 6 | **Holds** | `fw/aux_common.h:52` gives 64; `fw/ma732.h:91-94` turns it into 6; table 12 gives 80 µs, 5.8 kHz, delay cancelled |
| 6 | Same read order on both boards, then one step added | **Holds** | `fw/bldc_servo.cc`, `ISR_DoSense`; `fw/aux_port.h:133-175`; `fw/motor_position.h`, `filtered_value += dt_ * velocity`. The exception that skips the added step (lines 1129, 1176, 1363) is for Hall sensors only |
| 7 | No correction for the chip's age | **Holds, medium** | None in the pin. A page-summary tool found none in the maker's current `motor_position.h` either. Two more web searches found no discussion of it |
| 8 | Extra error while speeding up or slowing down | **Holds** | 1,500 ÷ 1,013² × 20 = 0.029 rad. From equations 2 to 4, I get 0.00024 rad for the MA600's own filter, against "about 0.0002" |

## Sums redone

| Sum | Page | Mine | Verdict |
|---|---:|---:|---|
| A. Lead, x1 | +49 to +53 µs | +49 to +53 µs | Agrees. It rests on the estimates marked * |
| A. Lead, n1 | −3 to +5 µs | −3.4 to +4.5 µs | Agrees |
| C. x1, `nan` | 736 W | 882 − 146 = 736 W | Agrees |
| C. x1, `0` | 69.8 A, 750 W | 69.8 A, 1,043 − 293 = 750 W | Agrees, sign included |
| D. Crossover | 11.4 rad/s | 11.4 rad/s cold | **Incomplete**, see correction 1 |
| E. x1 lowering at 6 rad/s | 24 W | orders 10.1 A and 43 A; returns 24 W | Agrees |
| E. x1 lowering at 12 rad/s | 120 W | orders 5.8 A and 46.2 A; returns 120 W | Agrees |
| F. 30 kHz | 66.7 A, 704 W | 66.7 A, 704 W | Agrees. The crossover there is 14 rad/s, which the page omits |

The n1's 604 W is for zero lead. Its own range of −3 to +5 µs gives about 594 to 619 W.

## Corrections

**1. The crossover moves with winding temperature.**
- Extra heat from the setting is 1.5 × R × 60². Extra braking power at 12 rad/s is 60 × 0.179 × 0.083 × 180 = 160 W.
- Copper gains about 0.39% resistance per °C. This is the usual handbook figure; I did not open a source for it.

| Winding (path kept at 0.0031 Ω) | R total | Extra heat | Crossover | At 12 rad/s: `nan` / `0` |
|---|---:|---:|---:|---:|
| 20 °C | 0.0271 Ω | 146 W | 11.4 rad/s | 736 / 750 W |
| 80 °C | 0.0328 Ω | 177 W | 12.6 rad/s | 705 / 689 W |

- The two settings tie at 12 rad/s when the winding is near 50 °C.
- Sustained slowing pushes the other way. The 0.03 rad of finding 8 adds about 26 W of braking power.
- Type: estimate. Confidence: high that it is a near tie, medium for the exact speeds.
- Affects: `x1-encoder-age.md` (summary, sum D, "Pages to correct"), `regen-limit.md`.

**2. The controller comparison uses the n1's encoder for "moteus".**
- Our simulation at 12 A gives these typical errors:

| Row in `CONTROLLERS.md` | Turning | Fast | Fits |
|---|---:|---:|---|
| moteus | 147 mA | 298 mA | AS5047P: n1, c1 |
| moteus, angle not late | 199 mA | 520 mA | MA600: **x1** |

- The text calls the worse result "our mistake". For an x1 it is the right case.
- This also supports the page: our simulation already showed what a fresh angle costs. It is not independent proof, because we chose the encoder age in it.
- That table is for a different motor (M83), so its figures do not carry over to our joint.
- Type: our simulation, code reading. Confidence: high that the row labels need the board named.
- Affects: `CONTROLLERS.md`, table "matched load" and the note at line 207.

**3. Card 3 needs a timing reference.**
- An angle read over the data bus has no stated time stamp good to a few microseconds. Its own delay could hide a 50 µs lead.
- A better test needs no shared clock. On a guarded dynamometer (a machine that turns the motor and measures torque), order heating current only and measure torque at several speeds, both ways.
- By hand: at 180 rad/s and 20 A of heating current, an x1 should show 20 × 0.179 × 0.083 = 0.30 N·m. An n1 should show 0.03 N·m or less.
- Drag must be subtracted, by repeating with zero current.
- Load: hardware. Priority: medium. What would change our minds: the same torque on both boards.

**4. A later x1 may carry another chip.**
- A web search summary says the maker lists the MA600 as not recommended for new designs and points to the MA600A. **Unverified:** the [maker's product page](https://www.monolithicpower.com/en/products/ma600.html) did not load.
- I used nothing from the preliminary MA600A sheet. Its delay is therefore unverified here.
- The page already says to read the marking on the real board. That should be a buying check, not a footnote.
- Confidence: low to medium.

## Smaller points

- The page reads the AS5047P's printed "222 ns" as perhaps 222 kHz, 4.5 µs. The same row prints 202 to 247, so the longest wait would be 4.95 µs. This changes nothing.
- The 1.5 to 1.9 µs of leftover delay is specified for the pulse outputs, not for SPI. The page says so. The n1's "within 5 µs" is therefore an inference.
- "Start of this request, +1 to 2 µs" is an estimate. An error of a few microseconds would not change the verdict.
- The filter trap in finding 5 is right: 50 − 32 = 18 µs. The MA600 sheet confirms that setting 0 turns off its delay cancellation.

## What I did not check

- No real board, chip marking or measurement.
- The maker's own copy of the MA600 sheet. I read our saved Rev. 1.0, marked proprietary, not confidential or preliminary.
- The x1 launch post and the encoder overview online. I read the overview in the pin only.
- Whether maker's staff have discussed this in a private or sign-in forum.

## Sources opened

- Pin: `fw/ma732.h`, `fw/as5047.h`, `fw/stm32_spi.h`, `fw/aux_port.h`, `fw/aux_common.h`, `fw/bldc_servo.cc`, `fw/bldc_servo_control.h`, `fw/motor_position.h`, `fw/moteus_controller.cc`, `fw/moteus_hw.cc`, `fw/test/simulation_fixture.h`, `lib/python/moteus/calibrate_encoder.py` (parts); board files by text search.
- MPS MA600 Rev. 1.0, pp. 1, 2, 7, 16, 28. AS5047P v2-00, pp. 7 to 9 and 13.
- Online, through a page-summary tool: the maker's `hw/x1` folder and schematic, `motor_position.h` on the main branch, and the [MA600 support post](https://blog-575.pages.dev/2025/01/02/ma600-encoder-support-in-moteus), which does not discuss delay.
- Project: `regen-limit.md`, `CONTROLLERS.md:176-210`, `joint/outside/data.py` (one line).

*Hardware cards on this page are proposals. No hardware step here is approved; each needs the owner's decision first.*
