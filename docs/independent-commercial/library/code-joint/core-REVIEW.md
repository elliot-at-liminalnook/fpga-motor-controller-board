# Attack on the desk review of `joint/core.cpp` and `joint/core.py`

**Verdict: all eight reported bugs exist in the code. Four of their stated consequences are wrong or too small.** The reset bug matters most, and it reaches further than the first reader said. It does not only delay one row. It also gives the wrong part the credit in the table "Which part acted". No published distance outside the crash row was found to be wrong.

Read on 2026-12-23. This is code reading, hand arithmetic, and reading of stored rows. **Nothing was run.** Every number is from our simulation or worked out by hand. Nothing is measured. Paths are under `independent/commercial/`. "Stored rows" means `joint/cases/results/level1-confirmation.json`.

## Words

- **Health wire:** a line the drive toggles at every control step while it works.
- **Stop wire:** a line that makes the drive's program let go when it opens. The program needs two control steps in a row, so more than 50 µs and up to about 100.
- **Reset lead:** a line that holds the drive's processor in reset. Our model switches the transistors off 11 µs later.
- **Owed current:** what the supply expected the drives to draw, minus what they drew. It is put back in the next step.

## The eight reported bugs

| # | Reported bug | Verdict | What changes against the first review |
|---|---|---|---|
| 1 | A reset drive goes on running its program | **Upheld, and bigger** | Pulses last about 20 ms, not 9. A results table is wrong too |
| 2 | "Orders lost" shares its dice | **Upheld, stronger** | The row says only what its worst machine says |
| 3 | "Winding hot" heats twice | **Upheld, one part refuted** | On cold machines the error goes the other way |
| 4 | Owed current is carried in amperes | **Upheld** | The energy account does see it |
| 5 | `supply_cut` and `gate_off` do not work | **Upheld, dormant** | No change |
| 6 | The energy account proves less than stated | **Upheld in part** | One claim is wrong, one unfair. A cause is offered below |
| 7 | Peaks include the time before the fault | **Upheld, low** | No change |
| 8 | `felt()` is computed and never used | **Upheld, cosmetic** | No change |

### 1. Reset does not stop the program: upheld, and bigger

**The code.** `jc_reset` only calls `stop_gates` (`core.cpp:19`). `control()` returns early for `hang` and `dead_mcu`, not for a reset (`studies/capstone/joint.hpp`). `core.cpp:27` does stop the health edge after a reset. But `ImageDrive.advance` ignores that value and counts the program's own pin changes (`image/level1.py:47-49`). So only the newer drive class has the health-wire part of the bug. The older `HostDrive` does not.

**Correction 1: the drive looks alive for about 20 ms, not 9.** In machine 15 the board closed the brake at 8.86 ms because the *bus* was silent. The pulses were still there: at 11.86 ms the log says "drive silent on the bus, pulses present". The board reported the drive quiet at 23.36 ms. It waits 3 ms before saying so (`ask_drive_ms`), so the pulses ended near 20 ms. I did not find what ended them.

**Correction 2: more than one row moves.** The scorer reads the program's error code for up to 6 ms after the transistors go off (`cases/scoring.py`, `acts`). A program that lives on in reset writes such codes. Two groups follow.

*Group A: "drive error check" gets credit for the board's reset.* In 31 stored rows the board logs "reset", and exactly 0.25 ms later the table books "drive error check, error 75". The trace has one row each 0.25 ms, so this is simply the first row after the reset.

| Case | Rows |
|---|---:|
| stop wire stuck at run | 16 |
| current limit lost and wild orders | 8 |
| neighbours brake, battery refuses, clamp dead | 6 |
| motor angle slipped, joint angle sensor frozen | 1 |

- Expected after a fix: "drive error check, acted at all" falls from 311 to 280. "First" stays at 274, because the watcher was already first in these rows.

*Group B: "stop wire" gets credit for the reset lead.* When the watcher's processor dies, its pins let go. Reset lead and stop wire then act in the same step (`outside/boards.py`, `step`).
- The reset acts after 11 µs, the stop wire after more than 50 µs.
- In "watcher dead", machine 1, the outputs are off at 17 µs, and machine 4 at 27 µs. The stop wire cannot do that.
- Still the table says "stop wire, error 66", because the program in reset goes on and reads the wire.
- This covers "watcher dead" (16 rows) and "weak wrong voltage, watcher dead" (16 rows). They are **32 of the 37 rows** in which the stop wire is said to act first. The other 5 are "stop wire broken", which are genuine.
- "Stop board loses power" (16 rows) has the same false entry, but not as the first to act.
- Expected after a fix: stop wire first 37 to 5, acted at all 161 to about 113. I did not check the other cases in that count one by one.

