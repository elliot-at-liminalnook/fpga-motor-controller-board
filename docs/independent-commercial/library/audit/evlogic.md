# Citation audit: evlogic

**The report's evidence holds. Eleven citations need a wording or page fix. None reverses a finding, and one finding turns out to be better supported than the report says.**

Audited 2026-12-23, 17:14 to 17:22, against [REPORT.md](../evlogic/REPORT.md) and [SOURCES.md](../evlogic/SOURCES.md). The auditor opened every source except the three under "Could not open or confirm". Nothing was run. Sums were repeated by hand.

## Score

| File | Checked | Right | Wrong | Could not open or confirm |
|---|---:|---:|---:|---:|
| REPORT.md | 42 | 34 | 8 | 0 |
| SOURCES.md | 51 | 45 | 3 | 3 |
| **Both** | **93** | **79** | **11** | **3** |

"Wrong" includes a missing condition, a wrong line or page, and a number without its source. The two files overlap, so 93 is a count of citations, not of separate sources.

- **Confidential marks:** none found by text search in the outside PDFs. Some carry an ordinary "proprietary" notice, and all are posted by their makers or authors.
- **Private details, home paths:** none in either file.
- **Quotes:** none over 15 words.
- **Links:** every outside link in SOURCES.md opened. Several datasheet rows give only a library file name, so an outside reader cannot follow them. Add the maker's link to those rows.

## Exact replacements

**W1. Finding 2, loading time.** The 140 ms is a maximum for a load that succeeds. The same data sheet says pins keep the pull-up until a proper download (p. 26). An empty or damaged memory therefore has no time limit. Replace "for up to 140 ms at the default loading speed" with:
> for up to 140 ms at the default loading speed if loading succeeds, and with no time limit if it fails

**W2. Finding 2, "below a 0.8 V input limit".** No source is given, and no receiving part is chosen. Replace "below a 0.8 V input limit" with:
> below 0.8 V, the input-low limit of our example gate driver (TI DRV8353, SLVSDY6A, p. 12)

**W3. Finding 4, TMCS1133 page.** The 1.4% is printed on p. 1. Page 8 gives the parts: 0.4% new, 0.5% over life, and 50 ppm/°C, which is 0.5% over 100 °C. Replace the Source line with:
> - Source: `checker.sv:68`; scale and 0.6% from `docs/rev-e/DISAGREEMENT.md:30`; TI TMCS1133, SBOSAG0E, p. 1, for 1.4% (its parts are on p. 8). That sensor is an example.

**W4. Finding 4, the simulation.** Two conditions are missing: a 0.3% error between phases, and that this is an earlier scoring. The study's `CONDITIONS.md:57` replaces the 0.09 A step with 0.145 and 0.36 A. The saved file also names the rule that fired, which makes the support stronger. Replace the Support line with:
> - Support: an earlier scoring of our joint simulation stopped 5 of 7 healthy machines at 0.09 A noise and 0.3% error between phases (`topics/REVEINJOINT.md:177,188`). This sum rule fired in 32 of the 33 stopped runs (`studies/reveinjoint/results/earlier-joint/noise-confirmation.json`, alarm `RETURN`). Newer runs use 0.145 and 0.36 A.

**W5. Finding 5, source.** `observe.h:14-17` shows only the current record. The supply and encoder fields are elsewhere. The short per-pulse record does carry a sequence and carrier number, so "current" is too broad. Replace the Value and Source lines with:
> - Value: 0 identity fields on the full-window current record and the supply voltage. The encoder record has 4. The short per-pulse current record has 2, filled in by the caller.
> - Source: `reve/controller/observe.h:14-17`; `prepared.h:41-43,54-57`; `angle.h:22-26`.

**W6. Finding 6, condition.** `prepared.h:141` stores the raw code only for the track and combine methods. Its full method goes through `regulate.h:35`, which is correct. `advance.h:73` always stores the raw code. Replace the Source line with:
> - Source: `advance.h:72-73`; `prepared.h:139-141`, for its track and combine methods only; codes at `angle.h:9-10` and `current.h:9-10`; done correctly at `regulate.h:35`.

