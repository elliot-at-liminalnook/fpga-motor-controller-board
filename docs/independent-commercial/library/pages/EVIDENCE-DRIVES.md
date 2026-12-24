# Page corrections: EVIDENCE-DRIVES, MARKET, OPEN-HARDWARE, BUILDOPEN, FORK, MINCUSTOM, SECONDDRIVE

**Proposal only: needs the owner's yes. Nothing applied.**

**The advice on these seven pages stands: buy moteus, copy nothing yet, keep VESC as a fallback.** There are 41 numbered changes below, most important first. The first five matter for safety:

1. **FORK 5:** on an n1 r1.1 or r1.2, our stop wire on the pins we chose should not stop the motor, on paper.
2. **OPEN-HARDWARE 74:** our "repaired" patches still have a restart lock that ignores a reset by our own stop board.
3. **EVIDENCE-DRIVES 57:** "firmware 1.1 or newer" is the wrong instruction for an n1. Use 1.2.1 or newer.
4. **FORK 138:** a copied drive that has restarted can probably start again on the next motion order.
5. **BUILDOPEN 143:** the same is true of a bought drive when its reset is let go.

*Checked 2026-12-23 by reading pages, code, data sheets and web pages, with hand sums. Nothing was run, built or measured. This version follows a [review](EVIDENCE-DRIVES-REVIEW.md) of the first draft.*

## How to use this page

- **OLD** is the exact text on the page now. Replace it with **NEW**.
- **AFTER** is exact text that stays. Put **ADD** straight after it.
- Line numbers are from 2026-12-23. Find the text, not the number.
- EVIDENCE-DRIVES, MARKET and OPEN-HARDWARE are in `docs/independent-commercial/`. The other four are in its `topics/` folder.
- Source paths starting with `vendor/` or `studies/` are under `independent/commercial/`. Other source paths are under `docs/independent-commercial/library/`.
- **Opened** means that I read the source for this version. **Page tool** means a web page read through a summarising tool. **Draft** means that the first draft or its review opened it and I did not. **Library** means that only our library page was read.

## A. Safety: a stop that may not work, or a drive that may restart

**1. FORK 5.**
```text
AFTER: That stop wire also makes the motor let go when it falls out, keeps the position count and waits for a fresh command.
ADD:  **Do not use AUX1 pins D and E for it on an n1 r1.1 or r1.2.** Two resistors join those pins there, so on paper neither a stop order nor an opened wire stops the motor. The start test should show it, and the reset wire still works. Ask for r1.3. On a c1 the AUX1 connector is not fitted: solder it, or use AUX2 pins A and D if no output sensor needs pin A.
```
- *Reason:* the stop pin follows the health pulse through the resistors. Our board stops by letting go of the wire, so an ordinary stop fails too.
- *Source:* opened `vendor/moteus/hw/n1/r1.1`, `r1.2` and `r1.3/moteus_n1.brd`. R33 and R34 (2 kΩ) share the net `AUX1_I2C_PULLUP` on r1.1 and r1.2, and are on separate nets on r1.3. [field/SECOND](../field/SECOND.md), items 8 and 10.
- *Confidence:* high for the board, medium for the missed stop, which is code reading.

**2. FORK 163.**
```text
OLD: Needs no copy, and does most of what the stop circuit does. See [FAULTWIRE](FAULTWIRE.md)
NEW: Needs no copy, and does most of what the stop circuit does. Not on AUX1 pins D and E of an n1 r1.1 or r1.2 (see the top). See [FAULTWIRE](FAULTWIRE.md)
```
- *Reason and source:* as 1.

**3. OPEN-HARDWARE 74.**
```text
OLD: Use only its repaired, combined files.
NEW: Do not use the first versions at all. The repaired, combined files are for a bare board, and **still need a lock that closes after every restart** before a motor is connected.
```
- *Reason:* the lock closes only after a watchdog reset. It stays open after a reset by our own stop board.
- *Source:* opened `studies/patchreview/combined/first.patch:318`, which tests only the two watchdog flags. [patches/SECOND](../patches/SECOND.md), item 1, three votes.
- *Confidence:* high, code reading.

