# Review of brake-low-supply.md: the danger is real, but two of the fixes need changing

2026-12-23. An attack on [brake-low-supply.md](brake-low-supply.md). Reading and hand sums only. Nothing was built, simulated or measured.

**The answer**

- **The main claim stands.** Our board can overlook a slow sag of the 24 V rail and a missing opening push. The code says so.
- **Holding at 0.70 A is not yet a safe advice.** In a coil below about 40 °C it gives less than the lowest voltage mayr allows. In a hot coil it makes 35 % more heat than mayr's 8 V. Correct the pulse share for the rail voltage first. That stays inside mayr's figures.
- **The page missed a likely cause of dragging: a worn brake and a push that is too short.** Our 140 ms is mayr's minimum. A worn brake may need all of it. Use about 200 ms.
- **The page calculates with the weakest brake.** mayr allows up to 75 % more torque. A dragging brake can then be stronger and hotter than its tables say.
- **Our drop-out guess can be cut to below about 0.54 A.** mayr's ±10 % does cover the 8 V. The page was unsure of that.

*Drop-out* is the moment the spring wins and the brake closes. *Overexcitation* is the short 24 V push that opens it. τ (*time constant*) says how slowly the coil current changes.

## What to change in the page

| Place | Now | Better | Why |
|---|---|---|---|
| Hold | By current, 0.70 A | Pulse share = wanted volts / measured rail, for 8 V at the coil. Hold by current only after card A or an answer from mayr | Attack 1 |
| Opening push | 140 ms | 200 ms, inside mayr's 140 to 210 ms | Attack 2 |
| "Opening push arrived", 1.1 A | Reads like proof of opening | Proves only that 24 V arrived | Attack 2 |
| Grip left with 8 V only | 27 to 82 % | 27 to about 73 % | Attack 3 |
| Drag torque and heat | Up to 4 N·m, 60 W at 1 rad/s | Up to 7 N·m, 105 W | Attack 4 |
| "The joint follows its path" | Nothing looks wrong | About 43 mm off, close to our alarm | Attack 5 |
| First movement, 0.7 N·m | Above healthy friction | Add the unknown load in the hand | Attack 6 |

## The attacks

**1. Holding at 0.70 A leaves mayr's voltage range.**
- mayr's drawing marks the holding voltage as the nominal voltage, "UH = UN" (B.8981.EN p. 21). The ±10 % on p. 20 is for the nominal voltage. So the coil should get 7.2 to 8.8 V.
- Cold: 0.70 A × 9.55 Ω = 6.7 V. That is too low. 7.2 V is reached at 7.2 / 0.70 = 10.3 Ω, a coil of 40 °C.
- Hot, 120 °C: 0.70² × 13.3 = 6.5 W. mayr's 8 V gives only 64 / 13.3 = 4.8 W there. His 6.7 W is the **cold** value, so "within mayr's 6.7 W" compares two different states.
- *In favour of the page:* magnetic pull follows current, not voltage. If 0.60 A holds a hot brake, 0.70 A holds a cold one. mayr does not say this. TI's design shows that the method works.
- *Also:* today's fixed share gives about 7.3 V. It falls below 7.2 V as soon as the rail is under about 23.7 V: (7.2 + 0.53 + 0.09) / 0.333 + 0.3.
- *Confidence:* high for the sums, medium for the danger.

**2. The push is as short as mayr allows, and a worn brake has no margin.**
- mayr: opening takes 70 ms, and twice that at the largest air gap. The push must last 2 to 3 times 70 ms (p. 18). So 140 ms is the minimum, and a worn brake may use all of it. Times vary by ±20 %.
- Current needed by a worn, warm brake: 21.6 V / 13.3 Ω = 1.62 A.
- Current reached after 140 ms with a **perfect** 24 V rail and a coil at 120 °C: 1.70, 1.61 and 1.31 A for the three τ. Only the fastest passes 1.62 A.
- After 200 ms the middle one reaches 1.69 A. The slowest stays at 1.50 A.
- So 22.6 V on the rail is needed, but does not prove that a worn brake opens. At 22.6 V all three stay below 1.62 A after 140 ms.
- *Limit:* the τ are estimates, and "warm" may mean less than 120 °C. *Confidence:* high for mayr's times, medium for the currents.

