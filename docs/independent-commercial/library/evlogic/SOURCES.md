# Sources for the Revision E logic report

**Most of the evidence is the project's own source code. The outside sources support chip behaviour and a few methods.** All were read on 2026-12-23.

**How to read "Opened by".** *Repair*: the agent that wrote [REPORT.md](REPORT.md) opened it. *Review*: opened for [REVIEW.md](REVIEW.md). *Research*: opened for the page named. *Summary only*: read through an automatic page summary, not line by line. *Audit*: opened for the citation audit. *Second*: opened for [SECOND.md](SECOND.md) or its parts. Library paths are under `docs/datasheets/library/`, which is outside Git.

## Project source and pages

| Source | Part | Supports | Opened by | Type |
|---|---|---|---|---|
| `reve/controller/rtl/rearm.sv` | Whole file | Findings 1, 3, 7 | Research, review, repair | Code reading |
| `reve/controller/rtl/renewal.sv` | Whole file | Finding 3 | Research, review, repair | Code reading |
| `reve/controller/rtl/pace.sv`, `rim.sv` | Whole files | Findings 1, 3 | Research, review, repair | Code reading |
| `reve/controller/rtl/checker.sv` | Lines 60-69 | Finding 4 | Research, review, repair | Code reading |
| `reve/controller/rtl/capture.sv` | Lines 94-140 | Findings 3, 7 | Research, review, repair | Code reading |
| `reve/controller/rtl/monitor.sv`, `observer.sv`, `renewed.sv` | Whole files | Findings 1, 3, 8 | Research, review, repair | Code reading |
| `reve/lab/pacing.py`, `reve/lab/observer.py` | Parts that generate logic | Finding 8 | Research, review, repair | Code reading |
| `reve/lab/formal/restart.svh` | First 45 lines | What the restart proof covers | Research, review, repair | Code reading |
| `reve/controller/observe.h`, `prepared.h`, `angle.h` | Lines 8-17; 39-44 and 54-57; 22-26 | Finding 5 | Research, review, repair | Code reading |
| `reve/controller/prepared.h`, `advance.h`, `regulate.h`, `angle.h`, `current.h` | Fault codes, limits | Findings 6, 10 | Research, review, repair (parts) | Code reading |
| Other files in `reve/controller/` | Listed in [control.md](control.md) | Checks found sound, lower findings | Research | Code reading |
| `reve/tests/`, `reve/lab/*_proof.py` | Listed in [evidence.md](evidence.md) | Finding 9 | Research, review (part) | Code reading |
| `reve/evidence/logic-groups.csv` | Ordinary row | 226,560 periods, 3.8 s | Research, review, repair | Our simulation |
| `reve/evidence/logic-streams.csv` | Peak and delay columns | 18.36 A, 18.2 ms | Research, repair | Our simulation |
| `reve/evidence/earlier-summary.csv` | Rows `common`, `twice` | False trips at ordinary and doubled noise | Research, review, repair | Our simulation |
| `docs/rev-e/MONITOR.md`, `ADJACENT.md`, `DISAGREEMENT.md`, `RENEWAL.md` | Whole pages | Findings 1 to 4, contradictions | Research, review, repair | Project page |
| `docs/rev-e/OBSERVER.md`, `PACING.md`, `PRICE.md`, `DISPATCH.md`, `GATES.md`, `LEVER.md` | Quoted lines | Finding 8, contradictions | Research, repair (parts) | Project page |
| `reve/HANDOVER.md`, `docs/rev-e/VERIFICATION.md` | Whole pages | Contradictions, open failures | Research, repair | Project page |
| `docs/rev-e/FINDINGS.md`, `RACK-STOP.md:36`; `REQUIREMENTS.md:21` (repository root) | Relevant parts | Contradictions, 60 A goal | Research, repair (parts) | Project page |
| `docs/independent-commercial/topics/REVEINJOINT.md` | Lines 120-190 | 5 of 7 machines stopped by noise | Review, repair | Our simulation |
| `docs/independent-commercial/topics/REVENEW.md` | Lines 115-150 | 87 s, 0 of 704, 8 of 704 | Research, review, repair | Our simulation |
| `earlier-joint/noise-confirmation.json`, `n1-confirmation.json`, `x1-confirmation.json`, in `independent/commercial/studies/reveinjoint/results/` | Stopped runs and their alarm | Finding 4: 32 of 33, 96 of 98, 98 of 98 | Second, audit (first file), correction | Our simulation, not yet reviewed |
| `docs/rev-e/ADJACENT-TEST.md` | Line 8 | Why the logic uses 72 counts | Second, correction | Project page |
| `reve/lab/learn.py` | Lines 36-40 | Finding 10, 180 ns | Audit, correction | Code reading |

