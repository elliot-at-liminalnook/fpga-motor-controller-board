# Review of the four Revision E logic pages

**The main results stand. About a dozen details need correcting, and one would mislead a builder: a lost host message cannot be cleared by the restart button.** Written 2026-12-23 by an agent that did not write the four pages. This was reading and hand arithmetic only. Nothing was run, and nothing here was measured on hardware.

The advice to buy drives is not affected.

## The corrections that matter most

1. **A lost host message needs a full reset** (monitor.md 12). The page says the same five-step restart applies "after any stop". It does not.
2. **The tighter current limit was missed** (monitor.md 8, control.md 2). The monitor also checks that three phase currents add to zero, within 0.293 A. That is half the 0.586 A limit the page discusses. It answers control.md's open question, and it conflicts with control.md's card 6.
3. **"3.8 seconds" is one test set, not all the evidence** (monitor.md 11 and headline 5).
4. **"46 A whatever the software does" is wrong** (control.md 7). It holds only while the bridge keeps switching.
5. **The ECP5 pull direction is known** (monitor.md 2). interfaces.md is right: it is a pull-down.
6. **"The record says nothing happened" is too strong** (interfaces.md 3). The reason can be lost, but the recorder also samples the veto and permission wires.

## Verdict on each claim checked

"Upheld" means I found the number or the code where the page says it is, and repeated the arithmetic.

### monitor.md

| No. | Claim | Verdict | Evidence |
|---:|---|---|---|
| 1 | A stopped monitor clock leaves permission on | **Upheld** | `rearm.sv:33`: `permit` needs `running`, which only a clock edge clears. `pace.sv:43` says the same. TI SFFS222 section 6.3 does advise monitoring a shared clock |
| 2 | An unloaded iCE40 pulls its pins up, for up to 140 ms | **Upheld** | FPGA-DS-02008 2.0, pp. 26, 32 and 38. Revision 2.4 (February 2025) gives the same 128 µA and 140 ms, so the "newer data sheet" caveat can go |
| 2 | ECP5 pull direction "unverified" | **Corrected** | FPGA-DS-02012 3.4, p. 93: user pins have an internal pull-down during configuration |
| 2 | Keep the veto off until the chip reports it is loaded | **Corrected** | The "loaded" pin rises first. User pins go live 17 configuration clocks later, and the note elsewhere says 49 (FPGA-TN-02001 3.5, pp. 9 and 15). Wait past 49 |
| 3 | 17 to 34 µs from a sudden fault | **Upheld** | 1.045 and 2.045 periods × 16.67 µs = 17.4 and 34.1 µs. Window from `ADJACENT.md` |
| 4 | A dead drive timer takes 0.8 to 17.2 µs | **Corrected at the low end** | 413 ticks = 17.2 µs is right. The 0.8 µs is counted from the start of the period, not from the fault. If the clock dies just before a late marker, the decision at tick 19 follows in well under 0.8 µs |
| 5 | The committed `monitor.sv` stops a healthy drive "within 3 ms" | **Corrected** | True at 100 to 200 ppm (periods 163 and 82). The time grows as the difference shrinks: at 20 ppm it is about 163 × 5 = 815 periods, or 13.6 ms. It still always stops unless the rates match |
| 6 | 667 ppm limit. The built-in oscillator is far too rough | **Upheld** | 16 ÷ 24,000 = 667 ppm. ±10% and ±20% are in Table 4.11, p. 34 |
| 7 | One bad bit, or one lost message, stops the joint | **Upheld** | `rearm.sv:27` and `:45`; `renewal.sv`, the `due` block. 11.52 and 276.5 Mbit/s are right. The error rates are examples, as the page says |
| 8 | The sensor comparison may stop healthy drives above 24 to 42 A | **Upheld, but incomplete** | See "The missed limit" below. Also, two real TMCS1133 sensors at opposite 1.4% limits reach 0.586 A at 0.586 ÷ 0.028 = 20.9 A, below the page's range |
| 9 | The monitor does not see gate commands or voltage | **Upheld** | Port list of `monitor.sv` |
| 10 | 28 ns to spare, and typical sensor delays only | **Upheld** | TMCS1133: 120 ns and 1.1 MHz are typical, with no maximum. LMG1205: 50 ns maximum. UCC27282: 1.5 µs typical disable time |
| 11 | "No false shutdown" covers 3.8 seconds | **Corrected** | 226,560 ÷ 60,000 = 3.78 s is right for that set. `REVENEW.md:126` counts 87 s over all sets. The chosen limits also passed 704 of 704 ordinary runs in `ADJACENT.md`. Versions differ, so the sets must not be added. The conclusion survives: even 87 s says nothing useful about 1,000 hours |
| 12 | "After any stop", five steps restore permission | **Refuted for four causes** | See "The restart that does not work" below |
| 13 | The priced FPGA is not the one that fits | **Upheld** | 4,346 − 4,224 = 122 cells over. Without the wheel reader, 4,064 ÷ 5,280 = 77% |

