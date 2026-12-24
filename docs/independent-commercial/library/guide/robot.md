# Whole robot: seven rules, and where we stand

**Our cheapest gap is a weight table. The simulated 43.5 kg robot uses guessed gear and brake weights. Correcting its eight heavy joints adds about 2.8 kg, or 6%.**

*2026-12-23. Desk study, nothing measured. Our figures are simulation or hand sums; costs and hours are guesses. `topics/` and `library/` are in `docs/independent-commercial/`; `vendor/` in `independent/commercial/`. † = read through a page summariser.*

*Bus*: one data cable shared by several drives.

## 1. Keep one weight table; add growth to each part, then 15% spare; redo torque sums at +5%

- **Why:** winding heat follows torque squared: 5% more weight makes 10% more heat.
- **Fails when:** the design is a sketch. Ours grew 45%, from 30 kg.
- **Strength:** strong for the table; medium for 15% (spacecraft). 5% is judgement.
- **Source:** [NASA GSFC-STD-1000 Rev I](https://standards.nasa.gov/system/files/tmp/GSFC-STD-1000RevI_Approved_0.pdf), Table 1.06-1, p. 10: over 15% early, 10% at preliminary and 5% at critical design.
- **Check:** mark each part guessed, datasheet or weighed.
- **OUR STATUS: missed.** `independent/commercial/studies/robotpack/pack.py:24-25` guesses 0.45 kg per gear and 0.30 kg per brake.
  - Our pages now say 0.58 kg (`topics/LEGRATIO.md`) and 0.52 kg (`library/brakes/places.md:69`).
  - By hand: 8 × (0.13 + 0.22) = 2.8 kg.
  - **Fix:** one table, corrected masses, then rerun the crouch. Free; half a day.

## 2. Give each kind of load its own torque margin

- **Rule:** on paper, 1.5 × fixed loads + 3 × friction + 1.25 × acceleration. After worst-case tests of the real unit: 1.25, 2 and 1.10. For holding brakes, use the friction factor for the whole load.
- **Why:** friction changes with age and temperature; weight hardly does.
- **Fails when:** heat is the limit. Written for spacecraft; gravity as "fixed" is our reading.
- **Strength:** medium: one respected standard.
- **Source:** [NASA-STD-5017B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/2022-12-06-NASA-STD-5017B-Approved.pdf), Equation 4-1 and Table 1, pp. 19-21.
- **Check:** one row per joint.
- **OUR STATUS: missed.** `topics/LEGRATIO.md` uses a "bad day" instead: motor 10% weak, friction doubled. That leaves the example leg 1% margin at 15:1.
  - Bench joint: a hot brake holds about 42 N·m (`library/guide/motors.md`, rule 4). That passes the tested mark, 2 × 17.3 = 34.6, not the paper mark, 52.
  - Robot knee: a deep crouch needs about 35 N·m (`topics/ROBOTPACK.md`). The same brake gives only 42 / 35 = 1.2.
  - **Fix:** add the rows; do not reuse the bench brake at the knee unchecked. Free; 2 hours.

## 3. Clamp the cable on both sides of every moving joint; no plug may carry force

- **Why:** a momentary break causes voltage spikes that can destroy the drive.
- **Fails when:** the clamp forces a sharp bend, or the wire itself tires.
- **Strength:** strong: the drive maker, plus a 25 kg robot whose walking disconnections stopped once clamped.
- **Source:** `vendor/moteus/docs/guides/electrical-setup.md:46-50`. [Quadruped paper](https://arxiv.org/html/2503.14255v1)†, II-C and IV-A3.
- **Check:** supply off, move the joint fully. No plug may move, no cable go tight.
- **OUR STATUS: missed on the build pages.** `library/wiring/SECOND.md` (change 5) asks for it; `topics/PACKAGE.md`, `topics/FIRSTJOINT.md` and the parts list do not.
  - **Fix:** a line and clamps in each. A few dollars; an hour per joint.

## 4. Prove one joint, then one limb, then the robot; end each stage with long runs on the real supply

- **Why:** each stage adds few new places for a fault to hide.
- **Fails when:** the fault needs the whole robot. One leg passed its jump test; the full robot's belts skipped.
- **Strength:** strong as practice, never compared with another order.
- **Source:** NASA GSFC-STD-1000 Rev I, rule 1.08, p. 12: final configuration. [TOPS build log](https://hackaday.io/project/192122/logs), via `robot-CHALLENGE.md`, not reopened.
- **Check:** list bench-to-robot differences. Each needs a test or reason.
- **OUR STATUS: followed on paper.** `topics/SCHEDULE.md`: joint, two-joint arm, limb with a month of use, 24 joints.
  - Gap: I found no stage for the first battery run. **Fix:** give it its own gate. Free; 1 hour.

## 5. Make the limb the heatsink, then time the longest hold in the real mounting

- **Why:** metal carries heat away better than still air.
- **Fails when:** the limb is plastic, or heat is trapped inside the motor.
- **Strength:** strong that holds overheat robots; medium for the gain.
- **Source:** the quadruped paper above: tying the knee drive's heatsink to the leg raised running time from 10 to 30 minutes. [DARPA challenge paper](http://chenggang-liu.com/publications/jfr-what.pdf), section 2.3: arm motors overheated and shut down.
- **Check:** joint locked, nobody in reach, start at half torque. **Stop at a preset temperature, not time.**
- **OUR STATUS: partly missed.** A shoulder holding 1 kg reaches 110 °C in 74 to 578 s (`topics/ROBOTPACK.md`). `library/heat/similar.md` advises bolting motors to metal; I found it on no main page.
  - **Fix:** add it to PACKAGE; test with and without. Paste and a plate, not priced; half a day.

## 6. One bus per limb, at most six drives, and still working at 1 Mbit/s

- **Why:** a cut cable costs one limb. 1 Mbit/s is the maker's fallback for poor signals.
- **Fails when:** limbs share an adapter or supply, or one sick drive jams its bus.
- **Strength:** strong as practice; medium for six.
- **Source:** the quadruped paper, section III: four buses, three drives each. Fallback: `electrical-setup.md:63`.
- **Check:** motors disabled, unplug one limb; the others must keep reporting.
- **OUR STATUS: followed, except the fallback.** `FLEET.md` gives each limb a bus at 250 orders a second. I found no 1 Mbit/s case for moteus.
  - By hand (`library/course/lesson-14.md`): six orders, one question and six answers take about 2.7 ms of each 4 ms, before extra timing bits. It may just fit.
  - **Fix:** add that row to FLEET. Free; 2 hours.

## 7. Expect a stop every 6 to 20 hours; log each one, and hold a spare of each type

- **Why:** any of 24 joints can stop the robot.
- **Fails when:** the robot matures. After ten failures, trust your log.
- **Strength:** medium: older field vehicles.
- **Source:** [Carlson thesis](https://digitalcommons.usf.edu/etd/980)†, abstract only, 13 studies. The DARPA paper, section 2.2, reports hours to days.
- **Check:** time one joint swap. Then, motor power off, turn the joint by hand to check name, direction and zero.
- **OUR STATUS: missed on the main page.** `library/upkeep/service.md` has the spares list and log format. `RECOMMENDATION.md` mentions neither.
  - **Fix:** one line there; log from the first joint. Free; 15 minutes. Spares: not priced.

## Covered in other chapters

[Motors](motors.md) 3 and [boards](boards.md) 5: braking energy. [Testing](testing.md) 4: direction checks.

## Rejected or held back

- **"Actuators are half the mass":** examples run from 44 to 86%.
- **"Torque factor of 2 everywhere":** hides which risk it covers.
- **"One actuator type everywhere":** robots disagree.
- **"Wiring is the top cause of failure":** no counts.
- **"Simulate enough and it will work":** the DARPA authors doubt it.
- **Cycle cables 100,000 times:** one builder's test.
- **Branch power beyond three drives:** one maker's advice.
- **Next kilogram near the body:** true for arms; may reverse in a crouch.
- **Sagged-voltage speed, separate computer supply, foot sensors, operator error:** second line.
