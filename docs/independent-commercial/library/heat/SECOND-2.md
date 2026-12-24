# Heat: second check 2 of 3, physics and engineering

*2026-12-23. Reading and hand arithmetic only. Nothing was run or measured. I did not read the other SECOND pages.*

## The answer

**The arithmetic in the report is sound. Two of its conclusions are not.**

- **Do not narrow the motor taper from 20 to 5 °C.** The "bad-day failure" is a 3% cut in current, and friction covers it. The joint does not drop.
- **Do not use 2.4 K/W as the pass line for the first motor.** Our own model expects 2.55, so the motor would fail a test it should pass. Judge it at about 2.7, with 3.6 if the easing program runs.
- **The hottest-winding test can miss the hottest winding.** Its wiring is right only for a star-wound motor. The maker does not say which winding this motor has.

**Three changes stand:** correct the sensor, put our current limit after the factory taper, and treat a stopped arm fan as a fault.

*Taper: the range of temperature over which the drive lowers its current. K/W: degrees of rise per watt. Easing: our program that lowers the motor's torque at rest until the joint just holds. Bad day: 10% weaker motor, 30% more winding resistance, twice the gear friction.*

## Verdicts

| Finding | Change | Verdict | My evidence in one line |
|---|---|---|---|
| 1 | Correct the motor sensor | **Uphold with correction** | Real 110 °C reads 94.8; the stop comes at 127.5. The 15,800 Ω fix cuts about 3.5 °C early, so a settable constant is better |
| 2 | Narrow the taper to 5 °C | **Not upheld** | At 2.55 K/W the drive settles near 19.7 A against 20.3 A wanted. The load alone needs 15.5 A |
| 3 | Rerun drive heat with 60, 20, 5 A; apply our limit after the factory taper | **Uphold** | n1 holds 9.6 A instead of about 15. It matters for n1 and c1, hardly for x1 |
| 4 | Buy one M8325s first | **Uphold** | Scaled figures run from 1.3 to 5.7 K/W, which spans pass and fail |
| 4 | Pass line 2.4 K/W | **Not upheld** | Below our own prediction of 2.55. It also assumes the worst friction for ever |
| Card A | One lead in, two leads out | **Uphold with correction** | Gives 4 : 1 : 1 heat in a star winding, but 1 : 1 : 0 in a delta winding |
| 5 | Plan airflow through the motor | **Not upheld as a default** | Every measured outrunner scales to 2.7 or less. Decide after the test |
| 5 | "18 A covers the expected hold" | **Uphold with correction** | The tab names no motor, no air temperature and no standstill. In 40 °C air 18 A becomes about 16.3 A |
| 6 | Stopped arm fan is a fault | **Uphold with correction** | True at 40 °C with our 20 A setting. There are about 95 s to act. Finding 3's firmware fix removes it on expected values |
| 7 | The bad day fails by 10% at 32 mΩ | **Not upheld** as a failure; **uphold** measuring it | It adds 30% on top of a reading that is already 33% high |
| 8 | 60 A is safe for the magnets, a short may not be | **Uphold with correction** | Sums agree. The 21% applies only if all 60 A opposes the magnets. No design change |
| 9 | Torque loss nearer 5% than 25% | **Uphold with correction** | 60 A raises total winding flux by about 2%. It cannot show how full the iron already is. The torque test still decides |

## Details

### Finding 1: the sensor

**The error is real.** I redid it with moteus's own 32-step table (`vendor/moteus/fw/thermistor.h`).

