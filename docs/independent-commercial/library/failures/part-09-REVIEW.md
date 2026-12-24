# Review of part 09: supply-cutting board, clamp and fuse

**Part 09 is mostly right, but it missed the worst gap: the last cut switches itself off in a short.** The board drops the main contactor only if the branch still reads over 20 V. A short pulls the branch under 20 V. So with a damaged switch and a short together, the board does nothing more, and the current is too small for the fuse.

**Four other corrections matter:**

- The board already has planned pins that would see a half-on switch and a tripped switch. Only the rules are missing.
- A welded switch in a short takes 25 to 33 ms to clear, not 19 ms.
- About six in ten of the simulated "hard shorts" are too weak to trip Q7.
- The stop button and the timer chips cut the branch, but nobody then checks that Q7 opened.

Written 2026-12-23. Code reading and hand sums. **Nothing was run, built or measured.** All project numbers are simulation or estimates. Part 09's outside sources S1 to S8 were not opened again.

Terms are those of [part 09](part-09.md): Q7 is the branch switch, Q8 the clamp transistor, Q9 the precharge switch, U9 the driver chip.

## What holds

| Claim in part 09 | Check |
|---|---|
| 97 faults in the list | Right: 90 written out, 7 made by the last loop in `faults.py` |
| A "stuck" switch still opens on a short | Right: `part.c` line 21 |
| A stuck clamp shows a false gate signal | Right: `pins()` in `supply.py`. [The supply review](../code-joint/supply.md) found it too |
| 2 to 10 Ω: nobody notices | Right: at most 18.9 A, under the 20 A rule |
| Missing diodes are never asked for | Right: `diodes_missing` is in `supply.py`, not in `faults.py` |
| Half-on Q7 burns 128 W at 1 Ω and 300 W drawn | Right |
| Shorted Q8: 24 ms and 34 J, with Q7 stuck 37 ms and 53 J | Right |

## Corrections

### 1. The contactor rule fails in a short (missed)

- **Claim:** the rule needs three things: the *processor* ordered the cut, the branch reads over 20 V, and over 0.5 A flows out of the battery. Part 09 names only the current.
- **Source:** last lines of `rules()` in `studies/stopspec/walk.py`; the reading `dv` in `boards.py`. Code reading, confidence high.
- **By hand:** with resistance Rs left in the path, a short below 20 ÷ 17.8 × Rs holds the branch under 20 V.

| What is left in the path | Short that blocks the rule | Example, 37.8 V | Does the 60 A fuse open? |
|---|---:|---|---|
| Q7 welded, battery 0.02 Ω | under 0.022 Ω | 945 A | Yes, about 2 ms |
| Q7 stuck at 1 Ω | under 1.15 Ω | 0.5 Ω short: 24.9 A. **620 W in Q7**, 310 W in the short | **No** |
| Q9 stuck on, 15 Ω | under 17 Ω | Dead short: 2.5 A. **95 W in the precharge resistor** | **No** |

- **So part 09's "at most 24 W" for Q9 is only the power that reaches a load.** With a short behind it, the resistor itself gets 95 W without end.
- **Cure:** drop the contactor on current alone. The limit must be about 2 to 3 A, because the chip's reading may be 0.8 A off at zero ([boards review](../code-joint/boards-REVIEW.md), point 5).
- **That limit still misses Q9 feeding a healthy load** (0.3 to 0.4 A). For that, switch the clamp on after the cut: 37.8 ÷ 16 Ω = 2.4 A.

### 2. Nobody checks a cut made by the button or the timers (missed)

- **Claim:** the check runs only when the processor itself ordered the cut. After a button press or a silent processor, timer chips open Q7. The processor's own order stays at "on", so the check never starts. A dead processor also leaves the contactor closed.
- **Source:** `step()` in `boards.py`, `if not c.branch` in `walk.py`. Code reading, confidence high.
- **It fits the stored run:** "branch switch stuck closed" was noticed in 1 of 16 planned stops.
- **How bad:** reset still ends the push. It matters only with a third fault, or with a short.

### 3. Pins exist for two "nobody notices" rows

[`signals.csv`](../../../../independent/commercial/studies/stopspec/signals.csv) already lists the branch voltage **before and after** the switch, the fault pin of U9, and the clamp resistor's temperature. No rule uses them.

| Failure | Rule to add | By hand |
|---|---|---|
| Q7 half on | Before minus after is over 1 V for 5 ms | A healthy branch loses about 0.1 V at 77 A (1.25 mΩ). A 1 Ω switch loses 11.3 V at 300 W |
| Q7 tripped | Read the fault pin | 0.34 ms typical with a 22 nF timer capacitor ([TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), timing table) |
| Q7 opens by itself | Same voltage rule | A few ms instead of 59 ms |

This is better than part 09's cure for the half-on switch, which finds it only at the next start. Confidence: high that the pins are listed, medium on the limits.

**One cause in part 09 is weak.** Q7 is four transistors side by side. One bad joint leaves three working, not a half-on switch. A low gate voltage hits all four.

### 4. "Hard short: Q7, microseconds" is true for a minority

- Q7 trips at 140 to 180 A. With 31.5 to 37.8 V and a 0.02 Ω battery, that needs a short below 0.155 to 0.25 Ω.
- The list draws evenly from 0.02 to 0.5 Ω. So only about 28 to 48% of draws trip it.
- The rest wait for the 85 A rule (about 3 ms) or the 20 A rule (20 ms). The stored worst case, 20 ms, fits.
- Confidence: high.

### 5. A welded Q7 in a short: 25 to 33 ms, not 19

