# Second review 2, physics and engineering: most changes hold, but six need a correction first

*2026-12-23. Reviewer 2 of 3 for [REPORT](REPORT.md). Reading and hand sums only. Nothing was run, built or measured. Project numbers are our simulation or estimates.*

**Upheld as written:** plant the missing fault (1), program the angle chip (8), the brake test at 22.5 N·m.

**Upheld with a correction:** 2, 3, 4, 5, 6, 7, 9, 11.

**Not upheld for the first build:** the 24 V supply and diode change (10). One joint has one brake, so the overload cannot happen there.

**The most important point the report does not make:** with the missing fault planted properly, the strong-voltage case is probably not "brake holds, motor stays on". By hand the motor beats the brake and drags the arm. So how soon the small board resets the drive matters as much as whether it can.

I read the other pages of this folder, [REVIEW](REVIEW.md) included. I did not read the other second reviews.

## Verdicts

| No. | Change | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | Plant "output stage ignores off" at strength 1 | **Uphold** | The value 0 reaches `keep_on = v != 0`, so nothing is planted. The same fault is planted at 1 in `backups.py` |
| 2 | Let the robot computer send "stop", count "motor off" | **Uphold with correction** | 4 × 7 = 28 confirmed. Also score brake slip, and let fuse and drive trip act |
| 3 | Health timer 0.5 ms, 47 kΩ and 10 nF | **Uphold with correction** | Sum holds. But the board's program has its own 230 µs limit, which must change too |
| 4 | Drop the four-filter repair, simulate another driver | **Uphold with correction** | 0.20 V confirmed. The slower driver costs less than our pages say, because the real pack has resistance |
| 5 | Put shunt inductance in the model; 0.25 mΩ, not 0.5 | **Uphold with correction** | Rising current breaks the limit only below about 0.25 µH of wire. Opening breaks it at any length |
| 6 | End precharge on every trip | **Uphold with correction** | Our own program keeps precharge on all the time. Turn it off once the switch is closed |
| 7 | Feed contactor and logic ahead of the contactor | **Uphold with correction** | The loop is real. Keep the brake coils' supply behind the contactor |
| 8 | Program each angle chip | **Uphold** | Tables read. A 250 Hz pulse also overflows our timer |
| 9 | Protect every wire that leaves the board | **Uphold with correction** | A resistor alone does not hold the pin under 4.0 V. It needs a clamp as well |
| 10 | 24 V supply and diode D5 have no reserve | **Not upheld for the first joint.** Uphold for a four-joint board | One brake takes 2.5 A of 3.0 A |
| 11 | Bought brake module on the first joint | **Uphold with correction**, as a bench part only | With a hot coil, 6.4 V may fall inside our assumed let-go range |
| – | Small board without processor is the leading candidate | **Uphold with correction**, as something to simulate | Reset about 3 ms after lost pulses. Not after 45 ms |
| – | Supply-cutting board stays on paper | **Uphold** | 4, 5, 6 and 7 are all open |
| – | Brake test at 1.3 × 17.3 = 22.5 N·m | **Uphold** | 1.5 N·m at the motor, about 18 A. The weakest brake should hold 54 N·m |

## Details

### 1. The fault was never planted

- `F('drive', 'stage_ignores_off')` has the default value 0 (`cases/faults.py`, lines 42 and 46).
- `level1.py` passes that value on. `more.cpp` case 8 then sets `keep_on = v != 0`, which is false.
- `backups.py` line 12 writes the same fault with value 1. So the machinery works when it is asked.
- **Size of the effect:** see the next section. It is large enough to change a choice.
- *Type:* code reading. *Confidence:* high.

### 2. The count is right, but "motor stays on" hides two different cases

**Confirmed:** the stored relay rows without a motor-off time, for the four named faults, are 7 machines each once the spoiled machine is left out.

**Case A, healthy orders, deaf stage (7 runs).** The drive holds its last order against a closed brake. The arm stands still. This is mostly heat.

**Case B, strong wrong voltage, deaf stage (7 runs).** By hand, at the *weakest* planted voltage, half of full:

