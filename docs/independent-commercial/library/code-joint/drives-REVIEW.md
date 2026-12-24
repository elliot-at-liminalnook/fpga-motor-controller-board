# Attack on `drives.md`: do the four bugs hold?

## Verdict

**All four bugs are real in the code. Two of the first reader's conclusions are not safe.**

1. Repairing bug 1 alone lifts "699 within 25 mm" to about 700. Repairing bug 2 as well can lower it by **up to about 45 runs**. The first reader looked for that effect only in the top-speed table.
2. The corrected distance for the crash on machine 11 is nearer **16 mm** than 18 mm. After both repairs it is about 26 mm, so it does not come back under the line.

Bug 2 is the one to repair first, because it moves the yardstick of every "beyond a healthy stop" number.

How this was checked: by reading the code, by hand sums, and by looking up rows in result files that already existed. **Nothing was run.** Every distance is from our simulation or a hand estimate, not from hardware.

Words: **feed-forward** is torque that the robot computer adds to an order because it can work it out beforehand. The **health wire** is a line the drive toggles while its program runs well. **Beyond a healthy stop** is how much further the hand goes than in a planned stop of the same machine at the same moment.

Paths are relative to `independent/commercial/joint/` unless they start with another folder.

## The four reported bugs

| # | Claim | Judgement | What changes in the first report |
|---|---|---|---|
| 1 | A reset or crashed drive still runs its program | **Upheld**, high confidence | Corrected distance, extent, and one misread time stamp |
| 2 | The slow-down after a stop sends no torque for slowing | **Upheld** as code, medium that it is a mistake | The effect reaches the random-moment table too |
| 3 | `supply_cut` is accepted and undone | **Upheld**, high | Nothing |
| 4 | The older drive falls silent when its stop wire opens | **Upheld**, high | Its repair must not be mixed with that of bug 1 |

### Bug 1: upheld

**The code path holds.** I tried to find a place that stops the program and found none.

- `jc_reset` calls `stop_gates`, which only sets a time for the transistors to switch off (`core.cpp:19`, `studies/capstone/joint.hpp:72`).
- `control()` skips the program for `hang` and `dead_mcu` only (`joint.hpp:78`). `gate_stop` is not in that test.
- The health wire of `ImageDrive` counts level changes made by the program (`image/shim/wires.h`, `image/level1.py:47-48`). It never looks at `is_reset`.

**The recorded rows agree** (`cases/results/level1-confirmation.json`). After the crash on machine 15 the board itself logged "drive silent on the bus, pulses present" at 11.9 ms. A crashed chip gives no pulses.

**The false error entry is systematic.** In "stop wire stuck at run", 16 of 16 rows show "error 75" right after the reset. In the whole file, 31 rows have a reset followed directly by "drive error check". In the top-speed file it is 6. The column "First" is not touched. The column "Acted at all" is too high.

**One detail was misread.** The 96.65 ms beside "error 75" is not when the error came. `scoring.py:55-60` looks up to 6 ms ahead for a code and then stamps it with the moment the transistors went off. The conclusion stays the same.

**The corrected distance is nearer 16 mm.** Machine 11, lowering at 2.97 rad/s:

- The brake gripped 31.45 - 27.45 = 4.0 ms later than after a stopped clock.
- The fall gains about 50 rad/s² (17.28 x cos 0.37 / 0.308, less some friction). Speed is about 4.34 rad/s at 27.4 ms and 4.54 rad/s at 31.4 ms.
- Extra way before the grip: 4.44 x 4.0 ms = 17.8 mrad = 7.1 mm.
- The first reader left out the longer slide under the brake: (4.54² - 4.34²) / (2 x 143 to 289 rad/s²) = 3 to 6 mrad = 1.2 to 2.5 mm.
- Together 8 to 10 mm. 25.2 - 9 = **about 16 mm**.
- Check: on the same machine at the same moment, "clock stopped" gave 13.95 mm and "program frozen" 17.49 mm. The answer should lie near these two, and it does.

