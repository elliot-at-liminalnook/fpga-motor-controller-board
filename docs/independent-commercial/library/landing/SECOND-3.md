# Second look 3 of 3: what the landing findings change for a builder

**Do not adopt "delay the brake until the leg is at rest".** It rests on a score that does not mean "ended still". At walking speed it would let the leg sink to its stop. The other changes are mostly corrections to text, limits to write down, or conditions on a circuit that nobody has designed.

My question was: if the finding is true, does the change help, what does it break, and is it already handled? I read stored results and code. I ran nothing. All project numbers are **our simulation** or hand sums. Nothing was built or measured.

**Words.** *Tied windings*: the motor's three wires joined, so the turning motor brakes itself. *Tie circuit*: the switches that would do this. *Fold*: how far the leg has shortened.

## Verdicts

|Finding|Proposed change|Verdict|Reason in one line|
|---|---|---|---|
|2|Delay the brake until the leg is at rest|**Not upheld** as a design rule. Keep as a test|At up to 0.6 m/s the prompt brake held 96 of 96 legs. Tied windings alone let 96 of 96 sink to the stop|
|1|Correct the block's energy claim|**Uphold with correction**|The sentence is wrong. The part, its size and the 1.8 m/s limit do not change|
|4|Drop the normally-on transistor|**Uphold**|Do not order it. No circuit uses it yet, so nothing else changes|
|5|Give the tie circuit its own stored charge|**Uphold with correction**|Needed, but charge alone can short the battery. It must also wait until the drive's transistors are off|
|7|Choose the tie resistor per joint|**Not upheld** yet|With a working brake, 50 mΩ is the only value tested on the arm, and it did well|
|7|Test whether the magnets survive tying|**Uphold with correction**|A test at 71 A proves nothing. It must pass 168 A with a warm rotor|
|6|Test the block cold|**Uphold with correction**|Also write down a lowest temperature. Judge force, not hits|
|8|Simulate a hydraulic absorber|**Not upheld** as a change|Optional study. It brings side-load, cold and weight limits|
|9|Give the damper a build-up time|**Not upheld** as a change|No damper is in the chosen set. A warning on the page is enough|
|10|Stiffer knee spring with a clutch|**Not upheld**|A weak spring without a clutch already has a stored result nearly as good|
|3|None proposed|No change|Correctly says that outside proof is missing|
|Table, last row|RECOMMENDATION.md line 114 is out of date|**Uphold**|No top-level page links to the block study, so a builder will not find it|

## Details

### Finding 2: the brake delay

**The score does not mean "ended still".**
- `studies/landcatch/model.py`, `verdict()`, calls a leg "held" only if its foot never rose more than 10 mm after the fault. It must also swing by less than 10 mm at the end.
- One 11 mm hop followed by perfect rest therefore counts as "hops", not "held".
- One such run in eight is enough to mark the machine.
- So "with the brake added, 0 ended still" is not shown. In the flight runs, 79 of 100 were marked "hops" and 21 "sinks". The stored files do not say how many were at rest at the end.
- LANDCATCH.md words its "held still" tables the same way. That needs the same correction.

**The bounce costs little in this model.** Torque lost in flight at 1.8 m/s, 100 machines, `results/rough.json`:

|Set|Largest leg force|Hits on the stop|
|---|---:|---:|
|Tied windings and 46 mm block|487 N|0|
|The same with the brake|675 N|0|
|The same with the brake, but the gear broken|906 N|0|

The leg must survive about 900 N for a broken gear anyway. Delaying the brake does not lower that figure.

**At walking speed the delay does harm.** Torque gone, 96 machines, `results/gait.json`:

|Landing speed|Prompt brake: held|Tied windings alone: sank to the 65 mm stop|
|---|---:|---:|
|0.05 to 0.6 m/s|96 of 96 at each speed|96 of 96 at each speed|
|0.9 m/s|75 of 96, the rest hopped, no hits|96 of 96|

- These faults strike from 10 ms before touchdown to 150 ms after it.
- By hand: 0.179 m/s × 0.3 s = 54 mm of sinking. A standing leg is folded 20 to 40 mm, so only 25 to 45 mm are left before the stop. It gets there before a 300 ms delay ends.
- Our simulated walk lands at about 0.7 m/s at most in the middle robot (STEPPING.md line 228). It is not a jumping robot.
- ROBOTSTOP.md got 2 falls in 76 with a stopped joint that locks within about 29 to 44 ms. A joint that sinks for 300 ms was not tested there.

**It needs hardware that does not exist.**
- Without a tie circuit, a delayed brake leaves the leg limp.
- The brake closes when its current stops. Holding it open after a power loss needs stored energy: 8 V × 0.84 A × 0.3 s = 2.0 J per brake.
- A capacitor falling from 24 V to 10 V would need 2 × 2.0 J / (576 − 100) V² = 8.4 mF.
- That removes a good property of the stop board: today, losing power closes the brake.
- A delay used by mistake on an arm drops the load. By hand, brakes/REPORT.md already gives 32 mm for 45 ms.

