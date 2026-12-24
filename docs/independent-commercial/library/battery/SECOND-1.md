# Battery: second review 1, source check

**The main advice survives, but three numbers behind it need correcting.** TE's current resistor sheet does state a pulse length, 200 ms. The thermal cut-out is even slower against its limit than the report says. Eight battery strings are not enough once any wire is counted.

Written 2026-12-23. Reading and hand arithmetic only. Nothing was built, run or measured. Project numbers are simulation or estimates. I did not read the other second reviews.

## Verdicts

| Finding | Change to the project | Verdict | My evidence |
|---|---|---|---|
| 1 | Work out battery current over time before choosing a pack. Do not buy one yet | **Uphold** | The budget is only 1.55 V, and no stored whole-robot battery current was cited |
| 1 | Replace 35 and 8.7 mΩ with about 20 and 5 mΩ at 15:1 | **Uphold with correction** | About 19 and 4.7 mΩ when the watts are also moved to 15:1. Eight strings leave about 1 mΩ for all wire, so they fail in practice |
| 2 | Main fuse at the battery's plus terminal, before the contactor | **Uphold** | Mersen pp. 12 and 13 say both things. `STOPBOARD.md:34` has no fuse there |
| 2 | JJN-200 as the size | **Not upheld as a choice.** Study candidate only | The report also says the size is open. The 4 ms is extrapolated below the printed curve |
| 3 | Specify the clamp resistor by joules, at least 154 J | **Uphold with correction** | Also name the pulse length and peak power. TE Rev F2 (09/26) p. 3 gives 200 ms |
| 3 | HSC100 as first candidate | **Uphold with correction** | Stronger than reported on pulse length. Start temperature and pulse count are still not stated |
| 4 | Rerun the clamp at 15:1, also with 0.82 Ω | **Uphold with correction: low priority** | Stored runs already cover more power: 1,593 W a branch gives 42.3 V at 1.0 Ω and 42.0 V at 0.8 Ω |
| 5 | Give the stop logic cell voltage, cell temperature and "charging blocked" | **Uphold with correction** | The TI numbers are right. They show that a pack can refuse charge, not that a bought pack will report it. Make reporting a buying condition |
| 6 | Keep both charging arrangements open. Test the clamp before each session | **Uphold** | 52.93 V stored, 54 V limit. `STOPBOARD.md:256` already lists a 1 ms clamp test at every start |
| 7 | Do not rely on a thermal cut-out for a stuck clamp | **Uphold with correction** | By TE's stricter graph the limit comes after about 0.25 s, not 1.75 s |
| 8 | Write "sealed lead-acid, not lithium" | **Uphold** | Both project lines lack the word. The accident report supports the danger, but does not call that battery "sealed" |
| 9 | On smoke, leave. Do not walk the robot to safety | **Uphold** | 13 s in one test, within 10 s in another. Powder failures confirmed |
| 10 | Leave `max_regen_power_W` off. Correct the reason in `PACKAGE.md:139` | **Uphold with correction** | The code keeps the braking *request*, but later limits can still reduce it. 130 W is true only at our 60 A setting |

## Details

### Finding 3: a newer TE sheet answers the open question

- The report uses the 10/2011 issue of TE 1773035. **The current issue is Rev F2, 09/26.**
- Its p. 3 titles both graphs "PULSE LENGTH 200MS". The 2005 and 2011 issues do not. The curves look the same.
- Source: [TE 1773035 Rev F2](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=showdoc&DocId=Data+Sheet%7F1773035%7FF%7Fpdf%7FEnglish%7FENG_DS_1773035_F.pdf). I read it in full, but a copy is not in the project library: the scripted download returned a web page. Type: maker's specification. Confidence: high for the 200 ms, medium for joules read by eye.
- **What it means for the HSC100.** 360 J in 200 ms is 1,800 W on average. Our clamp's peak is 42.3² / 1.0 = 1,789 W.
- 154 J at that power is 154 / 1,789 = 86 ms of on-time. That is less power and less time than the graph allows, if TE's pulse is rectangular. TE does not say that it is.
- The power margin is only about 1%. A resistor 5% low takes 42.3² / 0.95 = 1,883 W. The energy margin is still 360 / 154 = 2.3 times.
- **"Eightfold" is not a like-for-like comparison.** Vishay's 17.4 J is for pulses under 100 ms (30406, 09-Feb-2026, p. 4). TE's 140 J is for 200 ms. The advice stands: Vishay's own table still rules out the RHA050.
- **Still to ask TE:** start temperature, pulse shape and number of pulses. Drop the question about length.

### Finding 7: the resistor's limit comes sooner

- The 1.75 s comes from TE's overload graph: 25 times rated power for 1 s, so 2,500 J.
- The pulse graph in the same sheet is stricter. At 1,429 W, 360 J is reached in 360 / 1,429 = **0.25 s**.
- The two graphs disagree. 2,500 W for 1 s would mean 500 J in the first 200 ms, above the 360 J curve. Use the stricter one until TE explains.
- The report's 7 s for the case to reach 120 °C is then about 28 times too slow, not four. That 7 s is itself an estimate from another maker's part weight.
- The board's 20 ms check still works: 1,429 W × 0.020 s = 29 J.

