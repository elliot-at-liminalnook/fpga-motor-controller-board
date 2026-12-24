# Attack on the review of `play.py`

Written 2026-12-23. This checks [play.md](play.md) against the code and the stored result files. Nothing was run. All joint numbers are **our simulation**; nothing was measured. Paths are under `independent/commercial/joint/`.

## Verdict

**None of the ten reported bugs could be refuted.** Two need correcting: the example for bug 4 misleads, and one item on the "what is right" list was checked in the wrong function.

**The first reader missed two scoring errors that flatter published rows:**

1. **Ordered stops get 50 ms of free travel.** At top speed the table says a slipped joint sensor costs 0 mm. By the stored numbers it is 34 to 62 mm.
2. **A joint that starts in the wrong place gets that whole error for free.** Eight of 16 runs with a sensor that slipped while off count as "within 25 mm". They moved 35 to 82 mm.

## Words

- **Healthy stop:** the same machine, stopped as planned. **Beyond:** how much further than that the hand went. **Moved:** the whole way since the fault.
- **Ordered row:** the test breaks a part, then orders a planned stop 50 ms later.
- **Deaf stage:** an output stage that keeps driving the motor when the program says "off".

## The ten reported bugs

| # | Claim | Result | Confidence |
|---|---|---|---|
| 1 | Deaf stage planted with strength 0 | **Upheld**, and worse than written | high |
| 2 | Page sends padding advice to the wrong column | **Upheld** | high |
| 3 | "Winding hot" heats twice | **Upheld**, no visible effect | high |
| 4 | A 2 mm limit makes the score jump | **Upheld**, example misleads | high |
| 5 | All machines lose the same orders | **Upheld** | high |
| 6 | Stuck clamp gives itself away | **Unclear**: depends on what the fault means | medium |
| 7 | Neighbours quiet at the top-speed strike | **Upheld**, effect unknown | high on timing |
| 8 | "Hot" leaves the brake as it was | **Upheld**, already admitted in `outside/PARTS.md` | high |
| 9 | Any `KeyError` counts as "not tested" | **Upheld**, dormant | high |
| 10 | Slipping gear overloads the motor side | **Upheld**, negligible | high |

### 1. Deaf stage: upheld

- **Code:** `cases/faults.py:46` gives no value, so it is 0. `cases/level1.py:50` passes it on, and `cases/more.cpp:13` turns 0 into "not deaf".
- **Stored times agree:** 0.11 to 0.35 ms without the deaf stage, 0.13 to 0.39 ms with it. In machine 0 the reset came only at 3.4 ms.
- **A flaw in the evidence:** the two rows do not have the same strength. Machine 0 drew -0.92 for the single fault and -0.66 for the pair (see new bug 4). The conclusion stands, because a deaf stage could not let go before the reset at any strength.
- **What play.md missed:** in the third row, a planned stop with only a deaf stage, the motor should **never** switch off.
  1. The stop wire opens, the program obeys, and the health pulses end.
  2. The drive answers "stopped", so `walk.py:96-98` orders no reset.
  3. "Ignores the stop wire" (`walk.py:119`) needs live pulses, and there are none.
  4. The closed brake still makes the row say "stopped" (`scoring.py:35`).
- So planting the fault correctly is not enough. The row must also show "motor still on". [faults.md](faults.md) found this separately. Confidence: medium, read and not run.

### 2. Wrong column: upheld

- **Counted again** in `fastest-confirmation.json`: 359 stopped runs, 346 moved 100 mm or more, 25 went 100 mm or more beyond.
- **Worst case:** 413 mm moved against 324 mm beyond, machine 3, "frozen, brake minus switch stuck on".
- **The part left out:** moved minus beyond in the 16 "program frozen" rows is 80 to 98 mm.

### 3. Hot winding: upheld

- 0.024 ohm x 1.334 x 1.676 = 0.0537 ohm, where 0.0402 ohm is right. The stored value for machine 2, state "hot", is 197 C.
- All 16 runs show no effect even with the harsher fault, so the row should not change.

### 4. The 2 mm limit: upheld, with a better example

- play.md sets 0 mm (machine 12) beside 181 mm (machine 9). **Most of that gap is not caused by the limit.** Machine 12 went only 17 mm beyond in any case.
- **By hand for machine 9:** 6.30 rad/s x 0.4 m x 15.2 ms = 38 mm of planned travel. Below the limit it would score about 143 mm, not 0.
- **Check:** machine 14 was 1.51 mm off, so it was counted from the reaction. It went from 164 to 127 mm, which is 37 mm less.
- **The jump can still be hundreds of millimetres when the reaction is late.** "Battery lost", machine 11: noticed after 331 ms, 312 mm beyond, wrong motion 0.02 mm. At 2 mm off its path it would have scored 312 mm.
- **Runs that might change:** play.md names six between 2 and 4 mm. In three the joint stood still or nearly so, so there was little planned travel to remove. The two at -3.45 rad/s are the same machine with nearly the same fault.

