# Second review 2: physics and engineering

**The main advice holds: measure the brake and the friction before trusting any simulated distance. Three reasons behind it need correcting, and one proposed change (delay) should not go into the main model.** Nothing here argues for or against a custom drive.

The four corrections that matter most:

1. **A late robot computer does not lengthen a frozen-drive stop, and it does not trip our stop board.** The board compares the joint with the order it hears on the same bus.
2. **The 12% gap in torque per ampere would not show in our bench method.** The pass mark is still too narrow, for another reason.
3. **Ten stops do not warm the brake.** They heat it by less than 1 °C. "Warm" has to be made on purpose.
4. **Hold the load both ways and average.** Writing down the way of arrival is not enough, because the average removes friction and the difference measures it.

Written 2026-12-23. Paper work only: nothing was run or measured. Project numbers are our simulation or hand estimates. I did not read the other second reviews.

## Verdicts

| Finding | Change | Verdict | My evidence, short |
|---|---|---|---|
| 1 | Empty the whole reach; use no simulated distance as clear space | **Uphold** | Load 17.3 N·m against at most 2.7 N·m of modelled friction: without a brake the arm falls |
| 1 | Second virtual joint with the load at the hand | **Uphold with correction** | 137 and 195 mm with our own friction law, not 145 and 208. The planned stop then needs about 73 A of a 60 A limit |
| 1, 2 | Close the turning brake ten times cool, ten times warm | **Uphold with correction** | Ten beats two by far. Heat must come from the coil or motor. Record torque too, not only time |
| 2 | "7 to 10% drift" as the size to expect | **Not upheld** | A 32-tonne railcar's shoes say nothing about our size. The brake maker's own 10 to 30% does |
| 3 | Write down how the arm arrived | **Uphold with correction** | Measure both ways. Expect about 12 and 15 A; 11.4 and 15.6 A are the limits |
| 3 | The rule "two or more outside means the model is wrong" | **Uphold the objection** | Even with ten independent readings it would accuse a right model 26% of the time |
| 4 | Fixed error of about ±10% in torque per ampere, in the model | **Uphold as an estimate** | It moves the holding current by as much. It does not change a brake stop |
| 4 | Bench pass mark fails "a healthy motor 12% off" | **Uphold with correction** | Mark too narrow, but not because of the 3 to 12% test gap |
| 5 | Add motor drag; widen the friction pass mark | **Uphold with correction** | Sums right. Start the range at 0, and measure the bare motor instead of only widening |
| 5 | Speed friction 0 to 0.2 N·m·s/rad | **Uphold, low priority** | At most 0.9 N·m at top speed |
| 6 | Put 0.3 to 10 ms of delay in each machine | **Not upheld for the main range** | No effect on the frozen stop, none on the board. Keep as a stress case, and measure it |
| 7 | Keep the friction law, no network first | **No change needed** | Not rechecked |
| 8 | Card E, hand sum against simulator | **Uphold, low priority** | My sum gives 96 against 102.9 mm: 7% |
| 9 | Cobot stop as a yardstick | **Not upheld as a yardstick** | The three printed figures do not fit a steady braking stop |

## Details

### Finding 1: distances, redone with our own friction law

The report uses a fixed 2.66 N·m of friction. Our model's friction is 0.61 N·m plus 11.9% of the torque through the gear. When the brake works, that torque rises, so friction helps more.

- Write J for all inertia and Jl for the part after the gear. Then acceleration = (brake − 14.62 N·m) ÷ (J − 0.119 × Jl).
- Load at the hand: 0.833 − 0.119 × 0.705 = 0.749 kg·m². Locked example: 0.308 − 0.119 × 0.18 = 0.287 kg·m².

| Case, from 4.7 rad/s | 21 ms free | 7 ms half torque | Full torque | Hand | Report |
|---|---:|---:|---:|---:|---:|
| Locked, 60 N·m | 0.110 rad | 0.039 | 0.092 | **96 mm** | 98 |
| Load at hand, 60 N·m | 0.103 | 0.035 | 0.204 | **137 mm** | 145 |
| Load at hand, 42 N·m | 0.103 | 0.036 | 0.349 | **195 mm** | 208 |

Last row in steps. Free: 14.62 ÷ 0.749 = 19.5 rad/s², reaches 5.11 rad/s. Half: (21 − 14.62) ÷ 0.749 = 8.5 rad/s², down to 5.05 rad/s. Full: 27.4 ÷ 0.749 = 36.6 rad/s², so 5.05² ÷ 73.1 = 0.349 rad.

