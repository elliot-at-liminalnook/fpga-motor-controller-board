# Second review 2 of 3, wiring: physics and engineering

2026-12-23. Reviews [REPORT](REPORT.md). Reading and hand arithmetic only. Nothing was run, built or measured. Joint figures are our simulation or estimates.

## Conclusion

**The sums are right, but two headline conclusions change when real operating points go in.**

1. **The proposed ground check misses the fault it was added for, while the CAN ground wire stays.** With a limit of 1 V it acts from about 8 A, or 300 W. The health wire already fails from 8 to 11 A. Compare voltage *with current* instead.
2. **"About 0.02 V is left" is too gloomy for our x1.** It uses a *driving* current for a *braking* joint. With our own braking figures, 0.16 to 0.26 V is left.
3. **The failing "c1 on an arm branch" is not in our robot.** Our arm drive is the n1. The c1 sits in the fingers.

The new receiver levels, the slower c1 pulse, the cable clamp and the stored reset voltage are still worth doing. All are cheap.

## Verdicts

| No. | Change | Verdict | Main reason |
|---|---|---|---|
| 1 | Move the health receiver's levels to 1.6 and 1.0 V | **Uphold with correction** | The levels work. The stated urgency does not: 0.16 to 0.26 V is left, not 0.02 |
| 2a | Measure each drive's ground across the 10 Ω | **Uphold with correction** | A fixed 1 V limit adds almost nothing with a CAN ground. Use a limit that grows with current |
| 2b | Differential health pair | **Not upheld for now** | Shift alone does not need it. Wait for the cable measurement |
| 3 | Do not remove the CAN ground yet | **Uphold with correction** | It cuts the worst pin current about 9 times, but not to a safe value |
| 4 | r4.11 does not tolerate a lost ground | **Uphold.** Changes nothing | −14 to 14 V is on the sheet. Our arm drive is already the n1 |
| 5 | Noise limit of 151 pF/m, keep filter and distance | **Uphold with correction** | It assumes 2 m of cable. At the 1 m used for ground shift, the limit is about 300 |
| 6a | Clamp cables beside each plug | **Uphold** | It takes the bend away from the crimp |
| 6b | High-strength alloy wire there | **Not upheld as a requirement** | The test bends far more sharply than a clamped cable |
| 7 | Store the reset lead's voltage, warn on drift | **Uphold with correction** | Sums right. Warn only, and compare warm with warm |
| 8 | Short gap drops the load | **Uphold with correction** | The timing is right. The free fall is about 3 to 5 mm |
| 9 | Halve the c1's pulse rate | **Uphold** | Needed even without ground shift: only 0.04 V is left with a capacitor 10 % high |

## Details

### 1. Ground shift on the health wire

**What I confirmed**

- Hot 10 AWG copper: 3.27 mΩ × 1.236 = 4.04 mΩ. Two contacts add 2.4 mΩ. Total 6.44 mΩ.
- 77 A × 6.44 mΩ = 0.50 V. The receiver sees 1000 ÷ 1125 of it, 0.44 V.
- Upper trip level at 3.3 V: 1.92 + 0.2 × 0.82 = 2.08 V (TI SN74LVC1G17, Table 5-1, straight line between rows). Room: 2.54 − 2.08 = 0.46 V.

**What is wrong**

- The 77 A is a driving peak at an *empty* battery, 24.8 V (`studies/short/branch.py`, `EMPTY`). I repeated it: 956 W per joint × 2 ÷ 24.8 V = 77 A.
- Only *braking* lowers the pulse's high level. Losses add to the current when driving and subtract when braking.
- Our supply study gives 647 W returned per heavy joint, at the drive's limit and job speed (`studies/package/supply.json`). Two joints: 1,295 W.

| Two heavy joints braking | Current | Shift at receiver | Room left, x1 |
|---|---:|---:|---:|
| Full battery, 37.8 V | 34 A | 0.20 V | **0.26 V** |
| Empty battery, 24.8 V | 52 A | 0.30 V | **0.16 V** |
| 1.5 times job speed, full | 55 A | 0.32 V | 0.14 V |
| 1.5 times job speed, empty | 84 A | 0.48 V | **−0.02 V** |

- Last two rows: 793 W of shaft power × 1.5, less 146 W of winding heat, is about 1,044 W per joint.
- So a false stop needs overspeed, an empty battery, a 3.0 V drive pin and the slowest receiver together.
- **Driving** raises the low level instead. 0.13 + 0.44 = 0.57 V, against 1.01 V at worst. That is safe.

