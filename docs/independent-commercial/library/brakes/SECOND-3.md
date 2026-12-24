# Second look 3 at the brake report: what should a builder really do differently?

2026-12-23. Reading and hand sums only. Nothing was run, built or measured. Question asked of every change: if the finding is true, does the change fix it, what does it break, do we already have it, and is something cheaper?

**Answer.** Nothing changes in what we buy or in the choice of drive. Four changes are worth making, all cheap: a stronger and slower push test, a slip limit taken from a measurement, a dry wall beside the brake, and an arm brought to rest before an ordered stop. The 45 ms simulation should not come first. The brake check after an emergency stop should not be added.

## Table

| Finding | Change proposed | Verdict | Own evidence, short |
|---|---|---|---|
| 1 | Push test at 1.3 times the load, 1.5 N·m at the motor, held 1 to 5 s | **Uphold with correction** | Source text confirmed. But 1.5 N·m must be the sum of motor and gravity *at the brake*, and our start order runs the test before the drive has power |
| 1 | Repeat after 8 hours or a shift | **Uphold with correction** | DGUV item 2.2 confirmed. STOPBOARD line 355 is about another test, so it is no contradiction |
| 2 | Measure a good brake's turn before setting the slip limit | **Uphold with correction** | mayr's 5° confirmed. No new bench is needed: BENCHDAY step 4 pushes already. Its ramp is too fast and may itself reject a good brake |
| 3 | Add 45 ms to the simulated brake times | **Not upheld as a first job** | 90 to 108 ms has already been simulated. What 45 ms really touches is the reset timer |
| 4 | Correct the drop to 16 mm at 32 ms | **Uphold**, a page correction only | Recalculated: 16 and 32 mm |
| 5 | Seal between greased gear and brake | **Uphold with correction** | Maker's text confirmed. Use a wall or a non-touching shield, not a rubbing lip |
| 6 | Ordered stop: drive stops the arm first | **Uphold with correction** | Do it in the robot computer. The board must still close the brake at the order |
| 7 | Do not count on a guaranteed 20 ms brake | **Uphold**, wording | Kendrion's definitions confirmed |
| 8 | Study a brake check before the reset | **Not upheld** as a design change | We already have it for ordered stops. After the stop button it would need a way round the hardware latch |
| 9 | Keep the brake on the motor side | **No change** | HOLDARM already says so |
| Table row | Counterweight does not help a broken coupling | **Uphold** | HOLDARM: 28 of 300 held |
| Table row | BENCHDAY: push at most 3.2 N·m | **Not upheld** | It would make the 3.6 N·m pass mark impossible to reach |
| Table row | "Below 1200 V", and 200 V would do | **Not upheld** as a change | Gains about 3 mm of drop |
| Table row | HOLDARM tables are empty | **Not upheld** | They are filled today |

## Details

### 1. The push test: right size, but three things are missing

**Confirmed.** [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), items 2.2 and 2.3, gives 1.3 times the load torque and 8 hours or a shift at the latest. The [mayr leaflet](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf), p. 1, gives a factor of 1 to 1.3 and a hold of, for example, 1 to 5 s. It also asks for the brake's minimum to be above 1.25 times the test. Ours: 1.25 × 1.5 = 1.9 N·m, against 3.6 N·m warm. That fits.

**Does it help?** Yes, a little. A test at 1.0 passes a brake with 1.15 of its 4 N·m left, which is 29 %. A test at 1.3 asks for 38 %. The cost is about 4 A more for a few seconds (1.15 / 0.083 = 14 A, 1.5 / 0.083 = 18 A).

**Correction A: say where the 1.5 N·m acts.** With the arm level, gravity already puts 17.3 / 15 = 1.15 N·m on the brake.

| Motor pushes | On the brake |
|---|---:|
| 1.5 N·m, arm hanging | 1.5 N·m |
| 1.5 N·m upwards, arm level | 0.35 N·m: a nearly dead brake passes |
| 1.5 N·m downwards, arm level | 2.65 N·m, and a dead brake lets the drive throw the arm down |

So test with the arm **hanging or resting on a stop**, and count the sum at the brake. The brake sits on the motor shaft, so the gear is not loaded by this push. STOPBOARD line 255 already says "count gravity in". A bare "1.5 N·m at the motor" would lose that.

**Correction B: our start order cannot run it.** STOPBOARD, power-up, runs the start test in step 2, with drives in reset and the branch off. The branch comes on in step 3 and the drives wake in step 4. A push needs both. Split the test: wiring checks in step 2, the push between steps 4 and 5, with all brakes still closed. The virtual joint does not contain the start test, so no simulation would have shown this.