**Cheaper:** keep "brake at once" everywhere. Keep the advice LANDCATCH.md already gives: the brake is for holding, not for catching. Revisit only for a robot that lands above about 0.9 m/s, has a working tie circuit, and knows that the foot is in the air.

**Correct the experiment card too.** Record the time to rest, the hop height and the fold at rest. Include 0.05 to 0.9 m/s and faults while standing.

### Finding 1: the block's energy

- `sim.c` line 97 adds force times movement in both directions, so 14.2 J is not the energy of one squeeze. The correction is right.
- An independent ceiling at 1.8 m/s, gear broken: 0.5 × 8.8 kg × (1.8 m/s)² + 8.8 kg × 9.81 m/s² × 0.087 m = 14.3 + 7.5 = 21.8 J. That is under 34.5 J without using the block's curve.
- A builder buys the same block and keeps the same 1.8 m/s limit. This is a text correction, not a design change.
- The 60 ms late notice is a stress case. STOPBOARD.md ends the push of a wrong program after 12.5 ms.

### Finding 4: the transistor

- The [onsemi sheet](https://www.onsemi.com/download/data-sheet/pdf/uj3n065025k3s-d.pdf), pp. 2-3, confirms 650 V, 85 A continuous at 25 °C, and 43 mΩ typical at 175 °C and 20 A. I did not re-read the curves.
- "Does not fit" is slightly strong. The 168 A occurs only when the motor pulls the wrong way. With torque gone the full set peaks at 69 A.
- The action is still right. The page itself calls the part "a candidate, not a design".
- **Do not hurry to replace it.** The block alone had no hits at 1.8 m/s. The tie circuit lowers the force only while the gear is whole.

### Finding 5: stored charge

- The code agrees: `bldc_servo_control.h` lines 1776 to 1800 move the drive to its fault state on a driver fault, too high a bus, or a bus under 4 V.
- **New failure:** a charged tie circuit that closes while the drive still switches shorts the supply. LANDCATCH.md already warns of this.
- **Requirement to write down:** own charge, and closing only after the drive is held in reset. A tie that sticks closed must be found at the next start.
- This is a condition on a future circuit. It is not a reason to build one first.

### Finding 7: resistor and magnets

**Resistor.**
- The 1.29 rad/s sink is a steady speed with no brake. Our arm has a brake that grips in 24 to 32 ms.
- With 50 mΩ and the brake, the hand moved 43 to 55 mm and the gear saw 49 to 66 N·m. With the brake alone it was 80 to 111 mm and 76 to 114 N·m (LANDCATCH.md, 16 machines, one test case).
- A bare short is the riskier choice: up to 130 N·m by hand.
- The report names no better value for the arm. Keep 50 mΩ on paper until the arm is simulated with other values.
- The slower sink matters only if the brake is dead. That deserves one row in that simulation.

**Magnets.**
- The report's card expects "no lasting change at 71 A". The maker already allows 80 A for 3 s, so that result would tell us nothing.
- The test must reach at least 168 A, with a warm rotor. shorting.md, card A, has the better version.
- It matters even without a tie circuit. Shorting through the drive already peaks at 108 A in REGEN.md and about 130 A in GUARDPACK.md, both simulated.

### Finding 6: the cold block

- A stiffer block is squeezed less, so it will not cause hits. The card's "any hit at 1.8 m/s" cannot catch the real problem, which is force.
- A stand-in is already stored. The much stiffer TS35-19 block gave no hits at 1.8 m/s, but up to 2,209 N with a broken gear, against about 900 N (`results/fail.json`).
- **Cheaper first step:** state that the leg is for room temperature only. Test cold before anyone uses it colder.
- The foam in the patent is another material, so 1.5 to 1.9 is a warning and not a design value.

### Findings 8, 9 and 10: other absorbers

- **Hydraulic absorber.** The [ACE sheet](https://clcautomation.github.io/documents/pdf/ace/ft_mc150-mc600.pdf) gives 9 to 136 kg effective weight, 2° of side load, and 0 to 66 °C. By hand in absorbers.md, our leg sits at 8.9 kg, just under the minimum. A folding knee would need a guide. This is worth studying only if the leg cannot be made to survive 900 N.
- **Damper delay.** At 1.8 m/s a leg folds up to 1.8 m/s × 0.024 s = 43 mm in 24 ms. So the "damper + block" row looks better than a real one may be. Add that warning beside the row. Nobody is advised to buy the damper.
- **Stiff spring with clutch.** It promises about 620 N. The stored set of tied windings, weak spring and 25 mm block gives 722 N at 1.8 m/s without a clutch. A clutch adds a part that can fail open.

### RECOMMENDATION.md line 114

- It says nobody here has designed a mechanical catch. That is still literally true, but a block has been sized on paper.
- A search of the top-level pages found no link to LANDCATCH.md.
- **Suggested change:** link it. Say "sized in simulation, not designed", and name the 46 mm of extra fold. That room must be reserved before a leg is drawn, so it is the most useful landing advice for a builder.

## What I did not check

- The patent, the damper papers and the ODrive page. I took their numbers as true, as my question requires.
- The transistor's curves.
- How many braked legs were at rest at the end. That needs a new run.
