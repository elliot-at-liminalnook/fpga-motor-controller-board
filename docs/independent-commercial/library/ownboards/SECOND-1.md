# Second look 1: do the sources say what the report says?

*2026-12-23. Reading and hand sums only. Reviewer 1 of 3, lens: source. I did not read the other second looks. It judges [REPORT](REPORT.md).*

**Most values are where the report says they are. Four need a correction before anyone acts on them.**

1. The at-rest check for the x1 current step (finding 4, card B) would probably miss it. The firmware zeroes the readings after the step is made.
2. The worst batch, 94 of 100, was tied by its designer to his own solder-mask setting. The report blames only misplaced chips, so it misses a cheap file check.
3. The two reset limits measure two different things: transistors off, and current gone.
4. The 91 against 82 result was simulated at 0.04 A of reading noise. The maker's figure for the x1 is 0.36 A.

"Page reader" means that a tool condensed the web page, so I did not see the full text.

**The test steps and limits here are proposals, not approved procedures** ([status](../procedures/README.md)).

## Verdicts

| No. | Change to what we build, buy, wire, program or test | Verdict | My evidence |
|---|---|---|---|
| 1 | Expect bad boards in a batch; name exact parts; no substitutes | **Uphold with correction** | All three counts found. The cause of 94 of 100 is incomplete |
| 1, 2 | Keep ceramic capacitors off edges; use flexible-ended types there | **Uphold** | The maker's own cure was a soft-ended TDK type and moving the parts |
| 1 | X-ray, at most 50% empty solder under chip pads | **Uphold** | TI SLUA271C p. 11, "high-power applications" |
| 2 | Do not trust the electrical test to find cracks | **Uphold** | NASA paper, abstract and section IV |
| 3 | Add up the three phase currents on every drive | **Uphold with correction** | Sums are right. The noise limit holds only away from full duty |
| 4 | Expect a possible current step on x1; the cure is unreleased | **Uphold with correction** | Change log confirmed. "On x1" is a listing, not a reported case |
| 4, card B | Find the step by logging currents at rest, no motor | **Not upheld** | Offsets are measured again after the driver chip calibrates |
| 5 | Clear the boot bit on a copied moteus | **Uphold** | ST RM0440 Rev 9, both board files, both scripts |
| 5 | Program an identity, one board at a time | **Uphold** | `fw/uuid.h`, `fw/uuid.cc`, `fw/moteus.cc:305` |
| 5, card B | Read the boot bit on bought drives | **Uphold** | Same. Nobody has published the state of a bought drive that I found |
| 6 | Two limits for the reset stop; 100, then 3,000 pulls | **Uphold with correction** | The limits exist, but for two different quantities |
| 7 | Stop using wrong current readings as a reason for Revision E | **Uphold with correction** | Counts found. The noise level is missing |
| 8 | Finger-copy limit depends on fingertip value | **Uphold** as our estimate | SHAKE step 1 table matches |
| 9 | Do not copy a drive to save money for one robot | **Uphold** | $15,500 ÷ 24 = $646. BUILDOPEN matches |
| Table | "Wrong readings" trigger: 25%, 12.5%, 0 of 60 | **Could not check** | These are our own choices. No source sets them |

## Details

### 1. Bad batches

- **8 of 40.** The maker's post gives 40 boards and 20%. The 8 is a hand sum: 40 × 0.20. Some failed at 24 V and a few more at 38 V. *Maker's report, page reader.*
- **25 of 60.** Post 800 gives both numbers. One swapped driver chip carried the fault with it. So one chip is shown bad, and the rest is inference. "Medium" confidence is right. *User report, page reader.*
- **94 of 100.** The log says that the assembler misplaced the main chip. A later update says that the KiCad default left the solder mask "completely open" around that chip. The author wrote that this made clean soldering close to impossible. *User report, page reader.*
- **Correction.** Give both causes. Solder mask is the coating that keeps solder off the copper between pads.
- **Added change.** Before ordering a stop board, look at the solder-mask layer between the pads of every fine-pitch chip. It costs minutes. `testing.md`, finding 15, and the review of `assembly.md` already state this cause, and the report dropped it.

