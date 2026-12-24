# Citation audit: angle

*2026-12-23. Covers [REPORT](../angle/REPORT.md) and [SOURCES](../angle/SOURCES.md) only. Reading and hand sums. Nothing was run or measured. Joint figures are simulation inputs or estimates.*

## Result

**The main advice keeps its sources: compare twice before the brake opens. One citation must go before publication, because its sheet is marked confidential. Seven more need new wording or a new page number.**

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 66 | 57 | 8 | 1 |

"Wrong" means that the cited page does not carry the claim as written, or may not be used. "Right" is about the citation. It does not say that our design will work.

**The three that matter most**

1. **Finding 9 uses the MA600A sheet, which is marked confidential on its pages.** Remove the figures, the page numbers and the source row.
2. **"We found no default" for Siemens is wrong.** The maker prints one: 0.01, in mm or degrees. That is far tighter than our 5.7°.
3. **"Factory setting is 1 kHz pulses" is only half true for the MA600.** The rate bit is set to 1 kHz, but no pin carries the pulses until somebody changes another setting.

The [second reviews](../angle/SECOND.md) had already found points 1 and 2. New here: the unit of the Siemens value, from the maker's own file. Point 3 was already found in the [guesses reviews](../guesses/SECOND.md), but not in this area. The angle reviews also dropped the idea of subtracting the twist. W5 corrects only the sums in finding 4. It does not bring that idea back.

## How it was checked

- PDFs: the cited page was read as text. "p." means the page of the PDF file.
- Web pages came through a text extractor. Exact wording can differ a little.
- Code and project pages: the cited line was opened.
- MA600A: I read page 1, saw the marking and stopped. My first command had already extracted the three cited pages as text, but I did not read them. I did see the figures where our own pages repeat them. None is repeated here.

## Replacement wording for each wrong citation

**W1. REPORT finding 9 and the MA600A row in SOURCES (rows 20 and 21).** Replace the whole finding with:

> **9. Set and measure the angle chip's pulse output. Do not trust the delivered state.**
> - Value: on the MA600 the rate bit is delivered as 1, which means 1 kHz. The pin setting is delivered as 000, and that choice has no pulse pin. So a new chip sends no angle pulses until it is programmed. Other versions of the chip: unverified.
> - Source: MA600 Rev. 1.0, p. 25 (Table 10, registers 8 and 14), p. 34 (Table 24), p. 36 (Table 29).
> - Type: maker's specification. Confidence: high for the sheet. No chip was measured.
> - Affects: STOPBOARD lines 71 and 328, and the start test.

In SOURCES, delete the MA600A row. In the MA600 row write: "p. 7, 25, 34, 36 (13, 24, 26: review, research)" and "Error, drift, pulse rate, delivered settings". Under "Not opened, so not used as evidence" add: "MA600A: no public data sheet found. Unverified."

**W2. REPORT finding 2, Siemens (row 6).** Replace the value and source with:

