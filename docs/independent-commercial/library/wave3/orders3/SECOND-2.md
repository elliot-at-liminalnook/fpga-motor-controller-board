# Second look 2 of 3: physics and engineering

*2026-12-23. Review of [REPORT](REPORT.md). Code reading and hand sums only: nothing was built, run or measured. Joint numbers are our estimates. Code paths start at `independent/commercial/`. I did not read the other second looks.*

## The answer

**All six design changes keep their direction. Five need a correction, and the slow speed limit (6) needs the largest one.**

- **The 5 ms speed reading is worse than the report says.** With the angle chip's own noise and clock error, a healthy move at the full slow speed could stop falsely about once a second or more.
- **The cure costs more than 3 mm.** In a full-torque runaway a 20 ms window adds up to about 26 mm. A 10 ms window adds about 10 mm.
- **"Refuse everything but reading" would also refuse the typed stop, `d stop`.** It would also leave the start from "stopped" open.
- **"Every stop goes to the stop board" is stronger than the report says.** A stop sent to the drive drops a loaded hand by up to about 17 mm. A stop sent to the board drops it almost nothing.

## Verdicts

| Finding | Change | Verdict | My evidence |
|---|---|---|---|
| 1, 11 | One sender of motion orders; sole use of the adapter; listen 1 s | **Uphold** | Filter mask `0x1fff00ff` leaves out bits 8 to 15. At 10 orders a second, 1 s shows about 10 |
| 2 | While running, refuse all text commands but reading | **Uphold with correction** | Must let `d stop` through, and must also hold while stopped. Sum 1 |
| 3 | Refuse orders without a valid number | **Uphold with correction** | Needed. But 40 to 80 mm holds only for evenly spaced senders. Sum 2 |
| 4 | Stops go to the board; until it exists, the supply switch | **Uphold** | 17 mm of drop against almost none. Sum 3 |
| 4 | Always obey a stop; only a valid number or the board's start restarts the count | **Uphold with correction** | A restarted program is locked out until the drive is reset. Say so. Sum 4 |
| 5 | Losing the HANG contact while hanging must lock | **Uphold**, if the key is built | The bridge bypasses the button at once. 20 ms of contact filtering costs 5 mm |
| 6 | Measure slow speed over a longer time | **Uphold with correction** | 10 ms with time stamps, not 20 ms. Sums 5 and 6 |
| 6 | Separate the limit from the bad-reading filter | **Uphold as tidy code, not as a need** | Chip noise cannot trip the filter. Sum 7 |
| 7 | Do not rely on `servo.max_velocity` for 0.25 m/s | **Uphold** | 3.5 ÷ 15 × 6.283 × 0.4 = 0.586 m/s. It passes any current against the motion, so a falling load is not limited |
| 8 | Tie the start request to this press | **Uphold with correction** | Low effect: the start opens no brake. Tie the open-brake order too. Sum 8 |
| 9 | No held button for stepping yet | **Uphold** as "unknown" | No sum can settle it |
| 10 | The machine must also refuse | **Uphold**, no new part | Not a physics question. Papers not reopened |

## Sums

**The joint** (`joint/outside/data.py`)
- Load 17.28 N·m, hand at 0.4 m.
- Inertia: 0.18 + 5.69e-4 × 15² = 0.308 kg·m² at the output.
- Free fall: 17.28 ÷ 0.308 = 56.1 rad/s².
- Largest drive torque: 60 A × 0.083 N·m/A × 15 = 74.7 N·m. Downwards with the load: 92.0 ÷ 0.308 = 299 rad/s². Upwards: 186 rad/s².
- Brake: 3.6 N·m × 15 = 54 N·m, grip after 32 ms. Slowing: (54 − 17.28) ÷ 0.308 = 119 rad/s².
- Friction is left out, so distances are on the high side.

**1. Text channel (finding 2)**
- While our program sends every 2 ms, one `d pos` acts for at most 2 ms: ½ × 299 × 0.002² = 0.6 mrad, or 0.24 mm. That alone is harmless.
- The real dangers are two. `conf set` lasts. And `d pos` can take a *stopped* drive into motion, which "while running" does not cover.
- `d stop` is a text command of its own (`vendor/moteus/fw/board_debug.cc:441`). Change 2 of the report says a stop is always obeyed, so the two changes contradict each other as worded.
- **Better wording:** the text channel may read and stop, in every state. Anything else needs a deliberate bench setting.

**2. Two senders (finding 3)**
- With evenly spaced orders the joint settles midway. The board sees half the gap, so 0.20 rad passes. The hand is then 0.10 rad, or **40 mm**, from where our program wants it, not 80.
- With uneven spacing there is no such bound. The board looks once a millisecond and keeps only the last order heard (`stopboard.c`, `hear`, `watch`). If the stranger's order always comes just after ours, the board compares the joint with the stranger's target and sees nothing.
- So the number check in the board matters more than the report says.
- 10 of 65,536 at 10 orders a second: 655 s, or 10.9 min. **Correct.** It applies only to a sender that sends numbers.
- A second copy of our own program at the same rate is different. The gap between the two counters stays constant. It fits never, or always. If always, it takes the drive and *our* orders are refused. A random start makes that about 1 start in 6,500.

