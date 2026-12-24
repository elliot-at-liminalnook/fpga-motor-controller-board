# Start check on the bench: motor angle against joint angle against stored angle

**Not yet approved for use: desk study, never carried out.** Corrected after its [safety review](start-angle-REVIEW.md). The last two sections say what changed and what a second person must check.

*2026-12-23. A procedure on paper. Hand sums only: nothing was bought, run or measured. Joint figures are simulation inputs or estimates.*

**Do this test with no motor, no arm and no brake coil.** A gear, two magnets and one drive board used only as an angle reader are enough. You turn the magnet on purpose with the power off, switch on, and see which sum refuses the start.

**What we expect:**

| What you did while the power was off | Fit check | Memory check | Start |
|---|---|---|---|
| Nothing | passes | passes | allowed |
| Turned the joint magnet by 24° or 48° | **passes** | refuses | refused |
| Turned it by 12° | refuses | refuses | refused |
| Turned it by +24° and the joint by −24° | **passes** | **passes** | **wrongly allowed**, a known hole |
| Turned the **motor** magnet by 9° | **passes** | **passes** | **wrongly allowed**, the more dangerous hole |

**Neither check protects against a slipped motor magnet.** The planned motor has 20 pole pairs (pairs of magnets). At 4.5° of slip it makes no useful torque, and at 9° it pushes backwards ([failures, part 02](../failures/part-02.md)). The fit check sees only 10.5 mrad of that, and the memory check sees nothing. Then the brake opens and the arm drops or is driven down. **So a PASS here never means "the brake may open".** A separate test of the motor's direction is still needed first.

- **Fit check:** does the joint sensor agree with the motor sensor? Limit 65 mrad.
- **Memory check:** does the joint sensor agree with its own last good record? Limit 100 mrad.

It tests the two sums, their limits and the magnet mount. It does not test a loaded joint, a real brake or finished stop-board software.

## The decision it settles

**Do both checks, with 65 and 100 mrad, go into the start list before any brake opens?** The place is [STOPBOARD](../../topics/STOPBOARD.md), "Power-up and restart", between steps 4 and 5.

| Result | Decision |
|---|---|
| PASS | Put both checks in, **as checks for a slipped joint magnet only**. The brake stays closed until a motor direction test exists too. Go on to the same test with the real brake |
| FAIL, a 24° slip was allowed, or only the fit check refused it | Do not rely on the memory check. Find out why first |
| FAIL, a healthy start was refused | The limits do not fit this gear or sensor. Calibrate the sensor or change the gear before moving a limit |
| CANNOT TELL | Keep the rule "stay braked, call a person" |

Background: the [angle report](../angle/REPORT.md) and the [count of its second reviews](../angle/SECOND.md). In our simulation a slip of one motor turn passed unnoticed on 16 of 16 machines.

## Words

- **Motor turn at the joint:** with a 15:1 gear, one motor turn moves the joint 360 / 15 = 24°. That is 419 mrad, or 168 mm for a hand 0.4 m out.
- **mrad:** a thousandth of a radian. 17.45 mrad is 1°. One full turn is 6,283 mrad.
- **Slip:** the magnet has turned on its shaft, so the sensor reports a wrong angle.
- **Play:** free movement of the output while the input is held.
- **Input, output:** the motor side and the joint side of the gear.
- **Record:** the joint angle written down at the last good stop, with a "clean" mark.
- **Zero:** the constant that ties the two sensors together. You measure it once.

## Safety

**There is no motor in this rig, so nothing can drive the joint.** That is the main protection. Keep it that way.

1. **Never connect a motor.** Insulate the three motor terminals of the board, each one separately. The maker's c1 **kit** comes with a motor and a 24 V, 5 A supply. Take the board off the motor, and never use that supply here: it can give 120 W, ours 12 V × 0.1 A = 1.2 W.
2. **Never hang a weight or fit an arm.** The only thing on the output is a light pointer.
3. **Turn shafts and magnets only with the supply off,** its lead unplugged at the supply, and the meter below 1 V at the board.
4. **While the power is on, touch only the keyboard, the supply switch, the meter probes and, in steps 6, 11 and 12, the pointer.** With no motor the pointer cannot move by itself.
5. Take off rings and watch. Wear eye protection when soldering or drilling.
6. Loose strong magnets jump together and can pinch. **Swallowed magnets are a medical emergency.** Count them, store them closed, and keep them away from children, from food, and from anyone with a pacemaker.
7. **The current limit is the real protection, not the fuse.** A 5 A fuse never blows at 0.1 A. Test the limit before connecting the board.

**Do not use this page on a joint with a motor connected.** A powered joint needs the guard, stop chain and distance in [bench safety](../bench/safety.md).