**The order of the cases and the conclusion stay the same.** The report's figures are 2 to 7% long, which is the careful side. The fixed-friction sums themselves are right. Both versions keep gravity at its level value and leave out the gear's spring.

**Is the hot row realistic?** The maker takes off 30% only from 100 to 120 °C (mayr B.8981.EN p. 15). The holding coil makes 6.7 W (same page). A brake beside a 110 °C winding could get there in long work. It will not on bench day. Treat 195 to 208 mm as a stress case.

**Two consequences the report leaves out:**

- **The healthy stop changes too.** The robot computer slows at 100 rad/s² (`joint/host.py` line 6). Gear torque: 17.28 + 0.705 × 100 = 87.8 N·m. Less friction 11.1, plus rotor 12.8: 89.5 N·m, or 89.5 ÷ 1.225 = **73 A against a 60 A limit**. The drive alone manages about (73.5 − 14.6) ÷ 0.749 = 79 rad/s². So choose a gentler planned stop before card D, or "further than the planned stop" loses its meaning.
- **The torque sensor gets more.** With the strongest brake (105 N·m): 90.4 ÷ 0.749 = 121 rad/s², so 17.28 + 0.705 × 121 = **102 N·m** through the flange, before any ringing. The locked example gives 74 N·m by the same sum. The chosen flange is the 100 N·m size (`data.py`, "force"). Check its overload limit before ordering. I did not open its data sheet.

### Findings 1 and 2: ten stops, cool and warm

- **Why ten:** the 95% uncertainty of an average is 9.0 times the scatter with two tries (12.7 ÷ √2) and 0.72 times with ten (2.26 ÷ √10). Two tries cannot show a spread.
- **Ten stops do not make a brake warm.** One hard stop puts about 10.6 + 14.6 × 0.35 = 16 J into it. Ten give 160 J. The brake weighs 0.52 kg. With steel's roughly 460 J/kg·K (textbook value, not from the maker), that is **0.7 °C**.
- **So say how to warm it:** leave the coil powered or warm the motor, and write down the brake's temperature. The maker allows 200 J for each of ten stops in a row (p. 16), so energy is no obstacle.
- **Time alone is the smaller unknown.** For the load at the hand, 1 ms more delay adds about 5.0 × 0.4 = 2 mm. A torque 10% lower adds about 13 mm: 45.4 falls to 39.4 N·m, so 0.204 rad becomes 0.235. The present bench step reports the time until 2 N·m. It should also report the torque while slipping.
- **Card A's sums are right:** 1.96 + 0.84 = 2.80 rad at 4 N·m and 2.57 rad at 5.5 N·m. But a 10% torque change moves the total by only 3%. Read the slope of the slowing, not the total angle.

### Finding 3: holding current

- Load 17.28 × cos 0.3 = 16.51 N·m. Friction 2.57 N·m. One ampere gives 0.0817 × 15 = 1.225 N·m. Limits: **11.4 and 15.6 A**, middle 13.5 A. Upheld.
- Servo logs in `topics/LEGRATIO.md` show joints resting at 67 to 79% of the band after lifting and 67 to 93% after lowering. That gives 14.9 to 15.1 A and 11.5 to 12.1 A. The logs are from small hobby servos.
- **Would our drive do this?** Yes. The model has no slow-correcting term (`ki` is 0). Friction of 2.57 N·m against a stiffness of 400 N·m/rad leaves up to 6.4 mrad, or 2.6 mm at the hand, uncorrected.
- **Why both ways is better:** (15 + 12) ÷ 2 = 13.5 A gives weight over torque per ampere without friction. Half the difference, 1.5 A or 1.8 N·m, is the friction.
- Motor drag widens the band. With 0.8 to 2.5 N·m more, the limits become 10.7 and 16.3 A, up to 9.3 and 17.6 A. **So the locked range can be left on both sides by a healthy joint.**
- **The "two or more" rule:** each range holds 90% of machines. For ten independent readings, 1 − 0.9¹⁰ − 10 × 0.1 × 0.9⁹ = 1 − 0.349 − 0.387 = **0.26**. For the bench's six readings it is 0.11. Our readings share one brake and one friction, so the true figure differs, but the rule is too strict either way.

### Finding 4: torque per ampere

