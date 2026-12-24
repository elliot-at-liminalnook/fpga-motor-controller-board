# Desk review of the landing-catch code

**Verdict: the physics core looks sound. The errors are in one pencil sum, one table heading and the scoring words.** We found nothing that reverses the main advice: fit the 46 mm block, tie the windings, keep the brake for holding. One explanation on the page is wrong by up to eight times, and "ended still" does not mean what it says.

This was reading and hand arithmetic only. Nothing was run, so every "would move" below is a prediction. All project numbers are **our simulation** or estimates.

Read in full: every source file in `independent/commercial/studies/landcatch`. Also read: its test file, parts of its stored results, and `topics/LANDCATCH.md`. Line numbers are from 2026-12-23.

**Words.** *Fold*: how far the leg has shortened. *Notice*: the moment the stop electronics learn of the fault. *Hit*: the leg reaches its hard stop faster than 0.3 m/s.

## Suspected bugs

### 1. The "35 to 76 mm" sum keeps the motor pulling after it was switched off

- **Where:** `gait.py:14-17` and `:32`; quoted in `topics/LANDCATCH.md:182`.
- **Does:** applies full wrong-way torque for the notice time plus the brake's 30 ms.
- **Should:** pull only until the notice, then coast. The simulation does this: `sim.c:55` and `:59` set the motor force to zero at the notice.
- **By hand:** force 42 A × 0.083 N·m/A × 85.7 /m = 299 N. Moving mass 0.381 + 3.99 = 4.37 kg. So 68.4 m/s².

| Noticed after | Fold at notice | Speed then | Coasting for 30 ms | Total | Page says |
|---|---:|---:|---:|---:|---:|
| 2 ms | 0.14 mm | 0.14 m/s | 4.1 mm | about 4 mm, up to 7 with gravity | 35 mm |
| 17 ms | 9.9 mm | 1.16 m/s | 34.9 mm | about 45 mm, 43 with friction | 76 mm |

- **The stored runs side with the correction.** The leg stands 20 to 40 mm folded and has 65 mm. Spread evenly over both ranges, the page's sum predicts about 89 of 96 machines at the stop. The corrected sum predicts about 20. `gait.json` has 26 hits plus 9 softer arrivals at the lowest speed.
- **Why the test missed it:** `test_soft_landing_does_not_save_the_brake` compares with a run whose notice comes after 1 s, so the motor never stops.
- **Moves:** the sentence becomes "about 4 to 45 mm". The simulated table stays. An early notice then matters far more than the page suggests.
- **Confidence:** high.

### 2. The slowest landings are not that slow, and their faults come late

- **Where:** `model.py:52` takes touchdown as gap ÷ speed and ignores gravity. `gait.py:6` uses speeds down to 0.05 m/s. `V0` is the speed at the start of a 1 to 4 mm gap, not at the floor.
- **Should:** touch speed = √(v² + 2 g gap); touch time = (touch speed − v) ÷ g.

| Column | True touch speed | Touch time used, 4 mm gap | True touch time | Faults start late by |
|---|---:|---:|---:|---:|
| 0.05 m/s | 0.15 to 0.28 m/s | 80 ms | 24 ms | 10 to 56 ms |
| 0.2 m/s | 0.24 to 0.34 m/s | 20 ms | 14.7 ms | up to 5 ms |
| 1.2 m/s | 1.21 to 1.23 m/s | 3.3 ms | 3.3 ms | under 0.1 ms |

- **Moves:** the first two gait columns are nearly the same test (26 and 28 hits). At "0.05 m/s" no fault falls before or at touchdown. Relabel the column. The hit counts probably change little, because these hits happen while standing.
- **The main tables are safe:** the error is under 3 % in speed from 1.2 m/s up.
- **Confidence:** high for the code, medium for the small effect.

### 3. "Ended still" is judged on the highest hop at any time