**What stays right.** The transistors do go off at the right time. So distances outside the crash row should not move. The crash row's expected new values in the first review (worst about 17 mm, middle about 9 mm) look right to me: the frozen-program row is the fair comparison.

**Wrong conclusion to avoid:** "the stop wire is the first defence when the watcher dies". These rows show the reset lead, not the stop wire.

**Confidence: high.** Code, times and counts agree.

### 2. Shared dice: upheld, and stronger

- An order is lost when the random number is below the machine's share. All 16 machines see the same numbers in the same order.
- So every order lost on a machine with a small share is also lost on the machine with the largest share, 0.484 (machine 12). Its losses contain all the others.
- The row therefore holds **one** test, at 48 % loss, and not 16.
- By hand, the chance of ten losses in a row on that machine: 0.484^10 = 0.00071. About 225 orders follow the fault. A run can begin at about 225 x 0.516 = 116 places. 116 x 0.00071 = 0.08, so about 8 %. The first review said roughly 10 %.
- The board's own limit for a silent robot computer is 100 ms (`limits.json`, `host_quiet_ms`), so it does not act earlier.
- **Confidence: high.**

### 3. Winding heated twice: upheld, one part refuted

- The arithmetic for the hot machine 2 is right: 53.7 mΩ in the model, 40.2 mΩ for real copper at 197 °C.
- **Refuted:** "the resistance error makes the fault harsher than stated". That holds only for machines above 25 °C.
- Machines 0, 8 and 13 are in the cold state, −10 °C. Machine 0 by hand, fault at 148.9 °C:
  - stored as "25 °C" value: 24 x (1 − 0.00393 x 35) = 20.7 mΩ
  - model after the fault: 20.7 x (1 + 0.00393 x 123.9) = 30.8 mΩ
  - right value: 24 x 1.487 = 35.7 mΩ
  - the model is 14 % too **low**, so the fault is too mild there.
- The hand stayed within 0.09 mm of its path on all 16 machines. So I also expect the row to stay.
- **Confidence: high** for the sums, medium for the row.

### 4. Owed current in amperes: upheld

- `settle()` stores amperes, and the next `solve()` applies them for its own step length. The sums in the first review are right: 150 µC, 0.06 V, 5.7 mJ.
- The charge error is owed current x (next step − this step). It has both signs. A 50 µs step followed by a 10 µs step gives back too little.
- **Addition:** the supply account does show this error, because it checks charge. It is not hidden.
- **Confidence: high.**

### 5. Two broken fault doors: upheld, dormant

- `core.cpp:25` overwrites `bus.open` at every step, so `supply_cut` lasts for no time at all.
- After `gate_off`, `core.cpp:27` reports mode −1, and `HostDrive.report` then answers nothing.
- A search of `joint/` and `tests/test_joint*.py` found no use of either name.
- **Confidence: high.**

### 6. The energy account: upheld in part

- **Upheld:** the battery loss is booked as (E − V) x I. The supply account then reduces to V x h x (sum of currents). A wrong battery resistance cannot show.
- **Upheld:** I counted the 222 stored accounts by eye. 44 supply accounts miss 0.01 %, and 16 miss 0.1 %.
- **Wrong:** "the worst is 0.6 %" and "the misses are in the supply account". One "gear slips" row (machine 4) misses 0.498 J of 45.0 J, 1.1 %, in the hand-over from gear to link. That is expected: the slipping gear is a loss without an account, and `tests/test_joint_all.py` leaves the case out and says so.
- **Unfair:** "the stated limit is not the tested limit". `tests/test_joint_core.py` does test 0.01 % on three runs, and 0.1 % on one run with the clamp working. Only the stored fault rows get the loose limit. SPEC should say which limit holds where.
- **A cause for the open 86 mJ.** From `part.c`, expected current = predicted drive current − owed current from before. So each step adds V x h x (new owed − old owed). For equal steps the sum over a run is

  *last V x h x last owed − h x sum of (owed x change of V)*.

  The account closes only while the voltage is steady. In the 86 mJ row a neighbour pulls 9.5 kW and the switch trips after 0.25 ms, so the voltage collapses. 86 mJ / 50 µs = 1720 A·V, for example 100 A owed over a fall of 17 V. That is a possible size, not a proof: the owed current is not stored.
- If this is right, the charge is still correct and only its *price* is wrong. It is then a bookkeeping gap, not a wrong motion.
- **Confidence:** high for the formula, medium that it explains this row.

### 7. Peaks since power-up: upheld, low

- `i_peak` and `top` never restart at the fault. The code is clear.
- One more effect: the loose limit in `test_joint_all.py` uses these peaks, so an early peak makes that check looser.

### 8. Unused `felt()`: upheld, cosmetic

`supply.py` reads only the capacitor voltage and the "connected" flag of each drive. The resistance is ignored.

