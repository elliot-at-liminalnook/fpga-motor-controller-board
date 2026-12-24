# Text corrections: PROTECTION, ARCHITECTURE, FAULTTREE, NEEDS, RECOVER

**Proposal only: needs the owner's yes. Nothing applied.**

2026-12-23, third version, after an [independent review](PROTECTION-REVIEW.md). Written by reading and hand sums only. Nothing was run, built or measured. Every distance or count about our joints is our simulation or an estimate.

## Answer first

- **The main advice of all five pages stands:** a bought drive, something separate that watches it, a stop lead and a brake.
- **Two designs contradict each other.** RECOVER's gentle stop after a lost bus cannot finish with today's stop board (edit 1).
- **moteus notices a dead robot computer only in two of its modes** (edits 2 to 4).
- **An n1 needs newer firmware than ARCHITECTURE asks for** (edit 5).
- **The heavy-joint distances use a load that is too easy to stop.** With a real weight at the hand, a joint caught while lowering goes about 1.5 to 2 times as far, by hand (edits 16 to 26).

## How to apply

- **Old** is exact and occurs once in its page. Search for the text, because line numbers move.
- **Add after** keeps the old text and puts the new text straight behind it, after one space.
- **Insert before** puts the new text in front of the named text, as its own paragraph or list item.
- Never edit between `<!-- name -->` and `<!-- end -->`, and never change a table row of results. Programs write or compare them.
- PROTECTION and ARCHITECTURE are in the main folder. FAULTTREE, NEEDS and RECOVER are in `topics/`. Links below are written for the page that receives them.
- By reading, no edit here removes words that a test looks for. **No test was run.**
- In the sources, library files are relative to `library/` and code to `independent/commercial/`. "Opened" means read for this version or the one before. "Library" means the first source was not reopened.

## A. Wrong now, or a hazard

### 1. RECOVER 243: the agreed path and the stop board contradict each other
- **Insert before:** `**Rules 1 and 2 alone kept 40 of 40 up in the scored case**`
- **New:** `**This path does not work with our present stop board,** by code reading. When the drive's time-out acts, its health wire goes quiet. The board then orders the brake closed after about 0.23 ms and resets the drive about 3 ms later. If the board still hears the computer's questions but no answers, it closes the brake sooner, after about 8 ms of silence. A 20 ms permission, if legs use one, would also end the path early. The board, the health wire or the path must change, and the whole must be run again before anyone uses it.`
- **Why:** the path needs 30 ms at the last speed and a slow stop. The board ends it almost at once.
- **Source:** opened: `studies/faultwire/patches/0002-health-wire.patch`, `kHealthy` leaves out the time-out mode; `studies/boardfirmware/fw/decide.h` 12, 13, 71 and 92; `fw/stopboard.c` 17 and 203. Permission: `followup/permission-time-COUNT.md`. Confidence: high for each rule, medium for the whole chain, which nobody has run.

### 2. PROTECTION 156: the time-out does not work in every mode
- **Old:** `| Notices a silent host |`
- **New:** `| Notices a silent host, **only in position mode and "stay within bounds"**. Never use current, voltage, PWM or zero-velocity mode on a joint, nor a position order with its time-out switched off |`
- **Why:** in current mode the last current goes on after the robot computer dies.
- **Source:** opened: `vendor/moteus/fw/bldc_servo_control.h` 1805 to 1809. `patches/SECOND.md` item 6. Confidence: high, code reading.

### 3. FAULTTREE 48: the same gap
- **Add after:** `moteus checks those limits only when it controls position.`
- **New:** `The same goes for its command time-out: in current mode a moteus as delivered does not notice a dead robot computer.`
- **Why and source:** as edit 2.

### 4. NEEDS 170 and 172: what R01 and R05 mean on moteus
Two changes, to apply together.
- **Old:** `**Five rows need more care than the table shows.**`
- **New:** `**Six rows need more care than the table shows.**`
- **Add after:** `At 15:1 and 60 A, use about 8.7 ms loaded and 9.8 ms unloaded.`
- **New:** `R01's time counts until the torque ends. R02 covers the way to standstill. **R01 is not met by our present moteus patch:** after a reset through the pin, the drive obeys orders that are still streaming.` Then, as a new list item: `- **R05 on moteus** rules out current, zero-velocity, PWM and voltage mode, and a position order that switches its time-out off.`
- **Why:** R01 asks that torque stays off until a person restarts it. The rows themselves must not change: a test compares them with `studies/needs/proposed.tsv` and forbids product names there.
- **Source:** `patches/SECOND.md` item 1 and `followup/lock-after-reset.md`, library. Mode list as edit 2. Confidence: high for R05, medium for R01.

