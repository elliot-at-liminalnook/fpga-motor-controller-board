# Safety review of the start-angle procedure

*2026-12-23. Reviews [start-angle](start-angle.md). Reading and hand sums only: nothing was run, built or measured. Code paths start at `independent/commercial/vendor/moteus/`.*

**Verdict: not approved for use. On paper the rig looks low in danger, but a PASS would be trusted too far.** With no motor and a 12 V, 0.1 A supply (1.2 W), we found no likely way to hurt someone. The serious faults are wrong answers that look right.

- **Both checks miss a slipped motor magnet**, and the page does not say so.
- **On a board that never met a motor, the number it reads probably freezes at power-on.**
- **PASS can be earned without testing the hard healthy case**, and allows a sensor too poor for the loaded joint.

## Must fix

### 1. Say that neither check sees a slipped motor magnet

The page only turns the joint magnet. Its decision is to put both checks in "before any brake opens".

- The M8325s has 20 pole pairs (`independent/commercial/joint/outside/PARTS.md:10`). A slip of 4.5° at the motor shaft is 90 electrical degrees: no useful torque. At 9° the motor pushes backwards.
- In the fit check, 9° is 9 / 360 × 419 = **10.5 mrad**, against a limit of 65. The limit is reached only at 65 / 419 × 360 = **56°**.
- The memory check uses the joint sensor alone, so it reads **0**.
- Result: both checks say "allowed", the brake opens, and the arm drops or is driven. [Failures, part 02](../failures/part-02.md) estimates 25 to 45 mm at the hand before it is caught.

**Fix:** put this in the result table, the PASS row and "What this test does not show". Add case **R**: turn the input magnet cup by 9° on its shaft, power off. Expected: **wrongly allowed**. The start list still needs a separate test of motor direction before the brake opens.

*Evidence: hand sum on the page's own formula. Confidence high.*

### 2. Do not read `filtered_value` on an unconfigured board without changing one setting

Step 6 calls error 1, "motor not configured", normal. By code reading, that error also stops the angle filter from working:

1. With zero motor poles, the set-up function returns early (`fw/motor_position.h:684-688`).
2. The filter constants are calculated only at the end of that function (`:784` onwards). They stay at their start value, 0 (`:1648-1652`).
3. The first reading is copied into `filtered_value`. After that, a filter with constants of 0 never moves it (`:1286-1310`).
4. `active_theta` stays true, so the number looks healthy.

**What the beginner sees:** right values after each power-on, then no movement. Noise is exactly 0, which passes "below 4 mrad". Play is 0 instead of 5 to 35 mrad. The zero is then taken at one unknown end of the play.

**Fix, untested:** set `motor_position.sources.0.pll_filter_hz` and the same for source 1 to 0. The code then copies every reading straight through. Restore both in step 19. Add a check at step 11: **j must change while the pointer is pushed. Ten identical readings are a fault, not low noise.**

**For the stop board:** registers 0x050 and 0x052 send this same number (`fw/moteus_controller.cc:1130-1138`). A drive in this state could report a frozen angle that looks valid.

*Evidence: code reading, not tried. Confidence medium to high. A board that was once calibrated with a motor is not affected.*

### 3. Test healthy starts where they are hardest

H1 and H2 do not name a joint place, so all 20 starts may be done at the zero place. The page expects only 21 mrad there, but up to 66 mrad elsewhere, against a limit of 65. So PASS can say "all healthy starts allowed" without trying the difficult ones.

**Fix:** do four healthy starts at each of five places. Include the two places with the largest plus and minus errors from part D. Also work out the fit at all 15 places of part D: the readings are already there.

### 4. Lower the allowed sensor spread, or the loaded joint will refuse healthy starts

Step 16 accepts 42 mrad. The uncertainty section says 38. Neither leaves room for load. From the page's own figures:

| Healthy fit error under load | mrad |
|---|---:|
| Half the play | 17.5 |
| Gear twist | 21.4 |
| Brake rotor movement | 5.8 |
| Motor-side sensor | 2.8 |
| Reading noise | 4 |
| **Sum before the joint sensor** | **51.5** |
| **Left for the joint sensor, out of 65** | **13.5** |

With a spread of 42 the sum is 93.5 mrad. This is a safety matter: a check that refuses healthy starts gets its limit raised or gets bypassed.

**Fix:** a spread above about 13 mrad means "calibrate before the loaded joint", even after a PASS. The page's 44 mrad already assumes a calibrated sensor, but PASS does not require one.

### 5. PASS must name the check that refused

A 24° slip counts as passed if it is "refused", by either check. The page itself says that the fit check may refuse it "for the wrong reason". A memory check with a mistake in it could then still pass.