- Real 110 °C: 10 kΩ × exp(3435 × (1/383.15 − 1/298.15)) = 776 Ω.
- The divider gives 4096 × 10000 / 10776 = 3801 counts.
- Table points are 84.8 °C at 3712 counts and 99.2 °C at 3840. The reading is **94.8 °C**.
- A reading of 110 °C needs 3892 counts, or 525 Ω. That is a real **127.5 °C**.
- The [maker's page](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) says "NTC 10k 3435". I opened it.

**The 15,800 Ω fix is right at the stop but early at the cut.**

| Real | Reads after the fix |
|---:|---:|
| 25 °C | 35 °C |
| 86.5 °C | 90 °C, the cut begins |
| 98.2 °C | 99.9 °C |
| 110 °C | 110.8 °C |

- *Correction:* we plan our own firmware anyway. Make the constant 4050 a setting. That is exact at every temperature, apart from about 1 °C of table error.
- *Limit:* this corrects the sensor, not its position. At standstill it may touch a cooler winding.
- *Not covered by the report:* the arm's be8108 also has a 110 °C stop on our list. Its sensor needs the same check.

### Finding 2: the taper

**The formula is right, and so is 2.40 K/W for 20.3 A.**

- Allowed current: 60 − 80 × (T − 90) / 20. At 20.3 A, T = 99.9 °C.
- Heat: 1.5 × 0.0312 × 20.3² = 19.3 W, times 1.295 for hot copper = 25.0 W. Then 60 / 25.0 = 2.40 K/W.

**But crossing that line does not drop the load.** I solved for the steady state at our model's 2.55 K/W.

- Try 19.8 A: 1.5 × 0.0312 × 19.8² × 1.295 = 23.8 W. Rise 60.6 K, so 100.6 °C.
- The drive allows 19.8 A at 100.05 °C. The two meet at about **19.7 A and 100 °C**.
- That is 0.6 A, or 3%, below 20.3 A.
- The 20.3 A is load plus all the doubled friction. The load alone needs 17.28 / 15 / (0.083 × 0.9) = 15.4 A.
- So the motor gives up a little of the friction part, and friction then holds. This is what our easing program does on purpose.

| Current at rest | Case | Limit with the 20 °C taper |
|---:|---|---:|
| 20.3 A | All the doubled friction | 2.40 K/W |
| about 19.1 A | Three quarters of it, near what the hobby servos in `topics/LEGRATIO.md:134-138` did after a lift | about 2.7 K/W |
| 16.7 A | Eased: load plus 8% | about 3.6 K/W |
| 15.5 A | Load only | about 4.2 K/W |

**A narrower taper is the worse failure.** At the stop temperature the firmware goes to fault and torque ends at once (`bldc_servo_control.h:1798-1802`). A 20 °C taper gives a slow fade with room for sensor error. A 5 °C taper leaves about the size of the sensor error itself.

*Keep 20 °C. If more room is wanted, use easing at 15:1.*

*Confidence:* high on the sums. Medium that friction behaves this way in our gear: the servo logs are from small, different gears.

### Finding 3: our current limit moves the drive's taper

**Upheld, and it is the most useful finding.** The code multiplies the taper by `max_current_A` (`bldc_servo_control.h:1021-1029`).

- n1, 5 V fan, 37.8 V, 20 kHz: heat = 1.603 + 0.107·I + 0.01525·I². I checked the maker's table at `mpat.html:3019-3040`.
- Our 20 A: at 9.6 A heat is 4.04 W, the board is 56.5 °C, and the drive allows 9.6 A. They meet.
- Delivered 100 A: at 15.2 A heat is 6.75 W, the board is 67.7 °C, and the drive allows about 15 A. They meet.
- Arm, bad day: 6.0 A puts the board at 51.5 °C. A 16.5 A burst is allowed up to 52.2 °C. Room: **0.7 °C**. With 10% more drive heat the burst is cut by about 4%.
- c1 without a fan, 13:1: the board is at 54.3 °C and 3.64 A is allowed, against 3.6 needed. No room.

**The x1 is barely affected.** At 15:1 its board sits near 59 °C, and its board taper starts at 90. For a 41 A standing burst the junction limit falls from about 129 to 121 °C. Scaling the pessimistic case by hand gives about 100 °C.

**The firmware fix is safe for the board.** The smaller of "our limit" and "factory taper" is never above what the maker already allows.

- *Added point:* apply it to the motor taper too. With the factory 120 A, 20.3 A would be allowed up to 104 °C instead of 100. That recovers about half of finding 2 with no change to the taper.

### Finding 4: one motor first, but with a fair pass line

**Buy one first: upheld.** No arithmetic can replace this test.

**A line of 2.4 K/W is wrong for a purchase decision.**

- Card A itself predicts a 43 °C rise at 20 A. That is 14.4 W × 1.17 × 2.55 K/W. So the card expects 2.55 and fails anything over 2.4.
- *Use instead:* under 2.7 passes at 15:1 without easing. From 2.7 to 3.6 passes only with easing. Over 3.6 needs airflow or a higher ratio.
- The 2.7 line rests on hobby-servo friction. Step 3 in `topics/LEGRATIO.md` measures ours.

**The wiring in card A assumes a star winding.** The maker's "phase-neutral" values do not prove it, because a delta motor can be described the same way. The maker's page does not state the winding.

| Feed | Heat split, star | Heat split, delta |
|---|---|---|
| One lead in, two joined out | 4 : 1 : 1 | 1 : 1 : 0 |
| One lead in, one out | 1 : 1 : 0 | 4 : 1 : 1 |

- In the wrong case the hottest winding gets half the heat instead of two thirds. Its extra rise over the case reads 25% low.
- *Fix:* run both feeds at equal heat and keep the hotter result. For 14.4 W cold, use 20 A in the first and 17.3 A in the second.
- The published U8 test used two leads because that motor is delta wound ([Lee and others](https://par.nsf.gov/servlets/purl/10297861), footnote 1 and Table I). I read it directly.

### Finding 5: motor airflow

**Airflow would help, but nothing shows 15:1 needs it.**

- The report's own measured outrunners scale to 1.3 to 2.7 K/W. Its closed plastic case scales to 3.3. With easing the limit is about 3.6.
- The gain it cites, 1.42 times less resistance, gives √1.42 = 1.19 times the current. That sum is right. *Added after the audit:* the same paper also measured 1.20 times, which gives about 1.1 times the current.
- The maxon figure of 5.7 K/W would fail. It is a rating, not a test, but it is why the motor test comes first.
- *Do instead:* leave space for a duct. Decide after the test. A sealed printed case is still a bad idea.

**The 18 A and 30 A are our sums, not published ratings.**

- I opened the [derating tab](https://docs.google.com/spreadsheets/d/12vzz7XVEK6YNIOqH0jAz51F5VUpc-lJEs3mmkWP1H4Y). It lists 0.3 for no airflow and 0.5 for good airflow. It names no motor, no temperature and no current. Its lowest speed is 0.025, not zero.
- If 18 A means 110 °C in 25 °C air, it implies 85 / (11.7 W × 1.33) = 5.5 K/W. The 40 A rating implies 1.1. A factor of five suggests a general rule, not a test of this motor.
- In 40 °C air, 18 A becomes 18 × √(70/85) = 16.3 A. The expected hold is 16.1 A. That is no room, not "covered".

### Finding 6: a stopped fan on the arm

**Upheld at 40 °C with our present settings.**

- Bare n1 at 1.7 A: 1.83 W × 11.7 K/W = 21.4 K, so 61.4 °C. The drive allows 1.7 A there.
- 1.7 A gives about 1.5 N·m at the joint. The load is 3.2 N·m.
- Time to the first loss of hold: 120 s × ln(18.2 / 8.3) = **about 95 s**.

**Two corrections.**

- With our limit applied after the factory taper, 4.5 A is allowed up to 69.9 °C. The board settles at 68 °C. The expected hold then survives a dead fan, by about 2 °C. The bad day (6.0 A) does not.
- In a 25 °C room the arm holds either way. So this is a timed fault, not an instant stop. Board temperature, which the drive already reports, can trigger it without a fan-speed wire.

### Finding 7: 32 mΩ

- 0.03200 Ω and 14.3 µH at 10 A are in the user's configuration. I opened the thread. It does not describe the cable.
- The extra 8 mΩ is small. By our estimate, 0.6 m of 16-gauge copper is 0.0172 × 0.6 / 1.31 = 7.9 mΩ.
- The "fails by 10%" case multiplies 32 by 1.3. The 30% already stands for a poor unit, so this counts it twice. At 32 mΩ with no extra, winding heat on the bad day is 2.6% higher than now.
- *Keep:* the four-wire test. It is cheap and settles the question.

### Findings 8 and 9: magnets and torque loss

- Magnet linkage: 0.083 / 30 = 2.77 mWb. Winding at 60 A: 0.594 mWb. Ratio 21%. Agreed.
- Short at 180 rad/s: 9.96 V / 44.7 mΩ = 223 A, of which 177 A opposes the magnets. Agreed.
- *Correction to 8:* in normal running the 60 A makes torque and sits crosswise to the magnets. It then loads one edge of each magnet, not the whole face. The 21% is the wrong-angle case.
- *On 9:* crosswise flux adds as √(1 + 0.21²) = 1.02. For the be8108 the same sum gives 1.87. That supports a small loss here. It does not exclude teeth that the magnets alone have nearly filled.
- Neither finding changes a purchase or a setting.

## What I would change first

1. Firmware: add a motor sensor constant, and apply our current limit after the factory tapers.
2. Settings: keep the 20 °C motor taper. Turn easing on at 15:1 as well.
3. Light job: rerun the n1 and c1 heat study with 20 and 5 A.
4. Bench: one M8325s, both feeds, with lines at 2.7 and 3.6 K/W.
5. Arm: a fan fault that reaches a rest pose and closes the brake within about a minute.

## What I could not check

- Where the M8325s's sensor sits, and whether its winding is star or delta.
- Any cooling figure measured on this motor.
- The maxon sheet, the Sandia fan test and the N52 sheet. I used the report's figures for those.
- The x1's burst with our 60 A limit, beyond a hand scaling. The rerun in finding 3 settles it.
