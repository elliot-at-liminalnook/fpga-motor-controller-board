# Vote 2 on the two-step stop button

*2026-12-23. Independent reviewer 2 of 3, on [stop-button](stop-button.md). Reading and hand sums only. Nothing was simulated, built or measured. "ROBOTSTOP" and "STEPPING" numbers are our own simulation. The other review was not read.*

**Verdict: the two-step idea stands as a design to test, not as a proven one.** Four numbers or parts need a change before anybody copies them:

1. **Release box:** push the brake for 200 ms, not 140 ms.
2. **Confirmation limit:** 125 ms has no evidence behind it and touches its own allowed delay.
3. **Battery sum:** it starts below the level where the robot has already pressed its own button.
4. **Relay for a first build:** it has no use on a robot that hangs, and no early lock on one that steps.

## Votes

| # | Finding | Change | Verdict | My own evidence |
|---|---|---|---|---|
| 1 | 4, 12 | Foot down first, lock later, instead of locking at once | **Uphold with correction** | ROBOTSTOP: brakes at once felled 45 of 76. Foot down, then stand felled 2 of 76, with one bad joint. That gap is too large for chance. But no healthy robot was tested, so card A comes before any wiring. |
| 2 | 1, 12 | A fixed timer always locks, whatever the program says | **Uphold with correction** | Spot's own file has the same later cut, "typically 3-4 seconds" if not set. It is a four-legged robot that sits. This change overrides ROBOTSTOP rule 6 (lock only when somebody holds the robot). The price is real: a 10 N·s bump felled 24 of 24 locked robots. The reason is judgment: the person has stopped trusting the program. |
| 3 | Sum 1 | Main timer 3.2 s (2.9 to 3.5) | **Uphold with correction** | Sum redone from the step plan, see A. It is a starting value for card B. Make it one changeable resistor. A shorter last weight shift helps more than a longer timer. |
| 4 | Sum 3 | No sign of life for 50 ms: lock | **Uphold** as a first value | With a dead program the choices are brakes (45 of 76 fell) or drives holding still (56 of 76). Brakes are the lesser evil. Lean grows e^(0.05/0.36) = 1.15 times. Card C decides. |
| 5 | Times | No confirmation for 125 ms: lock | **Not upheld** as a number | See B. The check itself is right. |
| 6 | Times | One central LOCK wire. Backstops at 4.2 s pull it low for all | **Uphold with correction** | ±10% on 3.2 s is 0.64 s apart, so separate timers are wrong. Earliest backstop 3.8 s is after the latest main timer, 3.5 s. Correction: card G has not shown that branches 0.8 s apart do harm. Reserve the output, but let card G decide. |
| 7 | 8 | Counter chip MC14541B for the long time | **Uphold with correction** | Both sheets opened. Stage 13, single mode: output changes after 2^12 = 4,096 counts. 1 / (2.3 × 34.0 kΩ × 10 nF) = 1,279 Hz, so 3.20 s. ±2% and ±3% are on onsemi p. 1. The 7% spread gives 2.98 to 3.43 s. Missing: at 12 V its output is a 12 V signal, so it needs a level change before 3.3 or 5 V logic. |
| 8 | 8 | A latch in front of the timer | **Uphold** | Both sheets call the one-shot circuit retriggerable. A second press could restart the time without a latch. |
| 9 | 7 | Pilz PNOZ s5 for a first build | **Uphold with correction** | Ratings confirmed: 3 s step, ±1% ±20 ms, at most tv + 15% + 20 ms = 3.47 s, may open early after an error. See C for where it may be used. |
| 10 | 6, 13 | Button that stays in, with self-monitoring contact blocks | **Uphold** | EU 2023/1230, Annex III, 1.2.4.3 asks that the stop stays engaged until released on purpose. Rockwell's sheet says a separated block opens the circuit. Direct opening is still unverified for that part: check it on the sheet of the part bought. |
| 11 | States | Key on the stand selects "lock at once" | **Uphold** | A hung robot cannot fall, so step one only adds moving legs. Judgment, no test. |
| 12 | 9, 10 | Hand-held release box, 24 V then 8 V | **Uphold with correction** | mayr B.8981.EN p. 15: 24 V, 60.6 W, 8 V, 6.7 W. 60.6 / 24 = 2.5 A. **140 ms is the lower limit, not a target:** see D. |
| 13 | 11, sum 6 | Robot presses its own button under 27.0 V for 0.5 s | **Uphold with correction** | The level is reasonable. The sum behind it is not, see E. |
| 14 | Wires | Stop boards report the request they see. Computer can pull ASK | **Uphold** | Latest central lock 0.1 + 3.5 = 3.6 s, before the earliest backstop at 3.8 s. Margin 0.2 s. Costs one wire and one message. |
| 15 | 2 | The balance cycle itself answers the changing question | **Uphold** | Design logic. A separate timer task would outlive a dead balance program. Spot's file has challenge and response fields. I did not open its page on the turned-over bits. |
| 16 | Sum 4 | Floor and sole at least 20 kN/m per corner | **Uphold with correction** | STEPPING: 23 of 24 at 20, 16 of 24 at 14, 2 of 24 at 10. Those are whole walks, not stops. So it is a limit for stepping at all. Prefer 30 (24 of 24). |
| 17 | Special cases | Arms go soft before the lock | **Could not check** | No test and no source. Card E first. Do not program it yet. |
| 18 | 3 | Timer, brakes and cut must work without the program | **Uphold** | The paper's text says cutting power to a walking biped makes it fall, and that its balancing stop is uncertified. I did not check the 12 of 12 or the times. |