**3. The 30 % row contradicts mayr.**
- The page lets that brake open at 1.99 A "at most". A coil at 120 °C gets only 24 / 13.3 = 1.80 A, and even a worn brake must open at 1.62 A.
- With 1.62 A the grip left is 1 − (0.84 / 1.62)² = **73 %**, not 82 %.
- "At most" is not proven either. The page takes τ from switching off, with the plate close to the magnet. While opening, the gap is larger, τ is shorter and the current rises faster.

**4. A strong brake is missing.**
- mayr: at least 4 N·m, up to +75 %, so 7 N·m (p. 15). Our own joint model already draws brakes from this range.
- Heat at 1 rad/s: 7 × 15 = 105 W. 200 J are reached in 1.9 s.
- Grip left with 8 V only: up to 0.73 × 7 = 5.1 N·m.
- The other way round, a hot brake is weaker: mayr takes off 30 % above 100 °C. 4 N·m becomes 2.8 N·m. With 64 % of that just after a drop-out: 1.8 N·m, or 27 N·m at the joint. That still holds our 17.3 N·m.

**5. Pushing down through a closed brake is visible.**
- The sum of 34 A is right for a 4 N·m brake. A brake above 60 × 0.083 + 1.15 = 6.1 N·m cannot be pushed through.
- The drive makes torque only from its position error, because our model has no integral part (`joint/outside/data.py`: 400 N·m/rad, ki = 0). Needed: (4 − 1.15) × 15 = 43 N·m. Error: 43 / 400 = 0.107 rad, or **43 mm** at the hand.
- Our alarm stands at 0.10 rad. So the case lies on the edge and does not "look like nothing". Our simulation agrees: unnoticed errors reached 47 mm.
- *Limit:* torque that the robot adds in advance changes the sum. *Confidence:* medium.

**6. The 0.7 N·m limit for the first movement can give false alarms.**
- Healthy gear friction: 0.48 N·m at the motor. An unknown 1 kg in the hand: 9.81 × 0.4 / 15 = 0.26 N·m. Together 0.74 N·m.
- Compare lifting with lowering instead. A weight changes sign between them, friction does not.

**7. Below 0.60 A for 5 ms is no early warning for a dead rail.**
- A cold coil falls from 0.60 to 0.59 A in 141 × ln(6.53 / 6.43) = 2 ms. The slowest-guess brake is then closed before the 5 ms are over.
- For a slow sag the limit works, if the board also corrects the pulses.

## Verdict per finding

| Finding | Verdict | Own evidence |
|---|---|---|
| Sums 1 to 7 | **Arithmetic upheld**, all redone. Inputs attacked above | 8² / 6.7 = 9.55 Ω; τ = 45 / ln(8.8 / 3.2) = 44.5 ms; and so on |
| Sum 8 | **Weakened** | Attack 5 |
| 1. No opening without overexcitation, no drop-out value | **Upheld, and stronger** | pp. 19, 20, 21. The ±10 % covers the 8 V, because UH = UN |
| 2. Upper guess too high | **Upheld, and stronger** | 7.2 V / 13.3 Ω = 0.54 A. mayr says the brake "is designed for 120 °C" (p. 19). So the 70 % guess (0.59 A) should go |
| 3. Baek and others | **Upheld** | 0.30 ± 0.02 A, 11.8 against 9.5 V, no drop-out value. Read through a web tool, end of the page not seen |
| 4. Servo brakes: 1 V or more | **Nidec upheld. Panasonic not checked** | Digitax SF data sheet, brake table: "≥DC 1V", 0.16 to 9.55 N·m |
| 5. mayr's monitor | **Upheld, and more useful** | An 8 V version exists: article 7066765, p. 14. 5 A up to 45 °C, input 12 to 32 V (p. 5). So it needs our 24 V rail, not the battery |
| 6. Board overlooks a sag | **Upheld** | `stopboard.c`: only `> 28` for the rail, `< .4f` for the current. `boards.py` feeds a fixed `rail_24_V=24.` |
| 7. Missing push looks healthy | **Upheld** | Same file: no judgement for 1200 steps, 0.6 s. VIRTUALJOINT table: 6 of 16, worst 47 mm |
| 8. Drive cannot see the rail | **Upheld, wrong line cited** | Line 641 is `max_position_slip`, which is no alarm. The alarm is `fault_position_error`, line 574, also off as delivered. Our joint model turns it **on**, at 0.5 |
| 9. Force sensor | **Sums upheld** | 28.3 and 20.6 N·m. A 7 N·m brake is easier to see |
| 10. Empty battery | **Upheld, optimistic** | 0.25 Ω is a typical value at 0.1 A (LM5013 p. 7). No largest value is given |
| 11. Parts that see the sag | **Upheld, one trap** | See below |
| 12. Holding by current is established | **Upheld for the principle** | TIDUE38 pp. 1, 3. Built for up to 2 A. Our coil takes 2.5 A |
| 13. Too much voltage is the other danger | **Upheld** | Leaflet p. 2 opened. It names only the high side |
| 14. No damage data | **Upheld, but add** | mayr's ROBA-stop-M sheet (K.891) names "continuous grinding" and overheating together. No time is given |

