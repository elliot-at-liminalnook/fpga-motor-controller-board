# Noise on the health, stop and reset wires

> **Later checks changed some proposals on this page.** Where they differ, [SECOND](SECOND.md) and [REPORT](REPORT.md) win. The differential health pair fell, unless the measured cable coupling is strong.

Written 2026-12-23 by reading only. Nothing was built, run or measured by us. "Estimate" means hand arithmetic, shown here.

## Answer

**Nobody has published the number we need: volts coupled onto a short, unshielded logic wire beside the motor leads of a 24 to 48 V robot joint.** Our searches found industrial 565 V drives with shielded cable, and hobby reports without careful measurement.

**No single kind of signal is best for all three wires.**

| Wire | Fits best | Why |
|---|---|---|
| Reset | **Keep it open drain** with a bare switch at the far end | A 0.1 µF capacitor at the chip soaks up the noise. Our estimate stays above the trip level even with bad coupling |
| Health, on n1 and x1 | **Differential pair, using the RS-422 chip already on the board.** Keep our slow filter behind the receiver | It tolerates several volts of ground shift, and a cut or shorted pair stops the pulses |
| Health, on c1 | Single wire, twisted with its ground, at **half the pulse rate** | The c1 has no RS-422 chip. At full rate only about 0.10 V is left at a 3.3 V supply |
| Stop | Open drain can be a start, but its firmware check needs a better filter. On n1 and x1 the same RS-422 chip could receive it | Two readings in a row are not independent when the noise keeps step with the motor's switching |
| Stop button | **24 V current input** | The switch point is above 6.5 V, so logic-level noise does not reach it |

**The bigger risk is not motor noise making a wire go quiet. It is noise making a dead wire look alive, or a short contact gap closing the brake.** Both follow from our own circuit (findings 7 and 8).

## Terms

- **Edge:** the moment a motor lead jumps between 0 V and the supply. It happens thousands of times a second.
- **Coupling:** a changing voltage pushes charge into a neighbouring wire, as through a small capacitor. We give it in pF per metre.
- **Common mode:** noise that moves both wires of a pair together. **Differential:** what is left between them.
- **Open drain:** a transistor that can only pull a wire down. A resistor pulls it up.
- **Burst:** a train of short spikes, for example from a relay contact that opens a coil.

## What it would change in our design

1. **Add a firmware option that sends health through the RS-422 chip on n1 and x1.** The pin we chose already feeds that chip. Our patch refuses this today.
2. **On c1, change the health level every second control step.** By hand the longest quiet spell grows from 0.0587 to about 0.092 ms. The board's timer may act from 0.17 ms. (Corrected: 0.103 ms belongs to the x1.)
3. **Read the stop pin at two moments inside each control step.** Demand "high" at both, in two steps in a row.
4. **Decide what a short gap in the pulses does.** As simulated, the board closes the brake for good after 0.23 ms. The false-stop count assumed 3 ms.
5. **Drop "a receiver that checks the rate" as the main defence.** Motor noise has nearly the same rate as health.
6. **Measure the real cable's coupling before the stop board is drawn.** It needs no powered motor (card 1).

## Findings

### Measurements by others

