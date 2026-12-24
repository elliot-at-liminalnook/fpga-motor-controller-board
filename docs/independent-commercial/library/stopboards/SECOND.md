# Second review, counted: repair the comparison first, draw neither board

*2026-12-23. Reading and hand sums. Project numbers are simulation or estimates; nothing was measured.*

**Nine of eleven changes stand, most with a correction. Two fell.** What to buy or draw first stays the same.

A change needs two of three reviewers ([1](SECOND-1.md), [2](SECOND-2.md), [3](SECOND-3.md)). Numbers: findings in [REPORT](REPORT.md). "Opened": I read the source again.

## Changes that stand

|No.|Final wording|Votes|Evidence|File|
|---|---|---|---|---|
|1|Plant "output stage ignores off" with value 1, repeat the comparison|3|Opened: `faults.py` 46 gives 0, `more.cpp` 13 reads 0 as "not broken"|VIRTUALJOINT, RECOMMENDATION 44, STATUS 142, BOARDFIRMWARE 117|
|2|Robot computer sends "stop", but after the careful handover. Count "motor off" in its own column|3|28 of 154 (reviewer 1 recounted). Opened, HOLDARM: with a dead brake the old stop dropped 18 of 20 arms, the handover 5|VIRTUALJOINT 12, 194, 200|
|3|Health timer 47 kΩ, 10 nF (0.44–0.55 ms). Raise the program's own limit to about 0.5 ms. Simulate one edge direction|3|SCES586E table 7-1. Opened: `lapse_us = 230`|STOPBOARD 280, 312; `stopboard.c` 17; `boards.py`|
|4|Drop the four-filter repair, correct "supply pin only". Simulate another driver before that board is drawn, not now|2|SLUSEE5E p. 7|SHORT 138, LATEST 103, ARCHITECTURE 139|
|5|Parts list: 0.25 mΩ (two 0.5 mΩ side by side). Shunt inductance enters the model with 4|3 (model 2)|Opened, Bourns CSS2H-3920: below 3 nH, no 0.25 mΩ listed. 378 A/µs × 3 nH = 1.13 V at most. 35 mV ÷ 0.5 mΩ = 70 A, below the healthy 77 A|`supervisor_bom.csv` 4, SHORT 120|
|6|Order precharge only while charging|3|Opened: `stopboard.c` 217 keeps it on in normal running|`stopboard.c`, STOPBOARD 240|
|7|Feed only contactor coil and logic ahead of the contactor, through a fuse. The brake supply stays behind it, so a dropped contactor still closes the brakes|3|STOPBOARD 34–36, 234|STOPBOARD|
|8|Write each angle chip's output setting, read it back, refuse to start without pulses|2|MA600 Rev 1.0 tables 10, 29: no pulse pin as delivered. MA600A **unverified**, see below|STOPBOARD 71, 328|
|9|Resistor **and** clamp on every wire leaving the board. No added capacitor on the angle wire|3|DS12288 table 14. The health filter would shift the angle about 3° (estimate)|STOPBOARD 71, 220|
|–|Test the brake at 1.3 × 17.3 = 22.5 N·m, arm supported|3|DGUV sheet, item 2.3|STOPBOARD 255|
|–|Small board without processor: only a candidate to simulate, with reset delays of 3 and 45 ms and a broken health wire|2|Reasoning|REPORT card A|
|–|Supply-cutting board stays on paper|2|4 to 7 are open|RECOMMENDATION 44|

Finding 3 breaks the locked prediction "0.15 to 0.25 ms". Write a new one.

## Changes that fell

- **10, more reserve in the 24 V supply, second brake diode (1 of 3).** One joint takes 2.5 A of 3.0 A. For four joints, shift the brake pulses in the program.
- **11, bought module instead of our brake drive.** It has no stop memory or reset. Two of three keep it as a bench part only. Opened, mayr sheet: 5 A up to 45 °C, 2.5 A at 70 °C. Our coil needs 2.5 A.

## A source problem, settled since

- **Everything taken from the MA600A sheet is out of this folder.** That sheet is marked confidential.
- **The MA600 Rev 1.0 sheet stays.** Its footer says "proprietary", not confidential, and a distributor hosts it openly. The maker's own page did not load for us.

## Undecided, and what would settle it

- **Relay, small board or both:** card A as corrected. By hand, a strong wrong voltage beats the brake, so model the fuse too.
- **Does the timer-chip chain also end precharge?** Reviewer 1 says yes, reviewer 2 no; STOPBOARD does not say. Draw it so that it does.
- **Does the shunt pulse harm the driver?** Ask TI or measure.
- **Clamp and resistor values (9):** choose the clamp first.
- **Does the brake stay open at 6.4 V?** Card D, with a hot coil.
