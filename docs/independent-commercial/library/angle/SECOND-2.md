# True angle at start: second review 2 of 3, physics and engineering

*2026-12-23. Every sum was redone by hand from the model inputs. Nothing was run, built or measured. Joint figures are simulation inputs or estimates. The other SECOND files were not read.*

## Verdict

**The main advice holds: compare the two sensors, then compare with the stored angle, both before the brake opens.** The 24° error is real geometry, large enough to matter, and invisible to the present boards. The two checks cost software only.

**Four corrections matter before anybody writes the code:**

1. **Store the angle when the arm is still, not when the brake grips.** The arm rings on its gear by up to about 78 mrad after a fast stop. That could cause a false refusal next morning.
2. **Set the fit zero in the middle of play and twist.** Then a load reversal stays at 42 mrad, under the 65 limit, and nothing need be subtracted.
3. **The memory margin is better than the report says:** at least about 260 mrad for a slipped sensor, not 190.
4. **Finding 9 has no usable evidence.** The MA600A sheet it cites is marked confidential on its pages.

**Extra sensors are not justified for the first joint.** By our estimate even poor glue is tens of times stronger than any load on the magnet.

## Table

| No. | Change | Verdict | Our own evidence |
|---|---|---|---|
| 1 | Treat a slip of *any* whole number of motor turns as invisible | **Uphold** | 360 / 15 = 24° = 419 mrad. `boards.py:112` rounds, so k × 419 mrad leaves no remainder. Only one turn was simulated |
| 2 | Compare with memory at power-on, as two makers do | **Uphold** as a method | The sums under finding 3 carry it without the makers. Manuals not reopened |
| 3 | Memory check, 100 mrad, brake closed | **Uphold with correction** | Healthy worst 84. Slipped at least 260, not 190. Store when still |
| 3 | Clear the "clean" mark before the brake opens | **Uphold** | A power cut then leaves no mark, so the next start is refused. That fails to the safe side |
| 4 | Fit check, 65 mrad, with expected twist subtracted | **Uphold with correction** | The 78 mrad problem is real in the worst case only. A mid-point zero fixes it more simply |
| 5, 6 | Memory may only refuse. A person needs a mark or a stop | **Uphold** | 24° at an assumed 50 mm radius is 21 mm, easy to see |
| 5 | A motor turn counter also sees a cancelling pair | **Uphold with correction** | True if the motor turned. False if the *gear* slipped |
| 7 | Stop touch only without a good record. Watch the change in torque | **Uphold** | Contact raises the torque error 23 times faster than gravity can |
| 8 | Magnet holder that fits one way only | **Uphold with correction** | Cheap and right. *Both* joints need it: magnet to holder, and holder to shaft |
| 8 | Second sensor hub or ADMT4000 on joints that can drop a load | **Not upheld** for the first build | It closes a hole that needs two rare events. Keep it as an option |
| 9 | "Name the output chip exactly" | **Not upheld** as evidence | Source marked confidential. Measure the pulse rate at set-up instead |
| Table | VIRTUALJOINT 11 and 118, STOPBOARD 241 | **Uphold** | Follows from findings 1 and 3 |
| Table | COMMISSIONING 106 | **Uphold** as an added sentence | The line is right about finding the turn |
| Card A | Both checks in the virtual joint, first | **Uphold with correction** | Add a load reversal with a one-sided zero and with a mid-point zero |

## Details

### Inputs used

Load 17.28 N·m at level. Stiffness 1,614 N·m/rad, half to 1.5 times that. Play 10 mrad, 2 to 30. Link inertia 0.18 kg·m². Drive stiffness 400 N·m/rad. All from `independent/commercial/joint/outside/data.py`. Play and stiffness are estimates there. Play is the *whole* gap: `joint/cases/scoring.py:20` uses half of it to each side.

### Finding 3: the memory sums

**Healthy.**
- Same load direction: 30 + 5.5 + 5.8 = 41 mrad.
- Reversed: add 2 × 17.28 / 807 = 42.8. Total **84 mrad**. The report's 83 is a rounding difference.
- The brake's 5° is an allowance for a brake *test* (mayr static test sheet, p. 1). At our load it is probably too large, which is the safe side.

**Slipped.** The report subtracts today's play and twist twice. The fit check has already limited them.
- Let the slip be one turn, 419 mrad.
- Passing the fit check means: slip plus today's offset lies within 65 of 419.
- So the change since switch-off is at least 419 − 65 − (offset when stored) − 5.8.
- Offset when stored: 42 normally, 78 at worst. Result: **306, or 270 at worst**.
- If the fit check also subtracts 10.7 of expected twist, the worst case is **260**.

**So 100 mrad works, but it sits close to the healthy side:** 16 mrad above 84, and 160 below 260. A limit near 150 would be better centred. Its price is a wider zone for cancelling pairs. Keep 100 as a first value and let card C decide.

**When to store.** After the brake grips, the link swings on the gear.
- Frequency: √(1614 / 0.18) = 95 rad/s, or 15 Hz. Soft gear: √(807 / 0.18) = 67 rad/s.
- Top healthy speed in the model is 5.2 rad/s (`PARTS.md`, limits table).
- Swing, damping left out: 5.2 / 95 = 55 mrad. Soft gear: 5.2 / 67 = **78 mrad**.
- 78 + 41 = 119 mrad, above the limit of 100.

**Rule:** store after the joint sensor has stood still for about 0.5 s. That time is our choice, not a measurement. If power goes first, nothing is stored and the start is refused.

### Finding 4: the fit limit