- **The 12% case is a stalled motor against a motor spun by a drill.** [2202.12395](https://arxiv.org/abs/2202.12395): 0.105 ± 0.002 and 0.094 ± 0.002. The authors point to an imperfect voltage shape. They say the two should be equal in an ideal motor.
- **Our bench uses neither test.** It takes electrical power that becomes motion, divided by speed and current (`studies/benchday/fits.py`, `magnets`). By conservation of energy that is the torque the motor really makes, drag included. So the gap between two test methods does not carry over to that reading.
- **The mark is narrow for a simpler reason.** A value passes only if its whole range is inside 0.0755 to 0.0865, and the typical range is ±2.2%. So the true value must lie between about 0.0772 and 0.0846. That is **7% below the listing but only 2% above it**. The bench day is cool, so the 5% allowance for heat does not help.
- The [maker's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) gives no tolerance for 100 rpm/V or 0.083 N·m/A. The listing is just 8.27 ÷ 100.
- **Better change:** widen the mark on the high side, and compare with the bare motor's own spinning test as well as the listing.
- **Units:** the same page counts amperes as phase amplitude, which means peak. moteus also uses peak. The two agree, and the RMS trap concerns other makers' listings.

### Finding 5: motor drag

- Sums upheld: 0.1272 × (0.84 ÷ 0.646) × 15 = 2.5 N·m. The others give 1.6 and 0.8. A gimbal motor in the same file gives 0.00822 × (0.84 ÷ 0.193) × 15 = 0.5, so the low end is not firm.
- Speed part upheld: 0.001829 × 225 ÷ 6.283 = 0.066 N·m·s/rad.
- **Do not count it twice.** Our 0.61 N·m comes from a complete actuator, motor included. So added drag starts at 0, as card D has it, not at 0.8.
- **The pass mark is still wrong.** 0.61 + 0.8 = 1.4 N·m against 1.0 on the page. The file `marks.json` now says 1.05, which changes nothing here.
- **Widening alone blinds the test.** A mark of 3 N·m would also pass a bad gear. Spin the bare motor first and subtract. The expected current is 0.053 to 0.17 N·m ÷ 0.083 = 0.6 to 2.0 A.
- It barely matters for stops: 2.5 N·m takes 145 to 137 mm in the report's method.

### Finding 6: delay

- 4.7 × 0.0075 × 0.4 = 14 mm is right as a **lag behind the plan**.
- **It adds nothing to a frozen-drive stop.** No order matters once the drive is frozen. The board and brake decide.
- **It does not make the board stop a healthy joint.** `outside/boards.py`, `think`, compares the joint angle with the order it heard on the bus. A late computer sends a late order, and the board hears the same one. [WATCHMORE](../../topics/WATCHMORE.md) also lists "orders late" among the faults that no rule notices.
- So the "false stops from about 9 ms" in card D, (0.100 − 0.057) ÷ 4.7, holds only for delay **after** the wire: inside the drive or in the board's own sensor.
- The 7.5 ms was fitted on robots whose learned controller sits in the loop. Our position loop runs inside the drive, so a late order shifts the motion and does not shake it.
- **Better change:** time an order from the computer to the first current on the bench. Use a few milliseconds as one stress case.

### Finding 9: the cobot

- The page does say 0.60 rad and 500 ms for the shoulder (read through a page tool).
- Any stop that brakes steadily from 3.14 rad/s for 0.5 s covers at least 3.14 × 0.5 ÷ 2 = 0.79 rad. The page's 0.60 is less. The base (0.21 rad in 210 ms, at least 0.33) and elbow (0.21 in 350 ms, at least 0.55) do not fit either.
- So the time may include settling, or the speed was lower. The page does not say which.
- The report also compares unequal speeds. From 3.14 rad/s our joint gives about 0.20 to 0.28 rad, not 0.25 to 0.52. The machines differ too much for this to test our model.

## What should come first

1. Bare motor: drag current and torque per ampere, no arm.
2. Card A: brake and flywheel, cool, then warmed on purpose. Record the slope.
3. Holding both ways, only in the last bench step, with nobody within reach.
4. Card D only after 1 and 2, with a planned stop the drive can really make.

## What I did not check

- The railcar tables, the Rainbow table, the U8 paper, the exoskeleton and small-arm papers, and the 7.5 ms paper. I judged only whether they carry over.
- The simulated 102.9 mm. I could not run it.
- The brake's coil inductance, which sets the upper end of the 24 to 32 ms.
- How warm the brake really gets. No source found in our files.