**3. Where a stop should go (finding 4)**
- Our joint runs at 20 kHz, not the default 30. The current check takes 256 ÷ 20,000 = 12.8 ms, plus up to 2 ms of waiting: 14.8 ms.
- Sag: ½ × 56.1 × 0.0148² = 6.1 mrad = 2.5 mm. **The report's 10 to 15 ms and 1 to 2.5 mm are right.** *(Settled later in [SECOND](SECOND.md): 13 to 16 ms, 2 to 3 mm.)* Catching the arm again adds about 0.7 mm.
- Stop sent to the *drive*, with our board: the drive lets go at once, the brake grips 32 ms later. Fall ½ × 56.1 × 0.032² = 28.7 mrad, then slide 1.80² ÷ (2 × 119) = 13.6 mrad. Together 42 mrad, or **17 mm**.
- Stop sent to the *board*: the drive holds the load for 45 ms while the brake closes (`decide.h`, `S_BRAKED`, `T_HOLD`). Almost no drop.

**4. Restart of the count (finding 4)**
- Numbers go up 500 times a second and 10 are allowed. If the link is silent for over 20 ms while the sender keeps counting, its next number is too new.
- A restarted program does not know the last number either. So on a joint without the board it stays locked out until the supply is cycled.
- With the board this is no loss: the brake has closed anyway, and the start procedure resets the drive.
- Write this into the bench instructions, or people will switch the check off.

**5. False stops of a slow limit (finding 6)**
- One step: 6.283 ÷ 4,096 = 1.534 mrad. Over 5 ms: 0.307 rad/s. Three steps: 0.920. **Correct.**
- Left out: the rule needs two such readings in a row (`stopboard.c`, `n_over`). For a perfectly steady move that first happens at 0.5 step per ms, 0.77 rad/s. So the real limit is 0.77, not 0.9.
- *Noise:* the chip's default filter gives 12.5 bits as a ±3σ band (MA600 Rev 1.0, table 12). That is 0.0104° rms, 0.12 step. At 0.625 rad/s I get about 0.7 false stops a second, if the noise is bell-shaped. At 0.5 rad/s almost none.
- *Clock:* the chip sends 0.975 to 1.025 pulses per ms (same sheet, page 7). A fast chip fits two pulses into one board millisecond up to 25 times a second. The 5 ms window then holds six periods: 2.4 steps instead of 2.0. False stops rise to several a second.
- The program already keeps time stamps for another speed value (`sb_step`, `t_vel`). Use them here.
- These rates are rough estimates. The direction is firm.

**6. What the longer window costs (finding 6)**

Speed 0.625 rad/s, then full torque downwards. Limit 0.9 rad/s, then drive off, 32 ms, brake.

| Window | Noticed after | Speed then | Extra hand travel against 5 ms |
|---|---:|---:|---:|
| 5 ms | 3.0 ms | 1.53 rad/s | – |
| 10 ms | 4.3 ms | 1.91 rad/s | 10 mm |
| 20 ms | 6.1 ms | 2.44 rad/s | 26 mm |

- Upwards the 20 ms window costs about 12 mm.
- The report's 3 mm fits only a steady speed just over the limit: 0.36 m/s × 7.5 ms = 2.7 mm.
- At 10 ms one step is 0.153 rad/s. A trip needs six steps; the healthy move gives 4.1, or 4.4 with a fast chip clock. That is enough room for the chip's noise. Mounting and gear noise are unknown.
- Today's memory holds 16 readings (`SB_RING`), so 10 ms fits and 20 ms does not.
- **A cheaper addition:** the board already hears the ordered angle and speed. Checking the *order* against the slow limit has no sensor noise and acts before the arm moves. The existing rule for a joint that does not follow covers the rest.

**7. The bad-reading filter (finding 6)**
- 3 × 0.9 × 1 ms = 2.7 mrad and half of it, 1.35 mrad. **Correct sums.**
- But both must be exceeded, and only five bad readings in a row stop the joint. One step of 1.53 mrad stays under 2.7.
- After one bad reading the next is compared with the new raw angle, so the filter recovers by itself.
- At 2.3 rad/s (6.9 and 3.45 mrad) it takes a jump of several steps. **The entry against `library/specs/joint-mechanics.md:87` is a note, not a contradiction.**

**8. Old start order (finding 8)**
- 40 steps × 0.5 ms = 20 ms after letting go. **Correct.**
- That start only charges the supply and wakes the drives. The brakes stay closed until a separate open-brake order, and the watcher must first run for 150 ms.
- So an old start order alone moves nothing. An old *open-brake* order is nearer to motion. The same press number should guard both.

## Contradictions table, rechecked

- `topics/STOPBOARD.md:244` against `topics/BOARDFIRMWARE.md:57`: **real.**
- `library/guide/safety-B.md:84`: **real** (0.59 m/s).
- `library/guide/safety-B.md:76`: **real.** Peak foot speed 1.875 × 0.2 m ÷ 0.575 s = 0.65 m/s.
- `library/specs/joint-mechanics.md:87`: true sum, no practical effect (sum 7).

## Card B, changed

- Add a 10 ms window, time stamps, a chip clock 2.5 % fast, and 0.12 and 0.17 steps of rms noise.
- **By hand:** 5 ms gives false stops within seconds at 0.625 rad/s. 10 ms gives none.
- **Changes our minds:** no false stop at 5 ms in 60 s, or any at 10 ms.
- Load: light. Priority: 1.

## Not checked

- Contest, drone, vacuum and hospital sources (8 to 11): not reopened.
- Whether the maker's USB adapter shows one program what another program sends through the same adapter. If not, listening finds only other adapters, and the lock must cover the rest.
- VESC and ODrive: I reopened the cited lines. Both look only at the target number, as the report says. Newer versions not checked.
- Real angle noise on a built joint: nobody has measured it.
