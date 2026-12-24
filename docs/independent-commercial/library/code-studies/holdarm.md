# Code review: studies/holdarm

Written 2026-12-23 by a desk reviewer. Reading, `grep` in stored result rows, and hand sums only. No code was run. Every project number here is simulation, not measurement.

Read completely: `hold.py`, `study.py`, `parts.py`, `compare.py`, `report.py`, `show.py`, `try1.py`, `parts_loop.sh`, `tests/test_holdarm.py`. Read for context: `joint/core.py`, `load.py`, `host.py`, `outside/boards.py`, `outside/brake.py`, `outside/data.py`, `cases/play.py`, parts of `cases/work.py`, `faults.py`, `scoring.py`. Paths are relative to `independent/commercial/`; line numbers are those of 2026-12-23, 17:05.

## Verdict

**The main advice survives: a second gear with its own brake, both brakes closed at the order.** We found no wrong unit, wrong gear side or missing energy in the way the second brake acts on the arm.

**The scoring is the weak part.** A dropped arm that was already hanging is stored as "held" in several cells. Corrected, the old board looks worse (138 bad runs of 180, not 132). The second gear's 9 of 180 does not change.

**One result is missing from the page.** The combination "both brakes, then the handover" called a healthy stop a failure on 1 of 20 machines. The page reports only the 20 of 20 of the other version.

| # | Suspected bug | Moves a published number? | Confidence |
|---|---|---|---|
| 1 | A dropped hanging arm counts as "held" | Yes, 12 table cells and 2 headline numbers | high |
| 2 | False alarm of the recommended test version is not reported | Yes, one line is missing | high |
| 3 | Small model: arms still in the air count as "held" | Yes, 2 cells | high for the rule, medium that it explains all 37 arms |
| 4 | A dead brake can pass as "the arm stays" at small loads | Not today: no job stands there | medium |
| 5 | "Peak on the holder" is not the peak | Yes, the label of one column | high |
| 6 | A fall back to the starting height scores 0 mm | None found | high for the rule, low for any effect |
| 7 | Small model: slip friction has the wrong sign while the arm rises | A few arms at most | high for the sign, low for the size |
| 8 | The stored yardstick runs do not notice changes in `hold.py` | None found | high for the gap, low for any effect |

**Words.** *Holder:* what keeps the arm up when the drive is off. *Handover:* the drive's torque is lowered slowly to see whether the brake carries the arm. *Beyond:* how much further the hand went than in a healthy stop.

## Suspected bugs

### 1. A dropped arm that was hanging is called "held"

- **Where:** `study.py:79-81` (`at_rest`) and `study.py:89` (`measure`).
- **What it does:** "held" means at most 100 mm beyond a healthy stop, and no new lowest or highest point in the last 0.1 s. It never asks whether anything holds the arm.
- **Hand example:** the job "hold hanging" stands at -1.4 rad (`work.py`).
  - The bottom is at -1.571 rad. That is 0.171 rad x 400 mm = 68 mm away.
  - Without friction the arm swings to 2 x 68 = 137 mm. Gear friction shortens that.
  - So whether a dropped arm "fell" depends on its gear friction, and on when the watching ends.
- **Proof in the stored rows** (`results/hold-confirmation.jsonl`, dead brake, drive off in all four):

| Machine | Old board | Handover only |
|---|---|---|
| 1009 | 48.6 mm, **held** | 48.6 mm, **falls** |
| 1014 | 84.1 mm, **held** | 84.0 mm, **falls** |

The same physical end has two labels. The old board let go 0.2 s earlier, so its arm had finished its swing when the watching ended.

- **What it should do:** "held" needs a holding path: a closed brake that is not slipping, or a drive that is on and in control. `joint/cases/scoring.py:14` (`_still`) already checks the motor shaft.
- **Published cells that move** (topics/HOLDARM.md):

