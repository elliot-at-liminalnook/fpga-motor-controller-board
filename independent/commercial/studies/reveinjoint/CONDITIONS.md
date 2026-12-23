# Who gets what, decided before scoring

Written after the first runs on the nominal machine and before any scoring machine was opened. `test_conditions` compares the main numbers here with the program.

**Two comparisons.**

- **Same outside help:** both drives get the same stop boards, brake, clamp, joint sensors and wires. Revision E runs its control loop only.
- **Each with its own best design:** Revision E also gets its fault monitor and the second sensors that belong to it. moteus stays as it is, because our repairs to its program are its best design today.

A third run, *monitor without a cutoff*, shows what is left when the circuit that Revision E has not built is not credited.

| Item | moteus | Revision E | Fair? |
|---|---|---|---|
| Control program | the maker's, with our repairs, executed | newest committed loop, `00001f2e`, executed unchanged | yes |
| Law that turns angle orders into torque | the maker's | ours: Revision E has no general one. Same stiffness, damping, current limit and limits on following errors | generous to E: it gets the maker's two error limits for free |
| Switching | 20 kHz, dead time 875 ns, the x1 board's | 60 kHz, dead time 100 ns, its planned stage | generous to E: that stage is not built. Same transistor resistance for both |
| Current loop gains | the joint's setting, 600 Hz | its own profile for exactly this motor, 1,100 Hz | each its own |
| Current readings | one per phase and period, 12 bits | 12 readings averaged, 12 bits, 25 per period | each its own. Both get the same noise, 0.04 A, and no gain error. The run `noise` gives both 0.09 A and 0.3 % gain errors |
| Motor angle sensor | 14 bits | the same sensor | yes |
| Believed motor values | set up at 25 C with this machine's errors | the same errors | yes |
| Current limit, voltage limit | 60 A, 47.8 V | the same | yes |
| Permission that runs out | 20 ms, our patch | 20 ms: its own check of the permit, our timer | yes |
| Health wire, stop wire, reset lead | our patches executed, reset is a model | our model, same timing rules | generous to E: Revision E has no health or stop output today |
| Timer that ends a frozen program | 200 us, our repair | the same model | generous to E: it has none committed |
| Checks on current and voltage | our patches | what its loop checks itself: range of the readings, jumps of the shaft, speed, limits | each its own |
| Fault monitor | has none | *best design* only: their rules executed unchanged | that is the difference to be measured |
| Second current sensors, optical track on the shaft | has none | *best design* only, our copy of their model | extra parts, not built |
| Alarm opens the gates past the program | has none | *best design* only | **not built.** Taken away in the third run |
| Sender-to-monitor delay | - | none | generous to E |

**What nobody has built:** both stop boards, the health and stop wiring, Revision E's power stage, its monitor chip, its cutoff, its second sensors. moteus can be bought; our repairs to its program have never run on a real one.

**Machines.** Development: units 47000 up of the `development` stream. Scoring: units 47000 up of the `confirmation` stream, used by no other study, once. Nothing in either drive or in the boards was tuned here. Eight machines are planned for the faults and fourteen others for healthy work. The computer is shared, so the clock may end the run earlier. Machines are run whole and in a fixed order, so the clock, not a result, decides how many count.

**Moments.** One random moment a machine, spread over all work by `joint/cases/play.py`, the same for each drive. The size of every fault is the same too.

**Changed on development machines, before scoring.** The joint has no reading noise. Then Revision E's monitor stopped healthy machines, because it takes a current reading that never flickers for a dead sensor. Real sensors flicker, so both drives now get 0.04 A of noise. Also there: a period without a record counts as an alarm only if the stage is still on.

**Better or worse.** For each machine and fault: *bad* means not stopped, not noticed while the hand left its path, or over 25 mm of wrong motion, the joint's own measure. Two distances closer than 5 mm are a tie. We count machines, not runs, for every limit.

**After the scoring, 2026-12-23.** Nothing above was changed except as said here.

- **One mistake of our model corrected.** Our stop wire still switched a frozen Revision E off. A frozen moteus cannot read that wire. This broke the row "same timing rules" above. The 14 faults with a frozen program were run again on the same machines. The arm moved differently in one of them, "frozen, own watchdog dead, reset lead broken", and only for Revision E without its cutoff. In "frozen, watcher dead" only the name of the part that acted first changed. `test_what_the_correction_after_scoring_moved` checks that. The first results are kept in `results/faults-confirmation.json`, the corrected rows in `results/frozen-confirmation.json`.
- **Two side lists were cut short by the clock,** before anybody looked at them: without stop boards 4 machines, with more noise 7. The main lists ran in full.
- **One fault is in no total.** "Wrong voltage that the program believes" cannot be planted in the repaired moteus library.
- **Two limits differ that the table above does not name.** Revision E's current reading ends at 2.5 V / (0.5 mOhm x 50) = 100 A, that of moteus x1 at 1.65 V / (0.5 mOhm x 20) = 165 A.
