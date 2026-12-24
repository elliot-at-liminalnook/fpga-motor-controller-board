# Sources of the brake report

Written and corrected on 2026-12-23, after the [citation audit](../audit/brakes.md). All sources were read that day. None carries a confidentiality mark that a text search can find.

**How to read "Opened":**

- **Text, checked** = the PDF text or project file was read again for the final report.
- **Text** = a researcher or the reviewer read the text directly. The final report relies on their reading.
- **Extract** = read only through a web tool that answers questions about a page. Check the wording before quoting it.
- **Extract, checked** = the same, asked again for the final report.

Local copies lie under `docs/datasheets/`, which is outside Git.

## Used in the report

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| mayr B.8981.EN, ROBA-servostop 8981, issue 23/11/2023. Local `revc/mayr-8981.pdf`. [Link](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-cobot/b.8981.en_23-11-2023.pdf) | p. 13 oil and climate; p. 15 torque and heat; p. 16 friction work; p. 18 times; p. 19 holding brake only; p. 21 diode factor; p. 25 brake test | Findings 3, 5, 6 | Text, checked (pp. 13 and 19 in part) | Maker's specification |
| mayr, static brake test, rotation brakes, 04/26/2022. Local `library/brake_mayr_statictest_en.pdf`. [Link](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) | pp. 1, 2 | Findings 1, 2 | Text, checked | Maker's specification |
| DGUV FBHM-005, English, 17.08.2021. Local `library/brake_dguv_4334.pdf`. [Link](https://publikationen.dguv.de/widgets/pdf/download/article/4334) | p. 3; p. 7 row E3; p. 9 items 1.1, 1.6, 2.2, 2.3; p. 10 | Findings 1, 6, set-up mode | Text, checked (pp. 7 to 10). p. 3: text. Tick marks of table 3 not verified | Safety guidance |
| mayr DC voltage modules, K.001.V03.EN. Local `library/mayr_dc_modules.pdf`. [Link](https://hvhindustrial.com/pdfs/Mayr-DC-voltage-modules.pdf) | PDF p. 11 | Finding 3: 70 V, factor 2 to 4 | Text, checked | Maker's specification |
| mayr B.0286002.EN, ROBA-brake-checker. Local `library/mayr-b.0286002.en.pdf`. [Link](https://www.mayr.com/produkte/dokumentationen/elektrische-komponenten/roba-brake-checker/b.0286002.en.pdf) | p. 2; pp. 4, 8, 9 | Finding 5 | Text, checked (p. 2) | Maker's specification |
| Kendrion High Torque instructions, BA 86 611..P00, 02/03/2022. Local `library/brake_kendrion_htl_ba.pdf`. [Link](https://www.kendrion.com/fileadmin/user_upload/Downloads/Datasheets_Operating_instructions/Industrial_Brakes/Operating_instructions-high_torque_line-BA_86_611..P00.pdf) | p. 45 definitions; p. 46 table 46/1; p. 48 conditions | Finding 7 | Text, checked | Maker's specification |
| mayr servostop brochure P.898000. Local `library/mayr-p_898000_v06_en_05_10_2023.pdf`. [Link](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop/p_898000_v06_en_05_10_2023.pdf) | p. 10 | Lean size 80: 650 J. Used only in [torque](torque.md) | Text, checked | Maker's specification |
| mayr B.8980.EN, Classic. Local `library/brake_mayr_b8980_classic.pdf`. [Link](https://www.mayr.com/produkte/dokumentationen/bremsen/roba-servostop-classic/b.8980.en_23-11-2023.pdf) | p. 15 | Finding 9: size 120, 30 N·m, 2.66 kg | Text, checked | Maker's specification |
| Universal Robots service page, software 5.24. [Link](https://www.universal-robots.com/manuals/EN/HTML/SW5_24/Content/prod-serv-man/UR20/serv-man-safe-brake.htm) | Whole page | Finding 8 | Extract, checked. The matching PDF handbook 5.22, section 6.6, was read as text by a researcher | Maker's service instruction |
| Universal Robots, joint check. [Link](https://www.universal-robots.com/manuals/EN/HTML/SW10_15/Content/prod-serv-man/UR20/serv-man-validate-joint.htm) | Whole page | A pin brake leaves 1 to 2°. Used only in [places](places.md) | Extract, checked | Maker's service instruction |
| US 11,850,736, Kassow. [Link](https://patents.google.com/patent/US11850736B2/en) | Summary, output brake | Finding 9 | Extract, checked. The audit read claims 20, 21 and 24: no teeth there, only in the description | Maker's patent |
| US 11,999,056, Franka. [Link](https://patents.google.com/patent/US11999056B2/en) | Description | Brake around the rotor, on its drive side or output side. Position relative to the gear not stated | Extract, checked | Maker's patent |
| US 5,343,134, Harnischfeger. [Link](https://patents.google.com/patent/US5343134A/en) | Description | Limit from 5 up to 50 pulses of 1024, so up to 17.6° | Extract, checked | Vendor claim |
| DE 10 2015 116 609 A1, Kbee. [Link](https://patents.google.com/patent/DE102015116609A1/en) | Description; claims 1, 3, 4, 10 | Description: a planned wait of at least 10 ms, typically 50 to 200 ms. Claims name a wait without a number. None if a power loss goes unnoticed (claim 1) | Extract, checked | Patent application |

## Our own files

All were read again for the final report, in the parts named.

| File | Supports | Evidence type |
|---|---|---|
| `independent/commercial/joint/outside/brake.py`, `data.py` | Brake model, coil current pin | Code reading |
| `independent/commercial/studies/holdarm/hold.py` line 25 | Slip limit of 0.004 rad at the joint | Code reading |
| `independent/commercial/studies/holdarm/results/compare.json` | Counterweight and spring: slipping gear against broken coupling | Our simulation |
| `independent/commercial/studies/needs/physics.py` lines 12 and 306 to 309 | 32 and 42 mm use a 30 N·m brake and 0.2 kg·m² | Code reading |
| `topics/STOPBOARD.md`, `HOLDARM.md`, `BENCHDAY.md`, `NEEDS.md`, `VIRTUALJOINT.md`, `PROTECTION.md`, `ARCHITECTURE.md`, `RECOMMENDATION.md` | The table of corrections, line by line | Our pages |

## Background, used only in the detailed files

| Source | Supports | Opened | Evidence type |
|---|---|---|---|
| [Baek et al. 2026](https://www.mdpi.com/2075-1702/14/12/1392) | Small brake: 15 ms measured, 9 ms in the model | Extract | Measured by others |
| Kendrion INTORQ BFK458 (p. 29) and BFK457 (p. 19) instructions. Local `library/kendrion_bfk458.pdf`, `library/intorq_bfk457_ba_2022.pdf` | 4 N·m spring brakes: 28 and 48 ms, means, 205 V coils | Text | Maker's specification |
| Kendrion PM line instructions, p. 37 (times), p. 38 (means, DC-side switching, run-in, oil), p. 21 (ends at 90 % torque). Local `library/brake_kendrion_pm_ba.pdf` | 14 ms at 2.2 N·m and 19 ms at 3.2 N·m, means | Text, checked (times) | Maker's specification |
| Beckhoff AM8000 manual 4.9.1. Local `library/beckhoff_am8000_ba.pdf` | 8 to 20 ms for holding torques of 0.6 to 13 N·m at 120 °C (PDF pp. 31 to 52), 40 to 50 ms from 20 N·m up. End point not defined (PDF p. 27) | Text | Maker's specification |
| Nidec Digitax SF data sheet, p. 11. Local `library/digitax_sf.pdf` | At most 50 ms at 1.27 N·m and 70 ms at 2.39 N·m | Text | Maker's specification |
| [Lenze note 20033476](https://www.lenze.com/en-de/go/akb/20033476/1) | A diode slows spring brakes 6 to 10 times | Extract | Maker's specification |
| [Machine Design, 2000](https://www.machinedesign.com/automation-iiot/article/21826149/choosing-servomotor-brakes) | 28 ms against 8 ms with a zener | Extract | Vendor claim |
| Blumenthal and others 2022, [DOI](https://doi.org/10.37544/0720-5953-2022-11-12-78) | Heat closes the brake sooner. **Unverified:** neither the reviewer nor the audit could open the full text | Text by one researcher | Measured by others |
| [Siemens S120 Safety, 06/2020](https://cache.industry.siemens.com/dl/files/722/109781722/att_1031219/v1/S120_safety_fct_man_0620_en-US.pdf) and [Lenze i950](https://www.lenze.com/sk-sk/go/akb/202100187/1) | Drives with a built-in push test (Siemens pp. 68, 144) | Text, extract | Maker's specification |
| [US 10,994,412](https://patents.google.com/patent/US10994412B2/en), [US 11,869,713](https://patents.google.com/patent/US11869713B2/en) | Coil current shows the plate moving | Extract | Vendor claim |
| [Crane brake paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC9572129/) | Damp changes friction | Extract | Measured by others |
| [Hawthorne 1990](https://ntrs.nasa.gov/api/citations/19900012780/downloads/19900012780.pdf), p. 232 | Space brake fell to about 20 % | Text | Measured by others |
| [Franka Production 3 manual 1.5](https://download.franka.de/documents/110010_Product%20Manual%20Franka%20Production%203_1.5_EN.pdf), p. 22 | The arm sinks a few centimetres | Text | Maker's manual |
| [Plooij and others 2015](https://filelist.tudelft.nl/me/Organisatie/Afdelingen/BmechE/DBL/PlooijLocking.pdf), PDF p. 7 | Toothed locks are hard to open under load | Text, checked | Literature review |
| [SEW notes](https://download.sew-eurodrive.com/download/html/33346739/en-EN/891277837948168607755.html) | Self-locking of helical-worm gears may not be the only safety function in hoists | Extract | Maker's specification |

The remaining sources, and those that could not be opened, are listed at the end of [times](times.md), [torque](torque.md), [detect](detect.md) and [places](places.md), and in the [review](REVIEW.md).