**W7. Finding 7, "stored samples still show the veto wire".** The recorder looks at the wire once per period, at tick 328 (`capture.sv:138`). Without a recorded incident it keeps one period in 30, or every 0.5 ms (`capture.sv:114,140`). A shorter veto can leave no trace of the wire. Replace the last sentence of the Value line with:
> The stop still works. Stored samples show the veto wire only if it is still low at a stored sample, which may be 0.5 ms apart.

Replace the Source line with:
> - Source: `rearm.sv:33-45`; `capture.sv:114-117,138-140`.

**W8. Finding 8, line number.** Line 7 of `OBSERVER.md` links the script. Line 9 links the committed `observer.sv`. Replace "`docs/rev-e/OBSERVER.md:9` links one of them" with:
> `docs/rev-e/OBSERVER.md:7` links one of the scripts

**W9. SOURCES, `observe.h` row.** Same gap as W5. Replace the first two cells with:
> | `reve/controller/observe.h`, `prepared.h`, `angle.h` | Lines 8-17; 41-43 and 54-57; 22-26 |

**W10. SOURCES, `REQUIREMENTS.md`.** The row reads as if the file were in `docs/rev-e/`. It is in the repository root. Replace the first cell with:
> | `docs/rev-e/FINDINGS.md`; `REQUIREMENTS.md` (repository root) |

**W11. SOURCES, iCE40 "±10% oscillator".** That holds only for the commercial temperature range, 0 to 85 °C. The industrial range is ±20% (Table 4.11, p. 34). Replace "±10% oscillator" with:
> 48 MHz oscillator ±10% (0 to 85 °C) or ±20% (−40 to 100 °C)

## Every citation in REPORT.md

| # | Place | Citation | What the source shows | Verdict |
|---|---|---|---|---|
| 1 | Finding 1 | `rearm.sv:33-46` | `permit` falls at once only through the veto or reset. Everything else waits for a clock edge | Right |
| 2 | Finding 1 | `pace.sv:43` | Clock loss and expiry "remain external" | Right |
| 3 | Finding 2 | DS-02008 2.4, p. 26 | Weak pull-up before loading | Right |
| 4 | Finding 2 | DS-02008 2.4, p. 32 | 11 to 128 µA at 3.3 V; leakage ±10 µA. 138 µA × 4.747 kΩ = 0.655 V | Right |
| 5 | Finding 2 | DS-02008 2.4, p. 38 | 140 ms maximum, default speed | **Wrong: condition missing, W1** |
| 6 | Finding 2 | 0.8 V limit | No source given | **Wrong: uncited, W2** |
| 7 | Finding 2 | DS-02012 3.4, p. 93 | Pull-down during loading | Right |
| 8 | Finding 3 | `renewal.sv:44-50,66-70` | A second failed 1 ms slot sets `expired`, which clears only on reset. That is 2 ms after the last good message | Right |
| 9 | Finding 3 | `pace.sv:28` | Drift error latches | Right |
| 10 | Finding 3 | `rim.sv:30,96` | Both wheel faults latch | Right |
| 11 | Finding 3 | `rearm.sv:40` | Reset clears `reason` | Right |
| 12 | Finding 3 | `capture.sv:132-137` | Reset clears first cause, counts and index | Right |
| 13 | Finding 4 | `checker.sv:68` | Limit ±72. 6 × 100 A ÷ 2,048 = 0.293 A; 24.4 and 10.5 A follow | Right. Scale source added in W3 |
| 14 | Finding 4 | TMCS1133, p. 8 | Parts of the error, not the 1.4% | **Wrong page, W3** |
| 15 | Finding 4 | `REVEINJOINT.md:188` | 5 of 7 is there | **Wrong: conditions missing, W4** |
| 16 | Finding 5 | `observe.h:14-17` | Current record only | **Wrong: incomplete, W5** |
| 17 | Finding 6 | `advance.h:73` | Raw encoder code stored | Right |
| 18 | Finding 6 | `prepared.h:141` | Raw only for two of three methods | **Wrong: condition missing, W6** |
| 19 | Finding 6 | `regulate.h:35` | Code shifted by 8 bits | Right |
| 20 | Finding 7 | `rearm.sv:33-45` | Permission and reason use separate paths. 1 ÷ 41.67 ns = 2.4% per ns | Right |
| 21 | Finding 7 | `capture.sv:117` | Wire is in the status bits, sampled once a period | **Wrong: overstated, W7** |
| 22 | Finding 8 | `reve/lab/pacing.py` | Edits a copy of `monitor.sv` | Right |
| 23 | Finding 8 | `reve/lab/observer.py` | Writes `indexed.sv` from `rim.sv` | Right |
| 24 | Finding 8 | `observer.sv:17` | Uses `e_indexed`. No committed logic file defines it | Right |
| 25 | Finding 8 | `PACING.md:7` | Denied at period 163 at 100 ppm. 163 ÷ 60 kHz = 2.72 ms | Right |
| 26 | Finding 8 | `OBSERVER.md:9` | Links `observer.sv`, not a script | **Wrong line, W8** |
| 27 | Finding 9 | `evidence.md`, table | 15 rows: 1 yes, 6 partly, 8 no | Right. Rows counted, not repeated |
| 28 | Finding 10 | `prepared.h:300` | 240 not scaled. 0.08 × 4,000 − 192 × 4,000 ÷ 5,600 = 183 | Right |
| 29 | Contradictions | `MONITOR.md:1` | "independently" in the title | Right |
| 30 | Contradictions | `DISPATCH.md:7` | Says it limits the request | Right |
| 31 | Contradictions | `regulate.h:90` | Refuses. The caller latches it | Right |
| 32 | Contradictions | `DISAGREEMENT.md:30` | 48 counts | Right |
| 33 | Contradictions | `PRICE.md:15` | Prices the UP5K | Right |
| 34 | Contradictions | `OBSERVER.md:3` | Larger chip fits; small one misses two limits | Right |
| 35 | Contradictions | `HANDOVER.md:12` | "timestamped measurements" | Right |
| 36 | Contradictions | `FINDINGS.md:18` | 160 freezes. `RACK-STOP.md:36` gives 32 assemblies, five times | Right |
| 37 | After review | 3.8 s in one set | 226,560 ÷ 60,000 = 3.78 s, `logic-groups.csv` | Right |
| 38 | After review | 87 s over all sets | `REVENEW.md:126`, with a warning not to add versions | Right |
| 39 | After review | 0 of 704 | `REVENEW.md`, adjacent readings. A software replay | Right |
| 40 | After review | 8 of 704 | `REVENEW.md`, newest drives | Right |
| 41 | After review | 0.8 and 17.2 µs | `monitor.sv:47-48`. 413 ÷ 24 MHz = 17.2 µs | Right |
| 42 | After review | 1 false trip at 28.33 N·m | `earlier-summary.csv`, row `twice` | Right |