### 2. Cracked capacitors

- The abstract says that most defective capacitors can pass the over-voltage test. Section IV repeats it for low-voltage types.
- The paper also gives an exception: 475 V would find every mechanically broken part in one 50 V type. That is a test of loose parts, not of a finished board.
- The x1 drawing does name `GRJ31CC72A475KE01K` (`hw/x1/bulk_capacitance.kicad_sch`).
- Distributor pages, seen only as search extracts, call the GRJ series soft-ended (resin electrode). A copy of Murata's sheet did not answer. So the report is right to call this part unproven.

### 3. The current sum

- **The hand sums are right.** Take phase B reading 10% high, at angle zero, with 1 A: a = 1, b = −0.55, c = −0.5.
- x = (2 + 0.55 + 0.5) ÷ 3 = 1.0167. y = (−0.55 + 0.5) ÷ 1.732 = −0.029. The size is 1.017, so 1.7% high.
- The sum is −0.05, so 5%. At the peak of phase B it is 10%.
- **The firmware measures all three currents separately** (`fw/bldc_servo.cc:1019-1021`). A sum check is therefore possible.
- **Better source for the noise.** The maker measured the sum itself: about 0.62 A RMS (`fw/test/simulation_fixture.h:195-201`). The 0.36 A comes from dividing that by √3. The report multiplies back and gets the same 0.62 A. Quote 0.62 A directly.
- **Missing condition.** The maker's 0.62 A applies with a comfortable sampling window, at gain 20 and 1.5 µs or more. The same file adds a second noise with rare, very large jumps when a phase is near full duty. Its size is exp(−half window ÷ 0.6 µs) × 8 A in the maker's x1 test.
- By hand, at 30 kHz the period is 33.3 µs. At 50% duty the half window is 8.3 µs, so the factor is about 10⁻⁶ and does not matter. At 95% it is 0.83 µs. The factor is 0.25, or 2 A times a wild random number.
- **Correction.** Run the sum check at low duty, and ignore it near full duty. Averaging 100 readings to 0.06 A also assumes that the readings are independent. That is unmeasured.

### 4. The x1 current step

- **Confirmed.** The live change log lists the fix under "Unreleased". Version 1.2.1 (2026-12-04) has one entry, about lost CAN replies. The releases page agrees. *Page reader; the local copy at `dfd74db` has the same "Unreleased" entry.*
- **Too strong.** The log speaks of some units, and says the fault shows "most visibly on the moteus-n1". It names the x1 among boards whose behaviour changes. It does not report an x1 with the fault. Write: "an x1 may have it; the maker reports it mainly on n1".
- **The proposed check is likely blind.** The order in the code is:
  1. The driver chip calibrates itself (`fw/drv8323.cc`, `StartCalibrate` to `FinishCalibrate`).
  2. The servo moves to `kCalibrating` (`fw/bldc_servo.cc:346-351`).
  3. It averages all three readings and stores them as the new zero (`fw/bldc_servo.cc:1087-1114`).
- A constant error made in step 1 is removed in step 3. So all three currents would read near zero at rest, even on a bad unit.
- My reading is that the fault is a jump as the current passes through zero. The log's wording allows this, but does not settle it. I could not open the commit (the site refused with error 429). Confidence: medium.
- **Correction to card B.** Keep the at-rest log, but do not count it as a pass. Add a slow sweep of a small current through zero in each phase, and watch the sum. That needs a motor or a resistor load, a current-limited supply and the owner's yes.

### 5. Boot bit and identity

