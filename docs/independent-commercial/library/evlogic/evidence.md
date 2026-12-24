# Revision E evidence audit: would each named test fail if its claim were false?

**Mostly no. Of 15 headline claims, one has a check that would fail for the right reason, six are partly checked, and eight are only checked against their own saved results.** The saved results are carefully kept, and I found no headline number that disagrees with its file. But the routine test run would pass just the same if the original simulation had been wrong.

Written 2026-12-23. This is a reading audit. No test, proof or simulation was run for it. Every Revision E number here is simulation or an estimate. Nothing has been measured on hardware.

## How I judged a test

I asked one question of each claim: *if this were false when it was recorded, what would turn red today?*

- **Yes:** a check works the answer out again, and a planted mistake is shown to be caught.
- **Partly:** some of the mechanism runs live, but the headline number is read from a saved file.
- **No:** the test opens a saved table, checks its hash (a fingerprint of the file) and compares counts with constants typed into the test.

A "No" does not mean the claim is wrong. It means the test cannot tell you.

There is a second route. Most experiment scripts in `reve/lab` recompute their tables and compare them byte for byte with the saved ones (`compare()` in `reve/lab/records.py`). That catches a result that does not repeat. It cannot catch a wrong model, because the same model runs both times. The routine launcher says it does not rerun the research program (`reve/README.md`, section "Rebuild the report").

## The 15 claims

| # | Claim (page) | Named check | Would it fail if false? |
|---|---|---|---|
| 1 | One host prediction must miss a leg by at least 9.088 A (`FINDINGS.md:15`) | `test_landing_check.py`, host prediction test | **No.** Reads saved currents. The arithmetic is right: (29.292 − 11.116) A ÷ 2 = 9.088 A |
| 2 | The local checker stayed within 1 mA on 32 landings (`FINDINGS.md:15`) | `test_landing_check.py`, two tests | **Partly.** Limits and latching run live. The 1 mA and 32 of 32 are read from a file |
| 3 | 95 of 96 finger trials pass; a 0.39 gram-force offset fails them all (`FINDINGS.md:16`) | `test_observation.py` | **No** for both counts. The sensor filter and message reader do run live |
| 4 | Learning the load cut error from 4.61° to 0.34° (`FINDINGS.md:17`) | `test_dynamics.py` | **No.** Neither figure is asserted. It checks that all 48 saved cases improved, by any amount |
| 5 | Extra time avoids clipping, but 21 of 48 moves overrun (`FINDINGS.md:17`) | `test_retimed.py` | **No** for the counts. The planner's own current limit is tested live |
| 6 | An optical check caught 160 freezes; cutting drive alone lost 160 of 160 (`FINDINGS.md:18`) | `test_landing_check.py` | **Partly.** The detector runs live on four short sequences. Both 160s are read from files |
| 7 | An earlier trip removed 576 of 576 over-limit cases (`FINDINGS.md:51`) | `test_lever.py` | **Partly.** The worst-case trip current is recomputed live. The 576 is read from a file |
| 8 | The prepared controller passed 965 of 1,008 motions (`FINDINGS.md:52`) | `test_short.py`, `test_resolution.py` | **No.** The controller code runs live on a few cases, but 965 appears in no test. The 1,008 saved rows are only compared with another saved copy |
| 9 | The larger logic chip fits, the small one does not (`FINDINGS.md:53`) | `test_observer.py` | **No.** Reads six saved placement reports |
| 10 | Commands by 334 µs, state by 448 µs, logs by 716 µs (`FINDINGS.md:101`) | `test_regions.py` | **Partly.** The first two are recomputed from a separate formula. The 716 µs is not asserted |
| 11 | Motors update within 3.071 µs of each other (`FINDINGS.md:103`) | `test_regions.py` | **No.** The test allows 5 µs, so a true 4.9 µs would pass |
| 12 | Permission cannot outlive its 2 ms limit (`VERIFICATION.md:9`) | `renewal_proof.py`, `monitor_proof.py` | **Yes, when the proof is rerun.** The routine tests read only its saved verdict |
| 13 | The recorder keeps 150 samples before and 50 after a fault (`FINDINGS.md:105`) | `test_recorder.py`, `test_journal.py`, `store_proof.py` | **Partly.** Damaged messages are tested live. The proof has no planted mistake |
| 14 | Tuning raised landings from 60 of 64 to 64 of 64 (`FINDINGS.md:92`) | `test_shoe.py` | **No.** Reads saved cases. No test names the landing law, `stance.h` |
| 15 | $268.62 per drive, about $1,204 installed (`FINDINGS.md:113`) | `test_gate_paths.py`, `test_shopping.py` | **Partly.** The drive price is rebuilt live from the saved offers. The $1,204 is not asserted |