**Fix:** for the 24, −24 and 48° cases, PASS needs **memory above 100**, whatever the fit says. For 12°, both must refuse. Also add to PASS: case A refused three times, and case C allowed with the pointer showing −24°. Both are called a "must" in the text, but neither is in the rule. Add "a start without a clean record was allowed" to FAIL, dangerous.

## Should fix

1. **The $149 kit is not motorless.** Seller listings found by search show an mj5208 motor, a bracket that mounts the board on it, and a 24 V 5 A supply ([reseller](https://reach.dog/shop/mjbots-robotic-systems/products/moteus-c1-developer-kit), search excerpt, not opened). That breaks the page's main protection, and the supply can give 120 W instead of 1.2 W. Say: use the $69 bare board, or remove the motor first, and never use the kit's supply here.
2. **First power without the USB adapter.** The board's CAN circuit has a ground net and no isolator that we could see (`hw/c1/can.kicad_sch`, names searched only). If plus and minus are swapped and both the supply and computer are earthed, current could return through the computer. The page plugs everything in before the first power. Check 12 V and polarity first, then switch off and add USB. *Our estimate, medium confidence.*
3. **"Off again if it hits 0.1 A" will probably cause false alarms.** Charging the board's capacitors can touch the limit for a moment. Say "if it is still at the limit after 2 seconds". The c1's idle current at 12 V is unverified. If the board restarts again and again at 0.1 A, stop and find its real idle current. Do not just turn the limit up.
4. **The cable check misses the 5 V wire.** aux2 pin 1 is 5 V. The MA600's supply pins survive 4.6 V at most (MA600 Rev. 1.0, p. 5). Add: no beep from board pin 1 to the sensor's 3.3 V or ground. The present checks do catch a fully reversed cable.
5. **Wait for the drive's answer after `conf write`** before switching off. STOPBOARD already says never to reset a drive while it saves.
6. **Look at the pin holes at every start.** A disc left at 24° when the record is written makes the next start look healthy. Add a "hole used" column, filled in before power.
7. **Check the input magnet's strength.** The c1's AS5047P wants 35 to 70 mT (data sheet, PDF p. 9). That page's off-centre figure assumes an 8 × 3 mm magnet at 2 mm. The page buys 6 × 2.5 mm, and its field is unverified.
8. **Small magnets are also a swallowing hazard.** The page mentions pinching and pacemakers only.
9. **Case W deserves more than one line.** It is the likely real failure: a slip while running, then saved as truth. Say that the stop board must not save a record after any angle fault. [SECOND](../angle/SECOND.md) already marks this "settle before coding".

## Wrong or doubtful numbers

| Where | Page says | Should be |
|---|---|---|
| "Not in these sums" | brake movement 5.8 mrad, then 5.5 in the sum | 17.5 + 21.4 + 5.8 = 44.7. With noise and motor side: 51.5 |
| Sensor spread to calibrate at | 38 mrad, no sum shown | 65 − 17.5 − 4 − 2.8 = 40.7 without load, 13.5 with load |
| Step 16 limit | 42 mrad | Conflicts with 38 above. Use one number |
| Step 9 | "any other size: stop", no tolerance for j | 0.0667 ± 0.008. That is 42 mrad of sensor error plus 4 of noise, 46 / 6,283 = 0.0073, rounded up |
| Kit $149 | listed as an angle reader | Includes a motor, by seller listings |

**Checked and right:** 24° = 419 mrad = 168 mm at 0.4 m. The practice table. The totals 75, 47 and 329 mrad. The 49 starts. The 14 and 28 in 100. New money of $160. The sensor type numbers and the aux2 pin order. AS5047P ±1.2° and 0.068°. The mayr 5°.

## Attacks that found nothing

- **Supply back-feeding:** no motor, so nothing can push energy back.
- **Fire:** 12 V × 0.1 A = 1.2 W. The 5 A fuse will not blow at that limit, so **the current limit is the real protection**. Check it with the leads shorted before connecting the board.
- **Pointer or gear injury:** nothing drives the shaft.
- **Sensor overload:** the MA600 takes 9.5 mA at most (p. 6), and the c1 allows 50 mA at 3.3 V.

## Experiment card

| | |
|---|---|
| Question | Does `filtered_value` freeze on a c1 with zero motor poles? |
| Why it matters | It decides whether this procedure, and a stop board reading the same number, can trust the angle |
| Method | Bare c1, no motor. Watch `raw` and `filtered_value` of source 1 while pushing the pointer. Repeat with `pll_filter_hz` 0 |
| Expected by hand | First run: `raw` moves, `filtered_value` does not. Second run: both move |
| Would change our minds | `filtered_value` follows in the first run |
| Load | Hardware, a few minutes at the start of this procedure |
| Priority | 1, before any other step |
