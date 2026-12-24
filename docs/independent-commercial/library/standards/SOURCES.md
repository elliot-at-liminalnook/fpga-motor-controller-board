# Sources of the standards and accidents report

Written 2026-12-23, corrected the same day after the [citation audit](../audit/standards.md). Every source was read on 2026-12-23. Finding numbers are those of [REPORT](REPORT.md).

**How to read "Opened":**

- **Text, checked:** the text of the PDF or file was read again for the final report, on the pages named.
- **Text:** a researcher or the reviewer reports reading the text. The final report relies on that.
- **Extract:** read only through a web tool that answers questions about a page. Check the wording before quoting it.
- **Extract, checked:** the same, asked again for the final report.

Local copies lie under `docs/datasheets/`, which is outside Git.

## Used in the report

| Source | Page or section | Supports | Opened | Evidence type |
|---|---|---|---|---|
| [EU Regulation 2023/1230](https://eur-lex.europa.eu/eli/reg/2023/1230/eng), official page. [Private copy](https://www.certifico.com/component/attachments/download/60146) of the consolidated text of 29.05.2026 | Annex III, 1.2.4.3; Article 54: applies from 20 January 2027 | Finding 1 | Copy: text, checked (this clause). Official page: extract, checked | Legal text |
| [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), preprint on humanoid safety | Trial plan, section VII | Finding 1: loss of safety communication, four ways, 12 trials; button tests to come | Text, checked (search extracts) | Measured, one robot |
| [DGUV FBHM-005](https://publikationen.dguv.de/widgets/pdf/download/article/4334), English, 17.08.2021. Local `library/brake_dguv_4334.pdf` | Table 2, 1.6 and 2.1 to 2.5 | Finding 2 | Text, checked | Insurers' guidance |
| The same | Tables 1 and 3 | Finding 4 (W1, W2) and ARCHITECTURE 215: one brake over people | Text, and the table as an image (reviewer) | Insurers' guidance |
| mayr, static brake test, rotation brakes, 04/26/2022. Local `library/brake_mayr_statictest_en.pdf`. [Link](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) | pp. 1, 2 | Finding 2: 5° of rotor turn, factor 1 to 1.3 | Text, checked (local copy) | Maker's specification |
| mayr B.8981.EN, issue 23/11/2023. Local `revc/mayr-8981.pdf` | p. 15 voltages and heat; p. 19 designed for 120 °C; p. 23 thread locker | Findings 3, 6 | Text, checked | Maker's specification |
| mayr B.8981.EN, issue 15/11/2022. Local `rev-e/mayr8981.pdf` | Word search | Finding 6: no such warning found | Text, checked (search only) | Maker's specification |
| [Kobe lift report](https://www.mlit.go.jp/report/press/content/001479933.pdf), Japan's infrastructure ministry, May 2022, in Japanese | 2.4.5, 3.2, 3.3 | Finding 3: 56 V for 70 V; magnet pull about 1,968 N against a spring of 2,169 N | Text, checked. Our translation | Voltage measured after the accident. Spring force from a maker's test. Magnet pull calculated by the panel. Cause presumed by the panel |
| [WorkSafeBC summary](https://www.worksafebc.com/resources/health-safety/incident-investigation-report-summaries/worker-suffered-fatal-injuries-after-being-struck-by-theatre-seating?lang=en), 2011 | Whole page | Finding 4 | Extract | Official investigation |
| [Etherton and Collins, 1990](https://stacks.cdc.gov/view/cdc/205908/cdc_205908_DS1.pdf) | Printed pp. 15, 16 | Finding 5: the stall, the continued pressure, 30 minutes. Gives no year | Text | Official investigation |
| [NIOSH 85-103](https://stacks.cdc.gov/view/cdc/148644/cdc_148644_DS1.pdf), December 1984 | Case description | Finding 5: the date, 21 July 1984 | Text, checked. The audit read the [archive page](https://archive.cdc.gov/www_cdc_gov/niosh/docs/85-103/default.html), which timed out for us | Official alert |
| [OSHA STD 01-12-002](https://www.osha.gov/enforcement/directives/std-01-12-002), 1987, archived | pp. A-6, A-7 | [accidents](accidents.md) and [REVIEW](REVIEW.md) only: axes movable by hand | Extract, checked | Old official guidance |
| [DGUV FB HM-080](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_englisch/080_collaborativerobotsystems.pdf), 08/2017 | Tables A.1 and A.2, notes 1 to 4 | Finding 7: public limits | Text, checked | Insurers' guidance |
| [Fraunhofer FP430](https://www.dguv.de/projektdatenbank/0430/ab_18.12.2019_fp430_englisch.pdf), 2019 | Section 6.2, Tables 21 and 22, pp. 46 to 48 | Finding 7: measured limits | Text, checked | Measured on people. Neck muscle estimated |
| [Hohendorff and others](https://d-nb.info/1194176852/34), jamming of fingers | Table 3 and discussion | Finding 8. The 245 N and the 35% gap rule are quoted there from Kent and others, 2008 (hands of eight adult donors, thin aluminium edges, 54 mm/s) | Text, checked (extracts) | Measured on volunteers and donated hands |
| [Layne 2023](https://stacks.cdc.gov/view/cdc/230667) | Printed p. 458 | Finding 9 | Text | Official statistics |
| [Genorma, ISO 13482](https://genorma.com/en/standards/iso-13482) | Status line | Finding 10: stage 60.00, 11 November 2026. The page does not name the edition | Extract, checked | Standards catalogue, not the publisher |
| [IFA Report 4/2018e](https://www.dguv.de/medien/ifa/en/pub/rep/pdf/reports2018/report-gesamt.pdf) | Passages on pulse blocking (p. 23) and STO (section 5.6) | Rejected objection: jerk of up to 180° per pole pair, with two power-stage faults at once | Text, checked (search extracts) | Official guide |
| [arXiv 2602.17822](https://www.arxiv.org/pdf/2602.17822), review of ISO 10218:2025 | Table 12, PDF p. 33 | Withdrawn claim: the contact limits were kept | Text, checked | Review paper, second hand |

## Project files read for the report

| File | Lines | Supports | Opened | Evidence type |
|---|---|---|---|---|
| `topics/ROBOTSTOP.md` | 7, 32, 47 | Finding 1 | Text, checked | Our simulation |
| `topics/STOPBOARD.md` | 40, 49, 131, 149, 255, 286, 355 | Findings 1 to 3 and the contradictions | Text, checked | Our design on paper |
| `studies/stopspec/walk.py` | 108–110, 201, 299 | Finding 3 | Text, checked | Code reading |
| `studies/boardfirmware/fw/stopboard.c` | 164, 206: the 28 V and 0.4 A checks | Finding 3 | Text, checked | Code reading |
| `studies/boardfirmware/fw/board_g474.c` | 114 | Change 3: the coil runs at a fixed third of the rail | Text, checked | Code reading |
| `studies/faulttree/params.py` | 59, 64 | Withdrawn claim on `contactor_ok`, the 1% brake guess | Text, checked | Code reading |
| `studies/faulttree/bridge.py`, `bridge.json` | `two_short_from_rest_worst` | Peak 4.878°, 1.189° at the end of the run | Text, checked. Not run | Our simulation |
| `joint/outside/data.py` | 10, 15, 21 | 17.28 N·m, 15:1, 0.083 N·m/A | Text, checked | Model inputs |
| `ARCHITECTURE.md`, `PROTECTION.md`, `topics/NEEDS.md`, `topics/FAULTTREE.md`, `topics/DISTURBANCE.md` | Named in the report. PROTECTION by search | Contradiction check | Text, checked | Our pages |
| [stopboards/REPORT](../stopboards/REPORT.md) | Findings 1 and 2 | Withdrawn claim: the relay comparison | Text, checked | Library report |

## Background, in the detailed pages only

- **Other accidents and recalls:** the Harumi, Minato and Sendai lift reports, robot makers' notices and US recall records. Links are in [accidents](accidents.md).
- **Failure rates:** INL, ABB, Vishay, Renesas and TI. Links are in [numbers](numbers.md). They change no ranking.
- **Other standards:** scopes of ISO 10218-1, ISO 25785-1 and IEC 62368-1, from catalogues and a free preview. Links are in [which](which.md).
- **mayr B.0286002.EN,** issue 29/09/2026, p. 2 (local `library/mayr-b.0286002.en.pdf`). Text, checked. The maker's brake monitor names falling supply voltage as a cause for warning. We did not check that it fits our brake.
- **[Intertek webinar page](https://www.intertek.com/resources/webinars/2026/industrial-service-robots/).** Extract, checked. It speaks of an updated EN ISO 13482:2026 but gives no publication date.

## Not read

- **Paid standards:** ISO 10218, ISO 13482, ISO/TS 15066, ISO 13849-1, ISO 25785-1, IEC 61800-5-2 and IEC 60204-1. Every statement about their content is second hand.
- **ISO's page on ISO 13482:** refused (403).
- **Two last searches** were refused because the shared allowance was used up: published brake failure rates, and accidents from a failed robot arm brake.
