# Revision E's logic: what survives review

**Revision E's stop logic is careful, but it is not yet an independent stop.** It cannot notice its own stopped clock. The small logic chip rests at "allowed" until it has loaded. One lost host message needs a full reset. One very tight current rule may stop healthy drives far below the 60 A goal. The advice to buy drives does not change.

Written 2026-12-23, corrected after a [second review](SECOND.md) and a citation audit. This is code reading and hand sums. Nothing was run, and no Revision E hardware exists. Details: [control](control.md), [monitor](monitor.md), [interfaces](interfaces.md), [evidence](evidence.md), [first review](REVIEW.md), [sources](SOURCES.md).

**Terms.** The *monitor* is a separate logic chip (FPGA) that can only withdraw permission. *Permit* is its output: high means "may run". The *veto* is an outside wire that removes permission without a clock. *Latch* means a fault stays until cleared. A *one-shot* is a timer that holds its output for a set time after each input edge.

## What it changes in our design

Nine changes stand and two fell (listed at the end). Only number 8 concerns our stop boards, which already do it.

1. Keep the level permit. Add a pin that pulses every 16.67 µs while running, into an outside 25 µs one-shot. The gates need both. The veto still acts directly (finding 1).
2. Fit 4.7 kΩ to ground on both pins. Recheck once the receiving part is chosen (finding 2).
3. Design the reset source. Read the fault record first, with a time limit, then reset (finding 3).
4. Test noise from 0 A, then noise with gain error up to 60 A. Replace the fixed 0.293 A limit with a fixed part plus a share of measured current (finding 4).
5. Number and time-stamp Revision E's full-window current and supply readings (finding 5).
6. Store encoder faults shifted. Low priority (finding 6).
7. Name the generating scripts in the handover, then commit the generated logic (finding 8).
8. Keep planting each fault first on our stop boards, under full load (finding 9).
9. Scale both pulse limits. Low priority (finding 10).

## Findings

**1. A stopped monitor clock leaves permission on.**
- Value: no time limit, while the veto stays good.
- Source: `reve/controller/rtl/rearm.sv:33-46`. `pace.sv:43` admits it.
- Type: code reading. Confidence: high, the logic is short.
- Affects: `docs/rev-e/MONITOR.md`.

**2. An unloaded iCE40 pulls permit towards "allowed".**
- Value: 11 to 128 µA pull-up at 3.3 V. This lasts up to 140 ms at the default loading speed if loading succeeds, and has no time limit if it fails.
- By hand, with 10 µA leakage and 4.7 kΩ +1%: 138 µA × 4.747 kΩ = 0.66 V. That is below 0.8 V, the input-low limit of an example gate driver, the TI DRV8353. The larger ECP5 chip pulls down instead.
- Source: Lattice DS-02008 2.4, pp. 26, 32, 38; DS-02012 3.4, p. 93; TI SLVSDY6A, p. 12.
- Type: maker's specification, plus estimate. Confidence: high for the pins, medium for the effect, because no permit circuit is drawn.
- Affects: `docs/rev-e/MONITOR.md`, `docs/rev-e/OBSERVER.md`.

**3. One lost or damaged host message needs a full reset.**
- Value: permission ends 2 ms after the last good message. The restart button cannot bring it back. Clock drift and wheel-reader faults latch the same way. The reset also clears the stored cause and the recorder's index. No reset source is designed.
- Source: `renewal.sv:44-50,66-70`; `pace.sv:28`; `rim.sv:30,96`; `rearm.sv:40`; `capture.sv:132-137`.
- Type: code reading. Confidence: high.
- Affects: `docs/rev-e/RENEWAL.md`.

