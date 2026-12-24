# How the supply-cutting board, its clamp and its fuse fail

**Hardware checks and bench steps on this page are proposals. None is an approved procedure.**

**The 97 simulated faults cover the clean breaks. They miss the half-broken ones, and those are the ones that burn.** A part that is fully open or fully shorted is mostly on the list. A cable that leaks 10 A, or a switch that is only half on, is not. By hand, nothing in today's design notices either of them.

**Two results in the model look better than the design deserves:**

- A "stuck" branch switch in the model still opens on a short circuit. A welded transistor would not.
- A shorted clamp transistor is seen in 0.3 ms, because the model shows the board a gate signal that a shorted transistor would not give. The real path is the 20 ms current check.

**What to do first:** correct those two points in the model, then add a slow short of 2 to 10 Ω.

Written 2026-12-23. Reading and hand sums only. **Nothing was built, run or measured.** Project numbers are our simulation or estimates. The ranking is our judgement: we found no published failure rate for a robot supply board.

## Terms

- **Branch:** one supply cable that feeds a few drives. Here: two heavy joints, 2.4 mF of drive capacitors.
- **Q7:** the branch switch, four transistors side by side. **U9:** its driver chip. **Shunt:** the small resistor that measures branch current.
- **Clamp:** transistor Q8 and a 1 Ω resistor that burn returned braking energy above 40.8 V.
- **Backup diodes:** surge parts at each drive. They conduct when the clamp does not hold the voltage.
- **Precharge:** filling the capacitors slowly through 15 Ω before Q7 closes. **Q9** switches it.
- **Hidden:** nobody notices while the robot runs.

## How each part fails

"Covered" names the simulated fault in `independent/commercial/joint/cases/faults.py`. Times marked *sim* are the middle values of 16 machines in `level1-confirmation.md`.

| Failure | How it starts | Who notices today, how fast | What the arm or robot does | Covered? |
|---|---|---|---|---|
| Q7 stuck on | A transistor shorts, or U9 stays high (13% of chip failures, S1) | Hidden until a cut is needed. Then the board drops the main contactor if over 0.5 A still flows | Nothing at first. Later the whole robot loses supply, not one branch | Partly: "branch switch stuck closed". In the model it still trips on a short |
| Q7 opens by itself | U9 stuck low (40% of chip failures, S1), false trip, broken gate wire | Board, when the branch falls under 20 V. By hand about 60 ms while holding | Two joints brake. The hand sinks a few mm at most | Nearly: "battery lost", *sim* 27 ms. That fault also blocks returned current; an open Q7 does not |
| **Q7 half on** | Weak gate voltage, one bad solder joint | **Nobody** | Works, while Q7 overheats. It may then fail shorted or open | **No.** "Battery sags" has the voltage, not the heat |
| Q7 dies while opening a short | Voltage spike, or slow turn-off (S2) | Fuse, then contactor | Whole branch lost, perhaps the whole robot | **No** |
| U9 switches on again by itself | Its default without a latch resistor ([switch failures](../switch/failures.md), finding 8) | Nobody: the board still orders "on" | Supply returns every 0.5 s into the fault | **No** |
| Q9 stuck on | Transistor shorts, or the program forgets it after a trip | Next start | A cut leaves up to 24 W flowing | **No.** Precharge is not in the model |
| Hard short on the branch | Chafed cable, dead drive, shorted backup diode (S3) | Q7, microseconds | Both joints brake | Yes: 0.02 to 0.5 Ω. *Sim* 2.3 ms, 16 of 16 stopped |
| **Slow short, 2 to 10 Ω** | Dirt, water, damaged insulation, a failing capacitor | **Nobody** | Works, while 140 to 700 W heats one spot | **No** |
| Short between fuse and Q7 | Same, on the wrong side of the switch | Fuse only | Supply of the whole robot dips | **No** |
| Clamp dead: resistor, wire, Q8 or comparator | Overheated resistor, shaken-off wire | Next start. Hidden until then | Nothing while the battery takes charge | Yes, alone and with "battery refuses" |
| Clamp shorted | Q8 shorts. It has burned a cabinet elsewhere (S4) | Current check, 20 ms | Both joints brake and reset, branch cut | Yes, but found too quickly in the model |
| **Clamp threshold wrong** | Drifted reference or divider | **Not even the start test.** It switches the clamp by order and never checks the threshold | Too high: a dead clamp. Too low: false stops | **No** |
| Clamp resistor opens during a stop | Too few joules (S5) | Drive or board, at 45.8 to 47.8 V | Drives let go, brakes catch | Partly: the clamp is dead from the start, never halfway |
| Backup diodes open or missing | Assembly, earlier overload | Nobody. No test exists | Nothing, until the clamp is dead too | **No.** `supply.py` can do it (`diodes_missing`). The list never asks |
| Fuse opens too early | Repeated pulses (S6), loose clip | Board, as "branch voltage lost" | As "battery lost" | Yes: "battery lost" |
| Fuse too slow, or wrong size fitted | Wrong spare part | Nobody | Nothing, until Q7 is stuck and a short comes | **No** |
| Board reads current or voltage wrong | Drift, noise, cracked shunt joint | Nobody, or a false stop | Healthy branch cut, or a real fault missed | **No** |
| Contactor welded | Closing onto empty capacitors (S7) | Start test, if it reads the voltage after the drop | Last way to cut is gone | **No** |

