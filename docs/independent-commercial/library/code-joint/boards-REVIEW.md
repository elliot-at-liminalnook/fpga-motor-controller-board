# Second reader: attack on the stop-board review

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

Read on 2026-12-23. Nothing was run. This page tries to refute each bug in [boards.md](boards.md) by reading the code again and redoing the sums. Stored results quoted here are **our simulation**. Everything else is code reading or a hand estimate.

## Verdict

**No reported bug is refuted outright. Ten of the twelve stand. Two (1 and 6) stand only in part, because the stated effect or the proposed repair is wrong.**

- **Do not repair bug 1 the way the first page suggests.** The layer test uses the same fault to "take the reset lead away". It would then stop every run before the real fault strikes.
- **Bug 6 should not move the healthy-work table.** By hand the published jobs stay just under the 20 A limit. The row that would move is a fault row.
- **We found five more faults** (A to E). A is proved by stored rows: after a cut the board blames a clamp that is doing its job.
- **Nothing here overturns 771 of 992.** That is a judgement from reading, not a new run.

Words: the **board** is the small watching computer. The **watcher** is its motion program, `studies/watcher/watcher.c`. The **rules** are its wire and current program, `studies/stopspec/walk.py`. The **branch** is the cable feeding a few drives. The **clamp** is a resistor switched across the branch when braking lifts its voltage. **IMON** is the current-monitor pin of the switch chip.

File names without a folder are in `independent/commercial/joint/outside/`. Stored rows are in `independent/commercial/joint/cases/results/level1-confirmation.json`.

## Each reported bug

| # | Claim | Verdict | Effect on published rows |
|---|---|---|---|
| 1 | Broken reset lead cannot be seen | **Upheld in part** | Right for an open lead. "0 of 16" is right for another break |
| 2 | Shorted clamp transistor seen too early | **Upheld** | 0.3 ms becomes about 20 ms for that break |
| 3 | Watcher's supply cut is thrown away | **Upheld**, "designed" unclear | Short-circuit row: cut up to 7 ms earlier |
| 4 | One flicker of the sensor counts as motion | **Upheld** | Mostly hidden, because the arm really falls |
| 5 | 0.5 A contactor limit is below the chip's error | **Upheld, stronger than stated** | None today. Matters for hardware |
| 6 | Reverse current is read with its sign | **Upheld in part** | Not healthy work. "Clamp dead while neighbours brake" |
| 7 | Dead or frozen processor sends a message | **Upheld** | "Watcher program frozen" |
| 8 | Watcher goes deaf after a planned stop | **Upheld** | Unknown, count should stay |
| 9 | Test question always at t = 1.000 s | **Upheld** | 13 of 16 is too good |
| 10 | "Limits far too large" only partly planted | **Upheld, repair incomplete** | See E |
| 11 | Short pulse gap makes the board think the brake closed | **Upheld** | None expected |
| 12 | 1 ms angle mismatch; zero-length step | **Upheld**, both small | None expected |

### 1. Broken reset lead: two different breaks share one name

- **The code reading is right.** `cases/play.py:50` hides the reset order from the drive. `boards.py:139` builds the reading from the board's own order.
- **But the fault list calls it "reset lead does nothing"** (`cases/faults.py:17`). An open 100 ohm resistor on the board also does that. Then the pull-up in the drive still reaches the reading, so the lead looks healthy.
- **The design page agrees.** `STOPBOARD.md` lists "reset resistor 100 ohm, open: weaker, next start". It lists the open lead as "weaker, at once".
- **So "noticed 0 of 16" is right for the resistor and wrong for the lead.** The label in the table is wrong, and one case is missing.
- **The simple repair does damage.** `cases/layers.py` plants `reset_broken` at 0.1 s to remove this layer. If the reading fell to 0 V, the board would close the brake at 0.1 s in every such run. The pairs with "reset lead broken" strike both faults together, so they would change meaning too.
- **Better repair:** keep `reset_broken` as "resistor open", rename it, and add a separate "lead open" fault.
- **Confidence:** high.

### 2. Shorted clamp transistor

- `supply.py:61` derives the gate from conduction, so it cannot tell a shorted transistor from a driven one.
- The project's own walk does tell them apart: `clamp transistor Q8` leaves `clamp_gate` low and only draws current.
- Sum redone: 37.8 V / 1 ohm = 37.8 A, over 20 A. 37.8 V x 37.8 A x 0.020 s = 28.6 J. At a 28.8 V battery it is 28.8 A, still over the limit.
- **Confidence:** high.

### 3. The watcher's cut

