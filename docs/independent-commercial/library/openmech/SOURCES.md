# Sources for the open gears, motors and brakes report

All were read on 2026-12-23. "Opened by" says who really read the passage: **P** the writer of this report, **V** the reviewer, **R** a researcher. "Extract" means that a page tool summarised the page, so wording and omissions are less certain. No file was saved into `docs/datasheets` for this work.

## Used in REPORT.md

| Source | Section or page | Supports | Opened by | Evidence type |
|---|---|---|---|---|
| [arXiv 2611.24142](https://arxiv.org/abs/2611.24142), BiPathCPG | VI-E; Table II | Finding 1; second-hand numbers in finding 4 | P, V, R: PDF text | Measured; Table II is a literature table |
| [Roozing and Roozing, ICRA 2024](https://files.energiazero.org/cartelle/meccanica/riduttori/2023_cycloidal_drive_nonpinwheel.pdf), copy on a third-party site | III-C, IV-B, IV-C, IV-E, V; Tables II to IV | Finding 2 | P, V, R: PDF text | Measured; torque from motor current |
| [Twente 2023 file list](https://api.github.com/repos/geez0x1/2023-cycloidal-drive-nonpinwheel/git/trees/HEAD?recursive=1), [repository](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel), [outline script](https://raw.githubusercontent.com/geez0x1/2023-cycloidal-drive-nonpinwheel/HEAD/design_tools/nonpinwheel/cycloidal_nonpinwheel_Fusion360.py) | Whole tree: 49 files | Finding 3; MIT licence | P: extract. No CAD opened. The script: second reviewers | File listing; code reading |
| [Twente 2023 issue 1](https://github.com/geez0x1/2023-cycloidal-drive-nonpinwheel/issues/1) | Whole issue | Finding 3 | P: extract | User report |
| [Twente 2025 file list](https://api.github.com/repos/geez0x1/2025-cycloidal-drive-antibacklash/git/trees/HEAD?recursive=1), [README](https://github.com/geez0x1/2025-cycloidal-drive-antibacklash), test-script README | Whole tree and pages | Finding 4; CC BY-SA 4.0 | P: extract. No CAD or notebook opened | File listing |
| [RMM8463 data sheet](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/RMM8463-2E-Spec-V1.0.pdf) | The one sheet | Finding 5: back-EMF, torque constant, play | P, V, R: picture | Maker's specification |
| [RMM8463 test report](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM8463/test/en/RMM8463-2E-Test-Report-V1.0.en.pdf) | pp. 1, 2, 4, 5 | Finding 5: torque, heat, mass | P, V, R: PDF text | Maker's own test |
| [RMM10062 data sheet](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/RMM10062-2E-Spec-V1.0.pdf) | The one sheet | Check of how back-EMF is defined | P, V, R: text and picture | Maker's specification |
| [ROMOMO file list](https://api.github.com/repos/Roboparty/ROMOMO/git/trees/HEAD?recursive=1) | Whole tree | Finding 5: no firmware or parts list | P: extract. STEP files not opened | File listing |
| [RMM10062 drawings](https://raw.githubusercontent.com/Roboparty/ROMOMO/master/modules/RMM10062/RMM10062-2E-Hardware-Drawings.pdf) | Sheets 3, 4 | The circuit diagram; the withdrawn reset-pin claim | V, R: picture and text | Design file reading |
| [Running-knee paper, 2013](https://power.me.gatech.edu/wp-content/uploads/2021/01/elliotsawickiherr_ICORR_2013_kneerunexo-2.pdf) | Table I; II-A | Finding 6 | P, V, R: PDF text | Authors' specification |
| [Disc brake project page](https://hackaday.io/project/169807) | Brake description | Finding 7 | V, R: extract | User report |
| [WPI thesis, 2020](https://digital.wpi.edu/downloads/g732dc43p?locale=en) | pp. 65 to 69 | Finding 7 | V, R: PDF text | Measured, one unit |
| [Open-Source Leg licence page](https://opensourceleg.org/about/) | Licensing section | Finding 8 | P, V: extract | Maker's statement |
| [Open-Source Leg hardware page](https://opensourceleg.org/hardware) | Specification table | Finding 8: speed | P, V, R: extract | Maker's specification |
| [Open-Source Leg v2 paper](https://par.nsf.gov/servlets/purl/10562258) | Design section; simulated walking | Finding 8: 98.4 N·m, 45 mm belt | P, V, R: PDF text | Measured |
| [Open-Source Leg v1 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7581510) | Table 1, footnote d; heat test | The 10 A correction | P, V, R: extract. Last 13% not read | Calculated; heat measured |
| [arXiv 2504.17249](https://arxiv.org/html/2504.17249v1), Berkeley | IV-C | Finding 9 | V, R: extract | Measured; load by hand |
| [arXiv 2202.12395](https://arxiv.org/abs/2202.12395), Michigan | Table 2; life-cycle results | Finding 9 | V, R: PDF text | Measured |
| [arXiv 2410.16591](https://arxiv.org/abs/2410.16591), C-QDD | V-A | The 82% contradiction | V, R: PDF text | Measured |
| [Kendrion pin brake sheet](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Electromagnets_Actuators/Datasheet-Pinbrake-EN_.pdf) | Page 1, footnote 2 | 118 ms; 1,670 N static, no application factors | P, V, R: PDF text. Footer "[Internal]", served publicly by the maker | Maker's specification |
| [KHK catalogue 2025](https://khkgears.us/media/mbuiflxn/catalog-2025-other-products.pdf) | pp. 474, 475 | 229 N·m is a calculated bending limit, safety factor 2 | V, R: PDF text | Maker's specification |

## Project files checked again

| File | Used for |
|---|---|
| `OPEN-HARDWARE.md` lines 1 to 135 | Contradictions at lines 91 to 109 |
| `topics/LEGRATIO.md` lines 150 to 251 | Lines 208, 212; leg job of 17.28 and 34.56 N·m |
| `topics/HOLDARM.md` lines 125 to 165; `studies/holdarm/parts.py` lines 15 to 60 | Ratchet row; the unsourced 10 to 25 ms |
| `library/gears/SECOND.md`, whole | No conflict found |
| `topics/GEARING.md`, opening part only | No conflict found there |
| `RECOMMENDATION.md` lines 28 to 38; `library/open/robots.md` 218 to 228; `library/gears/failure.md` 136 to 146; `library/brakes/places.md` 268 to 278 | Contradiction table |

The 4 N·m brake and its 1.75 upper tolerance come from the project's model inputs (`independent/commercial/joint/outside/PARTS.md`, `studies/holdarm/parts.py` line 15). We did not reopen the mayr sheet.

## Could not be read

- [Twente anti-backlash thesis](https://essay.utwente.nl/fileshare/file/103595/103595_Volbeda_MA_EEMCS.pdf): larger than the page tool allows. The [journal version](https://research.utwente.nl/en/publications/anti-backlash-mechanisms-for-cycloidal-drive-robotic-actuators-de/) was seen in a search extract only: two to three times less play, for less than twice the friction.
- The 2014 running-knee design paper, which may show whether 26 ms was measured: no answer.
- The 2018 solenoid latch paper: refused.

Sources that support only the detailed pages are listed in [printed.md](printed.md), [actuators.md](actuators.md) and [brake.md](brake.md).