### 5. Lost orders: upheld

- `play.py:94` has a fixed seed, and numbers are drawn only while the fault is on. The largest stored share is 0.484.
- **By hand:** 225 x 0.48^10 x 0.52 = 0.08 gaps of ten or more orders in a run. "No effect" is the likely result with any seed. The fault is in the claim of 16 independent cases.

### 6. Stuck clamp: unclear

- **The code is as described:** the board's pin reads "on" whenever the resistor conducts (`outside/supply.py:61`).
- **The fault list says** "it is on all the time". That fits both a stuck gate signal and a shorted transistor.
- **The slower rule would work:** even at 28.8 V, 28.8 / 1.02 = 28 A, over its 20 A limit. So a shorted transistor is found after about 20 ms.
- Split it into two faults. Until then, 0.3 ms is the best case only.

### 7 to 10

- **7.** At 0.70 s "neighbours brake" has just ended (0.60 to 0.70 s) and "neighbours work" is in its 50 W part (0.68 to 0.80 s). Four of 16 machines are in these states. All correct.
- **8.** 4.0 x 15 = 60 N.m against 2.8 x 15 = 42 N.m; less 17.3 N.m of load, 42.7 against 24.7. Correct. The opposite error exists too: a machine drawn above 60 C keeps its 10 % loss in the "cold" state. That one is on the careful side.
- **9.** Only the faulted run is wrapped (`play.py:216-217`). The same error in the undisturbed run would stop the program loudly.
- **10.** 10 rad/s x 50 us x 1614 N.m/rad = 0.8 N.m. Correct.

## One "right" item that was not checked

play.md says the wrong voltage is right and trimmed only at the highest duty. It read `spoil()` in `cases/level1.py`. **The published tables do not use that function for wrong voltages.** The drive's own door answers first (`image/level1.py:54`), and the voltage comes from `image/shim/doors.h:10-11`.

- That code does not centre the three phases. `spoil()` does.
- **By hand at full strength:** v = 0.95 / 1.732 = 0.548. The duties should run from 0.5 - 0.548 = -0.05 to 1.05. Both ends are cut off.
- The lower end is cut above a strength of 0.5 / 0.548 = 0.91. The upper end is cut above 0.80, because the highest duty is 0.94 (from [level1.md](level1.md)): 0.44 / 0.548 = 0.80. Machine 0, at 0.92, loses both.
- **Effect:** "strong wrong voltage" is a little weaker and less even than its label in the published tables too. level1.md found this code, but says the confirmation tables use the better routine. By the class order they do not: `Faults.inject` (`cases/level1.py:42`) asks the image drive first, and that one accepts the fault. Confidence: high on the code, low that a result moves.

## New bugs

### New 1. Ordered rows compare with a stop that starts 50 ms later

- **Where:** `play.py:213` uses `self.stop(s.t + ask)`. Line 226 skips the correction when a stop was ordered.
- **What goes wrong:** some broken parts stop the joint at once. The healthy run then travels on for 50 ms before it even begins to stop. All of that is free credit.
- **Ten rows are affected**, because the reaction comes before the order: health wire broken, stop wire broken, watcher dead, watcher frozen, board without power, brake plus switch stuck on, and joint angle sensor frozen, dead, slipped or noisy.
- **By hand, "joint angle sensor slipped" at top speed.** The healthy stop from the strike itself is moved minus beyond in the "program frozen" row of the same machine.

| Machine | Moved | Healthy stop from the strike | Really beyond | Published |
|---|---:|---:|---:|---:|
| 0 | 133.9 mm | 87.7 mm | 46 mm | 0 mm |
| 3 | 151.8 mm | 89.3 mm | 62 mm | 0 mm |
| 15 | 114.2 mm | 80.2 mm | 34 mm | 0 mm |

- We did this for all 16 machines: 34 to 62 mm, every one over 25 mm. It assumes the hand only moved downwards, which fits a stop from a fast lowering.
- **What would move:** in the top-speed table, ordered stops "within 25 mm" fall from 48 of 64 to **32 of 64**. At random moments the distances rise but few should pass 25 mm: machine 11 goes from 0 to 61.2 - 38.3 = 23 mm.
- **Fix:** compare with a healthy stop at the first reaction or at the order, whichever comes first.
- **Confidence: high.** [boards.md](boards.md) noticed the free 50 ms; the sums from stored rows are new.

