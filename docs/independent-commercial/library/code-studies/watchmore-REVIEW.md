# Second reading: which watchmore bugs hold up

**Six of the eight reported bugs hold. Two hold only in part (1 and 8). None is refuted outright, but two sums inside bug 1 are wrong.**
The first reader missed three things that matter more than most of the list:

- 13 of the 18 newly noticed faults are one fault that was built to be found by its rule. Without it the headline is 131 → 126 of 288, not 144 → 126 of 304.
- Once any brake order is out, all the extra rules are deaf. A wild torque during the stop is not caught by the new torque rule.
- "At most 0.3 %" means per machine **and per hour**. For 24 joints it allows one false drop in about 14 hours.

Attacks [watchmore.md](watchmore.md). Read 2026-12-23. Nothing was compiled or run. Every project number is **our simulation**; sums marked "hand" are mine.
Files: `independent/commercial/studies/watchmore/` unless a longer path is given. Page: [WATCHMORE](../../topics/WATCHMORE.md).

Words: *near* is how close a run came to a limit (1 = alarm). *Small model* is `quick.c`. *Full joint* executes the maker's control code. *Told torque* is what the drive reports.

## The eight reported bugs

| # | Claim in short | Verdict |
|---|---|---|
| 1 | Torque rule has no margin left | **Upheld in part.** 0.978 is no margin. "1.013" and "63 N·m" do not hold |
| 2 | Small model lacks the torque loss at high current | **Upheld, and larger than reported** for the friction advice. Its example table is not work from this study |
| 3 | Choice of faults shapes the headline | **Upheld.** The stronger form is new bug A |
| 4 | Phase-current table uses the wrong electrical angle | **Upheld** |
| 5 | Faults scored with every order on time | **Upheld**, small |
| 6 | Code counts messages, page says plan steps | **Upheld**, no stored result moves |
| 7 | "Not a number" silences rules | **Upheld by code.** Whether it can happen in use is unclear |
| 8 | Agreement 0.99 says less than it seems | **Upheld in part.** Only one of the two settings hits the cut-off |

### 1. Torque margin: right conclusion, wrong sums

- **Holds:** the largest healthy near is 0.978 (`results/hours.json`). The page's reason, that today's board stops the arm before a push gets stronger, is not shown anywhere.
- **"1.013" depends on a choice.** The reader multiplied by 0.5256 / 0.5073. The same gap added instead gives 0.978 + 0.018 = 0.996, still under the limit. One pair of maxima cannot tell which is right.
- **"63 N·m" uses the wrong angle.** It puts today's 0.10 rad limit straight into the drive's angle loop. That limit is on the joint angle (`joint/outside/boards.py:114`). The drive sees the motor side, and the gear twists in between.
  - Hand, person pushes down, told torque 75 N·m: twist is at least 70 / 2421 + 0.001 = 0.030 rad with the stiffest gear. That leaves 0.07 rad × 400 = 28 N·m, plus 23 N·m from speed = 51 N·m.
  - Hand, person lifts, told torque 60 below a plan of 17: twist about 40 / 2421 + 0.001 = 0.018 rad. That leaves 33 + 23 = 56 N·m.
  - Both are under 60. They are steady sums. The board's speed reading lags about 2.5 ms, so a fast hit can still go higher. The question stays open.
- **The missing speed stop points the other way.** Without it the small model lets pushes go on that today's board would end. That makes its near too high, not too low.
- **The small model also plays work the drive cannot do.** It allows 0.4 rad in 0.12 s (`quick.py:35`). Hand: peak 5.77 × 0.4 / 0.0144 = 160 rad/s², so 0.308 × 160 = 49 N·m, plus 17 for gravity = 66, plus a 20 N·m push = 86. The drive has 75. The full joint's list leaves such work out as `OVER` (`joint/cases/work.py`).
- **What to write on the page:** "0 of 1000, nearest 98 %, margin not shown". Confidence: high for the sums, low for which way the truth lies.

### 2. Missing torque loss: it moves the friction advice

- **Holds:** `quick.c:28` has no loss, and its "Left out" list does not say so. The full joint uses 258 A as the half-flux current (`data.py`, `flux_half_a`). That value is itself an estimate.
- **The example is outside this study.** A steady lift at 60 A needs 57 N·m at the sensor. The largest slow load here is 17.3 + 20 = 37.3 N·m, about 41 A.
- **At that real load it still matters.** Hand, F = 37.3 N·m. The rule's room is 2.5 + 0.3 × 37.3 = 13.7, so it warns when told torque passes 51.0 N·m (41 A, loss factor 0.975). Friction is m × (0.609 + 0.1189 × 37.3) = m × 5.04 N·m.

