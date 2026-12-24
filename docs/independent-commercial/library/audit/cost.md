# Citation audit: cost

2026-12-23, 19:26 to 19:31 Eastern. Covers [REPORT.md](../cost/REPORT.md) and [SOURCES.md](../cost/SOURCES.md). Reading and hand sums only; nothing was run.

**Prices and stock counts hold wherever the page opened. Five statements in the report need new wording. The brake loss matters most: above 100 °C mayr takes off 30%, not 10%, and then size 70 just misses the shoulder target.**

## Score

One table row below is one citation. A row may hold several files or links.

| | Checked | Right | Wrong | Could not open |
|---|---:|---:|---:|---:|
| REPORT | 32 | 24 | 5 | 3 |
| SOURCES | 37 | 31 | 3 | 3 |
| **Together** | **69** | **55** | **8** | **6** |

- "Wrong" includes a missing condition. No source was invented.
- Most sources are in both files and count twice. Two of the errors do too.
- The six that could not be opened are three sources, each in both files: the SWB-05 shop page, the mjbots shop pages and the be8108 listings.
- Web pages were read by a tool that answers questions about them, so exact wording was not checked, except where quoted.
- The mayr sheet's text has no "confidential" or "proprietary" mark.
- A search of the `cost` folder for home paths, e-mail signs and the owner's name found nothing private.
- The report's main sum was added again and is right: $17,212 and $21,324 before rounding.

## Replacement wording

**1. REPORT finding 2, sizing line and table.** The sheet gives three steps, not one (B.8981.EN, page 15, note 2): 10% off above 60 °C, 20% above 80 °C, 30% above 100 °C. Replace the line and the table with:

> *Size to ask for,* with 1.3 times the load. mayr takes off 10% above 60 °C, 20% above 80 °C and 30% above 100 °C. How warm the brake gets beside a hot motor is unknown.

| Joint | Needed at the motor, 15:1 | With 10% off | With 30% off | mayr size |
|---|---:|---:|---:|---|
| Leg, heavy: 37.8 N·m asked | 2.52 N·m | 2.8 | 3.6 | 80 (4) |
| Shoulder: 22 × 1.3 | 1.91 | 2.1 | 2.72 | 70 (2.7) up to 100 °C, 80 above |
| Elbow: 9 × 1.3 | 0.78 | 0.87 | 1.1 | 60 (1.4) |

- By hand, size 70 above 100 °C: 2.7 × 0.7 × 15 = 28.4 N·m against 28.6 asked. It still holds the plain 22 N·m load.
- In the mayr experiment card, add: "Ask for the shoulder in size 70 and size 80."

**2. REPORT finding 5, "machining included".** The cited post says "about 2 or 3 man-days of manufacturing time per servo" for the first version. It does not say that machining is included. Replace the sentence and the source with:

