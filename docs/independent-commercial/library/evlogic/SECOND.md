# Second review of Revision E's logic: the count

**Nine changes stand, most in corrected wording. Two fell. None alters what we buy or build first.** Eight repair the written Revision E design. One describes what our stop boards already do.

Counted 2026-12-23. Votes are uphold:not upheld. Nothing was run. "Simulation" is the project's own. No Revision E hardware exists.

*Permit* is the monitor's "may run" wire. The *veto* removes permission without a clock. A *one-shot* is a timer that holds its output for a set time after each input edge.

## Changes that stand

| Finding | Final wording | Votes | Evidence | File |
|-|-|-|-|-|
| 1 | Keep the level permit. Add a second pin sending one full pulse per 16.67 µs period while running, into an outside one-shot of about 25 µs. Gates need both. The veto still acts directly | 3:0 | `rearm.sv:33-46`. At ±25%: 18.75 to 31 µs | `MONITOR.md` |
| 2 | 4.7 kΩ to ground on both pins. Recheck once the receiver is chosen | 3:0 | 138 µA × 4.747 kΩ = 0.655 V, under an assumed 0.8 V limit | `MONITOR.md` |
| 3 | Design the reset source. Read the fault record first, with a time limit, then reset | 3:0 | `renewal.sv:45,66-69`, `capture.sv:132-137` | `RENEWAL.md` |
| 4 | Test noise from 0 A, then noise with gain error up to 60 A. Replace the fixed 0.293 A limit with a fixed part plus a share of measured current | Test 3:0. New limit 2, one silent | At 0.36 A noise and no gain error, simulation stopped 98 of 98 healthy runs | `MONITOR.md` |
| 5 | Number and time-stamp Revision E's full-window current and supply readings, using the converter hardware | 2:1 | `observe.h:14-17` has neither. `TRACE.md` E09 already asks | `observe.h` |
| 6 | Store encoder faults shifted, as `regulate.h:35` does. Low priority | 3:0 | `advance.h:73`, `prepared.h:141` | Same two |
| 8 | Name the generating scripts in the handover. Then commit the generated logic | 3:0. The third wants only the note | No committed file defines `e_indexed` | `HANDOVER.md` |
| 9 | Keep planting each fault first on our stop boards, under full load | 2:1 | Objector: already done, 508 planted, 491 noticed | `STOPBOARD.md` |
| 10 | Scale both pulse limits: 240 to 171, 5,360 to 3,829. Low priority | 3:0 | `prepared.h:300`, × 4,000 ÷ 5,600 | `prepared.h` |

## Changes that fell

- **Numbering readings in our moteus firmware (5).** One vote. The other two found no queue that could hold an old reading. I checked `bldc_servo.cc:891-934`: it waits for ADC3, ADC4 and ADC5, never ADC1 or ADC2. Those two carry two phase currents. Checking their "finished" flags is an optional extra.
- **A separate path for the veto's reason (7).** One vote. The stop itself is unaffected.

## Clashes settled at the source

- **Give the recorder its own reset?** Not as a simple split. `capture.sv:39-49,91` counts periods from reset and flags missed data if the sample misses count 318.
- **Do stored samples always show the veto?** No. The wire is stored once per period at most (`capture.sv:138`), so a shorter veto can be missed.
- **Can the veto drive the one-shot's clear pin?** Only if the pulse pin is held low. Otherwise a rising clear can start a pulse (TI SCES586E, table 7-1).
- **48 against 72 counts?** No contradiction. `ADJACENT-TEST.md` chose 72 later.

## Undecided

| Question | What settles it |
|---|---|
| Size of the new current limit | A chosen sensor's noise and gain, then a run that also counts missed dead sensors |
| Is 31 µs quick enough after a stopped clock? | For the 24 to 32 ms brake, yes. For a short circuit, no: the analog cutoff must act. |
| Stop on one repeated reading, or three? | A light simulation of 1, 3 and 20 repeats |
| Tolerate one lost message? | A measured loss rate, before the reset is drawn |
| The 1, 6, 8 count of tested claims | Opening all 15 rows. |