## Sums

**A. Main timer.** The plan code gives 0.911 s on two feet, 0.959 s on one, and 1.2 s for the last shift.

- Normal step: 0.911 + 0.959 = 1.870 s, half is 0.935 s. Last step: 0.456 + 0.959 + 1.2 = 2.615 s, half is 1.307 s. Both agree with the page.
- 0.1 + 0.3 + 1.307 + 1.08 = 2.79 s. Agrees.
- **A check the page does not make: what if the robot cannot turn a step round?** It then finishes the step from the moment the foot lifts.
  - Normal step: 0.1 + 0.959 + 0.456 + 1.08 = 2.60 s. That fits even the shortest timer, 2.9 s.
  - Last step: 0.1 + 0.959 + 1.2 + 1.08 = 3.34 s. That does not fit 3.2 s.
- So the timer is sound for normal steps with or without turning round. Only the slow last shift breaks it. With a last shift of 0.456 s it fits too.
- ROBOTSTOP found finishing the step about as good as the shortest way (1 of 24 fell against 2). So "finish the step" is a fair fallback.
- The 1.08 s to settle is still a guess in every line.

**B. Confirmation limit.** The page allows the program up to 100 ms and lets the lock come from 100 ms. That leaves no gap.

- A false lock fells about 59% of stepping robots. A late confirmation costs only time.
- ROBOTSTOP's news table: 19 of 35 fell at 100 ms and 22 of 35 at 300 ms with a limb cut. With one joint cut it was 3 and 4. The page there says the difference may be chance.
- So the data do not support a limit as tight as 125 ms. **Proposal:** 200 ms nominal, never under 150 ms. Program target stays under 100 ms. This lengthens nothing else, because the main timer already runs.

**C. Where the relay fits.** It has no input for a sign of life.

- On a robot that steps, a dead program would then go unanswered for 3 s.
- On a hung robot the lock should come at once, so no delay is needed.
- So buy it only to try the wiring with lamps (card F). A supply dip over 20 ms also releases it.

**D. Release box push.** mayr p. 18: separation time t2 = 70 ms, and 2 × t2 ≤ push ≤ 3 × t2. That is **140 to 210 ms**.

- Page 19 lists a push that is too short or too long as prohibited.
- A box set to 140 ms ± 5% can give 133 ms, which is outside.
- 200 ms ± 5% gives 190 to 210 ms, which fits. [brake-low-supply](brake-low-supply.md) also asks for 200 ms.
- Energy: 60.6 W × 0.2 s = 12 J, not 8.5 J.

**E. Battery at the self-press.** One string of nine P42A cells, 0.144 Ω. Load 118 + 161 = 279 W on average, 451 W at the peak.

- At 27.0 V under the average load: 279 / 27.0 = 10.3 A. The resting voltage is 27.0 + 10.3 × 0.144 = 28.5 V.
- At the peak: (28.5 + √(28.5² − 4 × 0.144 × 451)) / 2 = **26.0 V**. That is above 24.8 V.
- The page starts from 26.1 V at rest and gets 23.3 V. A walking robot would have pressed its button well before that.
- If the robot was idle at 27.0 V: (27.0 + √(729 − 259.8)) / 2 = **24.3 V**. That is under 24.8 V.
- The limit at rest is 24.8 + 451 / 24.8 × 0.144 = 27.4 V.
- So 27.0 V works for one string while walking, but not after idling. Rule to add: with one string, start no step under about 27.5 V at rest.
- Left out: electronics, fans, wiring, and cell resistance that rises when nearly empty.
- 24.8 V is what the heavy joint needs on its worst day. Standing needs less.

## What I would do first

1. Card A, with "finish the step" as one more rule, and card B from the same runs.
2. Shorten the last weight shift in the plan, then sum again.
3. Bench test of latch, timer and LOCK wire with lamps, no motor.
4. Order nothing for the backstop output or the soft arms until cards G and E are done.

## Sources opened

- `studies/stepping/__init__.py` (step plan) and `walk.hpp` lines 112 to 114.
- [ROBOTSTOP](../../topics/ROBOTSTOP.md), [STEPPING](../../topics/STEPPING.md), [STOPBOARD](../../topics/STOPBOARD.md).
- [onsemi MC14541B](https://www.onsemi.com/download/data-sheet/pdf/mc14541b-d.pdf), [TI CD4541B](https://www.ti.com/lit/ds/symlink/cd4541b.pdf), TI SN74LVC1G123.
- [Pilz PNOZ s5, 21397-EN-16](https://cdn.logic-control.com/docs/pilz-safety/Manuals/PNOZ_s5_Operat_Man_21397-EN-16.pdf), pp. 11, 25, 29, 30.
- mayr B.8981.EN, pp. 15, 18, 19.
- [Rockwell 800E contact block](https://docs.rs-online.com/7a41/0900766b8010fdd8.pdf).
- [EU 2023/1230](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32023R1230), Annex III, 1.2.4.3 and 1.2.6, read through a page-reading tool.
- [Spot estop.proto](https://raw.githubusercontent.com/boston-dynamics/spot-sdk/master/protos/bosdyn/api/estop.proto), the same way.
- [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), parts of the text only.

**Not opened:** SEW, ABB, Yamaha, OSHA, UBTech. They support the pattern but do not set a number that is built.
