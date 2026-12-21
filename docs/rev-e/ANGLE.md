# Bind an encoder by model, message and measurement time

**Use a dedicated motor channel. Budget a second channel when joint position matters.** One fast local serial interface, a differential pulse receiver and a differential serial adapter cover useful but different sensors. Populate only the interfaces a drive needs. Keep the source, sample time, possible age, units, calibration identifier, health, sequence and a separate receipt time for each reading. A checksum cannot establish age, shaft identity or mount integrity.

## A longer angle record reduces undetected corruption

We ran [the C receiver](../../reve/controller/angle.h) on every possible nominal count for five profiles. We also deliberately changed every combination of one to four data bits of a zero-angle frame, with temperature count 33,351 in the long message. Start and stop bits, timing and electrical levels were ideal for this comparison. All single-bit changes were caught. Counts are [combinatorial tests](../../reve/evidence/wire-damage.csv), **not** probabilities.

| Profile | Assumed command and reply time | Two changed bits accepted | Wrong angle within 1° of mechanical rest, yet over 5° electrical on 20 pole pairs |
|---|---:|---:|---:|
| AS5047P, two serial frames at 5.25 MHz | 7.15 µs | 105 / 120 | 11 |
| AMT212B-V or OA1, short reply, 2 Mbit/s | ≥18.0 or 18.2 µs | 56 / 120 | 6 |
| OA1 combined angle and temperature | 33.2 µs assumed | 0 / 780 | 0 |

The [OA1 protocol](https://docs.odriverobotics.com/v/latest/hardware/oa1-protocol.html) provides an 8-bit error check on the five-byte response. It rejected all 9,880 three-bit changes too. It admitted 466 of 91,390 four-bit changes. Of these, 386 changed the angle. This is a stronger input with an acquisition cost. The [OA1 sensor](https://docs.odriverobotics.com/v/latest/hardware/oa1-datasheet.html) is a 12-bit MA702 even though the short message has a 14-bit field. For stimulus generation we left two low bits zero. The driver accepts the full short word but reports only 12 bits of physical resolution.

- A local serial number can detect a missing memory transfer. A previously valid value repeated on a fresh transfer can look just like rest. A grounded data input on AS5047P can produce a valid zero word. Require a separate health transaction, known transitions and motion consistency. A stuck cable or missing shaft may still defeat these checks.
- The two-byte replies carry no echoed request or node. Of all 65,536 possible two-byte values, 16,384 satisfy the short angle format. A switch from an angle reply to a different measurement can pass. The longer format rejects truncated replies and exposes magnetic field faults. A temperature code still needs a wiring and range check.
- Two long reads already need 66.4 µs at an **assumed** 3.2 µs turnaround each. Only the angle turnaround is specified. For two short reads the raw time is 36.4 µs. With two OA1s, firmware revision 1 or later, separate addresses and the documented 20.6 µs ignore window, two slots of 25 µs are a candidate. Long messages have a 44.7 µs ignore window on a shared line. Verify exact firmware, clock error, actual conversion age and command timing before scheduling. Neither message has a sample timestamp.
- The [OA1 listing](https://shop.odriverobotics.com/collections/all/products/odrive-rs485-magnetic-encoder) showed $39 with magnet and mixed stock signals. The specifications assume 0 to 40 °C unless stated. No new hardware availability or thermal claim follows from the model.

## The last letters of an ordering code change the timing

[Same Sky's AMT21, pages 1–4](https://www.sameskydevices.com/product/resource/amt21-v.pdf) gives a typical 0.2° accuracy. At 14 bits the update interval is typically 100 µs and maximum speed 4,000 rpm. At 12 bits they are 25 µs and 8,000 rpm. A 20 kHz request stream can therefore reread the same 14-bit sample. At 3,000 rpm, 100 µs corresponds to 1.8° mechanically or 7.2° electrically in the four-pole-pair N34 example. Neither the 18 µs minimum wire time nor a 14-bit count gives a worst-case observation age.

The supplied [N34](MOTORS.md) specifies the **-OD** version. ODrive describes [custom firmware with 12,000 rpm maximum](https://wwshop.odriverobotics.com/products/cui-amt212b-v-od). It [streams continuously and must be alone](https://docs.odriverobotics.com/v/latest/manual/hardware-config.html#rs-485-encoders). Do not send polled AMT21 traffic to this channel or use the generic update rate to promise N34 performance. Its streaming behavior is outside the decoder test.

## A serial clock ceiling leaves no allowance for the receiver

[AS5047P figures 8–16](https://www.infineon.com/assets/row/public/documents/30/49/infineon-as5047p-datasheet-en.pdf#page=9) describe a 14-bit angle, a 10 MHz maximum clock, and a reply one transaction later. In mode 1 a 10 MHz half period is 50 ns. Compared with a 51 ns data-valid limit this leaves **−1 ns** in a conventional half-cycle sampling model before host setup, cable or clock uncertainty. At 5.25 MHz there is 44.2 ns. This motivates a slower clock, a short connection or explicit sampling-phase control. Check the exact edition, clock shape and both endpoints.

Record the previous request's select release as the register capture. The core angle can lag by 90–110 µs. The 1.5–1.9 µs compensated propagation entry names the incremental and commutation outputs. A serial host must identify the actual register and verify its age. At 144 rad/s a 100 µs error on M83 gives 16.5° electrical. Magnetic nonlinearity can add ±0.8° mechanically at optimum placement and 25 °C, and ±1.2° in the stated displacement and temperature example. A 0.068° root mean square noise entry corresponds to 1.36° electrical on 20 pole pairs. [MA732 page 5](https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MA732GQ-Z/) gives an 8–10 µs latency at constant speed and typical 0.7° nonlinearity at 25 °C. Neither quiet accuracy nor constant-speed delay establishes moving performance under acceleration.

## Keep the receiver active through turnaround

- For a two-wire differential bus the [TI SN65HVD75, §7.8](https://www.ti.com/lit/ds/symlink/sn65hvd75.pdf#page=8) has a 50 ns maximum driver disable. Receiver enable with the driver disabled can take 8 µs under its specified wake-up test. The encoder can respond in 3 µs. Keep receive active, handle local echo explicitly and verify transmission complete including the stop bit. Test contention, register behavior, direction delay, cable reflections and corrupt frames.
- For three differential channels carrying A and B pulses plus an index, [TI AM26LV32E §§6.6, 8.3](https://www.ti.com/lit/ds/symlink/am26lv32e.pdf#page=6) offers four 3.3 V outputs and 8–26 ns propagation at the listed load. An open circuit can present high. Two legal high inputs can hide disconnection. Test pulse spacing, line continuity and an independent absolute or speed witness where losing position is consequential. Preserve [C's pulse reversal](../rev-c/ROTORS.md) and [sensor replacement](../rev-c/COMMISSION.md) failures.

[Source index](../../reve/reference/position.tsv) · [Local and web evidence](../../reve/evidence/position-sources.json) · [Timing](../../reve/evidence/wire-times.csv) · [Format ambiguities](../../reve/evidence/wire-formats.csv) · [C state tests](../../reve/tests/wire_unit.c) · [Reproduce](../../reve/README.md).
