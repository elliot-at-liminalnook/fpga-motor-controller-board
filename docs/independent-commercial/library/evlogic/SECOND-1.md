# Second review 1 of Revision E's logic: do the sources say what the report says?

**Yes, with four corrections. None of the five design changes should be dropped.** I opened every cited code line that carries a finding, and the cited Lattice and TI pages. The numbers are there. The biggest correction makes finding 4 stronger: reading noise trips the current-sum rule at any current, so testing only gain error at 20 to 60 A would miss the main cause.

Written 2026-12-23. Reading and hand sums only. Nothing was run. No Revision E hardware exists.

## Verdicts

| Finding | Change to our design | Verdict | My own evidence |
|---|---|---|---|
| 1. Stopped clock leaves permission on | Make permit a toggling signal with an outside timer | **Uphold** | `rearm.sv:33`: permit is the veto wire, `safe[1]` and the stored bit `running`. Only a clock edge clears `running` (lines 37-46). `pace.sv:43` and `monitor.sv:1-2` admit it |
| 2. Unloaded iCE40 pulls towards "allowed" | 4.7 kΩ from permit to ground | **Uphold with correction** | DS-02008 2.4, pp. 26, 32, 38 give the pull-up, 11 to 128 µA and 140 ms. But 140 ms covers a successful load only |
| 3. One lost message needs a full reset | Design the reset source. Read the record first | **Uphold with correction** | `renewal.sv:45,68-69` confirms the latch. It is deliberate, and one shared reset wire is the real design fault |
| 4. Current-sum rule may stop healthy drives | Test the current rules at 20 to 60 A | **Uphold with correction** | `checker.sv:68` confirms 72 counts. Our saved runs name this rule as the cause. Noise must be in the test |
| 5. Same current record accepted twice | Number and time-stamp every current reading | **Uphold with correction** | `observe.h:14-17` has no identity. The fast current record in `prepared.h:54-57` does carry a sequence number |
| 6. Wrong fault name | Keep encoder and control codes apart | **Uphold with correction** | Codes 1 to 128 collide. `advance.h:73` always does it. `prepared.h:141` does it only outside the full method |
| 7. Veto near a clock edge can lose its reason | Keep the reason on its own path | **Uphold with correction** | The path is real. "Stored samples still show the veto wire" is not guaranteed |
| 8. Committed logic cannot build the tested design | Commit the generated logic | **Uphold** | `observer.sv:17` uses `e_indexed`. No file in `rtl/` defines it. `reve/lab/observer.py:23-32` generates it |
| 9. Claims tested only against saved results | On stop boards, plant each fault first | **Uphold** | I recounted the table: 1 yes, 6 partly, 8 no. I checked rows 8 and 11 against the tests |
| 10. Pulse limit not rescaled | Scale the 240-count limit | **Uphold** | `prepared.h:300` is fixed at 240. My sums give 256, 183 and about 300 ns |

## Details

**1. Clock.** No correction to the claim. The toggle must come from the clocked logic, not from a wire that can stay high. The hard veto must still act without the timer, for example on the timer's clear input. TI's SN74LVC1G123 (SCES586E, sections 7.1 and 7.3) can be retriggered, cleared early, and starts up without a false pulse. Our stop board page already plans an "alive" timer (`topics/STOPBOARD.md:39,49`), so this copies a known idea.

**2. Pull-up.**
- The sum repeats: (128 + 10) µA × 4.7 kΩ × 1.01 = 0.655 V.
- **Correction:** 140 ms is the maximum time for a normal load. With a blank or damaged program memory the pins never leave the pull-up state, so there is no time limit. The resistor is needed for that case too.
- **The 0.8 V limit belongs to one driver**, the DRV8353 (its sheet gives 0.8 V as the highest low input). Others differ: LMG1205 has a falling threshold of at least 1.48 V (SNOSD37B, p. 6). UCC27282's enable pin turns off at 0.7 V minimum (SNVSAQ5B, p. 5), which leaves only 0.045 V. A smaller resistor is safer there.
- ECP5 pull-down is confirmed for general pins (DS-02012 3.4, p. 93).
- Lattice's product page still listed 2.4 as current. I found no newer revision.