| Cell | Now | Corrected by reading the rows |
|---|---:|---:|
| Brake does not grip, old board | 18 of 20 | 20 of 20 |
| Frozen, stop board stuck at run, old board | 18 of 20 | 20 of 20 |
| Frozen, brake does not grip, old board | 18 of 20 | 20 of 20 |
| Brake lets go during the stop, old board | 19 of 20, "held 49 mm" | 20 of 20 |
| Brake and second holder do not close, both at once | 18 of 20, "held 39 / 54" | 20 of 20 |
| The same, then handover | 2 of 20 | 3 of 20 |
| Coupling broken, second holder does not close, both second-gear columns | 19 of 20, "held 97" | 20 of 20 |
| Dead brake, handover only: program frozen; weak wrong voltage | 5 of 6 each | 6 of 6 each |
| Dead brake, handover only: frozen at full voltage; drive answers nothing | 6 of 7 each | 7 of 7 each |
| Headline, old board | 132 of 180 | 138 of 180 |
| Headline, software alone | 98 of 180 | 102 of 180 |

- **Not affected:** "gear slips" on these two machines. The load there is 17.28 x cos 1.4 = 2.9 N.m, and the slipping gear still carries at least 4 N.m. Those arms really stay.
- **Confidence:** high. The rows show it. The corrected counts are ours, by hand, and need a new scoring run.

### 2. The version that tests the brake gave a false alarm, and the page does not say so

- **Where:** `hold.py:78` (the rule), `hold.py:93` (its text), `report.py:126` (the summary counts only `NEW`, "handover only").
- **What it does:** when the arm still moves more than 0.006 rad (2.4 mm) in 25 ms, 180 ms after the ramp began, the board says "the arm sinks, the drive keeps it, help needed".
- **Proof:** `results/stops-confirmation.jsonl`, machine 1017, job "hard work", both brakes then handover. Nothing was broken. The alarm came 360.9 ms after the order, which is 180 + 180 ms. The hand was 0.0 mm beyond a healthy stop, so the arm had not sunk. The drive stayed on.
- **What it should do:** say "the arm does not come to rest" instead of "sinks". The page should give this version its own line: ended well on **19 of 20**. The longest times to switch-off in the rows are 322 and 330 ms. The page's worst, 293 ms, belongs to the other version.
- **Direction:** against the page's third advice row. One in 20 allows a true rate between about 0.1 and 25 % (exact limits, 95 %, by hand).
- **Confidence:** high for the row. High that line 78 caused it, because no other rule fits the time and the 0 mm.

### 3. Small model: an arm still in the air counts as "held"

- **Where:** `compare.py`, last line of `fall()`: `still` asks only whether the arm went lower in the last 0.1 s of 0.6 s.
- **What it does:** an arm that was moving up when the coupling broke is still above its start at the end. It scores 0 mm and "still".
- **Hand example, counterweight:** the remaining load is 0.2 x 17.28 = 3.46 N.m. The inertia is 0.18 + 9.39 x 0.15^2 = 0.391 kg.m2. The arm slows by 3.46 / 0.391 = 8.8 rad/s2. Thrown up at 4.7 rad/s, it is back at its start after 2 x 4.7 / 8.8 = 1.07 s. The model stops at 0.6 s.
- **Published numbers that move:** "Held within 100 mm, coupling breaks". Counterweight 28 of 300 and spring 9 of 300 should both be about **0**: nothing holds those arms. The page itself says "never stops" in the same rows. In `compare.json` the counts "stays" and "rests" are equal (28 and 28, 9 and 9), which fits this cause.
- **Spring check:** 3.46 / 0.18 = 19 rad/s2. An arm needs more than 5.8 rad/s upwards to be in the air for 0.6 s. Only "fast up" reaches that (peak 1.875 x 1 rad / 0.3 s = 6.25 rad/s). Fewer arms, as stored.
- **Confidence:** high for the rule, medium that it explains every one of the 37 arms.

### 4. A dead brake can still pass as "the arm stays"

- **Where:** `hold.py:71`, `74-77` and `verdict()` at `hold.py:86-89`.
- **What it does:** the board trusts the test when the load is above a friction limit. It does not ask whether the motor had time to move 0.004 rad before the drive lets go.
- **Hand example, one dead brake, nominal gear, load 4 N.m** (arm 77 degrees below level):
  1. `verdict()` calls a load too small below 1.6 x (0.609 + 0.119 x load) + 1.73, which solves to 3.34 N.m. So 4 N.m counts as a real test.
  2. Gear friction is 0.609 + 0.119 x 4 = 1.08 N.m. The arm starts to sink when the drive's limit is 1.08 below the load: 27 ms into the ramp.
  3. The limit is under 1.73 N.m at 57 ms. The drive lets go 10 ms later, at 67 ms.
  4. The missing torque grows by 40 N.m/s for 40 ms. Travel = 40 x 0.040^3 / (6 x 0.308) = 0.0014 rad, plus about 0.0006 rad as the gear unwinds.
  5. That is 0.002 rad. The limit is 0.004. The board writes "the arm stays", the drive goes off, and the arm falls.