### Bug 2: upheld, and wider than reported

**The code does it.** `host.py:40` ends in `0.`, and `host.py:41` multiplies the inertia by that zero. Line 20 does send the acceleration during normal motion.

**I tried three ways to refute it. All failed.**

- *The drive might add the torque itself.* No. The adapter switches off the drive's own path shaping for these orders (`adapters/moteus/adapter.cc:176,182-183`).
- *The drive might not have the torque.* It has. 17.3 + 30.8 = 48 N.m needs 48 / 15 / 0.083 = 39 A of 60 A.
- *The sum might be wrong.* I repeated it: natural speed 36 rad/s, damping 0.7, 26 ms, so the joint reaches 27 % of 77 mrad = 21 mrad and is 1.25 rad/s too fast. Same numbers.

**13 mm is a cautious figure.** The sum treats the gear as rigid. The link also swings on after the motor stops, and it swings further when it is faster. Against that, about 3 N.m of gear friction helps the slow-down.

**What the first reader missed: the headline number moves.** He says the top-speed table is hit hardest. That is true per run. But machines 11 and 14 were also lowering fast at their "random" moment (2.97 and 3.45 rad/s), and nearly every fault was played on them.

| | Machine 11 | Machine 14 |
|---|---:|---:|
| Extra lag that the torque would remove, mm | 8 | 8 |
| Shorter slide under the brake, mm | 2 | 3 |
| Healthy stop gets shorter by about, mm | **10** | **11** |
| "Program frozen", beyond, today, mm | 17.5 | 14.5 |
| The same after the repair, mm | about 27 | about 25 |
| Stopped runs that lie less than that below the 25 mm line | 26 | 19 |

- So up to 26 + 19 = **45 of the 699** runs could cross the line. That is an upper estimate. Many of the 19 end within 1 mm of it, and faults where the drive goes on working shift less.
- The robot computer slows the joint only in the planned stop and while a drive still obeys. Joints that hold still do not change.

**It also makes upward faults look free.** Struck while moving up fast, a frozen or crashed drive scores exactly 0 mm beyond a healthy stop (machines 1, 9 and 10). Part of that is the long yardstick. Hand example, up at 4.69 rad/s, nominal brake:

- Let go: 28 ms at -56 rad/s² gives 109 mrad, then 3.1 rad/s under brake and load (250 rad/s²) gives 19 mrad. Sum 128 mrad = 51 mm.
- Healthy stop as coded: 120 + 19 = 139 mrad = 56 mm. So "beyond" is 0.
- Healthy stop with the torque: 99 + 7 = 106 mrad = 42 mm. So "beyond" is about 9 mm.

That is still far under 25 mm, so no count changes.

### Bug 3: upheld

`twin.cpp:32` opens the supply. The next `jc_advance` overwrites it from the lead input (`core.cpp:25`), before any time passes. `core.py:73` leaves the lead at its default, true. No fault in `cases/faults.py` uses `supply_cut`, so nothing published moves. Raising `KeyError` is the smaller repair.

### Bug 4: upheld

`drives.py:66` uses the same `jc_reset`, so `lives` is false (`core.cpp:27`) and `report()` returns nothing. `ImageDrive` avoids it by setting `is_stopped` first. Only the 16 "voltage that the program believes" runs use the older drive.

## What the first reader missed

### A. One function does two jobs that need opposite repairs

`stop_gates` serves the reset, the crash, the 200 µs guard, `gate_off` and the older drive's stop wire. A reset must stop the program. An open stop wire must not. If somebody repairs bug 1 inside `stop_gates`, bug 4 becomes permanent. **Repair the reset path only**, for example by stopping the program when the reset takes effect, and leave `stop_gates` alone. Confidence: high (code reading).

### B. The robot computer starts slowing 2 to 4 ms after the stop, not 2 ms

It learns of the stop after 2 ms (`host.py:27`), but sends only on its 2 ms grid (`host.py:31`). The new order then needs 0.3 ms. The drive hears between 2.3 and 4.3 ms after the stop. That is realistic for a real computer, but the page should say so.

