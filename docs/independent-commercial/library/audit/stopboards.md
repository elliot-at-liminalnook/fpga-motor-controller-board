# Citation audit: stop boards

**The report's citations are mostly sound, but one must go at once.** Finding 8 uses a datasheet marked confidential on its pages. Finding 5 cites the wrong shunt, and the right one makes the problem larger.

*2026-12-23. Audits [REPORT](../stopboards/REPORT.md) and [SOURCES](../stopboards/SOURCES.md). Read by opening the files. Nothing was run, built or measured.*

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 48 | 41 | 4 | 3 |

A row is one source used for one claim or one group of claims. "Right" means that the source exists and says it, for the same part and conditions. It does not mean that our conclusion from it is right.

Paths under `library/` are in `docs/datasheets/library/`, outside Git. "Link same" means the file behind the link is byte for byte our copy.

## Replace these four

**1. MA600A sheet (finding 8): remove it.** Its pages carry a line that forbids copies and distribution, and the word "preliminary". Our rule allows nothing from such a sheet. The maker's MA600A page did not load, and one web search found no public sheet that settles the point. This audit does not repeat the value.

- REPORT finding 8, "Value", replace the whole line with:
  > - Value: factory setting 000 has no pulse pin; 001, 010 and 111 have. The pulse rate of its successor, the MA600A, as delivered: unverified. Read it back from the chip before use.
- REPORT finding 8, "Source", replace with:
  > - Source: MPS MA600 Rev 1.0 tables 10, 24, 29. Maker's specification. Confidence: high.
- SOURCES, MA600A row, replace with:
  > | MPS MA600A | – | – | Pulse rate as delivered (8) | Not used: the only sheet we hold is marked confidential | **unverified** |

The same sheet is used in [watching](../stopboards/watching.md) (opening list item 1, findings 2 and 3, and the source table). Finding 2 there should be cut down to its MA600 part. The name MA600A also appears in the review and second-opinion pages of this area, and in `library/guesses/` and `library/angle/`. I did not audit those pages. Search each for "MA600A" before anything is published.

**2. Bourns CSS2H-2512 (finding 5): wrong part.** `supervisor_bom.csv` line 4 lists CSS2H-3920R-L500F. That sheet prints "Material type R: < 3 nH", not 2 nH.

- REPORT finding 5, "Value", replace with:
  > - Value: 378 A/µs (0.1 µH of wire) × 3 nH = 1.13 V, against 0.3 V allowed. 3 nH is the maker's upper limit for the listed part. Two in parallel may halve it.