## What it would change in our design

1. **Say "matches its saved result", not "tested", for the eight "No" rows.** This applies wherever our pages quote them.
2. **Build our stop-board tests the other way round.** For each rule, first plant the fault the rule exists for and watch the test fail. Then fix the code. The untracked `reve/tests/test_planted.py` already does this for three controller headers.
3. **Commit those untracked tests.** They hold 19 planted mistakes and the six known open failures. They are the strongest evidence of this kind in the project, and a fresh copy does not have them.
4. **Give every stop result a do-nothing control and an expected answer by hand.** Finding 6 shows why.
5. **Report the number of separate simulated devices, not the number of trials.** Finding 7 shows how much this matters.
6. **Nothing here changes the advice to buy moteus drives.** The same weakness applies to our own simulations, and `STATUS.md:90` already says so.

## Findings

**1. Most of the test suite checks saved files.**
- Value: 96 of 133 tracked test modules open saved evidence. 71 of 133 call a hash check. About 32 of 133 directly build or run native code or a numerical solver. The groups overlap.
- Source: text search of `reve/tests/test_*.py`; the shared check is `match()` in `reve/tests/test_hot.py`.
- Type: code reading. Confidence: medium, because a text search can misplace a module that runs code indirectly.
- Affects: `docs/rev-e/VERIFICATION.md`, `reve/HANDOVER.md`.

**2. The project's own integrity tool says the same.**
- Value: `readback.py` ends by printing "Integrity and presence only." It checks hashes, links and missing files.
- Source: `reve/lab/readback.py`, `validate()`.
- Type: code reading. Confidence: high.
- Affects: `reve/HANDOVER.md:41`, which lists 337 receipts under "Engineering results".

**3. No tracked test names a logic simulator or prover.**
- Value: 0 of 133 modules mention Verilator, Yosys, SymbiYosys or a `.sv` file. Claims about the monitor, permission reader, recorder and logic fit therefore rest on saved verdicts in a routine run.
- `logic_proof` and `storage_proof` are named in no unit test. Only the hash audit covers them.
- Source: text search of `reve/tests`; `reve/lab/verify_study.py`, `prepare()`.
- Type: code reading. Confidence: high for direct mentions, medium for indirect use.
- Affects: `VERIFICATION.md:9` (V1), `:16` (V8), `:17` (V9).

**4. The permission proofs are the best evidence in the set.**
- Value: 22 jobs for the monitor: four proofs, three reachability checks and 15 broken copies that had to fail. The permission reader adds two proofs and two broken copies. One of those lengthens the timer by a single clock and is caught.
- One broken copy survived at first. The authors then proved it was equivalent instead of hiding it.
- Limits: the proofs assume a reset on the first clock and a working clock. They say nothing about the switches turning off.
- Source: `reve/lab/monitor_proof.py`, `reve/lab/renewal_proof.py`, `reve/evidence/logic-proof.csv`, `reve/evidence/renewal-proof.csv`, `docs/rev-e/MONITOR.md` ("What the proofs cover").
- Type: code reading of saved results. Confidence: high that the method can fail; the verdicts were not rerun.
- Affects: `VERIFICATION.md:9`.

