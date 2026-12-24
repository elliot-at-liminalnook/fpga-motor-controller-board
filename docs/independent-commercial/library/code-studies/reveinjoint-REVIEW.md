# Second review of `reveinjoint`: checking the first reader

Desk review, 2026-12-23. **Nothing was run.** I tried to refute each bug in [reveinjoint.md](reveinjoint.md) by reading the code, doing the sums again and searching the stored result rows. All numbers are **our simulation**. Paths are under `independent/commercial/` unless given in full.

"First scoring" means the rows in `studies/reveinjoint/results/earlier-joint/`. The second scoring's fault table was not stored when I looked.

## Verdict

**Most of the first review stands, but its ranking should change.**

1. **Bug 2 is the most important one, not a small one.** The monitor's alarm leaks onto the bus. There it makes the stop board reset the drive about 3.5 ms after the health timer. By the written design the drive would push on for about 45 ms.
2. That leak sits under **the only result the page calls clearer than luck**: "what the monitor adds, without a cutoff", 60 better and 12 worse. Which way the leak moves it is unknown until the runs are repeated.
3. **Bug 5 is settled and harmless.** Only `why.py` itself had changed.
4. **Bug 1 is right but undercounted:** 48 wrong labels, not 35.
5. **Bug 4 is right about today's code, but its examples came from older code.** The second scoring will probably show more of it.
6. **The first reader's hand sum for a wrong resistance uses the wrong mechanism.** The loop's own angle can be pushed to its built-in limit of 11.5 electrical degrees, not about 5.

Words: **loop** = Revision E's current control alone. **Wired** = with the monitor, no cutoff. **Best** = monitor with a cutoff that opens the transistors. **Health wire** = a line the drive toggles while it works. **Code 400** = our label for a monitor alarm.

## Each reported bug

| # | Claim | Verdict | Effect on results |
|---|---|---|---|
| 1 | Let-go booked to the drive in "wired" | **Upheld, undercounted** | "Who acts first" only |
| 2 | Alarm also goes out on the bus | **Upheld, size badly underestimated** | The "wired" row, so two of the four comparisons |
| 3 | Second current sensors have no delay | **Upheld as an omission, size unclear** | Would add false alarms |
| 4 | False alarm in a planned stop counts as notice | **Upheld in today's code, evidence misattributed** | "Runs that somebody ended", late times |
| 5 | `why.json` has another program state | **Mismatch upheld, effect refuted** | None |
| 6 | Old current and torque reported after a trip | **Upheld, harmless** | None found |
| 7 | Tie rule stops at 25 mm | **Upheld as a weakness** | Single wins and losses |
| 8 | Tables hide bad outcomes | **Half upheld** | Reading of one column |
| small | Same planned-stop moments for each stream | **Upheld** | None found |

### 1. Labels: upheld, but 48 and not 35

- The code does what the first reader says (`drive.py:40`, `joint/cases/scoring.py:53` and `:60`).
- I repeated the count: 43 "wired" rows have code 400 first and a health timer act. Eight of them are "frozen, brake does not grip", which the table leaves out. 43 - 8 = **35**. Agreed.
- **Missed:** 13 more rows are wrong without a health timer act. Nine are frozen programs during a planned stop. There the loop's rows name the watcher or the branch board. Four are "health wire stuck healthy", where the loop's rows name the watcher.
- So drive-first for "wired" should be about 207 - 48 = **159**, and boards first about 313 + 48 = **361**.
- **The match with the loop's 172 is a coincidence.** It is not evidence for the bug.
- Confidence: high (text count over stored rows, checked by case name).

### 2. The alarm on the bus: upheld, and it changes what the drive does

The first reader expected "few runs, because the health wire usually speaks first". That misses what the board does next.

- A quiet health wire only **closes the brake** (`joint/outside/boards.py:86`).
- 3 ms later the board looks at the drive's last answer (`studies/stopspec/walk.py:96-98`). If it says "running", the board writes a note and does **not** reset. If it reports a fault, the board resets the drive.
- In "wired" the answer has mode 10 (running) **and** fault 400 (`drive.py:47`). `boards.py:132` reads any fault as "fault". So the leaked code causes the reset.
- Without the leak the answer is "running". The push then ends when the stop wire opens, 45 ms after the brake closed, unless a motion rule acts first.

**The stored rows show it.** With a broken health wire the board hears the same silence, but the drive honestly answers "running":

| First scoring | Health timer | Transistors off |
|---|---:|---:|
| Health wire broken, 47001, loop and wired | 0.18 ms | **45.7 ms** |
| Current sensors read too little, 47001, wired | 0.18 ms | **3.7 ms** |
| Health wire broken, 47003, loop | 0.28 ms | **46.3 ms** |
| Health wire broken, 47003, **wired** | 0.28 ms | **25.8 ms** |

