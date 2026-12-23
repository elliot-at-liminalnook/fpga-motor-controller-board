# Revision E's extra features fit inside a drive you can buy

**All six features fit together in moteus, an open drive, on its stock processor.** They are saturation and friction correction, a contact reflex, a fault recorder, encoder checking, dead-time correction and timed commands. Together they add at most 1,175 processor cycles (6.9 µs) to a control step. We removed none of the maker's code.

**This page shows that the features fit, not that they are safe. Do not load the patches linked here, or the combined build.** *Added on 2026-12-23.* A later [safety review](topics/PATCHREVIEW.md) found faults in the reflex, the lease and the timed commands that could hurt someone on a loaded joint. It names the repaired files, and says to leave the encoder check out until it is repaired too. Nothing is cleared for a loaded joint.

**Run them at 20 kHz or slower.** At moteus n1's default 20 kHz, all 500 test queries, one a millisecond, were answered on time. At 30 kHz the control step still fits, but 3–7% of replies are late. **That matters for the small c1, whose default is 30 kHz:** 34 of 500 were late.

**The separate [watchdog patch](topics/WATCHDOG.md) is not in this build.** A later [combined build](topics/IMAGE.md) holds both. In the emulator it works on n1, x1 and c1. *Corrected on 2026-12-22:* its first version stopped a healthy motor when all settings were listed, and that is repaired. We also said a c1 must run at 25 kHz. That holds only in one mode, field weakening with jerk limits, where 998 of 1,000 replies were late at 30 kHz. When holding, following torque or following a path, none was late at 1,000 messages a second. At 2,000 or more a second, use 25 kHz or less.

**The encoder check gets in the way of the contact reflex until one setting is raised.** With its first limits it mistakes a joint pushing on a hard stop for a frozen encoder and switches the drive off.

**Revision E's newest control code cannot keep its own schedule on this processor.** It needs 5,127–7,568 cycles after the last reading and has 2,833. Allowed a later update, its chosen settings would fit a 20 kHz step, but not together with its switch-edge correction as written. This says nothing yet about needing an FPGA, because no joint has been shown to need that code.

Nothing was measured on hardware. We ran the maker's real firmware, with our additions, in the maker's emulator: a program that imitates the drive's processor and a small motor. Moteus numbers here are *vendor code executed* with *our additions*, against a *simulated* motor. Hand calculations are in the [tests](../../independent/commercial/tests/test_firmware.py).

## What each feature costs

A control step has 5,666 cycles at 30 kHz and 8,500 at 20 kHz. The stock firmware's longest step is 3,946. "Fast memory" is the 32 KB the processor runs its most urgent code from.

| Feature | Added to longest step | Fast memory | Other working memory | Program storage | Lines added | Late replies at 30 kHz, of 500 |
|---|---:|---:|---:|---:|---:|---|
| Torque table and friction | 145 | 368 B | 184 B | 3.2 KB | 161 | 0 |
| Contact reflex and lease | 188 | 184 B | 72 B | 0.9 KB | 185 | 0 |
| Fault recorder | 348 | 192 B | 40 B + 6.4 KB | 1.3 KB | 241 | 0 |
| Encoder and current checks | 492 | 152 B | 160 B | 1.7 KB | 294 | 23 |
| Dead-time correction | 52 | 792 B | 24 B | 2.6 KB | 84 | 0 |
| Timed commands | 50 | 168 B | 272 B | 2.1 KB | 271 | 0 |
| **All six** | **1,175** | **1.9 KB** | **0.8 KB + 6.4 KB** | **9.3 KB** | **1,349** | **34** |

- The longest step with everything on is 5,100 cycles. That is 90% of the time at 30 kHz, 60% at 20 kHz and 45% at 15 kHz.
- Up to 105 of the reflex's cycles are the maker's own cost of reading one analog pin.
- The recorder's 348 cycles fall on one step in 15. The other steps pay about 44.
- Lines include comments and licence headers. 113 are shared between features.

**Can the drive still talk?** We asked 500 times, once a millisecond, at random moments within the control step. "Late" means no reply within 1 ms.

| Drive and rate, all six on | Late | Slowest reply | Late with a lease and clock in every query |
|---|---:|---:|---:|
| n1 at 20 kHz, its default | 0 of 500 | 0.30 ms | 0 of 500 |
| x1 at 15 kHz, its default | 0 of 500 | 0.13 ms | 0 of 500 |
| c1 at 30 kHz, its default | 34 of 500 | 1.55 ms | 90 of 500 |
| n1 at 30 kHz | 21 of 500 | 1.10 ms | not run |
| x1 at 30 kHz | 13 of 500 | 1.06 ms | not run |

