# Second review 1 of 3, area "open": are the sources right?

**The sources are mostly quoted correctly, and buying moteus stands.** Two of the six design changes need correcting before anyone uses them:

- **Knee and hip-roll brakes (change 3).** The cited gain exists only with a walking program trained for broken joints. With the paper's baseline program, a locked hip roll also failed every time.
- **2.1 m (change 4).** The arithmetic is right, but it is a walking distance, not a safe distance. No main project page uses the 1.76 m that it replaces.

Reviewed 2026-12-23. I opened the sources myself and did not read the other second reviews. "Direct" means I read the text or code. "Tool" means a page reader summarised it. Nothing was run or measured.

## Verdicts on the design changes

| Change | Finding | Verdict | My evidence |
|---|---|---|---|
| 1. No timer break as the stop in a moteus fork | 2 | **Uphold** | DRV8323 Table 8-3, direct: all-off line high, signal low gives low transistor on. The DRV8353 table is the same, so the n1 gap closes |
| 2. "1.1 or newer" becomes 1.2.1 or newer, with the hash | 3 | **Uphold** | Maker's change log and release list, tool. Release 1.2.1 is commit `715c18c227`. Our pin `dfd74db` is a different commit |
| 3. Knee and hip-roll brakes first | 5 | **Uphold with correction** | Table II, tool. The numbers are right, but the baseline column is left out |
| 4. Plan 2.1 m, not 1.76 m | 6 | **Uphold with correction** | Paper, direct. The 1.3 s is there. The distance leaves out two terms |
| 5. Archive moteus now | 9 | **Uphold** | Tinymovr and MESC notices, tool. Both say that work moved to private repositories |
| 6a. Fix the ODrive and VESC licence records | 10 | **Uphold** | File headers, SLA0044 clauses 4 and 5, `build.sh:41`, direct. Liberty V2, tool |
| 6b. Ask SnapEDA before a public fork | 11 | **Uphold with correction** | Terms, tool. The clauses are there. The count of 8 is a guess about how files are counted |

## Verdicts on the other findings that could steer work

| Finding | What it would change | Verdict | My evidence |
|---|---|---|---|
| 1. No open robot holds its load without a program | Keeps the stop as our own design | **Uphold with correction** | PAROL6, Reachy 2 and AR4 match, tool. OpenArm's page only says what happens **if** a stop cuts power |
| 4. No watchdog, no over-current code | Keeps both on our firmware list | **Uphold** | Direct: 21 codes, 32 to 52. No watchdog name found in `fw/`. VESC's comment gives 12 ms and 33.17 ms |
| 7. SOLO has a torque-off input | Corrects the MARKET.md row. Buys nothing | **Uphold** | Both manuals, direct. The times are minimums |
| 8. Holding a pose loads joints more than damping | Brake, damp or limp in a fall (card C) | **Uphold with correction** | Table IV, tool. "Damping" there is powered |
| 12. Failures are wires, screws, heat and falls | Adds harness and heat tests | **Uphold with correction** | K-Bot, tool; G1 paper, direct. 130 °C is the drive's transistors, not the winding |
| ROMOMO 44 N·m for 60 minutes | OPEN-HARDWARE.md:109 | **Uphold with correction** | Test report, direct. A turning limit test with temperature protection off |

## Details

### Change 1, finding 2: upheld, and now for the n1 too

- moteus sets the 3x mode at `fw/drv8323.h:233`.
- `DoBrake` sets all three outputs to zero with the driver **on**. `DoHiz` sets the same zeros with the driver **off**. Only the driver line separates a brake from a free motor.
- The report did not reopen the n1's DRV8353. I did: its Table 2 (SLVSDY6A) has the same three rows. **The finding holds for both chips.**

### Change 2, finding 3: upheld

- 1.1.0 and 1.1.1 are each marked "Erroneous release with no changelog".
- 1.1.2 restores the n1's gate drive. 1.2.1 (2026-12-04) fixes replies that start in the last 22 bytes of a 64-byte frame.
- The low-current fix is still under "Unreleased".
- **Useful detail:** the change log inside our pinned copy has no 1.2.1 heading. A version number alone will not tell the two apart, so the hash rule matters.

### Change 3, finding 5: right numbers, missing condition