### New 2. A joint that starts in the wrong place gets the error for free

- **Where:** `play.py:215` starts the faulted run beside the job's start. The healthy run starts at the job's start. `scoring.py:37` then allows every angle between the two.
- **By hand, machine 1:** the sensor is off by 0.2128 rad, which is 85 mm at the hand. The arm moved 82.1 mm across that gap. Published: 0.02 mm beyond.
- **Machine 11:** off by 0.1052 rad = 42 mm, moved 57.2 mm. The difference is 15 mm; published 13.4 mm. The free gap explains the row.
- **Affected:** machines 0, 1, 3, 5, 11, 12, 13 and 15 in "slipped otherwise while off". They moved 35 to 82 mm and are published as 0 to 13 mm.
- **What would move:** the row goes from 35 / 90 mm (middle / worst) to about 68 / 90 mm. "Within 25 mm" falls from 699 to about **691 of 771**.
- **Fix:** let the healthy comparison run start where the arm really stands, with a good sensor.
- **Confidence: high** on the code and the rows. The new middle ignores a few millimetres of healthy sag.

### New 3. A crashed drive keeps its program

- **Where:** `cases/level1.py:47` only switches the transistors off. The program runs on, and in the image drive the health pulses come from that program (`image/level1.py:47-48`).
- **Stored sign of it:** a crash is noticed after 0.7 ms in the middle and 8.9 ms at worst. A frozen program is noticed after 0.2 ms.
- **What it should do:** a chip in reset sends no pulses, so about 0.2 ms.
- **What would move:** the row gets better, not worse. **Confidence: high.** Also in [core.md](core.md), [drives.md](drives.md) and [level1.md](level1.md).

### New 4. The same fault has another strength in every row

- **Where:** `play.py:194` seeds the draw with the case's name.
- **What it does:** "strong wrong voltage" alone and in a pair get different strengths on the same machine. So the difference between two rows is not the effect of the second fault alone.
- **Fix:** seed with the kind of fault, not the name of the row.
- **What would move:** no row by itself. Comparisons between rows become fair. The layer comparison is not affected, because it repeats the same row. **Confidence: high.**

### New 5. The recorder shows a wrong pulse age (dormant)

- **Where:** `play.py:55`. The last pulse is remembered only while no fault is on. With another fault already present, a health wire that breaks later falls back to a very old pulse.
- The board keeps the newest pulse it saw (`outside/boards.py:67`), so its decisions are right. Only the recorder's pulse age is wrong. **Confidence: high**, harmless today.

## Ranked: what is worth fixing

1. **Plant the deaf stage with value 1**, and give "held by the brake, motor still on" its own result. It hides a possible gap in the stop board's rules.
2. **Publish the total distance** and correct the padding advice. People may rely on that sentence.
3. **Ordered rows: compare with a stop at the first reaction** (new 1).
4. **Slipped while off: start the healthy run at the true place** (new 2).
5. **Replace the 2 mm limit** by a rule without a jump.
6. **Seeds:** lost orders by machine; fault strength by kind (new 4).
7. **Split the stuck clamp** into "gate driven on" and "transistor shorted".
8. **Crashed drive: end its pulses** (new 3).
9. **Brake torque should follow the state's temperature.**
10. **Give neighbours a phase of their own** in each run.
11. **Small or dormant:** hot winding, missing keys, wrong-voltage shape, recorder pulse age, slip torque.

Item 2 needs no new runs. Items 3 to 5 change only the scoring, but they need extra healthy stops that are not stored today.

## Experiment card

- **Question:** does our board ever switch off a deaf stage after a planned stop?
- **Why it matters:** if not, the motor stays powered against a closed brake and nobody is told.
- **Method:** plant the fault with value 1, order a planned stop 50 ms later, and watch for 0.45 s. One machine holding still, one at top speed.
- **Expected by reading:** the brake grips, no reset, no supply cut, transistors on to the end, and the row says "stopped".
- **What would change our minds:** a reset or a cut in the board's log.
- **Load:** light, two short runs. **Priority:** first.

## Limits

- Read, not run. Every "would move" is a hand estimate from stored rows.
- We did not check the motor equations, the maker's code or level 0.
- The free 50 ms was worked out for one top-speed row. For the other nine rows we know the direction, not the size.