**In a 24-joint robot the same failure costs more.** One lost branch in a leg brakes healthy joints too. With two branches per leg and a foot in the air, 9 of 39 simulated robots fell. When every brake closed while stepping, 45 of 76 fell ([ROBOTSTOP](../../topics/ROBOTSTOP.md)).

## The failures our list misses, worst first

### 1. A slow short: 2 to 10 Ω across the branch

- **Why it ranks first:** it can start a fire, and every guard we have is set above it.
- **By hand, full battery:** 37.8 V ÷ 10 Ω = 3.8 A, 143 W. 37.8 ÷ 2 = 18.9 A, 714 W.
- **The guards:** the board's "unexplained current" rule starts at 20 A, its overcurrent limit is 85 A, Q7 trips at 140 to 180 A, and the fuse is 60 A.
- **Simulated fault:** the existing `short`, value drawn from 2 to 10 Ω. No new code.
- **Expected:** 0 of 16 stopped. The edge is 37.8 ÷ 20 = **1.9 Ω**. At 1.5 Ω (25 A) the board stops after 20 ms.
- **Cure to test:** a second, slower rule, for example 3 A for 1 s. The false-stop rate is unknown, because the drives' power reports have an unmeasured error.
- **Confidence:** high that no rule fires, since the limits are in `boards.py` and `limits.json`. Low on how often it happens.

### 2. Q7 half on

- **By hand, 1 Ω in the switch, 300 W drawn:** the branch settles at 26.5 V and 11.3 A. Check: 26.5 × 11.3 = 299 W, and the drop is 11.3 V. **Q7 burns 11.3² × 1 = 128 W.**
- **Worst case:** 37.8² ÷ (4 × 1 Ω) = 357 W in the switch, at 18.9 V.
- **Why nobody notices:** the "voltage lost" rule waits for less than 20 V.
- **Simulated fault:** new kind `switch_ohm`, 0.3 to 3 Ω in series, with its heat added up. Use a job that draws 300 W.
- **Expected:** not stopped at 1 Ω and 300 W. Over 60 J in Q7 within 0.5 s.
- **Cheap cure:** the start test already pulses the clamp for 1 ms. Read the branch voltage in that pulse. By hand a 1 Ω switch lets it fall to 18.9 + 18.9 × e^(–1 ms ÷ 1.2 ms) = **27 V**. A healthy one stays near 37 V. This finds it only at start.
- **Confidence:** medium. The sum is simple. How often a gate ends up half on is unknown.

### 3. A short that Q7 cannot open

- **Model fault, from the code:** in `part.c` line 21 a trip opens the path even when `switch_stuck` is set. So the pair "short plus stuck switch" cannot be tested today, and the list does not contain it.
- **By hand, 0.1 Ω short, 20 mΩ battery:** 315 A. Notice 2 ms, cut order 4 ms, check 1 ms, contactor 12 ms: about **19 ms**. A JJN-60 needs about 40 ms at 300 A ([fuses](../battery/fuses.md)). The contactor wins, and the whole robot goes dark.
- **By hand, 0.02 Ω:** 945 A. The fuse melts in 1,600 A²s ÷ 945² = **1.8 ms**, arcing not counted.
- **Meanwhile the shared supply falls** to 945 × 0.02 = 18.9 V. That is under every board's 20 V rule, which has no waiting time. **All brakes in the robot close.** This needs a short below about 22 mΩ.
- **Simulated fault:** let `switch_stuck` ignore the trip, add a fuse that opens at 1,600 A²s, and pair it with `short` 0.02 to 0.5 Ω. For the other branches, use `sag` to 19 V for 2 ms.
- **Expected:** fuse first below roughly 0.09 Ω (about 350 A), contactor first above. In the `sag` run every joint brakes although its own branch is healthy.
- **Cure to test:** make the 20 V rule wait 3 ms. The drives keep running at 18.9 V.
- **Confidence:** high for the code, medium for the times.

### 4. A shorted Q8, without the gift