- **How wide the gap is:** about 3.3 to 4.8 N.m on a nominal gear. On a cold gear with much friction (2.4 times nominal) it reaches about 7.8 N.m, an arm 63 degrees below level.
- **Published numbers:** none move. The lowest job angles are -1.4 rad (correctly "too small") and -0.5 rad (heavy load). The sentence "An earlier version reported a good brake" is too hopeful: this version still can.
- **What it should do:** work out from load, friction and ramp time how far a dead brake would have let the motor turn. Accept the test only if that is well above the limit. Or hold the low torque longer.
- **Confidence:** medium. The sum leaves out sticking friction, the drive's own delay and sensor noise.

### 5. "Peak on the holder" is the 95th percentile

- **Where:** `compare.py`, `main()`: `holder_peak_nm=float(np.quantile(x['top'], .95))`. `report.py:86` prints it as "Peak on the holder, N.m".
- **Effect:** 15 of 300 machines are above the number in the table. A builder would size a shaft with it.
- **Hand check:** one second brake can pull up to 4 x 15 x 1.75 = 105 N.m before it slips. The page shows 88.
- **What it should do:** print the maximum, or write "19 of 20 machines stay below".
- **Confidence:** high.

### 6. A fall back to the starting height scores 0 mm

- **Where:** `study.py:87`, and the condition `z['beyond_mm'] > 20.` in `study.py:72`.
- **What it does:** distance counts only outside the range between the start and the healthy stop. The second look, from the moment somebody noticed, happens only if the first look already found more than 20 mm.
- **Hand example:** a fault strikes at -0.5 rad at the start of a lift. It is noticed at +0.3 rad. The arm then drops to -0.45 rad: 0.75 rad x 400 = 300 mm. "Beyond" is 0 mm, so the row can say "held 0 mm".
- **What it should do:** add the largest fall after the highest point, minus the same number for the healthy stop. The review of the joint's own scoring proposes the same ([scoring](../code-joint/scoring.md)).
- **Confidence:** high for the rule. We found no row where it hid a fall, but the rows do not store the height that would show it.

### 7. Small model: a slipping gear brakes against the ground, not against the motor

- **Where:** `compare.py`, `fall()`: `moving = sign(v)`, `f -= help_ * moving`.
- **What it does:** slip friction opposes the arm's own speed. In a gear it opposes the speed difference between arm and motor.
- **Hand example:** arm rising at 4.7 rad/s, slip at 8 N.m, level.
  - Real: the arm lags the motor, so the gear pushes it **up**. It slows by (17.28 - 8) / 0.18 = 52 rad/s2, and the 1.5 rad/s rule sees it after 29 ms.
  - Model: friction pushes **down**. It slows by (17.28 + 8) / 0.18 = 140 rad/s2, seen after 11 ms.
- **Direction:** the model notices rising arms too early, so the "gear slips" column is slightly too kind to every brake. A rising arm rarely ends below its start, so few of the 300 can change.
- **Related:** an arm the gear can really hold creeps at about 0.02 rad/s, because friction is switched off below that speed. That is 0.8 mm in 0.1 s. The "still" limit is 1 mm. The result is right by a thin margin.
- **Confidence:** high for the sign, low for the size.

### 8. The stored yardstick does not know which `hold.py` made it

- **Where:** `study.py:52`. The file name carries `sha()` (joint only), not `mine()` (`hold.py` and `parts.py`).
- **What it does:** after a change in `hold.py`, the old healthy stops are reused as the yardstick without a word. The old board also runs through `hold.py`.
- **Example:** a change to `HeldLink.step` that moved every healthy stop by 5 mm would shift every new "beyond" by 5 mm.
- **What it should do:** put both hashes in the name.
- **Confidence:** high for the gap. No sign that it spoiled the present rows.