**4. The tightest current rule may stop healthy drives.**
- Value: the three phase currents must add to within 72 ÷ 12 × 100 A ÷ 2,048 = 0.293 A. If one sensor reads high by g and two read low by g, the false sum at peak current I is 2gI. At g = 0.6% that trips at 24.4 A. At 1.4% it trips at 10.5 A.
- Source: `checker.sv:68`; scale and 0.6% from `docs/rev-e/DISAGREEMENT.md:30`; TI TMCS1133, SBOSAG0E, p. 1, for 1.4% (its parts are on p. 8). That sensor is an example.
- Support: an earlier scoring of our joint simulation stopped 5 of 7 healthy machines at 0.09 A noise and 0.3% error between phases (`topics/REVEINJOINT.md:177,188`). This rule fired in 32 of the 33 stopped runs (`noise-confirmation.json` in the study's `earlier-joint` folder).
- Newer runs, not yet reviewed, had no gain error. The monitor stopped 96 of 98 healthy runs at 0.145 A noise and 98 of 98 at 0.36 A (`n1-confirmation.json`, `x1-confirmation.json`).
- Type: code reading, estimate, our simulation. Confidence: high for the limit, medium for the currents, which are uncalibrated worst cases. Revision E's own noise is unknown.
- Affects: `docs/rev-e/MONITOR.md`, `docs/rev-e/DISAGREEMENT.md`.

**5. The main control loop accepts the same current record twice.**
- Value: 0 identity fields on the full-window current record and the supply voltage. The request that carries them is numbered, but that numbers the request, not the reading. The encoder record has 4. The short per-pulse current record has 2, filled in by the caller.
- Source: `reve/controller/observe.h:14-17`; `prepared.h:39-44,54-57`; `angle.h:22-26`.
- Type: code reading. Confidence: high for the fields, medium for the effect, because outside code might check.
- Affects: `observe.h`, `docs/rev-e/TRACE.md` (E09 already asks).

**6. The newer control route can record the wrong fault name.**
- Value: all 8 control codes share a number with an encoder code. A failed checksum reads as "sequence error".
- Source: `advance.h:72-73`; `prepared.h:139-141`, for its track and combine methods only; codes at `angle.h:9-10` and `current.h:9-10`; done correctly at `regulate.h:35`.
- Type: code reading. Confidence: high.
- Affects: `prepared.h`, `advance.h`.

**7. A veto close to a clock edge can lose its reason.**
- Value: 2.4% of random vetoes for each nanosecond that the reason path is slower. The stop still works. Stored samples show the veto wire only if it is still low at a stored sample, which may be 0.5 ms apart.
- Source: `rearm.sv:33-45`; `capture.sv:114-117,138-140`.
- Type: code reading, estimate. Confidence: high for the path, low for the rate.
- Affects: `rearm.sv`. The proposed change fell.

**8. The committed logic folder cannot build the final tested design.**
- Value: `monitor.sv` lacks the clock correction, so it stops a healthy drive in 2.72 ms at 100 ppm clock difference. `observer.sv:17` needs a module that no committed logic file defines. Scripts generate both, and `docs/rev-e/OBSERVER.md:7` links one of the scripts.
- Source: `reve/lab/pacing.py`, `reve/lab/observer.py`, `docs/rev-e/PACING.md:7`.
- Type: code reading, project simulation. Confidence: high.
- Affects: `reve/HANDOVER.md`.

**9. Most headline claims are tested only against saved results.**
- Value: of 15 claims, 1 has a check that would fail if it were false, 6 partly, 8 not.
- Source: [evidence.md](evidence.md), table.
- Type: code reading. Confidence: medium. The first review opened five rows.
- Affects: `docs/rev-e/VERIFICATION.md`.

**10. Two pulse limits were not rescaled for the 480 MHz timer.**
- Value: 240 and 5,360 counts should be 171 and 3,829 (× 4,000 ÷ 5,600). The smallest legal request is 256 on the old timer and 183 on the new one. The low limit latches from about 300 ns dead time (both switches off). The studied stages use up to 180 ns and do not trip it.
- Source: `prepared.h:300`; 180 ns from `reve/lab/learn.py:36-40`.
- Type: code reading, estimate. Confidence: high for the slip, medium for 300 ns.
- Affects: `prepared.h`.

## Contradictions with our pages

| File and line | It says | Source says |
|---|---|---|
| `docs/rev-e/MONITOR.md:1` | The FPGA can "independently" withdraw | Not with a stopped clock or no program. Its body admits part of this |
| `docs/rev-e/DISPATCH.md:7` | Limits the requested current | Refuses and latches (`regulate.h:90`) |
| `docs/rev-e/PRICE.md:15` | Prices the small chip | `OBSERVER.md:3` prefers the larger one |
| `reve/HANDOVER.md:12` | Timestamped measurements | Current and supply readings carry no time |
| `docs/rev-e/FINDINGS.md:18` | 160 sensor freezes | 32 devices, five times each (`RACK-STOP.md:36`) |

## What remains unknown

- The circuit between permit and the gates, and the monitor's clock, supply and reset.
- The size of the new current limit, and whether it still catches a dead sensor.
- Real sensor spread at 30 to 60 A, and real message loss rates.
- Whether to stop on one repeated reading or three.
- Whether 31 µs after a stopped clock is quick enough. For the brake, yes. A short circuit needs the analog cutoff.

## Experiment cards

| Question | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| When does the sum rule stop healthy drives? (finding 4) | Noise alone at 0 A, then gain errors of 0.3, 0.6, 1.4% | Gain alone: 48.8, 24.4, 10.5 A. Noise lowers these | No stops at 60 A with 0.6% | Light, high |
| Does permit fall when the monitor clock stops? (finding 1) | Freeze the clock at all 400 ticks | Never falls | Any fall without the veto | Light, high |
| Does one lost message block the button? (finding 3) | Drop one message, then try a full restart | Blocked until reset | Permission returns | Light, high |
| Is a repeated current record noticed? (finding 5) | Repeat it for 1, 3, 20 updates | Not noticed | Any refusal | Light, high |

## What changed after review

**First review, fixed:**
- "No false shutdown" rests on 3.8 s in one set. All sets total 87 s, across different versions. Another set stopped 0 of 704 healthy runs, and the newest 8 of 704.
- A dead drive timer is noticed in under 0.8 µs at best, 17.2 µs at worst.
- The early trip has false trips: 1 at 28.33 N·m with doubled noise, and 1 at 29.82 N·m with ordinary noise.

**First review, withdrawn:** "after any stop" five steps restore permission; at least 46 A flows "whatever the software does"; a current-sum limit of 1 to 2 A.

**Second review, fallen:**
- Numbering current readings in our moteus firmware. No queue there could hold an old reading.
- A separate path for the reason of a veto (finding 7). The stop is unaffected.
- The contradiction of 48 counts in `DISAGREEMENT.md:30` against 72 in the logic. `ADJACENT-TEST.md:8` chose 72 later.

**Second review, corrected:** a toggling permit adds to the level permit. It no longer replaces it.

## Corrected after the citation audit

All eleven corrections in the audit were checked at the source. None was rejected.

- **Findings 2, 4, 6, 7:** missing conditions and sources added.
- **Finding 5:** record types separated. We added that the request is numbered, which the audit left out.
- **Finding 8:** line 9 became line 7.
- **[SOURCES.md](SOURCES.md):** three rows corrected, and makers' links added.
- **Confidential sources, home paths, private names, long quotes:** a text search of every file in this folder found none.
