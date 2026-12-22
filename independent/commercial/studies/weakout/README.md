# weakout: a weak wrong voltage on a falling joint

The page is [WEAKOUT.md](../../../../docs/independent-commercial/topics/WEAKOUT.md). This file says how to run it and what stands in for what.

From `independent/commercial`, after `studies/currentcheck/build.py` and `studies/watcher` have been built:

    bin/light python3 -B studies/weakout/build.py          # moteus with the patch, both Revision E loops, the patch file and its target image
    studies/weakout/run_faults.sh                          # 4 jobs at once, about half an hour; build/weakout/runs-KEY
    studies/weakout/run_stops.sh                           # healthy machines, 4 jobs at once
    cd ../..; M=independent.commercial.studies.weakout.table
    independent/commercial/bin/light python3 -B -m $M tune
    independent/commercial/bin/light python3 -B -m $M faults
    independent/commercial/bin/light python3 -B -m $M stops
    independent/commercial/bin/light python3 -B -m $M why  # the monitor's stops of healthy machines, looked at after the scoring
    cd -; bin/light python3 -B -m unittest tests.test_weakout -v

| File | What it is |
|---|---|
| `ext_asked.h`, `patches/0006-asked-and-voltage.patch` | The two firmware rules. The patch leaves out the test hook. It builds for the real chip and has never run on one |
| `reve_early.c` | Door to `adapters/reve`, the early loop at `b4a9646`, unchanged |
| `reve_now.c`, `plan_d50.h` | Revision E's committed loop at `af219cc`, compiled from its own files |
| `monitor.hpp` | Their monitor beside the joint, and our outside watcher |
| `plan.py` | Prints `plan_d50.h` again from their bench and compares |
| `joint.py`, `stops.py`, `rig.cpp`, `table.py` | Faults, healthy work, the bench, the tables |
| `results/limits.json` | Every limit, chosen on development machines and then frozen |

## Two ways to plant the fault

- **After the program** (the main tables, and how `../latest/wrong_output.py` did it): the program works out the right voltage, and the motor gets another.
- **Inside the program** (`belief`): the program works out the wrong voltage itself and records it as what it meant.

## What is theirs and what is ours in the monitor

Executed unchanged at `af219cc`: `sender.h` (what the drive reports 60,000 times a second) and `inspect.h` (the rules).

1. **Stopping.** `inspect.h` only observes and reports. Here its first alarm opens the gates at once and pulls the fault wire. No committed file does that. Generous to Revision E.
2. **No link delay.** Both 12-byte records arrive in the pulse they describe. Generous.
3. **The drive's angle.** Newest loop: its own angle, partly worked out from the voltage it believes. Early loop: the magnet sensor's angle alone, because that loop has no other.
4. **The drive's motion from voltage.** Newest loop: its own number. Early loop: we worked it out with the arithmetic of `prepared.h`, because the early loop has no such number.
5. **Second current sensors and optical shaft track.** Our copy, with the error ranges of their `sidecar.py` and `second_angle.py`.
6. **The drive's own sensors have no scale, zero or straightness error in monitor rows,** as on their bench. With the errors our other rows carry, the monitor stopped healthy machines during development. Generous.
7. **JUMP is ignored at the first reading,** which has nothing before it.
8. **REFERENCE never fires.** The reference reading is held at 3103.
9. **The newest loop's profile** is the one printed by their bench for motor D50, with this joint's motor put in. `reve_now.c` lists each changed field. Their fit for this motor would differ.

## Failures found, now tests

- The first "asked" rule compared the current with a command that had not passed the maker's own slope limit. Healthy steps tripped it. It now runs the maker's loop a second time on a motor model.
- An included file did not change the name of the compiled program, so a stale one was used. Its runs are not in any table. The name now covers every source, library and limit.
- Eight arm machines ran out of time on a busy computer and left no file. `run_faults.sh` now has to be started again until `faults` counts 60 and 18 machines. We ran those eight again with more time.
- We first blamed wrong motor settings for all false stops of the newest loop's monitor. That holds for 7 of 7 on the bench and 1 of 10 in moves (`results/why.json`).
- Noise of 4.7 or 9.4 codes trips the monitor's RETURN rule on healthy machines.