The last two rows are the proof. The machine and fault are the same. The monitor gave a false alarm at 24.1 ms. The health wire was already broken, so it could not carry that alarm. The drive was still reset 1.7 ms later.

- **How many runs:** 98 "wired" runs inside the totals have the health timer first, a monitor alarm, and no fault known to the loop. Without the cases where the wire or supply explains the stop, **about 86 of 640** remain.
- **Which way:** unknown. A drive that pushes wrongly for 40 ms more can do harm. By hand it can ask for 60 A x 0.083 N.m/A x 15 = 75 N.m, against 4 N.m x 0.9 x 15 = 54 N.m from the weakest warm brake (`joint/outside/data.py`). But a drive that still roughly holds the arm helps: in the "read too little" rows "wired" (push ends at about 3.7 ms) had less wrong motion than "best" (about 0.2 ms) on 7 of 8 machines, for example 9.8 against 12.0 mm. The eighth was 0 for both.
- So the first reader's "a little too good" is not established either.
- In "best" the leak cannot happen. Once its gates are open, our model stops answering altogether (`joint/core.cpp`, mode -1; `drive.py:46`).
- Confidence: high on the code and the timing, low on the direction.

### 3. No sensor delay: upheld, size unclear

- `monitor.hpp:19` and `:23` leave out the lead, filter and amplifier times that `reve/lab/sidecar.py` draws. Both sensor sets here read the same instant.
- The example is plausible. While all three leads are at the same rail, the motor's own voltage changes the current by about 3.9 V / 9.9 uH = 0.39 A/us. Over 8 us that is 3 A, and more with resistance. The example used 5 A.
- The 0.3 us difference is still an assumption. The three times drawn for the second set add up to 2.00 to 2.73 us, so a difference of that size is possible.
- Confidence: high that it is missing, low on the size.

### 4. False alarm as notice: right about the code, wrong about the evidence

- In today's code the reference stop has no monitor (`run.py:62-68`). So a false alarm in the run is never "usual" and counts as noticing. Upheld.
- **But the four example rows were made by code without that change.** The frozen copy of the first scoring (`0a40b845bd07`) has no separate reference drive. There the reference stop had the same false alarm, and it was filtered out when both came within 5 ms.
- The four "health wire stuck healthy" rows slipped through because their time differed by more than 5 ms.
- **They do not explain 520 against 475.** In all eight loop rows of that fault somebody acted too.
- 32 other "wired" rows of the first scoring hold a false alarm and still say "nobody noticed". They are on the same four machines: 47001, 47003, 47005, 47007. With today's code rows like these would say "drive error check".
- **Expect this bug to be larger in the second scoring.** Check it before the new table is published.
- Confidence: high.

### 5. Two program states: refuted as a worry

- I compared every live file with the frozen copy `e617a1da732e`. Only `why.py` and `table.py` differ, and `table.py` is not in the hash.
- The change in `why.py` adds the planned stops to its list. It does not touch the drive, monitor or joint. **`why.json` belongs to the same model as the lists.**
- The advice to run it from the frozen copy is still good.

### 6. Old current after a trip: upheld, harmless

- The sum is right: 1.29 N.m x 60 rad/s = 77 W, less 9 W, over 37.8 V = 1.8 A.
- The board resets a drive that reports a fault about 3.5 ms later, and then it stops answering. The board's rule needs 20 A for 20 ms.
- I also checked the watcher's rule "the drive says it is resisting" (`studies/watcher/watcher.c:57`). It uses the same old torque. A reported fault already gives a stronger stop, so nothing changes.

### 7. Tie rule: upheld as a weakness

`table.py:33` skips the 5 mm rule when exactly one run is bad. `CONDITIONS.md` says "Two distances closer than 5 mm are a tie" without that exception. One of them should change.

### 8. Hidden outcomes: half upheld

- **Upheld:** "Wrong motion, middle / worst" covers only runs with the outcome "stopped".
- **Refuted in part:** lost runs are visible. The totals table prints "Runs" for each drive, and a spoiled machine lowers that number. What is missing is the reason.

## What the first reader missed

### A. A wrong resistance pushes the loop's angle to its limit

The experiment card says 0.32 V against 3.9 V "turns the angle by about 5 electrical degrees". Current and motor voltage lie on the same axis, so this error mostly changes the estimated **speed**. The speed error then builds up into an angle.

By hand, from the stored profile (`plan_m83.h`) and `reve/controller/advance.h`, commit `00001f2e`:

- Volts per step of speed: 0.083 / 30 / 50 us = 55 V per rad per 50 us step.
- 40 A x 8 mohm = 0.32 V gives 0.32 / 55 = 0.0058 rad extra each step.
- The estimate keeps 0.997 of its angle offset each step. Its limit is **0.2 rad, 11.5 electrical degrees**.
- It reaches the limit after about 0.2 / 0.0058 = 35 steps, or 1.7 ms. About 4 A of current is enough to hold it there.

