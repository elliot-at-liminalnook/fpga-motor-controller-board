# Battery, second opinion 3: fix the fuse order, the resistor rating and the "lead-acid" wording. Do not size a pack from the 20 mΩ figure

Written 2026-12-23. Reading and hand arithmetic only. Nothing was built, run or measured. Project numbers are simulation or estimates.

**My question for each finding:** if it is true, should a builder act differently, does the proposed change fix it, and is there a cheaper one?

**Answer.** Three changes stand almost as written: the main fuse, the clamp resistor's joules and the 12 V battery wording. Three need correction: the resistance budget, the battery signals and the smoke rule. The rest is already covered, or only corrects a sentence.

**The report missed our own data.** It says battery current in real motions is unknown. Our whole-robot runs already store its lowest and highest value. The largest I found is 41.6 A, against the 358 A used to discuss the main fuse.

## Verdicts

| Finding | Proposed change | Verdict | Reason in one line |
|---|---|---|---|
| 1 | Budget 20 mΩ for two heavy joints, so 8 strings of P42A | **Uphold with correction** | The sum is right. As a pack size it is a harsh bound. A higher empty limit is far cheaper than 72 cells |
| 1, change 1 | Work out battery current before choosing parts | **Uphold with correction** | Right order. Start from the stored peaks, then add the missing time course |
| 2 | Battery, main fuse, contactor, branch fuses | **Uphold** | A real gap. The new failure it brings is one we already simulate |
| 2 | JJN-200 as the size | **Not upheld** | Sized from 358 A. A small pack may not melt it |
| 3 | Clamp resistor for at least 154 J | **Uphold** | Cheap, and a common 50 W part would fail. `PACKAGE.md` still says 50 to 72 J |
| 4 | Clamp margin is 14%, consider 0.82 Ω | **Not upheld** as a part change | A rerun is enough. Below zero margin the voltage creeps up, it does not jump |
| 5 | Cell voltage, temperature and "charging blocked" into the stop logic | **Uphold with correction** | Send them to the robot computer and the start check, not to a trip |
| 6 | Keep A and B open, test the clamp each session | **Not upheld** as a change | No action follows. The clamp test at every start already exists |
| 7 | Thermal cut-out too slow | **Not upheld** as a change | The 20 ms check, branch switch and contactor already do this job. Correct the sentence |
| 8 | Write "sealed lead-acid, not lithium" | **Uphold** | Costs a few words. It must also change in two programs |
| 9 | On smoke, leave. Do not walk the robot | **Uphold with correction** | Right rule, wrong time. It belongs with the pack purchase, not in the stop design |
| 10 | Leave the moteus regeneration limit off | **Not upheld** as a change | It is already off in our settings. Only the reason is wrong |
| Advice | No pack yet, no lithium on the first bench | Already our rule | `RECOMMENDATION.md:74`, `topics/REGEN.md`, `MEASURE.md:75` |

## Details

### 1. The resistance budget: right sum, wrong use

**I get the same number.**
- `near.json` gives 41.12 A at 23.246 V on the bad day, which is 956 W.
- With 1.0% margin the joint needs 24.795 / 1.010 = 24.55 V. The resting empty pack is 26.1 V. That leaves 1.55 V.
- 956 / 24.55 = 38.9 A for one joint, 77.9 A for two. 1.55 / 77.9 = 19.9 mΩ.
- The stored margin is rounded to 0.01. Between 0.5% and 1.5% the budget runs from about 18 to 21 mΩ.

**What it assumes, all at once:** a 10% weaker motor, 30% more winding resistance, doubled friction that the motor pays in full, an empty pack, and two heavy joints at peak torque and top speed together.

**Our whole-robot runs draw much less.** Field `battery_a` in `independent/commercial/studies/robotpack/results/`, our simulation:

| Run | Highest battery current | Resistance that would use up 1.55 V |
|---|---:|---:|
| Both legs folding in 0.3 s, trunk held (`swing.json`) | 41.6 A | 37 mΩ |
| Crouch runs on an empty battery, highest (`ground.json`) | 29.3 A | 53 mΩ |