**Correction C: keep it inside the existing limits.** BOARDFIRMWARE lines 42, 43 and 148 reset a drive that is awake against a closed brake after 10 s, or once the joint moves more than 0.05 rad. A slow rise plus a hold of up to 5 s fits in 10 s for one direction. No exception to that rule is needed.

**Interval.** STOPBOARD line 355 asks for one start per working day because of hidden pairs that stop the supply cut. That is a different test. Add the brake interval beside it. On a robot that stands on its legs, a loaded joint can be tested only in a supported pose. So "due" should mean "test at the next safe pose, and refuse new work after that", never "test now".

### 2. The slip limit: measure it with the step we already have

**Confirmed.** The leaflet, p. 1, wants the allowed angle to be at least twist, plus play, plus 5° of rotor turn. `hold.py` line 25 has `motor=.004` rad at the joint: 0.004 × 15 = 0.060 rad = 3.4° at the motor.

**What a false alarm does.** The code goes to "keep": the drive takes the load back and calls for help. The arm does not fall by itself. HOLDARM warns that an outside push in that state can make the board cut the drive. So this is a nuisance, not a new fall by itself.

**Do not simply raise the number.** The same constant also decides "the drive pushes the motor through its brake" (`hold.py` lines 63, 70 and 82). Raising it weakens that rule too. Give the slip its own constant.

A slip limit of 7° costs little: 7° / 15 = 0.47° = 0.0081 rad, or 3.3 mm at the hand. The separate limit on the arm, 0.012 rad or 4.8 mm, still stands behind it.

**Card B is mostly BENCHDAY step 4.** That step pushes the motor against the closed brake both ways and records the angle. Only the evaluation of the angle is missing.

**But that step is too fast.** This is my code reading and hand sum, not a run:

- `steps.py` line 77 rises to 4.3 N·m in 280 ms and holds for 25 ms. The leaflet suggests 1 to 5 s.
- `fits.py` line 103 calls it slip when the motor has moved over 0.05 rad (2.9°) and turns faster than 0.25 rad/s.
- If a good brake turns 5° evenly up to 4 N·m, it takes 4.0 / 4.3 × 280 = 260 ms. That is 0.087 / 0.26 = 0.33 rad/s. **The kit would call a good brake slipping.**
- With a rise of 2 s it is 0.087 / 1.86 = 0.05 rad/s, well below the limit.

So change the ramp first, then measure. Confidence: medium, because nobody knows whether the 5° occurs or grows evenly.

### 3. The 45 ms case: already bracketed

- STOPBOARD line 296 lists a slow brake of 89.9 to 108 ms, when only one switch opens. The virtual joint ran it ("brake minus switch stuck on"). All 16 machines stopped, at a random moment and at top speed. The hand went up to 102 and 73 mm beyond a healthy stop.
- With a frozen drive as well, all 16 stopped too, up to 324 mm further.
- So 45 ms will not bring falls that 90 ms did not bring. It only gives a distance in between. A heavy run of priority 1 is not justified.

**What 45 ms really touches.** The first delay timer resets the drives 45 ms after the brake order, with a spread of 33.9 to 56 ms (STOPBOARD line 297). That was chosen for a grip within 31.9 ms. If the real brake needs 45 ms, a fast timer lets go 11 ms before the grip. **Cheaper change:** keep that timer's resistor easy to change, and set it after BENCHDAY step 6 has measured the delay. The careful handover waits 180 ms and is not affected.

### 4. The drop from rest: recalculated

Free fall: 17.3 / 0.308 = 56.2 rad/s². Braking: (60 − 17.3) / 0.308 = 138.6 rad/s². Angle = ½ × 56.2 × (1 + 56.2 / 138.6) × t² = 39.5 × t². At 32 ms: 0.040 rad, 16 mm. At 45 ms: 0.080 rad, 32 mm. This treats the brake as nothing before the grip and full after it.

It changes a sentence in `NEEDS.md`, not a part. The larger old number was the cautious one, so no builder was misled into danger.

### 5. Keep the brake dry: yes, but not with a rubbing seal

**Confirmed.** mayr B.8981.EN p. 13: the brake is for dry running and loses its torque on contact with oil or grease. Section 6 forbids oily surroundings. Its mechanical protection is only IP20.

**Already handled?** No. I searched the topic pages, the gear library and `PARTS.md` for seal and grease. `PARTS.md` says that the hub for the brake rotor sits on the shaft that enters the gear, and that nothing is drawn yet. So the change costs one line in a drawing that does not exist.