- Phase voltage: 0.5 × 0.95 × 37.8 ÷ √3 = 10.4 V.
- Stall current: 10.4 V ÷ 0.0271 Ω = 383 A.
- Motor torque: 383 × 0.083 = 32 N·m without saturation. If the flux falls by half at 258 A, as our model's parameter name suggests, about 13 N·m.
- Brake: 4 N·m, at most 7 N·m (mayr, as quoted in `outside/data.py`).
- **So the motor wins.** The brake is already beaten at about 7 ÷ 0.083 = 85 A, or 2.3 V. That is a planted value of about 0.11.
- Net torque at the joint: (13 − 5.5) × 15 = about 110 N·m. Inertia from `data.py`: 0.18 + 5.7e-4 × 15² = 0.31 kg·m². That is about 360 rad/s².
- Hand travel with the motor on for 3 ms: ½ × 360 × 0.003² × 0.4 m = 0.6 mm. For 45 ms: about 145 mm.

**What may end case B without any board:**

- Battery current is 1.5 × 10.4 × 383 ÷ 37.8 = 158 A at half voltage, and about 630 A at full voltage.
- A 60 A fuse would melt within milliseconds at 630 A, but not quickly at 158 A.
- The drive's own transistor trip may act too. I found no fuse in `outside/supply.py`, and FAULTWIRE says the trip was not simulated.

**So "up to 21 never off" is right as a count of the model, and uncertain as physics in both directions.** Some of the 7 would end early in a blown fuse. The others would drag the arm.

**Our boards may miss case A: agreed.** `walk.py` lines 97–98 reset only if the pulses go on after the stop wire opens. A deaf stage with an obedient program ends its pulses.

**Cheap cure to try:** after every "stop", the robot computer reads the drive's measured winding current. If it is not near zero, reset the drive. This works only while the drive still measures.

**Correction to card A:** score three things: brake closed, motor off, and joint no longer moving. Model the fuse, or say that it is missing.

*Type:* hand estimate, code reading. *Confidence:* high for the count, medium for "the motor wins", low for the distances.

### 3. The health timer

- **Edge rule confirmed:** TI SCES586E table 7-1, p. 13. With A held low, only a rising B starts the timer.
- **Healthy wait:** two control steps are 2 × 66.7 = 133 µs. The longest single gap is 103 µs, which means 36 µs of lateness. Steps start on a fixed clock, so lateness does not add up: 133 + 36 = 170 µs. The bound of 206 µs is safe.
- **New value:** TI prints 100 to 110 µs at 10 kΩ and 10 nF (p. 7). Times 4.7 gives 470 to 517 µs. With 1 % and 5 % parts: 0.44 to 0.55 ms. Confirmed.
- **Cost:** 0.27 ms × 4.6 mm per ms = 1.2 mm, against 70 mm for a healthy stop with a 28 ms brake. Too small to matter.
- **How likely is a false stop today?** Less than the report suggests. With TI's factor near 1.11 our present parts give about 222 µs. Only our own ±25 % allowance reaches 170. The change is still free, so make it.

**Correction: change the second limit too.** The logic board's program closes the brake after 230 µs of its own (`stopboard.c` line 17, `.lapse_us = 230`; `walk.py` line 94). It captures both edges (`board_g474.c` line 50).

- Three skipped steps make a gap of 103 + 200 = 303 µs between any two edges.
- That passes the new timer and still trips the program at 230 µs.
- So the promise "forgives three skipped steps" holds for the small board, not for the logic board, until `lapse_us` rises as well.

*Confidence:* high.

### 4. Filters and the other driver

- **Limits confirmed:** 60 V/µs and ±0.3 V, TI SLUSEE5E p. 7.
- **Listed values:** 1.000 against 1.034 µs. The largest difference is 16.2 V × 0.034 ÷ 2.718 = 0.20 V. Confirmed. It is five times the 40 mV trip.
- **With tolerances:** 12 % mismatch gives 0.72 V. Confirmed as a worst case. It needs a jump that is fast against 1 µs.
- **A softening fact:** the same table allows 100 mA between the pins for 1 ms. With 100 Ω and 10 Ω in the way, 0.72 V drives at most 6.5 mA. TI does not say that this excuses the voltage.
- **The false or late trip is the stronger reason** to drop this repair.
- TI recommends a capacitor *across* ISCP and CS− (p. 38), which our table left out.

