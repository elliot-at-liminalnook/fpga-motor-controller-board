# Second check 3 of 3, area "wiring": does each change help?

2026-12-23. Lens: **consequence**. If the finding is true, does the change fix it, what does it break, and is there a cheaper one? Reading and hand sums only. Nothing was run, built or measured. Judged against [REPORT](REPORT.md); the other second checks were not read.

## Answer

**Ground shift does need a design change, but at another place than the report says.** Our stop board already reads two voltages from each drive, and both have fixed limits. By hand, normal ground shift crosses those limits before it stops the health pulses. The cheap cure is to use the drive's 3.3 V reading, which already contains the shift. A new ground input is not needed.

**Act on five things:** correct those two limits, make an open minus wire end in a supply cut, correct the open-minus row, halve the c1's pulse rate, and hold the signal plugs as well as the power plugs.

**Do not act yet** on a new health receiver, alloy wire, or a stored reset-lead value.

## Terms

- **Ground shift:** the voltage between the drive's ground and the stop board's ground, caused by current in the minus wire.
- **3.3 V lead:** the wire that brings the drive's own 3.3 V to our board (debug plug pin 6).
- **Window:** a lower and an upper limit. Outside it, the board closes the brake.

## Table

| Finding | Change | Verdict | Main reason |
|---|---|---|---|
| 1, 2 | Measure each drive's ground across the 10 Ω | **Uphold with correction** | Right need, wrong pin. Read the 3.3 V lead instead, and correct two windows (A, B) |
| 2 | Act on an open minus wire | **Uphold with correction** | Detection alone leaves the drive powered through thin wires. Brake first, then cut the branch (C) |
| 2, contradiction 1 | Correct "open minus means no power" | **Uphold** | The model removes power, so it never tests this fault (C) |
| 1 | New trip levels or a differential pair for health | **Not upheld yet** | The 0.02 V assumes 77 A of braking. Our own bound is 34 to 48 A (D) |
| 9 | Halve the c1's pulse rate | **Uphold with correction** | Worth it for part tolerances, not for ground shift (E) |
| 3 | Do not remove the CAN ground wire yet | **Not upheld as a change** | It is what a builder does anyway. Write the choice down (F) |
| 6 | Clamp cables beside each plug | **Uphold with correction** | Already asked for on power plugs. New for signal plugs (G) |
| 6 | High-strength alloy wire at the plugs | **Not upheld** | Tested without a clamp, at a bend the clamp prevents (G) |
| 7 | Store each reset lead's voltage, warn on drift | **Not upheld** | Ground shift alone would set it off. The start test and supply cut remain (H) |
| 4 | No r4.11 where a minus can open | **Not upheld as a change** | The current parts list uses x1, n1 and c1 |
| 5 | Measure real cable coupling first | **Uphold** | Cheap, unpowered, and it decides the receiver |
| 8 | Short stop-wire gap drops the load | **No change proposed** | The report gives a fact, not a cure. A slower filter delays a real stop by the same time |

## Details

### A. Two existing limits fail before the health wire

**Claim.** The board's rules close the brake when the drive's 3.3 V reads outside 2.9 to 3.6 V. They also close it when the reset lead reads outside 0.83 to 0.955 of a **fixed** 3.3 V. Each acts on one reading.
Source: `studies/stopspec/walk.py`, `rules()`; `limits.py`, `reset_ratio_low` and `reset_ratio_high`. Type: code reading. Confidence: high for the rules.

**Hand sum.** The report's 0.50 V at 77 A is 6.5 mΩ on the heavy branch. When the drive pulls hard, its ground sits above ours.

| Check | Shift that trips it | Current on the heavy branch |
|---|---:|---:|
| Reset lead, 25 kΩ pull-up (healthy share 0.930) | 3.3 × 0.955 ÷ 0.930 − 3.3 = **0.09 V** | about 14 A |
| Reset lead, 40 kΩ pull-up (share 0.892) | 3.3 × 0.955 ÷ 0.892 − 3.3 = **0.23 V** | about 36 A |
| Drive's 3.3 V, upper limit | 3.6 − 3.3 = **0.30 V** | 46 A |
| Health pulse, x1, report's worst corner | 0.46 ÷ 0.89 = 0.52 V, braking only | 80 A |

- So a healthy heavy joint that pulls hard could be stopped, well below the 77 A peak.
- Type: estimate on a paper design. Confidence: medium. The 1 m of cable is still a guess.
- **Limit of this point:** STOPBOARD's text says "of the drive's 3.3 V". A board that divides by the measured value would not have the first two rows. The code divides by a constant.

### B. The cheaper fix: use the 3.3 V lead

1. **Divide the reset-lead reading by the measured 3.3 V reading.** Both rise by the same shift, and the lead's divider returns to our ground. The ratio stays 330 ÷ (330 + pull-up), whatever the shift. This costs software only.
2. **Read ground shift as "3.3 V reading minus 3.3 V".** Widen its window to about ±1 V, the report's own starting limit.
3. **Give that input a divider that reads to at least 5 V and survives about 41 V** (37.8 + 3.3).

**Why it beats the report's input across the 10 Ω:**

| | Across the 10 Ω | On the 3.3 V lead |
|---|---|---|
| New processor pins | One per joint. For four joints the 64-pin part already falls short (68 needed, 52 there) | None. The pin exists (`signals.csv`, line 10) |
| Braking, drive ground below ours | Negative voltage, so it needs an offset | Stays positive, about 2.8 V |
| Its own wire breaks | Reads 0 V, which looks perfect. STOPBOARD says nobody notices an open lead ground | Reads 0 V and is noticed at once |
| Error | Small | The drive's 3.3 V tolerance, not looked up |

