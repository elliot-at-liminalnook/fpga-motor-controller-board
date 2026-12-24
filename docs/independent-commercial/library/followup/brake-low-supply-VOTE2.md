# Second independent vote: when the brake's 24 V sags

2026-12-23. Votes on [brake-low-supply](brake-low-supply.md). The [other review](brake-low-supply-REVIEW.md) was not opened. The voted page quotes parts of it, so those parts were seen. Reading and hand sums only. Nothing was run or measured.

**Result**

- **Uphold:** let the pulse share follow the rail, push for 200 ms, and check the push at its end. Each needs a correction below.
- **Do not build yet:** "close at 0.54 A", and "let the drive hold the load after a drop-out".
- **Missing on the page:** opening the fourth brake while three are held asks the 24 V converter for about 3.4 A. The chip is listed for 3.0 A nominal, 3.5 A at most.
- **The "46 to 73 % grip left" figures are not evidence.** They come from an assumed coil model. The maker's own text allows for zero.

## Votes on changes

| # | Finding, change | Verdict | Own evidence |
|---|---|---|---|
| 1 | Pulse share follows the rail: 8.96 / (rail + 0.63) | **Uphold with correction** | Redone below, sum A: 36.4 % at 24 V, 61 % at 14 V. The fixed 1667 of 5000 is in `board_g474.c`, function `act`, and gives 7.3 V. **Correction:** one wrong 24 V reading would now disturb all four brakes. Cap the share at 61 %, and do not follow a reading that is out of range |
| 2 | Opening push 200 ms, not 140 ms | **Uphold with correction** | mayr p. 18: 70 ms, ±20 %, twice as long when worn. 70 × 1.2 × 2 = 168 ms. His window is 140 to 210 ms, so 200 ms fits. **But 140 ms is his own guideline value** and already contains the factor of two for wear. Only the ±20 % is uncovered. The wait between two pushes must grow too, sum B |
| 3 | Push arrived: above 1.1 A and rail at least 22.6 V at its end | **Uphold with correction** | A coil at 8 V carries 0.84 A at 20 °C and 0.91 A at 0 °C. A hot coil at 22.6 V reaches 1.49 to 1.62 A. So 1.1 A separates them. **Correction:** today's program ignores the current for 0.6 s (`.settle = 1200` steps), so this is a new check, not a new number. An empty battery may cause false refusals, sum D |
| 4 | Below 0.54 A for 5 ms: close the brake | **Not upheld as an order to close.** Uphold as a report | The margin to a healthy coil at 120 °C is too small, sum C. A false alarm would lock a moving joint. Keep 0.40 A for closing until card A is measured |
| 5 | Rail below 21.6 V: open no brake, ask for a planned stop | **Uphold** | 24 V less 10 %. The program has no low limit while running: `stopboard.c` tests only above 28 V, `walk.py` line 110 the same. With change 1 the coil still gets 8 V there, so there is time for a planned stop |
| 6 | Rail below 14 V: close all brakes together | **Uphold with correction** | One board serves up to four joints, so "all" is one limb, not the robot. [ROBOTSTOP](../../topics/ROBOTSTOP.md) forbids braking everything while stepping: 45 of 76 simulated robots fell. The 14 V is a free choice: with change 1 the coil can get 8 V down to about 8.3 V of rail |
| 7 | First movement: half of (torque up − torque down) above 0.7 N·m | **Uphold with correction** | The load does cancel. But 0.7 lies between two of our own estimates: 7.2 / 15 = 0.48 N·m friction, and 1.8 N·m drag from the unproven model. Measure the healthy joint first and set the limit from that. In the joint with the most friction 0.2 N·m of drag passes, in a smoother one more |
| 8 | After a drop-out: "let the drive hold the load" | **Not upheld** | Our program does the opposite. After any closing it waits 45 ms (`T_HOLD`), then opens the stop wire and lets the drive go (`decide.h`, stage `S_LIMP`). The closed brake holds the load. Changing that needs its own study |
| 9 | After a drop-out: no automatic second push | **Uphold** | mayr p. 19 prohibits use without overexcitation. The program already needs a new start |
| 10 | Remove the 70 % drop-out case from the model | **Uphold with correction** | 7.2 V / 13.3 Ω = 0.54 A, or 64 % of 0.84 A. This assumes that ±10 % and 120 °C hold together. mayr states them on different pages, never as one promise. Use 64 % as the normal upper case, but keep 70 % as a stress case until a brake is measured |
| 11 | Do not hold at 0.70 A yet | **Uphold** | 0.70 × 9.55 Ω = 6.7 V in a cold coil, below 8 V less 10 % = 7.2 V |
| 12 | Use the LM5013's power good pin as an alarm only | **Uphold** | TI p. 7: low at 1.05 to 1.12 V, high again at 1.1 to 1.2 V. Times 20 (24 / 1.2): 21.0 to 22.4 V and 22.0 to 24.0 V. The 24 V input already does the same job, so the pin is optional |
| 13 | Test cards A and B first | **Uphold** | A word search found no drop-out current in our local copies of mayr's size 80 manual, robot brake brochure and monitor manuals. Changes 4, 7 and 10 depend on it |
| 14 | A bought brake monitor (mayr 7066765) for the first joint | **Could not check** | B.0286002: 5 A up to 45 °C and an 8 V version are confirmed. But it is made for "permitted ROBA-stop" brakes. Ours is a ROBA-servostop. Ask mayr before buying |

## Votes on the findings behind them