Success means lasting at least 20 s, in simulation ([TOLEBI](https://arxiv.org/html/2602.05596v1), Table II):

| Joint | Locked, baseline | Locked, trained for faults | Limp, baseline | Limp, trained for faults |
|---|---:|---:|---:|---:|
| Knee | 15% | 81% | 0% | 0% |
| Hip roll | **0%** | 80% | 0% | 0% |
| Hip pitch | 0% | 71% | 0% | 58% |
| Ankle pitch | 0% | 64% | 0% | 62% |
| Hip yaw | 24% | 92% | 62% | 98% |

- **A brake alone bought little.** The gain needs a brake, a program trained for faults and an estimator that notices the bad joint.
- Hip pitch also did better locked than limp, 71% against 58%. The report leaves this row out.
- The paper gives no reason for the 0% rows.
- **It ranks walking only.** RECOMMENDATION.md:71 asks for a brake on every loaded joint because of falling loads. This table does not weaken that.
- **Wording I would accept:** For walking, fit knee and hip-roll brakes first, and only count on them with a walking program trained for a locked joint.

### Change 4, finding 6: right time, wrong name for the distance

- The paper reports a stable standstill in 0.5 to 1.3 s in every trial: four ways of losing the link, three trials each, on a Unitree G1 EDU.
- By hand: 11 + 10 + 40 + 192 + 20 + 1,000 = 1,273 ms. With the 39 ms radio delay in place of the 192 ms time-out it is 1,120 ms, which matches the paper's 1.1 s. The report's explanation fits.
- 1.6 m/s × 1.3 s = 2.08 m. **That is only how far the person walks.**
- The paper's formula, S = K × T + C, adds a sensor allowance C. It treats the robot's own advance separately. Both make the distance longer.
- The paper says its stopping-distance results are future work. Our robot's stop time is unknown.
- I searched the project pages for "1.76". As a distance it appears only in this library. ROBOTSTOP.md:226 says a body height plus an arm's length.
- **Wording I would accept:** At least 2.1 m plus sensor and robot travel, if our robot also stops within 1.3 s. Not a safe distance.

### Change 6a, finding 10: upheld

- Nine ODrive files name SLA0044. VESC has 40 matches, which are 20 files stored twice.
- SLA0044 revision 7, clause 4, limits use to ST's processors. Clause 5 bars open-source terms and names GPL, Apache, BSD and MIT.
- `build.sh:41` compiles eight of the VESC files for a PC.
- I read Liberty V2 from a third-party copy, not from ST. The legal effect is not something I can judge.

### Change 6b, finding 11: ask, but do not quote "8" as a fact

- Section 4.2 frees the finished board, and says that public files containing the parts stay under 5.1(g). Section 5.1(g) sets 10 files per location.
- I found four SnapEDA parts linked in each of c1, r5 and x1. Eight assumes one symbol and one footprint each.
- **The same four parts appear on all three boards.** Whether repeats count again is not stated. That belongs in the question to SnapEDA.

### Finding 1: one word too strong

- OpenArm's guide warns that a held load falls if an emergency stop cuts power. It does not say that OpenArm ships with such a stop. topics/ROBOTS.md:71 calls the button an add-on.
- AR4's code stops new steps. It does not show whether the motors stay powered.
- "We found none" is fair. It is not proof that none exists.

### Finding 7: upheld as the maker's word

- PICO: open or grounded means off. It needs at least 200 µs low, and ignores pulses under 100 µs.
- MEGA: the text on p. 44 ties 13 ms to stopping power, while its table calls 13 ms the deactivation time and 7 ms the activation time. The report describes this correctly.
- Neither manual gives a **longest** time, so neither can be checked against our 6.9 ms arm limit.

### Finding 8: "damping" is not "limp" and not a brake

- The 402 ± 384 and 304 ± 241 N·m figures are there, for a simulated Unitree G1.
- Damping mode there is a powered drive with a damping gain of 10. It says nothing about a drive that has been reset. **Card C must test limp separately**, as it proposes.

### ROMOMO row: add the conditions

- The report states 44 N·m at 80 rpm for 60 minutes, at 24 °C ambient.
- The motor ended at 107 °C and the transistors at 108 °C. The maker calls it a limit test without temperature protection.
- It does not show a standing hold, where one winding can carry more of the heat.

## What I could not check

- The gate-drive blog post and pull request 112. I relied on the change log and the code for those points.
- The ST notice inside the mbed folder. I confirmed it only in moteus's own `fw/stm32g4xx_fdcan_typedefs.h`.
- Whether the 18 robots have brakes in their parts lists. I opened four stop pages or programs, not the parts lists.