## Hidden assumptions

- **The load always pulls towards smaller angles.** `up`, `down`, the ratchet and the end stop assume it (`hold.py:67`, `139`, `142`). True between -90 and +90 degrees only.
- **The board knows the load.** `load_nm` is the bare arm. A tool in the hand is not in it.
- **The second brake is never below its rating.** `hold.py:154` draws 1 to 1.75 times the paper value. The maker does not guarantee the rating. See [brakes](../code-joint/brake.md), bug 2.
- **The second gear behaves like the first.** Same play, stiffness and friction guesses, with no extra friction under load.
- **The second brake's rotor turns with the arm even inside the play** (`hold.py:176`). Its inertia is 0.008 of 0.316 kg.m2, so under 3 %.
- **`permits()` reads the board's memory at once** (`hold.py:178`), not the message 2 ms later. The rule waits 10 ms, so this is harmless today.
- **One moment for each machine.** All nine holding faults strike a machine at the same instant, so 180 runs are not 180 independent trials. The page's count by machine is the honest one.
- **The moments are not new.** `strikes(stream, n, first)` changes the machine number, not the jobs and times. A "new" set of 20 meets the same 20 moments.
- **There is no floor and no end stop.** A dropped arm swings freely, up to several turns, so large distances only mean "fell".

## Right, and checked

- **Gear side:** 4 N.m x 15 = 60 N.m, and inertia x 15^2 = 3.56e-5 x 225 = 0.0080 kg.m2 (`parts.py:19`, `35`). Correct.
- **Sink allowance:** 0.030 + 1.3 x 17.28 / 807 = 0.058 rad. Full play, not half, is right.
- **Brake behind a spring** (`slide()`): no torque inside the play, a spring up to the limit, constant torque while slipping. It cannot pull the arm the wrong way.
- **Time step:** the spring force uses the angle at the start of the step, which adds a little energy. At 2,421 N.m/rad and 50 us this is 0.3 per second against 11 per second of damping. Harmless. For the stiffest direct brake in the full joint (40,000) it would be about 5.5 against 47.
- **Energy account:** `hold.py:147-148` moves the holder's work out of the gear's account with the same distance that `load.py` used. Signs agree.
- **Counterweight:** 0.8 x 17.28 / 9.81 / 0.15 = 9.39 kg. Correct.
- **Random numbers:** each machine's holder has its own stream, apart from the joint's. All arrangements get the same machine, moment and fault size. That is the right way to compare them.
- **What the board may know:** pulses, its angle sensor, orders and answers. We found no use of the true state or the fault list in `watch()`.
- **Torque limit never 0:** `hold.py:120` keeps 0.001 of the start value, because 0 means "no limit" to the adapter.

## Test proposals

Described only. All are light.

| Bug | Test | Expected | Would change our minds |
|---|---|---|---|
| 1 | Give `measure()` a made-up arm that falls from -1.4 rad and settles at the bottom, drive off, brake dead | "falls", for any friction and any watching time | "held" for any of them |
| 1 | Search the stored rows for "held", drive off, and every holder dead | No such row | Any row |
| 2 | Replay machine 1017's healthy stop with both brakes and the handover | No text with "sinks". The page shows this version's own count | The arm really sank by more than 28 mm |
| 3 | `fall()` with "nothing holds" and an arm thrown up at 6 rad/s with a counterweight | Not held, at any end time | Held at 0.6 s, not at 2 s |
| 4 | A dead brake at 77, 70 and 63 degrees below level, nominal and high friction | Never "the arm stays" | All three found in time: then our hand sum is too strict |
| 5 | Compare the table's peak with the largest of the 300 | Equal, or the label names the share | - |
| 6 | A lift that is noticed late and falls back to its start | About 300 mm, not "held 0 mm" | - |
| 7 | One rising arm in `fall()` against the same case in the full joint | Noticed within 5 ms of each other | Agreement with today's sign |
| 8 | Change a constant in `hold.py`, ask for the yardstick's file name | A new name | - |

**Do first:** bug 1, then bug 2. Both change what the page says, and both can be fixed from rows that already exist or with a short replay.