**The slower driver is less of a problem than our tables show.** They assume a 5 mΩ battery, 12.5 mΩ in all.

- SHORT also names a 45 mΩ pack. The total is then 52.5 mΩ, and the current can never pass 37.8 ÷ 0.0525 = 720 A.
- Peak with a 4 µs driver and 0.1 µH: 720 − (720 − 192) × e^(−4 × 0.0525 ÷ 0.1) = 720 − 528 × 0.122 = **655 A**, not 1,306 A.
- Four transistors are rated 1,600 A for a pulse.

So test the 4 µs parts first. "No printed limit" still proves nothing. *Confidence:* high for ratings, medium for sums.

### 5. Shunt inductance

- **Confirmed:** 37.8 V ÷ 0.1 µH = 378 A/µs. Times 2 nH = 0.76 V. Bourns prints "< 2 nH" for material R.
- **Rising current:** 0.3 V is reached at 0.3 ÷ 2 nH = 150 A/µs, or 0.25 µH of wire. SHORT equates 0.05 to 2 µH with roughly 5 cm to 2 m. So a heavy branch with more than about 25 cm of wire passes, even with the worst shunt.
- **Opening is the harder case.** 293 A in an assumed 0.1 µs is 2,930 A/µs. With 0.2 nH that is 0.59 V, with 2 nH 5.9 V. Wire length does not help.
- 5.9 V through the 100 Ω at CS+ is 59 mA, inside the printed 100 mA for 1 ms.
- **Corrected after the audit:** our listed shunt is the CSS2H-3920, below 3 nH, not 2. The rising short then gives 1.13 V. The limit is reached at 100 A/µs, or 0.38 µH of wire. Opening gives 8.8 V, or 88 mA, still inside 100 mA but only just.
- **Not all bad:** the inductive voltage passes 40 mV at once, so a real short trips *earlier*.
- **Shunt value:** 35 mV ÷ 0.5 mΩ = 70 A, below the 77 A peak. Confirmed. The parts list line must change to 0.25 mΩ.

*Confidence:* high that the model needs it, medium for size.

### 6. Precharge: the cause is partly our own program

- **Confirmed:** SLUSEE5E p. 23, the precharge output "is not changed" on a trip. 37.8 ÷ 15 = 2.5 A and 37.8² ÷ 15 = 95 W.
- **New:** `stopboard.c` line 217 keeps precharge on in state B_ON, so during all normal work. TI's own sequence turns it off before the main switch closes (p. 21).
- **A path that stays on also hides an open switch.** After a trip, 15 Ω still feeds the branch. Below (37.8 − 20) ÷ 15 = 1.2 A of load, the branch stays over 20 V. Our program calls anything from 20 V up "live".
- **It can still push a joint.** The most that 15 Ω passes on is 37.8² ÷ (4 × 15) = 24 W. As winding heat at stall that is √(24 ÷ (1.5 × 0.0271)) = 24 A, or 2.0 N·m at the motor and 30 N·m at the joint. That is more than the 17.3 N·m load, though less than a sound brake.

**Correction, two parts:**

1. Switch precharge off as soon as the main switch is closed and stays closed.
2. Let the timer-chip chain switch it off too. A frozen program holds its pins, so a program rule alone does not help.

*Confidence:* high for the code and the sums, low for how often it matters.

### 7. The board cannot start itself

- **Confirmed** from STOPBOARD line 34 and the start test. The contactor feeds the 24 V supply that must close the contactor.
- **Correction:** move only the contactor coil and the logic ahead of it. Leave the brake coils' 24 V behind the contactor. Then opening the contactor still removes the power that holds the brakes open. That needs two small supplies, not one moved wire.
- Load on the early supply: 24 V × 1.6 A = 38 W for 75 ms (coil current from [cutting](cutting.md); I did not open the Sensata sheet).

*Confidence:* medium. A separate supply may always have been meant.

### 8. The angle chip