> The maker of moteus needed 2 or 3 person-days of manufacturing time for each first-version actuator ([maker's post](https://blog-575.pages.dev/2019/11/15/moteus-servo-mk2/)). In a [comment](https://hackaday.io/project/167845/discussion-139393) he calls that design very labour intensive and mentions the cost of machining.

**3. REPORT finding 8, title and value.** Two conditions are missing. AGILOped's total leaves out an optional computer of $200 to $2,000. Berkeley Humanoid Lite's figure uses its US prices; its China column gives 3,236 − (1,563 + 1,130) = $543.

> **8. On three open robots, everything except the actuators cost $800 to $3,061 at US prices.**
> *Value:* 15 to 31% of parts. AGILOped's $930 leaves out an optional computer of $200 to $2,000. Berkeley Humanoid Lite falls from $800 to $543 at its China prices. Scaled to our dearer joints: up to about $8,500, a guess.

**4. REPORT finding 1, "the robot study bent the elbow, 12.5 N·m".** The number is on `topics/ROBOTPACK.md` line 139. The bent pose is not; it is in the program. Add to the source line:

> the bent pose is in `studies/robotpack/runs.py` lines 74 and 278, `arms(-.45, -1.5)`: elbow at 1.5 rad.

**5. SOURCES, row "mayr product page".** The page is for the sister series ROBA-servostop Lean (type 8982), not our 8981.

> Shows no price, but is for the sister series Lean, type 8982. No page for type 8981 with a price was found.

**6. SOURCES, row "Berkeley Humanoid Lite".**

> $4,312 total, $3,512 actuators, at US prices. China prices: $3,236 and $2,693.

**7. SOURCES, row `topics/ROBOTPACK.md`.** Replace "Bent-elbow brake test" with:

> Brake test with 1 kg held in front, 12.5 N·m. The bent pose is in `studies/robotpack/runs.py`.

## Worth adding, though nothing cited is wrong

- **Contactor.** OnlineComponents goes further than "discontinued". The page says the part "is no longer being manufactured".
- **Leg motor.** A search copy of ODrive's US shop shows the M8325s as "Sold out". Another copy showed it in stock ([prices.md](../cost/prices.md) finding 4). Finding 6 could name it as a possible fourth part.
- **ODrive Europe.** A search copy says prices there exclude VAT. The product page itself does not say.
- **ATO 1.3 N·m brake.** The same page also says "torque rating of 1 Nm" in its description. The table says 1.3.
- **iCub log.** A strict count of electrical wire faults gave 8, as the report says. A loose count gave 13. The split depends on the reader, so "low confidence" is right.
- **Fuses in the main sum.** Eight fuses assumed eight heavy joints. With twelve, the split between JJN-60 and JJN-30 may change. At $65 against $14 to $58 each, that is small.

## Every citation in REPORT.md

| # | Finding | Source | Verdict | What it says |
|---:|---|---|---|---|
| 1 | Answer | `architecture/prices.csv`, rows `harness`, `mount`, `bank`, `spares`, `landed` | Right | $1,034; $15 and $20 a joint; 10% and 10% |
| 2 | 1, 3 | `cheaper.md`, the sums | Right | 19.8, 8.0 and 10.5 N·m, added again. Masses are guesses |
| 3 | 1 | `topics/PACKAGE.md` 23, 28 | Right | Up to 21 N·m needed; brakes about 14 and 7.0 |
| 4 | 1 | `topics/ROBOTPACK.md` 139 | **Wrong** | 12.5 N·m is there, the bent elbow is not. Wording 4 |
| 5 | 2 | ATO 1.3 N·m | Right | $129.99, "50 m/s", 0.32 kg |
| 6 | 2 | ATO 8 N·m | Right | "80 m/s"; 3 N·m listed at $132.87 |
| 7 | 2 | StepperOnline SWB-05 | Could not open | Refused (403). Search copy: $38.91, 4 N·m, 24 V, power-off |
| 8 | 2 | mayr B.8981.EN page 15 | **Wrong** | Sizes and torques right, heat loss incomplete. Wording 1 |
| 9 | 3 | `studies/package/spec.py` 16 | Right | Arm `i_max=20`; 20 × 0.0615 × 14 = 17.2 N·m |
| 10 | 4 | `vendor/moteus/README.md` 21, 22 | Right | c1: 5 A uncooled, 14 A cooled |
| 11 | 4 | `studies/package/heat.json` | Right | 3.37 A, 25.2 V, 40 °C, standing still, no cooling |
| 12 | 4 | `REVIEW.md`, the c1 at the wrist | Right | 1.923 ÷ (20 × 0.0273) = 3.5 A; at 25:1, 2.8 A |
| 13 | 5 | `architecture/prices.csv`, row `minutes` | Right | 26 minutes; 625 for 24 joints |
| 14 | 5 | `studies/schedule/params.csv`, `h_joint`, `h_arm` | Right | 7 h; 120 h for two geared joints |
| 15 | 5 | mjbots mk2 post | **Wrong** | 2 or 3 days, but machining not stated. Wording 2 |
| 16 | 6 | be8108 listings | Could not open | The shop refused (403). Two searches showed no price |
| 17 | 6 | REV US, 5:1 stage | Right | $32, out of stock |
| 18 | 6 | REV Europe | Right | €32.03 without VAT, in stock |
| 19 | 6 | OnlineComponents GV241CAB | Right | $141.25, 25 in stock, discontinued |
| 20 | 6 | DigiKey UK GV241CAB | Right | £140.46, 50 in stock, active, 8 weeks |
| 21 | 7 | DigiKey UK DRV8353S | Right | 0; 2,000 on 28 October 2027; 26 weeks |
| 22 | 7 | DigiKey UK STM32G474 | Right | 0; 52 weeks; no arrival date |
| 23 | 7 | mjbots x1, n1 | Could not open | Refused (429). Search copy: 220 and 137, undated |
| 24 | 8 | AGILOped, Table II | **Wrong** | $6,380 − $5,450 = $930, without the optional computer. Wording 3 |
| 25 | 8 | Berkeley Humanoid Lite, Table III | **Wrong** | $4,312 − $3,512 = $800, US prices only. Wording 3 |
| 26 | 8, 9 | Berkeley Humanoid, Table 3, section 5.3 | Right | $9,955 − $6,894 = $3,061; 38 falls, two failures |
| 27 | 9 | iCub logbook | Right | 2009 to 2018; no running hours |
| 28 | Contradictions | `topics/ROBOTPACK.md` 181 | Right | Heavy parts at the two shoulder pitch joints |
| 29 | Contradictions | `OPEN-HARDWARE.md` 108 | Right | 3.2 N·m, not the shoulder |
| 30 | Contradictions | `RECOMMENDATION.md` 62 | Right | Roughly $19,000. What it includes: `ARCHITECTURE.md` 19 |
| 31 | Contradictions | `topics/SHORT.md` 180 | Right | Fuse, switch and contactor prices missing |
| 32 | Unknown | Theseus project page | Right | Links a parts spreadsheet, contents not readable |

## Every citation in SOURCES.md

| # | Source | Verdict | Note |
|---:|---|---|---|
| 1 | ATO 1 N·m | Right | 2,000 rpm limit |
| 2 | ATO 8 N·m | Right | $148.76; 3 and 6 N·m at $132.87 |
| 3 | SWB-05 | Could not open | As REPORT row 7 |
| 4 | StepperOnline guide | Right | No closing time, no torques |
| 5 | Teknic NEMA 34 | Right | $327, 1.68 N·m, 10 ms, 2.5 lb |
| 6 | Teknic NEMA 23 | Right | $245, 0.5 N·m, 10 ms |
| 7 | mayr page and US distributor | **Wrong** | No price on either, but the mayr page is the Lean series. Wording 5 |
| 8 | OnlineComponents GV241CAB | Right | "Final orders must be placed by", then no date |
| 9 | DigiKey UK GV241CAB | Right | |
| 10 | DigiKey UK DRV8353S | Right | £4.06 |
| 11 | DigiKey UK STM32G474 | Right | |
| 12 | REV Europe | Right | |
| 13 | REV US kit | Right | Kit $36, stages $32; 3:1 and 5:1 out |
| 14 | mjbots x1, n1, c1 | Could not open | Search copies agree: $165, $139, $65 from 10 |
| 15 | ODrive Europe M8325s | Right | €149; no tax or stock line |
| 16 | Elliott JJN-60, JJN-200 | Right | $65.32 and $143.38; 30 and 272 in stock |
| 17 | Batteries in a Flash P42A | Right | $9.45 from 30 |
| 18 | be8108 listings | Could not open | As REPORT row 16 |
| 19 | AGILOped | Right | This row does state the optional computer |
| 20 | Berkeley Humanoid Lite | **Wrong** | US prices not stated. Wording 6 |
| 21 | Berkeley Humanoid | Right | Costs are its Table 3 |
| 22 | Robot of Theseus | Right | r4.5 and r4.8, 7.5:1 or 15:1, 10 kg |
| 23 | Theseus project page | Right | |
| 24 | mjbots mk2 post | Right | This row does not mention machining |
| 25 | iCub logbook | Right | Our strict count of wire faults is also 8 |
| 26 | mayr B.8981.EN page 15 | Right | All four torques and weights match |
| 27 | `architecture/prices.csv` | Right | |
| 28 | `studies/schedule/params.csv` | Right | |
| 29 | `studies/package/spec.py` | Right | |
| 30 | `studies/package/heat.json` | Right | |
| 31 | `studies/gearing/catalog.py` 51 to 54 | Right | |
| 32 | `studies/robotpack/pack.py` 25 | Right | The file itself calls gear and brake masses guesses |
| 33 | `vendor/moteus/README.md` | Right | |
| 34 | `topics/PACKAGE.md` | Right | |
| 35 | `topics/ROBOTPACK.md` | **Wrong** | The bent elbow is not stated there. Wording 7 |
| 36 | Six project pages, cited lines | Right | Lines quoted in the report were opened. For `topics/SUPPLY.md` and `topics/LEGRATIO.md` only a word search was done |
| 37 | `topics/STARTER.md` | Right | Price lines only. No clash found |