- RM0440 Rev 9 gives the factory value 0xFFEF F8AA. Bits 27 to 24 are F, so bit 26 is 1. Bits 23 to 20 are E, so bit 23 is 1.
- Table 5 (p. 91): with those two bits set and PB8 high, the chip starts from system memory, which holds ST's loader.
- Page 92 says that the level is latched just after reset is released. So it applies to every reset, not only to the first start.
- `fw/flash.py` never touches the option bytes. `fw/program_option_bytes.sh` clears bit 26 and is a separate step.
- **c1:** net 59 appears on one pad only, the processor's PB8. **x1:** net 47 meets the processor and diodes D9 and D10 only.
- **One addition.** On x1 the firmware drives PB8 high when the I2C pull-up is switched on (`fw/aux_port.h`, `i2c_pullup_dout_->write(1)`). A reset then releases a pin that was high a moment before, with no resistor to ground. If the bit is still set, that is the likeliest way to land in the loader. *Code reading and inference, low confidence.* Card C should include some resets with that pull-up on.
- A blank board has an all-zero identity (`fw/uuid.h`) and CAN number 1 (`fw/moteus.cc:305`).

### 6. Reset limits

- `topics/RESETSTOP.md:166` asks for "off within 100 µs". Its step is about one gate and the phase current.
- `MEASURE.md:114` asks for **current gone** within 1 ms.
- These are not two limits on one quantity. After the transistors turn off, winding current still needs time to fall.
- **Correction.** Record both on every pull: gates off within 100 µs, and current gone within 1 ms. On a bare board only the first can be tested, so card C alone cannot pass the second.
- The 3.2 mm is right for its case: 0.25 rad/s × 0.4 m × 0.032 s = 3.2 mm. It covers a heavy joint and one brake time.
- The BMJ page gives 3 ÷ n for n above 30, as a 95% limit. So 3% and 0.1% are right.

### 7. Wrong current readings

- Counts found in REVEINJOINT: 91 and 82 of 630; 13 and 5 of 35; 96 of 98 at 0.145 A.
- **Missing condition.** The 91, 82, 13 and 5 were run at 0.04 A of noise. The page itself says that this favours the monitor. The false alarms were run at 0.145 A. The report puts the two side by side without saying so.
- The page also warns against comparing by "bad runs" alone. At a 30 mm limit the counts are 66 and 45, not 91 and 82.
- The direction still holds. The current-sensor row alone does still favour Revision E, 5 against 13, but only at noise that no real board has shown.

### 8 and 9. Money

- SHAKE's table gives 11.5 and 8 mA at $100,000, 7 and 4.5 mA at $200,000, and "never" at $50,000. All match. Holding a grip is "never" up to $100,000 and 23.5 mA at $200,000. The report leaves that row out.
- For 500 boards: 155 − 15,500 ÷ 500 = $124, and 155 − 30,000 ÷ 500 = $95. Both rest on a $155 shop price and our own setup guess.
- BUILDOPEN's middle cost for an x1 copy at 500 is $116. That is under $124, so an unchanged copy would just pay at that size. It does not change the answer for 24 boards.

## The contradictions table

| Row | Verdict | Note |
|---|---|---|
| `BUILDOPEN.md:125` | Uphold | The line has none of the three cases |
| `BUILDOPEN.md:135` | Uphold | The 2023 fixture post names the n1 and an mj5208 motor. The 2020 and 2022 posts, by page reader, name no motor |
| `BUILDOPEN.md:158` | Uphold | The line gives $124 only |
| `EVIDENCE-DRIVES.md:35` | Uphold | The maker gives about 2% before the change and no rate after it |
| `RECOMMENDATION.md:13` | Uphold | The line goes straight to another drive |
| `MEASURE.md:114`, `RESETSTOP.md:166` | Correct | Two quantities, see 6 |
| `WHERE-CUSTOM.md:16` | Uphold, on paper | Three separate readings exist, so a sum rule is possible. It has not run on a board |
| `drive-bought-or-reve-FINAL.md:21` | Uphold | The line has 20 of 640 against 66. REVEINJOINT now has 82 and 91 of 630 |

## What I could not check

- The commit behind the unreleased fix, and so the exact shape of the step.
- Full text of the web posts. I saw them only through a page reader.
- The state of the boot bit on any bought drive.
- The shop prices and the $30,000 setup for a stop-input copy.
- KiCad files were searched as text, not opened in KiCad.