### Finding 1: the sum holds, the string count does not

- Confirmed: `points.csv:875` is the 15:1, nine-cell, 20 kHz, bad-day row, with margin 0.010. `near.json` gives 26.1 V at rest and 41.1 A at 23.25 V, which is 956 W.
- The 956 W was worked out at 14:1. `branch.py:26-29` multiplies torque by the gear ratio, and the peak current hardly changes (56.9 to 56.7 A). So the shaft part grows by about 7%.
- By hand: winding heat is 1.5 × 0.024 × 1.3 × 56.9² = 152 W. Shaft power is 956 × 0.95 − 152 = 756 W, or about 807 W at 15:1.
- (807 + 151) / 0.95 = 1,008 W, and 1,008 / 24.55 = 41.1 A a joint. **1.55 / 82.2 = 18.9 mΩ for two joints, 4.7 mΩ for eight.**
- Eight P42A strings are 18 mΩ. That leaves about 1 mΩ for the contactor (up to 0.4 mΩ, GV24 p. 1), fuse, plugs and cable.
- Ten strings are 14.4 mΩ and leave about 4.5 mΩ. That is 90 cells, about 1.4 kWh and at most 6.3 kg of cells.
- The P42A sheet gives 16 mΩ as *typical*, at 10 A for 1 s. It does not state the charge level. Our case is a nearly empty pack, so the real figure is unverified.
- This is a harsh bound, not a proven need. That is why battery current over time comes first.

### Finding 2: right order, unproven size

- Mersen p. 12 puts the fuse upstream of the contactor. Its p. 13 summary of the American code asks for protection at the source, next to the storage. That code is for buildings, so it is guidance here.
- Eaton 1025 (December 2016) p. 1 confirms 160 V and 20 kA DC for 15 to 600 A. I found no newer issue, but could not open Eaton's own site to be sure.
- Its curve stops at 10 ms and shows *average melting* time. The 4 ms is an extrapolation, and the time to stop the arc is not given.
- GV24: 12 ms is the maximum release time (p. 2). 3,000 A is for one break at 400 V (p. 1). Both confirmed.
- A pack stiff enough to leave room for wire gives more than 1,890 A. At 14.4 mΩ it is 37.8 / 0.0144 = 2,625 A before wiring, close to the contactor's 3,000 A. **Choose pack, fuse and contactor together.**

### Finding 4: the answer is mostly stored already

- The scaling is right: 2 × 704 + 57 = 1,465 W, and 1,665 / 1,465 = 1.14.
- `supply.json` holds two cases near or above that power. 1,438 W a branch peaks at 42.29 V. 1,593 W peaks at 42.30 V. Both use 1.0 Ω.
- Trouble starts higher: 2,231 W reaches 46.86 V.
- Those cases raise arm speed, not the leg gear, so energy and timing differ. A rerun is still tidy, but it should not hold up anything.

### Finding 5: numbers right, reach limited

- TI's download is still SLUSE13B. Table 16-1, p. 68, confirms 4.30 V, 500 ms, 8 A, 160 ms, 0 °C and 45 °C.
- It is a design example for 16 cells, not a rating of any pack.
- P42A charging at 0 to 45 °C is confirmed. P45B allows 0 to 60 °C, so the hot limit depends on the cell.

### Finding 8: one word is ours, not the source's

- AAIB confirms 60.7 Wh, lithium iron phosphate, smoke after the master switch was turned off, and no cause found.
- The report uses "sealed" only for the lead-acid battery it replaced. Write "a 12 V lithium battery sold to replace a sealed lead-acid one".

### Finding 9: confirmed, with one condition

- The fire institute's page gives 13 s from first visible smoke in the open. The living-room figure is within 10 s of *sustained* gas, which is not the same start point.
- Firehouse confirms that the protection board was bypassed and that the pack was sold as 1.2 kWh.
- NIOSH confirms more than 6 and 5.5 minutes of smoke, and flames returning 2.5 and 15 minutes after dry chemical. A second pack type returned after about 2 minutes.

### Finding 10: right setting, reason too absolute

- `bldc_servo_structs.h:663-669` and `bldc_servo_control.h:1434-1494` confirm that heating current is added and the braking request is unchanged.
- After that, a power limit scales both currents, and a voltage limit serves the heating current first (`bldc_servo_control.h`, `ISR_DoCurrent`). So braking torque can still fall in those cases.
- 1.5 × 0.024 × 60² = 130 W holds for `max_current_A` = 60, which `PACKAGE.md` sets. At the delivered 120 A the same sum gives 518 W.
- Suggested reason for `PACKAGE.md:139`: "It heats the motor, covers only about 130 W at 60 A, and can take voltage from braking".

## Not checked

- I did not reopen the Vishay pulse guide, the KEB article, the MIT guidance or the VESC threads. No verdict above rests on them.
- I did not check the 154 J itself beyond its line in `LATEST.md:107`. It rests on our own guess of about ±1% threshold spread.
- Joules and melting times were read from graphs by eye.