## Every citation in SOURCES.md

### Project rows

| Row | Checked | Verdict |
|---|---|---|
| `rearm.sv` | Whole file | Right |
| `renewal.sv` | Whole file | Right |
| `pace.sv`, `rim.sv` | Whole files | Right |
| `checker.sv` | Lines 60-69 | Right |
| `capture.sv` | Lines 94-137 | Right as a location. See W7 for the claim |
| `monitor.sv`, `observer.sv`, `renewed.sv` | Whole files | Right |
| `pacing.py`, `observer.py` | Generating parts | Right |
| `restart.svh` | First 45 lines | Right |
| `observe.h` | Lines 8-17 | **Wrong: incomplete, W9** |
| `prepared.h`, `advance.h`, `regulate.h`, `angle.h`, `current.h` | Codes and limits | Right |
| Other files in `reve/controller/` | No line given | Not confirmed (C2) |
| `reve/tests/`, `reve/lab/*_proof.py` | No line given | Not confirmed (C3) |
| `logic-groups.csv` | Ordinary row | Right |
| `logic-streams.csv` | 18.355 A and 18,183 µs | Right |
| `earlier-summary.csv` | Rows `common`, `twice` | Right |
| `MONITOR.md`, `ADJACENT.md`, `DISAGREEMENT.md`, `RENEWAL.md` | Cited lines | Right |
| `OBSERVER.md`, `PACING.md`, `PRICE.md`, `DISPATCH.md`, `GATES.md`, `LEVER.md` | Cited lines | Right |
| `HANDOVER.md`, `VERIFICATION.md` | Cited lines | Right |
| `FINDINGS.md`, `REQUIREMENTS.md` | 60 A goal is at `REQUIREMENTS.md:21` | **Wrong path, W10** |
| `REVEINJOINT.md` | Lines 120-190 | Right as a location. See W4 |
| `REVENEW.md` | Lines 115-150 | Right |