- **The gift:** `supply.py` reports the clamp as "gate on" whenever it conducts. The board then stops in *sim* 0.3 ms. A shorted Q8 has its gate off, so only the 20 ms rule is left.
- **Simulated fault:** `clamp_stuck` with the gate signal hidden. Run it alone and with Q7 stuck.
- **Expected alone:** 20 ms + 4 ms to the cut = 24 ms. 1,429 W × 24 ms = **34 J**.
- **Expected with Q7 stuck:** 13 ms more, so 37 ms and **53 J**, and the contactor stops the whole robot.
- **What that means for the part:** a resistor good for 17.4 J dies in both. One read at about 360 J survives both ([clamp](../battery/clamp.md)).
- **If the contactor is welded too,** nothing stops it. The 60 A fuse carries 37.8 A for ever.
- **Confidence:** high for the code, medium for the joules.

### 5. A clamp threshold that has moved

- **Simulated fault:** new kind `clamp_level`, –4 to +10 V, with "battery refuses while neighbours brake".
- **Expected:**

| Shift | Threshold | Result by hand |
|---:|---:|---|
| –3.5 V | 37.3 V | On at once with a full pack. Joint stopped within 1 ms, every time |
| –2 V | 38.8 V | False stop as soon as braking lifts the branch to 38.8 V. The board expects no clamp current below 39.3 V. With a refusing battery: every time |
| +3 V | 43.8 V | Still holds, with 4 V to spare to the drive's 47.8 V limit |
| +7 V or more | 47.8 V | Same as a dead clamp |

- **Cure:** at start, feed a test voltage into the comparator's divider and check where it switches.
- **Confidence:** medium. A large drift is unlikely. A wrong resistor at assembly is not.

### 6. The resistor opens in the middle of a stop

- **Why it matters in a robot:** the clamp with the lowest threshold works first and takes up to 154 J. When it opens, the next one takes over.
- **By hand, one branch alone, battery refusing, 600 W returned:** from 40.8 to 47.8 V takes ½ × 2.4 mF × (47.8² – 40.8²) ÷ 600 W = 0.74 J ÷ 600 W = **1.2 ms**. The drive then switches itself off.
- **Simulated fault:** "battery refuses while neighbours brake", then `clamp_dead` 20 ms later. The neighbour must also stop at 47.8 V, or the model pumps for ever.
- **Expected:** drive off about 1 ms after the resistor opens, brake 24 to 32 ms later. Highest voltage under 54 V with the diodes.
- **Confidence:** medium.

### 7. Q7 opens by itself

- **Why it ranks low:** "battery lost" is close, and it stopped 16 of 16.
- **By hand while holding, 9 W in the motor and 12 W for the neighbour:** 1.2 mF × (37.8² – 20²) = 1.23 J, so 1.23 ÷ 21 = **59 ms** until the board notices. Another 0.36 J, 17 ms, reaches the drive's 10 V minimum. The brake needs 24 to 32 ms.
- **So nobody holds the joint for 7 to 15 ms.** Free fall in 15 ms is 1.1 mm.
- **Simulated fault:** `switch_open`: Q7 off, contactor closed, board not told.
- **Expected:** like "battery lost", but a falling load can push current back through Q7's own diode.
- **Cure:** compare the voltage before and after Q7, or read the driver's fault pin. That saves most of the 59 ms.

### 8. The rest, in order

| Miss | Simulated fault | Expected by hand |
|---|---|---|
| Board's current reading is off | `amps_offset`, ±30 A | +20 A or more: healthy branch stopped after 20 ms. –18 A or lower: a shorted clamp reads under 20 A and is **never** found |
| U9 retries by itself | After a trip, close again every 0.5 s with the short still there | One new trip each 0.5 s. With the latch resistor: one trip in all |
| Q9 stuck on | 15 Ω past Q7, with "frozen, own watchdog dead, reset lead broken" | The cut fails. Drawing 9 to 13 W, the branch stays at 32 to 34 V and 0.3 to 0.4 A. That is under the board's 0.5 A check, so the contactor stays closed. At most 24 W reach the motor, and the brake holds |
| Backup diodes missing | `diodes_missing` with "neighbours brake, battery refuses, clamp dead" | 47.8 V after 1.0 J ÷ 600 W = 1.7 ms. If the neighbour did not stop, 54 V after 3.0 ms |

## Findings from sources