| Winding | Drive believes too much by | Warns above, no loss | Warns above, with loss |
|---|---:|---:|---:|
| 110 °C | 5.8 % | 2.2 × nominal | **1.9 × nominal** |
| 50 °C | 1.6 % | 2.6 × | 2.3 × |
| −10 °C | −2.2 % | 2.9 × | 2.7 × |

- The first cell agrees with the stored lowest warning, 2.22 × (`results/sweep.json`). That supports the sum.
- **So "expect false warnings above 2.2 times" should read about 1.9 times for a hot motor.** Confidence: medium. It is a steady sum, and the 0.05 N·m·s allowance shifts it up slightly.

### 3. Choice of faults

- **Holds.** The comment in `runs.py` says scoring plays every fault that is not about a broken stop part. It does not. `faults.py` also has *orders drift away*, *drive is one motor turn off*, *drive answers nothing*, *one current sensor stuck near its end*, *wrong voltage that the program believes*, *drive program frozen* and others.
- **The drift blindness holds.** The fault moves position and speed together (`play.py`, `Bus.orders`). At its first step the jump is ½ × 1 rad/s × 2 ms = 0.001 rad against 0.02.
- **In fairness:** the page names all 19 kinds that were played. It does not name those left out.

### 4. Electrical angle

- **Holds.** `offline.py:33` uses 20 × rotor angle. The motor model adds a start angle (`bench/plant.hpp`, `elec()`). `data.py:40` draws it anywhere in a full turn. The stored `rotor_rad` is the bare mechanical angle (`openstack/twin/twin.cpp:35`).
- The reader's shares check: asin(6 / 13.9) = 25.6° of 90° = 28 %, and asin(8 / 13.9) = 35° = 39 %.

### 5. Orders on time in the fault runs

- **Holds.** `fault_piece` builds its runs without `late`. Worst case is 8 ms more, as reported.

### 6. Messages or plan steps

- **Holds.** `Numbered.orders` adds one per message sent. Hand: 6.3 × 0.008 − 6.3 × 0.002 = 0.038 rad, over 0.02.
- It cannot happen in the stored runs. The simulated computer skips only when it is silent for good.

### 7. Not a number

- **Holds in C.** `e > limit` is false for NaN. The force rule's sum also drops to 0, because `fmax(0, NaN)` is 0 (`rules.c:67`).
- **It is a legal order on this bus.** The maker's documents name NaN as the "special value" for a commanded position (`vendor/moteus/docs/reference/limits.md`). A robot computer that uses it blinds the jump rule for two orders.
- **Unclear:** whether a drive ever *answers* NaN torque. Not checked.

### 8. Agreement 0.99

- **Holds for the first setting only.** There both models reach the cut-off of 2.0, correlation 0.998.
- **Does not hold for the second.** Its largest values are 0.65 and 0.72, far from the cut-off, and the correlation is still 0.989. Runs where both show 0 can still flatter it.
- The single noise seed holds (`quick.run`, `seed=1`).

## New bugs

### A. The headline is mostly one fault made for one rule

- **Counted in `results/score.json`:** the 18 newly noticed runs are 13 *one order repeated for ever*, 3 *drive supply wire cut* and 2 *wrong orders*.
- **The fault repeats the whole old message, number included.** The rule looks for exactly that. The page says so, but far below the headline.
- **Its twin gains nothing.** *Plan stands still, order number runs on* stays at 3 of 16.
- **Without that fault:** 131 → 126 of 288. In 7 of the 13 runs the outcome was "no effect", so the hand stayed within 2 mm.
- **If orders get no running number,** both order rules are off. Then only the 3 cut wires remain: 144 → 141.
- **What survives:** the large gains are in *how soon* and *how far*, not in *how many*. Wild torque 58 → 11 mm and cut wire 56 → 20 ms do not depend on this.
- Confidence: high, counted from stored rows.

### B. The extra rules go deaf once the brake is ordered to close

- **Where:** `fit.py:28`, `if s.armed and s.closed is None and self.latch`.
- **What it does:** after a planned stop, a stop by today's rules, or a hold-type stop by a new rule, nothing the new rules find is acted on.
- **Why it matters:** in a hold-type stop the drive stays on. The brake grips after 24 to 32 ms, and the board turns the drive off only about 45 ms after closing it (`studies/stopspec/limits.json`, `brake_to_reset_ms`). A wild torque in that time pushes against an open brake.
- **Same tick too:** rules are read in list order. If *order number stands still* and *torque far from the plan* fire together, the first sets `closed` and the second cannot switch the drive off.
- **Today's "off its path" and "faster than ordered" are also ignored then** (`boards.py`, `ours`). Over-speed, angle disagreement and faults that the drive reports still act.
- **It should:** let the rules in `NOW` reset the drive even when the brake is already closing.
- **Moves:** no stored headline, because no scored fault strikes during a stop. Confidence: high on the code, unknown size.

