# A returning edge starts the clock test again

**Require 16 complete, consecutive intervals after a timing fault.** The original [clock checker](../../revc/rtl/repeat_clock.sv) variant counted the edge that ended a long gap as the first good interval. It could qualify after only 15 valid intervals. The corrected checker treats that edge as a new starting point. The external sequencer still needs a successful startup test and a fresh manual arm command.

## One missing edge exposed an early restart condition

The [independent test](../../revc/mutation/drive.cpp) failed on the unchanged control before any mutation was selected. After a seven-sample gap, transitions resumed every four monitor clocks. The signal qualified one transition early. The steady clock, stopped clock and faster and slower tests had all missed that case. The failure affected the qualification signal. The [separate shutdown latch](REPEAT.md) still prevented a stopped drive from restarting on clock recovery alone.

The [formal reference](../../revc/formal/relock.sv) shifts recent transitions and valid intervals through two history buffers. It uses no age counter. Each valid interval spans three to six samples of the 96 MHz checker. Six samples without a transition cancel qualification. An edge less than three samples after its predecessor also cancels it. The sampling pipeline adds delay.

The [proof](../../revc/evidence/formal-relock.json) includes an initial three-clock reset and otherwise arbitrary digital inputs. A bounded check rejects the original expression. A cover trace reaches qualification after a timeout. An unbounded proof agrees with the corrected design. Verify the asynchronous input, clock quality, physical reset, latch, detection and switch turn-off separately.

## A clock that continues to qualify after a failure is a test failure

The [MCY run](../../revc/mutations.py) uses the corrected clock module, seed 4261512 and 256 selectors including an unchanged control. It changes one operation at a time in a disposable logic model. A compiler failure, a crash, a timeout or a missing result aborts the run.

| First test to see a different result | Changes |
|---|---:|
| Normal clock would fail to qualify | 151 |
| Stopped clock or severe rate error could remain qualified | 28 |
| Exact timing, reset or qualification boundary | 50 |
| No difference found in simulation | 26 |
| **Distinct changes** | **255** |

The simulation detected **229/255** changes. For the 26 remaining changes the [separate equivalence check](../../revc/mutation_compare.py) compares the original clock output with the exact logic graph used for simulation. The selection stays fixed within each copy. All 26 and both controls produced identical output under every modeled input sequence after three reset samples. A forced-on output produced a counterexample. Equivalence applies only to this output, reset contract and sampled model. Retain the full simulation denominator.

Run `python3 -B -m revc.formal_run relock` and `python3 -B -m revc.mutations`. The [audit table](../../revc/evidence/clock-mutations.csv) identifies each changed operation and first difference. The [tool and proof record](../../revc/evidence/clock-mutations.json) pins the [MCY source](https://github.com/YosysHQ/mcy/tree/5a2cad0cbefceb7f23051c08348bd23128fd1046) by Claire Xenia Wolf and contributors, ISC license. The cached commit is unsigned. The verifier checks the recorded Git tree, full source hash and copyright notice, then verifies the Arch package hashes and signing keys before isolated execution. MCY is unmodified. The local batch, test and proof adapters are project code. No third-party tool is distributed. All release holds apply.