- **Why:** part 09 assumes the cut is ordered at 4 ms. `boards.py` never reads the watcher's cut order ([boards review](../code-joint/boards-REVIEW.md), point 3).
- **Falling joint:** reset 3 ms, "still moves" 9 ms later, check 1 ms, contactor 12 ms: **25 ms**. A stored 0.30 Ω run had its cut at 13.4 ms, which would give 26 ms.
- **Joint at rest:** the 20 A rule at 20 ms, then 1 + 12 ms: **33 ms**.
- **Against the fuse:** a JJN-60 melts in roughly 36 ms at 315 A, read between two points of the curve (±15% in current). At rest it is a tie, not a clear win for the contactor.
- Heat in a 0.1 Ω short: 315² × 0.1 = 9.9 kW, so 250 to 330 J.

### 6. The false stop from a low clamp threshold starts much earlier

- The rule calls the clamp faulty if its gate is on below 39.3 V. The clamp lets go 1 V under its threshold, normally at 39.8 V.
- So trouble starts at a shift of **–0.5 V**, not at about –2 V.
- The allowed range ends at –0.4 V. **That leaves 0.1 V**, less than the model's own voltage error (0.3%, 0.12 V).
- By hand, at most about 2% of healthy machines could stop falsely. Sixteen machines would not show it.
- **Upper side:** at +3 V the spare is 2.0 V to the board's own 45.8 V limit, not 4 V. From +5 V the board stops first.
- **Cure:** set that rule 2 V under the threshold (38.8 V). A full pack at 37.8 V is still caught.
- Confidence: high on the margin, low on the 2%.

### 7. An open fuse is not "battery lost"

- The board and its brakes are fed after the fuse and before Q7 (`STOPBOARD.md`, supply branch). When the fuse opens, they live on the drive capacitors, through Q7's own diode.
- The model leaves the board's supply out and keeps it alive for ever.
- **By hand, joints holding:** 21 W for the drives plus 13 W for two brake coils. 1.23 J ÷ 34 W = **36 ms** to 20 V, not 59 ms.
- **The risk:** if the board dies first, reset and brake come together. The joint is then free for 24 to 32 ms, not 7 to 15 ms.
- At what voltage the board's power watcher trips is not written in `STOPBOARD.md`: **unverified**.
- The same holds for a contactor that opens by itself, but then for every branch. Part 09 lists only a welded one.

### 8. Smaller points

- **"Board reads wrong" is partly covered.** `data.py` gives every machine a small gain error (1% current, 0.3% voltage). A fixed offset or a dead reading is not covered.
- **A dead current reading is worse than an offset (missed).** One reading feeds three guards: the 85 A rule, the 20 A rule and the contactor check. If it reads zero, a shorted clamp draws 37 A, 1.4 kW, with no one noticing. The start test should find it, because it looks for clamp current.
- **U9 retrying: "the board still orders on" is too strong.** A falling joint makes the board order the cut within about 15 ms, long before the retry at 0.5 s. A joint at rest does not. The latch resistor ends the question without a simulation.
- **The 1.5 Ω card may not give 16 of 16.** At 31.5 V it draws 20.7 A, only 0.7 A over the limit. Use 1.2 Ω.
- **The 1.1 mm fall is real free fall.** The model's arm starts at 22 m/s² ([load review](../code-joint/load.md)), so expect up to 2.5 mm in 15 ms.

## Final short list worth simulating

One new model value covers cards 1 and 3: `switch_ohm`, the resistance left in the branch path. All are light.

| Rank | Question | Method | Expected by hand | Would change our minds |
|---:|---|---|---|---|
| 1 | Does a short block the last cut? | `switch_ohm` 1 Ω that stays after the cut, with a 0.5 Ω short. Then 15 Ω with 0.1 Ω. Old rule, then current-only rule at 3 A | Old: contactor never drops, 0 of 16. New: drops in the 1 Ω case. The 15 Ω case draws 2.5 A and needs a lower limit or the clamp trick | Contactor drops with the old rule |
| 2 | Does anything see a slow short? | `short` at 1.2, 2, 5, 10 Ω, no new code | 16, 0, 0, 0 stopped | Any stop at 2 Ω or more |
| 3 | Does the before-and-after voltage rule find a half-on Q7? | `switch_ohm` 0.1 to 3 Ω, 300 W job, rule at 1 V for 5 ms | Found from about 0.13 Ω (8 A). Not at 0.1 Ω. No healthy stop | A healthy machine stops |
| 4 | How long does a welded Q7 feed a short? | Let the stuck switch ignore the trip, add the fuse, 0.02 to 0.5 Ω. With and without the watcher's cut order | About 2 ms at 0.02 Ω. 25 to 33 ms at 0.1 Ω. About 7 ms less for a falling joint with the cut order | Over 40 ms anywhere |
| 5 | How late is a shorted Q8 found? | Hide the gate signal. Then also make the current read zero | 24 ms and 34 J. With zero current: never | Over 100 J in the first case |
| 6 | Does one hard short brake the whole robot? | Part 09's `sag` card: 19 V for 0.3 to 5 ms on a healthy branch | Brakes at 1 ms and longer | No brake at 2 ms |
| 7 | Does an open fuse kill the board before the brakes grip? | Feed the board and coils from the branch when the battery is lost | 20 V after about 36 ms at rest | Free time over 15 ms |

**Not worth a run now:** U9 retry (fit the latch resistor), Q9 alone (24 W at most), threshold drift (add a start test), missing diodes and a resistor that opens during a stop (both need a second fault).

**Change on paper first, before any run:** the contactor rule, the two unused voltage pins, the fault pin, and the check after a button stop.

## What this does not show

- No failure rates. The ranking is judgement.
- Whether Q9's current passes the current sensor. If it does not, no current rule can see it. `STOPBOARD.md` does not say.
- How a half-on Q7 ends, or whether it can still open.
- That the 1 V and 3 A limits are free of false stops.
