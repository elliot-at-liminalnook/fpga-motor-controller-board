# Motor winding and torque per ampere: a bench supply, a meter and a slow turn by hand are enough, with no drive and no arm

**Not yet approved for use: desk study, never carried out.**

2026-12-23. **Nothing was bought, powered or measured.** Every expected reading is a hand sum. Buying needs the owner's written yes.

**The short version**

1. **Resistance:** 5 A from a bench supply through two motor leads. The meter should show 240 mV if the data sheet is right. It should show 320 mV if a reading [stored by one user's drive](https://discourse.odriverobotics.com/t/high-torque-quasi-quasi-direct-drive-power-supply-questions/12819/8) is right and is all winding. That reading may include cable and transistors.
2. **Inductance:** a component meter across two leads. Expect about 19.8 µH.
3. **Torque per ampere:** turn the unpowered motor slowly by hand and record its voltage. Expect 0.083 N·m/A.
4. **Optional cross-check:** steady current presses a 100 mm bar on a kitchen scale. Expect 293 g more at 5 A than at 2 A.

**The motor never runs.** Steady current in two leads can only pull the rotor to a rest position, at most 9 degrees away. It can swing past and rock back, but it cannot keep turning.

**If this page is ever approved, part 1 is the one to do first.** It needs the supply, the meter and one known resistor.

**A bad result is a suspect set-up first and a bad motor second.** A misplaced clip can look exactly like a motor that fails. No "Fail" below counts until its extra checks are done.

## What it settles

| Number | Decision | Page it affects |
|---|---|---|
| Resistance | Does the 15:1 gear with this motor keep its bad-day heat margin? Settle this before a second motor is ordered | [LEGRATIO](../../topics/LEGRATIO.md), [PACKAGE](../../topics/PACKAGE.md) |
| Torque per ampere | The same margin. Later: is a wrong joint torque the motor's fault or the drive's? | [BENCHDAY](../../topics/BENCHDAY.md) |
| Inductance | Which number to give the drive for its current control. **It does not decide any purchase** | `joint/outside/data.py` |

- **Why not let the drive measure?** Its maker compared his own set-up tool with separate instruments. Resistance errors spread by 18 %, with 53 % at worst. Voltage-constant errors spread by 10 %, with 40 % at worst. His reference for resistance was the method of part 1 ([moteus author, 2025-04-24](https://blog-575.pages.dev/2025/04/24/improving-motor-constant-calibration-in-moteus), read through a page summariser).
- **This page says nothing about** torque lost at high current, heat, friction, the drive or the gear.

## Words

- **Phase:** one of the three windings. They meet at a hidden **star point**. Two leads always put two phases in line.
- **Torque per ampere (Kt):** here amperes are the peak of one phase. Both the motor's maker and moteus use this meaning.
- **Back-voltage:** the voltage a turning motor makes by itself. In an ideal motor it gives the same Kt.
- **Constant current:** the supply lowers its voltage until the set current flows.
- **Four-wire reading:** two wires carry the current and two others read the voltage. Losses in clips and cables then do not count.
- **Electrical cycle:** the back-voltage repeats 20 times per turn, because the motor has 20 pole pairs. One cycle is 18 degrees.

## What the maker says

[ODrive motor page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html), M8325s table, opened today: 24 mΩ and 9.9 µH, both from one phase to the star point; 0.083 N·m/A per peak ampere; 100 rpm per volt, peak between two leads; 20 pole pairs; temperature sensor of 10 kΩ with constant 3435. **No tolerance and no temperature are given.** We assume 25 °C.

The [shop page](https://shop.odriverobotics.com/products/m8325s) gives $149, 840 g, 92 mm across, M4 holes on a 40 mm circle at the mounting side and M3 holes on a 31 mm circle at the top. **It showed both versions as sold out today.** The maker's [kit guide](https://docs.odriverobotics.com/v/latest/guides/s1-kit.html) says that the outer shell spins, so the shell must touch nothing.

**Unverified:** how deep the screw holes are on either side, the length and thickness of the leads, whether the 24 mΩ includes them, and which lead is which phase. The order of the leads does not matter here.

## Parts and instruments

| Item | Needed for | Accuracy needed | Example and price seen on 2026-12-23 |
|---|---|---|---|
| The motor | all | - | $149, sold out |
| Bench supply, 0 to 30 V, 5 A, constant current | 1, 4 | Steady to 0.5 % for a minute. Its display is checked with the meter | Korad KA3005D, about $110, from a search listing. The shop page refused us |
| Multimeter with a 600 mV range and a 10 A range | 1 to 4 | 1 % on millivolts, 1.5 % on amperes | Fluke 115: 0.5 % + 2 counts at 0.1 mV, and 1.0 % + 3 counts; [$279.99](https://www.fluke.com/en-us/product/electrical-testing/digital-multimeters/fluke-115). Brymen BM235: 0.3 % + 2 and 0.7 % + 3; $116, both from a search listing |
| Known resistor, 50 mΩ, 1 % or better, rated for at least 3 W as mounted. Four terminals are best | 1 | 1 % | Ohmite TGHGCR0500FE: 50 mΩ, ±1 %, ±60 ppm/°C, [102.70 Canadian dollars](https://www.digikey.ca/en/products/detail/ohmite/TGHGCR0500FE/1817160). Its 100 W rating is for a cooled base plate, so screw it to metal. A cheaper part will do if it meets the first column |
| Component meter ("LCR meter") that reads 20 µH at 10 kHz | 2 | 5 % | DE-5000: 1.2 % + 5 counts there ([data sheet](https://pt.ietlabs.com/pdf/Datasheets/DE_5000.pdf) p. 2). $181 with leads, from a search listing |
| Oscilloscope with an "integral" function | 3 | Checked against the meter in step 3.2 | Rigol DHO802: 1 % of full screen, 1 MΩ input, integral function ([data sheet](https://static.rapidonline.com/pdf/10-4762_v1.pdf) pp. 10, 16). [$349](https://www.rigolna.com/products/digital-oscilloscopes/dho800/) |
| Metal plate for the motor, two clamps, screws | all | Plate cannot shift | not priced |
| Fixed cover over the shell, with a hole for a knob | 3 | No gap at the rim that a finger fits into | not priced |
| Smooth round knob or disc, screwed to the top face | 3 | No arms, no edges | not priced |
| Two pairs of leads: thick for current, thin for voltage | 1, 4 | - | not priced |
| Thermometer for the room | all | 1 K | not priced |
| *Part 4 only:* stiff 100 mm bar, two stop pegs, fixed cover, 1 g scale to 2 kg, 1.5 mm shims | 4 | Bar length known to 1 mm | not priced |

- **Part 1 alone costs about $230 to $390** without the motor and the known resistor. That is the supply plus one of the two meters. The resistor named above adds about 103 Canadian dollars.
- **A cheap meter may do.** Read its manual first. If it states no accuracy for 200 to 600 mV, do not use it for a verdict.
- **Do not measure this winding with the meter's ohm range.** 0.048 Ω is less than the error of its leads.

## Safety, for all parts

**Nobody touches the motor, plate, bar or scale while the supply output is on.** Touch the supply's own buttons only.

- **No drive, battery, gear or brake is connected.** Leave them in their boxes.
- **Never set more than 2 V.** With a limit of 5 A that is at most 10 W.
- **Read the set voltage and the current limit before every "output on".** Do not use the supply's memory buttons. They can bring back a higher setting.
- **At most 60 s per run.** Nobody can watch the motor's temperature sensor while the only meter reads millivolts. Read the sensor between runs, or put a second meter on it.
- **The hazards left:** a twitch when current starts, warm clips, and a motor of 840 g falling on a foot.
- **Expect one short twitch at each "output on",** also after swapping leads or changing pairs. The shell may rock a few times and then stand still. The rest position is at most 9 degrees away, but the shell can swing past it. Without friction it travels almost 18 degrees, about 14 mm at the rim (0.314 × 46 mm).
- **The energy in it is small:** at most 2 × 0.48 N·m ÷ 20 = 0.05 J.
- **Rings and bracelets off.** Clips can get hot. Magnets pull small steel parts in, so keep screws and shavings away.

**Before touching anything:**

1. Supply output OFF.
2. Pull the current lead out at the **supply's** end.
3. Meter across the two motor leads: below 0.01 V.
4. The shell stands still.

**Stop at once, output OFF, if:**

- the current jumps, or 5 A is not reached at 2 V;
- the shell is still moving after 5 s, or moves again later while the current is steady;
- the set voltage is not what you wrote down;
- anything smells, smokes or is too hot to touch after the four steps above;
- the motor's temperature sensor, read between runs, shows over 40 °C (below 5.8 kΩ). Let it cool to within 3 K of the room before the next run;
- the plate, bar or cover has shifted;
- you are unsure what a reading means.

## Checks before power

1. Fix the motor by its mounting side to the plate. Clamp the plate to the bench. **Measure the depth of the screw holes first, on both sides.** This includes the M3 holes in the turning top face, for the knob and the bar. Pick screws that stay shorter than the hole. One that is too long may reach the winding or jam the shell. We found no published depth for either side.
2. Turn the shell by hand. It must turn all the way and touch nothing. It feels lumpy, because the magnets pull on the iron.
3. Let the motor lie in the room for two hours. Write down the room temperature.
4. Read the temperature sensor with the ohm range, and compare with this table. Use 10 kΩ × e^(3435 × (1/T − 1/298.15)), T in kelvin.

   | 15 °C | 20 °C | 25 °C | 30 °C | 35 °C |
   |---:|---:|---:|---:|---:|
   | 14.9 kΩ | 12.2 kΩ | 10.0 kΩ | 8.3 kΩ | 6.9 kΩ |

   More than 3 K away from the room: wait, or suspect the sensor. Do not go on until you know which.
5. Label the leads A, B and C. Ohm range between each lead and the metal housing: must read "open". Any steady reading below 1 MΩ: **stop, do not power this motor.** This is a rough check, not an insulation test.
6. Ohm range between A-B, B-C and A-C: each close to zero, none open.
7. Supply with nothing connected: output on, set **1.0 V**, output off. Turn the current limit to its lowest value.
8. Supply unplugged from the wall: ohm range between its minus terminal and its earth terminal. It must read "open". Fit no link between them and no USB cable. Some supplies join minus to earth, and part 3 needs them apart. Whether this Korad keeps them apart is **unverified**: we could not open its manual.

## Part 1. Resistance

**Wiring in words.** Thick lead from supply plus to motor lead A. Thick lead from motor lead B to supply minus. Lead C stays free and covered. The thin meter leads clip to A and B **between the motor and the current clips**, as close to the motor body as bare metal allows. They must not touch the current clips.

**First prove the set-up on the known resistor. The motor is not connected.**

1. Do steps 1 to 5 below with the 50 mΩ resistor in place of the motor. Use the same leads, clips, meter and current. On a four-terminal part, the current goes to one pair of terminals and the meter to the other.
2. At 5.00 A it should read 250 mV. The heat is 5² × 0.05 = 1.25 W.
3. **Go on only between 242 and 258 mV** (±3 %). Outside that, find the mistake first. No motor reading counts until this passes.

This proves the leads, the meter and the current. It does **not** prove that the clips sit in the right place on the motor. Step 10 does that.

**Steps on the motor**

1. **Check the supply's display.** Put the meter in line, in its 10 A socket: supply plus, meter, lead A, lead B, supply minus. Clear your hands. Output on. Raise the limit slowly to 5.00 A. If it stops short of 5 A, raise the voltage limit, never above 2 V. The shell may twitch. Write down both readings. Output off.
2. **Move the red meter lead back to the voltage socket.** Left in the 10 A socket, it is a short circuit. Set the range to DC millivolts.
3. Do the four "before touching" steps. Then build the four-wire connection above.
4. Output still off: note the meter's zero reading, which should be within 0.2 mV.
5. Clear your hands. Output on at 5.00 A. Read the millivolts after 5 s and after 30 s. Output off.
6. If the second reading is more than 3 mV above the first, the winding is warming. Use the first reading, and wait ten minutes.
7. Output off. Swap the two current leads at the supply and repeat. Expect another twitch. Average the two sizes. This cancels small offsets.
8. Repeat for B-C and A-C. Then repeat all three pairs once more, with every clip taken off and put back.
9. **Repeat one pair at 2.00 A.** The millivolts must be 0.39 to 0.41 times the 5 A value. If not, a contact, a zero offset or the current reading is wrong.
10. **Check where the voltage clips sit.** Output off, and do the four "before touching" steps. Move both voltage clips onto the current clips and read once more at 5.00 A. Then put them back.
    - The reading should go **up**. The rise is what the four-wire connection was keeping out.
    - If it does not change, either the contacts are very good or the clips were in the wrong place from the start. Look, take a photo, and let a second person check.
11. Read the temperature sensor again.
12. **Write down the lead length:** from the motor body to each voltage clip, and the copper thickness if it is printed on the lead.

**What the leads add.** Copper of 3.3 mm² has 1.72 × 10⁻⁸ ÷ 3.3 × 10⁻⁶ = 5.2 mΩ per metre. Two leads of 0.2 m would add 2.1 mΩ, or 10 mV at 5 A. That is 4.3 % of the data sheet value and is **not** inside our ±3 %. The real length and thickness are unknown. Report the lead share beside the result. Do not subtract it silently.

**Sums**

- Two phases: R = millivolts ÷ amperes. One phase, average: add the three pairs and divide by 6.
- Bring it to 25 °C: R25 = R ÷ (1 + 0.0039 × (T − 25)).
- Example: 235.3 mV at 5.00 A and 20 °C gives 47.06 mΩ for the pair and 23.53 mΩ for one phase. Divided by 0.9805 that is 24.0 mΩ.

| Reading at 5.00 A and 25 °C | One phase | Meaning |
|---:|---:|---|
| 240 mV | 24.0 mΩ | data sheet |
| 261 mV | 26.1 mΩ | highest value that keeps the margin with 30 % still added on top |
| 320 mV | 32.0 mΩ | the user's drive, if its reading was all winding. The thread is about this motor, but the post with the reading names none ([heat/m8325s](../heat/m8325s.md), finding 3) |
| 339 mV | 33.9 mΩ | margin gone, with nothing added |

Heat is 5² × 0.048 = 1.2 W, or 1.6 W at 32 mΩ.

**Table to fill in**

| Pair | Display A | Meter A | mV, 5 s | mV, 30 s | mV, leads swapped | Second round, mV | T, °C | R25 of pair, mΩ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A-B | | | | | | | | |
| B-C | | | | | | | | |
| A-C | | | | | | | | |

**Limits.** Scaled to 5.00 A and 25 °C, average of the three pairs:

| Verdict | Reading | What to do |
|---|---|---|
| Pass | 216 to 253 mV | Keep 24 mΩ in the model. 253 is 261 less our 3 % |
| Cannot tell from this alone | 253 to 349 mV | Put the measured value into the heat sum below, and redo LEGRATIO and PACKAGE before a second motor is ordered |
| **Suspect the set-up first** | above 349 mV | Only if all three checks below pass: 15:1 with this motor fails its own bad-day sum. 349 is 339 plus 3 % |
| Not believable | below 216 mV | Check the current and the clips. Repeat |
| Bad motor or bad clip | pairs differ by more than 3 %, twice | Do not use this motor for any later test |

**Before using any reading above 253 mV, and before writing "Fail", all three must be true:**

1. The known resistor reads 242 to 258 mV, **again, after** the motor readings.
2. The 2 A repeat gives 0.39 to 0.41 times the 5 A value.
3. The clip check of step 10 was done, and a second person has looked at the clips.

*Why so strict:* clip mistakes add contact and lead resistance, so they read high. An extra 11 mΩ turns 240 mV into 5 A × 59 mΩ = 295 mV. An extra 22 mΩ gives 350 mV, which looks like a failed motor. The three pairs can still agree, because the same mistake is made three times.

**What must be decided first.** The project adds 30 % to the resistance for a bad day. Nobody wrote down whether that 30 % covers a motor that is worse than its data sheet. If it does, a measured value replaces it, and 339 mV is the limit. If it does not, 261 mV is. **Write the answer down before you measure.** ([Where the two marks come from](../bench/SECOND-2.md), section 6.)

**Uncertainty,** with the Fluke 115 figures:

| Source | Size | Share |
|---|---|---:|
| Voltage | 0.5 % + 0.2 mV of 240 mV | 0.6 % |
| Current | 1.0 % + 0.003 A of 5 A | 1.1 % |
| Temperature | 2 K × 0.39 % | 0.8 % |
| Clips put back | our guess | 0.3 % |
| **Together** | √(0.6² + 1.1² + 0.8² + 0.3²) | **1.5 %** |

We double it: **±3 %.** The ampere reading is the largest part and is the same for all pairs, so repeating does not reduce it. **Not included:** the motor's own leads, and any clip in the wrong place.

## Part 2. Inductance

**Wiring in words.** The supply is unplugged and taken away. The component meter connects to two motor leads and to nothing else.

1. Do the four "before touching" steps.
2. Zero the meter with its leads open, then with its leads clipped together ([manual](https://pt.ietlabs.com/pdf/Manuals/DE_5000_im.pdf), section 2.3).
3. Choose L, series, **10 kHz**. Clip to A and B, and read.
4. Turn the shell by about 2 degrees (1.6 mm at the rim), let go, and read again. Take ten readings, so that one full electrical cycle is covered. The value may swing with angle. That is normal.
5. Repeat for B-C and A-C. Then take one reading at 100 kHz for information.

**Sum.** One phase = average of all 10 kHz readings ÷ 2.

| | Two leads | One phase |
|---|---:|---:|
| Data sheet | 19.8 µH | 9.9 µH |
| The user's drive | 28.7 µH | 14.3 µH |

| Pair | Lowest, µH | Highest, µH | Average of ten, µH | At 100 kHz, µH |
|---|---:|---:|---:|---:|
| A-B | | | | |
| B-C | | | | |
| A-C | | | | |

| Verdict | Average, two leads |
|---|---|
| Pass | 16.8 to 22.8 µH (within 15 % of the data sheet) |
| Cannot tell | 22.8 to 27.2 µH. Use the measured value |
| Fail: change the model | above 27.2 µH, or below 16.8 µH twice |

- **Why it matters little:** moteus multiplies inductance by the wanted control speed to get its gain (`moteus_tool.py:2459-2487`, code reading). If it is told 9.9 µH and the truth is 14.3, the current control is about 9.9 ÷ 14.3 = 0.69 times as fast as intended. That is a setting, not a reason to buy another part.
- **Uncertainty:** the meter gives 1.2 % + 0.05 µH, together 1.5 %. **We state ±5 %**, a judgement: iron makes inductance depend on frequency and current, and this test uses almost no current. At 40 A it will be lower, by an amount we do not know.
- **Do not use this meter's resistance reading.** At 10 kHz it includes losses in the iron.

## Part 3. Torque per ampere, by turning the motor by hand

**Idea.** Voltage grows with speed, and a hand turns unevenly. But the **area** under each half wave is the same at any speed. So we measure the area.

**Wiring in words.** The supply and the component meter are taken away. The scope probe's tip goes to lead A and its ground clip to lead B. Nothing else touches the leads, so the ground clip is harmless. Lead C stays free and covered. The probe and the scope channel are both set to 1×, or both to 10×. **Set the channel to DC coupling.** AC coupling removes slow signals, and ours has only 10 cycles per second.

**Guard.** Fix the cover over the shell, so that only the smooth knob sticks out. Nothing is powered. At half a turn per second the shell holds only ½ × 0.00053 × 3.14² = 0.003 J. **Do not use a drill.** It adds a fast spinning part and we do not need it.

**Steps**

1. Do the four "before touching" steps. Fit knob and cover.
2. **Check the scope against the meter,** with the same probe and settings as in step 3.
   - The scope's ground clip is tied to earth. Go on only if the supply's minus passed check 8 before power. If not, the swap below shorts the supply. At 0.1 A that is harmless, but the reading is wrong.
   - Set the supply to 0.500 V and 0.1 A, away from the motor. Read it with the meter and with the scope at 200 mV per division. Keep the signs.
   - Output off. Swap plus and minus at the supply, for meter and scope together. Read both again.
   - **Correction = (first meter reading − second) ÷ (first scope reading − second).** Example: meter +500 and −500 mV, scope +518 and −482 mV gives 1000 ÷ 1000 = 1.00. One reading alone would have given 500 ÷ 518 = 0.965.
   - Expect 0.95 to 1.05. Near 10 or 0.1, the probe and the channel are not set alike. Outside the range, stop and find out why.
   - Take the supply away.
3. Connect the probe to A and B. Set 200 mV per division, **20 ms per division**, and the 20 MHz filter if there is one. Record with the shell still. Use this flat line to set the zero of the integral.
4. Turn the knob slowly and evenly, about one turn in two seconds. While it turns, **stop the recording. Then read.** One screen of 200 ms holds about two cycles. **Expect a smooth wave of about 0.30 V peak and 10 cycles per second.**
5. Show the integral of the channel. It goes up and down like a wave. Read one rise **from its lowest to its highest point**, and the next fall from highest to lowest, in millivolt-seconds. Reading from the middle to the top gives only half. Average the two. This cancels the scope's offset.
6. Take five recordings and read one such pair in each. Do this turning both ways, for all three lead pairs. That makes 30 values.
7. **Count the cycles in one full turn.** Mark the knob. It must be 20. A slower time base is fine here, because no integral is needed.
8. Read the temperature sensor.

*Why both ways round in step 2:* this scope's offset may be 0.1 division + 2 mV. At 200 mV per division that is 22 mV, or 4.4 % of 500 mV ([data sheet](https://static.rapidonline.com/pdf/10-4762_v1.pdf), printed p. 7, "DC Offset Accuracy"). The difference of two readings drops it.

*Why 20 ms per division:* from 50 ms per division this scope can enter ROLL, a scrolling display (same sheet, printed p. 8). Whether the integral works there is **unverified**. Try the integral on the 0.5 V test first: over 100 ms it must rise by 50 mV·s.

**Sum.** Kt = 8.66 × area × correction, with the area in volt-seconds.

*Where 8.66 comes from:* Kt = 1.5 × pole pairs × flux of one phase. The flux between two leads is √3 times that, and one half wave swings it from minus to plus, so twice. 1.5 × 20 ÷ (√3 × 2) = 8.66.

| | Area of a half wave | Kt | rpm per volt, 8.27 ÷ Kt |
|---|---:|---:|---:|
| 10 % weak | 8.63 mV·s | 0.0747 | 111 |
| Data sheet | 9.58 mV·s | 0.083 | 100 |

**Second look at the same recording.** Where the speed is steady, Kt = 2.757 × peak voltage × correction ÷ cycles per second. Take half of the full swing from lowest to highest, so that the offset drops out. **Always do this second look.** It must agree with the area within 3 %. If it does not, one of the two was misread, the speed was uneven, or the wave is not a sine.

| Turns per second | Cycles per second | Peak voltage |
|---:|---:|---:|
| 0.5 | 10 | 0.30 V |
| 1 | 20 | 0.60 V |

**Peak, not RMS.** A meter shows RMS, which is 0.707 of the peak. Mixing them up makes Kt 29 % too low.

| Pair | Way | Average area, mV·s | Scope correction | Kt | Cycles per turn | T, °C |
|---|---|---:|---:|---:|---:|---:|
| A-B | right | | | | | |
| A-B | left | | | | | |
| B-C | right | | | | | |
| B-C | left | | | | | |
| A-C | right | | | | | |
| A-C | left | | | | | |

| Verdict | Average Kt near 25 °C |
|---|---|
| Pass | 0.079 to 0.087 N·m/A (within 5 %: our guess of 3 % between motors, and this method) |
| Cannot tell | 0.0725 to 0.079, or 0.087 to 0.091. Repeat on another day, then do part 4 |
| **Suspect the set-up first** | below 0.0725. That is under the 10 % loss kept for a bad day, 0.0747, by more than our 3 %. Only if all three checks below pass is the motor weak |
| Wrong set-up | above 0.091, not 20 cycles, or pairs more than 3 % apart |

**Common mistakes and the number they give,** if the motor is really 0.083:

| Mistake | Kt shown |
|---|---:|
| Integral read from the middle to the top | 0.042 |
| RMS used in place of peak | 0.059 |
| Probe on 10×, channel on 1× | 0.0083 |
| Probe on 1×, channel on 10× | 0.83 |

**Before writing "weak motor", all three must be true:**

1. The area and the peak method agree within 3 %.
2. The scope check of step 2 was repeated and gives the same correction within 1 %.
3. Part 4 was done and agrees.

**These marks are for a cold motor.** BENCHDAY's 0.0755 to 0.0865 also allows for a hot one.

**Uncertainty**

| Source | Share |
|---|---:|
| Scope, after the two-way check: the meter's 0.5 % + 0.2 mV of 500 mV | 0.5 % |
| Scatter of the readings (guess) | 0.5 % |
| Offset left over (guess) | 0.3 % |
| Wave is not a pure sine (guess) | 1.0 % |
| Magnets 5 K warmer or colder (project estimate, about 0.1 % per kelvin) | 0.5 % |
| **Together** | **1.4 %** |

We double it: **±3 %.** This covers the voltage method only. **On two other motors, voltage and torque disagreed by 3 % and by 12 %** ([Lee 2019](https://par.nsf.gov/servlets/purl/10297861), [Urs 2022](https://arxiv.org/abs/2202.12365); worked out in [methods](../bench/methods.md), finding 1). That is why part 4 exists.

## Part 4, optional. Torque per ampere on a scale

**Do this only if part 3 did not pass, or before anybody says "the drive's torque is wrong".** It is the only part with a bar on the motor. The bar presses with at most 4.8 N, about the weight of half a litre of water.

**Set-up.** The bar is screwed to the shell's top face with four M3 screws. Its end rests on the scale, 100 mm from the centre. The scale stops it from below. **Two fixed pegs back this up.** One sits 25 mm above the bar's lowest height. The other sits about 5 mm below it, and catches the bar if the scale slides out. During a reading the bar must touch neither peg. A fixed cover goes over bar, peg and scale. The scale's display must be readable from outside.

**Hands go in only after the four "before touching" steps.** That includes every change of a shim.

1. Wire the supply as in part 1. Set the scale to zero with the bar resting on it.
2. Clear your hands. Output on. Raise the current only: 2.0, 3.0, 4.0, 5.0 A. Read the scale at each. Output off within 60 s.
3. If the bar lifts instead of pressing: output off, the four "before touching" steps, then swap the two supply leads.
4. Power off as above, add one 1.5 mm shim under the scale, and repeat. Do 12 heights, which covers half an electrical cycle. Swap the leads if no peak shows up.
5. For each height work out grams at 5 A minus grams at 2 A. **Take the largest of the 12.**

**Why the difference?** Friction and magnet pull stay the same as the current rises, so they drop out. That matters: one student project found 0.10 N·m of fixed friction in this motor type ([thesis, table 4.3](https://www.mm.bme.hu/sci/tet-i-2021-00012/pdfs/2023/11.pdf), as read by a [sister page](../heat/m8325s.md)). Our whole signal at 5 A is 0.48 N·m.

**Sum.** Steady current in two leads gives at best 2 ÷ √3 = 1.155 times Kt per ampere. So Kt = (kilograms × 9.81 × 0.100 m) ÷ (1.155 × 3 A).

**Expected:** 1.155 × 0.083 × 3 = 0.287 N·m, which is 2.87 N or **293 g**.

| Height | 2 A, g | 3 A, g | 4 A, g | 5 A, g | 5 A minus 2 A, g |
|---:|---:|---:|---:|---:|---:|
| 1 | | | | | |
| … 12 | | | | | |

**Uncertainty:** current 1.1 %, scale 0.5 %, bar length 1 %, best angle missed by half a shim 1.1 %, scatter 2 % (guess). Together 2.8 %, doubled **±6 %**.

| Verdict | Scale result ÷ part 3 result |
|---|---|
| Agree | 0.94 to 1.06. Use part 3's number |
| Cannot tell | 0.90 to 0.94, or 1.06 to 1.10. Repeat with a 200 mm bar moved in steps of 3 mm |
| Disagree | outside 0.90 to 1.10. Do not blame a drive for a torque error until this is explained |

A tilted bar, a scale that sinks under load, or a loose plate all make the scale result too low.

## Put the results together: the heat sum

What counts for heat is resistance divided by torque per ampere squared. Use values at 25 °C, with R in ohms.

**H = R25 ÷ Kt²**

| H | Meaning, by the project's bad-day sum |
|---:|---|
| 0.024 ÷ 0.083² = 3.48 | data sheet |
| 0.032 ÷ 0.083² = 4.65 | the user's drive reading, if it was all winding |

**The highest H that keeps the margin depends on two questions.** Does the measured value replace the bad day's 30 % on resistance? Does it replace the bad day's 10 % off Kt? Nobody has written down either answer.

| | 10 % off Kt stays | Measured Kt replaces the 10 % |
|---|---:|---:|
| **30 % on R stays** | 3.79 | 4.68 |
| **Measured R replaces the 30 %** | 4.93 | 6.08 |

**Pick the box before you measure.** Above its number the margin is gone: look at a higher gear ratio or another motor. We advise keeping the 10 % for now. It must also cover warm magnets, at about 0.1 % per kelvin (project estimate), and the test is cold. The marks of 261 and 339 mV in part 1 keep it too.

*Where the numbers come from:*

- The joint needs (17.28 + 2 × 2.66) ÷ 15 = 1.507 N·m from the motor.
- The real rise allowed is 70 K, from 40 to 110 °C. Copper at 110 °C has 1 + 0.0039 × 85 = 1.33 times its 25 °C resistance. So with a 25 °C resistance we may use 70 ÷ 1.33 = 52.6 K.
- 52.6 K = 1.5 × R × I² × 2 × 1.27 K/W, so R ÷ Kt² may be 52.6 ÷ (3.81 × 1.507²) = 6.08.
- With Kt 10 % low: 6.08 × 0.81 = 4.93. With 30 % more resistance: 6.08 ÷ 1.3 = 4.68. With both: 3.79.

**How well H is known:**

- **After parts 1 and 3 only:** √(3² + 6²) = 7 %, **if** voltage and torque agree. Without part 4 that is an assumption. Call the result provisional.
- **After part 4 says "agree":** up to √(3² + 12²) = 12 %. "Agree" allows 6 % in Kt, which counts twice. A reading of 3.48 can then be anything from 3.05 to 3.91.
- If the range crosses your mark, the answer is "cannot tell".
- **Torque lost at high current is not in H.** The slow turn uses no current and part 4 uses 5 A. The joint needs about 20 A.
- **The motor's leads are in H too,** if they are between the clips.
- **The 1.27 K/W and the factor 2 are project guesses,** and their error may be larger than ours. This sum compares the motor with the plan. It does not prove that the joint stays cool.

## After the test

1. Do the four "before touching" steps. Tape each motor lead separately.
2. Save photos of the wiring, the filled tables, the scope recordings, and the serial numbers of motor and instruments.
3. **Keep these values away from the drive's own set-up until it has made its own.** Then compare. The drive should read about 3.1 mΩ more, for transistors and leads (project estimate). More than 10 % beyond that points to the drive's method, not to the motor.
4. **The drive's normal set-up spins the motor fast both ways.** With a known voltage constant, `--cal-force-kv` limits it to one turn each way (moteus `docs/guides/calibration.md:40-44`). It still moves under power, so it belongs behind the panel of the drive test.

## Findings

| Claim | Value | Source | Type | Confidence | Affects |
|---|---|---|---|---|---|
| Steady current cannot spin this motor | rest position at most half a cycle, 9 degrees, away; almost 18 degrees with overshoot | 20 pole pairs, maker's page; our sum | estimate | high: physics of two fixed leads | this page |
| The motor is hard to buy today | both versions sold out | [shop page](https://shop.odriverobotics.com/products/m8325s) | maker's shop | high for today, one shop only | `joint/outside/data.py`, which notes one version in stock on 2026-12-21 |
| A hand-spun shell will not coast long enough to measure | 0.10 N·m on 0.00053 kg·m² stops 1 turn per second in 0.03 s | student thesis; project inertia | estimate | medium: both inputs are weak | why part 3 turns it steadily |
| The resistance marks hang on one undefined allowance | 261 or 339 mV | [SECOND-2](../bench/SECOND-2.md), rechecked by hand | estimate | high for the sum, low for the heat guesses inside | PACKAGE, LEGRATIO |

**Different from [the area report](../bench/REPORT.md):** its card A changes our minds above 275 mV. We use 253 and 349 mV, because 275 belongs to neither way of counting the 30 %. We also drop the drill that [methods](../bench/methods.md) card B suggests.

## Experiment cards

**0. Known resistor, before card A**
- *Question:* does the four-wire set-up read a known resistor correctly? *Why:* without it, a clip mistake looks like a bad motor.
- *Method:* start of part 1. *By hand:* 250 mV and 1.25 W at 5 A. *Changes our minds:* outside 242 to 258 mV.
- *Load:* hardware, no motor. *Priority:* 1.

**A. This procedure, part 1**
- *Question:* is the winding 24 or 32 mΩ? *Why:* it decides the bad-day heat margin of every heavy joint.
- *Method:* above. *By hand:* 240 or 320 mV. *Changes our minds:* above 253 mV.
- *Load:* hardware, no drive. *Priority:* 1.

**B. This procedure, parts 3 and 4**
- *Question:* do voltage and torque give the same Kt? *Why:* BENCHDAY overturns the advice to buy at 7 %.
- *Method:* above. *By hand:* 9.58 mV·s and 293 g. *Changes our minds:* more than 10 % apart.
- *Load:* hardware, no drive. *Priority:* 2.

**C. The virtual joint with the measured motor**
- *Question:* does the joint still work with the measured R, L and Kt? *Why:* 32 mΩ also costs top speed.
- *Method:* change three inputs in `joint/outside/data.py` and rerun. *By hand:* at 32 mΩ the allowed bad-day current is 20.8 A against 20.2 A needed.
- *Changes our minds:* any locked reading outside its range. *Load:* heavy. *Priority:* 2, after card A.

## What we could not establish

- **Nobody seems to have published** a separate-instrument measurement of this motor's R, L or Kt. We rely on the search in [heat/m8325s](../heat/m8325s.md) and did not repeat it in full.
- Tolerance and reference temperature of the maker's figures.
- Stated accuracy of the Korad supply and the Brymen meter: search listings only.
- Whether the DE-5000 shows 19.8 µH in its 20 or its 200 µH range at 10 kHz. Its data sheet gives an accuracy there only for the 200 µH range. If the display shows three decimals, compare with the 100 kHz reading (2.5 % + 5 counts).
- Whether the Korad's output is separate from earth. Its manual could not be opened.
- How much AC coupling would lower a wave of 10 cycles per second on this scope.
- Whether the known resistor may carry 1.25 W without a cooled plate. The sheet found by search rates it by base plate temperature.
- **None of these steps has been tried,** by us or for us. Expect to repair the wording after the first try.

## What changed after the review

Source: [the review](winding-and-kt-REVIEW.md), 2026-12-23. All changes are desk work.

| Review item | Change |
|---|---|
| 1, must | Known resistor before and after the motor, a repeat at 2 A, and three conditions before "Fail" |
| 2, must | A low Kt now means "suspect the set-up first", with a table of common mistakes and three conditions |
| 3, must | The scope is checked both ways round, using the difference of the readings |
| 4, 5 | DC coupling in writing. 20 ms per division, stop, then read |
| 6, 7 | Twitch up to about 14 mm at the rim, expected at every "output on". New stop rule: still moving after 5 s |
| 8, 13 | Runs of 60 s at most, sensor read between runs, settings read before every "output on" |
| 9 | Lead length written down. Leads named as outside the ±3 % |
| 10, 11, 12 | Screw depth on both sides. Earth check on the supply. Second peg below the bar |
| Wrong numbers | Four H marks in place of two, 12 % after part 4, 70 K explained, 20 A limit stated, user's drive reading qualified |

**Where we differ from the review:**

- It says that only the known resistor catches a clip in the wrong place. The resistor proves the leads, meter and current, but the clips are moved afterwards. We added step 10 of part 1 for the clips on the motor.
- It says that the post with 32 mΩ names no motor. That is right for the post. The thread's first post does say that an M8325s kit was bought.

## What a second person must check

1. **Decide and write down** which H box applies, before any reading. This needs the owner.
2. **Read the manuals** of the supply, meter and scope actually bought. Check the earth question, the memory buttons, the 10 A socket, and whether the integral works at 20 ms per division.
3. **Measure the screw holes** on both sides of the real motor, and compare the screws.
4. **Look at the four-wire clips** on the resistor and on the motor before the current goes on.
5. **Redo these sums by hand:** 242 to 258 mV, 0.39 to 0.41, 8.66, 2.757, the scope correction, and 3.79 / 4.68 / 4.93 / 6.08.
6. **Judge step 10 of part 1.** It is our own addition and nobody has reviewed it. The same holds for the 5 s stop rule, the lower peg's 5 mm and the 20 ms setting.
7. **Do a dry run** of all steps with the supply unplugged, and note every unclear sentence.

Until all seven are done, this page stays "not yet approved for use".