- **Confirmed:** MA600 Rev 1.0 table 29, setting 000 is the default and has no PWM pin. The PWM rate bit also defaults to 1.
- **MA600A:** unverified. The only sheet we hold is marked confidential, so nothing from it is used.
- **Physics of the rejection,** for an MA600 set to its slower rate (code 0, 250 Hz, table 24): our timer counts at 42.5 MHz. A 4 ms pulse is 170,000 counts. The counter ends at 65,535. So the program could not measure 250 Hz even if the check allowed it.
- **Effect:** safe but useless. The brake never opens. Buy the programming plug with the chip.

*Confidence:* high.

### 9. Wires that leave the board

- **Confirmed:** ST lists 4.0 V for TT pins (table of absolute limits in the STM32G474 sheet).
- **Correction:** a resistor limits current, not voltage. TT pins accept no positive injected current ([watching](watching.md) finding 5). So use a resistor **and** a clamp to about 3.6 V.
- **Size:** 10 kΩ passes (37.8 − 3.6) ÷ 10 kΩ = 3.4 mA and heats by 0.12 W.
- **Trap on the angle wire:** 10 kΩ with about 100 pF of clamp is 1 µs. One angle count is 1 ms ÷ 4119 = 0.24 µs. If the two pulse edges are delayed unequally by 1 µs, the angle is off by about 4 counts, or 0.36°. Use about 2.2 kΩ there and a clamp that stands 16 mA.

*Confidence:* high for the need, medium for the values.

### 10. 24 V supply and diode D5: not a first-build change

- **Sums confirmed:** 2.5 + 3 × 0.84 ÷ 3 = 3.3 A. Peak 2.5 + 3 × 0.77 = 4.8 A. LM5013 lists 3.0 A nominal and 3.5 A maximum (p. 6).
- **One joint:** 2.5 A for 140 ms, then about 0.3 A. That is inside the nominal rating.
- **Diode open:** the switch clamps at 45 V. While the current falls from 0.8 to about 0.6 A in 3.3 ms, it takes about 0.10 J. The report's 0.12 J ignores that fall. Both are over the 40 mJ rating.
- **But the stop survives.** If Q5 then fails shorted, Q6 still opens the coil. The brake is slower, not lost.
- For four joints, shift the pulses. That is a program change.

*Confidence:* medium.

### 11. The bought brake module

- **Confirmed:** holding voltage ±20 %, and the maker's warning that its DC-side switch must not be the only safety disconnection (B.0181002.EN pp. 2–3). Hours: 445 − 29 − 32 − 24 − 20 − 120 − 40 = 180, and 445 − 29 − 20 − 120 = 276.
- **Switch-off is fast enough:** 74 ms × ln((8 + 70) ÷ 70) = 8.0 ms.
- **The weak point is heat, not voltage alone.** The coil is 9.55 Ω cold. At 100 °C copper has 1.31 times that. Then 6.4 V drives 0.51 A, or 61 % of the normal 0.84 A.
- Our own model assumes that the brake lets go somewhere between 30 and 70 % (`circuits.py` line 129). So 61 % is inside the range.
- **Card D's "well under 7 V" is therefore not supported.** With those shares, a hot coil may need 3.2 to 7.4 V. Test it hot, or the test proves little.
- **A falling brake is a false stop, not a lost one.** The module fails to the safe side here.
- It has no stop memory and no reset. So it is not a guard by itself.

*Confidence:* high for ratings, low for the let-go range, which is assumed.

### The small board without a processor

**Worth simulating first: agreed.** Every fast step it needs is a timer.

**Condition:** two different delays, as [against](against.md) proposes but the report leaves out.

- **Pulses lost:** brake at once, reset after about 3 ms. The arm then falls until the brake grips, for 24 to 32 ms. With 17.3 N·m and 0.31 kg·m² that is 56 rad/s², or ½ × 56 × 0.03² × 0.4 m = 10 mm of hand travel from rest.
- **Planned stop:** brake at once, stop wire after 45 ms.
- A single 45 ms delay for both would allow the 145 mm of section 2.

## What I could not check

- Whether a real drive can have a stage that ignores "off" but obeys reset. The fault is defined that way in our list. I found no field report in the pages read.
- The contactor's coil data, the diode surge rating and the German brake-test sheet. I relied on the sister pages.
- Any behaviour of a real brake, module or driver. Nothing was measured.