- Longer jobs average 17 to 118 W (`heat-*.json`). 118 / 37.8 = 3.1 A.
- **Limits:** a light example robot at 14:1, a 30 mΩ battery, and no running, stairs or fast walking. A real robot may draw more. The last column borrows the 15:1 voltage need, so it is a rough guide.
- So "four strings fail" is true for the bound. It is not shown for any motion we simulated. Four strings are 36 mΩ before wire.

**The cheaper change: stop earlier.** Call the pack empty at 3.1 V a cell at rest, not 2.9 V.
- 9 × 3.1 = 27.9 V. The room becomes 27.9 − 24.55 = 3.35 V.
- 3.35 / 77.9 = **43 mΩ for two joints**, in place of 20. For eight joints it is 10.8 mΩ, in place of 5.
- Four strings then pass the two-joint case with about 7 mΩ left for wire.
- The cost looks small. On Molicel's 0.84 A curve, 3.1 and 2.9 V are roughly 100 mAh apart out of 4,200 mAh. I read that by eye from the P42A sheet, p. 1, and it is not a true resting curve.

**What eight strings would bring:** 5 kg, 1.1 kWh, and 37.8 / 0.018 = 2,100 A into a short. That is a bigger fire and a harder fuse problem.

**Do this:** correct `topics/LATEST.md:112` to 20 and 5 mΩ at 15:1. Write the empty limit beside it. Do not turn it into "buy 8 strings".

### 2. Main fuse: yes. JJN-200: not yet

**The gap is real.** `topics/STOPBOARD.md:34` draws battery, contactor, fuse. `topics/SHORT.md:151` already lists the main fuse as open work, so this finishes a known job and adds the position.

**What it breaks:** if the main fuse opens, the whole robot loses its battery. Brakes close and braking energy has only the clamps. That is the "battery drops out" case we already simulate: 42.3 V with clamps working.

**The size must follow the pack.** From the maker's curve as read in [fuses](fuses.md), finding 6:

| Pack | Short current | JJN-200 melts in |
|---|---:|---|
| One string of P42A, 144 mΩ | 263 A | minutes, or never |
| 45 mΩ in all | 840 A | about 70 ms |
| 20 mΩ | 1,890 A | about 4 ms |

- A 200 A fuse behind a small pack gives false comfort. Something else must then open first, such as the pack's own protection.
- The main cable must suit the fuse. No page sizes that cable. A 200 A fuse means heavy cable through the robot.
- The peaks above hint that a smaller fuse may do. It must still let a 60 A branch fuse open first.

**Do this:** draw the main fuse first in line now. Leave its size blank until pack, cable and current are known. The first bench uses a current-limited supply, so nothing there waits for it.

### 3. Resistor: specify joules

- `rail.json` stores 153.5 to 153.6 J in one clamp when one threshold sits low in a slow stop. `topics/LATEST.md:107` and `topics/PACKAGE.md` already say to allow for neighbours. The parts row still says "about 50 J, 72 J".
- That row is what a buyer would use, so the fix matters.
- In the whole-robot runs all clamps together burned at most 24 J (`topics/ROBOTPACK.md:147`). So 154 J is a bound. It is still worth meeting, because a larger resistor is a small change.
- **Allow for 15:1 too.** With the report's 8%, 154 × 1.08 = 166 J. I did not check the 8%. HSC100's 360 J still covers it 2.2 times, if TE's graph applies.
- **An alternative the project already names:** clamps that come on gradually share the energy. That adds circuit design. The bigger resistor is simpler.
- **What it brings:** a heavier part to mount. It does not replace the 20 ms stuck-clamp check.

### 4. Clamp at 15:1: rerun, but change nothing yet