**The 78 mrad is right:** 42.8 + 30 + 5.5. It needs the softest gear, the loosest gear, a zero taken on one side and a reversed load together. The nominal joint gives 2 × 10.7 + 10 + 5.5 = 37 mrad. A bench arm that stays on one side of vertical never sees it. Hips and shoulders can.

**Subtracting the twist is the weaker fix.** It needs the load and the tilt of the robot's body. A robot lying on its other side gets the wrong sign.

**Better:** COMMISSIONING already asks to load each joint both ways and read both sensors (extra step 3 for a leg). Store the middle of those two readings as zero.
- Worst case either way: 21.4 + 15 + 5.5 = **42 mrad**, with nothing subtracted.
- 1 kg in the hand adds 3.92 / 807 = 5 mrad. It still fits.

**One hidden condition.** The 5.5 mrad assumes a joint sensor that was calibrated: `sensors.py` uses 0.06° left over. An uncalibrated sensor of ±1.2° (AS5047P, p. 9) is ±21 mrad. Zero and start can err opposite ways, so 21.4 + 15 + 42 = 78 mrad, and a healthy joint can be refused. **Calibrate the sensor, or raise the limit knowingly.** The memory check hardly suffers, because it compares nearly the same angle twice.

**Small slips.** 65 + 42 = 107 mrad, or 43 mm at the hand, is right as a worst case.

### Finding 5: cancelling pairs

The logic is right. With the brake closed the arm cannot turn 24° through play and twist. It needs a hand-released brake or a slipped gear, *and* a slipped sensor, *and* a match within 100 mrad.

Rough size: 29% of slips fit a whole turn, if all angles are equally likely. The arm must then land in a 200 mrad zone. For 3 rad of travel that is 200 / 3000 = 7%. Together about **2% of cases in which both events happen**. The even spread is a guess.

**A turn counter is not a full answer.** If the gear slipped, the motor did not turn. The counter then agrees with the false reading. Only a mark, a stop or a second hub on the arm sees that.

**Rule worth adding:** any hand release of the brake or work on the joint clears the "clean" mark.

### Finding 7: the stop touch

- Expected load errors: 17.28 × (cos 36° − cos 60°) = +5.34 and 17.28 × (cos 84° − cos 60°) = −6.83 N·m. Both agree with the report.
- Obstacle zone: 0.2 rad × 0.4 m = 80 mm. Agrees.
- Energy at 0.2 rad/s: 0.5 × 0.308 × 0.04 = 6 mJ. Small.

**Watching the change works.** At contact the torque error grows by 400 × 0.2 = 80 N·m/s. Gravity changes by at most 17.28 × 0.2 = 3.5 N·m/s, which is 23 times slower. In the 63 ms needed to reach 5 N·m, gravity moves only 0.2 N·m.

**Friction sets the floor.** With 1.5 times friction at 60° it is 2.5 N·m, half the contact signal. Motor cogging is not in this sum. A sticky spot can still look like contact, but the reading is then refused unless it falls in the 80 mm zone.

### Finding 8: mount and extra sensors

**What could turn the magnet?** Take the 8 mm × 3 mm magnet named on p. 9 of the AS5047P sheet. The magnet strength (1.2 T), its density and the glue strength are our assumptions.
- Volume 1.5 × 10⁻⁷ m³. Magnetic moment 1.2 × 1.5 × 10⁻⁷ / 1.26 × 10⁻⁶ = 0.14 A·m².
- Turning torque in a 20 mT stray field: 0.14 × 0.020 = **0.003 N·m**.
- Inertia is negligible: about 9 × 10⁻⁹ kg·m².
- Poor glue at 1 MPa over the face: 2.09 × (0.004 m)³ × 10⁶ Pa = **0.13 N·m**, about 45 times more.

**So normal loads do not turn a bonded magnet,** least of all with the power off. A slip needs a failed bond, a knock, or hands during service. A loose magnet that moves while running meets the 65 mrad rule. This supports the keyed mount and the two checks. It does not support buying a second sensor for the first joint.

**One keyed joint is not enough.** A keyed holder with a round magnet glued into it can still slip inside. The sensor board and the arm's clamp must not turn either. Use non-magnetic screws near the magnet.

**The ADMT4000 would fit the range:** 3 rad of joint travel is 3 × 15 / 6.28 = 7.2 motor turns of its 46 (p. 3). It adds a board, a second magnet and a reset step.

### Finding 9: chip name

**The MA600A sheet carries a "confidential and proprietary" line on its pages.** The project's rule says to use nothing from such a document, even from a reseller. One general search found no other public version. The claim is therefore **unverified** and its numbers should come out of the library pages.

**The action survives on its own logic.** The simulated board calls an angle dead when it is older than 3.5 ms (`boards.py`, `think`). A pulse gives its angle only at its end.
- Pulses 3.5 ms apart or slower would never count as alive. The board would refuse to run, which is safe but puzzling.
- Each extra millisecond of delay adds 5.2 mrad at top speed. The spare margin in motion is 65 − 42 = 23 mrad, so about 4 ms.

**Do this instead:** measure the pulse period at set-up and refuse anything but the expected value. It covers every chip and setting.

**For the coordinator:** the MA600 Rev. 1.0 sheet has a "proprietary information" footer that also forbids copying. Somebody should decide whether the same rule covers it. This review takes no figure from it directly. The 5.5 mrad comes from the project's model.

## Not checked

- The Yaskawa, Siemens and Universal Robots pages, the forum thread and the Spot file.
- Real play, stiffness, damping and glue strength.
- The brake's stray field at the sensor.
- Whether size 80 of the chosen brake has a hand release.
