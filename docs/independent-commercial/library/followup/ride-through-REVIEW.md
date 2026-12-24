# Review: riding through a supply dip

*2026-12-23. Review of [ride-through.md](ride-through.md). Source reading and hand sums. Nothing was compiled, simulated, built or measured. Wire and short resistances are still guesses.*

**The core holds: the late supply reading is real, and coasting briefly beats latching a fault. But the 4 ms limit and rule 6 need changing before anyone writes the patch.**

1. **The board's 12 V rail probably falls much sooner than assumed.** When the supply drops below about 12 V, the 12 V regulator can feed its own output back into the supply. That could take about 0.1 ms, not 0.9 ms. The page misses this.
2. **4 ms does not cover the case it was sized for.** By the page's own rules, a JJN-30 on an empty battery needs about 3.8 to 4.7 ms.
3. **Rule 6 can bring back the fault that the page removes.** The estimate undoes the smoothing, so it also shows the kick.
4. **Rules 2 and 10 together can close the brake after two false alarms.** The normal sag was underestimated.

**Words.** *Body diode*: a one-way path that is built into a power transistor. *Soft start*: a regulator raising its output slowly on purpose. *Coast*: all six motor transistors off.

## Verdict per finding

| Finding | Verdict | Why |
|---|---|---|
| 1. 0.45 ms delay | **Holds** | Parts, code and scale agree. Sum redone |
| 2. Kick should not latch | **Holds for the raw reading, not for rule 6** | See C |
| 3. Slow rise reaches 53 to 55 V | **Holds** | Sum redone: 52.8 V, then up to 54.6 V |
| 4. Driver chip acts before the 4 V rule | **Holds, but incomplete** | The chip's 12 V pin may trip early too. See A |
| 5. Chip returns by itself | **Holds** | TI text and table 6 re-read. More support for rule 8 in E |
| 6. Chip off after 3.2 ms in a fault | **Holds** | 64 steps × 50 µs. The current loop is skipped at 64 |
| 7. Real fault can be told apart | **Holds** | Bits and latch setting seen. Clearing them needs one more message |
| 8. 0.5 s average, 19.2 V ceiling | **Holds** | 1.5 µs ÷ 25 µs = 0.06; (0.94 − 0.5) × 2 = 0.88 |
| 9. Our guards trip | **Holds, stated too weakly** | Fault 75 is nearly certain at 12 rad/s. See F |
| 10. Flux braking misses the kick | **Holds** | It uses the 1 ms average |
| 11. Suppressor starts at 57.6 V | **Holds** | Vishay 87606: 57.6 to 61.8 V; 81.2 V at 7.4 A |
| 12. No maker's ride-through | **Holds for this version** | One web search found none for moteus. Industrial drives do have it. See G |

**The 12 rules:** 1, 3, 4, 5, 7, 8, 9, 11 and 12 stand. Rules 2, 6 and 10 need changes.

## A. The 12 V rail may collapse in about 0.1 ms

- **Claim:** in a dip well below 12 V, the x1's 12 V rail follows the supply down.
- **Why:** the regulator (MAX17760) has an internal transistor between its input and its switching pin. Its body diode points from output to input.
- **On the board:** the x1 schematic shows the battery wired straight to the regulator's input. No diode blocks the way back. The output has 100 µH and 22 µF.
- **Time, by hand:** √(100 µH × 22 µF) = 47 µs. A quarter swing is 1.57 × 47 = **74 µs**, by label values.
- **Level, by hand, with a guessed 0.7 V diode:**

| Case | Supply | 12 V rail falls to about | Chip's 12 V pin trips at 8.0 to 8.8 V? |
|---|---:|---:|---|
| A | 15.6 V | stays at 12 V | No |
| B | 10.5 V | 9 to 11 V | Close |
| E | 6.9 V | 7.6 V | **Yes** |
| C | 3.7 V | 4.4 V | **Yes** |

