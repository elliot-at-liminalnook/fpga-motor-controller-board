# Scoring code of the virtual joint: the distances are sound, but "stopped" is too generous and one published column is wrong

**Desk review, 2026-12-23. Nothing was run.** I read `scoring.py`, `report.py` and `layers.py` completely, and `play.py`, `faults.py`, `work.py`, `core.py`, `host.py` and `boards.py` as far as needed. I then checked suspicions against the stored result rows. All numbers are **our simulation**, not measurements. Paths are under `independent/commercial/joint/cases/` unless a longer path is given.

## Verdict

- **The main distances and the exact limits are computed correctly.** I found no wrong unit, sign or gear side in them.
- **One column is plainly wrong.** "More wrong motion, mean" in the layer tables mixes two different distances. For one row the published value is -7.6 mm. By hand it should be +3.2 mm (bug 1).
- **The most important weakness is the word "stopped".** It does not require that the motor lets go. That flatters the comparison "a plain relay did nearly as well as both boards" (bug 2).
- **The headline counts of the big 16-machine table do not suffer from bugs 1 and 2.** All 1201 "stopped" rows there have a recorded moment when the motor let go.
- **"Unnoticed" and "no effect" mean "within about 0.45 s"** (bug 3). The tables do not say so.

Two words used below. **Wrong motion** is how far the hand went beyond a healthy planned stop. **Off its path** is the distance from the same run without any fault.

## Suspected bugs, most important first

### 1. A perfect score of 0.0 mm is replaced by a different distance

- **Where:** `report.py:166`, function `layer_summary`, list `more`.
- **What it does:** it takes `wrong_mm or off_path_mm or 0`. In Python, 0.0 counts as "nothing". So a run with 0.0 mm of wrong motion gets its distance off the path instead. For a stopped arm that is large, because the undisturbed run went on moving.
- **What it should do:** use the other distance only when `wrong_mm` is missing (`None`).
- **Hand example**, fault "robot computer silent", machine 22, `layers-moving-selection.json`:

| | Wrong motion | Off its path | Value the code uses |
|---|---:|---:|---:|
| Everything in place | 0.0 mm | 356.8 mm | **356.8 mm** |
| Permission taken away | 66.3 mm | 303.5 mm | 66.3 mm |
| Difference | **+66.3 mm** | | **-290.5 mm** |

- **The whole published row by hand.** Only three of the 22 faults change when the permission is taken away; the rows of the others are identical. Sums over seven machines, in mm:

| Fault | Code's difference | Correct difference |
|---|---:|---:|
| Robot computer silent | 445.7 - 636.0 = -190.3 | 445.7 - 64.7 = +381.0 |
| Orders late | 277.2 - 636.0 = -358.8 | 181.7 - 64.7 = +117.1 |
| Drive main loop stuck | 36.3 - 659.8 = -623.5 | 36.3 - 47.3 = -11.1 |
| Sum, divided by 154 runs | **-7.6** | **+3.2** |

  The code's side reproduces the published -7.6142 mm, so no other fault adds anything. The column "Most" is wrong too: it says 94 mm, and machine 1 with a silent computer gives 115.8 mm.
- **Published result that moves:** the columns "mean" and "most" in `results/layers-moving-selection.md` and `results/layers-selection.md`. Removing the permission looks helpful there and is harmful. The other negative means (health wire -5.3, motion rules -2.3, relay -8.7) are suspect for the same reason; I did not recompute them.
- **Not affected:** "bad" and "turned bad", and so the layer table in `VIRTUALJOINT.md`.
- **Confidence: high.** Code read, published number reproduced by hand.
- **Test:** two made-up rows for one fault and machine. Before: wrong 0.0, off path 300. After: wrong 10, off path 200. The mean must be +10, not -290. A second pair with `wrong_mm` missing must use the off-path distance.

### 2. "Stopped" is given to a joint whose motor was never switched off

- **Where:** `scoring.py:35` (`held`) and `scoring.py:73` (`outcome`).
- **What it does:** a joint is held if it is still **and** either the transistors are off **or** the brake pulls at 90 % of its rating. A motor that pushes against a closed brake for ever passes.
- **What it should do:** keep "still" and "motor let go" as two answers. A stop is complete only with both. "Brake closed, motor still powered" deserves its own column.
- **Evidence:** the rows store `push_ended_ms`. It is empty in 56 "stopped" rows of the moving layer table and in 40 of the older one. In the big table it is empty in none.
- **Hand example**, row "both boards gone, plain relay". The eighth machine is left out, as in the published table. Four faults have no end of push on any machine: "frozen, own watchdog dead", "health wire stuck healthy", "output stage ignores off" and "joint angle sensor slipped".
  - 4 faults x 7 machines = 28 runs. None was bad with everything in place.
  - Published: 1 of 154 turned bad. With "motor let go" required: 1 + 28 = **29 of 154**.
  - A milder reading counts only the frozen drive, which cannot obey anybody: 1 + 7 = **8 of 154**. In the other three faults a planned stop was ordered and the drive is at least partly in control behind the closed brake.
  - For "both boards" gone, three such faults add 21: 106 becomes 127 of 154.