**5. The recorder proof lacks that safeguard.**
- Value: one job, zero broken copies, zero reachability checks. Several of its rules have the form "if frozen and writing, then…". Such a rule passes without meaning anything if the "if" never happens. This is called a vacuous pass.
- In its favour: separate simulations did reach frozen histories, so an empty proof is unlikely. It is unproven, not suspected wrong.
- Outside evidence: IBM researchers, as quoted in a later paper, saw "typically 20% of specifications pass" vacuously ([Gurfinkel and Chechik](https://arxiv.org/pdf/1002.4616v1), introduction). SymbiYosys has a separate `cover` mode that shows a state can be reached ([manual source](https://raw.githubusercontent.com/YosysHQ/sby/main/docs/source/verilog.rst)).
- Source: `reve/lab/store_proof.py`, `reve/lab/formal/capture.svh`, `reve/evidence/storage-proof.csv`.
- Type: code reading. Confidence: high that the checks are absent.
- Affects: `docs/rev-e/CAPTURE.md`, `FINDINGS.md:105`.

**6. "160 of 160 legs ran out of travel" was close to certain before the run.**
- By hand: an unsupported leg falls 65 mm from rest in √(2 × 0.065 m ÷ 9.81 m/s²) = 0.115 s. The window is 0.4 s.
- Even if the motor's inertia slowed it, reaching 65 mm in 0.4 s needs only 2 × 0.065 ÷ 0.16 = 0.81 m/s². That is 8% of gravity.
- So the result confirms that a leg needs support. It does not measure how good a quick shutdown is. The useful evidence is the delay table: 160, 159, 98 and 17 of 160 caught at 5, 10, 20 and 30 ms with an ideal spring and damper.
- Support for the table: our own leg model, given the same spring and damper, caught 145, 144, 73 and 5 of 160 at those delays. It shows the same cliff between 10 and 30 ms (`topics/LANDCATCH.md:296`). I did not check how separate the two models are.
- Limit: my fall-time estimate ignores friction and ground contact.
- Source: `reve/evidence/rack_stop-summary.csv` (row `bare`), `docs/rev-e/RACK-STOP.md`.
- Type: estimate plus code reading. Confidence: medium-high.
- Affects: `FINDINGS.md:18`.

**7. The trial counts overstate how much was sampled.**
- Value: the 160 freezes are 32 simulated devices at five freeze times. `RACK-STOP.md` says so and draws no failure rate from them. `FINDINGS.md` leaves that out.
- By hand: with no failures in *n* independent trials, the true failure rate can still be up to about 3 ÷ *n* at 95% confidence. For 32 devices that is 9%. For 64 it is 4.7%. For 160 it would be 1.9%, which is not earned here.
- This only covers devices drawn from the assumed spread of parts. Real parts may differ.
- Source for the rule: [Eypasch and others, BMJ 1995](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668), which gives it for *n* above 30.
- Type: estimate. Confidence: high for the arithmetic.
- Affects: `FINDINGS.md:15`, `:18`, `:92`.

**8. 60 of 64 against 64 of 64 is a small difference.**
- By hand: both settings met the same 64 devices. Four differ, all in the same direction. The chance of that from a coin toss is 2 × (½)⁴ = 0.125, so it misses the usual 0.05 mark.
- The drop in final speed, 40.1 to 5.69 mm/s, is stronger evidence for the tuning than the count. The cost was real too: peak ground load rose from 310 to 324 N.
- Source: `reve/evidence/leg_gain_fresh-scores.csv`; `reve/tests/test_shoe.py`, last test.
- Type: estimate from saved results. Confidence: high.
- Affects: `FINDINGS.md:92`.

**9. The checker and the controller share more than a sensor.**
- Value: the "independent" integer checker has the same landing law, load (8 kg), lever (140 mm), ratio (12:1) and motor constant (0.083 N·m/A) built in. The simulation hands both the same sensor message.
- So the 1 mA match shows that two programs agree on one law. It does not show that the law suits the landing. The project's own runs prove the point: with both sensors frozen, 32 of 32 legs failed with no alarm.
- The page does disclose this. The headline does not.
- Outside evidence: a University of Virginia report on seeded faults tested whether pairs of programs fail independently. Every pair with enough data rejected independence at 99.5% confidence ([Knight, 1986](https://ntrs.nasa.gov/api/citations/19870002808/downloads/19870002808.pdf), pp. 26–27).
- Source: `reve/controller/land_check.h`, `reve/lab/land_check.hpp`, `reve/evidence/land_check-summary.csv` (rows `shared`, `both`).
- Type: code reading. Confidence: high.
- Affects: `FINDINGS.md:15`, `VERIFICATION.md:9`.

**10. The earlier trip leaves about 28 ns, and one side effect is not asserted.**
- By hand: 72 − 71.651 = 0.349 A. At 12.34 A/µs that is 28 ns.
- At the higher push (29.82 N·m) a healthy peak of 42.80 A sits above the earliest possible trip of 42.07 A. One of 24 normal cases per setting could therefore trip falsely. At the recommended 28.33 N·m the peak is 40.91 A and there are none.
- `LEVER.md` discloses this. `test_lever.py` checks none of it, so a change that brought false trips back would need the hash check to notice.
- The 576 cases also use 12 devices, so finding 7 applies.
- Source: `reve/evidence/earlier-summary.csv` (column `nuisance`), `reve/lab/earlier.py` lines 61 and 96, `docs/rev-e/LEVER.md`.
- Type: code reading plus estimate. The 24 is 12 devices at two speeds. Confidence: high.
- Affects: `FINDINGS.md:51`.

**11. The network times are sums of allowances.**
- By hand, for commands: 20,000 + 54,912 + 51,360 + 12,000 + 4 × 42,620 + 25,000 = 333,752 ns. This matches the file.
- For state: 40,000 + 2 × (54,912 + 51,360 + 12,000) + 170,480 = 447,024 ns. This matches too.
- The test would catch an arithmetic slip. It cannot catch a wrong allowance, such as 25 µs for a drive to check a command. `REGIONS.md` calls them proposed reservations.
- Sensitivity from the same table: one unrelated packet on each path moves the last log to 987 µs, and three move it to 1,751 µs.
- Source: `reve/evidence/regions-all.csv`, `reve/tests/test_regions.py` (independent duration test).
- Type: estimate, recomputed by hand. Confidence: high for the sum, low as a forecast of hardware.
- Affects: `FINDINGS.md:101`.

**12. The small logic chip lost by 2.3 points on a house rule.**
- Value: 4,346 of 5,280 cells is 82.3%. The rule is 80%. It met the internal clock target on all three placements (29.3 to 33.2 MHz against 29). One of three missed an outside timing estimate by 1.18 ns.
- "Fit" for the larger chip also has a gap. The test itself requires hold time, the time a signal must stay steady after the clock edge, to be recorded as "unknown".
- Source: `reve/evidence/observer-fit.csv`, `reve/lab/fabric.py` (`placement`), `reve/tests/test_observer.py`.
- Type: our tool output, read from file. Confidence: high.
- Affects: `FINDINGS.md:53`.

**13. Some test plans demonstrably came before their results. Others cannot be shown to.**
- Value: Git shows the plan committed first for the landing check (9 minutes earlier), the optical strip (14), the drive cut (11), permission renewal (8) and the monitor (31).
- Plan and results share one commit for the finger, tuned landing, load learning, retiming, network, clock dates, setup, earlier trip and recorder. That proves nothing wrong. It only means Git cannot confirm the order.
- Source: `git log --reverse` on each plan and its table.
- Type: repository history. Confidence: high.
- Affects: `docs/rev-e/EVALUATION.md`, which asks for frozen plans.

**14. Six known failures live outside Git.**
- Value: the handover counts six expected failures: dead, stuck or half-scale current readings, a frozen angle, and wrong start-up scale. Those tests are in `test_live.py` and `test_setup_live.py`, which are untracked.
- By my count the untracked files hold 19 tests, which matches 569 − 550.
- Source: `git status`; `reve/HANDOVER.md:39`; the files themselves.
- Type: code reading. Confidence: high.
- Affects: `VERIFICATION.md:18` (V10).

**15. This kind of gap is common in ordinary software.**
- Value: in a study of open-source Java projects, tests ran code but noticed nothing when its logic was removed in 11.41% of methods for unit tests and 35.48% for whole-system tests, on average.
- This is a comparison, not a measurement of Revision E.
- Source: [Niedermayr, Juergens and Wagner, 2016](https://arxiv.org/pdf/1611.07163), results for RQ 2.
- Type: measured, on other software. Confidence: high for the figure, low for how it carries over.
- Affects: our own test plans.

## Contradictions with our existing pages

| File and line | What it says | What the source says |
|---|---|---|
| `docs/rev-e/FINDINGS.md:18` | "a fresh set of 160 paired sensor freezes" | 32 devices at five times each. `RACK-STOP.md` warns against reading a failure rate from them |
| `docs/rev-e/FINDINGS.md:53` | The small chip "lost the required reserve" | True, by 82.3% against a project rule of 80%. It met the internal clock target |
| `docs/rev-e/VERIFICATION.md:18` | Lists "automated tests" as evidence for reproduction | Right for reproduction. The page does not say most of them read saved results |
| `reve/HANDOVER.md:41` | "Repeated 16 selected comparisons" | I found no list of which 16 in the handover or the Revision E pages |
| `docs/independent-commercial/RECOMMENDATION.md:114` | An ideal spring and damper "caught 159 of 160 legs" within 10 ms | Correct count, but 32 devices. With 10% more stiffness and 20% less damping it caught 111 |

I checked these headline figures against their saved tables and they agree: 9.088 A (from the constants in the test), 95 of 96, 80.46 and 5.98 mrad (from `SPIN.md`), 21 of 48, 160 of 160, 576 of 576, 306 of 576, 965 of 1,008, 333.75, 447.02 and 715.82 µs, 3.071 µs, and 60 against 64 of 64. The installed price also adds up: 268.62 + 288.72 + 41.00 + 41.03 + 253.00 + 44.42 + 267.10 = $1,203.89.

## What remains unknown

- **Whether the saved results still repeat today.** I ran nothing.
- **Whether any model matches hardware.** A Sandia talk separates checking that code matches its model from judging the model itself ([Oberkampf, 2007](https://www.osti.gov/servlets/purl/1148246), slides 4 and 6). Everything here is the first kind.
- **Which 16 comparisons were repeated** before the handover.
- **Whether the recorder proof is empty in any part.**
- **How many planted mistakes the other controller headers would survive.** Only `current.h`, `observe.h` and `angle.h` have a planted-bug test. No test file mentions `stance.h` or `transition.h` by name.
- **Claims I did not audit:** wheel, balance, thermal, four-axis energy, brushed drive and setup. The last three rows of the `FINDINGS.md` cost table were not checked either.

## Experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

**A. Plant mistakes in the landing checker and optical detector.**
- Question: do the live tests notice?
- Why it matters: claims 2 and 6 rest on `land_check.h` and `rack.h`, and our own stop board will need similar code.
- Method: copy `test_planted.py`. Break one line at a time: tolerance 2 to 20 mA, remove the latch, swap the direction, change 44 to 40 in the law, skip the lease check.
- Expected by hand: the tolerance, latch and lease changes are caught by the short C test. The change from 44 to 40 is probably missed, because that test never feeds a landing through the law.
- Would change our minds: every change caught.
- Load: light. Priority: **high**.

**B. Rerun the proofs and add what the recorder proof lacks.**
- Question: do the saved verdicts repeat, and is the recorder proof meaningful?
- Why it matters: it is the only "Yes" row, and the routine run never exercises it.
- Method: run `monitor_proof`, `renewal_proof` and `store_proof`. For the recorder add three reachability checks (frozen, pinned, cleared) and four broken copies.
- Expected by hand: verdicts repeat, all three states are reachable, all four copies fail.
- Would change our minds: an unreachable state or a surviving copy.
- Load: heavy (the listed limit is 1,200 s for the monitor set). Priority: **high**.

**C. Rebuild a second headline with a separate model.**
- Question: does another "No" claim survive a model written without looking at the first one?
- Why it matters: this is the only cheap check that can expose a wrong model. The landing catch may already have had it (finding 6).
- Method: take claim 4, learning the load. Write a one-motor, one-inertia model from the numbers in `SPIN.md` only. Compare fixed gains with learned gains plus acceleration and drag correction.
- Expected by hand: the page's own ratio is 80.46 ÷ 5.98 = 13 times less error. A separate model should show at least a severalfold drop.
- Would change our minds: less than a twofold drop.
- Load: light. Priority: **medium**.

**D. Tie each headline number to its table.**
- Question: could a page drift from its evidence unnoticed?
- Why it matters: 965, 4.61°, 0.34°, 3.071 µs, 716 µs and $1,204 appear in no test.
- Method: a small list of page, number, table, column and rounding. A test recomputes each one.
- Expected by hand: all agree today, as in the check above.
- Would change our minds: any mismatch.
- Load: light. Priority: **medium**.

**E. Check one model against a real motor.**
- Question: does the simulated current loop predict a measured current step within a stated error?
- Why it matters: no amount of rerunning answers this.
- Method: use a published recording if one has enough detail. Otherwise wait for separately authorised bench work with an unloaded, guarded, low-energy motor.
- Expected by hand: not given, because the motor is not chosen.
- Would change our minds: an error larger than the margin a claim relies on. For the earlier trip that is only 28 ns.
- Load: hardware. Priority: **high, once authorised**.

## Sources opened

**Project files read in full or in the parts named above**
- `reve/HANDOVER.md`, `docs/rev-e/FINDINGS.md`, `docs/rev-e/VERIFICATION.md`, and the opening part of `reve/README.md`.
- Tests: `test_landing_check`, `test_observation`, `test_dynamics`, `test_retimed`, `test_lever`, `test_short` (first part), `test_resolution`, `test_observer`, `test_regions`, `test_renewal`, `test_monitor`, `test_recorder`, `test_journal`, `test_shoe`, `test_gate_paths` (first part), `test_shopping`, `test_hot`, `test_isolation`, `test_evidence_page` (first part), and the untracked `live`, `test_live`, `test_planted`, `test_programs`, `test_setup_live`.
- Scripts: `verify_study`, `readback`, `records`, `land_check` (`.py` and `.hpp`), `monitor_proof`, `renewal_proof`, `store_proof`, and parts of `regions` and `fabric`.
- Controller: `land_check.h`, `transition.h`, part of `capture.sv`, and four of the `formal/*.svh` property files.
- Result pages, mostly their opening sections: LAND-CHECK, RACK, RACK-STOP, LEVER, SPIN, PORT-HAND, REGIONS, ARRAY, MONITOR, RENEWAL, CAPTURE, JOURNAL, OBSERVER, VETO-TIME, HOT, PRICE, EVALUATION.
- `REQUIREMENTS.md`: searched only, for its Revision E entries.
- Our own `RECOMMENDATION.md` (line 114), `STATUS.md` (lines 60 to 95) and `topics/LANDCATCH.md` (lines 285 to 320).

**Outside sources**
- [Niedermayr, Juergens, Wagner 2016](https://arxiv.org/pdf/1611.07163): searched the text; read the results for RQ 1 and part of RQ 2.
- [Knight 1986, NASA progress report](https://ntrs.nasa.gov/api/citations/19870002808/downloads/19870002808.pdf): title pages and the independence test on pp. 26–27.
- [Gurfinkel and Chechik, vacuity](https://arxiv.org/pdf/1002.4616v1): searched the text; read parts of the abstract and introduction. The 20% figure is theirs quoting Beer and others, 1997, which I did not open.
- [SymbiYosys manual source](https://raw.githubusercontent.com/YosysHQ/sby/main/docs/source/verilog.rst): the section on assertions, through a page summary.
- [Eypasch and others, BMJ 1995](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668): through a page summary.
- [Oberkampf 2007, Sandia slides](https://www.osti.gov/servlets/purl/1148246): slides 3 to 7.
- [Pseudo-tested methods, follow-up study](https://arxiv.org/abs/1807.05030): abstract only, not used.

**Could not open**
- Knight and Leveson's original 1986 journal paper: one copy timed out, and I did not follow another copy's redirect. I used the NASA report instead.
- The hosted SymbiYosys manual timed out. I used its source file.
- `land_check-signals.csv.gz` could not be read with the tools allowed here, so 11.116 A and 29.292 A come from `LAND-CHECK.md`.