| # | Claim, value and conditions | Source | Type, confidence |
|---|---|---|---|
| S1 | Q7's driver chip: gate stuck low 40%, stuck high 13%, out of specification 33% of chip failures. 3 failures in a billion hours for the chip, 6 for its package. Misuse and overstress count as zero | [TI SFFS364](https://www.ti.com/lit/pdf/SFFS364), tables 2-1 and 3-1 | Maker's estimate. High as a quote, low as a forecast for a home-made board |
| S2 | In battery packs, the high-side switch is often damaged when it opens a short in development tests. Two causes: a voltage spike, and a gate that empties slowly because the output goes negative | [TI SLUAB39](https://www.ti.com/lit/pdf/sluab39), January 2026, abstract and sections 2 and 3.2 | Maker's report, no counts. High for the mechanism, medium for our circuit, which uses another chip |
| S3 | Surge diodes without bond wires often fail as a short, after too much voltage or too much current. Wired types can also fail open | [ROHM, What are TVS diodes](https://fscdn.rohm.com/en/products/databook/applinote/discrete/diodes/what_are_tvs_diodes_an-e.pdf), p. 3 | Maker's statement. Medium: we did not check how the SMCJ part is built |
| S4 | A shorted brake transistor fed its resistors without pause and burned an elevator cabinet. 16 drives came back with a failed transistor of the same kind. Cause: air pockets under the chip | [Technical Safety BC, II-1447197-2022](https://assets.contentstack.io/v3/assets/bltdec2ded849740f4d/blt4854c9ff25dcabff/646e95f15d71fc0afc3cd33a/II-1447197-2022-(30043).pdf) | Accident investigation. High that it happens, low for how often in our 100 V part |
| S5 | Industrial drives have separate fault codes for a missing resistor (7181), a shorted resistor (7184) and a shorted chopper transistor (7191) | [ABB ACS560 manual, fault table](https://www.manualslib.com/manual/2367539/Abb-Acs560.html?page=113) | Maker's manual, through a page summary. Medium. It shows that makers expect all three |
| S6 | A fuse should see at most 22% of its melting energy per pulse for 100,000 pulses, and 48% for 100 pulses, with 10 s between pulses | [Littelfuse design guide](https://info.littelfuse.com/hubfs/Fuseology%20Design%20Guide.pdf), PDF p. 5 | Maker's rule for its own small fuses. Medium. Our heavy burst uses about 10% ([SHORT](../../topics/SHORT.md)), so ageing is not the first worry. Eaton's figure for the JJN is unverified |
| S7 | Welding is a main cause of contactor failure. A precharge cut off after two time constants gave 610 A in the maker's example | [TDK contactor note](https://www.tdk-electronics.tdk.com/download/3271302/ea1a98b84df0f5f1ecdcc8929de55e53/high-voltage-contactors-an.pdf), p. 3 | Maker's calculation at high voltage. Medium for us |
| S8 | A maker of robot supply boards dropped a hot-swap chip partly because its current reading was wrong by several amperes at a 100 A scale | [Maker's blog, part 4](https://blog-575.pages.dev/2021/04/07/failed-power_dist-r4-designs-part-4), a mirror | Vendor's own report, through a page summary. Medium. It supports the wrong-reading fault |

**Affected project files:** `joint/cases/faults.py`, `joint/outside/supply.py`, `joint/outside/part.c`, `joint/outside/boards.py`, `topics/STOPBOARD.md` (start test, 20 V rule, latch resistor), `topics/VIRTUALJOINT.md` (rows "clamp stuck on" and "branch switch stuck closed").

## Experiment cards

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| Does anything see a slow short? | Fire | `short` at 1.5, 2, 5, 10 Ω, 16 machines each | 16, 0, 0, 0 stopped | Any stop at 2 Ω or more | light, 1 |
| What does a truly stuck Q7 do in a short? | Last way out | Fix the trip, add the fuse, 0.02 to 0.5 Ω | Fuse 1.8 ms at 0.02 Ω, contactor 19 ms at 0.1 Ω | Over 30 ms anywhere | light, 1 |
| How late is a shorted Q8 found without the gate signal? | Sets the resistor's joules | Hide the signal, rerun | 24 ms, 34 J | Over 100 J | light, 1 |
| Does one hard short brake the whole robot? | Falls | `sag` to 19 V for 0.3, 1, 2 and 5 ms on a healthy branch | Brakes at 1 ms and longer | No brake at 2 ms | light, 2 |
| Would a 3 A, 1 s rule stop healthy work? | Cure for failure 1 | Replay stored healthy runs with report errors of 0 to 5 A | None at 0 to 2 A, many above 3 A | False stops already at 1 A | light, 2 |
| How large is the error of the drives' power reports? | Decides that rule | One drive on a limited bench supply, motor unloaded and shielded, compared with a meter | Unknown | Error over 3 A | hardware, 3 |

## What this does not show

- **No rates.** The order is judgement. Searches for published shares of short and open failures in transistors, and for robot supply-board failures, gave no usable table. The handbook that should hold one (MIL-HDBK-338B) did not load.
- **How a half-on Q7 ends.** We did not work out how fast it overheats.
- **Arcs.** A loose contact that arcs is not a fixed resistance. Part 10 covers connectors and cables.
- **Two boards failing from one cause,** such as water or a wrong batch of parts.
- **The proposed faults were not run.** Every "expected" is a hand sum with a 20 mΩ battery, which is itself an estimate.
