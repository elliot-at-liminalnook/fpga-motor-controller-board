# The tests catch 29 more changes to the support interlock

**The updated simulation detects 244 of 255 injected changes. A separate proof accounts for all 11 survivors.** This tests the [support interlock](../../../revb/rtl/support_guard.sv) that permits a loaded joint to move after a separate support reports release. It cannot show that the support exists, holds weight or receives trustworthy signals.

| Outcome in the December 14 run | Number |
|---|---:|
| Detected by original assertions | 215 |
| Detected by [new timing and restart tests](../../../revb/rtl/support_edges.hpp) | 29 |
| Survived simulation and proved equivalent at the outputs | 11 |
| Unexplained survivors | 0 |

The raw detection rate increased from 84.3% to 95.7%. A test failure counts only when the simulation reports the precise assertion hit. A compiler error, timeout or crash invalidates the run. The control with no change selected and MCY’s own unchanged control must both pass.

## Three escapes led to new tests

The first extension caught 26 extra changes. The next three cases came from reviewing its 14 survivors.

- **Restart authorization.** With reset asserted, an inactive session cannot arm the next session. After reset the guard needs to see a separate inactive session first. Fault 223 allowed a premature restart.
- **Observation time.** An in-flight observation can still report support applied. An observation reporting release must have been acquired after the release request. Fault 44 treated both reports as release.
- **Last valid handoff.** Once release succeeds on the last permitted edge, the transfer deadline must stop applying. Fault 162 withdrew permission on that edge. The original test already checks the next, late edge.

These identifiers apply to this batch with seed 918273 and the [pinned inputs](../out/independent/results/mutation.json). The tests use the full counter widths and externally visible signals. They did not change the hardware description.

## The remaining changes cannot affect the three digital outputs under these assumptions

[MCY](https://github.com/YosysHQ/mcy/tree/5a2cad0cbefceb7f23051c08348bd23128fd1046) selects changes in the synthesized logic. The [adapter](mutation/score.py) asks Yosys to split the vectors after mapping to gates. This disambiguates a bit read from a different bit written on the same bus. The complete circuit must pass structural checks with zero combinational cycles before Verilator runs.

The [inductive check](mutation/equivalence.py) compares MCY's generated module with the unaltered hardware description. It starts with arbitrary register contents and one common rising edge with reset asserted. The two circuits receive identical Boolean inputs. The checker permits any surviving selector or either unchanged control on each clock.

1. Prove matching state and outputs on the cycle after reset.
2. Prove the relationship persists through any further edge. Sample age matters only after an observation. Transfer age matters only while permission is pending and release has yet to complete.
3. Require a counterexample for fault 223. It must change an output after a premature restart. The test rejects a missing counterexample or a survivor absent from the proof.

The surviving changes alter an unused counter value, modify a low bit of an already nonzero positive or negative advance without changing its sign or zero test, or force a bit that was already constant. The proof covers release request, motion permission and trip for unbounded clock cycles under the synchronous assumptions. Keep [formal safety properties](FORMAL.md), analog faults and physical handoff tests separate.

## Reproduce the result

From `board/rev-b` run `python3 -B independent/tests_mutation.py`, `bash ../../revb/hardware.sh support` and `independent/run.sh mutation` serially after [setup](README.md). The local evidence includes the seed, exact Yosys operations, batch order, assertion sites, scores, structure checks, proof and counterexample.

MCY by Claire Xenia Wolf and contributors, ISC, commit `5a2cad0cbefceb7f23051c08348bd23128fd1046`. The official commit is unsigned. The [pinned source](sources.json) records the tree and archive hashes and the COPYING notice. The scripts remain unmodified. The local [configuration](mutation/config.mcy), simulator adapter and equivalence proof are project code. The [runtime](mutation-packages.txt) pins signed packages for Yosys 0.66, Verilator 5.054 and Python Click.