- The arithmetic holds: 40.8² / 1.0 = 1,665 W against 1,465 W.
- **Running out of margin is not a cliff.** Above it the voltage settles at √(P × R). Even the cautious 1,843 W gives √1,843 = 42.9 V. The diodes start at 44.4 V or higher, and the drive limit is set at 47.8 V.
- The clamps also help each other through the shared line. One dead clamp still gave 41.0 V in the robot runs. From 1 to 10 Ω the voltage stayed at 40.8 to 41.0 V (`topics/ROBOTPACK.md:146`, `:163`).
- 0.82 Ω has a price: a stuck clamp burns 37.8² / 0.82 = 1,743 W, not 1,429 W. In 20 ms that is 35 J, not 29 J.
- **The stronger reason for a lower value is speed.** `topics/LATEST.md` already asks for 0.7 Ω if joints can go 1.5 times faster than the job. Decide on that, in the same rerun.

### 5. Battery signals: useful, but not as a trip

- **The electrical case is already covered.** `topics/STOPBOARD.md:57` gives the clamp exactly this job: "when the battery cannot take it". The clamp is sized with the battery absent.
- What is left is a blocked battery **and** a dead clamp. The start test looks for the dead clamp (`topics/STOPBOARD.md:256`).
- **The new failure:** each trip input adds false stops. Closing every brake while stepping felled 45 of 76 simulated robots (`topics/ROBOTSTOP.md`). A cold cell must not do that.
- **Cheaper and better:** the robot computer reads the pack. It refuses to start hard work when a cell is cold, hot or too full. It warns early when a cell is low.
- The low-cell warning may matter most. A pack that switches itself off when empty takes the whole supply away in mid-step.
- **For the buyer:** ask for a pack that reports cell voltage, temperature and its charge and discharge state. That belongs in the battery specification.

### 6, 7 and 10. True, but nothing to build

- **6.** Leaving A and B open changes no part, wire or test. Arrangement A repeats the "stop charging at 75 to 80%" rule in `topics/REGEN.md`. B would make a dead clamp matter at every strong stop, so do not add the one-way switch now.
- **7.** `ARCHITECTURE.md` already answers a stuck transistor with the main contactor first. `topics/STOPBOARD.md:289` finds a stuck clamp in 20 ms. Rewrite the line so the cut-out is not counted as the protection. It may stay as a slow extra.
- **10.** I read the code. `bldc_servo_control.h` adds direct-axis current, which only heats the winding, and passes the braking current on unchanged. The header comment says the same. Our settings list already has NaN, which means off. Correct the reason in `topics/PACKAGE.md:139`.

### 8. Lead-acid: change the programs too

- A beginner could buy a lithium "sealed 12 V battery" from our present words. The fix is nearly free.
- **The report names two places. There are more:**
  - `MEASURE.md:75` and `:127`
  - `topics/FIRSTJOINT.md:7`, `:188` and `:243`
  - `independent/commercial/studies/firstjoint/record.py:21`
  - `independent/commercial/studies/firstjoint/noise.py:4`, `:244` and `:259`
- **The trap:** `record.py` accepts only one exact sentence, and `FIRSTJOINT.md:243` prints it. Change one without the other and the recording is refused. Change both together.
- Lead-acid still gives a large short current. Keep the 5 A fuse at the plus terminal.
- Leaving out the battery recording is already allowed. The answer is then "unclear".

### 9. Smoke: a rule for the day a pack arrives

- The ten-second case came from a pack charged far beyond its limit with its protection bypassed. Other packs took over five minutes. Planning for the short case costs nothing.
- `topics/ROBOTSTOP.md:229` already says not to ask a stopped robot to walk away. It does not mention smoke.
- **Correction:** put the rule in the battery buying and charging instructions. Add one line to `ROBOTSTOP.md`. Do not add a smoke input to the stop board on this evidence.
- No early step uses lithium, so this delays nothing.

## Corrections to the report itself

1. "Battery current over time in real motions" is not fully unknown. The peaks are stored. The time course and the RMS value are not, so the first experiment card needs a rerun that logs current.
2. [Fuses](fuses.md), finding 6, says no simulated current for the whole pack was found. `battery_a` in the robotpack results is that current.
3. The list of places for "lead-acid" is incomplete.

## What I did not check

- The TE, Eaton and Sensata graphs. I used the values in the area's own pages.
- The fire sources and the TI example settings. I took them as true, which is my role here.
- The 8% more energy and the 704 W at 15:1.
- Whether the robotpack peaks cover the hardest motion a real owner would ask for. They probably do not.