- [Part 10's review](../failures/part-10-REVIEW.md) already noted that the 3.6 V limit sees an open minus, if the input can read above 3.3 V. It did not note that normal shift crosses the same limit.
- **New failure to design out:** the same lead feeds the gate of Q1. With the minus open and no CAN ground it could rise far above that part's ±20 V gate limit (onsemi BSS138 sheet, absolute ratings). It needs a clamp in either version.

### C. An open minus wire needs an action, not only a reading

- **The model cannot test it.** `walk.py` sets `powered` to false for this break. "Kept, at once" follows from that line.
- **After detection, today's rules only close the brake.** The stop wire opens after 45 ms. The branch is cut only if the joint still moves, pulses go on or the reset lead fails. An idle drive would stay powered through a thin wire.
- **Correction:** after the brake has gripped, close the other brakes on that branch and open the branch switch. It sits in the plus wire, so it ends the current by any return path.
- **Cost:** the branch's other joints stop too. That fits a wiring fault that can destroy a drive.
- **Not solved:** with no CAN ground and a loaded motor, the drive's supply may collapse before the brake grips. By hand, 300 W is 8 A, and 8 A into 1.2 mF is 6.6 V per ms. The brake needs 24 to 32 ms.
- With the CAN ground fitted, a 1 V limit acts at about 1 ÷ 0.124 = 8 A. Below that the fault stays hidden in both versions.

### D. The health receiver: run the simulation before changing the part

- The failing case is braking. The report assumes braking current equals the 77 A driving peak.
- Our own bound is **647 W returned per heavy joint** (`studies/package/supply.json`, `returned_W_one_leg`; quoted in PACKAGE). Two joints give 1,294 W.
- 1,294 ÷ 37.8 V = 34 A. At an assumed empty battery of 27 V it is 48 A.
- Shift: 0.22 to 0.31 V. At the receiver: 0.20 to 0.28 V. **Room left: 0.18 to 0.26 V, not 0.02 V.**
- **The c1 on an arm branch is not our design.** PACKAGE puts the n1 on arms and considers the c1 for fingers. An arm joint returns about (1,351.6 − 1,294.7) ÷ 2 = 28 W. Four give 3 A, or about 0.04 V.
- If a change is still needed, prefer the comparator (rise 1.6 V, fall 1.0 V) over the pair. It adds no wire and no drive firmware, and it keeps the accidental open-minus alarm.
- Would change this verdict: a measured shift above about 12 mV per amp, or a simulated x1 pulse that fails above −0.35 V.

### E. Halving the c1's rate

- The reason is part tolerance. The c1 has 0.10 V of room, and a 5% high supply with a 10% larger capacitor uses it up ([noise](noise.md), finding 10).
- Finger current is small (4.2 A peak), so ground shift adds little.
- It is one change to a patch we already carry, against a new part on the board. The x1 already runs at the slower rate.
- **Condition:** the emulator must confirm the 0.092 ms longest gap first. If the comparator of D is fitted, this change is not needed: 1.92 V is above 1.6 V.

### F. The CAN ground wire

- Whether our cable has this wire is undecided ([part 10](../failures/part-10.md), test 6). "Do not remove it" therefore gives a builder nothing new.
- **What helps:** add the wire to STOPBOARD's wire list and state the choice. The open-minus walk gives different answers with and without it.
- I lean towards fitting it while the limit in B exists. The drive then keeps working while the brake closes. Confidence: low, not simulated.

### G. Clamp yes, alloy no

- The drive maker already asks for strain relief on its power plug (`electrical-setup.md`, "Power Connectorization"). Part 10 asks for a cable clamp on every power plug.
- **New and worth adding to PACKAGE:** the same for the debug, stop, health and CAN plugs. A flicker there stops a joint or drops it.
- **New failure:** a clamp moves the bend to its own edge. Leave slack on the plug side and round the edge.
- The alloy figures come from ±60° bends round 0.8 mm. A clamp exists to prevent that bend. Nobody checked whether the plugs' crimp contacts accept such wire, or whether small lengths can be bought.

### H. The stored reset-lead value

- The proposed warning is 1.5 points, or about 0.05 V. By hand, 0.06 V of ground shift does that, at about 9 A on the heavy branch. It would warn in normal use.
- A worn lead gives a weaker stop, by the report's own words. The start test already resets every drive for real.
- After fix B1 the value is free to log. Log it, but build nothing on it.

## Order of work

*Proposal only, not approved for use. Any hardware step needs the owner's written yes first.*

1. **Light, first:** extend the report's first card. Sweep −1 to +1.5 V of shift and check **three** things: health pulses, the reset-lead ratio and the 3.3 V window.
   *By hand:* the fixed reset ratio fails near +0.09 V, the 3.3 V window at +0.30 V, health at −0.52 V. *Would change our minds:* health fails first.
2. **Light:** repeat the open-minus walk with the drive still powered, with and without a CAN ground, and with the branch cut of C.
3. **Hardware, unpowered:** cable coupling. Then the real shift with a dummy load.

## Not checked

- The 1 m cable length, the 10 mΩ CAN contacts and the position of the stop board. If its ground joined the branch minus close to the drives, most of the shift would vanish. No page fixes that position.
- The patent, forum threads and bus-chip sheets. My verdicts do not rest on them.
- Whether real braking current stays under the 647 W bound. It is our simulation.