**The trap in finding 11.** The power good pin goes high again only at 1.1 to 1.2 V of a 1.2 V reference. That is 22.0 to 24.0 V of rail. A chip at the upper end may never report "good" again after a sag, although 24 V is back. Use the pin as an alarm, and the 24 V input to clear it.

## Evidence the page did not have

**A. A maker's brake controller switches off at 21 V, not at 14 V.**
- *Value:* Miki Pulley gives its BXR-LE brakes (0.06 to 3.2 N·m) 24 V for 0.2 s, then 7 V by pulses. At an input of 21 V or less the output is cut.
- *Use:* a precedent for one simple, high limit. It costs availability: our page's 14 V keeps a walking robot up for longer. Which is safer is a choice for the whole robot.
- *Source:* [Miki Pulley BXR-LE](https://www.mikipulley.co.jp/en/electromagnetic-clutches-brakes/offbrakes/holding/bxr-le), controller BEM-24ESN7-120N. Read through a web tool.
- *Type:* maker's specification. *Confidence:* medium. *Affects:* `topics/STOPBOARD.md`.

**B. Another maker uses the drop-out current as a wear test.**
- *Value:* open at 24 V, lower the voltage until the brake is heard to close, and note the current. The limit is 5 V at 20 °C. Lenze prefers current to voltage, because a warm coil does not falsify it.
- *Limit:* these are permanent magnet brakes. The 5 V does not apply to ours. The method does, and it is our card A.
- *Source:* [Lenze 201304494](https://www.lenze.com/en-de/go/akb/201304494/1). Read through a web tool. *Type:* maker's instruction. *Confidence:* medium.
- *Affects:* experiment card A. It could become a yearly test on the robot.

**C. A plate can stay half-way after all, in some cases.**
- mayr's own manual warns that too long screws can hinder the plate and cause grinding or an unwanted drop-out (B.8981.EN p. 23).
- A mayr patent describes damped brakes whose plate is held between open and closed by a chosen voltage ([US 11,869,713](https://patents.google.com/patent/US11869713B2/en), web tool).
- So "it snaps" holds for a free plate without damping. Card A should also look for a slow closing.
- *Confidence:* medium. Whether size 80 is damped is unverified.

**Contrary evidence searched for and not found:** a drop-out current for this brake, or a time to damage while dragging. Seven web searches, English only, plus the mayr, KEB and Kendrion manuals in our folder.

## Changes to the experiment cards

*These cards are proposals. No hardware step here is approved; each needs the owner's decision first.*

| Card | Change |
|---|---|
| A. Drop-out current | Expect below 0.54 A, not 0.59 A. Add a slow and a fast fall, and watch for a half-way plate. Hardware, priority 1 |
| B. Weak opening | Add the time: 24 V for 100, 140 and 200 ms, with the largest air gap and a hot coil. By hand: 140 ms is not enough for two of three τ. If a worn, hot brake opens in 100 ms, attack 2 falls. Hardware, priority 1 |
| C. Sag in the virtual joint | Add brakes of 7 N·m, and compare "pulse share follows the rail" with "0.70 A". Heavy, priority 1 |
| New: ask mayr | Lowest holding current, cold and at 120 °C. Is 200 ms allowed? A person must send it. No load, priority 1 |

## Not checked

- The Panasonic catalogue and the KONE patent were not opened.
- The Kawasaki patent was read through a web tool. Its 0.15 to 0.37 A is the size of the current **dip** while opening, as the page says.
- The diode loss of 0.53 V in attack 1 follows the page's own model, not a data sheet.