The stock c1 had none late. An earlier test of 50 evenly spaced queries missed the encoder check's late replies, because it kept hitting the same few points of the step. In that weaker test, n1 at 20 kHz had about 2,000 cycles to spare and x1 at 15 kHz about 4,300.

**Do not use 60 kHz switching with everything on.** The drive skipped a third of its control steps and reported no fault.

**Fast memory is the tight resource.** All six leave 288 bytes of 32,768. Rarely used parts already run from slower memory to make room. The maker's 24,000-byte object store was also 24 bytes too small and had to grow. The recorder uses a 16 KB block the maker leaves empty.

## Did they work?

| Feature | Result in the emulator |
|---|---|
| Torque table | At 66.7 A peak-phase the stock linear setting made 17% too little torque. Our table was within 1%. So was the maker's own saturation model, **so you do not need our table** if that curve fits your motor |
| Friction correction | Slow-motion position error fell from 0.027 to 0.006 turns. With friction guessed 20% wrong it was still 0.009 or less |
| Contact reflex | 60 of 60 contacts cut the drive voltage 26–59 µs after the reading changed, or 18–66 µs at 20 kHz. Torque had halved by 92 µs and reversed by 192 µs. It ignored a host that kept asking for torque. A 20 ms permission, or lease, ran out at 20.03 ms |
| Reflex without a force sensor | **2.0 ms** from passing a speed limit to reversed torque, over ten times slower |
| Fault recorder | 150 samples before the fault and 50 after, at 2 kHz. Read over the bus in 9–10 ms. A second fault during reading was kept too. This 100 ms length copies Revision E. [Telemetry](topics/TELEMETRY.md) recommends the same 200 samples spread over 700 ms, at no extra memory |
| Encoder checks | See the next section |
| Dead-time correction | Torque ripple fell from 3.8 to 0.3 mN·m with the right settings. A wrong current band gave almost no gain |
| Timed commands | Two drives changed voltage within 44 µs of each other, with clocks 0.6% apart. Nothing was lost |

Each feature was tested alone, then again in the image holding all six with only that one switched on. We then ran the reflex test with **all six switched on**. The reflex tripped 60 of 60 times. The lease and speed tests passed only after raising one encoder-check limit, as the next section explains.

The reflex is only this fast with the maker's current-rise limit off. It is several times slower with the default limit, but we did not keep that measurement.

The force reading had no noise and one reading is enough to trip. By our estimate, the limit must sit at least 5.6 times the sensor's RMS noise above the real force to keep false trips under one an hour at 20 kHz.

## Which encoder faults are now caught

The check compares voltage and current with what the motor should produce at the speed the encoder claims. Faults switch the drive off in 7–86 ms.

| Fault | Caught? |
|---|---|
| All ones or all zeros, turning | Yes, 7 ms |
| Frozen, at 2 or 10 turns/s | Yes, 16 ms |
| Frozen, turning slowly | Yes, 86 ms |
| Frozen or stuck, standing still | **Only with a self-test**, 67 ms here |
| Frozen while holding a steady load | **No** |
| Slipped 180° electrical | Yes, 7 ms |
| Slipped 90° electrical | Yes at 5 turns/s, **no** at 2 |
| Slipped 30° electrical | Yes above about 8 turns/s, **no** at 2 |
| Current sensor stuck, or 5 A wrong | Yes, 8 ms |

There were no false alarms in seven healthy cases, including noise, a load step and a wrong resistance setting. An eighth, a hard stop, did fail:

**A joint pressed against a hard stop can look like a frozen encoder.** Current changes and nothing moves. With the 3 A limit, a healthy drive switched off at 0.1 N·m of motor torque (3.7 A), but not at 0.07 N·m.

- **Fix:** set the limit (`stuck_A`) above the current your joint uses in contact. At 20 A the false alarms stopped and all six features worked together.
- **Cost:** a real freeze is then found later. At 2 turns/s it took 66 ms instead of 16. At 0.2 turns/s it was missed.
- **Luck:** 0.2 counts of encoder noise also hid the false alarm. Do not rely on it.

**A motor standing still gives no clue that its encoder is frozen.** No extra processor changes that. Something has to move. Our self-test pushes 1 A one way and back for 8 ms and expects the encoder to follow. It moved the motor about 0.001 turns. We have not tested it on a loaded or stiff joint.

These limits were set and tested on the same simulated motor. Expect to retune them.

## Revision E's own control code