**1. A shielded pair beside a 565 V motor cable picked up about 5 V common mode, but only tenths of a volt between its wires.**
- Value: 5 V common mode on a 100 m cable. Between the wires, about 0.3 V peak at 100 m and 0.14 V at 5 m (we read the graphs by eye). Edges took about 100 ns, 5.5 kV/µs. A better shielded 100 m cable gave 0.3 V and about 0.05 V.
- Hand: 5 ÷ 565 is 1 part in 113. 0.14 ÷ 565 is 1 part in 4,000.
- Source: [Analog Devices and Sick, IEEE 802.3dg, May 2024](https://ieee802.org/3/dg/public/May_2024/Brychta_3dg_02a_0524.pdf), slides 5, 13, 19, 20 and 25.
- Type: measured. Confidence: high for their cable, low for ours, which has no shield.
- Affects: topics/STOPBOARD.md.

**2. On a 3 m shielded cable with 50 ns edges, about 0.06 V appeared between the wires, and it rang for microseconds.**
- Conditions: motor held still, which the authors call the worst case. Graph read by eye.
- Source: [Analog Devices and Rockwell, May 2024](https://www.ieee802.org/3/dg/public/May_2024/Brychta_3dg_01_0524.pdf), slides 7 and 9.
- Type: measured. Confidence: high for their set-up. The supply voltage was not found in the text we read.
- Affects: topics/STOPBOARD.md. **A joint that holds a load still is also our normal case.**

**3. RS-485 kept working beside a 90 m motor cable.**
- Value: under 10 V peak to peak common mode, 200 ns edges, 8 kHz switching, 9.375 Mbit/s. The signal between the wires stayed "much higher than 500mV".
- Source: [Rockwell, September 2022](https://www.ieee802.org/3/dg/public/May_2022/xu_3dg_01_09132022.pdf), slides 7 to 12. The authors tie this to a robust shield.
- Type: measured. Confidence: high.
- Affects: topics/FAULTWIRE.md.

**4. A drone-arm test shows that differential wiring alone is not a cure. Grounding the motor body was.**
- Value: the frame moved about ±2.5 V, and spikes showed on both CAN wires. They vanished once each motor body was tied to power ground. Tying the frame at one far point left the spikes.
- Conditions: 1 m carbon tubes. Supply voltage and error counts not given. Shielded pair was advised, not tested.
- Source: [Vertiq tutorial](https://iqmotion.readthedocs.io/en/latest/tutorials/motor_noise_debugging.html), figures 4 to 9 (page summary read, not the plots). A fuse in the bond is advice only (figures 10 to 15).
- Type: measured by a vendor. Confidence: medium.
- Affects: topics/STOPBOARD.md. Bonding the motor body belongs in the wiring rules. The [grounds page](grounds.md) covers ground paths.

**5. Weakly pulled-up logic wires do fail on low-voltage drives, and small capacitors often fix them.**
- Value: ODrive v3 hall inputs have 3.3 kΩ pull-ups. Users report false hall states cured by 22 or 47 nF to ground. One needed 1 kΩ on an index input, with 22 nF already fitted. In two other threads 100 nF or a ferrite ring did not cure the fault.
- Hand: 3.3 kΩ × 22 nF = 73 µs.
- Sources: ODrive forum threads [1047](https://discourse.odriverobotics.com/t/encoder-error-error-illegal-hall-state/1047), [7747](https://discourse.odriverobotics.com/t/index-pin-affected-by-switching-noise-in-firmware-0-5-2/7747), [11732](https://discourse.odriverobotics.com/t/hall-sensor-noise/11732), [7134](https://discourse.odriverobotics.com/t/really-weird-problem-spi-error-rate-has-become-self-aware/7134).
- Type: user reports. Confidence: medium that it happens, low on any number. Thread 1047 suspected the motor frame as the path, not the cable.
- Affects: topics/FAULTWIRE.md. When our stop wire is open, only 25 to 55 kΩ holds it up, far weaker than 3.3 kΩ.

**6. Two published voltages are often repeated. Neither fits our case.**
- 20 V spikes in separate circuits near a noisy motor ([Pololu](https://www.pololu.com/docs/0j15/9)). Those are brushed motors, whose brushes spark.
- 2 V peak to peak on encoder lines of an ODrive ([thread 5606](https://discourse.odriverobotics.com/t/encoder-power-noise-feedback/5606)). It came for 50 ms every 5 s and also showed on the battery input, so it was not plain edge coupling.
- Type: vendor claim and user report. Confidence: low.
- Affects: topics/STOPBOARD.md.

### What our own design does with noise

**7. Our coupling guess of 50 pF per metre sits near the low end of a published range, and the limit may be inside that range.**
- Value: Texas Instruments gives 10 to 50 pF per foot between neighbouring wires in ordinary cable. That is 33 to 164 pF per metre. Three feet of ribbon cable had over 50 pF, enough to break an open-drain bus. Two ground wires in between cut it to about 10 pF.
- Our limit with three leads is 183 pF per metre at 37.8 V. Noise grows with voltage. At 45.8 V, a pack 8 V above full, it is about 183 × 37.8 ÷ 45.8 = **151 pF per metre**.
- Source: [TI cable article](https://e2e.ti.com/blogs_/archives/b/precisionhub/posts/how-to-minimize-crosstalk-in-cable-designs); `studies/stopspec/circuits.json`.
- Type: vendor figures, our simulation and an estimate. Confidence: medium. All three leads would have to run beside the wire and switch together.
- Why it matters: a **broken** health wire could then look healthy. A frozen moteus can go on switching its motor leads, so the noise is there when the wire is needed.
- Affects: topics/STOPBOARD.md.

**8. A standard burst adds pulses to the health wire. It does not make it silent.**
- Value: 50 ns spikes at 5 kHz for 15 ms, repeated every 300 ms.
- Hand: the spikes come every 0.2 ms. The board's health timer waits 0.23 ms and restarts on every edge. So spikes that get through the filter can hide a dead drive for up to 15 ms.
- So noise of this kind does not produce the 1 to 3 ms gaps in [GUARDPACK](../../topics/GUARDPACK.md). A loose contact or a ground shift would. See the [wear page](wear.md).
- Source: [Microchip note on the burst test](https://onlinedocs.microchip.com/oxy/GUID-52972CAB-8C1D-44E1-99A1-4899C2769960-en-US-2/GUID-263B0011-8BC2-4B8F-97D0-A846EDAD4DAC.html); TI SN74LVC1G123 p. 1. We did not read the IEC standard itself.
- Type: maker's specification and estimate. Confidence: medium.
- Affects: topics/GUARDPACK.md, topics/STOPBOARD.md.

**9. Health and motor noise have almost the same rate.**
- Value: an x1 switches its leads 15,000 times a second and runs its control step at the same rate. Health changes once per step.
- Hand: one health edge every 66.7 µs. Each motor lead gives two edges in the same time. A rate check has only a factor of about two to work with.
- Source: `fw/bldc_servo_structs.h:505-511`; `studies/faultwire/patches/0002-health-wire.patch`.
- Type: code reading. Confidence: high.
- Affects: topics/FAULTWIRE.md.

**10. The single health wire has little room for ground shift.**
- Value: a c1 pulse arrives at 2.18 V. The receiver needs 1.92 V at a 3.0 V supply, or about 2.08 V at 3.3 V ([watching](../stopboards/watching.md), item 29). At the x1's rate the pulse is 2.54 V.
- Hand, at 3.3 V and for a drive that gives only 3.0 V: 0.10 V left on c1 and 0.46 V on x1. At 5 % high supply (2.17 V) it is 0.01 and 0.37 V. With a 10 % larger capacitor as well, the c1 has nothing left.
- The grounds page estimates up to 0.50 V of shift with contacts and heat. While braking, a later check gives the x1 0.16 to 0.26 V of room ([SECOND](SECOND.md)).
- Type: our simulation and estimate. Confidence: medium.
- Affects: topics/STOPBOARD.md, which gives a ground limit only for the reset lead.

**11. The n1 and x1 already carry a differential driver on our health pin.**
- Value: pin E (PB3) feeds the driver input of an SN65HVD35. Pin D (PA15), our stop pin, is on its receiver output. Driver and receiver have separate enable lines. Both boards have a resistor across the driver pair. On the x1 it is 120 Ω.
- The chip accepts −7 to +12 V on its bus pins. Its receiver reads "high" for an open, shorted or idle pair, and rides out 140 mV peak to peak in that state.
- So a cut or shorted pair gives a steady level, which our health timer sees as no pulses. If the chip also received the stop order, "high" would mean stop. That catches a short, which today reads as "run".
- **The catch:** the maker's firmware raises the driver enable only when a serial encoder is set up (`fw/aux_port.h:1302-1316`). It needs a patch, and it uses up the RS-422 encoder port.
- **Another catch:** the bus pins survive −9 to +14 V steady. A touch of the 37.8 V battery wire is outside that.
- Source: `hw/x1/r1/rs422.kicad_sch`; `hw/n1/r1.3/moteus_n1.sch`; `fw/moteus_controller.cc:405-420`; [TI SLLS665M](https://www.ti.com/lit/ds/symlink/sn65hvd35.pdf) p. 7, 8, 22 and 24.
- Type: code reading and maker's specification. Confidence: high for the parts, medium for the whole path, which nobody has run.
- Affects: topics/FAULTWIRE.md, topics/STOPBOARD.md.

**12. A differential receiver still needs our slow filter behind it.**
- Hand, unshielded 2 m pair, 100 pF to each wire, 10 % mismatch, three leads: 3 × 10 pF × 37.8 V = 1.1 nC. In 42 ns that is 27 mA. Into 60 Ω it is 1.6 V, far over the receiver's 0.2 V.
- The same 42 ns glitch after 10 kΩ and 2.2 nF is 3.3 V × 42 ns ÷ 22 µs = 6 mV.
- Type: estimate. The mismatch is a guess. Confidence: low on the 1.6 V, high on the need for the filter.
- Affects: topics/STOPBOARD.md.

**13. The stop wire's "two readings in a row" is weaker than it looks.**
- Value: the patch reads the pin once per control step, at a nearly fixed moment in the switching cycle. While the motor holds still, its edges also stay at a fixed place in that cycle. If one reading lands on a spike, the next probably does too. The result is fault 66: torque off with the load up.
- When it could happen: the reading comes soon after the middle of the cycle. Edges come near that moment only when the drive asks for a high voltage.
- Size of the spike, by hand: 3 × 100 pF × 0.9 V/ns = 0.27 A. Over half of a 1.4 µH wire in 42 ns, that is about 4.5 V. The pin may read high from 2.31 V. Order of magnitude only.
- Source: `0003-stop-input.patch`; `fw/bldc_servo.cc`, `ISR_DoTimer` and `ISR_DoTimerLowerPriority`; ST DS12288 p. 128.
- Type: code reading and estimate. Confidence: medium on the timing, low on the size.
- Affects: topics/FAULTWIRE.md.

**14. The reset lead is the sturdiest of the three.**
- Value: ST ignores reset pulses up to 70 ns and guarantees to see them from 350 ns. The board adds 0.1 µF. A trip becomes possible at 99 nC ([RESETSTOP](../../topics/RESETSTOP.md)).
- Hand, worst coupling from finding 7: 3 leads × 2 m × 164 pF × 37.8 V = 37 nC. The pin dips 0.37 V, to 2.93 V. The trip level is 2.31 V.
- Source: ST DS12288 Rev 6, p. 133, Table 58.
- Type: maker's specification and estimate. Confidence: medium. Static sparks and ground shift are separate cases.
- Affects: topics/RESETSTOP.md. This supports the current design.

**15. The x1's edges are probably slower than our simulation assumed.**
- Hand: the transistor's switching charge is 36 nC (typical). The firmware asks for 300 mA on the high side and 850 mA on the low side. That gives 120 and 42 ns, or 0.3 to 0.9 V/ns.
- We assumed 20 ns for the health wire and 50 ns for the reset lead.
- Source: onsemi FDMT80080DC, electrical table; `fw/drv8323.h:246-290`. No published measurement of a moteus edge was found.
- Type: estimate. Confidence: low to medium. Slower edges shrink the spikes, but hardly change the filtered noise, which depends on charge.
- Affects: topics/STOPBOARD.md, topics/RESETSTOP.md.

**16. A 24 V current input suits the stop button, not the wires to the drive.**
- Value: the ISO1211 draws about 2.2 mA. It switches off no lower than 6.5 V and on by 8.55 V, with no series resistor. With 1 kΩ in series those become 8.7 and 10.95 V, and with 10 nF added TI lists ±4 kV for the burst test.
- Cost: it needs 24 V at the sending end. A moteus pin gives 3.3 V, so health would need an extra board at the joint.
- Source: [TI SLLSEY7G](https://www.ti.com/lit/ds/symlink/iso1211.pdf) p. 10, 11 and Table 8-1.
- Type: maker's specification. Confidence: high.
- Affects: topics/STOPBOARD.md.

**17. Twisting and distance help, but we found no usable factor.**
- Value: with a SiC and GaN test drive, coupling fell with more twists and with distance, and levelled off near 30 cm. An unshielded motor cable gave the most common-mode noise.
- Source: [Choksi and others, APEC 2023](https://par.nsf.gov/servlets/purl/10565299), sections III and IV.
- Type: measured, partly modelled. Confidence: medium for the direction.
- Affects: topics/STOPBOARD.md. A robot joint cannot offer 30 cm.

## Contradictions with our pages

| File, line | It says | What we found |
|---|---|---|
| topics/GUARDPACK.md:289 | Noise bursts of 1 to 3 ms on the fault wire. The card pauses after 3 ms. 2.5 pauses per branch in 500 h | topics/STOPBOARD.md:280 closes the brake after 0.23 ms, and in `walk.py:90-95` nothing opens it again. With the same guess of one burst an hour that is 1 × 4 × 500 = **2,000 pauses**. The guess is not evidence, but the two pages describe different boards |
| topics/STOPBOARD.md:209, 218 | 50 pF per metre, limit 183, so there is room | TI's range reaches 164. At 45.8 V the limit is about 151 (finding 7) |
| topics/FAULTWIRE.md:152 | A receiver that checks the rate guards a broken wire | The rates differ by about two (finding 9). The pull-down and filter do the work |
| topics/FAULTWIRE.md:40 | The RS-422 chip is a conflict, so the patch refuses it | True for an encoder there. The same chip is also the cheapest route to a differential health wire (finding 11) |
| topics/FAULTWIRE.md:49 | One wrong reading does not stop the motor | True, but wrong readings can come in step with the switching (finding 13) |
| topics/STOPBOARD.md:220 | A c1 pulse has 2.18 V against 1.92 V needed | Already corrected in [watching](../stopboards/watching.md): 2.08 V at a 3.3 V supply |

## Against our own proposal

- **The filtered single wire may be good enough.** Our simulation passes it at the guessed coupling, and the evidence against it is a range, not a measurement of our cable.
- **The RS-422 route adds firmware on a safety path.** A wrong enable setting would leave the wire dead. That is the safe direction, and the start test would find it.
- **Health and stop would share one chip and one plug.** By the data sheet, a pulled plug stops the drive. A damaged chip that holds the stop pin low would hide until the next start test.
- **Industrial practice relies on shields as well as pairs** (findings 1 to 3). We have not shown that an unshielded pair is enough.

## Still unknown

- Volts on any signal wire beside a moteus or ODrive motor lead, measured with a stated cable.
- The edge time of a moteus x1, n1 or c1.
- The coupling of the cable we would buy, at rest and while it bends.
- How often real robots see bursts or gaps on such wires. We found no rate.
- Whether the brake reacts to a gap of 0.3 to 3 ms if the board switches the coil back on.

*How we searched:* about 20 web searches in English, for motor-to-signal coupling, hall and encoder noise, legged and hand robots, moteus and ODrive, burst tests, and twisted pairs. A missing result is not proof.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

**1. How strongly do the real wires couple?**
- *Why:* it decides between a single wire and a pair.
- *Method:* lay the chosen health wire beside the three motor leads as in the joint. Everything unpowered and disconnected. Measure pF from the tied motor leads to the wire with an LCR meter, straight, bent and twisted with ground.
- *By hand:* 33 to 164 pF per metre for each lead.
- *Would change our minds:* under 50, keep the single wire. Over 100 for each lead, use the pair or a shield.
- *Load:* hardware, no motor power. *Priority:* **high**.

**2. What arrives at the board?**
- *Why:* there is no published value.
- *Method:* one motor with a bare, guarded shaft and a low current limit, nobody within reach. Record the health wire before and after the filter, whole and cut at the drive end. Repeat with the motor held still and at high voltage demand. Record the lead's edge time too.
- *By hand:* cut wire, 18 to 28 V before the filter with 20 ns edges, and 0.15 to 0.44 V after it. Edges of 42 to 120 ns.
- *Would change our minds:* over 1 V after the filter.
- *Load:* hardware. *Priority:* **high**.

**3. Does the stop pin ever read a false high?**
- *Why:* two false readings drop a load.
- *Method:* firmware that only counts highs while the wire is held low, sorted by voltage demand. It must not stop anything.
- *By hand:* none at low demand. Clusters, not single counts, if edges reach the reading moment.
- *Would change our minds:* zero in 10⁹ readings, about 19 hours at 15,000 a second, leaves the patch as it is.
- *Load:* hardware, small patch. *Priority:* high.

**4. Can the RS-422 chip carry health?**
- *Method:* patch the driver enable, run it in the emulator, then on a board with no motor. Cut and short the pair.
- *By hand:* 7.5 kHz square wave, over 1.5 V between the wires into 54 Ω. No edges at the receiver when cut or shorted.
- *Would change our minds:* the enable line cannot be set without a serial encoder, or edges appear on a shorted pair.
- *Load:* light, then hardware. *Priority:* medium.

**5. Do GUARDPACK's false pauses survive the real board's timing?**
- *Method:* repeat its count with a 0.23 ms limit and a brake that stays closed. Then let pulses that return within 3 ms open it again.
- *By hand:* about 2,000 and 2.5 pauses per branch in 500 hours, with its guessed burst rate.
- *Would change our minds:* the second rule makes a real freeze travel over 5 mm further.
- *Load:* heavy. *Priority:* **high**. It is a disagreement between two of our own designs.

**6. Does half the pulse rate rescue the c1?**
- *Method:* rerun `studies/stopspec/circuits.py` with 66.7 µs between edges, at 3.0, 3.3 and 3.47 V.
- *By hand:* 2.54 V against 2.08 to 2.17 V. Longest quiet spell about 0.092 ms against 0.17 ms.
- *Would change our minds:* a quiet spell over 0.17 ms in the emulator.
- *Load:* light. *Priority:* medium.

## Sources

Opened:

- IEEE 802.3dg slides: Xu 2022 (all text), Brychta 02a 2024 (all text, slides 13, 19 and 20 as pictures), Brychta 01 2024 (first half of the text, slides 9 to 11 as pictures).
- Choksi and others, APEC 2023: text up to the start of the conclusion.
- TI SN65HVD35 (SLLS665M): limits, receiver tables, fail-safe section. TI ISO1211 (SLLSEY7G): input limits, burst table. TI AM26LV32E: a receiver with open-wire protection only, not used here.
- ST STM32G474 data sheet (DS12288 Rev 6): p. 125, 128 and 133. onsemi FDMT80080DC: electrical table.
- moteus firmware and board files, and our two wire patches, `circuits.py`, `electrical.py` and `walk.py`.
- Read through an automatic page summary, so details may be lost: IQ Motion Control, TI cable article, Microchip burst note, Pololu, six ODrive forum threads, US Digital.
- Hasni and others, [IJAPE 2026](https://ijape.iaescore.com/index.php/IJAPE/article/download/21872/13424): 48 V motor, hall wires, 1 kΩ and 100 nF plus optocoupler. It claims 14.7 dB better signal. **Not used:** it gives signal-to-noise as a percentage and no volts.
- [arXiv 2606.18928](https://arxiv.org/html/2606.18928), section 5.1, by summary: under 200 mV peak common mode on CAN in a 42-motor positioner. **Not used:** no set-up is given.
- TI SSZTC91 and SLAA851, NASA 20230012466 and the 2024 Azadeh paper: opened, no coupling figures for signal wires found.

Could not open:

- Paul and McKnight's 1978 reports on ribbon cable and twisted pairs (DTIC ADA053548 and ADA053559): refused. They are the best lead for measured crosstalk of unshielded wires.
- Kollmorgen's servo EMC guide, a reset-pin pulse study on core.ac.uk, and an Endless Sphere hall-noise thread: refused. A Pololu forum thread timed out. The ODrive noise page we tried does not exist.
