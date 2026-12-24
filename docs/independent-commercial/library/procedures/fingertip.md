# Bench procedure: does the padded fingertip button tell the truth?

**Not yet approved for use: desk study, never carried out.** A second person must first check the [list at the end](#what-a-second-person-must-check).

*2026-12-23, repaired the same day after a [safety review](fingertip-REVIEW.md). Nothing was bought, built or measured. Every expected reading is a hand sum. Limits marked "ours" are our choice.*

**Load one Honeywell FSS005 button with small known weights, first bare, then under the real fingertip skin. No motor is used anywhere.** If one touch can be wrong by more than about 13 mN, this sensor, zeroed this way, is not good enough for our gentlest finger jobs. A better motor drive would not repair that.

**The most likely trouble is the difference between loading and unloading.** The FSS005 sheet gives no figure for it. Sheets for sister buttons do. Scaled to ours, they give 5 to 29 mN after a 1 N squeeze as typical values, and 118 mN at worst. Our "Touch" job allows 4.9 mN for the whole finger.

**This bench can reject the button for one-gram touches more easily than it can approve it.** Placing a weight by hand is itself uncertain by a few mN.

## Terms

- **mN**: a thousandth of a newton. One gram of weight presses with 9.81 mN.
- **Zero**: the reading with nothing touching.
- **Noise**: fast jitter. **Wander**: slow movement of the reading.
- **Creep**: a reading that keeps moving under a steady weight.
- **Hysteresis**: a different reading at the same weight on the way up and on the way down.
- **Bridge**: four resistors in a square, inside the button. Force unbalances them and gives a few millivolts.
- **Gain**: how many microvolts (µV) the button gives per mN.
- **Converter**: the chip that turns millivolts into numbers.
- **SPS**: readings per second.
- **Dummy bridge**: four ordinary resistors that stand in for the button.

## What it decides

Our finger simulation gave the sensor ±2 mN of zero error, 2 mN of noise and no hysteresis or creep ([sensing report](../sensing/REPORT.md), finding 1). This test replaces those guesses.

| Result with the real skin | What to do next |
|---|---|
| Sensor alone passes Touch and Fragile | Put the measured errors in the finger model. Only that model can give the final pass |
| Sensor alone passes Fragile, fails Touch | Keep "Fragile" (100 ± 10 mN). Drop one-gram jobs, or test zeroing just before each touch |
| Bare button good, skin bad | Redesign the pad, not the electronics |
| Bare button fails Fragile | Try another sensor, or accept force to 0.1–0.2 N |

Rerun the finger simulation with the measured errors before changing any purchase.

## Safety

This is a low-energy test. The button runs from 3.3 V and under 1 mA, and the weights total 210 g. **The soldering iron is the one real burn and fire risk.**

1. **No motor, drive or battery pack may be connected or powered on this bench.** Part 8 moves the sensor by hand, on a wooden stick.
2. **One USB cable is the only supply.** Connect no bench supply and no second USB cable.
3. **Soldering.** Use an iron with a set temperature, in a stand. Wear glasses. Work in moving air. Keep paper, foam and thread away. Wash your hands afterwards. Unplug the iron before you leave it, and before any test starts.
4. **Water.** Use hand-warm tap water, 45 °C at most, in closed jars that are dry outside. Stand them in a tray, away from the electronics.
5. Clamp the stand so that it cannot tip. Keep the hanging cup no more than 5 mm above its tray.
6. **To make it safe:** pull the USB plug, raise the tray under the cup, take the weights out, then touch the rig.
7. Honeywell says not to use the button where its failure could injure someone (sheet p. 4). This test does not change that.

**The part is easier to hurt than you are.** It may be damaged above 15 N (sheet p. 2, Table 1, note 10). That is a firm push with a finger, so never press it by hand. A tiny drop is enough:

- Stiffness: 5 N ÷ 26 µm = 192,000 N/m.
- Energy stored at 15 N: 15² ÷ (2 × 192,000) = 0.59 mJ.
- A 100 g weight carries that after falling 0.00059 ÷ (0.1 × 9.81) = 0.0006 m, or **0.6 mm**. A 10 g weight needs 6 mm.

These sums treat the contact as rigid. A real one is softer, by an unknown amount. Lower every weight. Never drop one.

## Parts and instruments

| Item | Needed accuracy | Price seen, 2026-12 |
|---|---|---|
| Two Honeywell FSS005WNSB buttons, 5 N: one to test, one spare | the part under test | $100.50 each; $82.07 is the cheapest seen, for the FSS005WNGR (s) |
| ADS1220 converter board, Olimex BB-ADS1220 | under 1 mN; gives about 0.02 mN | [€14.95](https://www.olimex.com/Products/Breadboarding/BB-ADS1220/) |
| NUCLEO-G431KB, the planned helper board | reads the converter, sends lines to a computer | $17.81 (s) |
| Weights 1 to 100 g, class M1 (1, 2, 2, 5, 10, 20, 20, 50, 100 g) | 2 mg at 10 g, 5 mg at 100 g | £32.20 before tax, RS PRO (s) |
| Pocket scale, 200 g in 0.01 g steps | 0.02 g, to weigh the pad, the cup and the light rig | $31.35 (s) |
| Multimeter | 1% on ohms, 1 mV on volts | $35, our [MEASURE](../../MEASURE.md) estimate |
| Soldering iron with a set temperature, stand, flux, scrap to practise on | holds 260 °C | $80, MEASURE estimate |
| Four 4.7 kΩ and one 1 MΩ resistors, 1% | 1% | not priced |
| Small carrier board for the button, two 4-pin plugs and one socket | the button's legs must fit it; unverified | not priced |
| Small thermometer, 0.1 °C steps | 0.5 °C | not priced |
| The real fingertip skin, or a silicone offcut | same rubber and thickness as planned | about $6 for a 50A strip (s) |
| Foam box, wood strip and stand, clamp, thread, paper cups, stiff card, tray, four wooden wedges, screw, two jars, tweezers | — | about $15, estimate |

(s) = seen in a search summary only. Check it before buying. Buying needs the owner's written yes.

Weight limits: [OIML R 111-1](https://www.oiml.org/en/files/pdf_r/r111-1-e04.pdf), Table 1, p. 13.

**Two choices explained**

- **ADS1220, not the cheaper NAU7802.** The copy of the NAU7802 sheet we hold is marked confidential, so we use nothing from it.
- **FSS, not FSG.** The FSG is the same family with wire legs and is easier to solder ([sheet](https://docs.rs-online.com/63a5/A700000015857014.pdf)). It is taller and bends 31 µm instead of 26. Test the part that will go in the finger.

## Build the load stand

**Hang the weight below the button.** A stack of weights on a ball topples. A cup that hangs low under it pulls the bar level.

**The danger is a tilted bar.** The ball stands only 0.375 ± 0.10 mm above the body (sheet p. 3, Fig. 2). If the bar rests on the body or rubs the wood, part of the weight misses the ball. That looks exactly like a bad sensor.

1. **Mount the button on the carrier board.** Use no liquid glue: it can enter a vent or reach the ball. Use no soft tape: it creeps.
2. Look for a small vent hole under the body. If there is one, drill the carrier board beneath it. An older sheet for this family says a blocked vent can make the output unstable ([FSG/FSL sheet](https://led.det.polito.it/datasheet/Sensori/ForceSensors.pdf), p. 61). For the FSS this is unverified.
3. **Make the strip narrow: at most 15 mm wide within 60 mm of the button.** Fix the carrier board on it, ball up. Clamp the strip to a stand so that its end sticks out with free space below.
4. **Make the bar from stiff card or thin sheet, 30 mm long.** Give it one flat contact face, 10 × 10 mm, in the middle. Bend both ends down so that the thread holes sit about 5 mm lower than the contact face. Low holes stop the bar from rolling over.
5. **Tie one thread to each end and join both at one point, 60 mm below the bar.** Hang the paper cup from that point. The bar then hangs like a pendulum and levels itself.
6. Lay the bar across the short side of the button. Centre the face on the ball within 1 mm.
7. Keep solder joints and wires clear of the bar.
8. Weigh the bar, threads and cup together. Aim for under 10 g.
9. Put the tray 5 mm under the cup, on two wedges that slide on each other. Sliding them raises or lowers the tray slowly.
10. **Make a fork:** two card arms on a second pair of wedges, one under each end of the bar. Raised, it lifts the bar off the ball and carries everything. Lowered, it sets the bar down gently.

**Sums for steps 3 to 6**

- Thread clearance: 14 mm below the bar the threads have moved in to 15 × (1 − 14 ÷ 60) = 11.5 mm from the centre. The strip's edge is at 7.5 mm. The gap is 4 mm.
- Tilt from a 1 mm centring error: 1 ÷ 60 = 0.017, or 1.0 degree.
- Tilt that touches the body: with the lowest ball, 0.275 mm. Across the short side, 0.275 ÷ 2.8 gives 5.6 degrees. Along the long side, 0.275 ÷ 4.55 gives 3.5 degrees. The body size, 9.1 × 5.6 mm, is from [FORCESENSOR](../../topics/FORCESENSOR.md).

**Check the rig every time you refit the bar**

1. Slide thin paper between bar and body, from all four sides. It must pass up to the ball.
2. Load 100 g. Look for a gap between each thread and the wood.
3. Slide paper under the cup at 100 g and at 200 g. Threads stretch, and a cup that touches the tray reads low.
4. Turn the bar end for end and load 100 g again. The two readings must agree within 1% (ours).

**The box.** Stand the whole rig inside the foam box, cup and tray included. Cut two hand holes in the front and hang cloth over them. Put the button, the converter and the thermometer side by side. After opening the box, wait 10 minutes. After using the hand holes, wait for the time named in the step.

**Use weights, not a clamp.** Honeywell says to judge these sensors with dead weight or a yielding force. Under a rigid clamp the output falls as rubber seals inside relax (same older sheet, p. 61).

### Three ways to load it

| Name | What touches the ball | What it tells you | Parts to run |
|---|---|---|---|
| **B**, bare | The flat face of the bar | The button alone | 2 to 8 |
| **S**, skin | The real skin, fixed to the finger body around the button. The bar's face presses on the skin | What the robot will feel | 2 to 8, then 9 if wanted |
| **C**, cap | A pad glued under the bar's face, with a small stiff disc under the pad. The disc touches only the ball | Whether soft rubber matters when all force goes through the ball | 2, 4 and 5 only |

**Never turn C over or slide it.** Its pad is not held to the button and would fall off.

**Why C and S can differ.** In C the weight can only reach the bench through the ball, so in theory the pad's creep cannot change the reading. In S part of the force goes around the button through the skin. That part changes as the rubber relaxes. So S may read low, creep and show hysteresis even with a perfect button.

**Use the same 10 × 10 mm face everywhere.** The skin shares force by area, so another face gives another answer.

### The light rig, for first touches

A touch must start from nothing, so the heavy cup cannot be used. Make a second bar of the same shape from card, with thread and a scrap of paper cup. Trim it until the whole rig weighs **1.00 ± 0.02 g**. The rig is then the one-gram weight. Add 1 g for 2 g, 2 + 2 g for 5 g, and 5 + 2 + 2 g for 10 g.

If you cannot get down to 1 g, write "not tested" for the 1 g row. Do not guess it from the others.

## Wiring

**Everything runs from the NUCLEO's 3.3 V pin.** That keeps the current under the limit for every allowed button and leaves no second supply to go wrong.

| From | To | Source |
|---|---|---|
| Button pin 1, supply + | 3.3 V, and the converter's AVDD | FSS sheet p. 3, Fig. 1 |
| Button pin 2, output + | AIN1 | same; ADS1220 sheet p. 62, Fig. 9-11 |
| Button pin 4, output − | AIN2 | same |
| Button pin 3, ground | Ground | same |
| Converter AVSS, **and** converter ground (DGND) | Ground, with two separate wires | see below |
| Converter DVDD | 3.3 V | allowed 2.3 to 5.5 V, ADS1220 sheet, recommended conditions |
| 3.3 V and ground | NUCLEO CN3 pin 14 (3V3) and CN3 pin 2 (GND) | [UM2397](https://www.st.com/resource/en/user_manual/um2397-stm32g4-nucleo32-board-mb1430-stmicroelectronics.pdf) Rev 2, Table 11, p. 22 |
| Converter SCLK | CN3 pin 15 (D13) | same |
| Converter DOUT/DRDY | CN4 pin 15 (D12) | same |
| Converter DIN | CN4 pin 14 (D11) | same |
| Converter CS | CN4 pin 13 (D10) | same |

- **Do not use CN3 pin 4: it is 5 V.** Do not use CN3 pin 13 either. It is called AVDD, but it belongs to the NUCLEO.
- The converter board joins AVSS and ground only through a capacitor, as we read its [schematic file](https://github.com/OLIMEX/BB-ADS1220/tree/master/HARDWARE/BB-ADS1220_Rev.A). So both need a wire. Its pin order is unverified: read it from the printed board and check with the multimeter.
- Put the 4-pin plug between the button and the converter. The dummy bridge gets the same plug.
- Use thin, flexible wire. **Fix the converter board on the strip**, so that no wire between it and the button can move.
- Never tie pin 2 or pin 4 to ground or supply (FSS sheet p. 3).

### Soldering without cooking the button

The sheet allows 10 s at 260 °C, and no more (p. 3, Table 3). Many irons run hotter than that.

1. Solder all wires to the carrier board and plugs first, without the button.
2. Practise on scrap until a joint takes under 3 s.
3. **Set the iron to 260 °C at most.** If your solder will not flow at that setting, stop and choose a solder that melts lower.
4. Solder the button last. Take at most 2.5 s per leg, so that four legs stay within 10 s. Let it cool for a minute between legs.
5. Do not lean on the ball.

Sister sheets allow 315 °C for a few seconds. They cover other parts, so they are no permission for ours.

### Converter settings

From the ADS1220 sheet, pp. 43–45: input 0011b (AIN1 minus AIN2), gain 100b (16), reference 11b (the analog supply). Using the supply as reference cancels slow supply changes.

**Does it fit?**

- The button gives 7.2 mV per volt per newton. At 3.3 V that is 23.8 mV per newton, or **23.8 µV per mN**.
- Largest signal: 7.8 × 3.3 × 5 = 129 mV at 5 N, plus 30 × 0.33 = 10 mV of zero error. That is 139 mV.
- Converter range at gain 16: (3.3 − 0.4) ÷ 16 = 181 mV (sheet p. 6, note 2). It fits.
- The input sits near 1.65 V. Equations 12 to 14 allow 0.2 + 8 × 0.139 = 1.31 V up to 3.3 − 1.31 = 1.99 V. It fits.
- Current: 3.3 V ÷ 4.0 kΩ = 0.83 mA at most. The limit is 1.2 mA (FSS sheet p. 3, Fig. 1).
- **3.3 V is the lowest supply the FSS sheet covers** (p. 2, Table 1). A board that gives 3.25 V is slightly outside it. Write the measured value down. The weights still give the true gain at that voltage.

**The program is not written.** It needs two modes, 20 and 1,000 SPS. Each line holds time, reading in µV and chip temperature. It should save raw readings, show the live value, and never subtract the zero.

## Checks before power

1. **Compare every wire with the sheet's drawing, by eye.** Mark pin 1 on the board.
2. **Button unplugged from the converter. Measure all six pairs of pins.** Pins 1 to 3, and pins 2 to 4, must each read 4.0 to 6.0 kΩ (sheet p. 2). In an equal bridge the other four pairs read about three quarters of that. If one of those four reads highest, a wire is on the wrong pin.
3. This check cannot see the supply pair swapped with the output pair, or plus swapped with minus. Whether that harms the button is unverified. Step 1 is the only guard.
4. USB unplugged: check that 3.3 V to ground is not shorted, and that AVSS and DGND both reach ground.
5. Plug in USB with neither button nor dummy. Measure 3.2 to 3.4 V (ours) at the converter's AVDD and DVDD.
6. **Work out measured volts ÷ measured kΩ for pins 1 to 3. It must be 1.2 mA or less.** Example: 3.4 ÷ 4.0 = 0.85 mA.
7. Table 1 of the FSS sheet allows 12.5 V, while Fig. 1 allows 6 V. Obey the lower one if you ever change the supply.

### Prove the wiring and the program with the dummy bridge

Do this before the real button is ever powered.

1. Solder the four 4.7 kΩ resistors in a square on a 4-pin plug. Pins 1 and 3 are opposite corners. So are pins 2 and 4.
2. Plug it in. Pins 2 and 4 must both sit near half the supply. Resistors of 1% can give a zero of up to about 33 mV here.
3. Add the 1 MΩ resistor across the arm between pins 1 and 2. The reading must rise by **3.87 mV**, within 3%. By hand: 4.7 kΩ beside 1 MΩ is 4.678 kΩ. Then 3.3 × (4.700 ÷ 9.378 − 0.5) = 3.87 mV. If it falls instead, two wires are swapped.
4. Record 60 s at 1,000 SPS. The jitter includes the wiring, unlike the shorted input of Part 1.
5. **Do not judge slow wander with the dummy.** Ordinary resistors may drift differently by 100 parts per million per °C (general knowledge, unverified). That is 0.825 V × 0.0001 = 82 µV per °C, which looks like 3.5 mN.

### Connect the button

Unplug USB, swap the dummy for the button, plug in. Pins 2 and 4 must both be near 1.65 V, and within 10 mV of each other. Lower the empty cup. The reading must rise.

**Stop and unplug if** anything gets warm, either output is below 1.4 V or above 1.9 V, the reading falls when loaded, or it does not move.

## Order of work

1. Dummy bridge.
2. Setup B, Parts 1 to 6. **If B fails Fragile, stop there.** The skin cannot repair the button.
3. B, Parts 7 and 8.
4. Setup S. Then C, if S is worse than B and you want to know why.
5. Part 9 last of all, if at all.

Allow a day for each setup. Building is not included.

## Steps

### How to add and remove a weight

1. **Adding.** Raise the tray until it just touches the cup. The live reading must not fall by more than 1 g worth, about 0.23 mV. Set the weight in the cup with tweezers. Lower the tray slowly. Slide paper under the cup.
2. **Removing.** Lift the weight straight out with tweezers. Do not raise the tray: that would unload the ball further.
3. If the reading jumps up by more than the weight should give, write it down and restart that ladder.

### Part 1. The converter alone

1. Set the input to 1110b. This shorts it inside the chip (sheet p. 43).
2. Record 60 s at 1,000 SPS and 10 minutes at 20 SPS.
3. Expected: 3 µV RMS at 1,000 SPS and 0.35 µV at 20 SPS (sheet p. 16, Table 7-1, at 3.3 V). That is **0.12 and 0.015 mN**.
4. Over 20 µV of wander here means a converter or supply fault. Fix it before going on.
5. **This says nothing about the button's wires.** They are disconnected inside the chip. Only the dummy bridge tests those.

### Part 2. Warm-up, noise and zero wander

1. Lift the bar off with the fork. Close the box. Wait 30 minutes with the power on.
2. Record 60 s at 1,000 SPS. Work out the RMS jitter inside each 1 s piece.
3. Record 10 minutes at 20 SPS. Average each second. For each minute, note highest minus lowest.
4. Write down the chip temperature and the thermometer at start and end. The chip is good to ±0.5 °C (sheet, temperature sensor table).

### Part 3. Light touches from nothing

**This is the test closest to the real job.** Do it in B and S.

1. Fit the light rig, held up by the fork. Record 10 s of zero.
2. Lower the fork until the bar rests on the ball or skin. Wait 10 s. Record 5 s.
3. Raise the fork. Record 10 s of zero.
4. Do this ten times at 1 g. Repeat at 2, 5 and 10 g.
5. For each touch, take the loaded reading minus the zero just before it. **Keep all ten errors, not only their average.**

### Part 4. Up and down

1. Fit the heavy rig. Lower the empty cup and record its reading. This is the start of the ladder.
2. Add 10, 20, 20, 50 and 100 g, in that order. The totals are 10, 30, 50, 100 and 200 g.
3. Wait 20 s after each. Use the average of the last 5 s. Write down the time.
4. Remove the same weights in reverse order. Every total now has the same pieces on the way up and down, so errors in the weights cancel.
5. Do ten full ladders. At each total, take **down minus up** for each ladder.
6. Do one more ladder with 40 s waits. "Down" readings come minutes after "up" ones, so creep hides inside the gap. If the slow ladder's gap differs by more than 3 mN (ours), report the two as mixed.

### Part 5. Ten-minute hold

1. Start with the empty cup hanging for 2 minutes. Add 100 g.
2. Record 10 minutes. Note the reading at 1, 10, 60 and 600 s.
3. Lift the 100 g out. Record 10 minutes. Note 2, 10, 60 and 600 s, compared with the empty cup before.
4. Do this three times. Keep the worst.

### Part 6. One gram on top of a grip

1. Load 200 g and wait 10 minutes.
2. Add 1 g, wait 5 s, remove it, wait 5 s. Do this 20 times.
3. This is easier than our simulated job, which adds one gram to 4.5 N. If you own more small weights, repeat at 450 g. **Keep the total, cup included, below 500 g**, the button's 5 N range.

### Part 7. Ten degrees warmer

1. Record zero and 100 g at room temperature.
2. Put the closed jars of hand-warm water in the box. Do not let them touch the stand.
3. When the thermometer **beside the button** reads 10 °C more and has been steady for 20 minutes, repeat step 1. The chip's own sensor is only a cross-check.
4. If 10 °C cannot be reached, use what you get and scale the result.

### Part 8. Turning and moving, by hand. B and S only

**Take the strip off its stand. Take off the bar and cup. No motor is involved.** The converter rides on the strip. Tie the cable to the strip and leave it a loose loop.

1. For S, weigh the loose pad before it is fitted. Call it m.
2. Hold the strip with the button up for 10 s, then down for 10 s. Repeat five times.
3. Draw two marks 100 mm apart. Lay the strip on its side, so that the ball points along the line between the marks. Slide it from mark to mark and back, once a second, to a metronome. Do not strike anything with the button. Record 30 s at 1,000 SPS. Repeat at twice a second.
4. Unplug USB, fit the dummy bridge, and repeat one run. What you still see is the wiring, not the button.

### Part 9. Optional: a fixed squeeze. S only

**Never do this on the bare button.** The bare ball moves only 26 µm at 5 N. At 15 N that is about 78 µm, if it stays linear. An M4 screw moves 0.7 mm per turn (general knowledge), so 40 degrees of turn could ruin it.

A finger that holds its position squeezes differently from a hanging weight: the object cannot follow as the pad relaxes.

1. Finish every other part first. Have the spare button in hand.
2. Put the whole strip on the pocket scale. Zero the scale. Fix a 10 × 10 mm flat foot on the screw.
3. **One person watches the live button reading and the scale. The screw moves at most 1/16 turn at a time, with a 5 s wait.**
4. Stop turning at 100 g. **Turn back at once at 150 g on the scale, or if the button reads over 35 mV above zero.** That is 1.5 N by the gain of B.
5. Write down the scale and the button every minute for 10 minutes.
6. Both should fall together. If only the button falls, the sensor is wrong. If both fall, the grip really is getting weaker.

## Expected readings, and a table to fill in

Reading above the starting point = grams × 9.807 mN × 23.76 µV, at 3.3 V. The starting point is zero in Part 3 and the empty cup in Part 4. The button's own gain may differ by ±8% (6.6 to 7.8, sheet p. 2).

| Weight added | Force | Expected, mV | ±8% | B | S | C |
|---:|---:|---:|---:|---|---|---|
| 1 g | 9.8 mN | 0.233 | 0.214–0.252 | | | — |
| 2 g | 19.6 mN | 0.466 | 0.427–0.505 | | | — |
| 5 g | 49.0 mN | 1.17 | 1.07–1.26 | | | — |
| 10 g | 98.1 mN | 2.33 | 2.14–2.52 | | | |
| 30 g | 294 mN | 6.99 | 6.41–7.57 | | | |
| 50 g | 490 mN | 11.7 | 10.7–12.6 | | | |
| 100 g | 981 mN | 23.3 | 21.4–25.2 | | | |
| 200 g | 1,961 mN | 46.6 | 42.7–50.5 | | | |

### Turn readings into force

**Gain = (reading with 100 g − reading with the empty cup) ÷ 981 mN.** Use the average of the ten "up" readings. Forgetting the empty cup and the zero could make it wrong by half: (10 + 2.3) ÷ 23.3 = 53%.

| Setup | Reading at 100 g | Reading, empty cup | Difference ÷ 981 mN = gain |
|---|---|---|---|
| Expected | 23.3 mV above the cup | up to 10 mV zero, plus 2.3 mV for a 10 g cup | 23.8 µV per mN |
| B | | | |
| S | | | |
| C | | | |

- **Judge each setup with its own gain.** If the skin carries half the force, the gain of B would make every error in S look half its size. That could pass a bad sensor.
- Use B's gain for one thing only: **the gain in S ÷ the gain in B.** A result of 0.8 means that 20% of the force goes around the button.

| Quantity | Expected by hand | B | S | C |
|---|---|---|---|---|
| Jitter in 1 s, 1,000 SPS | 0.12 mN from the converter. Button: unpublished | | | |
| Worst zero wander in 1 minute | Unpublished | | | |
| **Worst of ten touches, 1 g** | Unpublished | | | — |
| Worst of ten touches, 2 g and 5 g | Unpublished | | | — |
| **Worst of ten touches, 10 g** | Unpublished; see "Spread" below | | | — |
| **Worst down minus up at 10 g** | 10 to 59 mN after 200 g, typical; up to 235 mN | | | |
| Spread of ten 10 g readings, going up | ±10 mN typical; sisters suggest ±100 mN | | | |
| Creep, 1 s to 60 s, at 100 g, worst of three | Unpublished | | | |
| **Worst zero left 2 s after 100 g comes off** | Unpublished | | | |
| One-gram step, worst of 20 | 9.8 mN is the true step | | | |
| Zero shift for 10 °C | 2.8 mN typical; a sister suggests 9 mN | | | |
| Gain shift for 10 °C | 2% typical, so 20 mN at 1 N | | | |
| Turning over | 2 × m × 9.81: 6.5 mN for a 0.33 g pad | | | — |
| Sliding, 1 per second, peak | m × 1.97: 0.7 mN for 0.33 g | | | — |
| Sliding, 2 per second, peak | m × 7.9: 2.6 mN for 0.33 g | | | — |

**Where these come from.** The sister figures are for other products. They widen what to expect. They do not predict our button.

- **Up and down.** One sister sheet gives ±0.5% of full load, typical (FSS-SMT, Table 2: [copy](https://www.rgbautomatyka.pl/pl/p/file/1025/FSS1500NGT__HONEYWELL_3_1_2.pdf)). An older one gives 45 g typical and 180 g at most, on 1,500 g (FSG15N1A, FSG/FSL sheet p. 62). That is 3% typical and 12% at most. If the gap scales with the largest weight, 200 g gives 1,961 × 0.005 = 10 mN, 1,961 × 0.03 = 59 mN, or 1,961 × 0.12 = 235 mN. After 100 g it is 5, 29 or 118 mN. That scaling is our assumption.
- **Spread.** The FSS sheet gives 0.2% of 5 N, typical, always approached from the same side (p. 2, note 9). That is 10 mN. The older 500 g sister gives ±10 g at 300 g, or ±98 mN (FSL05N2C, FSG/FSL sheet p. 63). The FSS-SMT gives ±1.5 mV at 2.9 N. At 12.2 mV per newton that is ±123 mN.
- **Heat.** Zero shifts 0.5 mV per 25 °C at 10 V, where the button gives 72 µV per mN. So 500 ÷ 72 = 6.9 mN, or 2.8 mN per 10 °C. This is typical, and no maximum is published. The 500 g sister gives 0.5 mV over about 15 °C at 5 V. At our button's 36 µV per mN for that supply, it is 14 mN, or 9 mN per 10 °C. Gain shifts 5% per 25 °C, typical.
- **Pad mass.** 10 × 10 × 3 mm at an assumed 1.1 g/cm³ is 0.33 g. Weigh yours.
- **Sliding.** Peak acceleration is 0.05 m × (2π × rate)²: 1.97 m/s² at one per second, 7.9 at two.

Others saw far more when moving. A 15 N sister button in a moving gripper scattered by 0.05 N and peaked at 0.5 to 0.6 N while touching nothing. Swinging levers pressed on those buttons ([report](../sensing/REPORT.md), finding 2).

## Uncertainty

**Judge single readings, because a robot gets one touch, not an average of ten.** So the uncertainty must be for a single reading too.

| One result | Sum | Doubled, for about 95% confidence |
|---|---|---:|
| One touch in Part 3 (one placing) | 1.0 mN | ±2.0 mN |
| One "down minus up" (two placings) | 1.0 × √2 = 1.4 mN | **±2.8 mN** |
| Average gap of ten ladders, for comparing setups only | root of 0.45² + 0.14² + 0.10² + 0.02² = 0.48 mN | ±1.0 mN |
| Zero wander, and zero left over | converter 0.02 mN; 0.14 mN if the button moves by 0.5 °C | ±0.3 mN |

- **The 1.0 mN per placing is a guess.** The four parts of 0.48 mN are placing, zero drift and gain drift over 0.5 °C, and the converter.
- After setup B, work out the standard deviation of its ten touches at 10 g. If it is more than 1.0 mN, use it instead, and widen the "cannot tell" bands to match. Never narrow them from one day's data.
- If that figure is over 3 mN in B, stop. Either the rig or the button is too rough to judge a skin.
- Absolute force is less certain. Weights add 0.02%. Local gravity may differ from 9.807 by up to about 0.3% (from general knowledge, not looked up). That is 3 mN at 1 N.

## Pass, fail and "cannot tell"

**Judge setup S, with the gain of S.** Judge B the same way, only to decide whether to go on.

**Add the errors.** They can happen together: a robot may use a zero that is a minute old, just after letting go of a grip.

- **Touch score** = worst of ten touches at 1 g + worst zero wander in 1 minute + worst zero left 2 s after 100 g.
- **Fragile score** = the larger of (worst of ten touches at 10 g) and (worst single down minus up at 10 g) + the same wander + the same leftover zero.

Take every part without its sign. The sum may count some creep twice, so it is on the strict side.

| Sensor alone | Pass | Cannot tell | Fail |
|---|---|---|---|
| Touch, limit 4.9 mN | up to 2.1 mN | 2.1 to 7.7 mN | over 7.7 mN |
| Fragile, limit 10 mN | up to 7.2 mN | 7.2 to 12.8 mN | over 12.8 mN |

The bands are the limit ± 2.8 mN.

- **"Pass" here means the sensor alone, not the finger.** The limits are for the whole finger, sensor and drive together. Our model checks the lowest and highest true force against them (`independent/commercial/studies/fingers/model.py`, lines 122 to 131). A sensor error of 2.1 mN leaves 2.8 mN of the Touch limit for the drive. Only the finger model, with these measured errors, gives the final pass.
- **Also write down the touch part alone.** That is the error if the robot zeroes just before contact. If the total fails and this part passes, re-zeroing is worth its own test.
- If the 1 g row says "not tested", Touch is "cannot tell".

**Five further marks.** The one-gram and creep limits come from our finger model, 2.5 and 20 mN. The rest are ours.

| Quantity | Pass | Cannot tell | Fail |
|---|---|---|---|
| Jitter in 1 s, RMS | up to 2 mN, as in our model | 2 to 5 mN | over 5 mN |
| One-gram step, worst of 20, error from 9.8 mN | up to 0.5 mN | 0.5 to 4.5 mN | over 4.5 mN |
| Creep from 1 to 60 s at 100 g, worst of three (our "Hold" job) | up to 19 mN | 19 to 21 mN | over 21 mN |
| Gain in S ÷ gain in B | 0.95 to 1.05 | 0.8 to 0.95 | below 0.8, or changing by over 5% between ladders |
| Peak while sliding | up to 5 mN | 5 to 50 mN: zero only while still | over 50 mN: no light touch while moving |

A gain ratio above 1.05 points to a rig fault in B, such as a bar resting on the body. Repeat the rig check.

**A pass allows only "this button, in this pad, was good enough on this bench".** It does not show that a finger can hold that force.

**If you cannot tell:** do ten more touches and ladders once, and keep the worst of all twenty. More readings cannot shrink a worst case. If it stays unclear, do not count the job as proven.

**If only the up-and-down gap fails:** repeat Part 4 with 50 g as the largest total. A gap that shrinks with the largest weight means light grips are still usable.

## Stop conditions

- The total, cup included, reaches 500 g, or anything is dropped on the button. Repeat Part 2 and one ladder. **Replace the button if its zero has moved by more than 10 mN (0.24 mV) after correcting for temperature, or its gain by more than 5%** (ours).
- Zero reads more than 10 mV from nothing, or drifts one way for over an hour.
- Room temperature changes by more than 2 °C during a part. Repeat that part.
- The solder joints or wires move when the cup swings.
- The bar touches the body, a thread touches the wood, or the cup touches the tray.
- You are about to connect a motor "just to see". That is another procedure.

## What this test does not cover

- Sideways force. One button cannot sense it, yet our simulated fingertip uses it to notice slip.
- Electrical noise from a motor drive beside the sensor.
- Zeroing just before each touch, as a robot might do.
- Wear, sweat, dirt, or months of use.
- Differences between buttons. One sample says nothing about the next.
- Loads from 2 N to 5 N.
- Speed. The sheet gives 0.1 ms typical and 0.5 ms at most for the button (p. 2). A soft pad's effect needs a separate test.

## Findings for other pages

| Claim and value | Source, type | Confidence | Affects |
|---|---|---|---|
| Up-and-down error is published for sister buttons, not for ours: ±0.5% of full load, and 45 g typical, 180 g at most, on 1,500 g | FSS-SMT sheet, Table 2; FSG/FSL sheet p. 62. Maker's specification | High for the sisters, low for scaling to the 5 N part | `sensing/REPORT.md` finding 1, `topics/FORCESENSOR.md` |
| Two sister buttons repeat only to about ±100 mN, ten times worse than the FSS sheet's typical ±10 mN | FSG/FSL sheet p. 63; FSS-SMT sheet, Table 2. Maker's specification | High for the sisters, low for ours | `sensing/REPORT.md` finding 1 |
| Rigid clamping makes the output fall as seals relax | FSG/FSL sheet p. 61. Maker's statement, older product | Medium | `topics/FINGERS.md`: steady holds |
| The FSS sheet contradicts itself: 12.5 V in Table 1, 6 V and 1.2 mA in Fig. 1 | FSS sheet pp. 2, 3. Maker's specification | High | `topics/FORCESENSOR.md`: supply choice |
| An ADS1220 reads this button from one 3.3 V supply at gain 16: 139 mV of 181 mV used, 0.83 mA at most | ADS1220 sheet p. 6 and equations 12 to 14; FSS sheet pp. 2, 3. Estimate from specifications | High for the sum; not built | `topics/FORCESENSOR.md`: its planned 2.8 V is below the sheet's 3.3 V minimum |
| A pad's own weight can use up the Touch limit when the hand turns over: 6.5 mN for 0.33 g | Our sum. Estimate | Medium; pad mass is assumed | `topics/FINGERS.md`: zero after turning, not only before contact |

**Not found:** any independent creep, hysteresis or slow-noise measurement of an FSS or FSG button, bare or padded. We ran three web searches on 2026-12-23 for the part names with creep, hysteresis, elastomer cover and fingertip. A Honeywell robotics note claims that creep does not matter for long-term readings, without data ([note](https://automation.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/campaigns/sensors-switches-for-warehouse-automatization/documents/sps-ast-force-robotics-application-note-008354-1-en.pdf), p. 3). That is a vendor claim.

## Experiment cards

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **1. Does the padded button tell the truth?** Every fine-force score rests on it | This page, after a second person's check | 5 to 29 mN gap after 1 N, typical | Touch score under 2.1 mN in S: Touch is realistic | Hardware, 1 |
| **2. Do the finger scores survive the measured errors?** The model has none of them | Put measured touch error, gap, creep and pad mass into the finger model | "Fragile" at or below 79%, seen earlier with 10 mN of zero error | A drive gap over 5 points | Heavy, 1, after card 1 |
| **3. Logging program.** Nothing can be recorded without it | Small NUCLEO program, checked with the shorted input and the dummy bridge | 0.35 µV RMS at 20 SPS; a 3.87 mV step with 1 MΩ | Over 3 µV, or a step off by over 3% | Light, 1 |
| **4. Does zeroing just before contact rescue Touch?** It removes old wander and leftover zero | Part 3, with zeros taken 0.1, 1 and 60 s before the touch, after a 100 g grip | Unknown: no creep figure is published | Touch part alone under 2.1 mN | Hardware, 2 |

## Sources opened

- Honeywell FSS Series sheet, 080809-2-EN, February 2013, pages 2 to 4: [maker's copy](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/force-sensors/fss-series/documents/sps-siot-force-sensors-fss-product-sheet-080809-2-en-ciid-50137.pdf) or [distributor copy](https://static.chipdip.ru/lib/506/DOC011506782.pdf). We read our saved copy.
- [Honeywell FSG instruction sheet](https://docs.rs-online.com/63a5/A700000015857014.pdf), 50090349 Rev. A.
- [Honeywell FS Series sheet, FSG and FSL](https://led.det.polito.it/datasheet/Sensori/ForceSensors.pdf), catalogue pages 61 to 63.
- [Honeywell FSS-SMT sheet](https://www.rgbautomatyka.pl/pl/p/file/1025/FSS1500NGT__HONEYWELL_3_1_2.pdf), distributor copy, Table 2.
- [TI ADS1220 sheet](https://www.ti.com/lit/ds/symlink/ads1220.pdf), SBAS501D. Pages 4 to 8, 16, 23, 43 to 45, 62.
- [ST UM2397](https://www.st.com/resource/en/user_manual/um2397-stm32g4-nucleo32-board-mb1430-stmicroelectronics.pdf), Rev 2, NUCLEO-G431KB manual. Table 11 and the power supply section.
- [Olimex BB-ADS1220 schematic file](https://github.com/OLIMEX/BB-ADS1220/tree/master/HARDWARE/BB-ADS1220_Rev.A), read as text. The pin order could not be confirmed.
- [OIML R 111-1](https://www.oiml.org/en/files/pdf_r/r111-1-e04.pdf), 2004, Table 1.
- Our finger model, `independent/commercial/studies/fingers/model.py`, lines 97 to 143.

BENCHDAY and MEASURE hold no test of this button, so this page adds one. We found no conflict with them.

## What changed in this repair

**All eight "must fix" points of the [review](fingertip-REVIEW.md) were accepted.**

1. The fixed squeeze (Part 9) is now for the skin only, in 1/16 turns, with a stop on both the scale and the button.
2. The iron has a limit of 260 °C and 2.5 s per leg. The button goes on last. Fire, fume and hand-washing rules were added.
3. Errors in S now use the gain of S.
4. The gain now subtracts the empty cup, and the sum is in the results table.
5. The verdict uses worst single readings, adds the errors, and is called "sensor alone".
6. First touches at 1 and 10 g now decide the verdict. A one-gram light rig makes them possible.
7. The strip is narrow, the threads meet at one point, and the bar's ends bend down. Four checks catch a bar that rubs.
8. Setup C is no longer turned over or slid.

**All 18 "should fix" points were taken up as well.** The main ones:

- One 3.3 V supply replaces 5 V. The readings table was worked out again for it.
- A dummy bridge now tests the wiring and program.
- Weights go on with a rising tray, and a fork sets the bar down.
- Sister buttons' worst figures and wider spreads are shown.
- A spare button is on the list.
- The opening claim is softer.

**Three things differ from the review, or go beyond it.**

- The review's thread fix alone would not stop the bar from rolling about its long side. The bent-down ends do that, by our reasoning.
- A tray that takes the whole load off between steps would spoil the up-and-down test. So the tray may take only one gram's worth.
- The NUCLEO pins were marked unverified. They are now read from ST's manual.

## What a second person must check

**None of these has been checked by anyone but the writer.**

1. **The bar.** Build it from card first. Does it hang level, clear the body and the wood, and land softly from the fork?
2. **The wiring table,** pin by pin, against the FSS, ADS1220 and UM2397 documents, and the printed names on the real converter board.
3. **The button's legs and vent.** Do the legs fit the carrier board? Is there a vent? Does the solder flow at 260 °C?
4. **The 3.3 V choice.** It is the lowest supply the FSS sheet covers, and the board's own tolerance was not looked up.
5. **The gain and score sums.** Work one made-up set of readings through to a verdict, by hand.
6. **The bands.** They rest on a guessed 1.0 mN per placing. Is adding the three errors too strict, or not strict enough?
7. **Part 9.** Is it worth risking a button at all?
8. **The program,** once it exists. It must pass the dummy bridge test before a button is connected.
