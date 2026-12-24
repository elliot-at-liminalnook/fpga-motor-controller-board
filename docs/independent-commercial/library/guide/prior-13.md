# Prior art for queue job 13: how long does the real brake take?

**Partly known. Shrink the test, but do not drop it.** The maker prints a mean of 20 ms to 90 % torque for our brake. By hand, our 68 V clamp makes that about 25 ms, and 34 ms with the maker's typical +20 %. That 34 ms is not a guaranteed limit. Three other brakes of 3 to 4 N·m, one of them from mayr himself, are listed at 48 to 60 ms. We found no published measurement of this brake with a clamp like ours. So check every brake bought, cold, and skip the hours of warm runs.

*2026-12-23, corrected the same day by a challenger. Reading and hand sums. Nothing was built, simulated or measured for this page.*

## The question, copied from the queue

> How long does the real brake take? Brake alone with our clamp circuit. Ten closings cool, ten warm. By hand: click at 19 to 27 ms, full grip at 24 to 32 ms. Changes our mind: over 45 ms: the reset timer and the brake choice change. First: second safety review of the procedure.

It is hardware test 13 in [the queue](../QUEUE.md). The full method is in [brake-time](../procedures/brake-time.md), which is **not yet approved for use**.

**One mismatch.** The queue says "our clamp circuit". The procedure uses mayr's own switching module, which limits to about 70 V. That is a fair stand-in for our 68 V clamp. It does not test our board or its delays.

**Words.** *t11:* time from switch-off to 10 % torque. *t1:* time to 90 % torque. *Click:* the sound of the brake's plate landing. *Clamp:* the part that limits the coil's voltage kick at switch-off; a higher limit empties the coil sooner. *Holding voltage:* 8 V, enough to keep an open brake open. *Opening pulse:* 24 V for a short time to open the brake.

## What is known

| Part of the question | Known? | Answer |
|---|---|---|
| Typical time, maker's switch-off | Yes | t11 15 ms, t1 20 ms, mean, typically ±20 % |
| Time with our 68 V clamp | By sum only | about 25 ms mean, 34 ms with +20 % |
| Does warmth make closing slower? | Direction only, on another brake | Warm closes sooner |
| Scatter of one brake, repeated | Yes, on another brake | ±1 ms |
| Spread from brake to brake | Only "typically ±20 %" | No guaranteed limit |
| Closing time of a worn mayr brake | No | The maker says wear matters, but gives no closing figure |
| Delay between click and torque in our brake | Only from the maker's table | 5 ms between 10 % and 90 % |

## Findings

**1. The maker's own time is a mean, not a limit.**
- Value: size 80, 4 N·m, switched on the DC side: t11 15 ms, t1 20 ms. Switched on the AC side: 60 and 90 ms.
- Conditions: nominal air gap and torque, 1 m/s sliding speed, voltage peak kept below 1200 V. Other voltage limiters make both times longer. The page says "warm brake" in the text and "cold brake" at the table.
- Source: [mayr B.8981.EN, 23/11/2023](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf), p. 18. Reopened as text.
- Type: maker's specification. Confidence: high for the text, medium for any single brake.
- Affects: `independent/commercial/joint/outside/brake.py`.