**The deadline comes first.** Revision E wants new switch timings one 60 kHz period, 2,833 cycles, after the last current reading. The newest code misses that even with its options off. It also refuses to run if told the update comes a full step later, so using it here means changing and re-testing it.

**If a later update were allowed**, a 20 kHz step has 8,500 cycles. We compiled the code unchanged. It ran 375 of 375 steps correctly, within 2 timer counts of the same code on a PC. Each pair is the normal build, then one with relaxed floating-point rules (`-ffast-math`).

| Settings | Control alone; 2,833 allowed | Plus adding up 225 readings | Share of a 20 kHz step |
|---|---:|---:|---:|
| First version (`b4a9646`), all options | 2,909 / 2,591 | 4,211 / 3,893 | 50% / 46% |
| Newest (`e77d0b5`), options off | 5,652 / 5,127 | 6,954 / 6,429 | 82% / 76% |
| Newest, the settings Revision E chose | 6,025 / 5,496 | 7,314 / 6,797 | 86% / 80% |
| Same, plus its switch-edge correction | | 10,745 / 9,805 | **126% / 115%** |
| Newest, every option on: a made-up worst case | 7,568 / 6,895 | 8,870 / 8,197 | 104% / 96% |

- **These leave out** the encoder read, communication, protection and interrupt entry. No complete Revision E program exists for this chip. Read "fits" as tight and unproven.
- **Our earlier "no" was wrong in its reason.** It blamed the processor for our slow adding-up loop. A running total does the same sums in 853 cycles instead of 2,845, exactly. Checking every reading for clipping brings it to about 1,300. The chip's converters could do that check instead (RM0440 Rev 9, p. 647).
- **The switch-edge correction** takes 3,008–3,431 cycles as written. We did not try to speed it up.
- **Code layout matters.** Unrelated changes to our test file moved the first version by 6%. It sits right at the deadline, so it could land on either side.
- We did not test relaxed floating-point rules against the code's checks for invalid numbers.

**This does not show a need for that averaging.** Whether it helps a real joint is a separate question.

## What will not fit, or needs different hardware

| Wanted | Why not |
|---|---|
| A cut-off that works when the processor fails | Our checks share the processor, clock and program with the code they watch. A bug can stop both. Use the [reset wire](VETO.md) or an outside switch |
| 75 readings per phase per step, on a moteus board | Its current sensing is the obstacle, not its processor. It can read current only while the low-side switches are on (`fw/bldc_servo.cc:519-520`) |
| The same on another board with this chip | Needs sensing in the motor wires. The converters can average 2 to 256 readings, in powers of two, without the processor (RM0440 Rev 9, pp. 651 and 690). One average loses the timing information Revision E uses, so it would need several blocks. **Worth trying; we have not** |
| Revision E's newest code on its planned schedule | Too slow, as above |
| Everything at 30 kHz with 1 kHz replies | Not in this form. Running the encoder check less often is the first thing to try |
| Control at 60 kHz | The stock step alone is longer than 2,833 cycles |
| Two drives acting within about 1 µs | Commands wait for the next step. That is a limit of our method; aligning the switching clocks was not tried |
| Knowing an encoder is frozen without moving | Not observable from the motor at rest |

## Licence and upkeep

- moteus is Apache-2.0. In our reading, which is not legal advice, you may change it, sell products with it and keep your changes private. If you pass it on, include the licence and mark changed files.
- Our additions are Apache-2.0. Revision E's code is MIT and was run separately, not merged.
- No VESC code is used, so the GPL does not apply.
- You must carry the patch forward to each new moteus release. We tested one version, `dfd74db`.

## What this does not show

- Nothing ran on a real board. Real noise, heat and wiring are missing.
- The force reading was placed straight into the converter's result. A real sensor and its amplifier add delay.
- One small motor was simulated. Friction was simple dry friction, and we knew its value.
- The emulator's timing was calibrated by its maker. We did not check it against a real chip.
- False trips from force-sensor noise were estimated, not simulated.
- The hard stop was perfectly rigid. A geared or springy joint moves a little, which may avoid the false alarm.
- How Revision E's control behaves with a later update, or with block averages, is unknown.
- Switching off is not holding still. In the stuck current sensor test the drive went off in 8 ms, and the load then spun the free motor 24 turns.

## Files

[How to repeat it](../../independent/commercial/firmware/README.md) · [Patches](../../independent/commercial/firmware/patches) · [Raw results](../../independent/commercial/firmware/results) · [Stock firmware measurements](../../independent/commercial/emulator/README.md)