- **Where:** `sim.c:100` keeps the largest height of the foot after the fault. `model.py:113` calls the run "hops" if that ever exceeded 10 mm. The page heads the table "Machines that ended still, with the foot on the floor".
- **Should:** judge the end on the last 100 ms, and report the largest hop separately.
- **By hand:** gear, foot spring and floor in series give about 15.5 kN/m. With 8.35 kg that is 43 rad/s. The foot's damper gives about 12 % of critical damping, so bouncing on the floor fades as e^(−5.2 t). After 0.7 s only 3 % is left. A leg that hopped 11 mm once can stand quietly at the end and still count as not still.
- **Moves:** more machines would count as still, most in the rows with a brake (full set, 1.8 m/s, torque gone: now 0 of 200). "The brake makes the leg hop more" survives. "The leg does not come to rest" is not shown.
- **Also affects:** `library/landing/REPORT.md`, finding 2.
- **Confidence:** high for the code and heading, medium for the size.

### 4. Two ideas are judged right at the 0.3 m/s limit

- **Where:** `model.py:113`, with sizes in `model.py:56` and `study.py:46-47`.
- **Does:** an oil block or damper lets the leg sink at a steady speed. The limit lies next to that speed, so the size tried decides the verdict.
- **Oil block:** steady speed = √(78.5 N ÷ 600 N·s²/m²) = 0.36 m/s, always a hit. An 8 kg leg needs 872 or more. The largest size tried was 700. Its 24 of 24 hits were therefore almost fixed in advance.
- **Damper:** 78.5 N ÷ 300 N·s/m = 0.26 m/s, but a damper 25 % weak gives 0.35 m/s. At 1.2 m/s with torque gone, no arrival was faster than 0.342 m/s, yet 5 of 24 count as hits. With 500 N·s/m, `tune.json` has 0 of 24.
- **Moves:** damper hits fall sharply with a slightly larger size or limit. The oil block stays out for a better reason: at size 700 and 1.2 m/s its leg force reached 3,996 N.
- **Confidence:** high.

### 5. A hit count of zero can hide a worse blow

- **Where:** `model.py:111-113`. Leg force plays no part in the verdict.
- **Example at 1.8 m/s with a broken gear:** the brake alone hits the bare stop and scores 200 of 200 bad, at up to 1,751 N. Windings with the short TS35-19 block score 0 of 96 bad, at up to 2,209 N. The machines differ, so compare roughly.
- **Should:** publish a second count of machines above a stated leg force.
- **Moves:** the TS35-19 row goes from perfect to worst in its table. The TR76-46 rows keep their lead.
- **Confidence:** high. The page prints the forces, but the hit columns lead.

### 6. Only the first touch of the stop is judged, even before the fault

- **Where:** `sim.c:78` stores time and speed once. `model.py:113` uses only that speed.
- **Hides a hit:** a healthy 2.4 m/s landing can brush the stop below 0.3 m/s. If the drive then dies with the leg 25 mm higher, it falls back at √(2 × 9.81 × 0.667 × 0.025) = 0.57 m/s. That run still counts as soft.
- **Invents a hit:** if the healthy leg touched faster than 0.3 m/s, the catch is blamed for it.
- **Should:** keep the fastest contact after the fault, and count earlier contact separately.
- **Moves:** possibly the no-block rows from 2.4 m/s, in either direction, and 25 mm block rows with a late notice, upward. The 46 mm rows with no contact at all cannot move.
- **Confidence:** high for the code, low for any visible change.

### 7. Block energy is the part kept, not the energy put in

- **Where:** `sim.c:97` adds force × movement in both directions.
- **Example:** 10 J in with 35 % absorbed is booked as 3.5 J. The maker's 34.5 J rating is for energy in.
- **Moves:** "at most 14.2 J at 3.0 m/s" goes up. Already found in [the landing report](../landing/REPORT.md), finding 1.
- **Confidence:** high.

### 8. Smaller points

- **One open wire** (`model.py:84`) only doubles the resistance. By hand a motor with two live wires has twice the inductance too, and its force pulses to zero. At 1.8 m/s the model keeps 56 % of the drag where 50 % is right. Small effect. Confidence: medium.
- **One-way friction** (`sim.c:91`) is left out of the largest leg force (`sim.c:100`), so that force can be up to 190 N too low. It is not in a published force table. Confidence: high.
- **"Sinks"** (`model.py:113`) compares two 50 ms averages. A leg still bouncing on its block can trigger it. With a broken gear 137 of 200 machines carry this label. Confidence: medium.
- **Shared machines.** `gait.py:20` and the stored `fail.json` both use machines 0 to 95 of the stream "again". The page calls each set "96 other machines". They are not independent of each other. Confidence: high.
- **Shared random number.** `m['late']` sets both the failure moment (`study.py:11`) and the wire's delay (`model.py:52`). The delay moves by only 0.12 ms, so this is harmless. Confidence: high.