Now the angle rule adds up. Limit: 25.3 degrees.

| Share, worst case, electrical degrees | |
|---|---:|
| Wobble of the second track | 13.3 |
| Resistance, at the loop's limit | 11.5 |
| The drive's own zero error, one standard deviation | 2.9 |
| Mounting of the second track | 2.0 |
| Half a step | 1.8 |
| **Sum** | **31.5** |

- Without the resistance error: 20.0 degrees, no alarm. That fits `why.json`: with the right resistance **all 12 of 12** alarms went away.
- Without the wobble: 18.2 degrees, also no alarm. So the card's prediction may still come true, for another reason.
- **Consequence for Revision E:** a warm winding also turns the angle that the loop itself uses, by up to 11.5 degrees. The monitor's alarm is then partly a true report of a real error.
- Confidence: medium. The gains are read from the file by hand, and nothing was run.

### B. The program hash does not cover the program

- `run.py:22` says "Hash of every program file behind a number". It covers `joint/` and this folder only.
- Left out: `studies/capstone/joint.hpp`, `bench/plant.hpp`, `openstack/twin/`, `studies/weakout/reve_now.c`, `studies/watcher/watcher.c`, `studies/stopspec/walk.py` and its limits.
- **Hand example:** change a limit in `walk.py`, then `freeze`. The hash is the same, so the old copy stays in use (`run.py:36`) and nobody is told.
- I compared all of these files with the frozen copy (for the twin, `twin.cpp` and `__init__.py`). They are the same, so **today's lists are not affected**.
- Confidence: high.

### C. Small

- **"Drive first" includes "the fault itself".** `table.py:69` counts "battery lost, during a planned stop" as the drive acting: 3 runs in "wired" and "best", 2 in the loop.
- **Revision E falls silent on the bus after its stop wire opens; moteus goes on answering.** `joint/drives.py:66` treats the stop wire like a reset, while the moteus image reads it in its program. The board then adds a reset to a drive that is already off. I found no effect on distances. `CONDITIONS.md` should name it.

## Checked again and right

- Healthy work: 6 false alarms in 196 runs, on 5 of 14 machines. Planned stops: 6 of 56, on 6 machines. Together 9 different machines.
- With 0.36 A noise: 98 of 98 runs with the monitor stopped; moteus and loop 2 of 98 each, the same two runs.
- Reading order, amperes per step, rule limits (0.586 A, 0.293 A, 25.3 degrees), dead time (0.60 %), noise sums (0.18, 0.31 and 0.035 A) and the believed resistance (23 % too low at 110 C).

**Not checked:** the energy account, switching loss, the rest of the profile bytes, and the moteus library.

## Worth fixing, in this order

1. **Bug 2.** Keep code 400 out of the bus answer in "wired", or write down a wire that carries it. **Repeat the "wired" runs before anyone quotes 60 better and 12 worse.**
2. **Bug 4.** Take "usual acts" from a planned stop with the drive under test. Do it before the second scoring's table is published.
3. **Bug 1.** Use 400 as a cause only when the monitor opened the transistors. Fixing bug 2 alone does not fix this.
4. **Page text.** "18 to 26 % too low, because warm" no longer fits. Stored now: -31 % to +20 %, one of them a cold winding.
5. **B.** Hash every file that is compiled or imported.
6. **Bug 3.** Add delays to both sensor sets, or state that there are none.
7. **Bugs 7 and 8, C.** Wording and column titles.
8. **Bugs 5 and 6.** Tidy up when convenient.

## Experiment cards

**Card 1: what is the monitor worth when its alarm stays off the bus?**

- **Why it matters:** it decides the study's only clear result.
- **Method:** in "wired", report only faults that the loop knows. Repeat the "wired" rows where the monitor spoke.
- **Expected by hand:** transistors off about 45 ms after the health timer instead of 3.5 ms, unless a motion rule acts first.
- **Would change our minds:** the balance against the loop falls below 7 of 8 machines better. Then the gain came from the leak.
- **Load:** heavy. **Priority:** high.

**Card 2: does a wrong resistance hold the loop's angle at 11.5 degrees?**

- **Why it matters:** if so, Revision E's loop needs a temperature correction even without a monitor.
- **Method:** one healthy fast move at 110 C. Record the drive's angle minus the true one, with the resistance wrong and right.
- **Expected by hand:** close to 0.2 rad within about 2 ms at 40 A, and near the drive's own zero error when right.
- **Would change our minds:** a steady error under 6 degrees. Then the first reader's simpler sum is the better guide.
- **Load:** light. **Priority:** high.