- REPORT finding 5, "Source", replace with:
  > - Source: [Bourns CSS2H-3920](https://www.bourns.com/docs/Product-Datasheets/CSS2H-3920.pdf) p. 1; `studies/short/branch.py`; `supervisor_bom.csv` 4.
- REPORT card C, replace "shunt 0.2 to 2 nH" with "shunt 0.2 to 3 nH", and "0.76 V at the shunt" with "up to 1.13 V at the shunt".
- SOURCES, Bourns row, replace with:
  > | Bourns CSS2H-3920 | [link](https://www.bourns.com/docs/Product-Datasheets/CSS2H-3920.pdf) | p. 1 | Inductance below 3 nH, material R (5) | citation auditor | maker's specification |

**3. STOPBOARD line 249 (finding 7): wrong line.** Line 249 is a test step. It says nothing about where the supply is taken. Lines 34 to 36 draw it, and line 234 states it.

- REPORT finding 7, "Source", replace with:
  > - Source: STOPBOARD 34–36 and 234. Reading our drawing. Confidence: medium; a separate supply may be meant.
- Worth adding: `supervisor_bom.csv` line 16 feeds the 24 V converter "after the cut". STOPBOARD 234 feeds it before Q7. Our two files disagree.

**4. switch/silicon (finding 4): not the source of 0.20 V and 0.7 V.** That page holds the chip comparison, not these sums. They are in REVIEW.

- REPORT finding 4, "Source", replace "[silicon](../switch/silicon.md)" with:
  > [silicon](../switch/silicon.md) for the other chips; [REVIEW](../stopboards/REVIEW.md) 11 and 92 for the 0.20 and 0.7 V

## Makers' documents

| # | Citation | What it says | Verdict |
|---:|---|---|---|
| 1 | TI SCES586E, pp. 3, 7, 13 | A "Falling edge sensitive", B rising. 100 to 110 µs at 10 kΩ, 10 nF. Link same | right |
| 2 | TI SLUSEE5E p. 7 | 60 V/µs on VS, CS+, CS−, ISCP; CS+ to CS− ±0.3 V. Link same | right |
| 3 | Same, p. 23 note | Precharge drive "is not changed" in a short | right |
| 4 | Same, pp. 37–39 | Figure 9-18 draws beads and capacitors on the sense pins. TI gives them for noise and false trips, not for the 60 V/µs limit | right |
| 5 | Same, p. 42 | Revision E added the speed limit | right |
| 6 | TI SLUSEW1C, section 5.1 (p. 6), p. 8 | CS+ to CS− −1 to 100 V; 4.3 µs maximum. Text search: no speed limit, no current output. Link same | right |
| 7 | TI SLUSEZ1B, pp. 5, 7 | Same limits; 4 µs maximum. Link same | right |
| 8 | TI SLUSF07, pp. 5, 8 | Same limits; 4 µs maximum. The linked file differs in bytes, but has the same number, date and values | right |
| 9 | TI SLUSFM0, pp. 1, 7, 11 | Current and direction outputs; −0.3 to 0.4 V; 3.9 µs typical, 5 maximum. Link same | right |
| 10 | TI SNVSCB3, pp. 6, 7, 13 | 3.0 A nominal, 3.5 A maximum; peak limit 3.7 to 5 A; p. 13 says 3.2 A. Link same | right |
| 11 | TI SLVSEE0E p. 4, note 4 | 40 mJ, one pulse, 13.5 V, 8 mH, 150 °C. The 0.12 J also needs p. 5 (clamp at least 45 V), which the report does not cite | right |
| 12 | MPS MA600 Rev 1.0, tables 10, 24, 29 | Register 14 is 0; PWM only in 001, 010, 111. Footer says "proprietary", but the maker posts it. Its page did not load for me | right |
| 13 | MPS MA600A sheet | Marked confidential | **wrong**, item 1 |
| 14 | mayr B.0181002.EN, pp. 2–5 | 5 A, holding voltage ±20 %, "not suitable for being the only safety disconnection". Link same. **Missing condition:** 5 A only up to 45 °C, 2.5 A at 70 °C | right |
| 15 | mayr B.8981.EN, 15/11/2022, pp. 15, 18, 20, 22 | 8 V hold, 4 N·m "cannot be guaranteed", 20 and 70 ms, 3 mm contact gap | right |
| 16 | ST DS12288 Rev 6, tables 14, 53 | 4.0 V on TT and "any other" pins; more on FT pins. Pages 82 and 127 are right, link opens | right |
| 17 | Bourns CSS2H-2512 p. 1 | Below 2 nH is true for this part, but it is not our part | **wrong**, item 2 |
| 18 | TI SN74LVC1G17 p. 6 | Threshold table is there | right |
| 19 | TI SLUUCK8A p. 10, figure 5-9 | I read the figure: 2.7 divisions × 20 A = about 53 A | right |
| 20 | Vishay V10P10, document 89006 p. 1 | 180 A, 10 ms half wave | right |
| 21 | Vishay 50013, 16 December 2026 | 50 W; 12 times for 2 s, only for some values. [Link](https://www.vishay.com/docs/50013/rh.pdf) works; SOURCES gives none | right |
| 22 | Sensata GV24 | No link, and no file found by name. Search results show 3,000 A at 400 V, but I did not open a sheet | could not open |
| 23 | Eaton 1025, December 2016 | Our copy is the 2004 edition. It confirms 160 V DC, not the 20 kA. One saved "2016" file is a web page, not a PDF | could not open |
| 24 | Pilz PNOZ s4, 1001742-EN-05, 2012 | 10 ms typical, 20 maximum; 40 and 80 after power failure. The file is `pilz_pnoz_s4_ds_old.pdf`; the times I read in the newer one (2016) are for another relay | right |
| 25 | Omron G7S-E p. 2 | Release 50 ms maximum | right |
| 26 | TE SR4 | Text search finds release voltages, no release time | right |
| 27 | TI TPS3431 | 62.74 ms typical at 0.1 nF. With the sheet's 0.905 and 1.095: 57 to 69 ms | right |
| 28 | TI TPS3813 | (155 ÷ 15.55 + 1) × 6.25 = 69 ms | right |

## Guidance, forum and vendor pages

| # | Citation | What it says | Verdict |
|---:|---|---|---|
| 29 | DGUV FBHM-005, table 2, item 2.3 | Test at 1.3 times the load, for vertical axes. The link opens the English translation (`brake_dguv_4334.pdf`); the file named beside it is the German original. Both say 1.3 | right |
| 30 | mjbots power_dist | 45 A and 90 A, read through a page reader. One board takes 10–44 V, the other 10–54 V | right |
| 31 | TI forum thread 1541268 | Refused again (error 403). SOURCES already says "unverified" | could not open |
| 32 | Gigavac AN-003 | The saved file is an error page, as SOURCES says. Correctly not used | right |

## Project files

These are code readings or our simulation, not measurements.

| # | Citation | What I found | Verdict |
|---:|---|---|---|
| 33 | `faults.py`, `level1.py`, `more.cpp` case 8 | The fault has default value 0, and the code switches on only when the value is not 0 | right |
| 34 | `layers-moving-selection.json`, deaf stage | Two faults × 7 machines = 14 of 154. Off after 0.154 to 0.377 ms with the relay | right |
| 35 | Same file, motor never off | Four faults × 8 machines = 32 with a brake time and no motor-off time; 28 without machine 11 | right |
| 36 | `level1-confirmation.md`, `backups.py` | Three deaf-stage faults, 16 machines each; the backup study plants 1 | right |
| 37 | `layers.py`, `boards.py`, `host.py` | The "relay" is our board model with its boards switched off. The computer sends only position orders | right |
| 38 | `walk.py` 94–98 | No reset when the drive reports a planned stop | right |
| 39 | `limits.json` | 0.23 ms, 0.17 to 0.29 | right |
| 40 | `hours.csv` | Likely hours: logic board 445, branch board 162, sum 607. 445 − 169 = 276, and − 265 = 180 | right |
| 41 | Patch 0002 | The pin flips once per healthy control step | right |
| 42 | FAULTWIRE 82 | 103 µs, longest wait between two flips | right |
| 43 | `studies/short/branch.py` | Shunt has resistance only | right |
| 44 | `supervisor_bom.csv` 4 | 0.5 mΩ, size 3920 | right |
| 45 | STOPBOARD 34 | Contactor comes before the 24 V branch | right |
| 46 | STOPBOARD 249 | A test step | **wrong**, item 3 |
| 47 | switch/silicon for 0.20 and 0.7 V | Not there | **wrong**, item 4 |
| 48 | The seven rows under "Contradictions" | Every named line says what the table claims | right |

## Smaller corrections

- **REPORT finding 11:** after "24 V, 5 A" add "(up to 45 °C; 2.5 A at 70 °C)".
- **REPORT finding 10, source:** write "TPS1H200A-Q1 pp. 4–5".
- **SOURCES, DGUV row:** name `library/brake_dguv_4334.pdf` (English, behind the link) beside the German file.
- **SOURCES, rows without links:** TPS1H200A-Q1, B.8981.EN, SN74LVC1G17, SLUUCK8A, GV24, V10P10, 50013, Eaton 1025, and the relay and watchdog row.

## Privacy and quotes

- No home paths or owner's name found in either page, by text search.
- I saw no quotation of 15 words or more from a maker in REPORT or SOURCES.
- A text search for "confidential" in 23 of the cited PDFs found nothing. The MA600A sheet is the exception. Vishay 50013 and the Bourns 3920 sheet were not searched in full.

## What this audit does not cover

- The supporting pages (watching, cutting, relay, against, REVIEW, SECOND) were opened only where the report leans on them.
- Hand sums were checked only where they decide a citation.
- Most PDFs were read as text. Only figure 5-9 of SLUUCK8A was looked at as a picture.