### C. "At most 0.3 %" has lost its hour

- **Where:** the healthy-work table of the page; `numbers.py`, `tally`.
- Each of the 1000 machines worked about one hour. The file itself stores 0.00307 per hour (`per_hour_at_most`).
- **Hand, 24 joints:** 24 × 0.00307 = 0.074 per robot-hour, or one false drop in 13.6 hours at the limit. This treats every joint as this heavy one, pushed as often.
- That is the worst rate the data allow, not an expected rate. Confidence: high.

### D. The force rule's quiet hours pair cold grease with a cold motor

- **Where:** `work.py`, `STATES`. Cold means grease × 1.6 **and** winding −10 °C, always together.
- A cold winding makes the drive believe too little torque. That hides part of the friction.
- **Hand:** the stiffest healthy gear is 2.4 × nominal. With a −10 °C winding the limit is about 2.7 ×, so it is quiet. Friction of 2.4 × reaches the limit once the winding passes about 35 °C.
- **Real case:** a cold robot that starts to work. The motor warms before the grease does. Nobody played it.
- **Moves:** "0 of 1000 warned". It is a warning, not a stop, so harm is small. Confidence: medium, same steady sum as in bug 2.

### E. Small ones

- **The page gives 19 % as the volts rule's nearest healthy approach.** That is from development machines. The fresh machines reached 29 % (`score.json`, `nearest`). Still far from the limit.
- **An order gap of roughly 50 to 100 ms can look like a jump.** Hand, fast move of 1 rad in 0.3 s: the error is 1111 × gap³ / 12, which is 0.02 rad at 60 ms. The board waits 100 ms before it calls the computer silent. The drive's own timeout is 50 ms, so this is not healthy work, but the answer is "let go", not "hold".
- **A wild torque is seen after 5 to 11 ms although one answer is enough.** Orders come every 2 ms, so I expected about 2 to 5 ms. I did not find the cause.

## What I tried to break and could not

- Signs, gear side and rotor term in `rules.c`.
- The rule that a run is repeated only if a new rule fires before today's board acts.
- Alarms before the fault struck: none in the 304 stored rows of `score.json`.
- The cut-wire times. Hand: 2.5 V out of 1.2 mF at 37.8 V is about 0.11 J, or 14 ms at 8 W, plus three answers = about 20 ms. The page's middle value is 20 ms.

## Worth fixing, in this order

| Rank | Bug | Fix | Kind |
|---:|---|---|---|
| 1 | B, deaf during a stop | Let `NOW` rules reset the drive after the brake is ordered. Add faults that strike 15 ms into a stop | code |
| 2 | A and 3, headline | Give the count with and without the repeated order. List the faults left out. Lead with time and distance | page, then runs |
| 3 | 1 and C, torque rule | Say "nearest 98 %, margin not shown" and "per machine-hour" | page |
| 4 | 2 and D, friction advice | Add the loss to `quick.c`. Split cold grease from cold winding. Until then say 1.9 × | code |
| 5 | 4, phase-current table | Add the start angle, or mark the *dead* and *stuck* columns as wrong | code |
| 6 | 6 and 7, for anyone who copies the rules | Number = plan time / 2 ms. Treat NaN as bad | code |
| 7 | 5, 8 and E | One line each on the page | page |

## Experiment cards

| Question | Why | Method | By hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| Does a wild torque during a planned stop go unanswered? | bug B | Full joint, 8 machines, *current limit lost* 15 ms after a planned stop, with the code as it is and with `NOW` rules allowed | the new rule acts only in the second | today's other rules end it just as soon | heavy | high |
| Can healthy work pass the torque limit before today's board stops it? | bug 1 | Full joint, 28 machines, pushes and knocks that rise until a stop | steady sums give 51 to 56 of 60 N·m | any near over 1 | heavy | high |
| Where does the force rule start to warn? | bugs 2, D | Small model with the loss, winding and grease set apart | 1.9 × at 110 °C, 2.7 × at −10 °C | thresholds stay above 2.2 × | light, then heavy | medium |
| Why does a wild torque need 5 to 11 ms to be seen? | could halve the swing | One run, list told torque of each answer after the fault | 2 to 5 ms | a delay in the drive itself | light | medium |

## Not covered

I did not recompute a stored result, run a test, or check the motor model. I read the callers in `joint/` only where these claims touch them. The delay in the last card was looked at, not traced to its end.