- `part.c:13` writes `o[4]`. No line of `boards.py` reads it. `seen()` starts at 5.
- Machine 0 redone: 37.8 / (0.2986 + 0.020) = 118.6 A, branch 35.4 V, 4.2 kW. The stored cut comes 11.0 ms after the reset. The watcher would ask at 4 to 5 ms. Difference 6 to 7 ms, 25 to 29 J. Agrees.
- **Unclear: whether it is a designed safeguard.** Rule 4 of `STOPBOARD.md` names motion and the reset lead, not remaining current. The comment in `watcher.c` does name it: a failed transistor.
- **One more trap for the repair.** `boards.py:114` hands the watcher `abs(amps)`. Braking current from a neighbour would count as "current still flowing". Neighbours that return 810 W at 37.8 V give 21.4 A, just over the limit of 0.25 x 85 = 21.25 A. The repair needs the sign, as well as the neighbours' share taken off.
- **Confidence:** high on the code.

### 4. Sensor flicker

- One step is 6.2832 / 4096 = 1.534 mrad. Over the 5 ms window that is 0.307 rad/s, twice the 0.15 limit. One reading is enough, because the cut is never taken back.
- Noise is 0.015 degree = 0.262 mrad, added before rounding (`sensors.py`). In the middle of a step the edge is 0.767 / 0.262 = 2.93 standard deviations away. Two sides give 0.34 %. In 200 readings that is 0.68 expected, chance 1 - e^-0.68 = 49 %. Agrees.
- **It rarely decides a stored row.** A freed arm gains 17.28 N.m / 0.31 kg m2 = 56 rad/s2, friction left out, and passes 0.15 rad/s in about 3 ms. (0.31 is 0.18 for the load plus 0.128 for the rotor through the gear.) So at 9 ms it really moves.
- **Confidence:** high on the sum, medium on "rarely".

### 5. Contactor limit

