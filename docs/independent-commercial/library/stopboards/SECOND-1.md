# Second review 1 of 3: do the sources say it?

*2026-12-23. Reading and hand sums only. Nothing was run or measured. Project numbers are our simulation or estimates. I did not read the other second reviews. I searched REVIEW.md for one question (finding 4) and saw a few of its lines.*

**1. Most of the report survives.** I opened the cited page or code line for findings 1 to 11. Five hold as written, five need a correction, and one could not be checked from a source we may use.

**2. Remove everything taken from the MA600A sheet.** Every page I saw of our copy is marked confidential, with no copies or distribution without permission. Our rules forbid using it. *(Done since, in this folder.)*

**3. Finding 5 cites the wrong shunt.** Our parts list has the larger 3920 size. Its limit is 3 nH, not 2 nH, so the problem is bigger.

**4. The first job is right:** plant the missing fault, then compare relay and boards again.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1 | Plant "output stage ignores off" with 1, run the comparison again | **Uphold with correction** | `faults.py` 46 gives no value, so 0. `level1.py` 50 passes it on. `more.cpp` 13 reads 0 as "off". But line 51 still switches off the drive's own watchdog, so the fault was half planted |
| 2 | Let the robot computer send "stop"; count "motor off" | **Uphold** | My own count of the stored file: 32 runs on 8 machines, 28 without machine 11. `host.py` sends only position orders |
| 3 | Health timer about 0.5 ms: 47 kΩ, 10 nF | **Uphold with correction** | SCES586E table 7-1: one edge direction per input. The time is scaled from a 10 kΩ value. Our virtual joint runs at 20 kHz, not 15 |
| 4 | Drop the four-filter repair, simulate another driver first | **Uphold** | SLUSEE5E p. 7, 10, 37–39. Limits of four other chips read |
| 5 | Put shunt inductance in the short-circuit model; fix the 0.5 mΩ part | **Uphold with correction** | Listed part is CSS2H-3920R-L500F: below 3 nH. 378 A/µs × 3 nH = 1.13 V |
| 6 | End precharge on every trip | **Uphold** | SLUSEE5E p. 23, note |
| 7 | Feed contactor and logic ahead of the contactor, through a fuse | **Uphold** | STOPBOARD 34–36 and 234 |
| 8 | Program each angle chip | **Could not check** from a permitted source | See below. Reading the setting back is wise anyway |
| 9 | Protect every wire that leaves the board | **Uphold** | DS12288 Rev 6 p. 82, table 14 |
| 10 | More room in the 24 V supply; second brake diode | **Uphold with correction** | LM5013 and TPS1H200A ratings are there. The 0.12 J is a rough upper sum |
| 11 | Bought mayr module as brake drive on the first joint | **Uphold with correction** | 5 A only up to 45 °C. At 70 °C it is 2.5 A |
| Contradiction, STOPBOARD 255 | Test the brake at 1.3 times the load, 22.5 N·m | **Uphold** | DGUV sheet, table 2, item 2.3: 1.3 times the load torque |

## Details

### Finding 1: the fault was half planted, not absent
- `backups.py` 12 plants the same fault with 1. There a weak wrong voltage pushes on until the reset, 3.8 ms, or the supply cut, 30 ms. So the model can do the fault.
- In the comparison, "strong wrong voltage, output stage ignores off" ended after 0.15 to 0.38 ms with the relay alone. I read all eight values.
- `level1.py` 51 also stops the drive's own watchdog, whatever the value. So those rows tested a dead watchdog, not a deaf stage.
- Two faults on seven counted machines give 14 runs. The 16-machine table has three such faults (lines 86, 103, 113). Both numbers are right.
- **Better wording:** "was never deaf in the fault tables", not "never happened".

### Finding 2: the count is right, the forecast is a guess
- The four faults are: output stage ignores off, health wire stuck healthy, joint angle sensor slipped, and frozen with a dead watchdog.
- In all four the brake closed and the "motor off" time is empty.
- With a bus "stop", only the frozen case should remain: 7 of 28. That is reasoning, not a run.
- "Our boards may miss a deaf stage too" fits `walk.py` 94–98 for a **planned** stop only. `boards.py` has one more net: it resets the drive if the joint moves over 0.05 rad after the stop.

### Finding 3: right edge rule, softer time
- Table 7-1 shows a rising edge on B **or** a falling edge on A. `parts.py` 28 counts any change. So the simulation was kinder than the chip.
- TI prints 100 to 110 µs at 10 kΩ and 10 nF (p. 7). At 47 kΩ this is scaled by hand: 0.47 × 0.99 × 0.95 = 0.44 ms and 0.47 × 1.1 × 1.01 × 1.05 = 0.55 ms. TI prints no limit at 47 kΩ.
- The x1 default is 15 kHz (`bldc_servo_structs.h` 509). `outside/data.py` 34 sets our joint to 20 kHz. Useful edges then come every 100 µs, not 133.
- So 0.5 ms is safe for both rates. The 170 µs belongs to the default rate, and card B must record at both.

