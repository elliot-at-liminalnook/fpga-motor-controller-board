# Safety: seven rules, checked against our project

**We follow four rules, three of them with a gap. We break one for a stated reason and miss two.** Most urgent: our brake test asks for too little torque and runs only at start.

Written 2026-12-23. Nothing was run or measured. Joint figures are estimates or simulation. Not a safety assessment. † means read through a summarising page reader.

## 1. Keep everyone out of reach of a powered joint

- **Rule:** nobody within reach. If a sensor does the stopping, add 1.6 m/s × total stopping time, plus 0.85 m if it can miss an arm.
- **Why:** distance has no electronics to fail.
- **Fails when:** the robot walks or falls.
- **Strength:** strong.
- **Sources:** in 78% of 41 US robot deaths, a self-powered move struck someone ([NIOSH](https://stacks.cdc.gov/view/cdc/230667)†). Speed: [29 CFR 1910.217](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217)†, (c)(3)(iii)(e), for presses. 0.85 m: [FBHM-072](https://publikationen.dguv.de/widgets/pdf/download/article/5235), 2.3.
- **Check:** mark full reach on the floor, power off. 20 minutes.
- **OUR STATUS: followed.** `RECOMMENDATION.md:7`, `topics/BENCHDAY.md:12`.

## 2. Prop the arm, then isolate, then touch

- **Rule:** first a stand, pin or lowest position. Then disconnect the supply and check for 0 V. A stop button does not isolate.
- **Why:** gravity stays when power goes.
- **Fails when:** the stand cannot carry the load.
- **Strength:** strong; three authorities.
- **Sources:** [HSE L22](https://www.hse.gov.uk/pubns/priced/l22.pdf), paragraphs 195, 198; [29 CFR 1910.147](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147)†, (b), (d)(5), (d)(6); [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), table 1, W1.
- **Check:** write what holds each joint once its motor is unscrewed. 30 minutes.
- **OUR STATUS: followed, one gap.** `topics/ROBOTPACK.md:11` props every limb. `topics/BENCHDAY.md` has no rule for removing a motor, which also removes its brake.
- **Smallest fix:** add that line (`library/standards/SECOND.md`, change 4). Cost: none. Effort: minutes.

## 3. Test each brake at 1.3 times its load, every shift

- **Rule:** the brake must *feel* 1.3 times the load, gravity included, at least every 8 hours. Plant a weak brake once and see the test fail.
- **Why:** a worn or greasy brake gives no sign.
- **Fails when:** the gear breaks. It also proves holding, not stopping.
- **Strength:** strong, one authority.
- **Source:** FBHM-005, section 4 and table 2, items 2.1 to 2.6.
- **Check:** 1.3 × 17.3 = 22.5 N·m, or 1.5 N·m at the motor, arm hanging. Pushing a level arm up loads it with only 0.35.
- **By hand:** from 1 m/s, a healthy 60 N·m brake stops the hand 9 to 24 mm after gripping. One that just passes needs 74 to 200 mm (arm inertia 0.31 to 0.83 kg·m², `library/bench/safety.md`).
- **OUR STATUS: missed.** `topics/STOPBOARD.md:255` asks for 1.0 times the load, at start only. Its model never tried a weak brake.
- **Smallest fix:** specify 1.5 N·m net, arm hanging, every shift, after the drives wake (`library/brakes/SECOND.md`). Cost: none. Effort: minutes for the page; code not estimated.

## 4. Clearing a stop never starts motion

- **Rule:** a reset only *allows* a start. A person then commands it separately.
- **Why:** whoever clears the fault may be in danger.
- **Fails when:** the person starting cannot see the whole area.
- **Strength:** strong.
- **Sources:** HSE L22, paragraph 165. A cleaned light sensor restarted a robot, which struck the cleaner ([OSHA manual](https://www.osha.gov/otm/section-4-safety-hazards/chapter-4)†, V.4, example 4).
- **Check:** trace every way out of a stop: power back, cable back, reboot. Under an hour.
- **OUR STATUS: followed in the program, one gap.** A separate start button exists (`topics/BOARDFIRMWARE.md:57`). The board design lacks it.
- **Smallest fix:** add it to `topics/STOPBOARD.md`. Cost: one button and two wires, not priced. Effort: under an hour on paper (estimate).

## 5. Put the watchdog on another chip; brake first, reset second

- **Rule:** a *watchdog* is a timer that acts unless a program proves it is alive. Feed it only when every task has reported. Reset only after the slowest brake has gripped.
- **Why:** a crashed program cannot rescue itself, and a reset drops motor torque at once.
- **Fails when:** the program runs but is wrong. That needs a second sensor.
- **Strength:** strong for checking tasks, medium for a separate chip. Brake-first is our inference.
- **Source:** Ganssle, 2004 ([mirror](https://madness.tmok.com/~sukovic/old_site/repair/www.ganssle.com/watchdogs.pdf)), opening and "WDTs for Multitasking". A spacecraft lost its fuel when its program hung.
- **Check:** for each task ask: if only this stops, what notices? Under an hour.
- **OUR STATUS: followed, one hole.** A separate timer closes the brake (24 to 32 ms), then resets after about 45 ms. If the board loses power, or a drive misbehaves, both happen at once and the arm falls until the brake grips (`topics/STOPBOARD.md:44`, `:175`).
- **Smallest fix:** none designed; cost and effort unknown.

## 6. Choose what each joint does when commands stop

- **Rule:** time limit = acceptable travel / speed. Choose hold, damp or off per joint.
- **Why:** otherwise a joint may carry on with its last order.
- **Fails when:** the limit is shorter than normal computer pauses.
- **Strength:** strong; the formula is arithmetic.
- **Source:** a robot reportedly crashed a car after losing contact, when it could have stopped ([DARPA teams' paper](http://chenggang-liu.com/publications/jfr-what.pdf), page 11).
- **Check:** 20 mm at 1 m/s allows 20 ms. One line per joint, under an hour.
- **OUR STATUS: broken for a good reason.** We use 50 ms, then slow and hold (`topics/PACKAGE.md:140-141`): about 50 mm at 1 m/s. With 20 ms, a computer pause stopped three of three healthy simulated arms (`topics/CAPSTONE.md:103`).

## 7. Remove pinch gaps, and plan how to free someone

- **Rule:** leave 25 mm for a finger, 100 mm for a hand, 300 mm for a head, or cover the gap. For the rest, write how to open them without the computer.
- **Why:** a trapped body cannot move away, and stopping does not free it.
- **Fails when:** the danger is impact or shearing. Opening a brake may drop the arm.
- **Strength:** strong for gaps, medium for the plan.
- **Sources:** [ISO 13854:1996 sample](https://cdn.standards.iteh.ai/samples/22598/44d1054ccf4f41e1adefb8020dbaaa13/ISO-13854-1996.pdf), table 1, a replaced edition. Freeing one man took about 30 minutes ([Etherton and Collins](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf), pages 15-16).
- **Check:** move each joint in CAD and list closing gaps. Under an hour per limb.
- **OUR STATUS: missed.** No page has a plan (`library/standards/SECOND-3.md:20`). A word search found no gap list.
- **Smallest fix:** half a page before a braked joint gets power: drive off, then support the arm. Cost: none. Effort: about an hour (estimate).

## Left out, not wrong

- **Motor stops, brake holds:** see [motors](motors.md), rules 3 and 4.
- **List every single fault:** done. Of 128 listed breaks, 3 remove the stop (`topics/STOPBOARD.md:3`).
- **Never charge lithium alone; if it smokes, leave:** already in `library/battery/fire.md`.

## Rejected

- **"Below 250 mm/s, or 150 N, contact is safe":** clamping force and body part decide.
- **"Cutting all power is always safest":** a held arm can fall.
- **"A tested brake lets people go under the arm":** long or frequent stays need redundant holding (FBHM-005).
- **"Test 100 times as often as you need the stop":** FBHM-005 waives it for these brakes.
- **"A 25 mm stop button is best":** only two sizes were tested.