### control.md

| No. | Claim | Verdict | Evidence |
|---:|---|---|---|
| 1 | Current records carry no time or sequence number | **Upheld** | `observe.h`, `EIntegral` |
| 2 | The current sum is computed and ignored | **Upheld for the controller** | `kcl` is written in `cycle.h` and `regulate.h` and read nowhere. The factor of 3 is right. The separate monitor does check the sum |
| 3 | The prepared route mixes up fault names | **Upheld** | Raw at `prepared.h:141` and `advance.h:73`. Shifted at `regulate.h:35` |
| 4 | The 240-count limit was not rescaled | **Upheld** | `prepared.h:300`. I get 301 ns for the trip point, against the page's 300 ns |
| 5 | A failed step leaves the old pulse marked valid | **Upheld** | `ep_fail` has no access to the output. Only `ep_issue` clears it |
| 6 | Speed error at reading 20: 7% or 22% | **Upheld** | I derived both filters again from `track.h` and got 6.9% low and 22.0% high. The lead term adds to the 22% |
| 7 | Voltage runs out at 331 rad/s | **Upheld** | 0.84 × 37.8 ÷ √3 = 18.3 V. 18.3 ÷ 0.0553 = 331 |
| 7 | At 400 rad/s at least 46 A flows "whatever the software does" | **Refuted as worded** | 3.8 V ÷ 0.083 Ω = 46 A assumes switching within the 84% limit. With all gates off, the motor's line voltage peaks at √3 × 22.1 = 38.3 V. The body diodes need the supply, 37.8 V, plus two diode drops, so almost nothing flows. If the supply sags, current does flow: `LEVER.md` shows it |
| 7 | How moteus and ODrive share the voltage | **Upheld** | moteus limits d first and recalculates its integrators. ODrive scales both and multiplies its integrators by 0.99 (`foc.cpp`) |
| 8 | The integrator runs while a pulse is trimmed | **Upheld** | `prepared.h:308` tests `limited`, not `y->limited` |
| 9 | One bad encoder message is fatal, and a gap fails three more checks | **Upheld** | `track.h:84`, and the order and gap checks in `angle.h` |
| 10 | Unstable gains pass the checks | **Upheld** | I derived the same equation and bound, 1.19 V/A. The check allows 200 V/A |
| 11, 12 | A request over the limit latches. Counters end at 24.9 days and 59.7 hours | **Upheld** | `regulate.h:90` and `:93`. 2³² × 500 µs = 24.86 days. The end stops are in `effort.h:49` and `rolling.h:27` |
| 13 | A paper "backs the move away" from three pulses per reading | **Corrected** | The coupling claim is right, and so is 3.75 mH. But the paper keeps that scheme and fixes it with a special controller ([Hu and others](https://ira.lib.polyu.edu.hk/bitstream/10397/116302/1/Hu_Digital_Current_Control.pdf), abstract). It supports "plain gains are not enough", not "abandon the scheme" |

### interfaces.md

| No. | Claim | Verdict | Evidence |
|---:|---|---|---|
| 1 | An unloaded iCE40 can hold `permit` high. 4.7 kΩ fixes the level | **Upheld** | Same pages as above. 138 µA × 4.75 kΩ = 0.66 V. monitor.md gets 0.60 V because it leaves out 10 µA of leakage. Use 0.66 V |
| 2 | Between 0.79 and 1.14 V nothing is promised | **Upheld** | Tables 4.2 and 4.4. Unchanged in revision 2.4 |
| 3 | A veto near a clock edge can lose its reason | **Upheld** | Traced in `rearm.sv:35-45`. The formal file requires the reason for sensor alarms only (`restart.svh:39-40`) |
| 3 | "The record then says that nothing happened" | **Corrected** | True for the reason and the automatic incident. But every stored record also holds `permission`, `prior_permit` and `hard_ok` (`capture.sv:117`). The host can freeze that history by hand if it asks before the ring is overwritten |
| 4, 5 | Eight pins have no synchroniser. No reset source exists | **Upheld for the pin count** | I counted the 19 inputs of `observer.sv` against the page's table. The 17,000 years rests on assumed values, as the page says |
| 6 | Releasing a held button can start the drive | **Upheld** | `rearm.sv:56-61` accepts one low sample, then a high. Ganssle's text confirms 18 switches, 1.557 ms average, 6.2 ms and 157 ms on opening |
| 7 | `hard_ok`, `consent` and `qualified` can be stuck high unnoticed | **Upheld** | None of them must be seen low first |
| 8 | Hold time is positive by 0.45 ns on paper | **Upheld as an estimate** | STM32G474 Table 89: 6 ns minimum in slave mode. iCE40 Table 4.21: 5.55 ns. `reader.sv` samples on the edge that starts the falling clock, so this is the right comparison |
| 9 | The routing tool leaves asynchronous inputs out of its speed and hold checks | **Upheld, with an addition** | True for both. It does still list paths from asynchronous inputs in its cross-clock report. Read through an automatic summary |
| 11 | The DRV8353 enable pin is slow | **Upheld** | p. 12: up to 1 ms to sleep, and 5 to 40 µs for a fault reset |

### evidence.md

| No. | Claim | Verdict | Evidence |
|---:|---|---|---|
| Table | One "yes", six "partly", eight "no" | **Upheld where checked** | The tally is right. I opened the tests for rows 4, 5, 10, 11 and 14 |
| 1 | 96 of 133 test files open saved evidence, 71 check a hash | **Upheld roughly** | My looser searches gave 97 and 83 of 133. The exact count depends on the search words |
| 3 | No tracked test names a logic simulator or prover | **Upheld** | My search found none. `test_renewal.py` reads a saved proof verdict |
| 4 | 22 jobs: 4 proofs, 3 reachability checks, 15 broken copies | **Upheld** | Counted in `logic-proof.csv` |
| 6 | A leg without support was almost certain to run out of travel | **Upheld** | √(2 × 0.065 ÷ 9.81) = 0.115 s against 0.4 s |
| 7, 8 | 32 devices, not 160 trials. 60 against 64 is weak | **Upheld** | `RACK-STOP.md`. 2 × (½)⁴ = 0.125 |
| 10 | No false trips at the recommended 28.33 N·m | **Corrected** | True at normal noise. With doubled noise, `earlier-summary.csv` shows 1 false trip at 28.33 N·m, 8 at 29.82 N·m, and cases over 72 A at both |
| 11 | Network times are sums of allowances | **Upheld** | 333,752 and 447,024 ns, repeated by hand |
| 12 | The small chip lost "by 2.3 points on a house rule" | **Corrected in tone** | 82.3% is right. But `REQUIREMENTS.md:343` also asks for positive external timing, and one of three placements missed by 1.18 ns. It failed two gates, not one |
| 13 | Some plans were committed before their results | **Upheld** | Gaps of 9, 14, 11, 8 and 31 minutes, from Git |

## The restart that does not work

monitor.md finding 12 describes the logic in `rearm.sv` alone. Four latches outside it clear only on `reset`:

- **Lost or damaged host message.** `expired` in `renewal.sv` is set and never cleared except by `reset`. While it is set, `blocked` removes consent, so no new message can be accepted.
- **Clock drift.** `error` in `pace.sv` stays set until `reset`.
- **Wheel reader protocol error.** `protocol` in `rim.sv` stays set until `reset`.
- **Wheel motion fault.** `fault` in `rim.sv` also stays set, and it pulls the hard veto low (`rim.sv:97`, `observer.sv:19`).

With the message reader `renewal.sv` fitted, one lost message at 1,000 a second means a full reset, not a button press. This makes finding 7 of the same page more serious. `RENEWAL.md` does mention "sticky failures", so it looks deliberate. Whoever designs the reset line needs to know it. interfaces.md finding 5 shows that nothing supplies that reset yet.

## The missed limit

`checker.sv` line 68 rejects a sum of the three phase currents above 72 counts over 12 samples.

- **By hand:** 72 ÷ 12 = 6 counts. 6 × 100 A ÷ 2,048 = **0.293 A**.
- **Gain error alone can trip it.** With phase A at its peak I, the others carry −I/2 each. If A reads high by g and the others low by g, the false sum is 2gI.
  - At g = 0.6%: 0.293 ÷ 0.012 = 24.4 A, before any offset.
  - At g = 1.4% (TI's limit over life and temperature): 0.293 ÷ 0.028 = 10.5 A.
- These are worst cases without calibration. The drive goal is 60 A peak.
- **Our own joint simulation already met this rule.** At one noise level it stopped 5 of 7 healthy machines (`REVEINJOINT.md:188`).
- **For control.md:** the monitor does catch a dead current sensor, in 17 to 34 µs, once the missing current passes 0.293 A.
- **Conflict:** control.md card 6 expects healthy sums of about 0.3 A at 60 A and proposes a limit of 1 to 2 A. The monitor's existing limit would already stop that healthy drive.

**Experiment card.**
- **Question:** at what current does the 0.293 A sum rule stop healthy drives?
- **Why it matters:** it is the tightest rule in the monitor and no page gives its current limit.
- **Method:** add the sum rule to monitor.md card 3, with gain errors of 0.3, 0.6 and 1.4% and offsets.
- **Expected by hand:** first stops at 48.8, 24.4 and 10.5 A without offset, and earlier with it.
- **Would change our minds:** no stops at 60 A with 0.6% error.
- **Load:** light. **Priority:** high.

## Do the four pages contradict each other?

| Topic | Pages | Which to use |
|---|---|---|
| ECP5 pins before loading | monitor.md "unverified", interfaces.md pull-down | interfaces.md |
| `permit` level with 4.7 kΩ | 0.60 V and 0.66 V | 0.66 V, which includes leakage |
| Largest safe resistor | 6.25 kΩ and 5.8 kΩ | 5.8 kΩ. Both choose 4.7 kΩ |
| Limit on the current sum | control.md card 6: 1 to 2 A. The logic: 0.293 A | Neither is proven. Run the card above |
| Restart after a stop | monitor.md 12 against `renewal.sv` | The source: some stops need a reset |

The contradictions I checked between these pages and our older pages are real: `DISPATCH.md:7` (requests are refused, not limited), `DISAGREEMENT.md` (48, 1,280 and 21.1° against 72, 1,536 and 25.3° in the logic) and `PRICE.md:15` (UP5K priced).

## The largest design in the logic folder cannot be built from it

`observer.sv:17` uses a module called `e_indexed`. No file in `reve/controller/rtl` defines it. `reve/lab/observer.py` makes it by editing a copy of `rim.sv`, just as `pacing.py` makes the clock correction. interfaces.md calls `observer.sv` the largest combined design and says it read all the files, but does not mention this. It extends monitor.md finding 5: what was tested and fitted is generated, not the committed files. A future design should commit the generated logic.

## Contrary evidence the pages left out

- **The adjacent-reading study** (`ADJACENT.md`): 0 of 704 ordinary refusals with the limits the logic uses. It weakens "3.8 seconds". It was a software replay, not the logic itself.
- **The 87 seconds** in `REVENEW.md:126` and `:158`.
- **The paper's own cure** for one reading per several pulses (control.md 13).
- **The doubled-noise rows** in `earlier-summary.csv` (evidence.md 10).

## What I did not check

- **Web searches.** Two were refused because the shared search budget was used up: Lattice metastability constants, and d-first against equal voltage sharing. Both stay open.
- **control.md:** the 43 of 48 frozen-current runs, the 10 ms warm-up in `TRACK-TEST.md`, the MathWorks and Clang pages, and the "checked and found sound" list.
- **monitor.md:** the 18.2 ms slowest detection, the `WEAKOUT.md` half, and the SN74LVC1G123 suggestion.
- **interfaces.md:** finding 10, the memory start-up claim, the FPGA 2010 paper and the arXiv paper.
- **evidence.md:** the other ten rows' tests and the outside papers. The count of 19 untracked tests is right (9 + 1 + 2 + 7).
- **Anything that needs a run.** Every verdict on behaviour is code reading.