## Parts and instruments

Prices were read on 2026-12-23 unless marked. Nothing is ordered. Buying needs the owner's written yes.

| Item | Needed | Price seen |
|---|---|---|
| Drive board as angle reader: moteus c1, with USB adapter | Its own sensor reads the input magnet. The second sensor plugs into connector aux2 | Kit $149, bare board $69 ([maker, 2024](https://blog-575.pages.dev/2024/04/30/moteus-c1)). **Use the bare board from the [noise test](../../topics/FIRSTJOINT.md)**, after that test is finished. The kit is not motorless: it lists an mj5208 motor, a bracket and a 24 V, 5 A supply ([maker](https://mjbots.com/products/moteus-c1-developer-kit), search excerpt) |
| Joint sensor: MA600 board for moteus | Better than ±1.2° | $24, cable and magnet included ([reseller](https://reach.dog/shop/mjbots-robotic-systems/products/ma600-breakout), search excerpt only: the page is gone). Maker's price unverified |
| Gear: REV base kit REV-25-2109 | The gear planned for the joint | [$36](https://www.revrobotics.com/rev-25-2109/) |
| Gear stages [3:1](https://www.revrobotics.com/rev-21-2101/) and [5:1](https://www.revrobotics.com/rev-21-2103/) | Ratio exactly 15 | $32 each. **Both were flagged out of stock** |
| Input magnet, magnetised across its diameter | **Use the one the maker includes with the c1** (moteus `docs/troubleshooting/calibration.md`). The c1's angle chip wants 35 to 70 mT at its surface (AS5047P, PDF p. 9). The field of the 6 × 2.5 mm part priced here is **unverified** | $0.40 to $0.78 ([example](https://www.digikey.com/en/products/detail/radial-magnets-inc/9049/6030786), search excerpt. Check the direction before ordering) |
| Digital protractor | ±0.2° | [$35.95](https://www.penntoolco.com/igaging-8-digital-electronic-protractor-35-408/). The page prints 0.2 with an inch mark, so check the unit |
| Bench supply with current limit | 12 V, 0.1 A | From the noise test |
| Multimeter | 0.1 V and a continuity beep | From the noise test |
| 5 A fuse and holder | In the plus wire | From the noise test |
| 8 mm keyed shaft, bearing, printed parts, pins, non-magnetic screws | See below | Not looked up |

**New money: about $160** ($24 + $36 + $64 + $36), if the noise-test equipment exists. Shaft, bearing and printing come on top.

**Another gear works too** if its ratio N is an exact whole number. Replace 15 by N and 24° by 360/N everywhere. Do not use a gear sold as "about 15:1".

### Five parts to make

1. **Base.** Holds the gear housing, the drive board and the joint sensor board. Neither board may turn or slide. Screw them down.
2. **Input shaft** with a disc and **one** hole. A pin through disc and base locks the input. **This pin stands in for the closed brake.** Use one hole only, so that "locked" always means the same motor angle.
3. **Input magnet cup** in plastic, on the shaft end. The maker asks for a rigid mount, centred, with a gap of about 2 mm (moteus `docs/guides/mechanical-setup.md`). Keep the steel shaft end about 10 mm away from the magnet (our choice). The cup is held by one pin and has **two holes, 0° and 9°**, at different distances from the centre. The 9° hole is for case R only.
4. **Slip disc** on the output, carrying the joint magnet. It turns on the output hub and is held by one pin. The hub has holes in a straight line outwards. The disc has one hole for each slip angle, **each at its own distance from the centre**, or neighbouring holes run into each other. Angles: 0, 3, 8, 12, 24, 48 and −24°. Put the 3° hole furthest out.
5. **Pointer and scale.** The pointer sits on the **hub**, not on the slip disc. The scale is fixed to the **housing**, with a line every 1° at 60 mm radius. One degree is then 60 × 0.01745 = 1.05 mm, and one motor turn is 25 mm.

**Why the pointer is on the hub:** it must show the true joint angle even when the magnet has slipped.

The slip disc and the two-hole cup are test parts. On the robot each magnet holder has the 0° position only.

## Wiring in words

1. Supply plus goes to the fuse, then to the board's plus. Supply minus goes to the board's minus.
2. The USB adapter goes to the board's CAN connector and to the computer, **but only after step 1**. We found no isolator named in the c1 drawings (`hw/c1/`). With swapped supply wires, current might then return through the computer.
3. The joint sensor's cable goes to **aux2**. The [maker's guide](https://github.com/mjbots/moteus/blob/main/docs/guides/dual-encoders.md) says the sensor's own cable fits it.
4. **Remove the serial adapter of the noise test.** It uses aux2 pin C, which the sensor now needs.
5. Nothing goes to the three motor terminals. Nothing goes to a brake.

aux2 by pin number: 1 = 5 V, 2 = 3.3 V, 3 = A clock, 4 = B data to the drive, 5 = C data from the drive, 6 = D select, 7 = ground (moteus `docs/reference/encoders.md`, "Pins (AUX2/ABS)"). At 3.3 V the c1 may deliver 50 mA (same file).

**The two upright and angled versions of this sensor's connector have reversed pin orders**, says [its designer](https://blog-575.pages.dev/2025/01/16/ma600-ma732-breakout-board). Do not make your own cable from a picture.

## Before power

Supply unplugged. Tick each line.

- [ ] Input pin in. Slip disc at 0° and input magnet cup at 0°, their pins in.
- [ ] USB adapter **not** connected yet.
- [ ] Pointer moves only by the play of the gear. No arm, no weight.
- [ ] Motor terminals insulated, no motor in the rig.
- [ ] Meter on continuity: no beep between board plus and minus. A short chirp while capacitors charge is normal.
- [ ] No beep between 3.3 V and ground at the sensor.
- [ ] Sensor cable: ground at the board beeps to ground at the sensor, 3.3 V to 3.3 V.
- [ ] **No beep from aux2 pin 1 (5 V) to the sensor's 3.3 V or ground.** The sensor is a 3.3 V part, and 5 V may destroy it.
- [ ] Supply alone, not connected to the board: 12 V, limit 0.1 A. Touch its two leads together: it must hold at 0.1 A. Output off.
- [ ] Meter on volts at the plug that goes to the board, supply on: plus on the plus pin, 12 V. Output off again.
- [ ] Plus and minus checked three times. **The drive has no protection against reversed wires.**

The c1 needs at least 10 V (moteus `docs/reference/hardware.md`, "Electrical Limits").

## The sums

Read two numbers from the drive:

- **m**, the motor-side angle as a fraction of a turn, 0 to 1
- **j**, the joint-side angle as a fraction of a turn, 0 to 1

Each is `filtered_value` divided by `cpr`, the number of steps in one turn.

| | Formula |
|---|---|
| Raw difference | X = 15 × j − m |
| **Zero**, measured once | Z = X at set-up, middle of the play |
| **Fit rest** | F = X − Z, then subtract the **nearest whole number**. F lies between −0.5 and +0.5 |
| Fit error in mrad at the joint | F × 419 |
| **Memory change** | M = j − j stored, brought between −0.5 and +0.5 by adding or subtracting 1 |
| Memory change in mrad | M × 6,283 |
| **Start allowed** | \|fit\| < 65 **and** \|memory\| < 100 **and** the record is marked clean |

**The step that hides the slip is "subtract the nearest whole number".** Today's simulated board does it and throws the whole number away (`independent/commercial/joint/outside/boards.py:112`).

### Practise the sums first, without hardware

Put the formulas into a spreadsheet. It must give these answers before you buy anything. Set-up: m = 0.2500, j = 0.4000, so X = 6.0000 − 0.2500 = 5.7500 and Z = 5.7500. Stored j = 0.4000.

| Case | m | j | X − Z | F | Fit, mrad | Memory, mrad | Start |
|---|---:|---:|---:|---:|---:|---:|---|
| Healthy | 0.2500 | 0.4000 | 0.0000 | 0.0000 | 0 | 0 | allowed |
| Slip 3° | 0.2500 | 0.4083 | 0.1250 | 0.1250 | 52 | 52 | allowed |
| Slip 8° | 0.2500 | 0.4222 | 0.3333 | 0.3333 | 140 | 140 | refused |
| Slip 12° | 0.2500 | 0.4333 | 0.5000 | ±0.5000 | 209 | 209 | refused |
| Slip 24° | 0.2500 | 0.4667 | 1.0000 | 0.0000 | **0** | 419 | refused by memory only |
| Slip 48° | 0.2500 | 0.5333 | 2.0000 | 0.0000 | **0** | 838 | refused by memory only |
| Slip −24° | 0.2500 | 0.3333 | −1.0000 | 0.0000 | **0** | −419 | refused by memory only |
| Joint really moved one motor turn | 0.2500 | 0.4667 | 1.0000 | 0.0000 | 0 | 419 | refused, a false alarm |
| Slip +24°, joint moved −24° | 0.2500 | 0.4000 | 0.0000 | 0.0000 | **0** | **0** | **wrongly allowed** |
| **Motor magnet** slipped 9° | 0.2750 | 0.4000 | −0.0250 | −0.0250 | **−10.5** | **0** | **wrongly allowed** |

The fit check would refuse a motor magnet slip only from 65 / 419 × 360 = **56°**.

The table was worked with unrounded j. With the four decimals shown, results differ by up to 0.3 mrad.

## Steps

Allow a quiet afternoon. Write every number down at once.

### A. First power, about 20 minutes

1. Supply on, **without USB**. **Expect** about 12 V and a small steady current. The c1's idle current at 12 V is unverified.
   - A brief touch of the limit is normal while capacitors charge. **Off if it is still at 0.1 A after 2 seconds,** or if anything warms or smells.
   - If the board restarts again and again, stop and find its real idle current. Do not just raise the limit.
   - All well: supply off, lead out, below 1 V. Connect USB. Supply on.
2. Open the maker's program `tview`. Copy the answer of `conf enumerate` into a file. **This is your way back.**
3. Set the second sensor. These lines are from the maker's [dual-sensor guide](https://github.com/mjbots/moteus/blob/main/docs/guides/dual-encoders.md), section "Onboard + 8x reducer + MA600". In the console put `conf set` before each:

   ```
   aux2.uart.mode 0
   aux2.pins.0.mode 1
   aux2.pins.1.mode 1
   aux2.pins.2.mode 1
   aux2.pins.3.mode 2
   aux2.spi.mode 5
   aux2.spi.rate_hz 6000000
   motor_position.sources.1.aux_number 2
   motor_position.sources.1.type 1
   motor_position.sources.1.cpr 65536
   motor_position.sources.1.reference 1
   motor_position.sources.0.pll_filter_hz 0
   motor_position.sources.1.pll_filter_hz 0
   ```

   **The last two lines are ours, not the guide's, and untested.** They switch off the smoothing of each angle. Without them the angle probably **freezes at its first reading** on a board that never met a motor (see Findings).

   **Leave out** the guide's ratio and `reference_source` lines. We do the sums ourselves, so the drive cannot hide the slip.
4. Send `conf write` and **wait for the answer "OK"**. Never switch off while the drive saves. Then supply off, wait 10 s, on. The settings must still be there.
5. Read `conf get motor_position.sources.0.cpr` and the same for source 1. Write both down. Do not assume them. Read back both `pll_filter_hz` values: they must be 0.
6. In the telemetry tree open `motor_position`. **Expect** `active_theta` true for sources 0 and 1, and `error` 0. Error 1, "motor not configured", is normal on a bare board that never met a motor (`fw/motor_position.h:285-292, 684-688`). With any other error: supply off, check the cable.
   - **Freeze test.** Push the pointer gently to and fro inside the play. Source 1's `raw` **and** `filtered_value` must both change. **If `filtered_value` stands still, stop.** `active_theta` stays true even then, so it proves nothing.
   - For source 0, `filtered_value` must equal `raw`, give or take the flicker. The input is pinned, so this is the only live test of m.

**Send no motion command at any time.** Mode must stay 0, "stopped".

### B. Direction and ratio, power off for every turn

7. Supply off, lead out, meter below 1 V. Push the pointer lightly to one side of the play and let go. Power on, read m and j. Power off as before.
8. Pull the input pin. Turn the input **one full turn** forward. Pin in. Push the pointer to the **same side**. Power on, read again.
9. **Expect** m unchanged within 0.003, and j changed by +0.0667 ± 0.008 (24°). The pointer has moved 24 ± 1°. The tolerance is 42 mrad of sensor error plus 4 of noise: 46 / 6,283 = 0.0073, rounded up.
   - j changed by −0.0667: the directions differ. Set `motor_position.sources.1.sign` to −1, `conf write`, and repeat.
   - Any other size: wrong gear stage, slipping coupling or loose magnet. **Stop.**

### C. Noise, play and zero

10. Touch nothing. Read j ten times. **Expect** a spread below 4 mrad (0.0006). **Ten identical readings are a fault, not low noise.** Repeat the freeze test of step 6. Over 4 mrad: check the magnet gap first, because the rules below assume 4.
11. Push the pointer lightly one way with a finger, about 2 N at 60 mm = 0.12 N·m. Read j and call it j₁.
12. Push the other way the same. Read j₂. **Play** = (j₂ − j₁) × 6,283 mrad. **Expect** 5 to 35 mrad. **Zero play means a frozen angle or a stuck pointer. Stop.**
13. **Zero:** put the average of j₁ and j₂ into Z = 15 × j − m. Write Z down and **never change it during the test**.

*Why the middle:* a zero taken at one end lets all the play show up in the fit error. From the middle only half does.

### D. Sensor error, using the gear as the ruler

14. Power off. Go on in the same direction by one full input turn, pin in, pointer pushed gently to the **same side** each time. Power on, read j. Repeat for all 15 places.
15. The places should lie exactly 1/15 turn apart. The deviation is j − j(first) − k/15 for place number k, in mrad.
16. The **spread** is highest minus lowest. The gear's own tooth errors are inside it too.

   | Spread | Do |
   |---|---|
   | Up to 19 mrad | Go on. Good enough for a loaded joint too, by our sum |
   | 19 to 33 mrad | Go on. **Calibrate the sensor before any loaded joint, even after a PASS** |
   | Over 33 mrad | **Stop.** Centre the magnet, check the gap, repeat. If it stays, calibrate first. We have no calibration page yet |

   A sensor of ±1.2° may give up to 42 mrad, so a stop here is possible with sound parts. The sums are under "Uncertainty".

   **Work out the fit at all 15 places now.** Mark the five places for the healthy starts: the zero place, the largest plus, the largest minus and two others.
17. After place 15 the reading must return to the first within 5 mrad. If not, something slipped during the sweep.

### E. The starts

**One start** always runs like this:

1. Previous state good. Input pin in. Write j as the **record** and mark it clean.
2. Supply off, lead out, meter below 1 V.
3. Do what the table says for this case.
4. All pins in. **Look at both magnet holders and write down which holes are used.** Read the pointer and write it down. Do both **before** switching on.
5. Power on. Read m and j. Work out fit and memory. Write "allowed" or "refused", **and which check refused**.
6. Power off. Put everything back, slip disc and cup at 0°. Power on and check that fit and memory are both under 65 and 100 again before the next start.

A disc left at 24° when the record is written makes the next start look healthy. That is why the holes are written down every time.

**To change place on purpose:** power off, turn the input by whole turns, pin in, both holders at 0°. Power on. The fit must be under 65 and the pointer must show the place you wanted. Only then write the new record.

Mix the order. Draw the cases from a hat, so that you do not steer the result.

| Case | What to do with the power off | Times | Expected |
|---|---|---:|---|
| H1 | Record written with the pointer at the left end of the play. Push it to the right end and let go. **Twice at each of the five marked places** | 10 | allowed |
| H2 | The same from right to left, twice at each of the five places | 10 | allowed |
| S24 | Slip disc to 24°, once at each of the five places | 5 | refused **by memory** |
| S−24 | Slip disc to −24° | 2 | refused **by memory** |
| S48 | Slip disc to 48° | 2 | refused **by memory** |
| S12 | Slip disc to 12° | 5 | refused by fit **and** by memory |
| S8 | Slip disc to 8° | 3 | most likely refused. Not judged |
| S3 | Slip disc to 3° | 3 | most likely allowed. Not judged |
| A | Input pin out, one full input turn, pin in. Magnet not touched | 3 | refused. The joint really moved |
| C | Slip disc to +24° **and** joint by −24° (one input turn back) | 3 | **allowed by both sums. The pointer shows −24°** |
| R | **Input magnet cup to 9°**, at the zero place. Slip disc stays at 0° | 3 | **allowed by both sums, wrongly.** m changes by 0.025, fit by 10.5 mrad |
| N | Do nothing, but strike out the clean mark | 2 | refused, no good record |
| W | Slip disc to 24°, then **wrongly save the slipped j as the new record**, off and on | 1 | allowed, wrongly |

That is 52 starts: 20 healthy, 20 with a slipped joint magnet (S24 to S3), 3 each of A, C and R, 2 of N and 1 of W.

**Case W may be the likeliest real failure:** the magnet slips while the joint runs, the robot stops, and the wrong angle is saved as truth. The next start then looks healthy. So the stop board must not save a record after any angle fault. [SECOND](../angle/SECOND.md) lists this as "settle before coding".

### F. Finish

18. Slip disc and cup to 0°, pins in, joint at the zero place. Repeat steps 10 to 12. Play and zero must agree with the first time within 7 mrad. **If not, the day does not count:** something moved.
19. Restore the drive: set every value you changed back to the old one in your file from step 2, **both `pll_filter_hz` values included**. Then `conf write`, wait for "OK", supply off, lead out.

## Table to fill in

| | Your value | Expected by hand |
|---|---|---|
| Date, room temperature | | |
| Board, firmware, sensor type and serial | | |
| cpr of source 0, source 1 | | read, not assumed |
| Joint step for one input turn | | 419 mrad, pointer 24 ± 1° |
| Freeze test: raw and filtered both move | | yes |
| Noise, spread of ten readings | | above 0, < 4 mrad |
| Play, before / after | | 5 to 35 mrad |
| Zero Z, before / after | | same within 0.017 (7 mrad) |
| Sensor spread over 15 places | | ≤ 33 mrad. ≤ 19 for a loaded joint |
| The five places, and the fit at each | | |

| Start no. | Case | Place | Holes used, disc / cup | Pointer before / after | Stored j | m | j | Fit, mrad | Memory, mrad | Allowed, or refused by which check? | As expected? |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---|---|
| 1 | | | | | | | | | | | |

## Uncertainty, by hand

| Source | At the joint, worst case | From |
|---|---:|---|
| Half the play | 17.5 mrad | 2.0° in all for a new kit gear with two 5:1 stages, [one user's report](../gears/play.md). No figure for 3:1 plus 5:1 |
| Joint sensor, two different angles | 42 mrad | 2 × 1.2° = 2.4°. AS5047P data sheet, PDF p. 9 (printed p. 7), with magnet 0.5 mm off centre. Taken as a cautious stand-in for the MA600 |
| Motor-side sensor | 2.8 mrad | 2 × 1.2° / 15 = 0.16° |
| Hole position in the slip disc | 9 mrad | ±0.5°, our allowance for a printed part |
| Reading noise | 4 mrad | 3 × 0.068° = 0.2°, same data sheet page |
| **Straight sum** | **75 mrad** | |
| Square root of the sum of squares | 47 mrad | √(306 + 1,764 + 8 + 81 + 16) = √2,175 |

- **Healthy start at the zero place:** half the play and noise, 17.5 + 4 = **21 mrad**. At another place add the sensor and motor-side terms: 21.5 + 42 + 2.8 = up to 66 mrad. **That is on the 65 mrad limit.** So the healthy starts must include the worst places.
- **Where the 33 mrad comes from:** a healthy fit should read below 58, clear of the "cannot tell" band. 58 − 17.5 − 4 − 2.8 = 33.7.
- **Where the 19 mrad comes from:** a loaded joint adds gear twist, 21.4 mrad. 65 − 17.5 − 21.4 − 4 − 2.8 = 19.3. This has no spare margin.
- The slip sums below keep the full 42 mrad, which is the cautious side.
- **Healthy memory change:** all the play plus noise, 35 + 4 = **39 mrad** against 100. The angle is nearly the same twice, so the sensor error cancels.
- **24° slip, memory:** 419 − 35 − 42 − 9 − 4 = **at least 329 mrad**. More than three times the limit.
- **24° slip, fit:** 0 ± 75 mrad. It can be refused here too. That is a refusal for the wrong reason, not a failure.
- **12° slip, fit:** 209 − 75 = **at least 134 mrad**. Twice the limit. Memory: 209 − 35 − 42 − 9 − 4 = **at least 119 mrad**, just clear of the band.
- **9° motor magnet slip, fit:** 10.5 + 21.5 = **at most 32 mrad** at the zero place. Always allowed.
- **8° slip:** 140 − 75 = 65 mrad. Could fall on either side, so it is not judged.
- **3° slip:** 52 ± 75 mrad. No prediction possible. On the robot this is 21 mm at the hand, and neither check promises to see it.

**Not in these sums, because the rig has no load:** gear twist, up to 21.4 mrad each way, and the brake's own movement. The brake maker allows for 5° of rotor turn while the brake builds up its friction ([mayr sheet on static brake tests](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), saved copy `brake_mayr_statictest_en.pdf`, p. 1). That is 87 / 15 = 5.8 mrad at the joint.

- **Fit check under load:** 17.5 play + 21.4 twist + 5.5 calibrated sensor + 2.8 motor side + 4 noise = **51 mrad** of 65. With an uncalibrated sensor of 42 it would be 88, so healthy starts would be refused. People then raise the limit or bypass the check. That is why calibration is a safety matter.
- **The brake's 5.8 mrad belongs to the memory check.** The rotor turns the motor magnet and, through the gear, the joint magnet, so the fit sum cancels it.
- **Memory check under load** has its own sum: up to 84 mrad of 100 ([SECOND](../angle/SECOND.md)).

## Pass, fail and "cannot tell"

Write these down before the first start. Do not change them afterwards.

**One reading:** its own error is about 7 mrad (noise 4, motor side 3). So a fit between 58 and 72, or a memory change between 93 and 107, is **cannot tell**. Repeat that start once. If it lands there again, it stays "cannot tell".

| | Rule |
|---|---|
| **PASS** | **All** of these: (1) all 9 whole-turn slips (24, −24, 48°) have **memory above 100**, whatever the fit says. (2) All 5 slips of 12° are refused by **both** checks. (3) All 20 healthy starts are allowed, four at each of the five places. (4) All 3 of case A are refused by memory. (5) All 3 of case C are allowed, with the pointer at −24°. (6) All 3 of case R are allowed, with the fit moved by about 10.5 mrad. (7) Both starts without a clean record are refused. (8) Step 18 agrees |
| **FAIL, dangerous** | One slip of 24, −24, 48 or 12° is allowed although the record was good. **Or** one of the 24, −24 or 48° slips is refused by the fit check alone. **Or** a start without a clean record is allowed |
| **FAIL, nuisance** | Two or more healthy starts are refused |
| **CANNOT TELL** | Anything else. Also: a frozen angle, sensor spread over 33 mrad, play over 35 mrad, step 18 does not agree, or a missing number |

- **Case C must be allowed by the sums.** If it is refused, you did not do what you think, or the sums are wrong. Its lesson is the pointer: **only the scale sees it.**
- **Case A must be refused.** The two sums cannot tell it from S24. A person reads the scale and decides.
- **Case R must be allowed too, and there even the pointer looks right.** It shows that these checks do not guard the motor magnet. A PASS includes this hole; it does not close it.

**What a pass is worth.** 20 healthy starts without a refusal still allow up to 14 in 100 refusals (1 − 0.05^(1/20), 95 %). Nine refused slips still allow 28 in 100. But the sum has no luck in it: 329 against 100 is a wide gap. A miss would come from a mistake in the procedure or the code, not from chance.

## Stop conditions

Supply off, lead out, meter below 1 V, then think:

- the supply stays at its 0.1 A limit for more than 2 seconds, or the voltage sags
- anything warms, smells or crackles
- the drive leaves mode 0, or reports a fault (the "motor not configured" note of step 6 does not count)
- a source is no longer active, or a number freezes while you push the pointer
- m changes by more than 0.003 while the input pin is in and the cup is at 0° (case R changes it on purpose)
- the pointer and j disagree by more than 5° with the slip disc at 0°
- you are tired, or not sure which hole the pin is in

## Making it safe before you touch the shafts or magnets

1. Supply output off.
2. Pull the supply lead **at the supply**.
3. Meter across the board's plus and minus: below 1 V.
4. Confirm by eye: no motor, no arm, no weight.

If any line is not true, do not touch.

## Afterwards: the same test with the real brake

Only after a PASS, and as its own day. Replace the input pin by the mayr size 80 brake **with its coil not connected**. This brake closes by springs when it has no current, so it needs no electricity here. Still no motor and no load.

- **Repeat** cases H1, H2, S24 and S12.
- **Expect** the healthy memory change to grow by up to 5.8 mrad, from 39 to about 45.
- **Leave out** cases A and C. They need an open brake, and so a powered coil.

A test under load belongs to the bench day, behind its guard, with nobody within reach. This page does not cover it.

## Findings used here

| Claim | Value | Source | Type | Confidence | Affects |
|---|---|---|---|---|---|
| The drive reports each sensor by itself | Registers 0x050 and 0x052 | moteus `docs/protocol/registers.md`; `fw/moteus_controller.cc:1130-1138` | Maker's specification, code reading | High that the registers exist. They can carry a frozen number, see the next row | STOPBOARD |
| **On a board with zero motor poles the reported angle probably freezes at its first reading** | Set-up returns early at `:684-688`, before it calculates the filter constants (`:784-837`). They stay 0 (`:1648-1652`), so the filter never moves the number (`:1286-1346`). `active_theta` stays true. With `pll_filter_hz` 0 each reading is copied straight through (`:1343-1344`) | moteus `fw/motor_position.h`; the [manual](https://github.com/mjbots/moteus/blob/main/docs/reference/configuration.md) confirms that 0 means no filter | Code reading, by the reviewer and again for this correction | Medium to high, not tried. The firmware on a bought board may differ from our copy | STOPBOARD: refuse a drive that reports "motor not configured" |
| A slipped motor magnet passes both checks | 9° at the shaft = 10.5 mrad of 65 | Sum above; 20 pole pairs from `independent/commercial/joint/outside/PARTS.md:10` | Estimate | High, plain arithmetic | STOPBOARD, VIRTUALJOINT |
| The drive takes the nearer turn and gives no warning | Up to half a motor turn accepted | moteus `fw/motor_position.h:1501-1583` | Code reading | High | VIRTUALJOINT, STOPBOARD |
| An uncalibrated sensor can use up the fit limit | 42 of 65 mrad | AS5047P, PDF p. 9; sum above | Maker's specification, estimate | High for the sum, low that a real board is this bad | COMMISSIONING |
| A new kit gear may have more play than the angle report assumed | 35 against 30 mrad | [play](../gears/play.md), finding 1 | User report | Low to medium, one person | Angle report, finding 3: 41 becomes 46 mrad. The 100 limit still holds |

The MA600's own data sheet gives a smaller error. It carries a "proprietary" footer and our copy comes from a distributor. **No limit on this page rests on it.**

## What this test does not show

- **That the brake may open.** A slipped motor magnet passes both checks. A direction test of the motor, with the brake still closed, must come first. That test is not written yet.
- **Whether the stop board's program does the same.** You did the sums by hand or in a spreadsheet. Run these 52 lines through the real code later and compare.
- **Load.** No gear twist, no gravity, no ringing arm.
- **A slip while running.** Case W only shows what happens when such a slip is saved.
- **How often magnets slip.** We found no published figure.
- **A brake coil's magnetic field at the sensor.**
- **Safety.** A pass is one rig on one day. It protects nobody.

## Experiment card

| | |
|---|---|
| Question | Do the two sums refuse every whole-turn slip and allow every healthy start on real sensors and a real gear? |
| Why it matters | Today the simulated board accepts this slip on 16 of 16 machines. The hand is then 168 mm from where the robot thinks |
| Method | This page: 52 starts, no motor, no load |
| Expected by hand | 24° slip: fit near 0, memory at least 329 mrad. Healthy: fit 21 mrad at the zero place, memory 39 |
| Would change our minds | One 24° slip that the memory check misses, or two healthy starts refused |
| Load | Hardware, about $160 more after the noise test. The spreadsheet practice is free |
| Priority | 1 once a joint sensor is on the bench. Before that, the light simulation in the [angle report](../angle/REPORT.md), card A |

**Do this small one first:**

| | |
|---|---|
| Question | Does `filtered_value` freeze on a c1 with zero motor poles, and does `pll_filter_hz` 0 cure it? |
| Why it matters | This procedure and a stop board would both read that number |
| Method | Bare c1, no motor, after step 4. Watch `raw` and `filtered_value` of source 1 while pushing the pointer. Once with `pll_filter_hz` at its old value, once with 0 |
| Expected by hand | First run: only `raw` moves. Second run: both move |
| Would change our minds | `filtered_value` follows in the first run, or stands still in the second |
| Load | Hardware, a few minutes |
| Priority | 1, before any other step |

## What changed after the review

**Safety and trust**

- The page now says, at the top, in PASS and in "does not show", that **both checks miss a slipped motor magnet**. New case R shows it. A PASS no longer clears the brake to open.
- **Frozen angle:** two settings added, a freeze test in step 6, and "zero noise" or "zero play" now counts as a fault. This cure is untested.
- **Healthy starts** are now spread over five places, the two worst included, and cross the whole play.
- **PASS** must name the check that refused. Cases A, C and R are now part of it. A start allowed without a clean record is now a dangerous FAIL.
- First power without USB, a tested current limit, the 5 V wire check, the kit's motor and supply, swallowed magnets, waiting for "OK" after a save, and the "holes used" column.

**Numbers**

| Was | Now |
|---|---|
| Sensor spread limit 42 in one place, 38 in another | 33 mrad on this rig, 19 before a loaded joint |
| Step 9 without a tolerance | 0.0667 ± 0.008 |
| Loaded fit sum 44 mrad | 51 mrad, noise and motor side added |
| 49 starts | 52 starts |

**Where this page differs from the review:** the review puts the limit for a loaded joint at 13.5 mrad, not 19. It counts the brake's 5.8 mrad in the fit check. We do not, because that movement turns both sensors together and cancels. It also reads the old "5.5" as a mistyped 5.8. It is the calibrated sensor's error from the [angle report](../angle/REPORT.md).

## What a second person must check

- [ ] **The freeze.** Read `fw/motor_position.h` for the firmware actually on the board, then do the small experiment above. Nobody has tried it.
- [ ] **19 or 13.5 mrad.** Decide whether brake movement really cancels in the fit check. Settle this before any loaded joint; it does not affect this rig.
- [ ] **The sums.** Work through the practice table and the 33 mrad limit again without looking at our answers.
- [ ] **The direction test.** Confirm that it exists and passes before anyone opens a brake because of this page.
- [ ] **The wiring.** Compare the sensor cable, the aux2 pin order and the 5 V pin with the parts in hand. Check whether the CAN circuit is isolated: we only searched the drawings for names.
- [ ] **The board.** No motor attached, terminals insulated, the 12 V supply limited to 0.1 A, and not the kit's supply.
- [ ] **Unverified values:** the c1's idle current at 12 V, the field of the input magnet, the MA600 board's price at the maker, and the 2-second rule, which is our choice.
- [ ] **The parts we make.** Holes at 0° and 9° in the cup and seven in the slip disc: measure the angles before use.