### 5. ARCHITECTURE 212: the firmware for an n1
- **Old:** ``**Before an n1 runs at this voltage, use `moteus_tool` to update it to firmware 1.1 or newer.**``
- **New:** ``**Before an n1 runs at this voltage, use `moteus_tool` to load firmware 1.2.1 or newer, never anything older than 1.1.2.** Joints with our stop and health wires need our patched build instead. Ask for board r1.3, and shade it from light without blocking its fan.``
- **Why:** the maker marks releases 1.1.0 and 1.1.1 as erroneous.
- **Source:** opened: `vendor/moteus/CHANGELOG.md` 32 to 56. `field/SECOND.md` items 1, 3, 6 and 8, 3 of 3. Confidence: high.

### 6. ARCHITECTURE 119: the 4 N·m brake after a landing
Two changes in one bullet. Leave the `4 × 14 × 0.9 = 50.4 N·m` sum alone, a test needs it.
- **Old:** `gets 26° where we get 40°.`
- **New:** `gets 26° where we get 40°. Both are for a light load. With a real weight 0.4 m out they become about 50° and 65 to 77°, by hand.`
- **Old:** `**But do not count on it after a hard landing:** in our [landing test](topics/REVENEW.md) it caught the leg in 9 of 9 cases at 1.28 m/s and in only 1 of 9 at 1.4 m/s.`
- **New:** `**But do not count on it after a landing:** in our [landing test](topics/REVENEW.md) it caught 9 of 9 at 1.28 m/s only with the maker's 20 ms. With the 24 to 32 ms we expect it caught 1 of 9 or none at 1.2 m/s, and at 15:1 at most 5. A 9 N·m brake caught at least 8 of 9 there.`
- **Why:** the 9 of 9 used a faster brake than we now expect.
- **Source:** opened: `topics/REVENEW.md` 71 to 88. First change: [the load](#the-load-behind-section-b). Confidence: medium, our simulation, and no results file holds it yet.

### 7. PROTECTION 77: a cut is not due after every reset
- **Add after:** `3. **Cut the supply 3 ms after the reset.** Never before it, and never together.`
- **New:** `This is the earliest moment, not an order to cut after every reset. On a robot, an early cut also takes power from healthy neighbours. A short opens the branch at once. When to cut otherwise is not decided.`
- **Why:** the library holds four rules for this. None of them wants a routine cut at 3 ms.
- **Source:** opened: `CONFLICTS.md` item 3; `debates/switch-per-FINAL.md`, conditions; `switch/SECOND.md` change 2. Confidence: high that it is open.

### 8. ARCHITECTURE 120: the same for the card
- **Add after:** `The parts list has no part for this delay yet.`
- **New:** `The 3 ms is the earliest moment, not an order to cut after every reset. When to cut a robot's branch is not decided, except on a short: then at once.`
- **Why and source:** as edit 7.

### 9. ARCHITECTURE 155: a branch switch that is stuck on
- **Old:** `| Open the main contactor. Fuse and thermal cut-out on the resistor |`
- **New:** `| Open the main contactor and switch the drain resistor off. A thermal cut-out on the resistor is too slow to count, and a fuse there is unproven. The board's 20 ms check is not usable yet, because it also trips on a clamp that works |`
- **Why:** when drives brake, they report negative power. The check then reads a healthy clamp as a stuck one.
- **Source:** `battery/SECOND.md` item 7, library. Opened: `CONFLICTS.md` item 4, which quotes `fw/stopboard.c` 160 to 164. Confidence: medium.

### 10. ARCHITECTURE 124: what a cut cannot do
- **Old:** `Reset cannot stop a drive with a shorted transistor or a failed gate driver.`
- **New:** `Reset cannot stop a drive with a failed gate driver, or one that shorts the battery. A single shorted transistor goes on dragging the motor after a cut.`
- **Why:** the drag is 24 N·m before the cut and 26 after, in our calculation. The cut only ends the feed from the battery.
- **Source:** `switch/SECOND.md` item 8, 2 votes. Opened: FAULTTREE 78. Confidence: medium.

### 11. PROTECTION 198: a counterweight does not hold a broken coupling
- **Old:** `That needs end stops, a counterweight or a brake after the gears.`
- **New:** `For a broken coupling only a brake after the gears holds the arm. End stops limit the fall. A counterweight helps when a gear slips, but does not hold an arm that has come loose.`
- **Why:** in our simulation a counterweight held 287 of 300 slipping gears, but only 28 of 300 broken couplings.
- **Source:** `brakes/SECOND.md`, page corrections, 3 of 3. Confidence: medium, simulation.

### 12. ARCHITECTURE 215: one brake over people
- **Old:** `| Certified torque-off drive **and** a brake |`
- **New:** `| Certified torque-off drive **and** a tested brake. Where people cannot be kept from under the arm in automatic running, two independent ways to hold the load |`
- **Why:** the guidance asks for redundant holding there. It accepts one tested brake for short set-up stays.
- **Source:** DGUV FBHM-005, Table 1; `standards/SECOND.md`, page corrections, 3 of 3. Confidence: high for the source. It is guidance for vertical factory axes, so using it for a robot is our choice.

### 13. FAULTTREE 139: fingers in a closing gap
- **Add after:** `A drop and a runaway count the same, which may be wrong for your robot.`
- **New:** `Do not count on any stop path here to protect a finger already in a closing gap. The best row still moves the hand 18 mm. By hand, a 15 mm finger is squeezed into the range where injury becomes possible after about 10 mm, if the force is high enough. No safe force is known.`
- **Why:** 2.6° × 0.4 m = 18 mm, on a level joint. 0.65 × 15 mm = 9.8 mm.
- **Source:** opened: `standards/REVIEW.md`, "The finger limit", which quotes [Hohendorff and others](https://d-nb.info/1194176852/34). Confidence: medium. The 15 mm finger is our assumption.

### 14. PROTECTION 143, 203 and 212: the firmware current check
Three changes, to apply together.
- **143, old:** `A trip that measures current directly would be tighter. That is the only case here for hardware inside the drive.`
- **143, new:** `A trip that measures current directly is tighter. Our [current check](topics/CURRENTCHECK.md) does it in firmware: 0.11 to 0.31 ms on c1 and n1 in the emulator, at full wrong voltage from 24 V. It has not run on hardware. It misses weak wrong voltages, needs a working processor, and can stop small motors in hard work. A hardware trip remains the case for a processor that fails.`
- **203, old:** `**Not by these faults, apart from the finger and arm current trip above.**`
- **203, new:** `**Not by these faults, with one open point.** For the finger and arm, try the firmware current check first. It needs a working processor and can stop small motors near top speed.`
- **212, add after:** `It does not on the finger and arm.`
- **212, new:** `Our firmware current check now covers strong wrong voltages there too, in the emulator.`
- **Source:** opened: `topics/CURRENTCHECK.md` 7 to 11 and the table "Time from fault to gates off". Confidence: medium. The vendor's code ran in an emulator with a simulated motor.

### 15. ARCHITECTURE 85 and 131: the currents of the heavy branches
- **85, old:** `**With the motors [Package](topics/PACKAGE.md) chose, two heavy joints can peak at 77 A on an empty battery, above this card's 60 A target**`
- **85, new:** `**With the motors [Package](topics/PACKAGE.md) chose and the 15:1 gear we start with, two heavy joints can peak at about 82 A on an empty battery, by hand. That is above this card's 60 A target**`
- **131, old:** `If the four heavy joints of a leg share one branch, 1.0 Ω is not enough: use 0.5 Ω or two branches`
- **131, new:** `Do not put a leg's four heavy joints on one branch, where 1.0 Ω is not enough. Give each leg two branches: the three hip joints, and knee with ankle`
- **Why:** 77 A belongs to 14:1. "0.5 Ω or two branches" is settled: two branches, 3 of 3.
- **Source:** `switch/SECOND.md` item 5, 3 votes; `debates/switch-per-FINAL.md`. Confidence: medium. I did not repeat the 82 A.


## B. The load is too light: labels until a rerun

### The load behind section B

The heavy example joint has 17.28 N·m of load but only 0.20 kg·m² of inertia. That is a weight about 0.10 m from the joint. A real weight 0.4 m out has about 0.70 (`followup/true-arm.md`). Opened: `studies/faults/joints.py` 19; `architecture/supervisor.py` 42; `studies/faulttree/bridge.py` 14; `studies/needs/physics.py` 12.

By hand, with 0.70 + 0.02 (rotor) = 0.72 kg·m², 8:1 gears, 0.41 N·m of friction and 6.25 rad/s downward at the start:

- Falling: (17.28 − 0.41) ÷ 0.72 = 23.4 rad/s², not 76.
- Motion energy: ½ × 0.72 × 6.25² = 14.06 J.
- The load's work is 17.28 × sin(travel) if the arm starts level, and 2 × 17.28 × sin(travel ÷ 2) at worst.
- Both together equal friction × travel, plus brake torque × travel after the grip.
- Check of the first row, 0.83 rad: 14.06 + 12.75 = 26.8 J against 0.34 + 37.8 × (0.83 − 0.13) = 26.8 J.

| Brake at the joint, grips after | Light load, as on the page | Real arm: starts level / worst start |
|---|---:|---:|
| 37.8 N·m, 20 ms | 26° | 48° / 51° |
| 37.8 N·m, at once | 12° | 37° / 38° |
| 37.8 N·m, 24 ms | 30° | 50° / 53° |
| 37.8 N·m, 32 ms | 36° | 54° / 58° |
| 28.8 N·m, 20 ms | 40° | 66° / 77° |

Estimate, confidence medium: the twist of the gear is left out. I repeated these rows for this version. Edits 16 to 24 rest on this table.

### 16. PROTECTION 7: the paragraph on the brake
- **Old:** `By hand, even a perfect cut with a brake that grips after 20 ms takes 26°. A brake that gripped at once would take 12°. The brake on our [stop board](topics/STOPBOARD.md) needs 24 to 32 ms, which gives 30 to 36°.`
- **New:** `By hand, for the light load simulated here, even a perfect cut with a brake that grips after 20 ms takes 26°. A brake that gripped at once would take 12°. We expect the brake on our [stop board](topics/STOPBOARD.md) to need 24 to 32 ms, which gives 30 to 36°. That is not a limit, so 45 ms should be simulated too. **With a real weight 0.4 m out, the same three sums give about 50°, 37° and 50 to 58°.**`
- **Source:** table above. 45 ms as a stress case: `brakes/SECOND.md` item 3, 2 votes to 1. A test needs "takes 26°" and "would take 12°"; both stay.

### 17. PROTECTION 5: the headline
- **Add after:** `and its "9.7° and 4.3°" headline was wrong.`
- **New:** `The simulated load has 0.20 kg·m². A real weight 0.4 m out has about 0.70. By hand the travel of a clean cut while lowering then grows to 1.5 to 2 times, and the drop from rest shrinks. These runs must be repeated.`
- **Why:** 48 to 51 against 26 is 1.8 to 2 times; 54 to 58 against 36 is 1.5 to 1.6 times.

### 18. PROTECTION 9: the weaker brake
- **Old:** `the same perfect cut takes 40°.`
- **New:** `the same perfect cut takes 40° with the light load simulated here. With a real weight 0.4 m out it takes about 65 to 77°, by hand.`

### 19. PROTECTION, below the first table
- **Insert before:** `- **Raising is easier**, because gravity helps to stop the joint`
- **New, a paragraph and an empty line:** `**The arm and heavy columns on this page wait for a rerun with a real arm.** Their loads are too light for a weight at the hand. The finger is not affected.`
- **Why:** the arm example has the same fault: 3.2 N·m ÷ 9.81 × 0.4 m = 0.13 kg·m² for a weight at the hand, against 0.05.

### 20. PROTECTION 65: the falling joint
- **Add after:** `so the heavy joint falls at 76 rad/s².`
- **New:** `That is for the light load simulated here. With a real weight at the hand it is about 23 rad/s², by hand.`
- **Why:** the 0.41 N·m of friction is right for a motor that is off. Keep "76 rad/s²", a test needs it.

### 21. ARCHITECTURE, below its second travel table
- **Insert before:** `Never fit only a plain diode across the brake coil.`
- **New, its own paragraph:** `**Both tables use a load of 0.2 kg·m².** With a real weight 0.4 m out, "torque simply lost" while lowering becomes about 70 to 90° by hand with this 28.8 N·m brake, not 45 to 54°. From rest it becomes shorter. The order of the stops does not change.`
- **Why:** the same sum without friction, as this page does it: 24 ms gives 69 / 82° and 32 ms gives 73 / 88°.

### 22. FAULTTREE, below its travel table
- **Insert before:** `- The higher figures apply when the brake is fed from the supply being cut.`
- **New list item:** `- **All distances here use a load of 0.2 kg·m².** With a real weight at the hand they will be longer for a joint already moving, and shorter from rest. To be rerun.`

### 23. NEEDS 5: the loaded time limit
- **Add after:** `so the joint we now suggest has less time.**`
- **New:** `Both use a load of 0.2 kg·m². Keep 8.7 ms: a real arm allows more time only from rest.`
- **Why:** loosening this to 14 ms was voted down, because at speed the real arm does worse.
- **Source:** `followup/true-arm-COUNT.md`, "Fell".

### 24. NEEDS 55: the drop before the brake holds
- **Add after:** `or about 42 mm if the brake takes 32 ms.`
- **New:** `Both use a 30 N·m brake and a load of 0.2 kg·m². At 15:1 with 60 N·m it is about 16 mm at 32 ms. With the 30 N·m brake and a real weight at the hand (0.70 kg·m²) it is about 9 and 12 mm. All by hand, without the arm's swing on its gear.`
- **Why, repeated by hand for 32 ms:** 17.28 ÷ 0.70 = 24.7 rad/s². Fall 0.0126 rad, speed 0.79 rad/s, then braking at 12.72 ÷ 0.70 = 18.2 rad/s² adds 0.0172. Sum 0.030 rad × 400 mm = 12 mm.
- **Source:** `brakes/SECOND.md`, 3 votes, for the 16 mm. Card [win 5](../guide/apply/win-05.md) mentions 10 and 13 mm but edits nothing here.

### 25. FAULTTREE 89: the brake range is not a limit
- **Add after:** `20–32° for the card and 59–137° for the contactor.**`
- **New:** `A slower brake is possible, so 45 ms should be tried too.`
- **Source:** as edit 16.

### 26. RECOVER 410: the brake time
- **Add after:** `That check is not in the stored results, so we give no count.`
- **New:** `The brake could be slower still. The scored tables must be run again with 32 ms, and once with 45.`
- **Source:** as edit 16.

## C. True, with a missing condition

### 27. PROTECTION 13: when the card pays off
- **Add after:** `or 0.6 with a reset lead to each drive ([fault tree](topics/FAULTTREE.md)).`
- **New:** `Both marks assume that 1 brake in 100 fails when needed, which is our guess. With 1 in 1,000 the reset lead's mark is about ten times higher, with 1 in 10 about ten times lower. The card's moves roughly the same way.`
- **Why:** harm saved ÷ chance that a brake fails: 0.0063 ÷ 0.01 = 0.63.
- **Source:** opened: `studies/faulttree/params.py` 59, `tree.py` 109. `standards/numbers.md` 11. Confidence: high for the reset lead, medium for the card, which drops several joints at once.

### 28. FAULTTREE 5: the same assumption
- **Add after:** `For a single joint both run from 1.1 to 1.9.`
- **New:** `All these marks assume that 1 brake in 100 fails when needed, which is our guess. The reset lead's mark moves in step with it: about ten times higher at 1 in 1,000, ten times lower at 1 in 10. The marks count harm only, not lost work.`
- **Why and source:** as edit 27.

### 29. ARCHITECTURE 161: the same assumption
- **Old:** `pays off only below about 0.6 false stops per branch in 500 hours ([fault tree](topics/FAULTTREE.md)).`
- **New:** `pays off only below about 0.6 false stops per branch in 500 hours, if 1 brake in 100 fails when needed ([fault tree](topics/FAULTTREE.md)).`
- **Why and source:** as edit 27.

### 30. PROTECTION 76: wait for the brake, or reset at once
- **Add after:** `it resets a silent drive after about 4 ms.`
- **New:** `The two rules are not reconciled. Waiting is right for a frozen drive and wrong for a wild one.`
- **Why:** by hand, waiting costs 290 mm against 20 with a drive that pushes. Resetting a frozen one at once costs 16 mm.
- **Source:** opened: `CONFLICTS.md` item 6; `fw/decide.h` 12 and 71. Confidence: medium.

### 31. PROTECTION 157: what the time-out does next
- **Old:** `| Then stops and holds position |`
- **New:** `| Then slows down and pulls to the last ordered path, without the extra torque that was carrying the load |`
- **Source:** opened: `bldc_servo_control.h` 1583 to 1606, which passes zero extra torque. Confidence: high.

### 32. PROTECTION 150: why 50 ms
- **Old:** `because 20 ms stopped healthy arms when the computer paused.`
- **New:** `because with 20 ms, a pause of 20 ms that we planted stopped healthy arms.`
- **Source:** opened: `topics/CAPSTONE.md` 103. `followup/permission-time-COUNT.md`, 3 votes on the finding. Confidence: high.

### 33. PROTECTION 105 and 229: the step counter exists now
- **105, old:** `**The silence check needs something moteus does not have.**`
- **105, new:** `**The silence check needs something moteus as delivered does not have.**`
- **105, old:** `The firmware needs a small addition.`
- **105, new:** `Our step counter adds it for 7 more bytes a reply ([image](topics/IMAGE.md)). In the emulator it noticed stopped control steps within 1.96 ms, on 20 of 20 tries per board. It has not run on hardware.`
- **229, old:** `The message carrying the control count does not exist in moteus yet.`
- **229, new:** `The control count exists only in our patch, not in the maker's program.`
- **Source:** opened: `topics/IMAGE.md` 133. Confidence: high for the emulator result.

### 34. NEEDS 7: no ratio has margin to rely on
- **Old:** `It passes at 14:1 to 15:1 on a bad day, or 11.5:1 to 16:1 if the motor carries only the load at rest.`
- **New:** `Package's check passed 14:1 to 15:1 on a bad day, but left out the motor's own drag. By hand no ratio has margin to rely on there.`
- **Why:** with the drag, 15:1 comes out between 0 and 7% short, and nobody has measured the drag on this motor. The "11.5:1" goes because ratios below 14:1 need more than our 60 A setting on the bad day.
- **Source:** [PACKAGE corrections](PACKAGE.md), causes A and B; `code-studies/legratio.md` item 1. Confidence: high that the drag is missing, low on its size.

### 35. NEEDS 138: the combined image
- **Old:** `holds both, and works on all three.`
- **New:** `holds both. It works on all three in the emulator. After a reset by the stop board, the drive still obeys streaming orders, by code reading, so the lock must be repaired first.`
- **Source:** as R01 in edit 4.

### 36. NEEDS 80: firmware for a crashed processor
- **Add after:** ``after a crash its processor detects (`fw/moteus_hw.cc:745`).``
- **New:** `On n1, c1 and x1 this needs firmware 0.1-20260505 or newer.`
- **Source:** `field/issues.md` item 1, which names the maker's change and release. Confidence: medium, the release note was not opened here.

### 37. NEEDS 23: the update rate with our extra rules
- **Add after:** `so A09 is not a miss with those settings.`
- **New:** `That holds without our weak-voltage rules. With them the new voltage probably comes 25 µs late at 20 kHz.`
- **Why:** by hand the write comes at 4,344 to 4,415 cycles, and the deadline is 4,250.
- **Source:** opened: `patches/REVIEW.md` 99. `patches/SECOND.md` item 8. Confidence: medium.

### 38. NEEDS 33: dead time on the x1
- **Old:** `50 ns. The maker's loss data suggests up to 875 ns on x1`
- **New:** `50 ns. The maker's own loss fit points to about 412 ns on x1, by hand. His 875 ns is raised as a margin for heat. We found no published measurement`
- **Why:** 0.33 µV·s ÷ 0.8 V = 412 ns, and 0.7 ÷ 0.8 = 875 ns. The 0.8 V is our assumed diode voltage.
- **Source:** opened: `vendor/moteus/fw/moteus_hw.cc` 600 to 602. Confidence: medium.

### 39. RECOVER 266: the current sensor's drift
- **Old:** `**We have not found how far a real x1 drifts.** Measure it on the first drive, cold and hot, before trusting this check.`
- **New:** `The driver chip drifts 10 µV/°C, typical, with no maximum given. By hand that is about 0.8 A on an x1 that warms by 40 °C while it holds. **That is more than the 0.5 A that passed without a false correction**, and up to 1 A gave one in 40 runs. Set the zero again when the drive is warm, **with the brake closed**, because that switches the motor off. Measure the real drift before trusting this check.`
- **Why:** 10 µV/°C ÷ 0.5 mΩ = 20 mA/°C, and × 40 °C = 0.8 A.
- **Source:** opened: TI DRV8353 sheet, amplifier table, "Drift offset"; RECOVER's own table just above; `vendor/moteus/fw/bldc_servo_structs.h` 513 to 515, 0.5 mΩ. Confidence: high for the typical value. The 40 °C is our example.

### 40. RECOVER 241: the kept torque
- **Add after:** `keep the last extra torque after a time-out.`
- **New:** `Tried only in crouches with both feet down. If the load changes after the bus is lost, for example when a foot lands, the kept torque pushes the joint the wrong way. Let it fade out, or test this before using it on a robot that steps.`
- **Why:** 24.4 N·m ÷ 400 N·m/rad = 0.061 rad = 3.5°, or half of that at the 800 recommended here.
- **Source:** opened: `fall/REVIEW.md`, sum C. Confidence: medium.

### 41. RECOVER 215, 252 and 366: what the lost-bus runs leave out
Three insertions, all outside the generated tables.
- **Insert before:** `**A limp knee during a fast crouch has no cure here.**`
- **New:** `Our stop board's own rules are not in these runs, see [Lost leg bus](#lost-leg-bus).`
- **Insert before:** `## False alarms`
- **New:** `Our stop board's own rules are not in these runs. Without the path, the halted host also goes on sending the torque meant for full speed, and we do not know which way that moves the counts. To be repaired and rerun.`
- **Insert before:** `In 240 healthy runs of this score the largest reading was 0.45 rad.`
- **New:** `Our stop board's own rules are not in the lost-bus runs. In the rows without the agreed path, the halted host also goes on sending the torque meant for full speed, and we do not know which way that moves the counts.`
- **Source:** `code-studies/robotpack-REVIEW.md`. Opened: `studies/recover/plant.cpp`, `tick()`. Confidence: high for the code, none for the effect.

### 42. RECOVER 13: the board must change too
- **Add after:** `need changed drive firmware, which only an open drive allows.`
- **New:** `The lost-bus rule also needs a changed stop board.`
- **Source:** as edit 1.

### 43. RECOVER 418: how a run ends
- **Insert before:** `- Only one fault happens at a time.`
- **New list item:** `- Most fault runs end 1.5 s after the plan, random slips 1 s, random healthy motion 0.3 s. A robot that leans more than 10° then counts as fallen, but a slower fall could be missed.`
- **Source:** opened: `studies/recover/runs.py` 62 to 83. Confidence: high.

### 44. RECOVER 401: the damping used
- **Add after:** `3. Set 800 N·m/rad on the heavy joints.`
- **New:** `Our runs had about 4% more damping than the package's rule gives. Copy the damping from the code to repeat them.`
- **Source:** `code-studies/robotpack-REVIEW.md`. Opened: `studies/recover/robot.py`, `at()`. Confidence: medium. The effect is probably small.

### 45. RECOVER 409: a real magnet has slipped
- **Old:** `**We do not know how real sensor magnets slip.** All sizes and speeds are our guess.`
- **New:** `**At least one real magnet slip has been reported**, on a robot arm whose magnet was not glued. How far and how fast magnets slip is still unknown. All sizes and speeds here are our guess.`
- **Source:** `field/REVIEW.md` 114 to 117, which forbids quoting a size. Confidence: medium, one user's log.

### 46. ARCHITECTURE 93: the coil voltage
- **Old:** `The maker's 20 ms needs up to 1,200 V on the coil`
- **New:** `The maker's 20 ms is for a circuit that lets the coil voltage rise, to less than 1,200 V`
- **Why:** 1,200 V is the maker's upper limit, not a need.
- **Source:** mayr B.8981.EN, 23/11/2023; `brakes/SECOND.md`, 2 votes. Confidence: high.

### 47. ARCHITECTURE 129 and 145: the contactor's time
- **129, old:** `A contactor needs about 10 ms.`
- **129, new:** `A contactor needs up to 12 ms (Sensata GV24) or 20 ms (Omron G9EN-1).`
- **145, old:** `The cut takes about 10 ms instead of 1 µs.`
- **145, new:** `The contactor may take up to 12 or 20 ms to open, depending on the type, instead of 1 µs.`
- **Source:** opened: `switch/mechanical.md` 38 and 39, from the makers' sheets. Confidence: high for the maximum times.

### 48. ARCHITECTURE 139: the filter
- **Old:** `A filter protects only the supply pin ([short circuits](topics/SHORT.md#the-branch-switch-may-damage-its-own-driver)).`
- **New:** `The filter we simulated protects only the supply pin ([short circuits](topics/SHORT.md#the-branch-switch-may-damage-its-own-driver)). TI also shows capacitors on the current-sense pins against noise (SLUSEE5E pp. 37–39). That is not a cure for this.`
- **Source:** TI SLUSEE5E, opened for the version before; `stopboards/SECOND.md` item 4. Confidence: high.

### 49. ARCHITECTURE 48: the r4.11 has no surge diode
- **Add after:** `and it fails the project's 50 V screen.`
- **New:** `The r4.11 also has no surge diode of its own on the supply. The n1, x1 and c1 have one.`
- **Source:** `field/revisions.md` item 11, upheld in `field/REVIEW.md`. The maker's board files were searched for the version before. Confidence: high.

### 50. FAULTTREE 84: the drag of a shorted transistor
- **Old:** `**No stop path removes the drag of a shorted transistor.** The robot must tolerate it.`
- **New:** `**None of the stop paths here removes the drag of a shorted transistor.** Switches in the motor wires could, but we advise against them. The robot must tolerate it.`
- **Source:** `switch/mechanical.md` F10, library. Confidence: medium.

### 51. ARCHITECTURE 44: the x1's price
- **Old:** `| $197, x1 with fan |`
- **New:** `| $197, x1 with fan, from ten boards. $207 for fewer |`
- **Why:** 165 + 32 = 197 and 175 + 32 = 207. A robot with x1 at eight heavy joints and four shoulder joints needs twelve, so it still pays $197. The first bench joint does not.
- **Source:** `cost/prices.md` 71 and 181, from a search index and not a live shop page. Confidence: medium.

## Dropped

- **PROTECTION 85, 86, 89, 213, a note on the surge diode:** no vote for a change. "Reset first, cut later" already covers it (`field/SECOND.md`).
- **ARCHITECTURE 127, the maker's 2024 pin list:** right, but the field count calls the pin check no change.
- **RECOVER 399, "at least 17 N·m" at the shoulder:** cold and without margin. Use edit C1 of [win 3](../guide/apply/win-03.md).
- **NEEDS 5, "about 14 ms":** voted down, see edit 23.
- **NEEDS 146, 150 and 151, words inside the table rows:** a program writes the rows. Edit 4 puts the words below.
- **ARCHITECTURE 155, "notice it within 20 ms":** that check also trips on a healthy clamp, see edit 9.
- **ARCHITECTURE 156, a note on the late cut (proposed by the review):** there the watching board itself has died and every drive is reset, so an early cut takes no working neighbour away.
- **PROTECTION 65, more gear friction:** the page's 0.41 N·m is right for a motor that is off.

## Experiment cards

| | 1. The five stops with a real arm | 2. RECOVER's path with the real stop board |
|---|---|---|
| Question | How far does the heavy joint go with 0.70 kg·m² instead of 0.20? | Does the leg stay up if the board acts by its own rules? |
| Why | Every loaded distance on three pages depends on it | Today the two designs contradict each other |
| Method | Repeat the "everything fitted" table with 0.70 and brakes of 20, 32 and 45 ms | Lost leg bus in a fast crouch, 40 fresh robots, with the board's rules in the loop and the halted torque repaired |
| Expected by hand | Slipped encoder, lowering: about 50° instead of 25° | Fewer than 40 of 40. The lost leg brakes about 30 ms after the time-out, while the other goes on |
| Would change our minds | Under 35° | 40 of 40 also with the board |
| Load, priority | light to heavy, 1 | heavy, 1 |

## What this page does not cover

- No simulation was repeated and no stored result was recounted.
- Library votes and reviews carry several edits. Where a line says "library", the first source was not reopened.
- **Eight cells instead of nine** would change every 37.8 V figure and raise the currents. Nobody has worked that out for these pages.
- RECOVER's own code has had no library review. Only the lines named here were read.
- **None of these texts makes a joint safe to stand near.**