- **So shorted-drive's middle limit is too kind.** It says the rail sags after about 1 ms. Below about 8 V of supply it may take 0.1 ms.
- **The way back is slow too.** In case C the regulator probably resets, because its internal supply falls under 3.65 to 3.95 V. It then soft-starts in 0.9 ms (5,600 pF fitted).
- **A worse outcome is possible.** Without a reset there is no soft start. The regulator then refills 22 µF at its current limit. After 16 limit events in a row it switches off for **51 ms**. By hand, refilling 4.4 V takes 97 µC ÷ 0.4 A = 0.24 ms, or roughly 50 events. That would end every ride-through in the brake.
- **One point in favour:** the 5 V regulator works down to 2.65 to 2.85 V. So the processor may survive at 4.4 V. Not shown.
- **Source:** [MAX17760 rev 0](https://www.farnell.com/datasheets/3049586.pdf), electrical table, block diagram, "Overcurrent Protection" and "Soft-Start" (stored copy); x1 `hw/x1/power_input.kicad_sch` (U1, L2, C5, C7), wires traced by position; TPS629203 sheet, lockout rows. The general mechanism: [TI SSZTAG7](https://ti.com/lit/pdf/ssztag7) p. 1, and [TI SLUA962](https://www.ti.com/document-viewer/lit/html/SLUA962) pp. 2-3, which measured it on another chip with a 12 V output.
- **Limit:** the MAX17760 sheet does not describe an input below its output. It does limit the switching pin to 0.3 V above the input, so this dip may also exceed a rating. SLUA962 reports transistor damage, but with 1,000 µF and a faster fall than ours.
- **Type:** maker's specification, schematic reading, estimate. **Confidence:** fairly high that the path exists (TI says almost all such regulators have it), medium for 0.1 ms, low for the 51 ms pause.
- **Affects:** sum 6, case C timeline, card 2; shorted-drive finding 1.

## B. The 4 ms limit has no margin

- **Claim:** sum 6 adds 0.3 ms to settle. Rule 7 asks for 1 ms when the fault line was low.
- **Case E is such a case.** At 6.9 V for 2.5 ms the 12 V rail sags, even by the page's own 0.9 ms.
- **By hand:** 2.5 ms dip + 0.06 ms arc + 0 to 0.9 ms for the rail + 1 ms + 0.24 ms for the settings = **3.8 to 4.7 ms**. The main program's own delay comes on top.
- **Case C, redone:** supply back at 0.8 ms, rail back at about 1.5 ms, then 1 ms and 0.24 ms. It takes hold at about **2.8 ms**. That fits, if the regulator behaves.
- **Do not shorten the 1 ms.** TI allows the chip up to 1 ms to be ready after its supply returns (section 8.4.1.2; wake time in the electrical table).
- **Choice:** either say that case E ends in the brake, or allow 6 ms. At 6 ms the late brake costs ½ × 56 × (0.038² − 0.032²) = 0.012 rad, or **4.7 mm** at the hand instead of 3 mm.
- **Type:** estimate. **Confidence:** high for the contradiction, low for the exact times. **Affects:** rule 10, sum 6.

## C. Rule 6 can latch on the kick

- **Claim:** two estimates in a row can pass 47.8 V during a 60 V kick.
- **By hand:** the kick adds 2.2 mV·s. If two 0.1 ms windows cover it evenly, each averages 37.8 + 2.2 ÷ 0.2 = **48.8 V**. The estimate recovers that average, so both readings pass 47.8 V.
- The page says a high estimate during an event only marks the drive. Rule 6 says "latch later" and gives no time. The two must agree.
- **Fix:** during an event, let the estimate only coast and mark. Latch on the raw reading, as the maker does, or on an estimate that stays high for about 0.5 ms.
- **A slow rise is still caught.** At 11.9 V per ms, coasting stops the feed at once. Only the latch waits.
- **Type:** estimate. **Confidence:** medium; it depends on the 2 µH guess. **Affects:** rule 6, card 1.

## D. False alarms can close the brake

- **Claim:** rule 2 takes 20 mΩ of shared resistance. That is case A. Case B has 36.5 mΩ in shorted-drive.
- **By hand:** 100 A × 36.5 mΩ = **3.7 V** of normal sag, not 2 V. The trigger is 5 V. An old or cold battery has more resistance.
- One false alarm only costs a short coast. But rule 10 gives up on a second event within 1 s.
- **Fix:** set the trigger from the real battery and cable. Count only events in which the drive really coasted and the reading passed a deeper level.
- **Type:** estimate. **Confidence:** medium. **Affects:** rules 2 and 10. Card 1 needs a run with hard normal load steps and no short.

## E. Smaller points

- **Rule 8 has more support than the page gives.** TI says the chip's message bus is active with the enable pin high *and* the supply above its lockout (section 8.4.1.2). Below that, nothing is promised.
- **The 1.2 J is an upper limit.** Part of the cable's energy burns in the fuse arc and the wires. The conclusion does not change.
- **"No simulated delay" is right.** `joint.hpp` passes the true supply to the drive.

## F. Fault 75 comes sooner, so the pause must start at once

- **Claim:** the page calls the trip likely at 0.2 to 0.35 ms. It left out the rising command.
- **By hand:** the command climbs from 10.4 to about 16 V in 0.3 ms. The voltage error then stays near 5 to 6 V. After the 0.3 ms smoothing it passes 2.2 V at about **0.14 ms** and 2.9 V at about **0.21 ms**.
- The dip is seen at 0.1 to 0.2 ms. So the guard and the patch race each other.
- **Fix:** pause faults 74 and 75 on the first low estimate, not after a confirmed event.
- **Type:** estimate from code reading (J:173-187, J:444-528). **Confidence:** medium. **Affects:** rule 11.

## G. What others do

- **Industrial drives do offer this.** Search results show ABB and Nidec drives that restart by themselves if the supply returns within a set time. ABB warns that the restart must not cause danger. We saw search text only ([ABB](https://library.e.abb.com/public/100692f9348347cfaa1e626c8becaf3f/9AKK108471A7607_en_A_Power-quality%20disturbances.pdf), [Nidec](https://moen.nidec.com/drives/News-And-Media/Blog/Technical/Articles/2017/05/15/Power-Failure-What-Does-A-Drive-Do-When-Power-Dips)), so confidence is low.
- That supports the page's shape: coast, wait a set time, resume, else stop.
- We found nobody who tested it on a robot joint that holds a load. Two searches were made.

## Sums we redid and agree with

- The table of joint speeds: 9.6, 12.0, 6.4, 8.4 and 3.7 rad/s.
- The current error: 50, 80 and 107 A.
- The reading after 0.5 ms (22.9 V) and the 1 ms average (34 V).
- The kick's 4.9 V on the reading, and 1.24 J against 0.015 J.
- The fall at the hand: 0.2 mm in 4 ms; 11.5 and 14.5 mm with the brake.
- The 17 ms restart and the 2.1 ms for the 4 V rule.

## Added to card 2 (hardware, now priority 1 of the two bench cards)

- **Question:** what does the x1's 12 V rail do in a dip to 10.5, 6.9 and 3.7 V, and how does it return?
- **Method:** as card 2, bare x1 without a motor. Also record the 12 V rail and the fault line.
- **By hand:** the rail follows the supply within about 0.1 ms and is back 0.2 to 0.9 ms after it.
- **Would change our mind:** the rail holds for 0.9 ms (then A is wrong), or it stays off for about 51 ms (then deep dips cannot be ridden through).

## Not checked

- The Vishay SMCJ row, the brake coil's time constants and the 750 W were taken from the project pages.
- Whether a stored inductor of this size saturates in case C. That would make the rail fall faster.
- TI's notes on reverse current are general. No source tests this regulator on this board.
