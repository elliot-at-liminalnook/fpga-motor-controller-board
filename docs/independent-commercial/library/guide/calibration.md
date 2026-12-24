# Self-calibration: eight rules, checked against our project

**We follow four rules on paper and miss four. The misses are cheap to fix.** Most urgent: compare each joint's angle with a saved one before its brake opens.

Written 2026-12-23. Nothing was measured; our joint figures are estimates or simulation. † means read through a summarising page reader. Efforts are estimates. Pages: `docs/independent-commercial/`; code: `independent/commercial/`.

*Zero*: the stored number that says where 0° is. *Play*: free movement in the gear. *Kv*: motor speed per volt.

## 1. Judge a calibration on data it never saw, plus one outside measurement

- **Why:** a fit can hide errors in its own data.
- **Fails when:** the new data shares the old blind spot.
- **Strength:** strong.
- **Source:** a humanoid's error fell from 9.19 to 2.88 mm on fitted poses, but from 9.89 to 4.54 mm on new ones ([paper](https://arxiv.org/pdf/2507.16369), V-C, V-D).
- **Check:** keep back ten poses; measure one point with a ruler.
- **OUR STATUS: followed for torque.** Whole motions and weights were hidden from the fit (`CALIBRATION.md`, section 1). Arm geometry: nothing to judge yet.

## 2. Calibrate the motor angle unloaded, and question a Kv more than 10% off

- **Why:** load drags the rotor off the commanded angle. moteus computes torque per ampere as 8.27 / Kv, so Kv errors become torque errors.
- **Fails when:** Kv is typed in by hand, which removes the check.
- **Strength:** strong for unloaded; medium for Kv. The 10% is our choice.
- **Sources:** a broken set-up can still report success (`vendor/moteus/docs/troubleshooting/calibration.md`, "The bad news"; `fw/bldc_servo.cc:318-323`). The maker's Kv tests: often within 5%, worst 40% ([post](https://blog.mjbots.com/2025/04/24/improving-motor-constant-calibration-in-moteus/)†).
- **Check:** compare Kv with the label, three runs.
- **OUR STATUS: half missed.** The motor is bare, but the pass sign is only "spins both ways, then stops" (`topics/FIRSTJOINT.md:202`).
- **Smallest fix:** add "write down Kv; if over 10% off, use `library/procedures/winding-and-kt.md`, part 3, once it is approved". It is not approved for use yet. Cost: none, but part 3 needs an oscilloscope. Effort: minutes.

## 3. Measure torque per ampere against a known weight, moving up and down