| Finding | Verdict | Own evidence |
|---|---|---|
| A slow sag makes the brake snap shut | **Could not check** | Plausible, because pull falls as the gap grows. "Not noise-reduced" (mayr p. 14) is about sound, and is no proof of a snap |
| 8 V alone leaves 46 to 73 % of the grip | **Not upheld as a number** | The arithmetic is right, the input is not known. mayr p. 20 describes opening at nominal voltage, only slower. His p. 21 drawing sets nominal equal to 8 V. So a new brake may open fully |
| Our board overlooks a slow sag | **Uphold** | `stopboard.c`: coil fault only below 0.4 A or above 1.45 A, rail fault only above 28 V. The joint model feeds a constant 24 V (`boards.py`, `rail_24_V=24.`) |
| A missing push looks healthy | **Uphold** | 7.3 / 9.55 = 0.76 A, inside 0.4 to 1.45 A |
| The drive cannot see the 24 V rail | **Uphold** | moteus `bldc_servo_control.h`: undervoltage only below 4.0 V of its own supply. `fault_position_error` is NaN, so off, as delivered |
| Position limit is reached at 2.7 N·m of drag | **Uphold with correction** | 0.10 × 400 / 15 = 2.7 N·m without gear friction. Friction adds to the same error. With 7.2 N·m at the joint, (40 − 7.2) / 15 = 2.2 N·m is enough |
| The force sensor sees drag above 1.5 N·m when lifting | **Uphold** | 15 d > 1.5 + 9 + 0.3 × (17.3 + 15 d) gives d > 1.49 N·m. It is advice only today |
| Another maker cuts off at 21 V | **Uphold** | Miki Pulley page, read through a web tool: 24 V for 0.2 s, then 7 V ± 10 %, output off at 21 V or less |
| TI holds by current, cuts off at 17 V, up to 2 A | **Uphold** | TIDUE38 pp. 1, 3 and its undervoltage section. Too small for our 2.5 A |
| Opening needed 24 % more voltage than predicted in a published test | **Uphold** | 11.8 / 9.5 = 1.24. Baek and others 2026, read through a web tool. No drop-out current given |

## Sums

**A. Pulse share.** While Q5 is on, the coil sees rail − 0.25 V. While it is off, −0.88 V. Q6 takes 0.08 V.
- Share × (rail − 0.25) − (1 − share) × 0.88 − 0.08 = 8, so share = 8.96 / (rail + 0.63).
- With 33.3 % at 24 V: 7.92 − 0.59 − 0.08 = 7.3 V.
- Q5's delays can move this by ±0.35 V: 90 − 20 = 70 µs of 5 ms is 1.4 % of 24.6 V. So 7.65 to 8.35 V, inside mayr's ±10 %.
- With the share stuck at 61 % on a full 24 V rail: 0.61 × 24.63 − 0.96 = 14.1 V, or 1.47 A cold. The 1.45 A alarm only just sees it. A hot coil gives 1.06 A, which it does not see.

**B. Waiting time between two pushes.** mayr p. 21: average coil power must not exceed nominal power. We read that as 6.7 W for size 80.
- 60.6 W for 0.2 s needs (60.6 − 6.7) × 0.2 / 6.7 = **1.6 s without voltage** in each cycle. At 140 ms it was 1.1 s.
- mayr asks for this check above one cycle a minute (p. 20).

**C. The 0.54 A alarm.** Coil at 120 °C: 13.3 Ω.
- Healthy: 8 / 13.3 = 0.60 A. At 7.65 V: 0.575 A.
- Pulse ripple, shortest time constant of 45 ms: coil 0.43 H, (23.75 − 8) V × 0.364 × 5 ms / 0.43 H = 0.067 A, so 0.033 A below the average.
- Lowest healthy reading: 0.575 − 0.033 = **0.54 A**. The margin is gone before any measuring error.
- Averaging over one 5 ms pulse period removes the ripple. Then about 6 % is left, still before measuring error.

**D. The 24 V converter, not on the page.**
- One coil opening, cold: up to 2.5 A. Each held brake draws 0.84 × 0.364 = 0.31 A on average.
- Fourth brake: 2.5 + 3 × 0.31 = **3.4 A**. TI lists 3.0 A nominal and 3.5 A maximum (LM5013, section 7.3). [STOPBOARD](../../topics/STOPBOARD.md) counts on 3 A, and counts one coil only.
- Peaks are worse. If all pulses start together, 2.5 + 3 × 0.84 = 5.0 A flows for 1.8 ms. The peak limit is 3.7 to 5 A. TIM15 drives two of the four brakes from one counter, so those two do start together.
- So the push itself can cause the sag. **Shift the pulses** of the four brakes against each other, and choose the converter and its capacitor for 3.4 A.
- Empty battery, 24.8 V, 3.4 A through 0.25 Ω: 24.8 − 0.85 − 0.4 = 23.5 V. With twice the resistance when warm: 22.7 V. The limit of 22.6 V then has no room for measuring error.

## What would change this vote

- A measured drop-out current below 0.4 A in every state: today's alarm is enough, and 0.54 A can be dropped.
- A measured one near 0.54 A: closing early is worth more than the false alarms.
- A brake that opens fully at 8 V, worn and hot: check 3 becomes a comfort, not a need.

## Not checked

The Panasonic catalogue, the Kawasaki, KONE and mayr patents, the ROBA-SBCplus leaflet and the heating times of sum 10. None of them decides a change above. For the Lenze test only a web tool extract was read: its brakes are permanent magnet types, as the page says.