**2. A clamp like ours is normal practice, and faster than a diode.**
- Value: mayr's spark quenching unit limits to 70 V and shortens closing by a factor of 2 to 4 against a diode. His ROBA-switch limits to about 70 V. His brake monitor limits to about 60 V in its fast mode.
- By hand, from the 90 ms in the table: 22.5 to 45 ms. From his text (finding 3), a diode takes 120 to 200 ms, which gives 30 to 100 ms. So 45 ms is **our stress case, not an outer edge**.
- Source: [mayr DC modules](https://hvhindustrial.com/pdfs/Mayr-DC-voltage-modules.pdf), PDF p. 11; [ROBA-switch 24 V, B.0181002.EN](https://hvhindustrial.com/pdfs/Mayr-ROBA-switch-24.pdf), p. 4; [mayr B.0286002.EN](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-brake-checker/b.0286002.en.pdf), p. 8. Reopened as text.
- Type: maker's specification, then our estimate. Confidence: high for the voltages, low for the times.
- Affects: `topics/STOPBOARD.md`.

**3. The maker contradicts himself about the diode, and his table is the better guide.**
- Value: his text says a diode makes closing 6 to 10 times longer (B.8981.EN p. 21). His table for our brake shows 90 / 20 = 4.5 times.
- Across all servostop sizes the table gives 65 / 15 = 4.3, 80 / 20 = 4.0, 90 / 20 = 4.5 and 150 / 30 = 5.0.
- His larger Classic series gives 340 / 55 = 6.2 to 570 / 80 = 7.1. The same sentence stands in that series' manual. So it looks like shared text that fits the Classic, not our brake. That is our inference.
- KEB's size 02 gives 90 to 100 ms against 20 ms, a factor of 4.5 to 5. So a factor near 4.5 is not odd.
- If the text were right for our brake after all, the bound below becomes 49 ms, not 34 ms.
- Source: B.8981.EN pp. 18 and 21; mayr B.8980.EN, 23/11/2023, p. 18, local copy; KEB manual, p. 33.
- Type: maker's specification, then our reading. Confidence: medium.
- Affects: the slow end in `brake.py`.

**4. Heat shortened the closing time of one large brake.**
- Value: closing fell from about 0.56 s to 0.45 s over 600 cycles, while the coil warmed from about 20 °C to nearly 90 °C. The first author of this page read these off printed graphs. **The challenger could open only the preview, so the numbers are not checked twice.**
- Why: a warm coil has more resistance, so less current has to fade.
- Limits: a much larger and slower 24 V spring brake. Only the direction carries over to ours.
- Source: Blumenthal, Zimmer and Stieren, *Konstruktion* 2022, no. 11-12, pp. 84 to 86, figures 11 to 13, [DOI](https://doi.org/10.37544/0720-5953-2022-11-12-78).
- Type: measured, by others. Confidence: medium. The simple physics agrees.
- Affects: the warm half of the test.

**5. One small brake repeats within about 1 ms, but its model was 6 ms too fast.**
- Value: the plate let go after 15 ± 1 ms. The authors' model said 9 ms.
- Conditions: 0.92 N·m spring brake, 13.5 V, 20 °C, 27 V clamp, three samples, ten runs each. Torque after contact is not included.
- For us: only our 5.4 ms of *added* time comes from such a model. The other 20 ms is the maker's figure. Scaled by 15 / 9, the added time is 9.1 ms: **29 ms mean, 35 ms with +20 %**.
- Source: [Baek et al., *Machines* 2026, 14(12), 1392](https://www.mdpi.com/2075-1702/14/12/1392), sections 4.5, 5.2 and 5.3. Read twice through a web reader, not word by word.
- Type: measured, by others. Confidence: high for their brake, low for ours.
- Affects: the number of repeats, and `brake.py`.

**6. Brakes of similar torque differ by a factor of two to three.**

| Brake | Torque | Printed time | What the time ends at |
|---|---:|---:|---|
| mayr servostop 80 (ours) | 4 N·m | 20 ms, mean | 90 % torque |
| KEB COMBISTOP 38 size 02 | 5 or 7.5 N·m | 20 ms | rated torque |
| Kendrion High Torque 05 | 5 N·m | 25 ms, maximum | plate closed, not torque |
| Kendrion INTORQ BFK458 size 06 | 4 N·m | 28 ms | full rise of torque |
| **Kendrion INTORQ BFK457 size 06** | **4 N·m** | **48 ms** | full rise of torque |
| **mayr Classic size 60** | 3.1 N·m | **55 ms**, mean | 90 % torque |
| **Miki Pulley BXR-LE 050** | 3.2 N·m | **60 ms** | plate released by the magnet |

- Three brakes near our torque are printed slower than our 45 ms stress case. The first two are printed for DC-side switching, so a diode is not the cause. The Miki Pulley page does not state its circuit.
- The BFK457 and BFK458 come from the same maker with the same torque. Their times differ by 20 ms. Both rows are for 205 V coils held at 70 % current, so a 24 V coil may differ.
- The Miki Pulley brake is driven most like ours: 24 V to open, then 7 V to hold. Its next size down is listed at 20 ms. The page explains neither the jump nor the clamp voltage.
- Meaning: torque and a low holding voltage do not promise a fast brake. If ours is ever replaced, check the time again.
- Sources: [BFK458](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK458.pdf), BA 14.0168, table 10, p. 29. [BFK457](https://kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes_INTORQ/operating-instructions-spring-applied-brake-BFK457-2022.06.pdf), BA 14.0164, table 5. mayr B.8980.EN, p. 18, local copy. KEB COMBISTOP type 38 manual 20243560, 2025, section 5.4.2, p. 33, local copy. [High Torque](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating_instructions-high_torque_line-BA_86_611..P00.pdf), pp. 45, 46 and 48. [Miki Pulley BXR-LE](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxr-le), table.
- Type: maker's specification. Confidence: high, except Miki Pulley: medium, because it was read through a web reader.
- Affects: any change of brake in `independent/commercial/joint/outside/PARTS.md`.

**7. Wear slows closing on at least one brake type.**
- Value: Kendrion says a larger air gap makes closing longer on his permanent-magnet brakes. His 25 ms maximum already includes the permitted gap, and coils from −15 to 120 °C. mayr says only that the gap has an influence, and that *opening* takes twice as long when worn.
- Source: High Torque instructions p. 48; mayr B.8981.EN p. 18. Both reopened.
- Type: maker's specification. Confidence: high for the text. Unknown for closing on our brake.
- Affects: `brake.py`, where wear slows only the opening. A test of new brakes will not show this.

## Hand sum for our brake, redone

The maker's two rows give the coil's behaviour, because mayr publishes no inductance.

1. Coil: 8² / 6.7 W = 9.55 Ω. Holding current: 8 V / 9.55 Ω = 0.84 A.
2. Time constant, if grip starts at half that current: (60 − 15) ms / ln(8.8 / 4.8) = 45 / 0.606 = 74 ms.
3. Voltage left across the coil at 90 % torque: 8.8 × e^(−70 / 74.2) − 0.8 = 2.63 V, or 0.28 A.
4. Extra time with a 68 V clamp: 74.2 × ln(76 / 70.63) = 74.2 × 0.0733 = **5.4 ms**.
5. Mean: 20 + 5.4 = **25.4 ms**. With ±20 %: **20 to 30 ms**.
6. Bound without guessing the inductance. The clamp must remove the same magnetism as the diode. At every current it does so at least 76 / 8.8 = 8.6 times faster. So the extra time is at most (90 − 20) / 8.6 = 8.1 ms, and (20 + 8.1) × 1.2 = **34 ms**.
7. The same bound for the click: (15 + 45 / 8.6) × 1.2 = **24 ms**.

The bound assumes that AC-side switching acts like a diode, and it ignores eddy currents (currents in the iron that keep the magnetism alive for a moment). It is a bound on the sum, not on a real brake.

| Case | Time | Hand drop from rest, 0.4 m arm |
|---|---:|---:|
| Mean | 25 ms | 10 mm |
| Slow end | 34 ms | 18 mm |
| Our stress case | 45 ms | 32 mm |
| As slow as the Miki Pulley brake | 60 ms | 57 mm |

Drop = 0.4 m × 39.4 × t², from the [second brake review](../brakes/SECOND-2.md). It assumes 60 N·m of brake torque at the joint and no gear friction. Example: 0.4 × 39.4 × 0.045² = 0.032 m. A joint that is already moving down drops further.

**A stop during the opening pulse is slower.** More current must fade.

| Coil state at the stop | Extra | Mean | With +20 % |
|---|---:|---:|---:|
| End of our board's 140 ms pulse: 85 % of full current | 74.2 × ln(88.4 / 70.63) = 16.6 ms | 37 ms | 44 ms |
| Full 24 V current, after a longer pulse | 74.2 × ln(92 / 70.63) = 19.6 ms | 40 ms | 48 ms |

This is not a new discovery. [STOPBOARD](../../topics/STOPBOARD.md) already simulates 33 to 64 ms for it, and allows no motion for 0.6 s after opening. That wait does not help if a loaded joint must stop in that window: the reset timer can still fire before the grip.

## What an experiment would still add

- **Whether this brake is anywhere near 25 ms.** The sum rests on a table made with another circuit.
- **The difference between brakes.** One brake cannot show it.
- It would **not** show grip. A click says that the plate moved. Torque needs the separate [torque test](../procedures/brake-torque.md).
- It would **not** prove reliability. Ten good closings still allow up to 26 % late ones (95 % confidence: 1 − 0.05^(1/10)). Five allow up to 45 %.

## Recommendation: shrink

| Part of the plan | Verdict | Reason |
|---|---|---|
| Ten fast closings, cool | **Keep ten** | At one a minute, cutting to five saves only 5 minutes and weakens the check for a rare late closing |
| Ten warm closings | Drop | Saves two to three hours. By hand warm is 1 to 2 ms faster |
| Slow circuit, cool and warm | Drop. Keep three cool ones in reserve | Makers agree on the direction. If a fast click comes after 24 ms, a slow click tells whether the coil or the plate is slow |
| Stop during the opening pulse | **Not yet** | See below |
| Number of brakes | **Every brake bought, on arrival** | The unknown is between brakes, not between clicks |

**Why the opening-pulse stop must wait.**
- The current procedure forbids a switch-off within 2 s of opening. The coil then holds about ½ × 0.71 H × (2.51 A)² = 2.2 J, nine times more than at 8 V.
- The maker does not say where his module puts that energy.
- On our own board STOPBOARD estimates up to 3.5 J into the clamp, and calls that unproven. The clamp maker's power curve ends at 10 ms, and this pulse lasts longer ([Vishay SMCJ](https://www.vishay.com/docs/88394/smcj.pdf), figure 1, local copy read).
- So ask mayr first, and give this step its own safety review.

**Drop the test entirely only if** the maker states in writing a maximum t1 for size 80 with a 60 to 70 V clamp from 8 V. Ask that before buying. Even then, one click per brake on arrival is cheap insurance.

### Experiment card

- **Question:** does each brake click in time from 8 V with a 70 V limit?
- **Why it matters:** every fall distance uses this time.
- **Method:** the click procedure after its second safety review, brake alone on a table, nothing that turns. Ten closings from 8 V at room temperature. Repeat for every brake.
- **Expected by hand:** click at 19 ms, range 15 to 23.
- **Would change our minds:** a click after 24 ms contradicts the maker's table with its +20 %. After 28 ms the grip, 5 to 8 ms later, can pass our 34 ms slow end.
- **Load:** hardware. **Priority:** high once a brake is bought. It is no reason to buy one early.

## The decision it can change

- **The 45 ms reset timer.** It is meant to run out after the brake grips. Its own spread is 34 to 56 ms (STOPBOARD, our simulation). So its fast end already touches the 34 ms slow end of the brake, with no margin. Keep its resistor easy to change.
- **The brake choice,** if clicks from 8 V come after 28 ms.
- **The simulated range.** Until a brake is measured, use 25 ms as the middle, 34 ms as slow and 45 ms as the stress case. The present 24 to 32 ms stays plausible.

## What this page does not show

- **"Nobody has published it" rests on a thin search.** Eight web searches by the first author and four by the challenger, in English and German, found no measurement of this brake or of a 2 to 10 N·m brake with torque. An earlier search in [brake times](../brakes/times.md) found none either.
- **Much of the evidence is the maker's own.** Findings 1 to 3 and the hand sum all lean on mayr. They are not independent checks.
- **Half the holding current as the point of grip is a guess.** Steps 6 and 7 avoid it.
- **±20 % is "typical".** The maker does not say what share of brakes falls inside it.
- **The *Konstruktion* article carries a notice restricting reuse.** Only a few facts are cited here. Check that before publishing this page.

## Changed after challenge

- **Verdict held:** shrink, do not drop. The hand sum was redone and is right: 25 ms mean, 34 ms bound. The reason behind the bound is now written out.
- **Strongest evidence against us, added:** a 4 N·m BFK457 at 48 ms and a 3.1 N·m mayr Classic at 55 ms. The old page named only one slow brake.
- **Reversed: ten closings stay ten.** Five would save 5 minutes and nearly double the share of late closings that could go unseen.
- **Reversed: the stop during the 24 V pulse is no longer added.** The procedure forbids it, the clamp is unproven for it, and the old page did not say so.
- **Corrected: that case is 37 ms mean after our 140 ms pulse,** 44 ms with +20 %. The old 40 and 48 ms need a longer pulse. The project had already simulated it.
- **Corrected: 45 ms is not an outer edge.** The maker's own text allows up to 100 ms.
- **Added:** why the maker's table deserves more trust than his "6 to 10 times" sentence.
- **Added:** the procedure tests mayr's module, not our clamp circuit.
- **Lowered:** confidence in the *Konstruktion* numbers, which could not be opened again.