The two top-speed tables sit exactly on the edge. Stops at 0.75 s and 0.70 s put "stop + 2 ms" on a grid point. Line 27 compares without a tolerance, while line 31 allows 1e-9 s. If rounding falls the wrong way, the slow-down begins one whole order later.

- Hand size: 2 ms x 100 rad/s² = 0.2 rad/s for about 26 ms = 5 mrad = 2 mm on the healthy stop.
- **Unclear** whether it happens: the rounding was not worked out. Another review in this folder (`predict.md`) reports the same line.

### C. The repair of bug 2 sends power back to the supply

With the torque added, a joint at 5.9 rad/s brakes with 48 N.m x 5.9 = 283 W. Copper takes about 1.5 x 39² x 0.030 = 68 W. Roughly **200 W per joint** flows back at the start of the slow-down. As coded it starts at 17.3 x 5.9 = 102 W before losses. Tables with a planned stop and a dead clamp, and the three-joint run `leg.py`, may show higher voltages after the repair. They must be replayed too. Confidence: medium (hand sum, nominal machine).

### D. The locked prediction depends on both files

`predict.py` stores a checksum of the program files and predicts "planned stop" (middle 65 mm) and "frozen beyond" (middle 32 mm). Bug 2 shifts both by roughly the 13 mm above, in opposite directions. The old prediction must stay. The repaired program needs a **new prediction with a new name**, made before anything is measured. Confidence: high.

## What I checked and could not break

- Units, gear side and the sign of the load.
- The slow-down path in position and speed, for both directions.
- Steps of a move: no job starts a move before the last one ended, so the plan has no jumps.
- The limit codes 96 to 106 match the maker's list (`vendor/moteus/fw/error.h`).
- The reset time 11.28 µs matches `studies/stopspec/limits.json`. That file gives a range up to 27.67 µs. Both are inside one 50 µs step.
- "Drive dead at start" is not spoiled by bug 1. All 16 rows say the health wire never started.
- The sag of the loaded gear: 17.28 / 1614 + 0.005 = 15.7 mrad = 6.3 mm.

**Not checked:** the maker's own code, the motor solver, the brake model, and whether level 0 (the emulated chip) handles a reset correctly.

## Bugs worth fixing, in order

| Rank | Bug | Why here | Size | Repair |
|---|---|---|---|---|
| 1 | 2: no torque for slowing down | Moves every "beyond" number and flatters drives that let go | 10 to 16 mm at speed, up to 45 of 699 runs | `a = -d` while the slow-down lasts, else 0 |
| 2 | 1: program runs on after reset or crash | One published row, 37 false entries | crash row: about 9 mm on its worst machine | Stop the program in the reset path only |
| 3 | B: compare without tolerance | Could shift both top-speed tables | 0 or about 2 mm | Add the 1e-9 s that line 31 has |
| 4 | 3: `supply_cut` undone | A trap for the next study | none today | Raise `KeyError` |
| 5 | 4: silent after an open stop wire | Old drive only | none expected | Let the older drive answer fault 66 |

Repair 1, 2 and 3 together, then replay once. Repairing only bug 1 would make the tables look better while the larger error stays.

## Experiment card

- **Question:** how many of the 699 runs stay within 25 mm once bugs 1, 2 and B are repaired?
- **Why it matters:** it is a headline number, and our hand sums say it can fall.
- **Method:** first machines 11 and 14 only, with a planned stop, "program frozen" and "crashes in motion", before and after the repair. Then the full tables with the same seeds.
- **Expected by hand:** healthy stops about 10 and 11 mm shorter. Frozen: about 27 and 25 mm beyond. Crash on machine 11: about 26 mm beyond.
- **Would change our minds:** healthy stops less than 4 mm shorter. Then the gear hides the missing torque and the 699 stands.
- **Load:** light for the two machines, heavy for the tables. **Priority:** high.