> - Value: Yaskawa raises alarm 4107 and blocks playback. Siemens accepts a stored stop position only inside a window set in machine data 36944. The delivered value is 0.01, in mm or degrees. That suits a machine tool and does not support our 5.7°.
> - Source: Yaskawa MH24, p. 70. Siemens 840D sl, 12/2017, p. 91 and [366](https://manualslib.com/manual/1766775/Siemens-Sinumerik-840d-Sl.html?page=366). Default and unit: the maker's own [09/2011 edition, p. 8-391](https://cache.industry.siemens.com/dl/files/559/57024559/att_103854/v1/FBSIsl_0911_en.pdf).

"Set by the machine builder" is our inference. Neither page 91 nor page 366 names who sets it.

**W3. REPORT finding 1 and SOURCES, moteus `motor_position.h` (row 3).** The function ends at line 1583, not 1579. It does report something: line 1582 sets the state to "output". Replace with:

> moteus `fw/motor_position.h:1501-1583` keeps the nearer turn when a second sensor is set as reference. It sets no limit on the mismatch, gives no warning, and marks the position as "output".

In SOURCES write "1501-1583" and "Nearest turn, no limit, no warning of a poor match".

**W4. REPORT finding 8, ADMT4000 (row 18).** Page 3 gives the range of 0 to 46 turns. It does not say "without power". Pages 1 and 16 do. Replace "ADMT4000 p. 3" with:

> ADMT4000 Rev. A p. 3 (range), p. 16 (counts while powered down)

Add this limit from p. 16: turned past its range while off, it can be wrong with no fault flag. In SOURCES write "p. 3, 16, 18".

**W5. REPORT findings 3 and 4, "sensor 5.5" (row 9).** The figure comes from [procedure](../angle/procedure.md), section 1, which calls its sum a worst case. But it uses 0.06°, the *typical* error after calibration. MA600 p. 7 gives 0.1° as the maximum.

- 0.1° = 1.75 mrad. One step of 4,096 = 1.53 mrad. 40 K × 0.0045 °/K = 0.18° = 3.14 mrad. Sum: **6.4 mrad**.
- Without the user's own calibration the maximum is 0.6° = 10.5 mrad, and the sum is 15.2 mrad.

Replace in finding 3:

> - Value, healthy: play 30 + sensor 6.4 + brake 5.8 = 42 mrad. If gravity also reversed while off, add 42: **84 mrad**. The sensor must be calibrated in place. Without that, add 9.
> - Source: add MA600 Rev. 1.0, p. 7.

Replace in finding 4:

> - Value: twist 2 × 21 + play 30 + sensor 6.4 = **78 mrad**. With nominal twist subtracted, 21.4 + 30 + 6.4 = 58 mrad fits, barely.

The 100 mrad and 65 mrad limits do not change.

**W6. SOURCES, Siemens p. 92 (row 30).** Page 92 is about a person confirming the position, for example at a visible mark. It does not carry the tolerance window. Replace "p. 91 (92, 366: research, review)" with:

> p. 91: stored stop position and window. p. 92: a person confirms, for example at a mark. p. 366: what the tolerance must cover, and its default

**W7. SOURCES, RESETSTOP (row 44).** The row says "Lines named in the report". The report names no line of RESETSTOP. Delete "RESETSTOP" from that row. [practice](../angle/practice.md) is the file that uses it.

## Every citation

Verdicts: R = right, W = wrong, N = could not open.

### Used in REPORT

| # | Citation | Claim | Verdict | What the source shows |
|---:|---|---|---|---|
| 1 | `joint/outside/boards.py:112` | Turn is rounded to the nearest | R | One `round()`, no test of the remainder there |
| 2 | `joint/host.py:38` | Same in the robot computer | R | Same sum |
| 3 | moteus `fw/motor_position.h:1501-1579`, commit `dfd74db` | Nearer turn, no limit, "reports nothing" | **W** | W3 |
| 4 | VIRTUALJOINT 101 | 16 of 16 machines | R | 16 unnoticed, 173 / 187 mm |
| 5 | Yaskawa MH24, p. 70 | Alarm 4107, playback blocked | R | Turn count at power-on against the count at switch-off. No tolerance given |
| 6 | Siemens 840D sl, p. 91 | Window set by the builder; no default found | **W** | Method right, rest wrong: W2 |
| 7 | `joint/outside/PARTS.md` | Play 30 mrad, stiffness | R | Line 26: play 2 to 30 mrad, stiffness 0.5 to 1.5 × 1,614 N·m/rad. Marked as estimates |
| 8 | mayr static brake test | 5° of rotor turn | R | p. 1. A general sheet for rotary brakes under test torque, not for our size 80. It also adds the brake's own play, which our sum leaves out |
| 9 | [procedure](../angle/procedure.md), sections 1 and 2 | Sensor 5.5 mrad, worst case | **W** | W5 |
| 10 | [REVIEW](../angle/REVIEW.md), correction 2 | 78 mrad after load reversal | R | 77.5 there |
| 11 | `boards.py:26` | 65 mrad limit | R | `cross=.065` |
| 12 | procedure, section 2 | A cancelling pair passes | R | Stated in its failure table |
| 13 | Forum thread 18694 | Warning accepted, axis 360° out, file held −1 turn | R | Posts 1 and 3. One user, no maker's answer |
| 14 | REVIEW, corrections 4 and 5 | 5.3 to 6.8 N·m; 80 mm zone | R | 5.34, 6.83; 0.2 rad × 0.4 m |
| 15 | Spot `spot_check.proto` | Error for shifted end stops | R | "Error if the measured endstops shifted from kin cal." |
| 16 | AS5047P, p. 9 | ±1.2° | R | With 0.5 mm offset, −40 to 150 °C. Printed page 7 |
| 17 | RAIK060, p. 9 | Rotor is screwed on | R | M2.5 or M1.6 by mounting case |
| 18 | ADMT4000, p. 3 | 0 to 46 turns without power | **W** | Range right, page wrong: W4 |
| 19 | procedure, finding 4 | First order "stay here" | R | Rests on register 0x020, row 40 |
| 20 | MA600 Rev. 1.0, p. 7, 34 | Factory setting is 1 kHz pulses | **W** | These pages give the code, not the delivered state: W1 |
| 21 | MA600A sheet | Pulse rate | **W** | Marked confidential. Must not be used: W1 |
| 22 | STOPBOARD 71 and 328 | MA600 at 1 kHz | R | Both lines say so. The chip must be set up first |
| 23 | VIRTUALJOINT 118 | Stop or mark at every start, or stored angle | R | Named there as not tried |
| 24 | VIRTUALJOINT 11 | "About one motor turn" | R | |
| 25 | STOPBOARD 241 | Turn set from the output angle | R | |
| 26 | COMMISSIONING 106 | Encoder, homing or rest pose | R | It adds "within half a motor turn" |
| 27 | WATCHMORE 161 | Zero check at a known angle | R | |
| 28 | PACKAGE | Silent on this | R | Searched for encoder, output, turn and slip. Not read in full |
| 29 | `cases/play.py` | The test stands the arm where the slipped sensor reads the plan | R | Line 215 |

### Only in SOURCES

| # | Citation | Claim | Verdict | What the source shows |
|---:|---|---|---|---|
| 30 | Siemens, p. 92 | Tolerance window | **W** | W6 |
| 31 | Siemens, p. 366 | Tolerance | R | Lists play, twist, temperature and coarse resolution |
| 32 | Yaskawa, p. 71 | Position check after the alarm | R | No playback until the position is confirmed |
| 33 | AS5047P, p. 3 and 9 | Field range | R | 35 to 70 mT on p. 9. Page 3 only claims rejection of an even stray field |
| 34 | RAIK060, p. 14 | ±90° allowed while off | R | Only the variant with a turn counter |
| 35 | ADMT4000, p. 3 and 18 | 16 to 31 mT, reset | R | At 25 °C. Reset by 46 clockwise turns or over 60 mT |
| 36 | IPS2550, p. 11 | ±0.1%, ±0.2% near supply limits | R | Percent of one electrical period, ideal input signals |
| 37 | MA600, p. 13, 24, 26 | Mounting, registers | R | |
| 38 | moteus `bldc_servo_control.h:336-344` | "Not a number" position | R | |
| 39 | Same file, 1330-1341 | Checks before motion | R | Valid relative position and no sensor error. Nothing on a poor match |
| 40 | moteus `registers.md`, 0x020, 0x058, 0x130 | Order default, validity, nearest turn | R | 0x020 left out means 0.0 |
| 41 | `boards.py:116` | Judges only once armed | R | |
| 42 | `cases/faults.py` | Slip sizes | R | Line 94: one turn ± 50 mrad, or 100 to 300 mrad |
| 43 | `level1-confirmation.md`; `data.py` | 16 of 16; load and inputs | R | Line 91; lines 14, 15, 21 and 38 |
| 44 | RESETSTOP | "Lines named in the report" | **W** | W7 |
| 45 | Universal Robots C161 | Movement while off, no size | R | |
| 46 | C160 | Sensor fault name | R | Off last time after a joint position disagreement |
| 47 | C263 | Sensor fault name | R | Motor encoder. Sub-code 21 involves the joint encoder |
| 48 | C75 | Sensor fault name | R | Misalignment, damage, outside field |
| 49 | C265 | Sensor fault name | R | Same kind |
| 50 | Forum thread 14410 | Two arms 360° out, no start message | R | |
| 51 | Solo homing page | Exact 40° error | R | 9:1 gear, wrong index |
| 52 | Lenze note 202400433 | Last position stored, count rebuilt | R | Valid only on the same drive |
| 53 | Finger robot homing | End-stop homing | R | Position varies a little |
| 54 | ABB IRB 6640, p. 396 | Warning on wrong turn counters | R | Viewer page 396, printed 394 |
| 55 | Toshiba TH180, p. 35 | Battery counters fail | R | Low battery voltage named as the common cause of position errors |
| 56 | Yaskawa HC article | Same | R | Absolute data missing on two axes |
| 57 | Brooks encoder guide | Same | R | Alarm below about 3.1 V |
| 58 | Ma, Hollerbach, Xu 1994 | Joint offsets from gravity | R | 134.2° found, 135.0° nominal. Used torque sensors |
| 59 | US 11,161,242 B2 | Friction averaging | R | Also says when it fails |
| 60 | US 8,760,100 B2 | One sensor across the joint | R | |
| 61 | AksIM-2, p. 21, 22, 26 | Comparison | R | Trouble above 20 mT, ring damage possible above 50 mT |
| 62 | AMT22, p. 1, 3 | Comparison | R | 0.2°. Turn count lost at power-off |
| 63 | AS5600, p. 10 | Comparison | R | ±1° |
| 64 | LSM6DSO, p. 9 | Comparison | R | ±20 mg, typical |
| 65 | ODrive forum 11666 | A guess that a magnet slipped | R | A helper's inference, not a check |
| 66 | IncOder, movement while off | ±1.5°, from a search excerpt | N | SOURCES says it was not opened. Delete the figure or write "unverified" |

## Links

SOURCES gives file names but no links for seven data sheets. Add these. "Same file" means that the download matched our copy byte for byte.

| Sheet | Link | Check |
|---|---|---|
| mayr static brake test | [mayr](https://www.mayr.com/produkte/zusaetzliche-informationen/hinweise-und-empfehlungen-zum-statischen-bremsentest_en-rotation.pdf) | Same file |
| AS5047P | [Infineon](https://www.infineon.com/row/public/documents/24/49/infineon-as5047p-datasheet-en.pdf) | Same file |
| RAIK060 | [Vishay](https://www.vishay.com/docs/32602/raik060.pdf) | Same file |
| IPS2550 | [Renesas](https://www.renesas.com/en/document/dst/ips2550-datasheet) | Same file |
| MA600 Rev. 1.0 | [Distributor's copy](https://atta.szlcsc.com/upload/public/pdf/source/20250306/86DAD15CBC233476E6C868647F94541D.pdf) | Same file. Footer says "proprietary", not confidential |
| ADMT4000 Rev. A | [Distributor's copy](https://farnell.com/datasheets/4426417.pdf) | No answer in two tries. Our local copy was read |

The seventh is the MA600A. **Do not link it.** The C160, C263, C75, C265, Toshiba, Yaskawa HC and Brooks rows have no link either. The addresses in [REVIEW](../angle/REVIEW.md) all opened today.

All web links in REPORT opened today.

## Other rules

- **Private details, home paths:** none found in the `angle` folder.
- **Quotes from sources:** none in REPORT or SOURCES. The quoted phrases there are our own.
- **Confidential marking:** found on the MA600A sheet only. For the other sheets I searched the text of the files cited in REPORT.

**Outside this audit's two files, but urgent.** The library may be published automatically. MA600A figures also stand in:

- `angle/`: sensors.md (lines 75, 93 to 96, 159, 216) and REVIEW.md (57, 141). sensors.md line 94 links to the sheet.
- `stopboards/`: REPORT (72, 73), SOURCES (18), REVIEW (28), SECOND-2 (145), SECOND-3 (90), watching (80, 81, 381).
- `guesses/`: REPORT (45, 46), SOURCES (15), REVIEW (37), SECOND, SECOND-1, SECOND-2 and stops.md.

## What this audit does not cover

- The detailed files practice, sensors and procedure, except the lines that REPORT leans on.
- Whether the simulation is right. Only its inputs and result lines were compared with the text.
- The final wording of web pages, because an extractor stood in between.