**New failure.** A rubbing lip seal on the motor shaft adds friction that the gear multiplies by 15. As an example only, 0.02 N·m there is 0.3 N·m at the joint, about as much as the lowest fixed gear friction that BENCHDAY accepts (0.2 N·m). A fixed wall with a small gap, a thrower disc and a drip path add none. Whether the gear kit leaks at all is unknown.

The push test finds a greasy brake only at the next test. The wall and the test are both needed.

### 6. Let the drive stop the arm: in the robot computer, not in the board

**Confirmed.** DGUV item 1.6 prefers a controlled stop to save the brake, *if the risk assessment permits it*. mayr p. 19 calls the brake a holding brake with a limited number of emergency stops and not suitable for regular stopping.

**Wear is a weak reason here.** One stop uses about 8 J. The maker allows 200 J per stop and 1000 such stops (p. 16).

**Danger of the change as written.** If the board waits for the drive before it closes the brake, a fault during the wait finds the brake open. HOLDARM shows a near case in simulation. Its first version closed the second brake only after the handover had failed, a longer wait than this one. A coupling that broke during the stop then dropped 6 of 20 arms, against 0 of 20 when both brakes closed at the order.

**Cheaper change, nothing in the board.** The robot computer brings the arm to rest, then asks for the stop. The board still closes the brake at the moment of the order and trusts nobody. For an order that comes while moving, our virtual joint already lets the healthy drive slow the arm while the brake closes.

### 7. No guaranteed 20 ms brake: change one sentence

**Confirmed.** Kendrion's manual, p. 45, defines tc1 as mechanical closing and a separate tc2 for the torque. mayr p. 18 calls his times means with ±20 %.

`RECOMMENDATION.md` line 113 says "buy a fast one". A builder would look for a part that nobody promises. Better: "plan with 53 to 106 mm, fit the clamp, and measure your brake". Whether every other maker was searched I could not check.

### 8. A brake check after an emergency stop: no

**Confirmed.** The [UR page](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/UR20/serv-man-safe-brake.htm) says the brakes are checked before the motors lose power, also after an emergency stop, and power stays on if one did not engage.

**Why we should not copy it now.**

- **We already have the useful part.** HOLDARM's handover does this for every ordered stop. It cut falls with a dead brake from 18 to 5 of 20.
- **Our stop button works without a program.** It drops the "run" latch, and timers do the rest (STOPBOARD, block table). Holding power on after the button needs a way round that latch. That is a new path by which a stop can fail.
- **It keeps a possibly broken drive alive.** HOLDARM: with a frozen motor angle sensor the drive stayed on for up to 275 ms, against 35 ms without a handover (worst of 7 machines).
- **The cheaper cover exists.** The push test finds a dead brake before work. People should use the ordered stop for daily work and keep the button for emergencies.

What stays open: a brake that dies between tests, together with a pressed button. With one brake the arm falls. HOLDARM's answer is a second holder, not a longer drive.

### Rows from the report's own list

- **Counterweight: uphold.** HOLDARM's table: held within 100 mm in 287 of 300 slipping gears, but 28 of 300 broken couplings. `PROTECTION.md` line 198 offers it for both. A builder could buy 9 kg of the wrong protection. The same holds for a spring alone (9 of 300). Name a brake after the gears for a coupling.
- **BENCHDAY 3.2 N·m: not upheld.** The pass mark is 3.6 N·m, so the push must exceed it. mayr's manual p. 25 allows a slow push up to the lower tolerance limit. Step 4 is a one-time measurement. Keep it, make it slower, and do not repeat it daily.
- **200 V instead of 68 V: not upheld.** By the report's own sum it saves about 3 ms. From 32 to 29 ms the drop falls by 39.5 × (0.032² − 0.029²) = 0.0072 rad, or 3 mm. The brake switches would need a much higher voltage rating.
- **HOLDARM tables empty: out of date.** They have numbers now.

## Order of work I would follow

1. Move the push test after the drives wake, and define it as torque at the brake. Paper work.
2. Slow the ramp in BENCHDAY step 4 and store the angle. Small code change.
3. Give the slip its own constant. Set it, and the first delay timer, from the bench.
4. Correct the three sentences: counterweight, "buy a fast one", 32 and 42 mm.
5. Draw the wall when the housing is drawn.

## Limits of this check

- I opened the mayr manual, the leaflet, the DGUV sheet, the Kendrion definitions and the UR page. I did not open the patents, the DC module sheet or the monitor manual.
- Results of our simulations are quoted from our pages, not repeated.
- The inertia of 0.308 kg·m² is taken from the report.
- The warning about the bench ramp comes from reading the code. It needs one test with a planted brake that turns 5° before it slips.