- **Published result that moves:** the relay sentence near the top of `docs/independent-commercial/topics/VIRTUALJOINT.md`, and its layer table. The relay gets worse. The page does say that the relay cannot do a planned stop, yet the score grants it those stops, because `boards.py:107` still closes the brake when a stop is ordered.
- **Why it matters:** the project's own `results/backups.md` shows about 27 A for ever in a similar case. Heat in motor and brake is not scored anywhere.
- **Confidence: high** that the code does this. **Medium** on how many of the 28 deserve "bad", which is a judgement.
- **Test:** a made-up run with a still rotor, brake at full pull and gates on to the end. It must not come back as a plain "stopped". The same run with gates off must.

### 3. "Unnoticed", "no effect" and their distances are cut off by the watch time

- **Where:** `play.py:13` (`AFTER = .45`) and `play.py:206`; used by `scoring.py:71-74` and by the headline in `report.py:95`.
- **What it does:** a run ends 0.45 s after the drawn moment unless the board acted. Whatever has not been noticed by then becomes "missed" or "no effect".
- **What it should do:** say "not noticed within 0.45 s", and mark each distance as a lower limit when the hand was still leaving its path.
- **Hand example 1:** "orders drift away", machine 12, holding. The hand is 168.7 mm off at the end. 168.7 mm / 400 mm / 0.45 s = 0.94 rad/s. Watching for 0.9 s would give about 337 mm. The published 169 mm is a property of our clock.
- **Hand example 2:** "drive supply wire cut" was noticed after 6 to 364 ms on 14 machines. The last two are listed as "missed" and "no effect". With notices spread over most of the window, both may simply be late.
- **Published result that moves:** 103 unnoticed and 116 without effect in `VIRTUALJOINT.md`. With a longer watch some rows would become "stopped", some "no effect" rows would become "missed", and distances would grow. The page admits this for drifting orders only. The largest unnoticed distance, 187 mm, is different: it is the sensor's slip itself, 0.469 rad x 400 mm at most, and does not grow.
- **Confidence: high** on the mechanism, **low** on how many rows would change.
- **Test:** replay all "missed" and "no effect" rows with 0.45, 1 and 3 s. Report how many change class. A drift of known speed must scale with the time.

### 4. A 2 mm switch can add the planned work to the wrong motion

