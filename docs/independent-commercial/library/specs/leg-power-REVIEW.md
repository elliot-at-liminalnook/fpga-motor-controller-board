# Attack on "One leg's power"

*2026-12-23. Target: [leg-power](leg-power.md). Reading and hand sums only; nothing was run, built or measured. Project numbers are simulation or estimates.*

**Do not build from this page yet. Three parts can end unsafe as written, and all three have cheap fixes.**

1. **The stuck-clamp check (P19) switches off healthy clamps** during hard braking, one after another.
2. **The page locks the whole robot about 3 s after one joint stops.** The [robot stop page](robot-stop-logic.md) forbids that.
3. **If P19 is missing or fails, the contactor drops before the brakes are told to close.** The page's own rule P27 forbids that order.

The layout itself survives: main fuse, contactor, star point, two fused branches per leg, one clamp per branch.

**Words.** *Clamp*: a switch and resistor that burn returned braking energy. *LOCK*: brakes close, drives are reset, then the supply opens. *Star point*: where the branches split. *Tap*: the wire from a branch to one drive.

## Unsafe or stuck

### 1. P19 disarms a clamp that is doing its job

- **The rule:** open the second transistor if branch current exceeds the drives' reports by 20 A for 20 ms. Voltage is not part of it.
- **Healthy braking looks the same.** At 41 V, drives returning 1,437 W report −35 A. The clamp draws 41 A. The branch sensor reads +6 A. The excess is 6 − (−35) = **41 A**, twice the limit.
- **It lasts long enough.** P18 allows 165 J in one clamp. At 40.8² / 1.0 = 1,665 W that is 99 ms of on-time, five times the 20 ms.
- **When it matters:** the battery is not taking current. [Battery](../battery/SECOND.md), finding 5, calls a battery that refuses charge normal.

| Step | What happens |
|---|---|
| 1 | Pack refuses charge. The robot brakes hard |
| 2 | The clamp with the lowest threshold stays on |
| 3 | After 20 ms P19 opens it. The next clamp takes over |
| 4 | That one is opened too, and so on |
| 5 | No clamp is left. The page's own table gives 52.6 V: the drives let go |

- **If the excess remains,** the page reads that as "P19 also stuck" and drops the contactor.
- **A second false trigger:** a drive that stops reporting. Its real draw, up to 41 A, then counts as excess. The board program ignores reports older than 20 steps (10 ms), so it has this gap.
- **Limit of this attack:** the time counts only without a break. A clamp that chops on and off quickly resets it. The case needs one clamp that stays on, which is what the 165 J figure assumes.
- **Not only here:** the same current rule stands in `limits.json` (`clamp_extra`) and in `studies/boardfirmware/fw/stopboard.c`, lines 160 to 164. In the model of that board (`stopspec/walk.py`, lines 114 and 115) it closes brakes and resets drives.
- **Fix:** sense the clamp directly. "Gate off, but the resistor carries current, for 1 ms" means stuck. It needs no drive reports, and it should also close open question 6 (empty battery).
- **Smaller fix:** count only below 39 V. The lowest clamp turn-off is 39.4 V, and a full pack is 37.8 V.
- *Type:* hand sum and code reading. *Confidence:* high for the logic, medium for how often one clamp stays on 20 ms.

### 2. The lock after one stopped joint contradicts the robot stop page

| Question | leg-power | [robot-stop-logic](robot-stop-logic.md) |
|---|---|---|
| After one joint stops | LOCK at 2.9 to 3.5 s (P29, state table) | Keep balancing, **no time limit** (rule 4) |
| When may all brakes close? | When the timer ends | Only when a person or hoist holds the robot (rule 7) |
| Is there a 3.2 s timer? | Yes, "first version" | Not in stage 1. The red button locks at once |

- **Harm:** after a 10 N·s bump 24 of 24 braked robots fell, against 2 of 24 balancing ones (our simulation, rule 7 there).
- **It also breaks this page's purpose:** "leave the neighbours powered when one joint stops". They stay powered for 3 s.
- The page calls the conflict "open", yet writes one side into P26, P29 and the state table.
- **The other side has a price too.** With no cut, a drive with a broken reset may push without end. That is why the [switch count](../switch/SECOND.md), change 2, wants a late cut.
- **Fix:** no automatic LOCK after a joint stop whose reset is confirmed. If the reset readback is wrong, or the joint still moves after the brake should grip, LOCK at once. That may fell a stepping robot, so it needs the owner's decision, written the same way on both pages.
- *Confidence:* high. Both texts were read.

### 3. The fallback for a stuck clamp skips the brakes