### Finding 4: ratings confirmed
- TPS48111: 60 V/µs on VS, CS+, CS− and ISCP, and ±0.3 V between CS+ and CS− (p. 7). It opens in 1.6 µs at most (p. 10). The speed limit is new in the April 2026 edition (p. 42).
- TI draws filter parts on the sense pins (figure 9-18), but for radio noise and false trips. It does not promise that they cure the speed problem.
- TPS4800, TPS4810 and TPS4813: −1 to 100 V between the sense pins, no speed limit found, 4 to 4.3 µs, no current output found. TPS4816: −0.3 to 0.4 V, 5 µs, current output with direction.
- The 0.20 and 0.7 V are hand sums with the usual formula. I repeated them: 16.2 V × 0.12 ÷ 2.718 = 0.72 V.
- **Open:** [silicon](../switch/silicon.md) names TPS4800 as the first chip to test. Card C leaves it out. One page should give the reason.

### Finding 5: wrong part, larger problem
- `supervisor_bom.csv` line 4 lists CSS2H-3920R-L500F. The report cites the CSS2H-2512 sheet.
- [Bourns CSS2H-3920](https://www.bourns.com/docs/Product-Datasheets/CSS2H-3920.pdf) promises below 3 nH for this material. The 2512 promises below 2 nH.
- By hand: 37.8 V ÷ 0.1 µH = 378 A/µs. Times 3 nH = **1.13 V**, against 0.3 V allowed. Both are upper limits, not typical values.
- In the R material the 3920 sheet lists 0.2, 0.3 and 0.5 mΩ. There is no 0.25 mΩ. Two 0.5 mΩ parts side by side give it, and may also halve the inductance.
- The 70 A trip is right: 35 mV ÷ 0.5 mΩ. That is below the 77 A healthy peak.
- **Missing in the report:** the chip also allows 100 mA between these pins for 1 ms (p. 7). A resistor in the pin lead may therefore make the pulse harmless. TI does not say so. Ask or measure before rejecting the chip for this reason.

### Finding 6: confirmed
- The note says that a trip leaves the precharge output as it was. 37.8 V ÷ 15 Ω = 2.5 A and 95 W are right.
- The hardware delay chain also ends precharge once the run latch drops. The gap is a short that only the driver chip notices.

### Finding 7: confirmed in our own drawing
- The 24 V supply starts after contactor and fuse, and the contactor coil needs the board.
- STOPBOARD 393 already allows a bench supply for a first joint. So this blocks the robot, not the first bench test.

### Finding 8: the source problem
- **MA600A:** our only sheet is marked confidential and not for distribution. I use nothing from it here. The MA600A is "unverified". *(The statements taken from it have since been removed from this folder.)*
- **MA600 Rev 1.0:** 44 lines in our copy carry the footer "MPS Proprietary Information". It looks like the maker's ordinary footer on a released sheet. *(Settled since: a public sheet with that footer may be cited.)*
- I looked for another public source. The maker's product page did not load, and the main header of its open Arduino library covers only the older SPI chips. One search found no other page with the factory setting.
- **What stands without either sheet:** do not trust an angle chip as delivered. Write its setting, read it back, and let the start test refuse a joint without pulses.

### Finding 9: confirmed
- Table 14: 4.0 V on TT pins. Most other pins allow the supply plus 4.0 V, about 7.3 V. 37.8 V is far above both.
- No pin numbers are assigned yet, so "may kill" is the right strength.

### Finding 10: ratings right, energy rough
- LM5013: 3.0 A nominal and 3.5 A maximum are recommended operating values (p. 6). The peak limit is 3.7 to 5 A (p. 7).
- Average current: 2.5 A + 3 × 0.26 A = 3.3 A. That is over nominal and under maximum. "No reserve" is fair.
- TPS1H200A: 40 mJ, one pulse, 13.5 V, 8 mH, 150 °C (p. 4). Its clamp is 45 to 65 V.
- 45 V × 0.8 A × 3.3 ms = 0.12 J assumes that the current does not fall during the gap. It falls a little, so the true value is somewhat lower and still well over 40 mJ.

### Finding 11: a bench part, with a heat limit
- Read in B.0181002.EN: holding voltage ±20 %, so 6.4 to 9.6 V at the 8 V setting. Not suitable as the only safety disconnection.
- **Add:** 5 A only up to 45 °C, 2.5 A at 70 °C. Our coil takes 2.5 A to open, so a hot robot has no room. A cool bench does.
- **Add:** the printed coil power is for at most one cycle a minute. For faster repeated stop tests the manual gives a formula to work out the allowed power first.
- Hours add up from `hours.csv`: 445 for the logic board, 276 for the small board, 607 for both. 180 is 445 less six blocks. These are our estimates.

## What I could not check

- The TI forum thread about a failed TPS4811. I did not try it. The report rests nothing on it.
- Whether a newer edition of any TI sheet exists than the copies in our folder.
- Every simulated number beyond the stored result files.