- **Why:** friction adds current going up and saves it going down.
- **Fails when:** the gear wastes much power. The average then reads 2.5% high at 80% efficiency and 13% high at 60% (our arithmetic).
- **Strength:** strong. "Derate by 15%" is folklore.
- **Sources:** 0.115 N·m/A on the sheet, 0.099 in a locked test that may include gear loss ([paper](https://arxiv.org/html/2609.19194)†, torque estimation). Printed planetary gears: 60 to 80% efficient ([paper](https://arxiv.org/html/2510.07197)†, V-B1).
- **Check:** 17.3 / (15 × 0.083) = 13.9 A before friction.
- **OUR STATUS: followed on paper.** Slow strokes compare the drive with a force flange and a weighed arm, within 7% (`topics/BENCHDAY.md:86-88`). Report both directions separately: the fit assumes equal friction (`studies/benchday/fits.py:6`).

## 4. Measure play before fitting geometry, then arrive from one side

- **Why:** inside the play, one motor angle fits many joint angles.
- **Fails when:** the load reverses. Then add the full play.
- **Strength:** strong for one-sided arrival; medium for play as the limit.
- **Sources:** one method brought four Franka arms to 0.24-0.35 mm, but an arm with planetary gears only to 2.66 mm, blamed on play ([paper](https://arxiv.org/html/2503.12584v1)†, Table I, units inferred). A 27 µm calibration approached every pose from one direction ([paper](https://arxiv.org/pdf/2601.16638v1)).
- **Check:** ten approaches from each side; compare averages.
- **OUR STATUS: followed on paper** (`library/procedures/gear.md`, part B). It expects 35 mrad, 14 mm at the hand, from one user's report. Our model uses 10 mrad.

## 5. Correct joint zeros first; free link lengths only if rule 1 improves

- **Why:** zeros usually dominate, and lengths can trade against each other unseen.
- **Fails when:** printed links have real length errors. Angle-only data can hide opposite errors in parallel joints.
- **Strength:** strong.
- **Source:** against a laser tracker, zeros with fixed cameras gave 2.73 mm, from 3.06. Freeing all geometry from touch alone gave 224 mm ([paper](https://ar5iv.labs.arxiv.org/html/2012.07548)†, 5.4, 5.6).
- **Check:** fit both ways, then apply rule 1. 1° is 7 mm at 0.4 m.
- **OUR STATUS: missed.** `COMMISSIONING.md:129` uses a zero mark without saying how to find it. A word search found no arm-geometry step.
- **Smallest fix:** add a step: touch one fixed point from 30 poses, fit zeros, test on ten more. Cost: a touch tool, not priced. Effort: an hour to write, a day on hardware.

## 6. After zeros, correct for twist under load

- **Why:** a motor-side sensor cannot see the gear wind up.
- **Fails when:** the payload is unknown. Output sensors miss link bending.
- **Strength:** strong that it matters; medium for our size.
- **Source:** flex moved loaded humanoid hands by 5.1 to 8.1 mm; modelling it cut errors on new poses by 0.48 to 1.13 mm ([paper](https://arxiv.org/pdf/2611.07560), section G).
- **Check:** 17.28 / 1,614 = 10.7 mrad, 4.3 mm at the hand. That stiffness belongs to a cable drive.
- **OUR STATUS: missed for hand position.** I found only the stop logic subtracting twist (`topics/ROBOTPACK.md:63`).
- **Smallest fix:** add torque / measured stiffness to the joint angle, unless an output sensor supplies it. Cost: none. Effort: hours, after `gear.md` gives a stiffness.

## 7. Warm a strain-gauge force sensor 30 to 45 minutes; zero it before each task, never in contact

- **Why:** readings drift with temperature; zeroing removes past drift only.
- **Fails when:** something touches it: zeroing hides that load.
- **Strength:** strong for zeroing; the time is one maker's.
- **Source:** [ATI](https://www.ati-ia.com/Library/Documents/DriftExplanation.pdf), page 1.
- **Check:** log it unloaded for 45 minutes from cold.
- **OUR STATUS: followed, except warm-up on test day.** Zero checks: `topics/BENCHDAY.md:31`, `topics/WATCHMORE.md:161`. Only `topics/TORQUECELL.md:127` warms first. Add a 45-minute wait to BENCHDAY (free). The automatic zero in `TORQUECELL.md:128` must never feed a stop limit.

## 8. Tie each zero to one assembled joint, and check it before the brake opens

- **Why:** the zero depends on how the magnet sits, and a motor sensor repeats every turn.
- **Fails when:** the saved angle is old. It may refuse a start, never set the angle.
- **Strength:** strong after disassembly; medium for start checks.
- **Source:** an open robot recalibrates its encoder-mark offset after each disassembly ([guide](https://open-dynamic-robot-initiative.github.io/robot_fingers/doc/homing.html)†).
- **Check:** power-cycle 20 times at a marked pose, brake closed.
- **OUR STATUS: missed.** One motor turn is 24°, 168 mm at the hand. A simulated one-turn slip went unnoticed on 16 of 16 machines (`topics/VIRTUALJOINT.md:101`). `topics/STOPBOARD.md:241` sets the turn from that sensor without a comparison.
- **Smallest fix:** adopt `library/angle/SECOND.md`, rows 1-4. Save the drive's serial number and date with the angle. Cost: no parts. Effort: about a day, plus simulation.

## Rejected or demoted

- **Encoder table everywhere:** optional; moteus stores 64 angle corrections.
- **Cogging map everywhere:** optional; no measured gain found behind 15:1 gears.
- **Hard stop as a fine zero:** position shifts with softness.
- **Touching flat planes only:** use two kinds of touch.
- **More poses are always better:** variety matters more.
- **Kv alone as torque constant:** a first guess.
- **Condition number below 100:** depends on units.
- **Fit everything at once:** see rule 5.
- **Version every calibration:** no measured benefit; see rule 8.