- **The page:** check 20 ms, contactor 12 ms, all off after 32 ms, 46 J. Brakes and reset are not ordered first.
- **What follows:** the stuck 1 Ω resistor empties the capacitors. From 37.8 to 10 V takes 1.33 × R × C: 4 ms for one branch (2.9 mF), 23 ms for the robot (17.1 mF).
- The brakes need 24 to 32 ms when ordered, and 90 to 108 ms or more if their 24 V only fades. **Every joint is limp in between.**
- It breaks P27 (reset at least 3 ms before the cut). It also breaks P28 as worded: current alone orders a cut.
- **The hurry is not needed.** With the full LOCK order: 20 + 73 = 93 ms × 1,429 W = **133 J**. That is under the 165 J the resistor must take anyway.
- **Fix:** always go through LOCK. Delete the 32 ms path.
- **Limit:** a resistor already hot from braking has less room. TE's start temperature is unknown.

### 4. A short in one drive may close every brake on the robot

- The brake supply hangs on the star point. By the page's sum 4 the star falls to 22 V in a drive short, with a full pack.
- From a pack resting at 26.1 V: 26.1 × 18.9 / 32.2 = **15.3 V**, at 811 A. A JJN-30 then melts in 576 / 811² = 0.88 ms, plus an unknown arc time.
- A step-down converter cannot make 24 V from 15 V. The [small stop board](small-stop-board.md), R5, trips below 21.3 V after 1 ms.
- So with a weak pack a single short can trip all boards at once. That undoes the reason for joint fuses. With a full pack the dip is about 0.4 ms plus arc, so it may stay under the 1 ms.
- **By hand:** 24 open brakes take 24 × 6.7 / 24 V = 6.7 A. Holding 2.4 V of sag for 1 ms needs 6.7 × 0.001 / 2.4 = **2.8 mF** on the 24 V side. One leg needs 0.7 mF. No requirement asks for it.
- **Fix:** add a hold-up requirement, for example 3 ms, with a diode in front of the converter. Or give each branch its own brake supply.
- *Confidence:* medium. The dip rests on guessed resistances.

### 5. The brake lead has no fuse, and a blown branch fuse no longer closes brakes by itself

- The diagram runs "24 V for the brakes" straight from the star. No row in P1 to P8 names a fuse. A short in that thin wire has only the main fuse, perhaps 200 A.
- [STOPBOARD](../../topics/STOPBOARD.md) feeds the board **after** the branch fuse. A blown fuse then removes the brake power too.
- Here the brakes stay powered while three drives die. Closing now depends on the stop boards noticing missing pulses. The failure table says "brakes close" without saying by what.
- **Fix:** feed each branch's brakes behind that branch's fuse, or add a small fuse and name the mechanism.
- *Confidence:* high.

### 6. A welded contactor leaves no permitted way to switch off

- The table says: pull the battery plug or the main fuse by hand. P8 says plugs are never opened under power. The Amass sheet, precaution a, says the same.
- **Fix:** require a hand-operated disconnect that is rated to break the battery current, and name its place.

### 7. The start window is too low

- Start is allowed from 24.8 V. The button page and robot stop rule 25 ask for a stop below 27.0 V for 0.5 s.
- P22 needs 27.1 V at rest for one branch at peak, and 28.8 V for a whole leg.
- So at 25 V the robot starts, opens its brakes, and asks itself to stop half a second later.
- **Fix:** start only above the whole-leg figure, about 29 V at rest. Keep 24.8 V as the running limit at the drives.

## Requirements that do not fit each other

| Rows | Conflict | Repair |
|---|---|---|
| P21 against P6, P7 | P21 allows 19 to 20 mΩ for pack **and** wire. The page's example has 20 + 6.6 = 26.6 mΩ, before the taps | Delete P21, or move it to "why P22 exists" |
| P22 against P7 | Sum 1 leaves out the tap: 41 A × 8.3 mΩ = 0.34 V. True rest: 27.4 V (3.05 a cell) and 29.1 V (3.24). Fuse resistance comes on top, unverified | Correct sum 1 and P22 |
| P15 against the start window | 164 V² holds only at 37.8 V. At 24.8 V the rule is 5 × 19.8 = **99 V²**. With 5 Ω that is 0.83 W a drive for 24 drives, not 1.4 W | Use the lowest start voltage |
| P13, P14 against [start sequence](start-sequence.md), rule 3 | 5 V gap here, 2 V there. 250 ms for one leg here, 250 ms for one branch there | One table for both |
| P25 against its reason | It should stop a 10-cell pack. Such a pack passes at any charge below 3.9 V a cell | Key the plug by cell count. Keep 39 V only as a second check |
| P25 against P17 | 39 V + 0.5 V lets 39.5 V close. A clamp may turn off as low as 39.4 V, so it could latch on | Limit 38.5 V ±0.5 V |