## Datasheets

| Source | Link or library file | Page or section | Supports | Opened by | Type |
|---|---|---|---|---|---|
| Lattice iCE40 UltraPlus, FPGA-DS-02008 2.4, February 2025 | [Link](https://www.latticesemi.com/view_document?document_id=51968), `ice40up.pdf` | pp. 26, 31, 32, 34, 38 | Pins before loading. 140 ms. 48 MHz oscillator ±10% (0 to 85 °C) or ±20% (−40 to 100 °C) | Review, repair | Maker's specification |
| Same, revision 2.0 | [University copy](https://pages.hmc.edu/brake/class/e155/fa23/assets/doc/FPGA-DS-02008-2-0-iCE40-UltraPlus-Family-Data-Sheet.pdf) | Same tables | Same values | Research, repair (pin and loading lines) | Maker's specification |
| Lattice iCE40 configuration, FPGA-TN-02001 3.4 | [University copy](https://iot-kmutnb.github.io/blogs/fpga/ice40_foss_tools/iCE40_Programming_Configuration_2022.pdf), `lattice_ice40_config_guide.pdf` | pp. 9, 14 | Pins go live 17 clocks after "loaded" on p. 9, 49 on p. 14. Wait past 49 | Research, repair | Maker's specification |
| Same, revision 3.5 | No copy found by the audit. Nothing relies on it | pp. 9, 15 | Same, unverified | Review | Maker's specification |
| Lattice ECP5, FPGA-DS-02012 3.4 | [Link](https://www.latticesemi.com/view_document?document_id=50461), `lattice-ecp5-ds-02012.pdf` | p. 93 | Pull-down during loading | Research, review, repair | Maker's specification |
| Lattice iCE40 memory, FPGA-TN-02002 1.7 | [Copy in an open hardware project](https://git.m-labs.hk/sinara-hw/Syrostan/raw/commit/9f7ffb77543082aeca68467ac170b4ccbaa33201/docs/iCE40/FPGA-TN-02002-1-7-Memory-Usage-Guide-for-iCE40-Devices.pdf), `lattice_ice40_memory_tn02002_1.7.pdf` | Section 3.6.1 | First memory read undefined | Research | Maker's specification |
| Lattice answer 4771 | [Link](https://www.latticesemi.com/en/Support/AnswerDatabase/4/7/7/4771) | Whole answer | iCE40 has no pull-down | Research, summary only | Maker's statement |
| TI TMCS1133, SBOSAG0E | [Link](https://www.ti.com/lit/ds/symlink/tmcs1133.pdf), `ti-tmcs1133.pdf` | pp. 1, 8, 9 | Gain error under 1.4% (p. 1; its parts on p. 8). 120 ns response is typical, with no maximum | Research, review, repair | Maker's specification |
| TI UCC27282, SNVSAQ5B | [Link](https://www.ti.com/lit/ds/symlink/ucc27282.pdf), `ti-ucc27282.pdf` | p. 5 | 1.5 µs typical disable time | Research, review, repair | Maker's specification |
| TI LMG1205, SNOSD37B | [Link](https://www.ti.com/lit/ds/symlink/lmg1205.pdf), `ti-lmg1205.pdf` | pp. 6, 7 | Input resistors, 50 ns maximum delay | Research, review | Maker's specification |
| TI TLV3201, SBOS561C | [Link](https://www.ti.com/lit/ds/symlink/tlv3201.pdf), `ti-tlv3201.pdf` | p. 5 | 55 ns comparator | Research | Maker's specification |
| TI SN74LVC1G123, SCES586E | [Link](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf), `sn74lvc1g123.pdf` | Section 7.3, table 7-1 | Retriggerable timer with a defined power-up state. A rising clear pin can start a pulse | Research, repair | Maker's specification |
| TI DRV8353, SLVSDY6A | [Link](https://www.ti.com/lit/ds/symlink/drv8353.pdf) | pp. 12, 53, 54 | Slow enable pin, 0.8 V input low | Research, review | Maker's specification |
| ST STM32G474, DS12288 Rev 6 | [Link](https://www.st.com/resource/en/datasheet/stm32g474re.pdf) | Table 89, p. 173 | 6 ns data hold | Research, review | Maker's specification |

## Papers, guides and other code

| Source | Section | Supports | Opened by | Type |
|---|---|---|---|---|
| [Hu and others, 2026](https://ira.lib.polyu.edu.hk/bitstream/10397/116302/1/Hu_Digital_Current_Control.pdf) | Abstract, introduction, motor table | Coupling with one reading per several pulses. It keeps the scheme and adds a controller | Research, review, repair | Measured, on a 3.75 mH motor |
| [Ganssle, debouncing guide](https://my.eng.utah.edu/%7Ecs5780/debouncing.pdf) | p. 4 | Switch bounce times | Research, review | Measured by one author |
| [TI SFFS222](https://ti.com/document-viewer/lit/html/SFFS222/GUID-A332A1A9-375C-43CE-9793-F305BF1229FA) | Section 6.3 | Watch a shared clock | Research (summary only), review | Maker's guidance |
| [Chen and others, FPGA 2010](https://www.eecg.utoronto.ca/~vaughn/papers/fpga2010_metastability.pdf) | Section 1, equations 8 and 15 | How late signals upset a register | Research | Theory and measurement, not Lattice parts |
| [arXiv 2406.06533](https://arxiv.org/pdf/2406.06533) | Causes of metastability | Ordinary simulation misses setup and hold faults | Research | Paper |
| [nextpnr `timing.cc`](https://raw.githubusercontent.com/YosysHQ/nextpnr/master/common/kernel/timing.cc) | Two functions | Asynchronous inputs left out of hold checks. The link follows a moving branch | Research and review, summary only | Code reading |
| [icestorm issue 76](https://github.com/YosysHQ/icestorm/issues/76) | Issue text | Early memory reads of zero | Research, summary only | User report |
| moteus `dfd74db6`, `fw/bldc_servo_control.h`; ODrive `3a2e4dd`, `foc.cpp` | Lines 1035-1223; 138-154 | How each shares limited voltage | Research, review | Code reading |
| [MathWorks current controller](https://www.mathworks.com/help/sps/ref/pmsmcurrentcontroller.html) | Page | Three ways to share voltage | Research, summary only | Vendor documentation |
| [Clang manual](https://clang.llvm.org/docs/UsersManual.html) | Fast-math flags | Bad-number checks can be lost | Research, summary only | Tool documentation |
| [Eypasch and others, 1995](https://pmc.ncbi.nlm.nih.gov/articles/PMC2550668) | Rule of three | Limits from zero failures | Research, summary only | Published method |
| [Knight, 1986](https://ntrs.nasa.gov/api/citations/19870002808/downloads/19870002808.pdf) | pp. 26-27 | Separate programs share errors | Research | Measured, other software |
| [Niedermayr and others, 2016](https://arxiv.org/pdf/1611.07163) | Results, RQ 2 | Tests that notice nothing | Research | Measured, other software |
| [Gurfinkel and Chechik](https://arxiv.org/pdf/1002.4616v1) | Introduction | Proofs that pass emptily. Its 20% figure is second-hand | Research | Paper |
| [SymbiYosys manual](https://raw.githubusercontent.com/YosysHQ/sby/main/docs/source/verilog.rst) | Assertions | Reachability checks exist | Research, summary only | Tool documentation |
| [Oberkampf, 2007](https://www.osti.gov/servlets/purl/1148246) | Slides 3 to 7 | Checking code is not checking the model | Research | Talk |

## Not opened

Nothing in the report relies on these: Koopman's checksum tables, Ginosar's synchroniser tutorial, Cummings' clock-crossing papers, Microchip's metastability report, the GCC manual, Intel AN 999 and the original Knight and Leveson journal paper. No Lattice figures for metastability were found. One research search returned other makers' parts, and the review's search was refused.
