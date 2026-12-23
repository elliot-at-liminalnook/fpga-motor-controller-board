# Who gets what, decided before scoring

Written after the first runs on the nominal machine and before any scoring machine was opened. Changed on 2026-12-23, 21:35 UTC, after a review and for the finished joint, again before any of the new scoring rows was read; [what changed](#second-scoring) is at the end. `test_conditions` compares the main numbers here with the program.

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
| Current readings | one per phase and period, 12 bits | 12 readings averaged, 12 bits, 25 per period | each its own. Both get the same noise in each reading. **0.04 A in the main lists: far quieter than the board that is simulated**, see below. No gain error |
| Motor angle sensor | 14 bits | the same sensor | yes |
| Believed motor values | set up at 25 C with this machine's errors | the same errors | yes |
| Current limit, voltage limit | 60 A, 47.8 V | the same | yes |
| Permission that runs out | 20 ms, our patch | 20 ms: its own check of the permit, our timer | yes |
| Health wire, stop wire, reset lead | our patches executed, reset is a model | our model, same timing rules | generous to E: Revision E has no health or stop output today |
| Timer that ends a frozen program | 200 us, our repair | the same model | generous to E: it has none committed |
| Checks on current and voltage | our patches | what its loop checks itself: range of the readings, jumps of the shaft, speed, limits | each its own |
| Fault monitor | has none | *best design* only: their rules executed unchanged. **One rule is ours:** a period without a record is an alarm while the power stage is still on. A real one would need a wire that senses the gates, which nobody has designed. **Two of their rules can never fire here,** because we feed them constants: the supply reference and the second clip flag | that is the difference to be measured |
| Second current sensors, optical track on the shaft | has none | *best design* only, our copy of their model | extra parts, not built |
| Alarm opens the gates past the program | has none | *best design* only | **not built.** Taken away in the third run |
| Sender-to-monitor delay | - | none | generous to E |

**What nobody has built:** both stop boards, the health and stop wiring, Revision E's power stage, its monitor chip, its cutoff, its second sensors. moteus can be bought; our repairs to its program have never run on a real one.

**Current noise.** The simulated board is the moteus x1. Its maker gives 0.36 A for one reading (vendor file `fw/test/simulation_fixture.h:198-201`, no raw data). One converter step of that board is 80.6 mA. The quietest channel of the sister board n1 has 1.8 steps, 0.145 A ([evidence](../../../../docs/independent-commercial/EVIDENCE-DRIVES.md)). With either, Revision E's monitor stops healthy machines, so its *best design* cannot be scored there at all. The main lists therefore use 0.04 A for both. **That is a gift to Revision E's best design.** The same healthy work is also run with 0.145 A and 0.36 A, and the faults inside the drive with 0.36 A for moteus and for Revision E's loop. What Revision E's own stage would have is unknown.

**Machines.** Development: units 47100 up of the `development` stream. Scoring: units 47100 to 47107 (faults) and 47600 to 47613 (healthy work) of the `confirmation` stream, used by no other study, once. Nothing in either drive or in the boards was tuned here. Machines are run whole and in a fixed order, so the clock, not a result, decides how many count.

**Moments.** One random moment a machine, spread over all work by `joint/cases/play.py`, the same for each drive. The size of every fault is the same too. The moments come from the random numbers of the `selection` stream, because the first scoring used up those of `confirmation`.

**Healthy planned stops.** Each of the 14 healthy machines is also ordered to stop at 4 random moments. An alarm of the monitor on the way down is false.

**The stop that distances are counted from.** The same machine, stopped as planned at the same moment, by the same program **without** its monitor. With the monitor, a false alarm in that healthy stop would make it longer and every fault look better.

**Changed on development machines, before the first scoring.** The joint has no reading noise. Then Revision E's monitor stopped healthy machines, because it takes a current reading that never flickers for a dead sensor. So both drives got noise. Also there: a period without a record counts as an alarm only if the stage is still on.

**Better or worse.** For each machine and fault: *bad* means not stopped, not noticed while the hand left its path, or over 25 mm of wrong motion, the joint's own measure. *Left its path* begins at 2 mm, also the joint's own. A stop costs about 13 mm, so the page also counts with 5 and 13 mm, and the cutoff also with 20 and 30 mm instead of 25. Two distances closer than 5 mm are a tie. We count machines, not runs, for every limit.

**One fault is in no total.** "Wrong voltage that the program believes" cannot be planted in the repaired moteus library.

**Two limits differ that the table does not name.** Revision E's current reading ends at 2.5 V / (0.5 mOhm x 50) = 100 A, that of moteus x1 at 1.65 V / (0.5 mOhm x 20) = 165 A.

## Second scoring

The first scoring (machines 47000 to 47007 and 47500 to 47513) belongs to an earlier state of the joint. Its files are kept in `results/earlier-joint/` and are in no table. Since then:

- The joint was finished: 97 faults instead of 88, and a drive whose supply wire is cut no longer feeds the branch.
- Our stop wire no longer switches a **frozen** Revision E off. A frozen moteus cannot read that wire either. The first scoring had this mistake and was corrected on its own machines; now the whole list ran with the correction on fresh ones.
- New: the noise steps 0.145 and 0.36 A instead of 0.09 A, the healthy planned stops, the stop without the monitor as reference, the other limits.
- Neither drive, monitor nor board was changed.