- **Where:** `play.py:226-228`, limit `SEEN_MM` from `scoring.py:11`.
- **What it does:** if the hand was less than 2 mm off its path when somebody first acted, wrong motion counts from that moment. At 2 mm or more it counts from the fault, and all planned travel in between is added.
- **What it should do:** change smoothly, for example by always comparing with a healthy stop ordered at the first action, and adding the deviation before it.
- **Hand example:** "drive supply wire cut", machine 14, job "fast down", struck at 0.6235 s, noticed 77.1 ms later. The hand was 2.0654 mm off, just over the limit. The row says **244 mm**.
  - The plan is 1 rad in 0.3 s from 0.55 s, along 10u^3 - 15u^4 + 6u^5. At the fault u = 0.245 and the plan had done 0.098 rad. At the notice u = 0.502 and it had done 0.504 rad.
  - 0.405 rad x 400 mm = **162 mm of ordered work** inside the 303 mm that the hand moved.
  - A planned stop from top speed takes about 65 mm (the project's prediction). So the real excess is near 303 - 162 - 65 = **76 mm**, not 244 mm. The table for top speed gives 80 mm at worst for this fault, which fits.
- **Published result that moves:** the worst "wrong motion" of this fault in `results/level1-confirmation.md` (244, and 310 with a weak brake) and 294 mm in the layer runs. All would shrink. This error makes us look worse, not better. The count "within 25 mm" keeps this row as bad either way.
- **Confidence: high** that the jump exists. **Medium** on 76 mm, a rough estimate.
- **Test:** the same made-up fault with 1.99 and 2.01 mm of early deviation. The two scores must differ by well under 1 mm.

### 5. "Orders lost" is one random pattern, played 16 times

- **Where:** `play.py:94` and `play.py:102`. This is a caller of the scorer, but it decides what a row of 16 machines means.
- **What it does:** the generator has the fixed seed 79 for every machine. It draws only while the fault is on. So every machine sees the same sequence of random numbers, counted from its fault. Only the threshold differs, 0.1 to 0.5.
- **What it should do:** use a seed made from the stream, the machine and the fault, as `aim()` does for the fault values.
- **Hand example:** orders come every 2 ms and the permission lasts 20 ms, so about 10 lost orders in a row are needed. At a loss of 0.5 a given place starts such a run with a chance of 0.5^10 = 0.001. There are 0.45 s / 2 ms = 225 places, so roughly 0.1 to 0.2 runs are expected per machine at that loss, and far fewer at 0.3. If the one pattern holds no long run, all 16 machines pass together.
- **Published result that moves:** "orders lost: no effect 16 of 16". It may well stay the same, but its evidence is close to one machine, not 16. The 17 % limit printed below the table does not hold for this row.
- **Confidence: high** on the shared numbers, **low** that any outcome changes.
- **Test:** collect which orders were dropped for two machines with the same loss. The lists must differ. The same machine twice must give the same list.

### 6. The upper limit "stops an hour" is not a limit on the average rate

- **Where:** `scoring.py:87-92`, printed by `report.py:111`.
- **What it does:** it takes the largest plausible share p of machines that stop within T hours and prints -ln(1-p)/T as "at most".
- **Why that is wrong:** the formula is exact only if all machines have the same rate. If a few stop often and most never, the true average is higher than the formula gives. The lower limit stays valid.
- **Hand example:** T = 0.122 h / 28 machines = 0.00436 h (15.7 s). Let 10 % of machines stop 360 times an hour and the rest never. The true average is 36 an hour. The share that stops within T is 0.1 x (1 - e^-1.57) = 0.079. The formula gives -ln(0.921)/0.00436 = **19 an hour**, half of the truth.
- **Second effect:** T includes the wait before each job. Only 200 of 439 s are real work, by the report's own count. The printed limit of 40 an hour becomes 40 x 439/200 = about **88 an hour of real work**.
- **Published result that moves:** the healthy-work line in `results/level1-confirmation.md`: "0 to 40 stops an hour", upwards. `VIRTUALJOINT.md` prints only shares of machines, which are right.
- **Confidence: high.**
- **Test:** made-up machines with the two rates above. The label must say "if all machines are alike", or the rate must be left out.

### 7. Up to one healthy stopping distance of falling back is free

- **Where:** `scoring.py:37`.
- **What it does:** it compares with the whole range that the healthy stop passed, in both directions. A joint that rises and then drops back inside that range scores 0.
- **Hand example:** the arm rises at 6.5 rad/s when the fault strikes. The planned stop slows it at 100 rad/s2 (`host.py`), so it rises 6.5^2/(2 x 100) = 0.21 rad = 85 mm more. A faulty joint that rises 60 mm and then falls 60 mm, back to where it was, scores **0 mm** beyond and **0 mm** past the plan. Its drop was 60 mm.
- **Evidence that zeros are common:** 483 of 1201 stopped runs in the big table have exactly 0.0 mm of wrong motion, 40 %. Many are upward moves, where a limp arm slows down by itself. How many of them hide a drop cannot be seen, because the drop is not stored.
- **What it should do:** add one number, the largest fall after the highest point since the fault, minus the same number for the healthy stop.
- **Published result that moves:** none for certain. "Within 25 mm" could lose some upward runs that were noticed late.
- **Confidence: high** on the blind spot, **low** on its size in our runs.
- **Test:** the made-up arm above. The new number must read 60 mm while the old ones read 0.

### 8. Electrical stress never changes an outcome

- **Where:** `scoring.py:71-74` and `report.py:55`. `peak_v` and `peak_a` are stored, but no rule reads them.
- **Hand example:** "program frozen at full voltage", machine 8, is "stopped" with 9.5 mm and a peak of 343 A in the model. The drive's set current limit is 60 A. 343 / 60 = 5.7 times. A real drive might not survive that, and then the later steps of the same run would not happen. The big table does not print the current at all.
- **Voltage:** the highest value is 49.3 V, over the set 47.8 V limit. Every row above 47.8 V did end in a stop, so no overvoltage is hidden today. The scorer would not notice one if it were.
- **What it should do:** count runs beyond a stated voltage and current in a separate column. The limits must come from the drive's data sheet, which I did not check here.
- **Published result that moves:** none in place, but "stopped" for full-voltage faults needs the note "if the transistors survive". The report says that the drive's own short-circuit trip is missing, so these currents are pessimistic.
- **Confidence: high** that it is unscored.
- **Test:** a made-up run with good motion and 80 V must be flagged.

### 9. `patch` replays other moments than the table it repairs

- **Where:** `report.py:197` (the line that builds `st`).
- **What it does:** for layer tables it takes the strikes of `play.mixed`, but `compare_layers` uses `play.moving`. A table made with `--when fastest` would get random moments.
- **Effect today:** probably none. The replayed sample must match digit for digit, or nothing is written. The guard fails only when there is nothing left to sample, for example a table of fewer than five faults that are all redone.
- **Confidence:** high on the mismatch, high that it is mostly harmless.
- **Test:** ask `patch` for the strikes of a moving and of a fastest table. They must equal the stored job and time of each row, or it must refuse.

## Hidden assumptions

- **The yardstick changes with the layer.** Without a layer, the healthy planned stop is played without it too (`play.py:204-208`). If a layer also makes the healthy stop worse, the loss disappears from "wrong motion". Bug 2 is a case of this. Nobody checks that the healthy stop itself held. Better: always compare with the complete system's stop, and test that this stop is good.
- **16 machines, 16 moments.** All faults share them, so 992 runs are not 992 independent trials. The page says so for each fault. The headline "771 of 992" still invites that reading.
- **"Still" allows creep.** The motor may turn 0.02 rad in 50 ms (`scoring.py:18`). At 15:1 and 400 mm that is 0.53 mm in 50 ms, or 11 mm/s. Over 10 s that is 107 mm. Our brake model probably cannot creep, a real worn brake might.
- **25 mm is a sharp edge.** 15 of the moving layer runs with everything in place lie between 20 and 25 mm. "Turned bad" depends on that choice. Show it at 15 and 35 mm too.
- **Something that acts gets the credit.** Any action after the fault makes a run "stopped" or "not stopped", never "missed". This is fair here because the undisturbed run was checked to have no stop.
- **Close calls go to the drive.** If the health wire falls silent within 1 ms before a drive error is seen, the error is listed first (`scoring.py:53`). "First to act" is therefore no race result.
- **A layer's cost is hardly tested.** In the layer tables healthy work was stopped in 0 of 14 runs with everything in place and 0 of 5 without a layer, on one machine. That cannot show which layer causes false stops.
- **The scorer sees the truth.** It reads true angles and transistor states. That is right for a scorer. I found no path from there back into the board or the drive in the files I read.

## Right, and checked

- **Units:** angle x 1000 x 0.4 m gives mm at the hand. Motor angle is divided by 15 before it is compared with the joint.
- **Signs:** positive lifts, gravity pulls down, both directions are scored.
- **The project's own test by hand:** falling to -0.05 rad when the plan ends at 0 gives 0.05 x 400 = 20 mm past the plan. Agrees.
- **Exact limits:** 0 of 16 gives 1 - 0.05^(1/16) = 17.1 %. 0 of 28 gives 10.1 %. 1 of 28 gives 15.8 %: at that share the chance of 0 or 1 is 0.008 + 0.043 = 0.05. All agree with the tables.
- **Machines, not runs,** are the unit of the false-stop shares.
- **Refused, spoiled and crashed runs** never count as good. No comparison lost rows (`lost` is 0 everywhere), but the layer table would not print it if it happened.
- **"Noticed" during ordered stops:** I feared that ordinary steps, shifted by more than 5 ms, would count as discoveries. In the seven faults I listed, every first text names a real symptom, such as "brake current too high". Not a bug there.
- **Fault values** are drawn separately for each machine and fault name.

## Order of work

| Priority | Card | Question | Result that would change our minds | Load |
|---|---|---|---|---|
| 1 | Fix bug 1, rewrite both layer tables from the stored rows | Do the negative means vanish? | A mean that stays negative | light, no new runs |
| 2 | Add "motor let go" to the layer count, from stored `push_ended_ms` | Is the relay still nearly as good? Expected by hand: 8 to 29 of 154 turned bad instead of 1 | Still 1 | light, no new runs |
| 3 | Watch the 219 unnoticed and no-effect runs for 3 s | How many are only late? | More than about 20 change class | heavy |
| 4 | Score with a smooth start of wrong motion, and store the drop | Do worst cases shrink, do upward runs hide falls? | Any upward run with a drop over 25 mm | heavy |
| 5 | Own random numbers for lost orders | Does "no effect 16 of 16" hold? | Any stop or miss | light |

## Limits of this review

- I read stored rows with text tools. I did not replay a run or recompute whole tables.
- I did not review the motor, gear, brake or supply models, nor the chip level.
- Hand values marked "about" or "near" are estimates.