**The arm row does not apply**

- The arm uses an n1 (`supply.py`, `CHOSEN`; PACKAGE settings table). Its step is 50 µs.
- By hand its pulse reaches 2.667 ÷ (1 + e^(−50/22)) = 2.42 V. Room: 0.34 V.
- Two arm joints return 1,352 − 1,295 = 57 W. Four return 114 W, or 4.6 A at an empty battery. The receiver loses 0.05 V. **Room left: about 0.29 V.**

**Why I still uphold the new levels**

- They centre the window. The x1's high level clears 1.6 V by 0.50 V and its low level stays 0.43 V under 1.0 V, even with the report's own 0.44 V shift.
- A 1.6 V rising level is above today's lowest, 1.48 V. So it also rejects more noise.
- The comparator's own tolerance is not in this sum. **Confidence:** high for the arithmetic, medium for the 1 m and two contacts.

### 2. The open minus wire

**The trip point is right.** Room for the low level is 1.01 − 0.13 = 0.89 V up to 1.35 − 0.13 = 1.23 V. Dividing by 0.889 and 0.124 Ω gives 8.0 to 11.1 A. At 37.8 V that is 300 to 420 W.

**Our own joint would normally hide this fault.**

- 17.3 N·m at 12 rad/s is 208 W. With 8 W of copper heat and 95 % efficiency it is 227 W, or 6.0 A.
- The shift is 6.0 × 0.124 = 0.74 V. Pulses go on.

**A fixed 1 V limit does not help there.** 1 V ÷ 0.124 Ω = 8.1 A, or 305 W. That is where the health pulses start to fail anyway. So changes 1 and 3 of the report work against each other.

**Correction: compare voltage with branch current.**

- Healthy: 6.4 mΩ. Open, with CAN ground: 124 mΩ. The ratio is 19.
- Example limit: 0.1 V + 13 mΩ × branch current. The slope is twice the healthy value.
- One joint moving alone is then caught from 0.1 ÷ (0.124 − 0.013) = 0.9 A, about 34 W.
- With a neighbour drawing 38 A it is caught from about 5.4 A.
- **At rest it stays hidden.** 5 W gives only 16 mV. A start test needs real current. See the card.

**Without a CAN ground the 1 V limit works.** 5 W through 10 Ω gives about 1.4 V. The limit is reached at 0.1 A, or 3.7 W. The x1's real idle power is not known here.

**The differential pair.** It would remove the accidental alarm, as the report says. Ground shift alone does not call for it, because new levels solve that. Cable coupling might. **Confidence:** high for the ratio, medium for 0.124 Ω, which is itself an estimate.

### 3. The CAN ground wire

- **Without it:** (37.8 − 0.7) ÷ 100 Ω = 0.37 A. This is a peak, not a steady state. It needs a moving joint that empties its capacitors. At 300 W, 1.2 mF falls from 37.8 to 10 V in about 2.7 ms: ½ × 1.2 mF × (1,429 − 100) V² = 0.80 J.
- **Even an idle drive is over the limit then.** (1.4 − 0.7) ÷ 100 Ω = 7 mA. The limit is 5 mA (ST DS12288, injected current table).
- **With it:** the peak shift is 38.5 A × 0.124 Ω = 4.8 V. Then (4.8 − 0.7) ÷ 100 Ω = 41 mA. That is still 8 times the limit. The report does not say this.
- **The healthy 3.5 A is an upper bound.** It needs the wire to run from a heavy drive straight to the star point. Two drives on one branch have nearly the same ground, so little flows between them. For a short peak, 3.5² × 10 mΩ = 0.12 W per contact. That is harmless.
- **Verdict:** keep the wire for now, but only with the current-based check. Neither choice protects the pins by itself. **Confidence:** medium.

### 4. The r4.11

- I opened the TCAN337G sheet. The bus terminal limit is −14 to 14 V, and common mode is ±12 V.
- With a CAN ground the shift is at most 4.8 V, inside the limit. Danger starts when no other ground remains, or in a short (about 19 V by grounds.md, sum G).
- PACKAGE already picks the n1 for the arm. No purchase changes.

### 5. Motor noise on a broken health wire