**4. EVIDENCE-DRIVES 57.**
```text
OLD: **Before using an n1, update it with `moteus_tool` to firmware 1.1 or newer.** The tool also corrects the saved setting and sets the n1 to 20 kHz.
NEW: **Before using an n1, update it with `moteus_tool` to firmware 1.2.1 or newer, and record the git hash.** Joints that carry our patches need our pinned source. The tool also moves an n1 from 30 to 20 kHz, and corrects the saved gate setting if nobody changed it. It skips both when you restore an old settings file. Afterwards read back `idriven_hs_ma` 200 and `idriven_ls_ma` 100.
```
- *Reason:* the maker calls 1.1.0 and 1.1.1 erroneous. The gate fix is listed under 1.1.2. Version 1.2.1 also repairs lost replies. The hash (a fingerprint of the exact source) is needed because the version number sent over CAN is the same for several releases.
- *Source:* opened `vendor/moteus/CHANGELOG.md` and `vendor/moteus/lib/python/moteus/moteus_tool.py:177-188, 899-912`. Page tool: [releases](https://github.com/mjbots/moteus/releases), where 1.2.1 is marked latest. Library: [field/issues](../field/issues.md) for the CAN number, [field/SECOND](../field/SECOND.md) for the restore case.
- *Confidence:* high.

**5. FORK 138.**
```text
OLD: Stays off. Without the latch it drove again |
NEW: Stays off. Without the latch it drove again. **Not tested: a drive that has restarted. By code reading, the next motion order can start it once RUN is back, so the copy probably needs our repaired lock too** |
```
- *Reason:* the latch is set again when the processor raises its enable pin. The maker's firmware raises that pin on a motion order.
- *Source:* opened FORK 97 and `vendor/moteus/fw/bldc_servo.cc:346-347`. [Second verdict](../debates/drive-bought-or-copy-VERDICT2.md), fact 1.
- *Confidence:* medium. Not simulated.

**6. FORK 8.**
```text
AFTER: The reset wire also covers a wrong program, but loses the position count.
ADD:  A lock after a restart is probably still needed, and that is firmware.
```
- *Reason and source:* as 5.

**7. BUILDOPEN 143.**
```text
OLD: None. Hold reset low ([Veto](../VETO.md))
NEW: None on the board. Hold reset low ([Veto](../VETO.md)). After release, a motion order can restart the motor in about 32 to 59 ms, by hand, unless our repaired lock is loaded
```
- *Reason:* the reset lead stops the motor only while it is held.
- *Source:* [lock-after-reset](../followup/lock-after-reset.md), sum C. Library.
- *Confidence:* medium, estimate from code.

**8. FORK 104 to 110.**
```text
OLD: **It does not cover everything.** RUN shorted to a supply
NEW: **Do not use a timer break as the stop.** It shorts the motor windings, and a short does not hold a load. This circuit leaves the joint limp, so close the brake too.

**It does not cover everything.** RUN shorted to a supply
```
- *Reason:* a timer break (the processor's own fast switch-off input) looks like a cheap shortcut to this circuit.
- *Source:* opened `vendor/moteus/fw/bldc_servo.cc:1320-1332`: brake and release differ only in the driver line. [open/SECOND](../open/SECOND.md), item 1.
- *Confidence:* high for the short.

**9. MINCUSTOM 73.**
```text
OLD: A fault that appears during running stays hidden until the next start.
NEW: In this design, a fault that appears during running stays hidden until the next start. The later [stop board](STOPBOARD.md), not built yet, is designed to see an unplugged lead while running and to close the brake. It still cannot stop that motor through the lead, and it does not see an open ground.
```
- *Reason:* the later design removes one hidden fault, on paper only. This also covers the row in line 71.
- *Source:* opened [STOPBOARD](../../topics/STOPBOARD.md): "No pin sees them", and the paragraph on a broken lead.
- *Confidence:* high that the page says so. The board is untested.

**10. MINCUSTOM 7, second change.**
```text
OLD: On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](FALSESTOP.md).
NEW: On the ones we now recommend, one of its checks stops healthy arms and needs [a new limit](FALSESTOP.md), and two others need new limits as well.
```
- *Source:* library: [WATCHMORE](WATCHMORE.md). Opened [GUARD](../../topics/GUARD.md) 5, which names two unsuitable limits.
- *Confidence:* medium. The third limit rests on the library page.

**11. SECONDDRIVE 115.**
```text
OLD: Answer each command, with its mark.
NEW: Answer each command, with its mark. Refuse a command whose number is not newer than the last, **and let a stop order clear the stored number. Without that rule a restarted computer stays locked out.**
```
- *Reason:* an answer does not reject an old order. VESC restarts its time-out on every accepted set command, new or repeated.
- *Source:* opened [orders/SECOND](../orders/SECOND.md), change 1, three votes. Draft: `vendor/bldc/comm/comm_can.c`.
- *Confidence:* high for the rule.

## B. Sentences that are wrong now

**12. MARKET 89.**
```text
OLD: | SOLO Pico 16A | €89 | unknown | No stop input mentioned |
NEW: | SOLO Pico 16A | €89 | unknown | **Has a torque-off input.** Open or grounded means off. The input must be low for at least 200 µs, which the manual calls the activation time. It gives no guaranteed longest time. The maker calls it "hardware level"; the circuit is not shown, and we found no safety certificate |
```
- *Source:* opened the [SOLO PICO manual](https://shop.mev-elektronik.com/wp-content/uploads/SOLO_PICO_UserManual.pdf) V1.0.1, pp. 34 to 37. Vendor claim.
- *Confidence:* high for what the manual says, low for how the circuit works.
- *Knock-on:* `market/market.csv` and `market.json` still say "None mentioned" and need the same correction.

**13. MARKET 5.**
```text
AFTER: Nanotec at €316, maxon at €453.78, and Novanta at $479.33, $577.10 and $645.22.
ADD:  By its maker's word the SOLO Pico is a thirteenth with a cut-off, but its manual does not show the circuit.
```
- *Reason and source:* as 12.

**14. OPEN-HARDWARE 109.**
```text
OLD: Only C-QDD publishes that much, and we found neither its files nor its top speed.
NEW: C-QDD publishes that much, but we found neither its files nor its top speed. ROMOMO reports 44 N·m for 60 minutes ([maker's test](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/test/en/RMM10062-2E-Test-Report-V1.0.en.pdf)), turning at 80 rpm in a limit test without temperature protection. A standing hold is not shown, and its files are incomplete.
```
- *Source:* opened the test report: 80 rpm, 44 N·m, 60 min, 24 °C air, motor 107 °C. Library for the incomplete files: [open/SECOND-3](../open/SECOND-3.md).
- *Confidence:* high that the maker reports it. Do not count ROMOMO as an open part.

**15. SECONDDRIVE 140.**
```text
OLD: We did not check whether VESC boards or their processor can be bought. **This does not yet solve the 52-week lead time.**
NEW: On 2026-12-22 DigiKey UK showed 37,996 of the VESC processor, with a 52-week maker's lead time. Similar boards were listed at $74 to $136 in a search index. **So VESC helps while stock lasts. It does not remove the risk.**
```
- *Source:* opened OPEN-HARDWARE 85 and BUILDOPEN 52, which did check.
- *Confidence:* medium: one shop, one day, and a search index.

**16. OPEN-HARDWARE 56.**
```text
OLD: | VESC6_OPEN_HARDWARE board | MIT, no other notes found | Keep the notice |
NEW: | VESC6_OPEN_HARDWARE board | MIT. Three firmware files in its folder are GPL-3.0-or-later | Keep the notice, and treat those files as GPL |
```
- *Source:* opened the headers of `hw_V6OHW.h`, `hw_V6OHW_core.h` and `hw_V6OHW_no_limits.h` in `docs/reference/vesc6_open_hardware/Software/hwconf/` (path from the repository root). All three carry the GPL notice.
- *Confidence:* high.

**17. OPEN-HARDWARE 85.**
```text
OLD: The design is MIT, in KiCad, with factory files.
NEW: The board design is MIT, in KiCad, with factory files; three firmware files beside it are GPL.
```
- *Source:* as 16.

**18. BUILDOPEN 81.**
```text
OLD: | VESC6 open hardware | MIT | Yes | Little field history |
NEW: | VESC6 open hardware | MIT; three firmware files are GPL | Yes | Little field history |
```
- *Source:* as 16.

## C. Licences: before anything is handed out

These are our readings, not legal advice.

**19. SECONDDRIVE 142.**
```text
AFTER: That separation is our reading, not legal advice.
ADD:  Do not hand out the compiled VESC library for now. It contains eight ST driver files whose terms conflict with the GPL, as we read them.
```
- *Source:* opened `adapters/vesc/build.sh`, whose file list names eight `stm32f4xx` files. The clauses: library, [open/SECOND](../open/SECOND.md), item 6.
- *Confidence:* high for the files, medium for the conflict.
- *Knock-on:* the draft's review says that `NOTICE.md:14` still allows handing it out.

**20. OPEN-HARDWARE 55.**
```text
OLD: | VESC firmware | GPL-3.0-or-later | If you hand out drives or firmware built from it, share the source too |
NEW: | VESC firmware | GPL-3.0-or-later, plus ST driver files under ST's own terms | If you hand out drives or firmware built from it, share the source too. We read ST's terms as in conflict with the GPL, so hand out no compiled program until that is settled. Not legal advice |
```
- *Source:* as 19.

**21. OPEN-HARDWARE 59.**
```text
AFTER: The two CC BY-SA files on n1 carry the same exception.
ADD:  Before a public fork, replace the four connector drawings with KiCad's own, checked against the data sheets, or ask SnapEDA. Publish one board version only.
```
- *Reason:* the page names a 10-file limit but no action.
- *Source:* library: [open/SECOND](../open/SECOND.md), item 6. Draft: all four SnapEDA parts are connectors.
- *Confidence:* medium.

**22. FORK 207.**
```text
AFTER: Sharing the drawings themselves needs credit and has limits ([OPEN-HARDWARE](../OPEN-HARDWARE.md)).
ADD:  Simplest: replace the four SnapEDA connector drawings with KiCad's own, or ask SnapEDA, and publish one board version.
```
- *Source:* as 21.

## D. Numbers that need a limit beside them

**23. EVIDENCE-DRIVES 112.**
```text
AFTER: c1 5 and 15 A, n1 9 and 26 A, x1 25 and 62 A, in peak-phase amps [ratings].
ADD:  These are the maker's figures at 24 V, apparently in air of about 25 °C and with the motor turning. By hand, at 37.8 V and in 40 °C air, an n1 with its 5 V fan holds about 9.6 A turning and about 8 A standing still, with the 20 A limit in our settings.
```
- *Sum:* 9.6 A makes 4.04 W. The board sits at 40 + 4.1 K/W × 4.04 W = 56.5 °C. The firmware then allows 20 − 40 × 6.5 ÷ 25 = 9.6 A.
- *Source:* library: [heat/SECOND](../heat/SECOND.md), item 3, and [PARAMETERS](../PARAMETERS.md) row 23. The 8 A is from the [heat review](../followup/drive-heat-again-REVIEW.md).
- *Confidence:* medium for 9.6 A, low for 8 A.

**24. EVIDENCE-DRIVES 56.**
```text
OLD: Our pinned source has the fix, but boards with older firmware may not.
NEW: Our pinned source has the fix. The newest release, 1.2.1, does not. An n1 has this fault only from firmware 1.1.0 on, but older firmware has the gate fault below. The maker gives no size for the step.
```
- *Source:* opened CHANGELOG, where the fix is under "Unreleased". Page tool: no release note names it. [field/issues](../field/issues.md), findings 1 and 2.
- *Confidence:* high that 1.2.1 lacks it. "Only from 1.1.0" is code reading; the maker says "most visibly".

**25. EVIDENCE-DRIVES 30.**
```text
OLD: | x1 | 0.36 A RMS, or 4.5 codes | MV, no raw data [x1-noise] |
NEW: | x1 | about 0.36 A RMS, or 4.5 codes, worked out by the maker from a three-phase sum of 0.62 A. Assumes independent phases | MV for the sum, estimate per phase [x1-noise] |
```
- *Reason:* only the sum of the three phases is published. 0.62 ÷ √3 = 0.36 A.
- *Source:* opened `vendor/moteus/fw/test/simulation_fixture.h:195-201`.
- *Confidence:* high.

**26. EVIDENCE-DRIVES 141.**
```text
OLD: | x1 noise of 4.5 codes | The vendor's own bench figure, now tied to x1 |
NEW: | x1 noise of 4.5 codes | Derived by the vendor from a three-phase sum on an x1 rig. No direct phase figure is published |
```
- *Source:* as 25.

**27. MINCUSTOM 50 to 59, below the table.**
```text
AFTER: | Main contactor (a large relay) alone, 42 ms | 14.8 | 11.4 |
ADD (new paragraphs):
These speeds suit a compact load of 0.2 kg·m². With this page's motor and the weight 0.4 m out (0.70 kg·m²), the joint gains speed more slowly, but the watcher also notices later: after about 30 ms. By hand the four rows then give about 2.2, 2.7, 2.8 and 5.3 rad/s. The order does not change. Not rerun.

The contactor row assumes 10 ms to open. The GV24's stated maximum is 12 ms, which gives 44 ms, and 15.3 and 11.9 rad/s by hand.
```
- *Sum, load:* the page's push is 34.56 + 17.28 = 51.84 N·m. 51.84 ÷ 0.70 = 74 rad/s². The watcher waits for 1.9 rad/s: 1.9 ÷ 74 + 4 ms = 30 ms. Speeds: 1.9 + 74 × (4 ms + 0, 6.3, 8 and 42 ms).
- *Changed from the draft:* it used 55.7 N·m and 0.715 kg·m², which leaves out the gear loss that this page counts. The last speed was 5.5.
- *Sum, contactor:* 259.2 × (0.015 + 0.044) = 15.3, and 259.2 × (0.002 + 0.044) = 11.9.
- *Source:* opened `tests/test_mincustom.py`, `studies/faults/joints.py` and MINCUSTOM 50. Library: [true-arm](../followup/true-arm.md) for 0.70, [switch/mechanical](../switch/mechanical.md) for 12 ms.
- *Confidence:* medium, hand estimate. Leave the table rows alone: a test recomputes them.

**28. MARKET 72.**
```text
AFTER: They ignore gear loss, which would lengthen them slightly.
ADD:  The arm limit is for a compact load, 0.05 kg·m². With the weight at the hand it is about 18 ms by hand. That does not make the whole stop shorter: a watcher that waits for a speed error notices a heavier arm later, and once the motor lets go the arm falls until the brake grips. Not rerun.
```
- *Sum:* 3.2 N·m ÷ (9.81 × 0.4 m) = 0.815 kg. 0.815 × 0.4² = 0.13 kg·m². (12 + 3.2) ÷ 0.13 = 117 rad/s². Motion energy doubles after 0.414 × 5 ÷ 117 = 18 ms.
- *Source:* opened `market/check.py:51`. The method is from [true-arm](../followup/true-arm.md).
- *Confidence:* medium. Do not change the printed 6.9 ms: the check recomputes it.

**29. MARKET 10.**
```text
AFTER: within about 7 ms on the example arm and 11 ms on the example leg, including the time to detect it.
ADD:  The arm figure is for a compact load ([limits](#what-the-reaction-time-means)).
```
- *Reason and source:* as 28. Lines 122 and 155 repeat the figure and can stay.

**30. MARKET 58.**
```text
AFTER: None of these counts the time to notice the fault ([Architecture](ARCHITECTURE.md)).
ADD:  These figures suit a standing knee. An arm with its weight at the hand goes further from this speed, and less far from rest. Not rerun.
```
- *Reason:* the model has 0.2 kg·m². The arm has about 0.70.
- *Source:* opened `studies/faults/joints.py` and [true-arm](../followup/true-arm.md). Draft: the direction changes near 2 rad/s.
- *Confidence:* medium for the directions.

**31. MINCUSTOM 7, first change.**
```text
AFTER: With option B alone, a card that cuts the whole branch, the limit is 0.2 ([fault tree](FAULTTREE.md)).
ADD:  Both limits assume that 1 brake in 100 fails when needed. With 1 in 1,000 the limit of 0.6 becomes 6.7. With 1 in 10 it becomes 0.03 ([Guard](GUARD.md)). No joint brake has been tested.
```
- *Source:* opened [GUARD](../../topics/GUARD.md) 206. Draft: `studies/faulttree/params.py:59`.
- *Confidence:* high that the model does this. The brake rate is a guess.

**32. MINCUSTOM 75.**
```text
OLD: Cut together, a stuck drive can push the supply over 200 V ([RESETSTOP.md](RESETSTOP.md)).
NEW: Cut together, a stuck drive can push the supply over 200 V if only its own small capacitors catch the energy, or to about 63 V by hand with 1.2 mF beside it. Both are above the 54 V limit ([RESETSTOP.md](RESETSTOP.md)).
```
- *Sum:* 1.65 J into 1.27 mF from 37.8 V: √(37.8² + 2 × 1.65 ÷ 0.00127) = 63 V. Into 68 µF it gives 224 V.
- *Source:* library: [SHORT](SHORT.md) and [its review](SHORT-REVIEW.md), row 124.
- *Confidence:* medium. The sum leaves out the drive's own surge diode.

**33. MINCUSTOM 112.**
```text
OLD: The low settings may trip falsely in hard work ([current check](CURRENTCHECK.md)), so measure where the board trips first.
NEW: The lowest setting may trip falsely in hard healthy work: 173 of 200 simulated x1 machines drew more than 81 A, where the earliest parts trip ([current check](CURRENTCHECK.md)). So measure where the board trips first.
```
- *Source:* opened [CURRENTCHECK](../../topics/CURRENTCHECK.md) 13 and 227. Our simulation.
- *Confidence:* medium.

## E. Useful additions, no hurry

**34. EVIDENCE-DRIVES 116 to 129.**
```text
AFTER: | Motor burned, cause unknown | Tinymovr R5.2 [tiny] |
ADD (new row):
| Controller lost in three projects, no cause confirmed. Their guesses: braking into a supply that cannot absorb it; no current limit; none given | moteus, board mostly not named ([arm](https://github.com/rioharper/armature/issues/83), [rover](https://github.com/TrickfireRobotics/viator/issues/52), [garden robot](https://digitalhabitat.github.io/gardenbot/systems/steering-system/steering-motor-controller)) |
```
- *Reason:* the table names no moteus case, so a reader could conclude that there are none.
- *Source:* user reports, read by the draft. [field/SECOND](../field/SECOND.md) asks for this line.
- *Confidence:* low on causes.

**35. MARKET 80.**
```text
AFTER: [up to 180 electrical degrees](https://drives.novantamotion.com/evs-net/safe-torque-off-sto).
ADD:  A German accident insurers' guide also warns of one short jerk, and that a load needs a brake. At today's joint (20 pole pairs, 15:1) 180 electrical degrees is about 0.6°, by hand: 180 ÷ 20 ÷ 15.
```
- *Source:* library: [standards/which](../standards/which.md), citing [IFA Report 4/2018e](https://www.dguv.de/medien/ifa/en/pub/rep/pdf/reports2018/report-gesamt.pdf), pp. 13 and 30 to 35.
- *Confidence:* medium.

**36. MARKET 97 and MINCUSTOM 41.** The maker's pin list of April 2024 agrees with the board files.
```text
AFTER (MARKET): while the design files connect it to reset, so check it with a meter first.
ADD:  The maker's 2024 written pin list also says reset.

OLD (MINCUSTOM): Treat n1 and r4 as unconfirmed.
NEW: The maker's 2024 written pin list and every board file say reset. Only the drawings of n1 and r4 differ, so a meter reading is all that is missing.
```
- *Source:* library: [field/revisions](../field/revisions.md), finding 2, citing the [2024-04-30 reference](https://raw.githubusercontent.com/mjbots/moteus/0.1-20240430/docs/reference.md).
- *Confidence:* high. Keep the meter check.

**37. MINCUSTOM 39.**
```text
OLD: We have not checked that a ready-made sensor board exposes that pin, or that everything fits the watcher's 48-pin processor.
NEW: One seller's listing showed six pins and no pulse pin, so check the board before buying; you may have to solder to the chip. The chip must also be programmed first: as delivered, no pin carries the pulse. We have not checked that everything fits the watcher's 48-pin processor.
```
- *Source:* library: [angle/sensors](../angle/sensors.md), lines 95 and 162. The listing is a search extract; its page is gone.
- *Confidence:* low for the listing, medium for the chip setting.

**38. SECONDDRIVE 87.**
```text
AFTER: 5. Send readings at all until set up. Broadcasts are off, the bus runs at 500 kbit/s and the time-out is 1 s (`appconf_default.h:27-76`).
ADD (new paragraph):
VESC also has something stock moteus lacks: a hardware watchdog, a timer that resets the processor when the program stops feeding it. It takes about 18 ms nominal, and 12 to 33 ms over the chip's range. It does not hold a load. Our own patch adds a faster one to moteus.
```
- *Sum:* 4 × 141 ÷ 32 kHz = 17.6 ms.
- *Source:* opened `vendor/bldc/timeout.c:54-84`, and searched `vendor/moteus/fw` for the chip's two watchdogs.
- *Confidence:* high.

**39. EVIDENCE-DRIVES 65.**
```text
AFTER: | ODrive v3 | 50 to 100 mA RMS | VS [v3-noise] |
ADD (new row):
| ODrive, version not named | about 0.25 A RMS at 8,000 readings a second, default gain | VS, no data ([forum, 2021](https://discourse.odriverobotics.com/t/information-on-the-current-control-loop-structure/6778)). May not conflict with the row above, which gives no bandwidth |
```
- *Source:* page tool: post 11, 2021-04-04.
- *Confidence:* medium. Use a normal link. The review warns that a new `[id]` mark missing from `library.json` breaks a test.

**40. OPEN-HARDWARE 102.**
```text
OLD: 4.4 N·m continuous, 57 h, under $200 |
NEW: 4.4 N·m continuous, under $200. In 57 h play grew by about 13 mrad per actuator, 0.25 mrad an hour |
```
- *Sum:* 0.25 × 57 = 14 mrad, near the 13 reported.
- *Source:* library: [gears/play](../gears/play.md), item 7, citing [arXiv 2202.12395](https://arxiv.org/pdf/2202.12395).
- *Confidence:* medium.

**41. OPEN-HARDWARE 82 and BUILDOPEN 117.** The x1's gate driver chip has also run out at one shop.
```text
AFTER (OPEN-HARDWARE): That is the STM32G474.
ADD:  On 2026-12-23 the x1's gate driver, DRV8353S, was also at 0 at DigiKey UK, with 2,000 expected in October 2027.

AFTER (BUILDOPEN): Search results from other regions and dates showed stock of all three, so check on the day.
ADD:  On 2026-12-23 DigiKey UK also had no DRV8353S, the x1's gate driver. JLCPCB had 456 of a near-identical part number earlier, so check both on the day.
```
- *Source:* library: [cost/prices](../cost/prices.md) 86. Opened `studies/buildopen/shortages.csv:364` for the 456.
- *Confidence:* medium: one shop, one day. We did not check that the last letter of the part number marks only the packing.

## Dropped

- MINCUSTOM 59, renaming the "42 ms" row: it breaks `test_mincustom.py`. A note under the table replaces it (27).
- MINCUSTOM 71, a separate note: merged into 9.
- MINCUSTOM 7, link `../../topics/FALSESTOP.md`: wrong inside `topics/`. The present link stays (10).
- EVIDENCE-DRIVES 112, "about 12 A with the factory limit": tied to the wrong cause. That figure is where the board reaches 60 °C.
- FORK 97: right as it stands. It is evidence for 5, not a change.

## Same fault on other pages

- **"1.1 or newer" also stands in** [ARCHITECTURE](../../ARCHITECTURE.md) 212 and [PACKAGE](../../topics/PACKAGE.md) 24. Change them together with 4.

## Not checked

- **The tests were read in part, not run.** I read `test_documents.py` and parts of `test_mincustom.py`, and searched four others. After applying, run them.
- Shop prices and stock, the insurers' guide, the gear paper, ST's licence clauses and the three user reports were not reopened for this version.
- The simulation results behind the seven pages were not recounted.
- The draft's list of claims that still stand was removed, because its review did not check it and neither did I.
- The legal effect of any licence.