**3. Reset.**
- One bad word sets `waiting`. At the next deadline the good word is refused because `waiting` is set, and `expired` is stored. Only `reset` clears it.
- `docs/rev-e/RENEWAL.md` calls these "sticky failures", so this is a chosen behaviour, not a slip. The cost is still real.
- **Correction to the change:** `observer.sv` and `renewed.sv` pass one `reset` to the permission reader and the recorder. Give the recorder its own reset, or the fix depends on somebody reading it in time. `docs/rev-e/MONITOR.md` already asks for the reason to be captured first.
- "No reset source is designed" is a search result. My search of `docs/rev-e` also found none.

**4. Current sum.**
- The limit repeats: 72 ÷ 12 × 100 A ÷ 2,048 = 0.293 A. The currents repeat: 0.293 ÷ (2 × 0.006) = 24.4 A and 0.293 ÷ (2 × 0.014) = 10.5 A.
- **Citation fix:** 1.4% is stated on p. 1 of the TMCS1133 sheet, without calibration. Page 8 gives the parts of it. With one calibration at room temperature TI says 0.9%, which gives 0.293 ÷ 0.018 = 16.3 A.
- **The report's support is stronger than it says.** The saved noise runs store the alarm name. In `reveinjoint/results/earlier-joint/noise-confirmation.json`, 64 of 66 alarms are `RETURN`, which `topics/WEAKOUT.md:113` names as the current-sum rule. Those runs also had 0.3% gain error, which the report leaves out.
- **Newer runs are worse.** `x1-confirmation.json`, written today, uses 0.36 A of noise in each reading, the maker's figure for moteus x1. All 98 healthy jobs with the monitor ended in `RETURN`. This is our simulation, not yet reviewed, and Revision E's own noise is unknown.
- **By hand:** averaging 12 readings and adding 3 phases gives 0.36 × √3 ÷ √12 = 0.18 A rms. The limit is only 1.6 times that, so it trips almost at once, at any current.
- **Correction to the change:** test noise and gain error together, from zero current up.

**5. Repeated record.**
- The full-window record holds sums, a count and a clip flag. Supply is one bare number. The encoder record has kind, serial, capture and received: 4 fields.
- **Correction:** `EPSample` carries sequence, carrier and permit, and `prepared.h:247` checks them. So the gap is the full-window current and the supply, not all current readings. Neither record carries a capture time.

**6. Fault names.** `EA_INTEGRITY` = 2 = `E_SEQUENCE` (`angle.h:9`, `current.h:9`). In the full method, `prepared.h:136` goes through `e_heading`, which shifts the encoder code (`regulate.h:35`). The tracker keeps its own fault, so a recorder that saves both can recover the name.

**7. Lost reason.** One clock is 41.7 ns, so 1 ns is 2.4%. The recorder samples the veto wire once per period, at tick 328 (`capture.sv:117,138`). A veto shorter than a period can miss that sample. If the reason is also lost, no incident starts, and the ring can be overwritten.

**8. Missing logic.** `docs/rev-e/PACING.md:7` gives denial at period 163 for 100 ppm. 163 × 16.67 µs = 2.72 ms.

**9. Saved results.** No test file contains 965. `test_regions.py:86` allows 5 µs where the claim is 3.071 µs. I did not re-judge the other rows.

**10. Pulse limit.** 0.08 × 5,600 − 192 = 256. 0.08 × 4,000 − 192 × 4,000 ÷ 5,600 = 183. Tripping needs 80 new counts, or 333 ns of correction. With a 0.9 V drop, 37.8 V and a 35 ns edge: 333 ÷ 1.048 − 17.5 = 300 ns of dead time. The 180 ns stage gives about 50 counts and does not trip.

## The contradictions table

- **Not a contradiction:** `DISAGREEMENT.md:30` says 48 counts because it is an earlier experiment. `ADJACENT-TEST.md:8` later chose 72 "for noisier signals". Mark the old page as superseded.
- **Confirmed:** the rows for `MONITOR.md`, `DISPATCH.md`, `PRICE.md`, `HANDOVER.md` and `FINDINGS.md`.

## What I did not check

- The papers in SOURCES.md. No design change rests on the papers.
- Thirteen of the fifteen rows behind finding 9.
- Whether any saved result repeats.