## Hidden assumptions

- **Lost torque is always noticed in 0.17 to 0.29 ms** (`model.py:52`). The late-notice rows cover only the wrong-way fault. A drive that quietly stops pushing while its health wire stays good is not tested.
- **The healthy controller knows too much** (`sim.c:53-54`): the exact spring rate, and whether the foot is on the floor. It does not know the true body mass, which is fair.
- **8 kg rides on one leg.** A robot with about 24 joints may weigh several times that. Energy, sinking speed and forces all grow with it.
- **The gear breaks open, never jams.** A jammed gear makes the leg stiff at once, and nothing on the motor side can soften it.
- **Fold and joint angle are proportional** (fixed 0.14 m lever). A real knee changes its lever as it folds.
- **The motor's magnetism never saturates and its magnets survive,** at up to 218 A. Less inductance at high current would raise the 994 N limit.
- **The foot plate's end stop returns all its energy** (`sim.c:82`, no damping of its own).
- **Each machine has one notice delay** for all eight moments, so 200 machines give 200 delays, not 1,600.
- **On the complete joint** (`on_joint.py`), the short starts after exactly 0.65 ms with exactly 50 mΩ. There is no tolerance.

## Checked and right

- **Gear side and units.** 12 ÷ 0.14 m = 85.7 /m. Rotor 5.43e-4 kg·m² × 7,347 = 3.99 kg at the foot.
- **Winding equations** (`sim.c:62`). We solved the two current equations again: signs and coupling agree, and the force opposes motion.
- **Sinking speed.** 1.5 × (20 × 0.002767 × 85.7)² ÷ 0.0771 Ω = 438 N·s/m, so 78.5 N gives 0.179 m/s. Agrees.
- **Largest winding force.** 1.5 × 20 × 0.002767² × 85.7 ÷ (2 × 9.9 µH) = 994 N. Agrees.
- **Brake with no delay.** 3.84 J ÷ (343 − 78.5) N = 14.5 mm. Agrees.
- **Order of update.** Speeds first, then positions. Dry friction can stop a motion but not reverse it.
- **Energy books.** Each spring, damper and friction term we followed is counted once. A closed sum does not prove the force law is right.
- **Fault knowledge.** Brake and windings wait for the notice, and a planted error tests this.
- **Streams.** Choosing, ranking and scoring use different seeds.
- **Page tables.** `page.py` picks the rows and faults its headings name, apart from the "held still" wording in bug 3.
- **Walking costs.** By hand 3.2 W of copper heat, 5.3 W in the damper, and 16.7 hours of damper life. All agree.

## Test proposals (described, not coded)

|Bug|Test|Passes when|Load|Priority|
|---|---|---|---|---|
|1|Wrong-way pull, foot off the floor, notice at 2 and 17 ms, no brake for 30 ms more|Fold is 4 to 7 mm and 43 to 45 mm, and the pencil function agrees within 6 %|light|high|
|2|Every machine at every gait speed: compare the planned touch time with the first floor contact|They differ by under 0.5 ms, and the column shows touch speed|light|high|
|3|A leg that hops 11 mm once, then rests for 100 ms|Counted as still at the end, with the hop reported beside it|light, then heavy to refill the tables|high|
|4|Repeat the damper and oil rows with the limit at 0.2, 0.3 and 0.4 m/s and sizes to 1,300|The page says which verdicts change|light|medium|
|5|Count machines above a chosen leg force from stored values|TS35-19 no longer looks perfect|light|high|
|6|Plant a soft healthy contact, then a 0.57 m/s fall after the fault|Scored as a hit; a hard contact before the fault is not blamed on the catch|light|medium|
|7|Squeeze a block with known energy once|Energy in and energy kept are both reported and differ by the returned share|light|medium|
|8|Friction part alone at constant fold speed; a two-wire motor at two speeds; a decaying bounce; a list of machine numbers per table|Leg force includes the friction; drag is half; not called sinking; no silent reuse|light|low|

**What would change our mind on the main advice:** any 46 mm row that gains hits at or below 1.8 m/s after fixes 2 and 6. By reading, we expect none.