## New bugs

### N1. The scorer cannot name a reset that the board did not log

- **Where:** `cases/scoring.py`, `acts`, and `outside/boards.py`.
- When the processor dies or the board loses power, the reset lead falls, but no line "reset" enters the log.
- If bug 1 alone is fixed, the error code is 0 and no order is found. The scorer then books "drive watchdog, outputs off". That is wrong again.
- **Fix both together:** let the trace record the reset lead and the stop wire, and let the scorer read them.
- **Confidence: high** (code reading).

### N2. Level 1 and level 0 let the processor die at different voltages

- Level 1 stops the program when its capacitor is under 5 V (`studies/capstone/joint.hpp`, `dead_mcu`). Level 0 takes it as dead under 8 V on the branch (`image/joint.rs:79`, marked as assumed there). SPEC names only the 8 V.
- By hand: the 1.2 mF capacitor gives 0.5 x 0.0012 x (64 − 25) = 23 mJ between the two. At 5 W, an assumed draw, that is about 5 ms more health pulses at level 1.
- It could touch the rows with a cut supply wire. I did not find the real drive's limit, so which level is nearer is **unverified**.
- **Confidence:** high for the difference, low for the effect.

### N3. No overlap loss in the bridge

- `bench/plant.hpp` can charge a loss for the time a transistor needs to switch (`sw_s`). Neither `joint.hpp`, `twin.cpp` nor `core.cpp` sets it, so it is 0.
- Transistor heat is too low at level 1. The energy account cannot show it, because nothing is booked and nothing is drawn.
- No distance depends on it. Do not use this model for the drive's temperature.
- **Confidence: high.**

## Tried to break, and could not

- **Order inside a step.** Faults, sensors, boards, supply, brake, drive, link: the code follows SPEC. A cut step returns to the 50 µs grid.
- **Signs and gear ratio.** The brake acts on the motor side, and orders are turned once.
- **The drive's own account.** I checked each term. The spring's preload at the start is subtracted.
- **Fall by hand.** 4.69 x 0.028 + 0.5 x 51 x 0.028² = 0.151 rad, then 6.1² / (2 x 145) = 0.129 rad. Together 0.280 rad x 400 mm = 112 mm, before the correction for the early bite of the brake. This agrees with the first review.
- **"Drive dead at start".** It also uses the crash fault, but the row is sound. The program was not yet making torque, so it sent no pulses.

## Bugs worth fixing, in order

1. **Bug 1 with N1.** Stop the program at reset, refuse orders, silence the health pin, record both leads in the trace. Then rebuild the crash row and "Which part acted".
2. **Bug 2.** Seed the lost orders from the machine. Until then, call the row one test at 48 % loss.
3. **Bug 6, the words.** State both limits and where each holds. Say that the account checks charge, not heat. Book the battery loss as R x I², with the cable's energy separate.
4. **Bug 3.** Keep the 25 °C resistance and give the motor model the temperature.
5. **Bug 5.** Make both doors raise an error. It is a small change and protects the rule "not tested is never passed".
6. **Bug 4.** Carry ampere-seconds.
7. **N2.** Use one voltage, from the drive's own documents.
8. **Bugs 7 and 8, N3.** Rename, remove, or write down as a limit.

## Experiment cards

**A. Does a reset drive fall silent?**
- Why it matters: it decides the crash row and who gets the credit.
- Method: fix bug 1 and N1. Replay "drive crashes in motion", "stop wire stuck at run" and "watcher dead" on the same 16 machines.
- Expected by hand: no health edge later than 50 µs after the reset, and no new error code. Crash distances within about 1 mm of the frozen-program row. The other two cases keep their distances and lose their false entries.
- Would change our minds: any distance outside the crash row moves by more than 0.1 mm.
- Load: light to heavy, 48 short level 1 runs. Priority: high.

**B. Where do the 86 mJ go?**
- Why it matters: an unexplained gap could hide a real mistake.
- Method: replay that one row and store owed current and voltage at each step. Add up the formula in section 6.
- Expected by hand: the formula gives −86 mJ within 1 mJ.
- Would change our minds: more than 5 mJ stays open.
- Load: light, one run. Priority: medium.

**C. Do independent dice change "orders lost"?**
- Why it matters: the row now rests on one sequence.
- Method: seed from the machine and play the 16 machines again.
- Expected by hand: about 8 % chance of a stop on machine 12, much less on the others, so most likely still 16 without effect.
- Would change our minds: two or more machines stop.
- Load: light, 16 short runs. Priority: medium.

## Limits of this review

- I did not check the maker's control source, level 0, or the board's rules beyond what the bugs needed.
- Counts from stored rows were made with text search and by eye, not with a script.
- "Expected after a fix" is a prediction. Nobody has made the fix or run it.