## The brake-energy sum measures the wrong harm

- Sum 7 lets a slipping brake turn at 1 rad/s for 3.6 s: 216 J, over mayr's 200 J. The page draws no requirement from it.
- **The angle gives it away.** The brake takes 4 × 15 = 60 J per radian at the joint. 216 J means 3.6 rad, or 206°. Few leg joints turn that far.
- **The real harm is the end stop.** Motor peak 62 A × 0.083 = 5.1 N·m against 4 N·m of brake leaves about 1.1 × 15 = 17 N·m at the joint. With 0.31 kg·m² that is 55 rad/s², so 1 rad takes √(2 / 55) = 0.19 s.
- **So neither 1 s nor 3.6 s helps** if a pushing drive ignores its reset and the brake slips. That case needs an early LOCK, once the brake has had time to grip.
- *Limits:* it needs two faults. Friction is ignored, and mayr allows the brake to be up to 75% stronger, which would hold. Confidence: medium.

## Requirements nobody can check yet

| Row | Problem | What would make it checkable |
|---|---|---|
| P2 | "Melts well before 12 ms" has no number | For example: total clearing under 6 ms at the lowest pack voltage |
| P18 | The check is "Ask TE" | The capacitor pulse test, [clamp](../battery/clamp.md) card B |
| P24 | "Must pass the real peak"; the peak is unknown | Write the bound: 88 A a branch, 176 A a leg, 0.2 s |
| P28 | "Rule review" | A list of faults with the expected order for each |
| P3 | Rests on early cuts of a **frozen** drive, not on fuses or late cuts | Say so in the row |
| State table | No row for: a second joint stopping, a blown branch fuse, a disarmed clamp, a low battery | One exit for each |
| Contactor coil | No row says who switches it, or what happens if that switch fails closed | Two switches in line, each tested at start |

## Cost that may buy nothing

- **Six joint fuses (P5).** They keep two neighbours alive only if those ride through the dip and the kick. That needs firmware nobody has written ([shorted drive](../followup/shorted-drive.md), card 2). They also need to clear before the JJN-60, which is unverified.
- Meanwhile they add six ways to lose the clamp. **Cheaper first version:** 10 AWG taps and only the branch fuse. A short then costs the branch: 9 of 39 simulated robots fell, against 5 of 39 for a single joint. Decide P5 after that card. Whether a drive's plug accepts 10 AWG is unverified.
- **"Protects the wire" (P4) is proven for shorts only.** SHORT says steady heating was not checked. At 88 A a 10 AWG wire makes 88² × 0.0033 = 25 W per metre, for about 5 minutes. Add a temperature limit.
- **P19 is worth keeping,** but with direct sensing. Its price, one more transistor and driver per branch, is small against a fall.

## What held up

- Opened again: GV24 sheet (3,000 A at 400 V once, 12 ms release, coil limits 32 and 36 V, 16 V pick-up, 1.6 A for 75 ms, notes 7 and 8); Eaton 1025 p. 1 (160 V DC, 20 kA DC for 15 to 600 A); Amass XT90PW-M (45 A, 85 K, 1.2 mΩ).
- Repeated and correct: sums 2, 4 and 5, the clamp's weakest case, the drain time, the 1.3 ms rise to 54 V.
- The fall counts in P3 match ROBOTSTOP, lines 111 to 117.
- No invented source was found. Not reopened: Mersen, TE, mayr, TI, moteus pages, and Eaton's curve on p. 3.

## Experiment cards

| Question | Why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Does the 20 A / 20 ms rule trip on healthy braking? | Attack 1; the rule is also in the board program | Supply model: battery refuses charge, four clamps with thresholds 40.4 to 41.2 V, 165 J into one. Compare the present rule, the 39 V gate and direct sensing. Repeat with one silent drive | Present rule trips at 20 ms; the other two never | No trip in any case | light, 1 |
| Does the brake rail survive a drive short? | Attack 4 | Circuit model of sum 4 with converter and 0.1 to 3 mF, packs at 26.1 and 37.8 V, arc 0 to 1 ms | Below 21.3 V without about 3 mF for the robot | Above 21.6 V with 0.1 mF | light, 1 |
| Lock at 3.2 s, or keep balancing? | Attack 2 | Whole-robot run, one joint stopped, 10 N·s bump at 5 s: with timer lock, without | Lock falls far more often | Equal falls | heavy, 1 |
| How fast does a pushing drive reach the end stop against the brake? | Sum 7 | Virtual joint: broken reset, brake at 3.6, 4 and 7 N·m, cut at 0.1, 1 and 3.6 s | 1 rad in 0.2 s at 4 N·m, no motion at 7 | Over 1 s | light, 2 |