### Datasheets

| Source | What it shows | Verdict |
|---|---|---|
| iCE40 UltraPlus, DS-02008 2.4 | Revision and pages match | **Wrong: oscillator condition, W11** |
| Same, 2.0, university copy | August 2021. Same pull-up and 140 ms | Right |
| iCE40 configuration, TN-02001 3.4 | 17 clocks on p. 9, 49 on p. 14 | Right |
| Same, 3.5 | Not read | Could not open (C1) |
| ECP5, DS-02012 3.4 | p. 93, pull-down | Right |
| iCE40 memory, TN-02002 1.7 | Section 3.6.1, first read undefined | Right |
| Lattice answer 4771 | Pull-up only, no pull-down | Right |
| TMCS1133, SBOSAG0E | p. 1: under 1.4%. p. 9: 120 ns typical, no maximum | Right |
| UCC27282, SNVSAQ5B | p. 5: 1.5 µs, typical column | Right |
| LMG1205, SNOSD37B | p. 6: 100 to 300 kΩ. p. 7: 50 ns maximum | Right |
| TLV3201, SBOS561C | p. 5: 55 ns maximum, −40 to 125 °C, 5 V supply | Right |
| SN74LVC1G123, SCES586E | Section 7.3: retriggering, power-up reset | Right |
| DRV8353, SLVSDY6A | p. 12: 0.8 V, up to 1 ms to sleep. pp. 53-54: enable pin | Right |
| STM32G474, DS12288 Rev 6 | Table 89, p. 173: 6 ns minimum, slave output, range V1 | Right |

### Papers, guides and code

| Source | What it shows | Verdict |
|---|---|---|
| Hu and others, 2026 | Delay causes coupling; adds a controller; 3.75 mH motor | Right |
| Ganssle | p. 4: 1.557 ms average for 16 switches; 157 ms worst | Right |
| TI SFFS222, section 6.3 | A shared clock "should be monitored" | Right |
| Chen and others, 2010 | Section 1, equations 8 and 15. Measured on Stratix III | Right |
| arXiv 2406.06533 | Ordinary simulation usually misses setup and hold faults | Right |
| nextpnr `timing.cc` | Both functions skip asynchronous starts. Page summary only | Right |
| icestorm issue 76 | Zero up to cycle 36, correct from 37. Page summary only | Right |
| moteus `dfd74db6`; ODrive `foc.cpp` | Line ranges match | Right |
| MathWorks | Three choices | Right |
| Clang manual | Compiler may assume bad numbers never occur | Right |
| Eypasch and others, 1995 | 3/n, for n above 30 | Right |
| Knight, 1986 | Printed pp. 26-27, which are PDF pp. 29-30. Independence test at 99.5% | Right |
| Niedermayr and others, 2016 | RQ 2: 11.41% and 35.48% | Right |
| Gurfinkel and Chechik | 20% figure is quoted from a 1997 paper | Right |
| SymbiYosys manual | `cover` tests reachability | Right |
| Oberkampf, 2007 | Slides 4 and 6. Second author: Trucano | Right |

## Could not open or confirm

- **C1. FPGA-TN-02001 revision 3.5.** Lattice's own file address gave "not found", and no copy was found by search. Nothing in the report depends on it, because 3.4 says the same.
- **C2 and C3. Two group rows** point to lists in other pages instead of lines. This audit opened only the files that the report's findings name.

## Smaller points, not scored

- Finding 10 should name the source of its 180 ns: `reve/lab/learn.py:36-40`.
- The `FINDINGS.md:18` row should name `docs/rev-e/RACK-STOP.md:36` as the source of "32 devices, five times each".
- `earlier-summary.csv` also shows 1 false trip at ordinary noise, at 29.82 N·m. The report mentions only doubled noise.
- The nextpnr link follows the moving `master` branch. A fixed commit would keep it checkable.
- `REVEINJOINT.md` and its study are being edited today. Check W4 again before publishing.

## What this audit does not cover

It checks that sources say what the report claims. It does not rerun simulations, repeat the 15 test readings in `evidence.md`, or audit the other pages in the folder.