- 183 × 37.8 ÷ 45.8 = 151 pF/m is right.
- **The total capacitance counts, not the value per metre.** The study used 2 m, so the real limit is about 300 pF per motor lead.
- The ground sums use 1 m. At 1 m the limit is about 300 pF/m, well above TI's 33 to 164.
- A 1.6 V rising level lifts it by about 1.6 ÷ 1.48 = 1.08.
- The user report gives no volts and no filter like ours. It is a warning, not a measurement of our case.
- **Correction:** state the limit in pF per lead, and use one cable length on all pages. **Confidence:** medium, by proportion only.

### 6. Bending at the plug

- I read the patent's table again, through a page converter. The values are as stated: 21 and 20, 74 and 99, 413 and 400 cycles.
- The bend radius is 0.79 mm with a 0.4 kg pull. By hand, a wire 0.38 mm thick bent that sharply strains its outer side by about 0.38 ÷ (1.59 + 0.38) = 19 %. Failure within tens of bends is expected.
- A strand of 0.127 mm in a 20 mm loop strains about 0.127 ÷ 40 = 0.3 %. That is some 60 times less. The patent says nothing about life there.
- **A clamp removes the bend, so the alloy's gain at that spot disappears.** Alloy wire is a spare measure, not a requirement.
- Nobody has checked that such alloy crimps well in a JST GH contact. **Confidence:** high for the clamp, medium against the alloy.

### 7. The worn reset lead

- Sums repeated: 0.3 ÷ 0.7 × 25 = 10.7 kΩ, and 330 ÷ 0.83 − 330 − 25 = 42.6 kΩ.
- A 1.5 point warning is about 6 kΩ of change.
- **Heat could use up part of it.** ST says the transistor share of the pull-up is about 10 % (DS12288, note under Table 58). If that share rises by a third and the resistor by 6 % (both assumed), the pull-up moves about 9 %, or 3.6 kΩ at 40 kΩ. That is about 0.9 points.
- So warn, never stop, on this reading. Compare values taken at a similar temperature.
- The real reset test at every start remains the proof. **Confidence:** high for the sums, low that a contact rests in this range.

### 8. The short gap

- Two readings one step apart need just over 66.7 µs on an x1. Then the drive stays off.
- The wire must first rise through the 25 to 55 kΩ pull-up. With an assumed 200 pF, 40 kΩ × 200 pF × 1.2 = 10 µs. So about 0.08 ms is nearer.
- **How far the load falls:** ½ × 9.81 × (0.024 to 0.032 s)² = 2.8 to 5.0 mm at the hand. The rotor's inertia makes it less. A joint already moving down travels further.
- So this is a false stop with a small drop, not a dropped arm. A standing leg is a separate question.
- The gap lengths come from another maker's connector, set 1 mm out. They say nothing about how often ours would open.

### 9. Half rate on the c1

- 0.0587 + 0.0333 = 0.092 ms. I agree that lateness does not add up, because each step starts from a clock.
- Full rate leaves 2.18 − 2.08 = 0.10 V. With the filter capacitor 10 % high it is 2.12 − 2.08 = **0.04 V** (`circuits.json`).
- Half rate leaves 0.46 V, or about 0.43 V with that capacitor.
- **Extra gain:** the c1's health signal moves from half its motor switching rate to a quarter. That makes a rate check easier.
- If the levels of finding 1 change too, half rate is a second safeguard rather than a must. **Confidence:** high for the sums.

## Experiment cards

*Proposals only. No hardware step here is approved for use. Each needs the owner's written yes first.*

| Question, and why | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| Does a current-based ground limit find an open minus? The fixed limit does not | Add 0.124 Ω and 10 Ω paths to the open-minus case. Compare 1 V with 0.1 V + 13 mΩ × current | 8 A against 0.9 A for one joint alone | A healthy move trips the new limit | Light, **first** |
| Can a start test find it with no motion? | Push current that makes heat but no torque, brake closed. Whether moteus allows this is not checked | 40 A peak makes 65 W, 1.7 A: 0.21 V if open, 0.01 V if healthy | Under 0.05 V when open | Light, then hardware, high |
| Does health survive real braking? | The report's shift card, with 34, 52 and 84 A | 0.26, 0.16 and −0.02 V left | Failure at 34 A | Light, high |

## What I did not check

- The ODrive, Sevcon, forum and connector-paper pages. I judged only whether their effect fits our joint.
- Real cable lengths, the place of the stop boards and the x1's idle power. Every shift scales with them.
- Whether braking power peaks on both heavy joints at the same moment.
- The other second reviews. I did not read them.