- 0.5 A x 0.25 mohm = 0.125 mV. The offset is -0.2 to +0.2 mV, so up to 0.8 A.
- **Stronger than the first page says:** the maker states that offset for 6 to 30 mV across the resistor, 24 to 120 A here ([TI SLUSEE5E](https://www.ti.com/lit/ds/symlink/tps4811-q1.pdf), electrical characteristics, V(OS_SET); maker's specification). Nothing in the lines we read promises an error at 0.125 mV.
- The rule also acts on a single reading, at any tick later than 1 ms after the cut. Noise therefore gets many tries.
- The "19 % of boards" rests on an even spread of offsets, which is an assumption.
- **Confidence:** high that 0.5 A is not supported.

### 6. Reverse current

- The sum is right for its inputs: 500 W and 650 W at 37.8 V give 30.4 A. But 650 W is the motor's limit, not what the published jobs return.
- **Fastest healthy lowering by hand** ("fast down", 1 rad in 0.3 s): about 5.2 to 5.8 rad/s while slowing at 32 to 46 rad/s2. Torque 17 + 0.31 x 32 to 46 = 27 to 31 N.m, so about 160 W at the joint. Copper takes about 25 W and friction about 20 W. Some 110 W comes back.
- With 500 W from the neighbours at the lowest "as built" battery, 31.5 V: (500 + 110) / 31.5 = **19.4 A, under the 20 A limit**. At 37.8 V it is 16.1 A.
- **So the healthy table should not move, though the margin is thin.**
- **What would move:** "clamp dead while neighbours brake". The battery takes the current there, up to 896 W / 37.9 V = 23.6 A for 150 ms. From the stored powers and voltages, about 4 to 6 of its 16 rows pass 20 A if the pin reads 0. The stored row says "nobody" acted.
- How IMON behaves with reverse current is **unverified**. We found no statement in the sheet's text.
- **Confidence:** medium.

### 7. Message from a dead processor

- Upheld. `message()` is silent for `power_lost` only, and the "processor silent" note sets `first`.
- Sum redone: with the message 0.030 + 0.258 - 0.092 = 0.196 rad. Without it 0.288 rad. Difference 0.092 rad, 37 mm at 0.4 m.
- That is how far the *plan* runs on. The brake starts to grip about 30 ms after the freeze, so the *arm* moves less than 37 mm extra.
- **Confidence:** high on the code, low on the millimetres.

### 8. Deaf after a planned stop

- Upheld. `stop()` raises `kind` and writes the new reason to `later`. `why` never changes. `boards.py:120` tests `why` only.
- **It is wider than planned stops.** The test needs only a closed brake and `s.kind == 0`. A brake closed by a quiet health wire makes the watcher just as deaf.
- **Confidence:** high on the code. No stored row was found that proves it happened.

### 9. The question once a second

- Upheld. The stored times add up: 0.6206 + 0.3794, 0.968 + 0.032 and 0.5891 + 0.4109 all give 1.000 s.
- The three misses struck at 0.5464, 0.5367 and 1.148 s. Their waits would be 454, 463 and 852 ms, all over the 450 ms watched.
- An even spread gives 0.45 x 16 = 7.2 of 16. Agrees.
- **Confidence:** high.

### 10, 11, 12

- **10:** `self.lim['track']` stays 0.10, so the 0.05 rad test survives. `notice_wrong_ms` feeds a rule that needs a reset order and no reset at once, so it never acts. The proposed checksum is not enough, see E.
- **11:** `boards.py:86` sets `s.closed` and leaves the brake order. Line 130 then ignores a planned stop. The shortest drawn timer is 0.17 ms and the longest healthy gap quoted is 0.103 ms, so it should not occur in healthy work.
- **12:** 5.2 rad/s x 1 ms = 5.2 mrad, 8 % of 65 mrad. The zero-length step needs an event within 5 ns of a step boundary. Strike times are rounded to 100 ns, so none should be hit.

### Its scoring note and hidden assumptions

- **The 50 ms credit is real.** `play.py` compares with a healthy stop at `s.t + ask`, and `ASK = .05`. 6 rad/s x 0.05 s x 0.4 m = 120 mm.
- **"The clamp may look guilty" deserves a number.** The turn-off level is spread evenly over 39.4 to 40.2 V, and the reading error has a standard deviation of 0.3 % = 0.118 V. About 1.6 % of boards then read a proper turn-off as under 39.3 V. The small dip below turn-off adds to that. It needs the clamp to work at all, so not in healthy work with a willing battery.

## What the first reader missed

### A. After a cut, the board accuses a clamp that works properly

- **Where:** `boards.py:138` replaces the branch voltage by 0 V after a cut, unless current leaves the battery. That was done for the contactor rule. The clamp rule reads the same number (`walk.py`: gate on and voltage under 39.3 V).
- **What happens:** the branch is cut, a neighbour brakes, the voltage rises, and the clamp switches on as it should. The board reads "gate on, 0 V" and logs "clamp on without cause".
- **Proof in stored rows.** "Battery lost", machine 1, state "neighbours brake": supply cut at 39.0 ms, "clamp on without cause" at 219.0 ms. That is t = 0.9045 s, and that neighbour brakes from 0.900 s. The highest voltage was 40.97 V, a normal clamp level. "Battery lost" machine 7, "short circuit" machine 1 and "branch switch stuck closed" machine 1 show the same late line.
- **Effect:** a false entry in the log, after the joint has already stopped. It can also order a reset where only the brake was closed. No stop count moves.
- **Repair:** give the contactor rule its own reading and leave the voltage alone.
- **Confidence:** high.

### B. The clamp's current rule forgets that the clamp may be right

- **Where:** `walk.py`, `lasts('extra', extra_A > 20 A, 20 ms)`. Unlike the gate half of the rule, it has no voltage condition.
- **What it means:** the battery refuses charge, neighbours brake, and the clamp burns the energy. That current is "unexplained" by design. By hand 20 A x 40.3 V = 806 W. More than that for 20 ms, and the board resets a healthy joint.
- **Why the simulation does not show it.** "Battery refuses while neighbours brake" goes up to 889 W for 150 ms, 22 A on average, yet nobody acted. The clamp switches on and off about every 0.24 ms. While it is off, the model's unexplained current is only about 11 A, so the 20 ms count starts again.
- **Real hardware differs:** a filtered IMON reading shows the average, 22 A. Then the rule can act.
- **Repair:** count the 20 ms only while the branch is below the clamp's turn-off level.
- **Confidence:** high on the missing condition, medium on the effect.

### C. The board never sees that a reset failed

- **Where:** `boards.py:139` gives 0 V whenever the board *orders* a reset. The rule "reset lead did not go low: cut the branch" (`walk.py`, `reset_V > .99`) can therefore never act. It is half of rule 4 in `STOPBOARD.md`.
- **With an open resistor** the lead stays near 2.9 V. The design would cut 4 ms after the reset. The model waits at least 9 ms and needs motion.
- **Together with bug 1:** the modelled lead reads healthy before the order, like an open resistor. After the order it reads 0 V, like an open lead. **No single break does both.**
- **Published result that moves:** the backup table in `VIRTUALJOINT.md`, "reset lead ... without it 30 ms". By hand up to 5 ms earlier.
- **Confidence:** high on the code, medium on the 5 ms.

### D. The neighbour's "reported" current contains its capacitor

- **Where:** `supply.py:61` returns `neigh_a`, the current in the neighbour's supply lead (`part.c:31`). That includes the charging of its 1.2 mF capacitor.
- **A real drive reports the power of its bridge.** It does not know the capacitor current. The first page calls this reading "exact and at once", which is true for the wrong quantity.
- **By hand:** when the clamp switches on, half of the missing current comes from each capacitor, about 9 A here. A real board would see that as unexplained for a moment. It is far shorter than 20 ms, so alone it does no harm.
- **Confidence:** high on the code, high that the effect is small.

### E. The checksum does not cover the motion limits

- **Where:** `walk.py`, `STORED`. It holds 13 numbers: pulse, brake, reset-lead and clamp limits and delays.
- **Not in it:** `track`, `fast`, `over`, `cross`, `volts` and `amps`. Those live in `LIMITS` of `boards.py`, and they are what the fault "limits far too large" spoils.
- **So "a checksum finds all 26 wrong numbers" is true only for the 13 numbers of the wire rules.** In the planted fault the checksum would fire only because `notice_wrong_ms` is spoiled as well.
- **Repair:** one checksum over both tables, in the design page and in the model.
- **Confidence:** high.

## Ranked list: what is worth fixing

| Rank | Bug | Why here | Size of change |
|---:|---|---|---|
| 1 | 5: contactor limit of 0.5 A | On hardware it can switch off the whole robot after a good cut | One number, in design and model |
| 2 | 1 + C: reset lead readings | Two published statements describe a break that cannot exist, and half of rule 4 is never tried | Two faults instead of one, and a true reading |
| 3 | 9: question at a fixed moment | 13 of 16 should be about 7 | One random start |
| 4 | E + 10: checksum misses the motion limits | A hole in the design, not only in the model | One table |
| 5 | B: clamp current rule lacks a voltage condition | Can reset a healthy joint while others brake | One condition |
| 6 | 3: watcher's cut ignored | Shorts burn 25 to 57 J longer. Needs sign and neighbours handled first | Small, but easy to get wrong |
| 7 | 4: flicker counts as motion | Blocks any later attempt to avoid needless cuts | Longer window |
| 8 | 2: shorted clamp transistor | Published notice time is 60 times too quick | One more fault |
| 9 | 8: deaf after the brake closed | Hides strong evidence for up to 45 ms | Export `later` |
| 10 | 7: message from a frozen processor | Flatters one row | One condition |
| 11 | A: false clamp entry after a cut | Wrong log, proved | One variable |
| 12 | 6: reverse current | First measure the pin | Hardware check |
| 13 | 11, 12, D | Traps for later, no known effect | Small |

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**1. Two reset breaks.** Question: what does the board do for an open lead and for an open resistor? Why: the published row mixes them. Method: two faults on one resting joint, then a drive that ignores "off". By hand: open lead noticed within 0.55 ms. Open resistor silent, then a cut 4 to 4.5 ms after the reset. Would change our minds: a cut later than 6 ms. Load: light. Priority: high.

**2. Clamp at work, filtered reading.** Question: does the 20 A rule stop healthy joints? Why: several legs may brake at once. Method: battery refuses, neighbours return 700 and 900 W for 150 ms, current averaged over 1 ms. By hand: 700 W gives 17.4 A and no stop. 900 W gives 22.3 A and a reset after 20 to 21 ms. Would change our minds: no reset at 900 W. Load: light. Priority: high.

**3. Voltage after a cut.** Question: does the false entry vanish when the contactor rule has its own reading? Why: bug A. Method: repeat "battery lost" on machine 1. By hand: no line at 219 ms, contactor still in. Would change our minds: the line stays. Load: light. Priority: medium.

**4. IMON near zero and backwards.** Question: what does the pin show at 0 A, with the switch off, and at -10 A? Why: bugs 5 and 6 rest on it. Method: current-limited bench supply, no motor and no joint attached. By hand: up to 0.8 A of false reading at 0 A. The reverse reading is unknown. Would change our minds: under 0.2 A on several chips. Load: hardware. Priority: high, before the board is drawn.

## Limits of this review

- Read in full: `boards.py`, `part.c`, `supply.py`, `watcher.c`, and `rules()` in `walk.py`. Read in part: `core.py`, `host.py`, `play.py`, `scoring.py`, `sensors.py`, `data.py` and the stored rows.
- The regeneration sum in bug 6 leaves out gear play and controller ripple. A run could still find a short peak over 20 A, but the rule needs 20 ms.
- The datasheet was read as extracted text. Figures were not looked at.
